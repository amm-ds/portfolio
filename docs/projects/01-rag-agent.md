# 01 · RAG & Agentic AI Assistant

**Domain:** Agentic AI / LLM · **Data:** Wikipedia (HF, real) · **Status:** Flagship, complete

> Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions it replicates: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent)

This project builds a **verifiable question-answering assistant** over a closed library of **593 English Wikipedia articles**, engineered for workflows where every claim must be auditable. A `pydantic-ai` agent answers **only** from retrieved passages and returns a structured `AnalysisResult` containing a summary, per-claim citations, and a self-reported confidence score (not calibrated). Before any answer ships, a code-and-model verifier tests each claim against the full text of its cited passage and abstains below **60% support**.

- **Data:** 593 checksum-pinned Wikipedia articles across five domains, tested on a freshly sealed **120-question split** (`final_v5`, zero title overlap with earlier splits).
- **Approach:** CPU-only hybrid retrieval (title-prefixed chunks, FAISS + BM25 RRF, cross-encoder reranking, 2-chunk per-page cap) paired with claim verification and bounded tool loops.
- **Outcome:** Sealed F1 **0.9302** (`[0.8876, 0.9655]`), **28/28** out-of-scope refusals (e.g. declining Gutenberg / Mainz printing-press queries absent from the library), and **0** unsupported answers.
- **Caveat:** Primary drafting, verification, and judging used one model family (`kimi-for-coding`); a local second-family judge (`qwen3.6:35b-a3b-q4_K_M`) reached **86.7%** agreement (**κ = 0.47**), short of the 0.60 independence bar.

The runtime calls an env-configured OpenAI-compatible endpoint first and local Ollama second (default `qwen3.6:35b-a3b-q4_K_M`), with no LLM SDK lock-in, no runtime mocks, and an `--offline` retrieval-only CI path ([ADR-0004, amended](../architecture/adr/0004-llm-provider-abstraction.md)).

## How it works

The graph shows the full runtime path. The dotted seam is the only LLM boundary
(ADR-0004), and the verify loop is a hard gate in code, not an instruction in a
prompt:

```mermaid
flowchart LR
    Q[Question] --> E[Embed MiniLM]
    E --> F[FAISS top-50 + BM25 top-50]
    F --> R[RRF fuse k=60]
    R --> X[Cross-encoder rerank]
    X --> A[Agent loop]
    A --> D[Draft AnalysisResult]
    D --> S[Claim split]
    S --> N[Entailment check]
    N --> P[Repair ≤2 / drop]
    P --> O[Support floor 0.6]
    O -->|below floor| B[Abstain]
    O --> C[Cited answer]
    A -.-> T{{Corpus access}}
    A <-.->|ADR-0004 env-hosted ⇄ local| L{{Provider seam}}
```

Search runs CPU-only and unmetered. A question is embedded, matched by dense
FAISS search and BM25 keyword search, fused by reciprocal rank fusion,
reranked by a cross-encoder, and capped at 2 chunks per article so a two-page
question can see both pages. The agent's only corpus access is
`search_documents` / `read_excerpt`. Each drafted answer is claim-split,
entailment-checked, and repaired (at most 2 calls) or dropped before it ships;
below the 0.6 support floor the agent abstains. A bounded loop (12 requests, 16
tool calls, 200,000 input tokens) with a soft in-tool ceiling stops runaway
searches before they reach the hard rails.

## Pipeline

1. **Corpus**: a bounded stream of `wikimedia/wikipedia` (`20231101.en`) over
   five topics (Climate, Renewable energy, Aviation, Machine learning,
   Photosynthesis), at most 120 articles each plus exact-title anchors, with
   data-quality gates and a sha256-pinned dataset contract. Result: 593
   articles.
2. **Index**: paragraph-aware, title-prefixed chunking at 200 tokens →
   MiniLM-L6-v2 embeddings (L2-normalized) → FAISS `IndexFlatIP`. The top-50
   dense candidates fuse with the top-50 BM25 candidates by reciprocal rank
   fusion (k=60), the cross-encoder (`ms-marco-MiniLM-L-6-v2`) reranks, and the
   top-k keeps at most 2 chunks per article.
3. **Agent**: the tools `search_documents` / `read_excerpt` are the only corpus
   access, and the output schema is validated on every run and fails loudly.
4. **Evaluation**: 65 tuning questions, then 55 gate questions, then the first
   120-question final set (`final_v3`: 68 single-hop, 24 multi-hop, 28
   unanswerable), and finally a newly sealed 120-question set (`final_v5`, same
   mix) scored once. Recall@5/10 + MRR@5 sweeps, RAGAS + rubric-judge runs, a
   verify-then-answer A/B, per-query latency and estimated cost are all written
   to `reports/`.

