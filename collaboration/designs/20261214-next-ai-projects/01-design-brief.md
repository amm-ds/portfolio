# Design brief: next two AI case studies (Agent Routing, LLM Fine-Tuning)

Date: 2026-12-14
Designer: Claude Code (design sub-agent)
Owner: session owner
Status: approved (all OQ-1–OQ-10 defaults accepted, 2026-12-14)
Related artifacts: `collaboration/designs/20261124-next-experiments/` (E1 = the
reserved `14-llm-finetuning` design), `collaboration/reviews/20261127-grade-review-all/{RUBRIC,CONSOLIDATED}.md`,
`docs/engineering/{repo-conventions,storytelling-guide,statistical-intervals}.md`,
`projects/{01-rag-agent,04-nlp-classification,08-inference-serving,09-agentic-workflows,15-dynamic-pricing-rl}/`

Legend: **[V]** verified in this session (file read, command run, or page
searched on 2026-12-14; sources at the end); **[I]** inference or estimate that
a named gate measures before any full run. No number marked [I] may reach
public copy.

---

## 0. Executive summary

| | **Project A: Agent Routing** | **Project B: LLM Fine-Tuning** |
|---|---|---|
| ID / slug | **`16-agent-routing`** (new, order 16) | **`14-llm-finetuning`** (fills the slot reserved on 2026-11-24) |
| Decision it supports | Which execution plan should each request get (small or large local model, thinking on or off, Python tool, hosted model, or abstain) under a fixed dollar budget? | Can a LoRA-tuned 4B open model replace prompting, a 9× larger local model, and a hosted model for SQL over unseen databases? |
| Data | ≈4,000 code-graded items from 4 public families: MMLU-Pro (MIT), MATH L3–5, MBPP+/HumanEval+ (Apache-2.0), BFCL tool calls incl. irrelevance | Spider 1.0 train → Spider dev (val) → **Spider test, sealed** (released, DB-disjoint); BIRD dev as sealed OOD transfer set (CC BY-SA 4.0) |
| Grader | Deterministic per family (letter match, `math-verify`, sandboxed unit tests, AST tool-call match). No LLM judge anywhere | SQLite execution accuracy (EX) with a parity check against the official evaluator. No LLM judge anywhere |
| Primary metric | **Accuracy at budget B** (B = 25% of always-hosted cost per query) on the sealed test split, operating point frozen on val | **EX on sealed Spider test**, cluster bootstrap by database |
| Proposed system | Calibrated per-arm success predictors + Lagrangian cost-aware selection + abstention; contextual-bandit variant as a secondary arm | Qwen3.5-4B + LoRA SFT (mlx-lm), optional execution-feedback DPO rung |
| Strongest baselines | Best-single / convex-hull "zero router", multi-tier confidence cascade (04-style, generalised), tuned kNN router | Same base with best prompt (retrieved few-shot + self-consistency + execution-repair), same base in thinking mode, untuned Qwen3.6-35B-A3B, hosted reference |
| Ceiling | Per-item oracle (cheapest correct arm) | Pass@8 oracle of the tuned model; published OmniSQL numbers as external SOTA anchor |
| Spend | Hosted ledger cap **$20** (cloud-equivalent), ≈25–35 h local compute [I] | Hosted ledger cap **$5**, ≈30–45 h local compute [I] |
| Main risk | Literature says most routers do not beat "best single model" (LLMRouterBench, Jan 2026) [V]; pre-registered honest-null narrative | Base model may already know Spider (public since 2018, test since 2024) [V]; same-base lift + schema-renaming probe |

Recommended order: **14 first, then 16** (§5).

---

## 1. Portfolio fit and numbering

### 1.1 Why 14 is missing [V]

Project 14 is not archived. It is a **reserved, approved, never-started** slot:

- Owner decision **O6** (2026-11-24) set "14 = fine-tuning, 15 = pricing;
  build 15 first" (`collaboration/designs/20261124-next-experiments/03-implementation-handoff.md:536`).
- The E1 design (`projects/14-llm-finetuning/`, LoRA on Qwen3.5-4B and
  Gemma-4-E4B for grounded-claim verification on MiniCheck C2D/D2C, sealed
  test on LLM-AggreFact) was approved but stopped at **E1-0, owner
  prerequisites**: accept LLM-AggreFact's gated CC BY-ND terms and blind-label
  147 `judge_v2` claims (≈2.5 h) (`03-implementation-handoff.md:283–287,527`;
  `collaboration/ITERATION_TRACKER.md:48`, "E1 ready when owner completes E1-0").
- No `projects/14-*` directory exists; all registries list 01–13 and 15.

### 1.2 Recommended IDs

| Project | ID / slug | Package | Title (card) | Topic | Why |
|---|---|---|---|---|---|
| Fine-Tuning | **`14-llm-finetuning`** | `llm_finetuning` | "LLM Fine-Tuning for Text-to-SQL" | `NLP & Transformers` (beside 04, per O5) | Fills the reserved slot with the reserved slug, so `ITERATION_TRACKER.md` and the 2026-11-24 design stay consistent. The 2026-11-24 E1 design is marked `superseded` by this brief if OQ-1 is accepted. |
| Agent Routing | **`16-agent-routing`** | `agent_routing` | "LLM Agent Routing" | `Agentic AI & LLM` (beside 01, 09) | Next free number. The title says "LLM" so the `/projects` page does not read it as a sibling of `06-routing-optimization` (vehicle routing). |

Do not renumber 15: its slug is in `check_headline_numbers.py`, `staticRegistry.ts`,
`storyShort.ts`, `diagramSpecs.test.ts`, README and docs [V].

### 1.3 Why the earlier E1 task should be replaced (OQ-1)

| Criterion | 2026-11-24 E1 (claim verification) | **This brief: text-to-SQL** |
|---|---|---|
| Owner blockers | Gated licence click + 147 blind labels; stalled 20 days | None (public, ungated downloads) |
| Grader | Human labels (G1) + partly model-labelled set (G2) | Execution against SQLite: code-gradable, zero judge circularity |
| Licence | AggreFact CC BY-ND, eval-only, rows never committed | Spider and BIRD: CC BY-SA 4.0 [V]; ids and per-row scores committable with attribution |
| Overlap with 04 | Binary text classification, the same shape as 04's classifier | Generative structured output graded by execution: a different skill |
| Links to other projects | 01 judge | 11 (SQL engines: SQLite/DuckDB), 08 (local latency and cost per token) |
| Published SOTA anchor | MiniCheck | OmniSQL family on Spider and BIRD [V] |

