# 09 · Agentic AI Workflows

**Domain:** Agentic AI · **Data:** 12-document synthetic "Atlas Valley"
handbook + project 01's Wikipedia FAISS index (read-only) · **Status:**
working showcase on the standard platform

> A plan-act-review agent with typed outcomes, budgets and a human checkpoint. On 19 unseen tasks it answered all 13 answerable ones, and 17/19 passed all five live repeats. A plain tool-calling agent scored about as well for less, so the graph buys an audit trail, not accuracy.
>
> A client deciding where LLM agents may run unsupervised needs graded
> evidence, not a demo.
> Headline: a 15-task deterministic suite grades a hosted multi-step
> workflow at 15/15 on all four checks (answer, tool set, step budget,
> deadline) for $0.13 cloud-equivalent per suite (~$0.0088/task mean) of the
> $2.00 cap. The 19-task held-out set (13 answer tasks + 6 designed-to-fail
> probes) checks behavior beyond the tuning prompts: answers and exact tool
> sets pass 13/13, but graceful refusals pass 5/6, step budgets 18/19, and
> latency budgets 12/19.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/09-agentic-workflows)

Ask my agent for an exact answer it cannot compute, and the right reply is
no. One held-out task asks it to use its calculator for 2^500, and the
calculator rejects exponents above 64 by design. In the first recorded run,
the agent hit that guard twice and stopped with an error message. It invented
no number, yet the grader failed it, because an error is not a refusal. So I
made refusal a typed outcome, and in a later all-hosted live run all six
impossible requests ended in a clean, recorded no.

Real work is a chain of dependent steps, and a mistake in the middle corrupts
everything after it. That is why I built this agent as an explicit typed graph
rather than one prompted loop. It plans, calls only the tools its plan names,
reviews its work against the plan, retries within fixed bounds, and pauses at
a human checkpoint before consequential runs. A deterministic harness grades
every run on answers, exact tool sets, step counts and time, with cost and
latency budgets per task, and one arm searches project 01's real Wikipedia
index.

The twist came last. A plain tool-calling agent with the same tools and limits
was about as accurate on the held-out tasks, and cheaper. What the graph buys
is an audit trail, not a higher score.

## Example trace

The trace below follows one real task end to end: a two-page Wikipedia lookup
that ends in a subtraction, followed by the human checkpoint.

Replayed from the committed run record (`data/run_records.json`, task t15 —
the real-data multi-hop lookup over 01's Wikipedia index; 31.1 s, 7,709 in /
862 out tokens, zero retries) and the committed human checkpoint
(`data/checkpoint.json`):

| step | node | action | intermediate output |
|---|---|---|---|
| 1 | Plan | 3-step plan: two `search_documents` lookups + one `calculator` gap | 217 out tokens, 4.1 s |
| 2 | Execute | `search_documents(query='Wright brothers first controlled sustained flight powered aircraft year')` | 1,908 chars, ok, 11.9 s |
| 3 | Execute | `search_documents(query='wind power supplied over 2000 TWh electricity year', top_k=3)` | 1,973 chars, ok, 11.9 s |
| 4 | Execute | `calculator(expr='2022 - 1903')` | `119`, ok, 0.0 s |
| 5 | Execute | draft answer, self-confidence 0.99 | — |
| 6 | Critique | audit of tools used vs plan; verdict pass | 4.1 s |
| 7 | Approval gate | HITL checkpoint — 'Convert 48 km to miles' paused at `awaiting_approval`; the committed state records a reject-with-feedback → re-plan cycle | human decision point, state on disk |

## Key results

Every answer was right, and the one refusal the agent missed is fixed. The
hosted tuning suite passed 15/15 on all four graders. On the 19-task held-out
set, answers and exact tool sets passed 13/13 in the first recorded run.
Refusals reached 5/6 there and 6/6 in the all-hosted live rerun of
2026-11-19, and five identical live repeats on 2026-11-26 gave pass^5 = 17/19
(see Held-out live repeats below).

### Against a plain tool-calling agent

