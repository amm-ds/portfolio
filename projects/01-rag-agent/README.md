# Project 01 — RAG & Agentic AI Assistant

A grounded question-answering assistant over a pinned 593-article English
Wikipedia corpus. `pydantic-ai` restricts corpus access to retrieval tools and
returns structured, cited answers. The promoted retriever is S3: title-anchored
chunks, dense FAISS fused with BM25 by reciprocal rank fusion, cross-encoder
reranking, and a per-article diversity cap.

Cited QA over 593 Wikipedia articles. final_v5 (120q) replicates on a fresh sealed set: F1 0.9302 [0.8876, 0.9655] (v3 0.9091; v4 rerun 0.8466), 28/28 refusals, 0 unsupported, recall@5 0.9565. Local qwen3.6 agrees 86.7% (kappa 0.47); single-family caveat stays.

The runtime default is local Ollama (`qwen3.6:35b-a3b-q4_K_M`); any
OpenAI-compatible endpoint uses the same path. There is no runtime mock.
**`kimi-for-coding` is the selected provider for the reported evaluation**.
On the newly sealed 120-question `final_v5` set (`0/116` sealed-title overlap,
preregistered in `reports/final_v5/PREREG.md` before scoring), the end-to-end
pipeline **replicates on a fresh sealed set**: **F1 0.9302** (2,000-resample
bootstrap 95% CI `[0.8876, 0.9655]`, `Δ = +0.0211` vs `final_v3`'s `0.9091`),
precision **1.0000** (answerable-positive; defined in Results), recall **0.8696**,
**28/28** refusals (`[0.8794, 1.0000]`), **0 of 120** unsupported answers,
**1** budget stop, and exact gold-chunk `recall@5` **0.9565** (`[0.8935, 0.9830]`;
`final_v3`: `0.946`). Local cross-family `qwen3.6:35b-a3b-q4_K_M` (`$0`) passed
owner calibration (`30/30`, `κ = 1.0`) and reached **86.7%** overall verdict
agreement on `final_v5`, but Cohen's **`κ = 0.47`** misses the pre-set `0.60`
gate (`F1 0.8205 [0.7517, 0.8810]`, `16` disagreements incl. `12` multi-hop and
`6` claim JSON parse failures across `5` rows), so the **single-family** caveat
stays. Prior consumed `final_v3` scored F1 `0.9091` (`1/120` unsupported, `24/28`
refusals) and `final_v4_rerun` (fresh answers on `v3`) scored `0.8466` (`11/28`
refusals, `24` budget stops). The earlier 65-question tuning and 55-question
held-out numbers below are prior baselines.

- Design record and history: [DESIGN.md](DESIGN.md)
- Evidence: `reports/metrics.json`, `reports/final_v3_e2e/metrics.json` (`meter` block),
  `reports/report.html`, and `reports/figures/`
- Data contract: `data/raw/dataset_contract.json` (sha256-pinned)

## Reproduce

```bash
cd projects/01-rag-agent
uv run python -m rag_agent.cli prepare-corpus   # streams Wikipedia (bounded scan)
uv run python -m rag_agent.cli build-index      # 3 FAISS indexes (chunk-size sweep)
uv run python -m rag_agent.cli evaluate --ragas --verify   # full provider-backed evaluation
uv run python -m rag_agent.cli evaluate --heldout          # sealed held-out pass
uv run python -m rag_agent.cli chat             # interactive demo

# retrieval-only CI path, with no LLM calls
uv run python -m rag_agent.cli evaluate --offline

# inspect the DVC stages (corpus, index, and provider-backed evaluation)
uv run dvc dag
uv run dvc metrics show
```

DVC does not cover the `final_v3` end-to-end pass or the `final_v4_rerun`;
there is no single `dvc repro` command for the full reported pipeline. Those
runs use the committed scripts under `scripts/` (`run_e2e_eval.py`,
`grade_final_v4_rerun.py`, `cross_family_judge.py`, `build_final_figures.py`)
and the provider setup below.

The agent, judge, and RAGAS evaluator need Ollama or an OpenAI-compatible
endpoint configured through `LLM_BASE_URL` and `LLM_API_KEY` in `.env`. The
local evaluation bounds LLM phases to 30 questions; retrieval always uses all
65 tuning questions. The hosted evaluation uses the full set.

Quality gates from the repository root:

```bash
uv run ruff check projects/01-rag-agent
uv run ruff format --check projects/01-rag-agent
uv run mypy projects/01-rag-agent
uv run pytest projects/01-rag-agent -q
```

## Design

The pipeline filters five Wikipedia topics, applies data-quality gates, and
chunks articles at 200 tokens with structure awareness (every chunk carries
its article title). Retrieval fuses the top-50 dense FAISS candidates with the
top-50 BM25 word-search candidates by reciprocal rank fusion (k=60), reranks
with `cross-encoder/ms-marco-MiniLM-L-6-v2`, and caps the top-k at two chunks
per article with score-order backfill. The agent exposes only
`search_documents` and `read_excerpt` and returns
`AnalysisResult(summary, citations, confidence)`.

The verify loop checks each drafted claim against its full cited chunks. It
repairs or drops unsupported claims and abstains when surviving support falls
below 0.6. The rebuilt judge_v2 calibration supersedes the earlier miss
rates: the owner labelled a 30-claim sample blind to the model's labels
(11 supported, 19 unsupported). An audit then re-checked seven owner labels
against the cited passage text and the owner accepted the corrections;
post-correction agreement with the `kimi-for-coding` labels is 30/30,
Wilson 95% [0.8865, 1.0], clearing the 0.85 gate
(`reports/judge_calibration_v2/owner_sample_validated.json`). The
pre-correction labels are not committed. The
earlier hosted calibration accepted 39.7% of unsupported claims (69/174) and
stays in [DESIGN.md](DESIGN.md) as history. Provider selection, verification, and
judging follow DESIGN.md and ADR-0004.

## Results

### Final passes (`final_v5` fresh sealed & `final_v3` prior, 120 questions each)

The fresh sealed end-to-end pass scores `data/golden_final_v5.json` (`120`
questions: `68` single-hop, `24` multi-hop, `28` unanswerable; `0/116`
sealed-title overlap vs `sealed_v2` and `final_v3`; preregistered in
`reports/final_v5/PREREG.md` before scoring) once with the promoted S3
retriever, verify loop, and bounded agent loop (`reports/final_v5/`). It
**replicates on a fresh sealed set** (`|0.9302 − 0.9091| = 0.0211 <= 0.03`,
gate G1).

For cross-family validation, local Ollama `qwen3.6:35b-a3b-q4_K_M` (`$0`) first
cleared owner-label calibration at **30/30** (`κ = 1.0`, Wilson 95%
`[0.8865, 1.0000]`, `reports/cross_family_judge_qwen36_20261211/`), then
re-judged all `83` answered `final_v5` rows against single-query top-3
retrieval context (`reports/final_v5/agreement.json`). Overall verdict
agreement is **86.7%** (`104/120`, Wilson `[0.7944, 0.9162]`) and answered
agreement is **80.7%** (`67/83`, `[0.7096, 0.8777]`, `κ = 0.00`), but overall
Cohen's **`κ = 0.47`** (`0.4711`) misses the pre-set `0.60` gate (G2;
cross-family F1 `0.8205 [0.7517, 0.8810]`, `16` disagreements: `12` multi-hop
and `4` single-hop, including `6` claim JSON parse failures across `5` rows).
Because G2 missed, the **single-family** caveat remains on both `0.9302` and
`0.9091`.