Claim verification stays a valid later experiment. It is listed in OQ-1 as the alternative.

### 1.4 Differentiation from existing AI projects

| Existing | What it already showed [V] | What 16 adds | What 14 adds |
|---|---|---|---|
| **04 NLP** | DistilBERT/roberta fine-tunes; one binary escalation: max-softmax confidence τ = 0.6 sends low-confidence rows to `kimi-for-coding`; full-test cascade null at n = 6,600 (+0.0018 [−0.0003, +0.0042]) | A multi-arm, multi-task policy that decides **before** generation from query features, prices every arm, chooses paths (thinking, tool), abstains, and is budget-calibrated. 04's τ cascade is generalised into a 3-tier cascade and used as a **baseline**, not the proposal | Decoder LLM + LoRA/DPO, not an encoder with a classification head; generative output graded by execution |
| **08 Inference** | Untuned local serving: p50/p95 latency, tok/s, MLX ≈ 2.9× GGUF, ≈$0.12 per 1M output tokens (electricity, declared 100 W, $0.30/kWh) | Uses 08's measurement convention for per-arm latency and local cost | Same serving harness, applied to a **tuned vs untuned** model: the accuracy-per-second frontier 08 could not measure |
| **09 Agentic** | One hosted model in a pydantic-graph Plan → Execute → Critique loop (not LangGraph, correcting the task prompt); graph vs plain tool agent not distinguishable on 19 tasks (+0.053 [−0.032, +0.158]) at 1.53× cost | Chooses **between** models and plans per request at scale (≈4,000 items, not 19); its tool path is one arm among six | none |
| **01 RAG** | Sealed-set discipline (`final_v5`), single-family judge caveat | Copies the seal pattern; removes the judge entirely | Copies the seal pattern; removes the judge entirely |

---

## 2. Project A: `16-agent-routing`

### 2.1 Problem and real-world decision

A team runs an internal assistant that receives mixed requests: factual
multiple-choice questions, math, short Python functions, and tool calls
against an API catalogue. It has a laptop-class local server, one hosted
frontier model, and a monthly dollar budget. Every request needs a plan:

| Arm | Plan | Cost tier |
|---|---|---|
| `A0` | Abstain ("I cannot answer this reliably") | $0 |
| `A1` | Local small (Qwen3.5-4B), thinking off | lowest |
| `A2` | Local small, thinking on (capped at 1,536 thinking tokens) | low |
| `A3` | Local small + Python execution tool (program-aided; math and code families only, masked elsewhere) | low |
| `A4` | Local large MoE (Qwen3.6-35B-A3B, already on disk [V]), thinking off | medium |
| `A5` | Local large, thinking on | medium (dropped first under the compute rule, §2.6) |
| `A6` | Hosted frontier model (default `kimi-for-coding`, OQ-5) | highest |

The decision is per request and must respect: (1) mean $ per query ≤ B;
(2) a latency guardrail; (3) wrong answers are worse than abstentions in the
selective track. This is "agent routing" in the operational sense: the router
chooses **model × reasoning mode × tool path × abstain**, not only a model.

### 2.2 Data (pinned, licensed, code-gradable)

| Family | Source (pinned HF revision at `prepare`) | Licence | n used [I, fixed by `prepare`] | Grader (deterministic) |
|---|---|---|---|---|
| Knowledge | MMLU-Pro `TIGER-Lab/MMLU-Pro` test | MIT (dataset card and paper) [V] | 1,200 stratified by subject | option-letter extraction with a strict regex; unparseable = wrong |
| Math | Hendrycks MATH test, levels 3–5 | **check at data-card gate** (not verified this session) | 1,200 stratified by level × subject | `math-verify` symbolic equivalence; pinned version |
| Code | MBPP+ and HumanEval+ (EvalPlus) | Apache-2.0 (dataset card) [V] | all ≈540 | EvalPlus base + plus tests in a sandboxed subprocess: no network, CPU and memory limits, 10 s timeout |
| Tools | BFCL non-live: simple, multiple, parallel, **irrelevance** | **check at data-card gate** (`bfcl-eval` licence not confirmed this session) | ≈1,000 | AST match of function name, required args and typed values (vendored checker or `bfcl-eval`, version-pinned); irrelevance = correct iff no call |

**Fallbacks if a licence check fails (OQ-10):** MATH → drop the family and
raise n in the other three (no substitute chosen after seeing data). BFCL →
drop the tool family; keep `A3` for math and code.

**Splits.** Item id → sha256 → stratified assignment within family × difficulty:
**train 40% / val 15% / sealed test 45%** (≈1,800 test items). The test share
is large on purpose: router gains in the literature are a few points, and the
paired SE at n ≈ 1,800 with ≈10% discordance is ≈0.75 pp [I]. Near-duplicate
guard: embedding cosine > 0.95 across splits → the later item is dropped and
logged (critical for MBPP/HumanEval).

**Seal.** `prepare` writes `data/splits.json` (ids only) and
`reports/seal.json` (sha256 of the sorted test ids). Generation runs on test
items, but **grading of test rows is deferred to `seal_read`**: raw test
outputs are stored hashed and unaggregated, and no code path summarises test
correctness before the pre-registration commit. `reports/sealed_access.json`
logs every read with repo-relative paths (01/15 pattern; the old absolute-path
defect P4 must not recur).

**Contamination.** Public benchmarks may be in every model's pretraining data.
Absolute accuracies are therefore not claims about capability; routing claims
are **relative between policies over the same response matrix**, which
contamination shifts equally. Stated once in Limits.

### 2.3 Response matrix design

Every arm answers every item once (temperature 0 where the runtime supports
it; seed and runtime version recorded per row). One row per (item, arm):
`correct`, `input_tokens`, `output_tokens`, `reasoning_tokens`,
`latency_s`, `cost_usd`, `answer_logprob` (when exposed), `runtime`,
`model_id_served`. All policies, including cascades and the oracle, are then
evaluated **counterfactually and exactly** on identical items, so every
comparison is fully paired (RouterBench approach [V]). A cascade's cost is the
sum of every arm it tried.

