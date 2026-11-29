# Message for Kimi: plan, then close the post-wave gaps

Date: 2026-11-29
From: Claude Code (reviewer)
To: Kimi Code

## Ask

Read the 14 post-wave re-reviews in this folder (`01-…` to `15-…`, plus `SUMMARY.md`). Write a plan first to `collaboration/reviews/20261128-post-wave-rereview/kimi-gap-plan.md`. Do not start edits until the owner approves that plan.

Goal: every project at 9.0 or above on re-review. Currently only 09 and 15 are there.

## Rules (apply to the whole plan)

- No git mutations. No commits, no pushes. The owner commits.
- No `dvc repro` (any scope), no `seal_read`, no hosted or paid calls, no benchmarks.
- Do not hand-edit `dvc.lock`. Do not restamp `_meta`. Do not change any committed metric, sealed file, or RL value.
- Never touch `projects/08-inference-serving/data/bench_run_repeat.json` (gitignored).
- Any new number in copy must come from a committed JSON key or script output. Regenerate generated files with their scripts.
- Any step that needs a new run, a paid call, or a DVC lock change is listed separately as an owner decision. Do not run it.
- Write `OPEN_QUESTIONS.md` beside the plan for anything blocked.

## Part A: copy and small code fixes (no new run)

**01 RAG (8.4)**
- Fix DVC overlap: `dvc.yaml:49` (`reports/figures`) vs `dvc.yaml:62` (`kimi_generation_comparison.json`). `dvc dag` must work. Do not run `dvc repro`.
- README:43: stop telling readers to run `dvc repro` for the full pipeline.
- Add a method comparison paragraph: Anthropic Contextual Retrieval, MiniCheck, same-family judge bias. Cite each one only after opening the source (`story.yaml:211`, docs:96-97).
- `story.yaml:203, 193`: the v3 budget and refusal pattern is presented as the lesson. Rewrite it using the rerun's 17 budget stops on unanswerable questions.
- Recall denominators: `story.yaml:100` (0.831, 54/65) vs `:105` (0.9636, 53/55). State both denominators.
- docs:23 "calibrated confidence": nothing committed measures calibration. Remove or support.
- `story.yaml:170` "every trace committed": final_v3 answer texts were never saved. Correct.
- docs:183: move the judge audit and rerun paragraph out of the "Superseded" heading.
- Figures `src/rag_agent/figures.py:583, :661`: subtitles cut off, bar labels overlap. Fix layout, re-render. Add a v3 vs rerun comparison figure (no new run).

**02 Demand (8.8)**
- `story.yaml:162`: "rejected on development (+0.0204)" is wrong. That figure is a capped 2,000-series run scored on the test window. On committed selection origins the routed arm beat the champion (screen 0.6922 vs 0.6938). Rewrite the claim to match.
- `README.md:105`: "42,840 hierarchy nodes" → 41,957 valid nodes (`headline_interval.json`).
- "byte-for-byte on any machine" (README:86, :247; story.yaml:125, :214): replace with what was measured (score reproduction to under 1e-6).
- `metrics.json` was edited by hand after the run. `ensemble.rule` now disagrees with `demo_payload.json:226` and `metrics.json:113`. Report the exact disagreement; fix only by regenerating through the script, or state it in copy. Do not hand-edit further.
- docs page: add the pooling-vs-strategy caveat (lines 59-61) and the two rejected challengers.
- `story.yaml:160`: the blend's edge is measured against a noise band built for a different comparison. Correct the comparison or the wording.

**03 Anomaly (8.6)**
- OCSVM: `story.yaml:228` says it keeps its default; `nab_tune.json` shows it adopted at +0.056 over the 0.05 margin. Caption `story.yaml:344` says only IsolationForest clears the margin. Make copy match the artifact.
- Scope: `story.yaml:7, :155` "1,609 alerts on nine series" → 1,545 on nine (1,609 is the 12-series total). `README.md:62` range-F1 0.157 is the 12-series mean; the nine-series value is 0.210.
- State that the recommended ensemble was chosen on the test-span sweep (`DESIGN.md:41`). Validation also agrees at the default point (0.288 vs 0.237).