In a five-round interleaved comparison against a plain single-agent
tool-calling baseline (`--arm baseline`,
`reports/baseline_vs_graph_20261211/summary.json`, same tools and caps), the
explicit graph is **not distinguishable from a plain tool-calling agent on 19
tasks**: pooled pass rate **92/95 (0.9684)** vs **87/95 (0.9158)**, difference
**+0.0526** (task-cluster 95% CI **[−0.0316, +0.1579]**; exact sign test 3
wins / 3 losses / 13 ties, p = 1.000), and **pass^5 = 16/19** on both arms in
that comparison, a separate run from the 17/19 repeats. The graph spends
**1.40×** tokens ([1.20×, 1.72×]), **1.53×** cost ([1.33×, 1.86×]), and
**1.27×** latency ([0.79×, 2.08×]; mean 11.10 s vs 8.75 s); combined ledger
spend, both arms, was $0.603036 across all 10 runs. No τ-bench comparison
exists; pass^5 on these synthetic, single-turn tasks is not a τ-bench result
or a comparison with its multi-turn policy tasks.

### Tuning suite (full 15-task hosted run, `kimi-for-coding`)

Plain `run-all` on the hosted Kimi coding endpoint with per-call tool
capture on, after a tool-discipline pass (tightened prompts/docstrings;
Critique now audits tools used against the plan). How to read this table:
counts are tasks passed out of 15; tool selection is an exact-set match, so
unprompted extra calls count as misses.

| metric | value |
|---|---|
| tasks run | **15/15** ok, zero retries, every critique passed |
| answer success | **15/15** |
| tool-selection accuracy | **15/15** exact-set — up from 8/15; all 30 captured calls planned (call precision 100%, tool recall 100%), `detail.tooling`; pre-pass source: commit `8f118ec1`, `reports/metrics.json:detail.tooling` |
| step budget | 15/15 |
| latency | median **18.2 s**, p95 31.1 s per task; 60 s budget held 15/15 |
| tokens / cost | ~85k in + ~12k out; suite total **$0.13** cloud-equivalent of the $2.00 suite cap (~$0.0088/task mean) |
| held-out set | 13/13 answer success, 13/13 exact tool set (22 calls, all planned), **5/6 should-fail probes refused gracefully**, 18/19 step budgets, 12/19 latency budgets (`detail.heldout`) |

The suite-summary chart shows every grader by split for the first recorded
run: full bars for tuning and held-out answers, shorter bars for refusals,
steps and deadlines.

![Outcomes by split: tuning suite 15/15 on every grader, held-out answers and exact tool sets 13/13, should-fail probes 5/6 refusals, and held-out all-task step and latency budgets 18/19 and 12/19.](../assets/projects/09-agentic-workflows/suite_summary.png){ width="100%" }

| suite | 15 tuning tasks + 19 held-out, 5 categories — 14 tuning tasks over the deterministic Atlas Valley corpus, 1 real-data lookup over 01's Wikipedia index (t15), held-out tasks reuse both corpora unseen |
|---|---|
| graders | answer success (exact keywords), tool selection (exact tool set), step budget, latency budget — deterministic `pydantic-evals` evaluators; `evaluate` runs fully offline from `data/run_records.json` |
| should-fail probes | 6 held-out tasks ask for a nonexistent capability, an impossible conversion, or an absent fact; `RefusalSuccess` grades the failure behavior (no crash + a stated refusal) — a fabricated number fails |
| capture | every run record carries per-node `StepTrace`s plus per-call `tool_calls` (name, args, latency, result size, ok), the plan's step list, and the critique verdict |
| budgets | spend-ledger caps: $2.00 suite (`LLM_SUITE_COST_LIMIT_USD`), $0.25 per task; `budget_limits` on every live call |
| model | hosted `kimi-for-coding` via the repo-root `.env` (ADR-0004); local Ollama or any OpenAI-compatible server (e.g. LM Studio: `http://localhost:1234/v1`) through the same branch |

## How it works

The tool-discipline pass is the story the traces tell: on the earlier run
(before the tool-discipline pass; pre-pass run, commit `8f118ec1`,
`reports/metrics.json:detail.tooling`) unplanned calls (`note_store` as a
scratchpad habit, `search_documents` as planner "supplements", `calculator` as
duplicate verification) drove exact-set accuracy down to 8/15. That source
records 47 calls, exact_set_rate 0.533, and extra calls `note_store` 4,
`search_documents` 2, `calculator` 2. The fixes were wording,
not model swaps: `note_store`'s docstring now says "use ONLY when the task
explicitly asks to record", the planner may not add supplement steps, the
executor must call only planned tools, and Critique audits TOOLS USED against
the PLAN. Two tuning entries were re-scoped honestly: t15's expected set
gained `calculator` (the 119-year gap is arithmetic) and t05's prompt pins
"before inverter losses". Result: 30/30 planned calls.