## Key results

**The score held on questions the system had never seen.** My first final set
(`final_v3`) ended up being read four times while I chose and checked the
retriever, so a good score on it proved less than it seemed. I retired it and
wrote `data/golden_final_v5.json` (`68` single-hop, `24` multi-hop, `28`
unanswerable; `0/116` sealed-title overlap vs `sealed_v2` and `final_v3`),
preregistered the evaluation in `reports/final_v5/PREREG.md`, and scored it
once with the promoted S3 retriever, verify loop and bounded agent loop
(`reports/final_v5/`). Before the run I wrote down that a result within 0.03 of
the old F1 would count as a replication. It **replicates on a fresh sealed
set** (`|0.9302 − 0.9091| = 0.0211 <= 0.03`, gate G1).

Three behaviours sit behind that number. **It refused every question it had no
source for** (28 of 28), including the Mainz question above. **Nothing it
shipped was unsupported**: in the Czech feed-in tariff vs Mojave solar
question, for example, search ranked a correct passage first and the draft's
single claim, that both contracts run 20 years, passed on the first try. **When
it missed, it missed by staying quiet.** All 8 empty answers had a correct
passage ranked first. In the Griffon Aerospace vs Magellan Aerospace question,
one of the draft's two claims failed a literal negation check even after a
repair, so with 1 of 2 claims standing (below the 0.6 floor) the agent declined
rather than ship a half-checked answer.

**One caveat travels with all of these numbers.** The same model family
drafted, verified and graded every answer. A local model from a different
family, `qwen3.6:35b-a3b-q4_K_M` (`$0`), matched my labels `30/30` (`κ = 1.0`)
in calibration and agreed with **86.7%** of `final_v5` verdicts. But Cohen's
**`κ = 0.47`** misses the pre-set `0.60` gate (G2; `F1 0.8205 [0.7517,
0.8810]`, `16` disagreements: `12` multi-hop and `4` single-hop, including `6`
claim parse failures across `5` rows), so the **single-family** caveat stays.
The earlier `final_v3` pass (`reports/final_v3_e2e/`, checkpoint
`reports/runs/final_v3-432d6b705715/`) was read four times and is consumed.

| Metric (`n = 120`) | `final_v5` (fresh sealed, single-family) | `final_v3` (prior, consumed) |
|---|---:|---:|
| F1 (bootstrap 95% CI, 2,000 resamples, seed 42) | **0.9302 [0.8876, 0.9655]** | **0.9091 [0.8590, 0.9514]** (`final_v4_rerun`: `0.8466 [0.7869, 0.8969]`) |
| Precision / recall (answerable-positive) | **1.0000 / 0.8696** (TP 80, FP 0, TN 28, FN 12) | 0.9524 / 0.8696 (TP 80, FP 4 budget stops, TN 24, FN 12) |
| Strict accuracy (Wilson 95% CI) | **0.9000 [0.8333, 0.9419]** (`108/120`; rubric `111/120`) | **0.8667 [0.7944, 0.9162]** |
| Faithfulness (`n = 92`, 95% CI) | **0.9181 [0.8651, 0.9626]** | **0.8717 [0.8092, 0.9304]** |
| Gold-chunk recall@5 (`n = 92`) | **0.9565 [0.8935, 0.9830]** (article `1.0000`) | **0.9457** (`87/92`; R0 `0.9239`) |
| Unanswerable refusals (Wilson 95% CI) | **28/28 [0.8794, 1.0000]** | 24/28 [0.6851, 0.9430] (`v4`: 11/28 [0.2357, 0.5759]) |
| Budget stops / unsupported answers | **1/120** / **0/120** | 4/120 / 1/120 (`v4`: 24/120 / 2/120) |
| single_hop / multi_hop / unanswerable strict | 60/68 / 20/24 / 28/28 | 60/68 / 20/24 / 24/28 |
| Cross-family check (`qwen3.6:35b-a3b-q4_K_M`, `$0`) | 30/30 cal; **86.7%** [0.7944, 0.9162], **κ 0.47**, F1 0.8205 | — (v3 answers not persisted) |
| Final pass meter (answer path / incl. judging, cloud-equiv.) | **$0.9577 ($0.0080/q) / $1.3927 ($0.0116/q)** | $1.014 ($0.0084/q) / $1.458 ($0.0121/q) |