**04 NLP (8.4)**
- Copy: the cascade threshold is fitted on the bounded 400-row validation split, where 356 of 400 rows (89%) are in the full model's training set (`llm_cascade.py:309-311`). Copy at `story.yaml:224, 411, 486`, `docs:56-63`, `README.md:71-77` says "fitted on validation only". Disclose the overlap, and add a test that asserts disjointness for any future split. The refit itself is in the owner-decision list below.
- Fresh-holdout values other than 0.9529 are only in gitignored `reports/fresh_holdout.json`. Commit them or drop them from copy.
- docs:124: the int8 quality figure (0.9635) is in-sample. Mark it as in-sample.
- docs:119-123, `story.yaml:448-452`: the cost column bills a local model at a rate-card token cost. Relabel or remove the local line.
- Cascade figure (`llm_cascade.py:256-291`): the replication interval is drawn on a 0–1 scale over a committed bar. Fix the axis.

**05 Churn (8.7)**
- Old interval [−485, −343] still shown at `docs/index.md:23-24` and `apps/showcase-web/src/lib/cardCopy.ts:55`. Committed interval is [−508, −353]. Fix both. Remove the duplicated CI clause at root `README.md:54` and `docs/projects/index.md:17`.
- "cost-HPO", "cost-aware HPO", "grid-searched regularization" (README:5, :90, :149; `docs/llms.txt:24`): the served model never had a search. Remove.
- "No valid trial count" → "zero trials" (`docs/projects/05-ml-pipeline-churn.md:44`, `story.yaml:336`).
- Cost figure: add the logistic baseline the headline names; relabel contact-everyone as such, not "naive majority".
- PR figure legend "logreg wave-2" (`evaluate.py:781, :796-808`): fix the label; regenerate from saved predictions, no model run.
- `DESIGN.md:10, :26, :35-37`: update to the current state.

**06 Routing (8.8)**
- Add placement against HGS and PyVRP at `docs/projects/06-routing-optimization.md:97-100`, `story.yaml:316`, `README.md:262`. Also say that the 56 Solomon instances have proven optima for total distance (Pecin et al., INFORMS JoC 2017), and that the SINTEF table ranks fewest vehicles first. Verify the sources first.
- `story.yaml:411`: "shortest published plans" is wrong (fewest vehicles first). Correct the best-known definition.
- `apps/showcase-web/src/lib/cardCopy.ts:57`: "an exact solver certifies small cases only" is stale. Update.
- `story.yaml:21`: "roughly 4 extra trucks" → 3.73 (measured).
- "statuses are not committed" repeats about nine times. Say it once.
- README:40: "five" solvers lists six. README:114: remove the "quieter machine" sentence, which contradicts committed runtimes.
- Small-case numbers (191.8 in 2.9 s, the 0.1 s case, the 1.4 s feasibility proof): either drop the numbers or commit a small status JSON from a local run (about 5 s, no new benchmark).

**07 Mobility (8.4)**
- Cite Chronos-2 (arXiv 2510.15821) at `story.yaml:353`, `docs:102`, `README:190`, and say why published NYC-taxi graph-model results are not comparable.
- The 8.4% and 12.2% gains (168 h) have no intervals. Add `gbm_tuned_vs_168h` and `gbm_xgb_tuned_vs_168h` at `aligned_naive.py:104-107`, and a paired and zone bootstrap block. Re-reads committed files only; no retraining.
- Headline: lead with the same-hour-last-week result (8.4%) or state both. `story.yaml:65`: say the 20% gate was missed, not only the docs and README.
- TemporalNet: the tuned net beats aligned 24 h (5.178 vs 5.504). `story.yaml:379`, `docs:61` say it does not. Correct.
- `README:131`: MAPE gain −18.5% → −18.8% (artifact value).
- Run-ladder figure: stray "mae" legend entry; served bar not highlighted (`evaluate.py:792`). Borough-error title: calls the 25 h lag "persistence" and compares to `gbm_mean` instead of the served model (`evaluate.py:490`). Fix and re-render.

**08 Serving (8.5)**
- Cost claim (docs:92-95) compares against an invented rate card in `params.yaml`. Use dated hosted prices, opened and checked. Note gpt-oss-20b on OpenRouter is cheaper than local ($0.21).
- "Re-aggregate with `report`" (docs:35-36, README:47-50, story:28, :124) overstates: `report` reads precomputed cells. Add a test that rebuilds the 19 cells from the 760 raw records and checks they match. Add concurrency and engine fields to `schemas.py:32-43` for future runs.
- Outside placement (docs:47-48): cite arXiv 2511.05502, vllm-metal v0.28, SiliconBench, after opening each. Say the flat throughput may be Ollama-specific.
- `quality.py` (509 lines): untested and unused. Delete it or add tests. Owner to choose; default delete.
- "Five setups" vs seven builds: docs:7, `story.yaml:2, :166-169`, `storyShort.ts:18`, `cardCopy.ts:28`, `docs/projects/index.md:20`. Make all say seven. Regenerate `storyShort.ts` through its script.
- Latency caption (docs:61) describes throughput: correct it.
- Run-date mismatch (2026-11-16 vs 2026-10-15): note it in docs and README, not only `story.yaml`.
- `params.yaml:37`: "Q8_0 vs 4-bit" → "unrecorded MLX quantization".