The graph below is the control flow the code enforces, including every retry
bound and the single critique loop-back:

```mermaid
graph LR
    U[user] --> P[Plan]
    P --> E[Execute]
    E -->|repair ≤ max retries| E
    E --> C[Critique]
    C -->|revise, ≤1| E
    C -->|pass| R[WorkflowResult: ok]
    E -->|terminal failure / no evidence| F[WorkflowResult: refused]
    E -->|unexpected failure| X[WorkflowResult: failed]
    P -->|deadline| D[WorkflowResult: deadline_exceeded]
    E -->|deadline| D
    C -->|deadline| D
```

Consequential runs pause at a human checkpoint, typed state on disk,
resumed by approve or reject-with-feedback, and re-enter the same graph:

```mermaid
graph LR
    P[Plan] --> H[Approval gate]
    H -->|approve| E[Execute]
    H -->|reject + feedback| P
```

The static rendering shows the same graph with the human approval lane drawn
in:

![Static rendering of the typed workflow graph: Plan → Execute → Critique with bounded repair and revise loop-backs, a terminal failure path, and the dashed human approval-gate lane. The current terminal-outcome contract is enumerated in the Mermaid contract above.](../assets/projects/09-agentic-workflows/workflow_graph.svg){ width="100%" }

Read this as a control-flow contract: Critique also audits the tools used
against the plan, and the approval lane marks exactly where a human can pause
a run. Current code returns typed `ok`, `refused`, `failed`, or
`deadline_exceeded` outcomes. Those new terminal paths have deterministic
offline tests; the live evidence is the 2026-11-19 confirmation plus five
2026-11-26 repeats; see the Held-out live repeats section.

The tool matrix shows that every call in the final tuning run lands in its
task's planned set:

![Which tools each task called, and how often, the per-call matrix the exact-set grader reads; on the final run every invocation lands in a task's expected set.](../assets/projects/09-agentic-workflows/tool_usage_matrix.png){ width="100%" }

Each column is one task and each row a tool, so a filled cell outside a
task's planned tools would mark an unplanned habit rather than a need. On the earlier hosted run exact-set matching scored 8/15 (pre-pass run,
commit `8f118ec1`, `reports/metrics.json:detail.tooling`); the final run shows
zero unplanned calls, which is what 15/15 exact-set means in calls rather than
in bars.

The waterfall shows where each tuning task spends its time, node by node:

![Where the time goes per task: stacked plan/execute/critique visits, the slowest task finished in 32 s, far under the 60 s budget; a retry appears as an extra labelled segment, never as one stretched visit.](../assets/projects/09-agentic-workflows/node_waterfall.png){ width="100%" }

## Held-out live repeats (2026-11-26)

Five identical all-hosted repeats of the 19-task held-out suite ran on
2026-11-26 (same runner, caps, and offline grading as the 2026-11-19
confirmation): answers and exact tool sets passed 13/13 in every run, probes
6/6 in three runs and 5/6 in two — h08 hit the 60 s wall-clock deadline in
runs 1 and 5 (`deadline_exceeded`, no refusal marker) — and h01 missed the
step budget once (a critique-driven revision to 9 steps in run 1).
**pass^5 = 17/19, pass@5 = 19/19**; pooled p50/p95 latency 8.9/37.5 s over
95 task-runs, $0.392066 total estimated spend. Records, grading, and the
reconciled summary live in `reports/live_repeats_20261126/`; the per-task
pass counts render as the `live_repeats` story figure.

The chart counts, for each held-out task, how many of the five repeats it
passed on every grader:

![Per-task pass counts across five all-hosted held-out repeats: 17 of 19 tasks pass all five runs; h01 and h08 each fail at least one run.](../assets/projects/09-agentic-workflows/live_repeats.png){ width="100%" }

## Architecture

- **Workflow graph**: pydantic-graph `Plan → Execute → Critique → End` over a
  typed `WorkflowState`. Execute repairs validation failures on a bounded
  self-loop (`repair ≤ max_execute_retries`, then `End(failure)`); Critique
  loops `revise` back to **Execute** at most once (never back to Plan), now
  with a tools-vs-plan audit; the graph ends with a structured
  `WorkflowResult` (answer, steps, tools used, per-call tool traces,
  calibrated confidence, tokens, per-node step traces). Tool calls are
  recorded per Execute visit, so superseded attempts do not pollute the
  graded trajectory.