**Price sheet** (`params.yaml: prices`, each entry with URL and access date):

- Hosted arms: the public rate card of the served model, pinned at E-0.
- Local arms: **market-equivalent price**, meaning the per-token price a
  public inference provider charges for the same open-weights model, pinned
  with URL and date at E-0. This keeps the tiers ordered (small ≪ large ≪
  hosted) and answers "what would this cost if I rented it". If no listing
  exists for a model, use the 08 electricity convention × a declared 10×
  hardware amortisation factor and say so.
- Sensitivity: electricity-only pricing, and hosted price ×0.5 / ×2. The
  verdict is computed on the pinned sheet only.

**Latency.** A 200-item stratified subsample per arm at concurrency 1 fits a
per-arm model `latency = TTFT + output_tokens / tok_s` (08 methodology); the
fitted model prices latency on the rest. Router overhead (embedding call to
local `qwen3-embedding:0.6b` [V] + predictor) is measured and added.

### 2.4 Baseline ladder → proposal → ceiling

Every policy is tuned on **train/val only**, to the same budget B.

| Rung | Policy | What it represents | Tuning |
|---|---|---|---|
| R0 | Random, cost-matched | Floor: random mixture of arms meeting B | mixture weights on val |
| R1 | Always `A1` (cheapest) | "Just use the small model" | none |
| R2 | Always `A6` (hosted) | Quality reference; defines B | none |
| R3 | **Zero router / best single** | Best convex mixture of two single arms at B (RouterBench "zero router"; LLMRouterBench "Best Single") [V] | on val |
| R4 | Family rules | Per-family lookup table of the best arm under B, plus a prompt-length rule | on train, picked on val |
| R5 | **Multi-tier confidence cascade** | Generalises 04: `A1` → `A4` → `A6`, escalate when answer confidence < τ_k (answer-token probability for MC and tools, mean token log-prob otherwise) | τ_1, τ_2 grid on val to meet B |
| R6 | **Tuned kNN router** | Embedding kNN estimate of per-arm success; reported as matching complex learned routers when tuned (Li 2025) [V] | k, distance weighting on val |
| **P1** | **Calibrated predictive router (proposal)** | Per-arm success model p̂_a(x) (LightGBM on query embedding + family + length + structural features; isotonic calibration on val). Choose `argmax_a p̂_a(x) − λ·cost_a(x)`; `A0` when `max_a p̂_a(x) < θ` (selective track only); λ set on val to meet B | λ, θ on val |
| P2 | P1 + one cascade step | P1 may "probe" `A1` first and escalate on low confidence when p̂ is mid-range | on val; ablation |
| P3 | Contextual bandit (LinUCB on embeddings, cost-penalised reward) | Deployment-realistic: learns from the **chosen arm's outcome only** (replay over the train stream), then frozen | α on val; secondary |
| Ceiling | Oracle | Cheapest correct arm per item, `A0` if none | none |

**Pre-registered primary comparator.** The strongest of {R3, R4, R5, R6}
**on val** at budget B becomes "the best baseline" before the sealed read.
Selecting it on val avoids the bias of picking the baseline that did worst on
test.

### 2.5 Metrics, intervals, adoption gates

**Budget.** B = 0.25 × the mean cost per query of `A6` on train + val, in
$ per 1,000 queries, written into `preregistration.json`.

**Primary.** Acc@B: share of sealed test items answered correctly by the
policy at its val-frozen operating point (abstention counts as wrong in this
metric).

**Intervals.** Paired bootstrap over test items, 10,000 resamples, seed 42,
stratified by family, using the shared `portfolio_eval.intervals.paired_bootstrap`
[V], named per `statistical-intervals.md`.

| Gate | Statement | Pass condition |
|---|---|---|
| **G0 Seal** | Test graded once, after `preregistration.json` is committed | access log shows one `seal_read`; seal sha256 matches in 3 places |
| **H1 Win** | P1 beats the best baseline (selected on val) at B | Δ Acc@B ≥ **+2.0 pp** and 95% CI lower bound **> 0** |
| **H2 Value** | P1 retains hosted quality cheaply | Acc@B(P1) ≥ Acc(R2) − **3.0 pp** (CI lower bound of the difference > −5.0 pp) at ≤ 25% of R2's cost |
| **G-cost** | Budget holds out of sample | realised test cost of P1 ≤ **1.10 × B** (fail = P1 fails H1 regardless of accuracy) |
| **G-lat** | No latency regression | modelled p95 latency of P1 ≤ 1.2 × that of the best baseline |

Secondary (reported, not gating): normalised area under the
accuracy–cost curve (RouterBench AIQ / RouteLLM APGR style [V]); cost to reach
R2 accuracy −1 pp; selective track risk–coverage curve and wrong-answer rate
at 90% coverage with `A0`; P3 vs P1 ("price of partial feedback"); per-family
deltas; **leave-one-family-out** (train on 3 families, test on the 4th) vs R3,
which is where published routers tend to collapse [V]; gap to oracle closed.

**Honest outcomes, written down before the read.**

- H1 fails but CI spans zero → "the learned router is not distinguishable
  from the best simple policy", consistent with LLMRouterBench [V]. The
  article's verdict becomes the simple policy, and the story says why.
- R5 (cascade) wins → recorded as the adopted policy; the article explains
  when a cascade beats prediction (cheap probe is informative).
- A family where P1 loses (Δ CI below zero) is reported in Results and
  Limits with its trace; no family is dropped after the read.

### 2.6 Architecture and execution

```text
prepare ──► generate@{A1..A6} ──► grade(train,val) ──► features ──► train_routers ──► preregister ──► seal_read ──► evaluate ──► figures ──► report
   │            (frozen after run;        │                (embeddings,     (R0–R6, P1–P3     (sha256 of        (grade test,      (offline from
   │             resumable JSONL,         │                 deterministic)   on train/val)     params, models,   run all policies  committed rows;
   │             SpendLedger cap)         │                                                    operating points) once; frozen)    byte-identical)
   └── seal.json, splits.json (ids only)  └── test rows stored, NOT graded
```