On the prior consumed `final_v3` pass (`reports/final_v3_e2e/`, checkpointed
under `reports/runs/final_v3-432d6b705715/`), retrieval was read four times
(R0 baseline, S3 gate, held-out validation, and E2E pass), and
`data/golden_final_v4.json` repeated those same 120 questions.

| metric (`n = 120`) | `final_v5` (fresh sealed, single-family) | `final_v3` (prior, consumed) |
|---|---:|---:|
| F1 (bootstrap 95% CI, 2,000 resamples, seed 42) | **0.9302 [0.8876, 0.9655]** | **0.9091 [0.8590, 0.9514]** (`final_v4_rerun`: `0.8466 [0.7869, 0.8969]`) |
| precision / recall (answerable-positive) | **1.0000** [1.0000, 1.0000] / **0.8696** [0.7979, 0.9333] | 0.9524 / 0.8696 |
| strict accuracy (Wilson 95% CI) | **0.9000 [0.8333, 0.9419]** (`108/120`; rubric correct `111/120`) | **0.8667 [0.7944, 0.9162]** |
| faithfulness (`n = 92`, 95% CI) | **0.9181 [0.8651, 0.9626]** | **0.8717 [0.8092, 0.9304]** |
| retrieval recall@5 (`n = 92` answerable, gold chunk) | **0.9565 [0.8935, 0.9830]** (article `1.0000 [0.9599, 1.0000]`) | **0.9457** (`87/92`; R0 `0.9239`) |
| unanswerable refusals (Wilson 95% CI) | **28/28 [0.8794, 1.0000]** | 24/28 [0.6851, 0.9430] (`v4` rerun: 11/28 [0.2357, 0.5759]) |
| budget-terminated / unsupported answers | **1/120** [0.0015, 0.0457] / **0/120** [0.0000, 0.0310] | 4/120 / 1/120 (`v4` rerun: 24/120 / 2/120) |
| single_hop / multi_hop / unanswerable strict | 60/68 / 20/24 / 28/28 | 60/68 / 20/24 / 24/28 |
| cross-family check (`qwen3.6:35b-a3b-q4_K_M`, `$0`) | 30/30 cal; **86.7%** [0.7944, 0.9162], **κ 0.47**, F1 0.8205 | — (v3 answers not persisted) |
| latency p50 / p95 | 11.5 s / 18.4 s | 16.5 s / 40.5 s |
| meter (agent / verify / judge / total, cloud-equiv.) | `$0.7694 / $0.1883 / $0.4351` = **`$1.3927`** (`$0.0080/q` ans, `$0.0116/q` tot) | `$0.781 / $0.233 / $0.444` = `$1.458` (`$0.0084/q` ans, `$0.0121/q` tot) |