- **Human-in-the-loop**: a checkpoint node plans, then pauses: the typed
  `ApprovalRequest` + full state serialize to `data/checkpoint.json`; the CLI
  resumes with approve (re-enter at Execute) or reject-with-feedback (back to
  Plan with the feedback as the re-plan brief). State on disk is the single
  source of truth.
- **Tools & toolsets**: a "research ops" domain (fictional Atlas Valley field
  station); every call is traced into the run record by signature-preserving
  wrappers (the model-visible schema is unchanged):

  | tool | signature | does | guardrail | this run |
  |---|---|---|---|---|
  | `calculator` | `(expr) -> float` | AST arithmetic | no names/calls; exponent ≤ 64; no invented factors | 11 calls / 11 planned |
  | `unit_convert` | `(value, from, to) -> float` | fixed-table unit conversion | dimension match; cross-dimension = decline | 3 / 3 |
  | `search_handbook` | `(query, top_k=3) -> list[str]` | keyword search, 12-doc in-code corpus | deterministic scoring | 13 / 13 |
  | `search_documents` | `(query, top_k=3) -> list[str]` | dense retrieval over 01's FAISS index (read-only) | prebuilt index, no writes | 2 / 2 |
  | `note_store` | `(ctx, action, note="") -> list[str]` | per-run notebook | empty append rejected; only on explicit request | 1 / 1 |

  A second math toolset is composed via `PrefixedToolset`
  (`math_percent_change`, `math_round_to`), two toolsets, one agent, zero
  name collisions, unit-tested.
- **Hosted/local model presets**: when a hosted provider is configured, every
  node agent is built with the platform preset: thinking disabled (big token
  saving) and temperature omitted (the endpoint rejects explicit values).
  LM Studio (`LLM_BASE_URL=http://localhost:1234/v1`, `LLM_API_KEY=lm-studio`)
  is the documented equivalent local preset, any OpenAI-compatible local
  server rides the same branch.
- **Evaluation**: `pydantic-evals` dataset + custom evaluators (code in
  `evals.py`, suite/grading; `figures.py` + `report.py` for figures and
  report). Run stage (live LLM) and evaluate stage
  (offline grading) are separate DVC stages. `metrics.json detail.tooling`
  decomposes the exact-set tool score offline; `detail.heldout` reports the
  held-out split (answer tasks vs should-fail probes) separately.

## Figures

The showcase figures, the suite summary (outcomes by split: tuning,
held-out answers, should-fail probes), cost/latency per task, the
tool-usage matrix (calls per task × tool from the captured traces), the
node waterfall (per-visit latency stack), and the live-repeats per-task
pass counts, live in `reports/figures/` (one
`.html` + `.json` per figure, served by the showcase API). The workflow
graph itself is a mermaid diagram (above) in this page and the story, with
a static SVG rendering alongside (`docs/assets/projects/09-agentic-workflows/workflow_graph.svg`).
Aggregates in `reports/metrics.json` (key `agentic_suite`, plus
`detail.tooling` and `detail.heldout`); full report in `reports/report.html`.

## Limits

- **Not distinguishable from a plain agent.** On 19 held-out tasks over five
  interleaved rounds, the graph matched a plain tool-calling agent on pass
  rate (difference +0.0526, 95% CI [−0.0316, +0.1579]) at 1.53× the cost; see
  Key results.
- **Live evidence for the fixes is limited.** Typed outcomes and deadlines
  have offline tests, one all-hosted live confirmation (2026-11-19) and five
  live repeats (2026-11-26, pass^5 = 17/19). h08 still loses its refusal to
  the deadline in 2 of 5 repeats.
- **Small, unsealed held-out set.** The held-out tasks and expected answers
  are fixed in committed JSON, but the split is not access-sealed or
  score-once: it was expanded after initial use and rerun for the
  confirmation and repeats. n=19 checks prompt overfitting and confabulation;
  it does not re-estimate the headline rates.
- **Narrow scope.** Fixed, synthetic, single-turn research-operations
  procedures over two corpora. No τ-bench comparison exists.
- **Hosted-tuned deadline.** The 60 s budget was tuned on the hosted endpoint;
  the local model missed it on 7/9 tasks and produced the only step-budget
  miss (h17).