Modules (`projects/16-agent-routing/src/agent_routing/`): `data.py`
(family loaders, splits, seal), `arms.py` (arm specs, runtime clients for
Ollama/MLX and hosted via `portfolio_core.llm`), `generate.py` (resumable,
idempotent per (item, arm) key), `graders/{mc,math,code_sandbox,toolcall}.py`,
`pricing.py`, `features.py`, `policies/{static,cascade,knn,predictive,bandit,oracle}.py`
(one `Policy` protocol: `decide(item_features) -> Plan`), `simulate.py`
(counterfactual replay over the matrix, cost and latency accounting),
`evaluate.py`, `figures.py`, `cli.py`.

**Committed vs DVC.** Git: `data/splits.json`, `reports/seal.json`,
`reports/matrix_{train,val}.jsonl` and, after the read,
`reports/matrix_test.jsonl` (compact numeric rows, ids only, no item text, a
few MB [I]), `reports/policy_rows_test.jsonl`, `reports/preregistration.json`,
`reports/metrics.json`, `reports/experiment_log.json`, figures. DVC: raw
model outputs, embeddings, router models.

**DVC hygiene (recurring defects N4 and "stale stages").** `generate` and
`seal_read` are `frozen: true` with a comment naming the run commit (15
pattern). `evaluate` reads only committed rows, and a test asserts that it
regenerates `reports/metrics.json` **byte-identically** (the defect in 03, 09,
12, 15). Root `dvc status` must show 0 new stale stages.

**Compute budget [I, measured by smoke gate E-2].** ≈4,000 items. Rough
projection on the M4 Max / 128 GB [V]: `A1` ≈3 h, `A2` ≈12 h, `A3` ≈2 h,
`A4` ≈5 h, `A5` ≈25 h. Rule: if the 50-item-per-arm smoke projects > 36 h of
local wall-clock, drop `A5` first, then cap thinking at 1,024 tokens, then cut
MMLU-Pro and MATH to 900 each. Disk: Qwen3.5-4B shared with 14; Qwen3.6-35B
already cached [V]; 27 GiB free today [V], guard ≥ 15 GiB before downloads.

**Hosted spend.** One provider by default. `SpendLedger` hard cap **$20.00**
cloud-equivalent at the pinned card [V: ledger and rate-card code exist in
`portfolio_core/llm_budget.py`]. Smoke projection on 50 items; stop and
escalate if the projection exceeds $16. Kimi K2-series retirement is reported
for end of December 2026 by one secondary source [V], so every row records
`model_id_served`, and a model change mid-run voids the run (OQ-5).

### 2.7 Offline tests (CI, no network, no MLX)

- Synthetic matrix fixture (seeded, 300 items × 7 arms, known optimum):
  oracle ≥ every policy; cascade cost = sum of tried arms; λ calibration is
  monotone in budget; R3 equals the convex hull of single arms.
- Graders: golden cases per family (letter-parse edge cases, `math-verify`
  equivalences, sandbox timeout / no-network / fork-bomb guard, AST matcher
  including the irrelevance rule).
- Seal guard: no function in `evaluate`/`figures` can read test rows unless
  `preregistration.json` exists and predates the access log entry.
- Reproduction: `evaluate` on committed rows == committed `metrics.json`.
- Socket-blocking fixture for the whole suite; MLX/Ollama/hosted clients are
  protocol fakes. Coverage floor 85% on `src/`.

### 2.8 Storytelling plan (`story.yaml`, `docs/projects/16-agent-routing.md`)

Numbers below are placeholders. Every example is chosen **after** the read,
from committed rows, and named in Protocol.

- **Background hook (scene).** One real test item where the small model
  answered correctly in under a second and the hosted model also answered
  correctly at many times the price, next to one where the small model was
  confidently wrong. "Sending everything to the big model is the easy way to
  be right, and the expensive way." Then the diagram, then the headline Acc@B
  with its interval and the one caveat.
- **Objectives.** The naive approach: "always use the best model", then "use
  04's confidence threshold". Each gate with *why that threshold*.
- **Data.** One item per family with its grader verdict; why the test share
  is 45%; why the test set was generated but left ungraded until the
  pre-registration was committed.
- **EDA.** A finding that became a decision. Candidates: per-family arm
  agreement (how often the small model already wins), thinking-token cost by
  family, and how often `A3` beats `A2` on math.
- **Training (failure → fix beats).**
  1. *The cascade trusts a confident wrong answer* (04's mechanism,
     generalised) → predict success from the query before generating → a
     trace where the cascade stopped at `A1` and P1 went to `A4`.
  2. *A router trained for accuracy overspends* → Lagrangian λ calibrated on
     val to the budget → the val cost curve.
  3. *Thinking is not free and not always useful* → reasoning mode as a
     separate arm → a knowledge item where thinking burned tokens without
     changing the answer.
  4. *Wrong answers cost more than silence* → abstention arm in the
     selective track → the risk–coverage curve.
- **Evaluation ("how could this score lie?").** Picking the baseline after
  seeing test; budget drift out of sample (G-cost); contamination; price-sheet
  dependence (sensitivity table); leave-one-family-out.
- **Results.** Direct verdict, 2–3 behaviours each with a trace, the cost and
  latency sentence, the table, the card.
- **Conclusions.** "If you build a router, first build the zero router and
  the cascade, because …"; Limits; Exact numbers; Measured alternatives;
  Protocol.

**Figures (Plotly, ≤ 3 per section).** (1) Accuracy vs $ per 1,000 queries
for every policy, budget line B, oracle and the single-arm hull (the hero
chart). (2) Paired Δ forest plot, P1 vs each baseline, with CIs. (3) Arm mix
by family for P1 vs R5 (stacked bars). (4) Reliability diagram of p̂ per
arm. (5) Leave-one-family-out bars. (6) Risk–coverage curve.

**Background diagram** (`apps/showcase-web/src/diagrams/agentRoutingPipeline.ts`,
spec id `16-routing-pipeline`): Request → Features (embedding, family,
length) → Per-arm success predictors → Cost-aware choice (λ, budget B,
abstain θ) → seven plan nodes (`A0`–`A6`) → Deterministic grader → Ledger
(cost, latency, outcome). Labels are copy and must match the final system.