Refusal comparison (gate G3): `final_v5` (`28/28`, Wilson `[0.8794, 1.0000]`)
overlaps `final_v3` (`24/28`, `[0.6851, 0.9430]`, so no claim of superiority
over `v3`), while both separate from `final_v4_rerun` (`11/28`,
`[0.2357, 0.5759]`). Precision uses *answerable* as the positive class: on
`final_v5`, `TP = 80`, `FP = 0`, `TN = 28`, `FN = 12` (`8` empty answers, `1`
budget stop, `3` correct answers missing a gold-article citation); on
`final_v3`, `TP = 80`, `FP = 4` (4 budget stops that shipped no answer),
`TN = 24`, `FN = 12` — so precision is not the percentage of shipped answers
that were correct.

### Tuning baseline (65 questions, prior)

Retrieval is provider-independent. On the 65-question tuning set, recall@5 is
**0.831 (54/65, all questions; unanswerables counted as misses) versus 0.031
for the random floor**. The selected provider is hosted
**`kimi-for-coding`**: 46 answers are correct, but 17 retain unsupported claims,
so citations make answers auditable but not safe for unattended use.

| metric | selected `kimi-for-coding`, 65 tuning questions |
|---|---:|
| failure taxonomy | 46 correct / 17 unsupported / 2 retrieval-miss / 0 format |
| rubric faithfulness | **0.6209** (incumbent 0.5504) |
| rubric answer relevance | **0.6458** (incumbent 0.5573) |
| rubric context recall | 0.9636 |
| RAGAS faithfulness (95% CI) | **0.7337 [0.6562, 0.8131]** |
| RAGAS answer relevancy | **0.8602** (small regression from 0.8775) |
| RAGAS context precision / recall | 0.7609 / 0.9826 |
| refusal accuracy | 1.0 |
| false-abstention rate | 0.0545 |
| cite-when-expected | 0.9636 |
| answer latency p50 / p95 | 25.888 s / 108.836 s |
| answer-generation cost | $0.000906/query before judge/verify costs |