How to read the comparison (gate G3): the `final_v5` refusals (`28/28`, Wilson
`[0.8794, 1.0000]`) overlap `final_v3` (`24/28`, `[0.6851, 0.9430]`), so I
make no claim of improvement over `v3`, while both separate from
`final_v4_rerun` (`11/28`, `[0.2357, 0.5759]`). Precision uses *answerable* as
the positive class (actual positives = 92), so it is not "% of shipped answers
right". Both `final_v3` and `final_v5` are now consumed after scoring; any
future change needs another newly sealed set.

How this compares: S3's title prefixes, BM25 fusion, and reranking are a
lightweight relative of [Anthropic's Contextual
Retrieval](https://www.anthropic.com/engineering/contextual-retrieval), which
prepends LLM-written chunk context before embedding and BM25 indexing; this
project adds only article titles. [MiniCheck](https://arxiv.org/abs/2404.10774)
shows that a small trained fact-checker can replace hosted-LLM grounding checks
at much lower cost, an arm not tested here. [Wataoka et
al.](https://arxiv.org/abs/2410.21819) document self-preference and familiarity
bias in LLM judges, so same-family generation, verification, and grading leave
the 0.9091 result an upper bound. No like-for-like published score exists for
this custom question set and agent configuration.

The five figures below are rebuilt from the committed final artifacts
(`reports/final_v3_e2e/`, `reports/retrieval_baseline/`,
`reports/retrieval_sweeps/`); regenerate them with
`uv run python scripts/build_final_figures.py`.

The tournament that chose the retriever: hybrid search edges the plain-vector
baseline, with overlapping intervals.

![Retrieval tournament ladder: final_v3 recall@5 moves from 0.9239 (R0) to 0.9457 (S3), 85→87 of 92 with overlapping Wilson 95% intervals](../assets/projects/01-rag-agent/retrieval_ladder.png){ width="100%" }

The earlier final run, row by row: what it answered, what it refused, and
where each question type landed.

![Final-pass outcome: answer-versus-abstain confusion (80/4/24/12) and per-slice correctness on 120 final_v3 questions](../assets/projects/01-rag-agent/final_outcome.png){ width="100%" }

All three 120-question runs side by side. The sealed run matches the original
score; the same-question rerun shows how much refusals can swing when
questions end in budget stops.

![Comparison across v3, v4 fresh-answer rerun, and fresh sealed v5: F1 0.9091 / 0.8466 / 0.9302 with bootstrap 95% CIs, budget stops 4 / 24 / 1, and unanswerable refusals 24/28 / 11/28 / 28/28 with Wilson 95% CIs](../assets/projects/01-rag-agent/rerun_comparison.png){ width="100%" }

Every row of the earlier final run, classified. Misses are mostly empty
answers, not wrong ones.

![Failure taxonomy of the 120 final rows: 104 correct, 10 empty-answer, 4 budget-terminated, 1 unsupported-claim, 1 retrieval-miss](../assets/projects/01-rag-agent/failure_taxonomy.png){ width="100%" }

Each claim's path through verification: most pass on the first check, a repair
saves some, and the rest are dropped before the answer ships.

![Verify-loop claim accounting: 166 drafted, 16 mechanical fails, 150 judged, 148 supported, 159 accepted, 7 dropped](../assets/projects/01-rag-agent/verify_funnel.png){ width="100%" }

## How I tested the judges

A score is only as good as the judge that produces it, and my first judges were
not good enough. On the 194-label calibration set (Q3a, offline, labels by
construction), the local judge accepted 44.3% of all 194 claims (kappa 0.5464)
and the hosted judge accepted 39.7% of the unsupported claims it saw (kappa
0.6052). I rebuilt the calibration set (`judge_v2`) around one-detail changes
to true claims, the error a lenient judge waves through.

I then hand-labelled 30 judged claims without seeing the judge's labels, and
accepted seven corrections after an audit checked my labels against the cited
passages. After those corrections the judge agreed on all 30 (Wilson 95%
[0.887, 1.0]). The pre-correction labels are not committed. On the committed
147-claim audit, local `qwen2.5:3b` matched 28 of 30 hand labels and agreed
with 95.9% of committed claim labels (kappa 0.92). On `final_v4_rerun` (fresh
answers on the consumed `v3` questions), the same-family replication judge
scored F1 0.8466 vs 0.9091 (`24` budget stops, `11/28` refusals; weak local-3B
read 0.6626, 78.3% agreement / kappa 0.55).

For `final_v5` (120 newly sealed questions, `0/116` sealed-title overlap),
local `qwen3.6:35b-a3b-q4_K_M` (`$0`) first passed calibration against my
labels at 30/30 (`κ = 1.0`, Wilson `[0.8865, 1.0000]`), then re-judged all `83`
answered `final_v5` rows against single-query top-3 retrieval context. Overall
verdict agreement is **86.7%** (`104/120`, Wilson `[0.7944, 0.9162]`) and
answered agreement is **80.7%** (`67/83`, `[0.7096, 0.8777]`, `κ = 0.00`), but
overall Cohen's **`κ = 0.47`** (`0.4711`) misses the pre-set `0.60` gate
(`F1 0.8205 [0.7517, 0.8810]`, `16` disagreements: `12` multi-hop and `4`
single-hop, including `6` claim JSON parse failures across `5` rows). High raw
agreement with a low κ means much of the agreement could be chance when most
verdicts are "correct". Most disagreements are multi-hop, where the second
judge saw a single search's top three passages rather than the context the
agent cited. So while `final_v5` replicates `v3` F1 on a fresh sealed set
(`0.9302` vs `0.9091`), the missed `κ` gate keeps the single-family caveat on
both headlines. The revision history is in DESIGN.md.

## Development history

The numbers in this section come from earlier question sets and configurations.
They explain how the final design was chosen, and they must not be combined
with the final-pass denominators above.

**Tuning baseline (65 questions):** 44 single-hop, 11 multi-hop, 10
unanswerable (expected behavior: abstain). Retrieval is provider-independent
(embeddings only): recall@5 **0.831 (54/65, all tuning questions;
unanswerables counted as misses)** / recall@10 0.846, MRR@5 0.808, against a
0.031 random floor and a **0.677 word-match (lexical) floor**. Word matching is
the fair naive comparator: it uses no model, yet it finds two-thirds of the
answers. Embeddings beat it by **+0.154 recall@5**, which is the measured value
of the index. The chosen configuration (MiniLM, chunks=200, top_k=3, rerank ON)
holds full recall at −65% context cost.

Chunk size turned out not to matter for recall, so the smallest chunks won on
cost:

![Chunk-size sweep on 65 tuning questions: 200/400/800-token chunks tie at recall@5 0.831, so 200 tokens won on context cost](../assets/projects/01-rag-agent/chunk_size_sweep.png){ width="100%" }

**Selected provider:** hosted `kimi-for-coding` wins the 65-question
comparison. Costs are **cloud-equivalent estimates** at the public kimi-k2.8
reference card ($1/Mtok in, $4/Mtok out, cached reads 30%). The key is
membership quota, so these are rate-card equivalents, **never billed amounts**.

| Metric | Selected `kimi-for-coding` (n=65) |
|---|---|
| Failure taxonomy | 46 correct / 17 unsupported-claim / 2 retrieval-miss / 0 format-failure |
| Rubric faithfulness / answer relevance | **0.6209 / 0.6458** (incumbent 0.5504 / 0.5573) |
| Rubric context recall | 0.9636 |
| RAGAS faithfulness (95% CI) | **0.7337 [0.6562, 0.8131]** |
| RAGAS answer relevancy | **0.8602** (small regression from 0.8775) |
| RAGAS context precision / recall | 0.7609 / 0.9826 |
| Refusal accuracy / false abstention / cite-when-expected | 1.0 / 0.0545 / 0.9636 |
| Answer latency p50 / p95 | 25.888 s / 108.836 s |
| Answer-generation cost | $0.000906/query before judge/verify costs |

At this stage retrieval was already comparatively strong on the tuning corpus
(recall@5 0.831 vs 0.031 random), and **generation grounding was the dominant
measured failure mode**. That does not mean retrieval is solved in general. The
selected provider improves rubric faithfulness, answer relevance, and RAGAS
faithfulness; the small RAGAS answer-relevancy regression stays on the record.
Judge and verify costs are additional, and I claim no replacement total
tuning-suite cost. Figures and run records are in
`projects/01-rag-agent/reports/`.

### Earlier gate set

All tuning numbers above come from the 65 tuning questions. An earlier
55-question gate set was written fresh after tuning froze (32 single-hop, 10
multi-hop, 13 unanswerable: the original 15 questions plus 40 gated
expansions, each checked for corpus support, absent terms, and Jaccard
separation). It is scored separately by `evaluate --heldout` without RAGAS and
reported under `metrics.json → detail.heldout`. The selected `kimi-for-coding`
pass keeps 44 of 55 answers correct (0.80, CI [0.69, 0.89]). Operational
retrieval reads recall@5 **0.745**, recall@10 0.764, and MRR@5 0.718 (random
0.055). On the 42 answerable questions, rubric faithfulness is 0.6338 [0.5726,
0.7021], answer relevance 0.7114, and context recall 0.9762; 12 of 13 required
refusals succeed (accuracy 0.92, CI [0.77, 1.0]). The pass meters **241 calls
and $1.950667 cloud-equivalent** under the $3.00 cap, with p50 24.443 s and p95
126.811 s.

The failure taxonomy was the honest headline. Of the 11 failures, 9 retrieved
the relevant article at rank 1 (fetched and cited) yet kept unsupported claims,
one was a top-k demotion (relevant at rank 7, outside the fetch), and none was
a raw retrieval miss. The expansion questions passed an answerability gate, so
their retrieval reads are consistency checks, not stress tests. Generation
grounding, not retrieval, was the bottleneck.

A citation-correctness pass re-answered the sealed set once with claim-level
verify records persisted (`evaluate --citations`, `metrics.json →
detail.heldout_citations`; the headline `detail.heldout` is untouched): 258
claims over 42 verified answers, first-check support 0.903 CI [0.868, 0.938],
16 repaired / 11 dropped. The five unsupported-claim answers were drafted at
0.74 first-check support vs 0.93 for correct ones: the verifier bounds and
repairs, but it does not ground weak drafts. That pass meters 236 calls /
$1.583466 cloud-equivalent.

### Superseded grounding configuration

This pre-S3 configuration added verbatim evidence spans, deterministic
number/date/negation checks, bounded repair, and an evidence gate. Its results
use different question sets and must not be combined with the 65- or
55-question denominators above:

| evaluation | correct | unsupported-claim outcomes | decision |
|---|---:|---:|---|
| frozen 30-question stress re-run | 0.733 [0.567, 0.867] | 5, down from 11 | all no-regression gates passed |
| independent sealed set B (30 questions) | 0.633 [0.467, 0.80] | 9 | overall target passed; unsupported ≤6 and answer-expected ≥0.70 gates failed |

Set C failed because the verifier crashed, not because of answer quality.

The most expensive bug of this phase looked like a reasoning failure. The
answer schema required a citation, so an honest refusal was invalid output, and
on unanswerable questions such as *"What capacity was the Wave Hub marine
energy project off Cornwall designed to host?"* the agent kept searching for a
citation it could never find (about 33M tokens in one stress run). Making "no
answer" a valid output fixed it: all six unanswerable rows in set B were
refused correctly.

## Limits

Results cover 593 capped Wikipedia articles, not noisy enterprise corpora. Both
`final_v3` (read four times) and `final_v5` (read once) are now consumed.

The hybrid-search gain is small. On the promotion run (92 answerable `final_v3`
questions), `S3` moved `recall@5` `0.924` → `0.946` (`85` → `87` of 92) and `all-articles@5`
reached `0.8804`. A paired retrieval-only replay re-ran both retrievers
(`reports/retrieval_r0_vs_s3_mcnemar.json`). It measured S3 at 88/92 recall@5
and 0.891 all-articles@5, one question more than the promotion run on each. On
that replay, recall@5 is not significant (`p = 0.375`; 4 vs 1 discordant; 95%
CI `[−0.011, 0.087]`), and all-articles@5 moves `0.815` → `0.891` (9 vs 2;
`p = 0.065`; CI `[0.011, 0.152]`).

Generation, verification, and primary grading used one model family; the local
`qwen3.6:35b-a3b-q4_K_M` cross-family check reached `86.7%` agreement on
`final_v5` but missed the `κ >= 0.60` gate (`κ = 0.47`), so the single-family
caveat remains.

On `final_v5`, `8` answerable rows still returned empty answers and `1` hit the
tool budget (vs `24` budget stops on `final_v4_rerun`), so refusal and budget
stability across runs remains an open defect. The literal span checks
contributed: in three of those empty answers a claim was dropped because a
digit from a name or title (for example "MAG-24" or "RV-3") was not repeated in
the cited span. The scored runs did not enable the false-rejection diagnostic,
so the logged `0` mechanical false rejections is not a measurement.

## Reproduce

Follow the [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent)
for provider setup and commands. DVC covers corpus preparation, indexing, and
provider-backed evaluation; the original end-to-end pass and fresh-answer rerun
use committed scripts outside DVC.

## Links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent/README.md): results, reproduce instructions, client-facing summary
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent/DESIGN.md): requirements, options considered (ChromaDB vs FAISS, reranking, provider abstraction), SLOs, failure modes
- Interactive report: `projects/01-rag-agent/reports/report.html`

## Data attribution

Corpus text is from Wikipedia (`wikimedia/wikipedia`, dump `20231101.en`),
licensed under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and
[GFDL](https://www.gnu.org/licenses/fdl-1.3.html); content remains the property
of its authors. Corpus preparation is reproducible via
`dvc repro prepare_corpus` in the project directory.