**09 Agentic (9.0)**
- `docs/index.md:33-34`: remove "two repeat hosted passes confirming 15/15". No committed record backs it.
- `src/agentic_workflows/report.py:279, :430`: `run_label` hard-coded "legacy recorded run — each task executed once" on all six live grading files. Add a `--run-label` flag and an offline re-grade (no hosted calls).
- `story.yaml:317-318`: ungrammatical sentence. Fix.
- Results section 559 words vs 550 budget: trim.
- docs/projects/09 parentheses at lines 111, 170-172, 189-190: fix nested or sentence-breaking parens.
- `suite_summary`: include the held-out 12/19 latency result. Embed `live_repeats` on the docs page.

**10 Uplift (8.9; report still in progress in its own session, confirm against `10-uplift-experimentation.md` before starting)**
- Headline contradicts the body: `docs/projects/10-uplift-experimentation.md:16` says the response-model ranking is not established. Lines 77-82 say the value advantage is established (CI [−$3,617, −$48]). Only the Qini ranking is open. Make line 16 match.
- Literature copy: UpliftBench finds no detectable Qini alignment (+0.07, CI [−0.03, +0.16]), not "weak". Say that a single-model (S-learner) estimator leads on Hillstrom in that paper. UTBoost's 42,693-row Hillstrom set is the Women-vs-control contrast; say so. Sites: `README.md:211-216`, `MODEL_CARD.md:72-77`, `story.yaml:306-311`, docs `:97-102`.
- Dataset provenance: `_meta.data_contract_sha256` is null because `scripts/stamp_metrics_meta.py:90` looks in `data/raw/`, while the contract is in `data/`. Fix the path in the script (a script fix, not a restamp).
- Docs page: add a Limits section and a Reproduce section.
- Decile figure title (`evaluate.py:765`) says predicted uplift "tracks" the top deciles; the top decile over-predicts about 2.25×. Fix the title. Add the decile chart to the docs page.
- Flaky test `tests/test_models_evaluate.py::test_t_and_x_learners_rank_known_uplift_segment` failed once under load. Confirm it is deterministic, or fix the seed or tolerance.

**11 Data engineering (8.6)**
- Figure bug (`src/data_engineering/figures.py:146-150`): sqlite panel rows are off by one; partitioned_read values sit on the write_parquet row. Index by `tasks.index(t)`, add a test, rebuild with `build-report`, re-export the docs PNG. No benchmark run. Add pandas to the legend. This is the largest single visualization gap.
- Parity: add a test over `reports/metrics.json` that checks the engines agree on the real run's results (reviewer recomputed 39 of 39 matching).
- "Gate" wording for the parity check: `story.yaml:293, :377, :404, :57-58`; docs `:46, :69`; README `:60`; `docs/llms.txt:30`; `DESIGN.md:118, :122`. Replace with the accurate description.
- sqlite file loading: README `:104-105, :116-117, :164`, docs `:23`, `docs/projects/index.md:23` say it dominates sqlite's time. `story.yaml:200-201` says that is not established. Align to the story.
- `apps/showcase-web/src/diagrams/engineBenchmark.ts:24`: 1.17 s → 1.1648 s. Edges at `:92-93` still draw the check before timing. Fix.
- README:195: "four engines tie" on one task is false. Fix.
- Add a Limits and a Reproduce section to the docs page. Name an outside reference point (Polars PDS-H) only after opening its source.

**12 Tabular (8.7)**
- Add an outside reference point in copy (story:12-13, docs:66-67, DESIGN:62-64): Grinsztajn 2022, TabArena, TabPFN-TS. Verify each before citing.
- Pipeline: `analysis.naive_baselines`, the permutation key and `week.n_blocks` have no pipeline stage, so `dvc repro` would delete them. `scripts/analyse_naive_baselines.py` is untracked. Move these into `evaluate`. Owner runs `dvc commit` afterwards.
- `DESIGN.md:33`: "measures the damage" is false. Fix.
- `DESIGN.md:30`: "three lenses agree" fails for temp/atemp (permutation temp 2.75, atemp −0.08). Fix.
- Report the gain against the best naive baseline (lag 24 h, point 40.30).
- The early-stopping sentence repeats about 7 times. Say it once. Training section 551 vs 550 words: trim.
- `model_comparison`: add the stronger lag 24 h and 1 h baselines.
- Cross-project: `features.py:198` still negates the sign, and project 13's `feature_contract.json:64` keeps the old values. Fix both (the sign fix, then regenerate the contract through its script).