The provider comparison improves rubric faithfulness, answer relevance, and
RAGAS faithfulness, but the RAGAS answer-relevancy regression is real and stays
in the headline table. Retrieval remains stronger than generation grounding.

### Earlier gate set (55 questions, prior)

The held-out set holds 55 fresh questions: 32 single-hop, 10 multi-hop, and
13 unanswerable — the original 15 plus 40 expansions written after tuning
froze. Programmatic gates check corpus support, absent terms, and Jaccard
separation from the tuning set before scoring; the 40 expansions also pass an
answerability gate. The selected hosted pass uses verification and the rubric
judge, without RAGAS.

| metric | sealed held-out result |
|---|---:|
| judge model | `kimi-for-coding` (hosted provider; committed `reports/kimi_comparison.json`) |
| RAGAS version | 0.3.1 (`uv.lock`) |
| failure taxonomy | 44 correct / 9 unsupported-claim / 1 retrieval-miss / 1 format-failure |
| correct share (95% CI) | **0.80 [0.69, 0.89]** |
| operational retrieval recall@5 / recall@10 | 0.745 / 0.764 |
| retrieval MRR@5 (random floor) | 0.718 (0.055) |
| Δ over the random floor | recall@5 +0.691 · MRR@5 +0.688 |
| rubric faithfulness, 42 answerable | 0.6338 [0.5726, 0.7021] |
| rubric answer relevance, 42 answerable | 0.7114 |
| rubric context recall, 42 answerable | 0.9762 |
| required refusals | 12/13 (accuracy 0.92, CI [0.77, 1.0]) |
| latency p50 / p95 | 24.443 s / 126.811 s |
| whole-pass meter | 241 calls / $1.950667 cloud-equivalent |

The failure taxonomy is the headline: of the 11 failures, 9 retrieved the
relevant article at rank 1 (fetched and cited) yet kept unsupported claims,
one was a top-k demotion (relevant at rank 7, outside the fetch), and none
was a raw retrieval miss. Held-out retrieval reads are bounded by the
answerability gate, so the honest read is that generation grounding — not
retrieval — remains the bottleneck. The sealed set is still one small slice,
not evidence of broad-corpus or unattended readiness.

A dedicated citation-correctness pass re-answers the sealed set once with
claim-level verify records persisted (`evaluate --citations`, reported under
`metrics.json → detail.heldout_citations`; the headline `detail.heldout` is
never touched). Across 42 verified answers: 258 claims drafted, 0.903
supported by the cited passage at first check (CI [0.868, 0.938]), 16
repaired, 11 dropped, mean answer support 0.978 — and the five
unsupported-claim answers drafted at 0.74 first-check support vs 0.93 for
correct ones. The pass meters 236 calls / $1.583466 cloud-equivalent
(p50 25.351 s, p95 84.681 s).

An independent stress set tests the pipeline outside its tuning loop: 30 questions
admitted at article level only, with no production-retriever answerability
gate — negation, cross-article comparisons, temporal traps, and six
questions built to tempt an answer from plausible-but-unjustified chunks.
The stress pass (`evaluate --stress`, `metrics.json → detail.stress`) keeps
16 of 30 correct (0.53, CI [0.37, 0.70]) against 0.80 on the gated set; 11
of the 14 non-correct outcomes keep unsupported claims with retrieval intact;
refusal accuracy falls to 0.60 (6/10) on the abstain rows. The gated set
measured consistency — this set measures the drop: 123 calls, $1.932540
cloud-equivalent.

Earlier grounding-hardening rounds stay compact here; the full narratives
live in [DESIGN.md](DESIGN.md) with per-row traces.