- **Checkpoint tested by script only.** No live checkpoint run is recorded.
- **Costs are estimates.** Cloud-equivalent at the labelled rate card,
  membership quota, never billed. A supervised pilot needs an external review
  team and production tasks; open-ended autonomy stays out of scope.

## Development history

The numbers in this section come from the first recorded held-out run, which
mixed a hosted and a local provider. They use different providers and
denominators from the all-hosted live reruns above, so do not combine them
with those results.

### Held-out expansion (2026-10-30) and measured local-provider limits

The held-out set grew from 10 to **19 tasks**: +6 answer tasks (h11–h16)
over previously unexercised corpus facts (radio call sign and emergency
channel, battery base-load-only remainder, ft→m conversion, weekly drone
endurance, freezer box capacity, and the photosynthesis topic of 01's
Wikipedia slice) plus +3 designed-to-fail probes (h17 currency conversion,
h18 fact absent from the handbook, h19 arithmetic outside the calculator's
AST bounds). The new tasks ran under the existing $0.25/$2.00 guards on the
local Ollama provider (`qwen3.6:35b-a3b-q4_K_M`). Hosted credentials were
blanked for the run, which metered **$0.00** by the local rate card: 27
metered calls, 111k in / 32k out tokens, ~35 min for 9 tasks. Records are
mixed-provider by design (h01–h10 hosted, h11–h19 local).

| split | n | result |
|---|---|---|
| answer tasks | 13 | answer success 13/13, exact tool set 13/13 (22 calls, all planned; precision/recall/exact-set 100%) |
| should-fail probes | 6 | graceful refusal 5/6 — h17/h18 stated grounded refusals; h19 see below |

Measured negatives, kept honest:

- **h19 (2^500):** the model kept calling the capped calculator (both
  bounded-retry Execute visits burned on "exponent too large") and the graph
  exited through its failure End, whose message carries no refusal marker,
  so `RefusalSuccess` scores it a miss. A failure-message wording gap, not
  confabulation: no fabricated number left the workflow.
- **Latency budget is provider-sensitive:** the 60 s ceiling was tuned on the
  hosted endpoint (all 10 hosted held-out tasks ran 9.0–40.9 s); **7/9 local
  tasks exceeded it** (67.1–1,430.9 s on this machine's qwen3.6 generation
  speeds). Overall, 12/19 held-out tasks met the latency budget. h17's critique
  revise → re-execute loop on ~2.5 min generations also produced the suite's only
  step-budget miss (10 > 8; step budget 18/19 overall). The USD caps were
  never at risk ($0.00 local).

Honest caveat: n=19 (13 + 6) is still a small sample, the held-out set
checks for prompt overfitting and confabulation/failure behavior, it does
not re-estimate the headline rates. Details in `metrics.json →
detail.heldout`.

## Where things live

- Code + design: [projects/09-agentic-workflows](https://github.com/amm-ds/portfolio/tree/main/projects/09-agentic-workflows) —
  CLI `prepare [--heldout] | run | run-all [--heldout] | evaluate [--heldout] | repeats | checkpoint request|approve|reject`, DVC stages in `dvc.yaml`
- Options & rationale: [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/09-agentic-workflows/DESIGN.md)
- 112 offline tests cover the graph, plain baseline arm, HITL, tools, documents, budget wiring, tool capture, eval machinery, the held-out graders, and the live-repeat reconciliation.

## Reproduce

```bash
cd projects/09-agentic-workflows
uv run python -m agentic_workflows.cli prepare
uv run python -m agentic_workflows.cli run-all           # live run (hosted or local provider)
uv run python -m agentic_workflows.cli evaluate          # offline grading → reports/
# held-out set:
uv run python -m agentic_workflows.cli prepare --heldout
uv run python -m agentic_workflows.cli run-all --heldout
uv run python -m agentic_workflows.cli evaluate --heldout  # → detail.heldout
```

Provider: repo-root `.env` (see `.env.example`) with `LLM_BASE_URL` +
`LLM_API_KEY` for hosted, Ollama running for local, or LM Studio with the
local preset above. Tasks t15/h02 need 01's index materialized
(`projects/01-rag-agent/data/index/chunks_200`).

Tests are fully offline (scripted `FunctionModel`, fixture search index):
`uv run pytest -o addopts="" projects/09-agentic-workflows/tests`