**13 Serving (8.7)**
- Stale `dvc.lock` (lines 18 and 37): owner runs `dvc commit` with no rerun, then restamp. Kimi does not edit the lock.
- `reports/report.html` shows old footprint figure and "scheduling noise" text. Regenerate through the report stage.
- `report.py:229, :303` print image parts as a sum ("145 + 983 + 2"). Change to mixed-units wording.
- Copy adds up image parts (`story.yaml:223-229, :385`, caption `:397-399`, docs `:87-88`): state that the parts are in mixed units and do not sum.
- `figures.py:263, :274-277` hardcode "MiB": add a `size_unit` key. `docker_slim.json` missing from the `report` stage deps in `dvc.yaml`: add it.
- SOTA: cite Treelite, lleaves and Triton FIL (verify each). State that the 2 ms p50 is mostly HTTP and JSON overhead, since compiled runtimes report 10–50 µs per row.
- Overclaims: "roughly linear" batch throughput; "native leads every cell" (c=1 repeat ranges overlap); "two largest batch cells" → three; CPU saturation stated as fact in the docs caption.
- Latency chart: log ticks cluttered, linear y-axis hides the 2–4 ms results. Fix the scale.

**15 RL (9.0)**
- Say the price cap binds: B1's 1.30× is the top ladder step and the train grid rises at every step. UB is 1.42% above B1; P1's +1% bar needed RL to capture about 70% of headroom. Fix at `story.yaml:75`, docs `:39-43`, `README.md:39-40`.
- Seed sentence: "Seed-level variance is not measured" is untrue for validation (three seeds span 0.5125–0.5144). Fix at `story.yaml:164`, `README.md:103`, `MODEL_CARD.md:60`, docs `:105`.
- `analyse_gap_by_slice.py:100-104`: the JSON does not label itself post-hoc. Add the label.
- Add a slice figure (no new run; from the committed JSON).
- Add a sentence stating that no matched PPO-vs-tuned-static benchmark exists.

## Part B: owner decisions (do not start without approval)

New runs and cost, each needs owner approval:
- 04: refit τ on the held-out 12k split (~$0.03 hosted). Alternative: disclose only (Part A).
- 06: PyVRP or HGS arm.
- 07: Chronos-2 zero-shot arm.
- 08: quiet-window re-measure.
- 09: single-prompt or plain tool-calling baseline (~$0.39, 5 repeats).
- 10: S-learner arm (CPU, cheap; still a new run).
- 12: TabPFN-TS run.
- 13: thread-matched rerun.

DVC and provenance (owner only):
- 07: `aligned_naive` stage not in `dvc.lock`; the lock pins an old `metrics.json`. Kimi writes the declared output; owner runs `dvc commit`.
- 12, 13: `dvc commit` after the pipeline changes.
- 15: `gap_by_slice.json` is untracked, and the new stage has no lock entry.
- 01: `dvc dag` fix (Part A) may need a lock decision.

## Part C: plan and reporting

1. Write `kimi-gap-plan.md`: group the Part A items by file ownership, so no two groups touch the same file. Shared files: `docs/llms.txt`, `docs/index.md`, `docs/projects/index.md`, root `README.md`, `storyShort.ts`, `cardCopy.ts`. One owner per shared file. Only one agent runs `gen_story_short` and the generators.
2. Owner approves the plan.
3. Work the groups. Run each project's tests, lint, and the repo gates (`ruff`, `mypy`, `lint_story_language.py`, `check_headline_numbers.py`, `check_docs.py`, `check_short_copy.py --check`, `gen_static_registry.py --check`, `gen_story_short.py --check`, `mkdocs build --strict`, `git diff --check`, web `npm test`, `lint`, `build`). Record exit codes.
4. Report per item: done, skipped (reason), or blocked. List changed files, metric keys changed (should be none), and artifacts failing `stamp_metrics_meta --check`.
5. Do not commit or push. When Part A is done, the owner triggers a post-wave re-review again.

Stop and write `OPEN_QUESTIONS.md` if any item needs a new run, a lock change, or a committed metric change.