| Round | What it measured | Outcome (pre-registered where stated) |
|---|---|---|
| R6 stress re-run (30 q) | schema-v2 claims, deterministic number/date/negation checks, repair-and-drop | overall 0.500 → 0.733 (CI [0.567, 0.867]); unsupported 11 → 5 of 30 (CI width exceeds the change, not a demonstrated gain); refusal accuracy 0.600 → 0.800 (`detail.stress_after_r6`, `reports/stress_failure_ledger.md`) |
| Independent stress set B (30 q) | the champion's limit under absolute targets | 0.633 overall (CI [0.467, 0.80]); 9/30 unsupported; refusal and false-abstention gates pass, unsupported and answer-expected targets fail (`detail.stress_b`) |
| R7 retrieval tournament + local judge | next levers, adoption-gated | best arm +1.5 points recall@10, below the +5-point promotion gate, so the incumbent retrieval stays; local judge false-rejection 83.5% (κ 0.155, diagnostic only) (`reports/retrieval_tournament/`, `reports/local_eval_preflight.json`) |
| Stress set C (30 q) | local generation + hosted adjudication | missed its targets outright (0.333 vs 0.70, false abstention 1.000); R8.1 traced the cause to a verifier crash on an empty judge batch (UnboundLocalError), so C measures that bug, not the model (`detail.stress_c`) |
| R8 judge alignment + stress set D | full-entailment judge prompt | frozen set dropped to 0.667 (false abstention 0.25); D passed 1/6 targets; hosted-vs-local calibration fails both directions, so the rubric verdict stays the correctness instrument |
| R8.1 measurement layer | empty-batch verifier crash, claim forensics, calibration rebuild | verifier crash fixed; the rebuilt hosted calibration still fails the gates (FA 35.6% UCB 46.1%, kappa 0.656) |

The most expensive defect sat in the output schema, not the model: before R6,
the citation mandate made an honest refusal unrepresentable, so unanswerable
questions drove tool loops that burned up to ~33M tokens; making refusal a
valid output (empty citations plus a stop) let all six unanswerable stress rows
refuse correctly.

### Cost and budget operation

Costs use the public reference rate card ($1/Mtok input, $4/Mtok output, cached
reads at 30%). They are cloud-equivalent estimates, not billed amounts. The
meter records successful calls; the UsageLimits token counter additionally
counts failed/retried traffic (cached prefix re-reads and aborted rows) —
the two diverged by ~5x on one pass, which is how a schema-level tool loop
was found. Tuning cost is reported as answer generation per
query before judging and verification; no replacement end-to-end tuning-suite
total is claimed.

The sealed 55-question pass meters:

| phase | calls | cloud-equivalent spend |
|---|---:|---:|
| agent | 54 | $1.574388 |
| judge | 108 | $0.145988 |
| verify | 79 | $0.230291 |
| RAGAS | 0 | $0.000000 |
| **total** | **241** | **$1.950667** |

`LLM_COST_LIMIT_USD` caps each run through the platform spend ledger. A cap
violation stops the CLI with setup guidance; it does not silently select a
fallback judge. `LLM_TOTAL_TOKENS_LIMIT` separately stops runaway tool loops.
Exact telemetry is in `reports/metrics.json → detail.heldout.meter`.

## Figures

| figure | file |
|---|---|
| corpus composition | [reports/figures/eda_corpus_composition.html](reports/figures/eda_corpus_composition.html) |
| retrieval quality vs chunk size | [reports/figures/chunk_size_sweep.html](reports/figures/chunk_size_sweep.html) |
| embedding model comparison | [reports/figures/model_comparison.html](reports/figures/model_comparison.html) |
| retrieval funnel | [reports/figures/retrieval_funnel.html](reports/figures/retrieval_funnel.html) |
| retrieval HPO frontier | [reports/figures/retrieval_hpo_frontier.html](reports/figures/retrieval_hpo_frontier.html) |
| per-query latency | [reports/figures/latency_histogram.html](reports/figures/latency_histogram.html) |
| selected-provider comparison | [reports/figures/kimi_generation_comparison.html](reports/figures/kimi_generation_comparison.html) |
| failure taxonomy | [reports/figures/failure_taxonomy.html](reports/figures/failure_taxonomy.html) |
| v3 / v4 rerun / v5 fresh comparison | [reports/figures/rerun_comparison.html](reports/figures/rerun_comparison.html) |
| dense / BM25 / RRF comparison | [reports/figures/fusion_arm_comparison.html](reports/figures/fusion_arm_comparison.html) |
| full report | [reports/report.html](reports/report.html) |

## Limits