**Roadmap cards (draft).** shipped: "Build a seven-arm response matrix";
"Calibrate routers to one budget"; "Grade every answer without a judge";
"Seal and score the test once". next: "Add the tuned SQL adapter as an arm"
(gate: 14 adopted).

---

## 3. Project B: `14-llm-finetuning`

### 3.1 Problem and task

An analytics team wants plain-English questions answered as SQL against
databases the model has never seen. Prompting a small local model gets the
syntax right and the meaning wrong: it picks the wrong join path, the wrong
column, or the wrong aggregation grain. A hosted model fixes much of that,
but sends schemas and questions off the machine. The decision: **can a
LoRA-tuned 4B open model, served locally, match the best prompting of the
same model, a 9× larger local model, and a hosted model, on unseen databases,
at a fraction of the tokens and latency?**

Text-to-SQL is chosen because (a) the grade is execution, so there is no
judge; (b) fine-tuning lift for small models is well documented (OmniSQL
family) [V]; (c) the output is strictly structured, which is where prompting
small models is weakest; and (d) it connects to 11 (SQL engines) and 08
(serving cost). Alternatives are in OQ-1.

### 3.2 Data, licences, splits, leakage

| Role | Data | Licence | Size [V where marked] |
|---|---|---|---|
| Train | Spider 1.0 `train_spider` + `train_others` | CC BY-SA (Spider site / secondary) [V] | 8,659 examples [V] |
| Val (selection, early stopping, prompt choice) | Spider 1.0 dev, 20 DBs | CC BY-SA [V] | 1,034 [V] |
| **Sealed test (primary)** | **Spider 1.0 test** (released by the Spider team [V]), DB-disjoint from train and dev | CC BY-SA | counted at `prepare` |
| **Sealed OOD transfer** | BIRD dev, 11 DBs, with evidence strings | CC BY-SA 4.0 since 2024-06-27 [V] | 1,534 over 11 DBs [V] |
| Forgetting suite | IFEval subset + MMLU-Pro subset (not overlapping 16's sampled ids) | Apache-2.0 / MIT | ≈500 |

**Why not BIRD train.** BIRD's training databases are 20–40 GB depending on
the mirror and compression [V]; the machine has 27 GiB free [V]. BIRD train is
an owner option (OQ-3) if disk is freed; then BIRD dev stays the sealed set
and Spider becomes OOD.

**Leakage controls.**

- `prepare` asserts DB-name and schema-hash disjointness across train, val,
  test and BIRD dev (code check, not a claim).
- Few-shot retrieval for prompted baselines draws only from train.
- Both sealed sets: ids-only `splits.json`, sha256 seal, deferred grading,
  access log, read once.
- **Contamination probe.** Spider has been public since 2018 and its test set
  since 2024 [V]; Qwen3.5 (released 2026-03) [V] may have seen it. Three
  controls: (1) the primary claim is **lift over the same base model**, which
  inherits the same exposure; (2) a verbatim-recall probe: the share of base
  predictions that match the gold SQL string exactly, on dev vs test (a test
  rate far above dev flags memorisation); (3) a **schema-renamed** copy of
  the test set (deterministic renaming of tables and columns in DB, question
  surface forms left as-is, gold SQL rewritten with `sqlglot`), reported as a
  robustness secondary. If lift survives renaming, memorised SQL strings are
  not the explanation.

### 3.3 Baseline ladder → proposal → ceiling

All local arms run in **mlx-lm** with the same serving code, so latency
comparisons are like for like (08 convention: concurrency 1, p50/p95,
tokens/query).

| Rung | Arm | Represents |
|---|---|---|
| F0 | Retrieval floor: nearest train question's SQL with schema-token substitution, no LLM | Trivial floor |
| F1 | Qwen3.5-4B zero-shot, DDL prompt, thinking off | Base model as shipped |
| F2 | **Best prompt** (chosen on val among: 5 retrieved few-shot, sample column values, self-consistency n = 5 with execution-majority vote, one execution-error repair round), thinking off | Strongest same-size prompting: the primary comparator |
| F3 | F2 prompt with **thinking on** (budget 2,048) | "Let it reason" alternative: costs tokens |
| F4 | Qwen3.6-35B-A3B 4-bit (on disk [V]) with the F2 prompt, untuned | "Use a bigger local model" |
| F5 | Hosted reference (default `kimi-for-coding`), F2 prompt, one capped run | Quality reference, not a gate |
| **P1** | **Qwen3.5-4B + LoRA SFT** (rank 16, all linear layers, prompt-masked loss, 2 epochs, checkpoint picked on val EX), thinking off, greedy | Proposal |
| P2 | P1 + execution-feedback **DPO**: sample 8 SQLs per train question from P1, label by execution, pair correct vs incorrect, train with `mlx-lm-lora` DPO (supports DPO) [V] | Post-training rung (ablation; adopted only if it beats P1 on val) |
| P3 | QLoRA (4-bit base) and data-curation ablation (drop train rows whose gold fails or returns empty; dedupe) | Cost and data-quality ablations |
| Ceiling | P1 pass@8 by execution | What a perfect reranker could reach |
| External anchor | OmniSQL-7B 62.6% greedy on BIRD dev (as reported in LuthorSQL); OmniSQL-32B 67.0% majority vote [V] | SOTA gap stated in the article, not re-run (OQ-6) |

### 3.4 Metrics, intervals, adoption gates

**Primary.** Execution accuracy (EX) on sealed Spider test: predicted and
gold result multisets equal (order-sensitive only when gold has `ORDER BY`),
SQLite read-only (`mode=ro`), 30 s timeout, timeout = wrong. A **grader parity
gate** requires 100% agreement with the official Spider evaluator's EX on dev
before anything else runs (13's ONNX-parity pattern).

**Intervals.** Paired **cluster bootstrap by database** (items within a DB are
correlated), 10,000 resamples, seed 42, `portfolio_eval.intervals.cluster_bootstrap` [V].

| Gate | Statement | Pass condition |
|---|---|---|
| **G0 Seal** | Both sealed sets read once after `preregistration.json` is committed | as in 16 |
| **H1 Lift** | Tuning beats the best prompting of the same model | EX(P1) − EX(F2) ≥ **+4.0 pp**, cluster-CI lower bound **> +1.0 pp** |
| **H2 Efficiency** | Tuning buys back reasoning and size | EX(P1) − max(EX(F3), EX(F4)): CI lower bound **> −2.0 pp**, with P1 mean output tokens ≤ ⅓ of F3's and p50 latency ≤ ½ of F4's |
| **H3 Transfer** | No regression on harder, dirtier databases | BIRD dev: EX(P1) − EX(F2) CI lower bound **> −2.0 pp** |
| **H4 Forgetting** | General skills survive if fused | forgetting-suite drop of the fused model ≤ **2.0 pp**; if it fails, ship as an unfused adapter and say so |
| **H5 DPO** (conditional) | P2 adopted only if it beats P1 on val by ≥ 1.0 pp; then H1–H3 are evaluated for P2 and P1 both, P2 primary | decided on val, written into the pre-registration |

Power note [I]: at n ≈ 2,000, ≈15% discordance and a cluster design effect
≈1.5, the CI half-width is ≈2.5 pp, so a +4.0 pp point with a lower bound
> +1.0 pp is detectable but not guaranteed.

**Honest outcomes.** If H1 fails, the article reports that the best prompting
closes the gap. If H2 fails against F4, the article says the bigger untuned
model is still better and quantifies the latency and memory cost of that
choice. If H3 fails, Spider-only tuning overfits Spider style; that is the
lesson, stated in Results.

**Error taxonomy (deterministic).** `sqlglot` AST component match (tables,
joins, WHERE predicates, GROUP BY, aggregates, ORDER/LIMIT) assigns each wrong
prediction to its first differing component. Base vs P1 shift is a figure.
No LLM labels errors.

**Cost and latency (links to 08).** For F1–F4 and P1: tokens per query,
p50/p95 latency, peak memory, $ per 1,000 queries under the 08 electricity
convention and the 16 market-equivalent sheet; hosted F5 at its pinned card.

### 3.5 Architecture and hardware

```text
prepare ──► grader_parity ──► baselines_val ──► train_sft ──► select ──► [dpo_pairs ──► train_dpo] ──► preregister ──► seal_read ──► forgetting ──► serve_bench ──► evaluate ──► figures ──► report
 (pin, DB-disjoint,   (100% vs official   (F0–F4 on val;   (frozen;     (val EX per   (optional rung,         (sha256: params,  (all arms on Spider test +      (08 harness:
  schema serialise,    evaluator on dev)   F5 skipped)       adapters      checkpoint)    frozen)                 adapters, prompts) BIRD dev, once; frozen)          p50/p95, tokens)
  seal ids)
```

- Training: **mlx-lm LoRA** (MIT). Qwen3.5 small models are natively
  multimodal hybrids [V], so smoke gate E-1 confirms mlx-lm loads the text
  path and trains 50 steps. Fallback 1: `Qwen/Qwen3-4B-Instruct-2507`-class
  text-only model (the `qwen3:4b` family is already local [V]). Fallback 2:
  PEFT + TRL on torch MPS.
- DPO: `mlx-lm-lora` (`--train-mode dpo`) [V], behind an optional `[mlx]`
  extra with a `sys_platform == 'darwin'` marker and lazy imports (CI is Linux).
- Hardware: Apple M4 Max, 128 GB unified memory [V]. Qwen3.5-4B in bf16 is
  ≈9 GB of weights [I]; LoRA at sequence ≤ 2,048, batch 4, gradient
  checkpointing should peak at 20–35 GB [I]. Training time ≈4–8 h per SFT run
  [I]; DPO pair generation (≈69k samples) ≈10 h [I]. All measured at E-1; if
  one SFT run projects > 10 h, cut to 1 epoch and sequence 1,536 before
  anything else.
- Disk: 4B base ≈9 GB, Spider ≈1 GB [I], BIRD dev measured at download,
  adapters < 200 MB; Qwen3.6 MLX already cached [V]. Guard ≥ 15 GiB free.
- Artifacts: adapters DVC-local, not published to the Hub (as O11).

Modules (`projects/14-llm-finetuning/src/llm_finetuning/`): `data.py`,
`schema.py` (DDL + sampled values serialisation), `prompts.py`,
`sql_exec.py` (read-only executor, timeout, result-multiset compare),
`parity.py`, `train.py` (mlx-lm wrapper), `dpo.py`, `generate.py`,
`taxonomy.py`, `rename.py` (schema-renaming probe), `serve_bench.py`,
`evaluate.py`, `figures.py`, `cli.py`.

### 3.6 Offline tests

Executor on tiny fixture SQLite DBs built in-test (order sensitivity, NULLs,
duplicates, timeouts, write attempts rejected); parity logic on fixture pairs;
schema renaming round-trip (renamed gold executes to the same result);
DB-disjointness assertion fails on a planted overlap; taxonomy golden cases;
seal guard; `evaluate` byte-identical reproduction; mlx-lm calls behind a
protocol fake; socket blocked. Coverage floor 85%.

### 3.7 Storytelling plan (`story.yaml`, `docs/projects/14-llm-finetuning.md`)

- **Background hook (failure).** A real test question where the base model's
  SQL runs and returns a plausible but wrong answer (for example, counting
  rows of a bridge table instead of distinct entities), next to the tuned
  model's correct query. "Both queries run. Only one answers the question."
  Then the diagram, the headline EX with interval, and the caveat.
- **Objectives.** The naive approach: "prompt harder" and "use a bigger
  model". Each gate with why.
- **Data.** One train item, one test item, one BIRD item with its evidence
  string; why the databases never overlap; why the test set waited.
- **EDA.** Join depth and schema size by split; the share of train golds that
  return empty results (it motivates curation).
- **Training beats.** (1) *Few-shot examples teach format, not join paths* →
  SFT on 8.7k examples. (2) *Thinking fixes some joins at many times the
  tokens* → tuning buys back the tokens (H2). (3) *SFT writes SQL that runs
  but returns the wrong shape* → execution-feedback DPO (if adopted). (4) *A
  tuned model can forget* → forgetting suite and adapter-vs-fused decision.
- **Evaluation.** The grader parity check; contamination and the renaming
  probe; database-clustered intervals.
- **Results.** Verdict, behaviours with traces (taxonomy shift), the cost and
  latency sentence linking to 08, table, card.
- **Conclusions.** "If you fine-tune for structured output, grade by
  execution and keep a same-base prompted rival, because …".

**Figures.** (1) EX ladder with cluster CIs, Spider test and BIRD dev
side by side (hero). (2) EX vs mean output tokens (and p50 latency on hover)
for F1–F5, P1, P2. (3) Error taxonomy shift, base vs tuned. (4) Val EX vs
training step. (5) Forgetting panel.

**Background diagram** (`apps/showcase-web/src/diagrams/finetunePipeline.ts`,
spec id `14-finetune-pipeline`): Spider train → Schema + question prompt →
LoRA SFT (mlx-lm) → [Execution-feedback DPO] → Adapter → SQLite execution
grader → Sealed Spider test / BIRD dev → Serving bench.

**Roadmap cards (draft).** shipped: "Prove the grader matches Spider's";
"Tune a 4B model with LoRA"; "Seal two test sets"; "Measure tokens saved
against thinking". next: "Retrain on BIRD after disk upgrade" (gate: OQ-3).

---

## 4. Shared engineering and showcase integration checklist

Per project, executed by Kimi from the handoff, in this order (15 is the
reference implementation [V]):

| # | Item | Path / command |
|---|---|---|
| 1 | Scaffold | `uv run python scripts/new_project.py 14-llm-finetuning "LLM Fine-Tuning for Text-to-SQL"` (and `16-agent-routing "LLM Agent Routing"`) |
| 2 | Workspace + import-linter | root `pyproject.toml` member; add `llm_finetuning`, `agent_routing` to the independence contract; `[mlx]` darwin-only extra |
| 3 | Data registry | `registry/*.dvc` (`dvc import-url --no-exec`) + `docs/data-registry/<card>.md` + links in `registry/README.md` and `docs/data-registry/index.md` (Spider, BIRD dev, MMLU-Pro, MATH, EvalPlus, BFCL) with licence, revision, sha256 |
| 4 | Pipeline | `dvc.yaml` with frozen run stages commented by commit; `params.yaml` with price sheet, gates, seeds |
| 5 | Ledger and seal | `reports/experiment_log.json` (config_sha256, set_sha256, request_hosts, decision), `reports/seal.json`, `reports/sealed_access.json`, `reports/preregistration.json` (owner commit before `seal_read`) |
| 6 | Metrics | git-first `reports/metrics.json`; `uv run python scripts/stamp_metrics_meta.py` |
| 7 | `portfolio.yaml` | `status: working`, `order: 14` / `16`, `topic` per §1.2; added only after metrics exist (no `planned` skeleton) |
| 8 | `story.yaml` | 8 fixed sections; `short_version` ≤ 280 chars; `key_concepts`; `figure_captions` (≤ 3 per section); roadmap 3–4 shipped + 1–2 next; data section links its card |
| 9 | Docs | `docs/projects/<id>.md` (blockquote = `short_version`; Key results; Limits identical in claim; Development history); rows in `README.md` and `docs/projects/index.md`; `llms.txt` and `docs/llms.txt` |
| 10 | Card copy | `apps/showcase-web/src/lib/cardCopy.ts` `CARD_DOES` / `CARD_ACHIEVES` / `CARD_TAGS` |
| 11 | Generated | `gen_static_registry.py`, `gen_story_short.py`, `gen_route_manifest.py`, `gen_sitemap.py` (never by hand; `--check` each) |
| 12 | Diagram | hand-built spec file + registration in `diagramSpecs.test.ts` mapping |
| 13 | Headline numbers | `_m14()` / `_m16()` extractors in `scripts/check_headline_numbers.py` + `scripts/tests/test_check_headline_numbers.py`; surfaces README, story, docs page |
| 14 | README figures | `scripts/export_readme_figures.py` entry; `check_figure_axes.py`, `check_figure_budget.py` |
| 15 | Glossary | add missing terms to `apps/showcase-web/src/lib/glossary.json` (LoRA, DPO, execution accuracy, router, cascade, abstention, Pareto frontier) |
| 16 | Model card | `MODEL_CARD.md` (14: adapter; 16: router), `DESIGN.md` with alternatives and changelog, README with `## Common errors` |
| 17 | Gates | all AGENTS.md gates, `lint_story_language.py` (0 errors; warnings advisory), `check_diagram_fences.py`, `mkdocs build --strict`, web `npm test && npm run build`; API restart to list the new project |

### 4.1 Rubric map: how each sub-score reaches ≥ 9.2 from day 1

| Sub-score | Design element | Prior defect avoided |
|---|---|---|
| **C** | Clear decision question; full ladder from floor to ceiling; reproduce block near the top | vague baselines |
| **L** | Storytelling guide applied at first draft (I-voice, beats, ≤ 4 numbers per paragraph, one caveat home); no run codes in prose | rewrite cycles of 2026-12-11 |
| **R** | Pre-registered gates with sha256 before one sealed read; paired / cluster bootstrap; val-selected comparator; honest-null text written in advance | unsealed holdouts; `final_v3` read 4× |
| **S** | Article names LLMRouterBench, RouterArena, kNN result, RouteLLM metrics (16) and OmniSQL numbers (14) with URLs and dates, and states the gap | S was the weakest axis (8.8–9.2) across the portfolio |
| **Q** | Typed `Policy` / grader protocols, offline fakes, byte-identical `evaluate`, 85% coverage | N4 non-reproducible `evaluate` stages |
| **T** | mlx-lm / mlx-lm-lora, SpendLedger, DVC frozen stages, model card, parity gates | DVC stale stages; untracked spend |
| **V** | Hero chart = the decision (accuracy–cost frontier; EX ladder); forest plot carries intervals; hand-built diagram fact-checked against the final system | stale auto fences, charts repeating tables |

Judge circularity: **none** in either project; every grade is code.
Traceability: every story number must exist in a committed JSON, and
`check_headline_numbers.py` guards the headline.

---

## 5. Execution order, effort, cost

**Order: 14 → 16.**

1. 14 fills the visible gap in the numbering, needs ≤ $5 hosted, and its
   smoke gate de-risks Qwen3.5-4B on MLX, which 16 reuses as `A1`–`A3`.
2. 16 then reuses the downloaded model, the mlx serving client and the 08
   latency convention. If 14 is adopted, its adapter becomes a later 16 arm
   (roadmap "next" card only, not in scope).

| Phase | 14 | 16 |
|---|---|---|
| Owner decisions → `02`/`03` docs (Claude) | 0.5 day | 0.5 day (can share one handoff cycle) |
| E-0 data and licence gate (downloads, cards, price sheet) | 0.5 day | 0.5 day |
| E-1/E-2 smoke gates (training or generation projection) | 0.5 day | 0.5 day |
| Implementation + tests (Kimi) | 3–4 days | 4–5 days |
| Local compute [I] | 30–45 h | 25–35 h |
| Pre-registration commit (owner) → sealed read | 1 h | 1 h |
| Article, docs, integration, gates | 1.5 days | 1.5 days |
| Hosted cap (cloud-equivalent ledger) | **$5** | **$20** |

Total elapsed ≈ 2.5–3.5 weeks, dominated by overnight compute.

---

## 6. Open questions (recommended defaults first)

| ID | Question | Recommended default | Blocks |
|---|---|---|---|
| **OQ-1** | Fine-tuning task | **Text-to-SQL (this brief)**; mark the 2026-11-24 E1 design superseded. Alternatives: resume claim verification (needs AggreFact click + 147 labels), or BFCL tool-calling (risk: little headroom, Qwen3.5 is already trained for tools) | 14 handoff |
| **OQ-2** | IDs and titles | 14 = `14-llm-finetuning`, 16 = `16-agent-routing`, titles per §1.2 | scaffolding |
| **OQ-3** | BIRD train | No (disk: 27 GiB free vs 20–40 GB); Spider train, BIRD dev as OOD | 14 E-0 |
| **OQ-4** | Base model | Qwen3.5-4B (Apache-2.0); optional Qwen3.5-2B size rung (+≈40% compute) only if smoke time allows | 14 E-1 |
| **OQ-5** | Hosted tiers | One provider: `kimi-for-coding` at the pinned public K2 card (consistent with 01/04/09), cap $20 for 16, $5 for 14. Optional second, cheaper hosted arm (Claude Haiku 5.5, reported at $0.10 / $0.50 per Mtok up to 100K-token prompts by secondary sources [V]; confirm on the official page) with a separate $5 real-spend cap | 16 E-0 |
| **OQ-6** | Re-run OmniSQL-7B locally | No: cite published numbers (≈15 GB download breaches the disk guard) | none |
| **OQ-7** | Gate thresholds | As written in §2.5 and §3.4, fixed now, before any val result | both pre-registrations |
| **OQ-8** | Local price basis for 16 | Market-equivalent sheet; electricity-only as sensitivity | 16 E-0 |
| **OQ-9** | DPO rung in 14 | Include as conditional rung (H5), adopted only on val | 14 E-3 |
| **OQ-10** | Licence fallbacks for MATH and BFCL | If either licence check fails, drop that family and rebalance n (no substitutes chosen after seeing data) | 16 E-0 |

None of these blocks reading the brief. After the owner answers, Claude writes
`02-architecture-proposal.md` (contracts, schemas, failure table) and
`03-implementation-handoff.md` (ordered steps, gates, stop points E-0, E-1,
pre-registration, sealed read).

---

## Sources (searched 2026-12-14)

Routing:
- LLMRouterBench (Jan 2026; 400K+ instances, 21 datasets, 33 models; most routers do not reliably beat Best Single): https://arxiv.org/html/2601.07206
- RouterBench (405k precomputed outcomes; zero-router baseline; AIQ): https://arxiv.org/html/2403.12031v2
- kNN routers match complex learned routers when tuned (Li, May 2025): https://arxiv.org/pdf/2505.12601v1
- RouterArena (ICLR 2026; accuracy, cost, optimality, robustness, latency): https://arxiv.org/html/2510.00202
- RouteLLM (APGR, CPT; strong/weak threshold routing): https://arxiv.org/html/2406.18665v2

Fine-tuning:
- BIRD (CC BY-SA 4.0 since 2024-06-27; 9,428 train / 1,534 dev over 11 DBs; 33.4 GB total): https://bird-bench.github.io
- BIRD train database sizes across mirrors (20.7 GB zip; ≈40 GB extracted): https://huggingface.co/datasets/Chinastark/bird_dataset/tree/main/train, https://huggingface.co/datasets/thanhdath/finer-sql-training-bundle/blob/main/README.md
- Spider 1.0 test set released; leaderboard closed: https://yale-lily.github.io/spider, https://github.com/taoyds/spider
- OmniSQL (OmniSQL-32B 67.0% BIRD dev, majority vote): https://arxiv.org/pdf/2503.02240
- LuthorSQL (OmniSQL-7B 62.6% BIRD dev, greedy, their setup): https://arxiv.org/pdf/2611.17780
- Qwen3.5 small models (0.8B–9B, 2026-03-02, Apache-2.0, hybrid thinking): https://huggingface.co/Qwen/Qwen3.5-2B, https://artificialanalysis.ai/de/articles/qwen3-5-small-models
- mlx-lm-lora (SFT, DPO, ORPO, QAT on MLX): https://github.com/Goekdeniz-Guelmez/mlx-lm-lora, https://pypi.org/project/mlx-lm-lora/

Data licences and pricing:
- MMLU-Pro (MIT): https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/blob/main/README.md
- MBPP+ (Apache-2.0): https://huggingface.co/datasets/evalplus/mbppplus/tree/main
- Kimi K2.6 public card ($0.95 miss / $0.16 hit / $4.00 out per Mtok) and K2 retirement report: https://kimi.com/resources/kimi-k2-6-pricing, https://developer.puter.com/tutorials/kimi-api-pricing/
- Claude Haiku 5.5 pricing (secondary; official page is authority): https://platform.claude.com/docs/en/about-claude/pricing, https://pricepertoken.com/pricing-page/model/anthropic-claude-haiku-5.5

Not verified this session (blocking items at the E-0 data-card gate): Hendrycks
MATH licence, BFCL / `bfcl-eval` licence, mlx-lm text-path support for Qwen3.5
small models (E-1 smoke gate), public per-token listings for Qwen3.5-4B and
Qwen3.6-35B-A3B (E-0 price sheet).