Answers are not trustworthy unattended: even on fresh sealed `final_v5` (`0/120`
unsupported answers, `28/28` refusals, `1` budget stop), `8` answerable
questions still returned empty answers and `3` correct answers missed a gold
article citation (`final_v3` had `1` unsupported, `10` empty, `4` budget stops;
`final_v4_rerun` had `2` unsupported and `24` budget stops with `11/28`
refusals). `final_v3` was read four times and is consumed, and `final_v5` is
now also consumed after its single preregistered read. On the promotion run
(92 answerable `final_v3` questions),
hybrid `S3` moves `recall@5` from `85` to `87` of 92 and `all-articles@5`
reaches `0.8804`. A paired retrieval-only replay re-ran both retrievers
(`reports/retrieval_r0_vs_s3_mcnemar.json`). It measured S3 at 88/92 recall@5
and 0.891 all-articles@5, one question more than the promotion run on each. On
that replay, recall@5 is not significant (`p = 0.375`; 4 vs 1 discordant; 95%
CI `[−0.011, 0.087]`), and all-articles@5 moves `0.815` → `0.891` (9 vs 2;
`p = 0.065`; CI `[0.011, 0.152]`).
Generation, verification, and primary judging all use
`kimi-for-coding`, so the generator and its graders share blind spots.
Cross-family checks give mixed evidence: on the committed 147-claim audit,
local `qwen2.5:3b` agrees with 28/30 hand-labelled claims and 95.9% of
committed claim labels (kappa 0.92, `reports/cross_family_judge_2026-11-26/`),
and local `qwen3.6:35b-a3b-q4_K_M` agrees with 30/30 owner labels (`κ = 1.0`,
`reports/cross_family_judge_qwen36_20261211/`). On end-to-end answers,
`final_v4_rerun` scored same-family F1 0.8466 (`24` budget stops, `11/28`
refusals; weak local-3B read 0.6626, 78.3% agreement / kappa 0.55). On fresh
sealed `final_v5`, `qwen3.6:35b-a3b-q4_K_M` re-judging against single-query
top-3 retrieval context reached **86.7%** overall agreement (`[0.7944, 0.9162]`)
but **κ = 0.47** (`80.7%` / `κ = 0.00` on `83` answered rows, cross-family F1
`0.8205 [0.7517, 0.8810]`, `16` disagreements: `12` multi-hop, `4` single-hop,
including `6` claim JSON parse failures across `5` rows). Because `κ < 0.60`,
both `0.9302` (`final_v5`) and `0.9091` (`final_v3`) remain single-family
results. No published external comparison exists for this custom question set
and agent configuration. Broader corpus quality and always-on public chat
remain unproven; `RAG_CHAT_ENABLED=1` stays opt-in and hosted calls require an
explicit budget.

## Client-corpus onboarding

The same intake accepts JSONL records with `{title, text, topic?}` fields:

```bash
uv run python -m rag_agent.cli prepare-corpus --source client /path/to/jsonl --license "MIT"
uv run python -m rag_agent.cli build-index
uv run python -m rag_agent.cli evaluate
```

The dataset contract records `source: client://<dir>` and the supplied license.
Chunking, indexing, evaluation, and data-quality gates remain unchanged.

`JUDGE=keyword` and `VERIFY_JUDGE=keyword` select deterministic offline floors.
Provider failures can fall back per verdict or batch to those floors, while a
spend-cap violation always stops the run.

## Common errors

| symptom | cause | fix |
|---|---|---|
| `evaluate --ragas --verify`, `evaluate --heldout`, or `chat` prints setup guidance and exits | no model provider answers; there is no runtime mock | pull the local model with `ollama pull qwen3.6:35b-a3b-q4_K_M` or set `LLM_BASE_URL`/`LLM_API_KEY` in `.env`; use `evaluate --offline` for CI |

## Data attribution

Corpus text comes from Wikipedia (`wikimedia/wikipedia`, dump `20231101.en`)
under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and
[GFDL](https://www.gnu.org/licenses/fdl-1.3.html). Article titles and content
remain the property of their respective authors; see
`data/raw/dataset_contract.json`.
