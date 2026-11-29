# Implementation handoff: grade review corrections (all projects)

Date: 2026-11-27
Designer: Claude Code
Executor: Kimi Code
Status: approved (owner, 2026-11-27)
Source: `collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md` and the 14 Opus reviews it summarizes.

## Objective

Make every public claim match its committed evidence. The 14 reviews found copy that states more than the artifacts support, and a few places where code or docs contradict each other. This round fixes those. It does not run any model, pipeline, or paid call.

## Hard constraints

- No git mutations. Changes stay in the working tree. The owner commits.
- No co-author trailers.
- Do not edit any committed metric value, sealed file, or RL value. `sealed_access.json` and `test_episodes.json` stay byte-identical.
- Do not touch `projects/08-inference-serving/data/bench_run_repeat.json` (gitignored).
- No pipeline reruns, no paid or hosted calls, no new model runs. Where a fix needs a new run, stop and report it instead.
- Any new number must come from a committed script and a committed JSON key. Never type a number into copy that isn't in a committed file.
- Regenerate generated outputs through their scripts. Never hand-edit a registry or a `dvc.lock`.
- If a step needs something outside this list, stop and write `OPEN_QUESTIONS.md` beside this handoff.

## Ordered items

Do them in this order. Each item lists the exact problem and the fix. Keep changes minimal.

### 1. Project 12: false early-stopping claim (highest priority, live copy)
- Problem: copy says every early-stopping-off row worsens validation MAE. `metrics.json` `analysis.ablation_post_freeze_diagnostics` shows that with dropout on, early stopping off improves validation MAE (35.13 → 32.81 with weight decay; 35.21 → 33.36 without).
- Fix: replace with the accurate statement: early stopping helps when dropout is off and hurts when dropout is on, with the four numbers quoted from the key. Locations: `projects/12-tabular-ml-lifecycle/story.yaml` (about lines 192–193, 224, 296–297, 342, 400, and the caption near 484), `README.md` (93–94), `docs/projects/12-tabular-ml-lifecycle.md` (about line 74).
- Also: the seasonal-naive floor is the weakest naive baseline. Add a sentence stating that persistence (lag 1 h) and same-hour-yesterday (lag 24 h) beat it, with their MAEs from the committed data. If those values are not committed, add them as a new analysis key from a script over the committed parquet, not from memory.
- Also: state that the 168-hour block interval rests on 8 blocks.
- Also: docs line 40–41 says permutation importance "agrees"; story says it orders lags differently. Make both say the same thing.

### 2. Project 08: report the re-measure STOP
- Problem: `reports/remeasure_gate.json` verdict is STOP (+20.5% on run 1, +6.0% on run 2, 12.7% disagreement, Ollama 0.40.4 → 0.40.17, co-tenant load). The article says only "an uncommitted repeat observation" (`story.yaml` near line 312).
- Fix: state the STOP verdict, the reason, and what it means for the 8.8 grade on one host. Correct the committed-run date in the copy (gate file says 2026-11-16; raw record says 2026-10-15). Say the gate file was assembled by hand.
- Also: state that the parallel-request setting (`OLLAMA_NUM_PARALLEL`) was not recorded. State that quality is saturated (all cells 1.00, 34–45 tokens) and that tok/s is not like-for-like across tokenizers.
- Do not delete the GSM8K/quant-pair code in this round. Note it as untested and unused in the article.

### 3. Project 01: refusals and label corrections
- Problem: the replication's unanswerable refusals fell from 24/28 to 11/28, with 17 budget stops. The article calls the gap "regeneration variance" and doesn't say the refusal result didn't reproduce. Files: `story.yaml` near 209; `README.md` 256–264; `reports/final_v4_rerun/question_traces_heldout.json`.
- Problem: the headline "30/30 blind" (`README.md` 9, 75, 103; `story.yaml` 2, 154) omits that seven labels were corrected after an audit (`reports/judge_calibration_v2/owner_sample_validated.json`).
- Fix: state both plainly, with the numbers above. Say the pre-correction labels are not committed.
- Also: `data/golden_final_v4.json` has the same 120 questions as v3. Say so, or rename in the copy. Do not rename files.
- Also: fix the duplicated R0 limits bullet (`story.yaml` 210–211); change "proving" to a wording the sample supports (lines 105, 254); move budget-terminated unanswerable rows out of "saying too little" (line 177); define MRR, kappa, and Wilson interval once.

### 4. Project 04: cascade adoption copy
- Problem (verified in `src/nlp_classification/llm_cascade.py:353-359`): adoption requires the bounded test set to improve and the fresh set to hold. Copy says neither test nor fresh labels tune the router (`story.yaml` ~230–231, 329–330).
- Fix: state that test and fresh results gate adoption. Do not change the code.
- Problem: the replication's selection is "transformer", not cascade (`reports/llm_cascade_paired_ci.json`). Short version (`story.yaml` line 3) still says cascade is selected.
- Fix: state the replication reversed the selection, with its validation and fresh numbers from that file.
- Problem: cited files are gitignored (selection.json, fresh_holdout.json, hpo_seeds.json, error_analysis.md). Do not change `.gitignore`. Mark those citations as "local, not committed" in copy and README.
- Problem: calibration numbers (T=0.927; ECE 0.0360 → 0.0227) appear only in `DESIGN.md:115`, and README points to `_meta` keys that don't exist. Fix the pointers. Do not claim the values in copy unless they are in a committed file.
- Also: add one sentence on published AG News results (XLNet ≈95.5% on the full test set) and say the project's subset numbers are not comparable.

### 5. Project 05: docs contradictions
- Problem (verified): `docs/projects/05-ml-pipeline-churn.md:44` says a 25-trial Optuna search selects XGBoost. `data/model_selection.json` has `n_trials: 0` and no valid score. Fix the docs to match the story (no valid trial count exists).
- Problem: the logistic-regression CI (docs line 53) is not in any committed report. Either remove it from docs or state it is not committed.
- Problem: README says `model_family: auto` is the default; `params.yaml` sets `xgboost`. Fix README (`README.md` 161–164). The design diagram still shows logistic regression as the final classifier; fix the diagram's label text only.
- Also: add the simple contract-rule baseline (in `reports/repeated_splits.json`) to the story: the served model beats it in 16 of 20 splits.

### 6. Project 06: anytime and fleet-size copy
- Problem: "reaches best-known level by 10 seconds" (`story.yaml` 271–272; `docs/projects/06-routing-optimization.md` 70–71) omits extra vehicles. Add "with more trucks; vehicles not tracked in this frontier."
- Problem: the fleet limit is not enforced; "every rung is feasible" (`story.yaml` ~141, 296). Add the caveat: some baseline plans exceed the 25-vehicle limit (randomized uses 27 on C101; CW uses 31 on R101).
- Problem: "certified optimal" claims for the small cases (`DESIGN.md:155`; story 171–172, 368; docs 87–88) have no committed evidence. Replace with "solved to optimality in a local run; status not committed" unless a committed file is added.
- Problem: docs line 57 is garbled ("...always with more vehicles published distance references"). Rewrite it. Docs line 47 shows Clarke-Wright vehicle delta as "—"; the metric is +5.79. Fill it.

### 7. Project 03: precision and false-page wording
- Problem: range precision is defined as "alerts inside windows ÷ all alerts" (`story.yaml` 257–258; `README.md` 87). The code counts detected windows. Correct the definition.
- Problem: "about half of pages are false" and "65.3% → 44.7%" (`story.yaml` 21, 142; docs 61) are one minus macro range precision, not a share of pages. Replace with "1 − range precision" or restate.
- Fix: add the page-share numbers as a new analysis key computed by a committed script from `nab_sweep.json` (IF + rolling: 47 of 66 pages outside windows; ensemble: 19 of 35). Do not type them without the key.
- Problem: no benchmark context. Add one sentence: 51.45 is not comparable to the NAB scoreboard (9 series, 30% test spans); cite Wu & Keogh (arXiv 2009.13807) on NAB label quality.
- Problem: the NAB scorer chooses each profile's threshold on the scored test spans (`README.md` 91–97). Add that caveat to `story.yaml` near 164.
- Problem: `README.md` 175 links `reports/figures/nab_tune_surface.html`, which doesn't exist. Remove the link.

### 8. Project 07: baseline label and headline
- Problem (verified in code: the naive forecast uses the `lag_24` column, and reviewer traced a 25-hour offset via `features.py:42,47`): the baseline labelled "same hour yesterday" is not that. Confirm the offset with a short script over the committed `data/features/test.parquet` before changing copy.
- Fix: add a new analysis key with correctly aligned seasonal-naive 24 h and 168 h MAEs, computed from the committed parquet by a committed script. Then restate the headline gain against the correct baseline, and recompute the MASE scale if it uses the misaligned lag.
- Problem: forecast issue time. State that the forecast is issued one hour before the target hour begins (features drop the latest completed hour).
- Problem: captions and titles: the GBM-leads title (`evaluate.py` ~852) is false; the weather title overstates the Manhattan/Queens/Staten Island effect (3.5–8.1%, not 3–11%) and reads causal; the heatmap duplicates another figure. Correct the titles. Regenerate figures through their script.
- Problem: docs line 88 says +34.6%; story 418 says −34.6%. Pick the sign the data gives and make both match.
- Problem: MODEL_CARD line 53 mislabels per-borough MAEs as gbm_tuned; they are gbm_mean.
- Problem: docs line 97 says MAPE −19%; story says −18%. Actual is −18.5%. Use "−18.5%".
- Problem: MODEL_CARD line 76 claims relative error is comparable across boroughs with no evidence. Remove.
- State the gap to published work in one paragraph (graph spatio-temporal models; Chronos-2 zero-shot). Do not run them.

### 9. Project 10: wrong paths and miscalibration wording
- Problem: "predicted spread is about 2× too wide" (`story.yaml` 12, 202, 289, 303, 381; README 157–158). The committed deciles give a range ratio of 3.7 and a std ratio of 2.8. Either state the metric used, or say "about 3–4×".
- Problem: MODEL_CARD line 45 cites `_meta.ci`; the CIs are under `analysis.ci`. README lines 47 and 85 cite `_meta.cuped_multivariate` and `_meta.cost_sensitivity`; those live under `analysis.*`. Fix the paths.
- Problem: README line 52 says "Fleiss variance form"; the code uses the unpooled form. Relabel.
- Problem: the docs' "~30 s" and README's "minutes" disagree and neither was rerun. Remove the timing or cite the committed run time, if one exists.
- Problem: the DQ count "14/14" (docs line 94) is not persisted. Remove or persist it in a new analysis key.

### 10. Project 11: copy contradictions (numbers from committed metrics)
- Problem: `story.yaml` 269–270 says pandas uses the most memory on compute tasks; on groupby sqlite peaks at 992.6 MB against pandas 718.2 MB. Correct.
- Problem: docs 62–64 says parquet IO is "11–18×"; the real range is 6.0–18.0×. The "22–43× on joins, CSV and window" line includes DuckDB read_csv at 15.2×. Correct both.
- Problem: README 111 says pandas CSV warm is 1.17 s; story says 1.16 s; metrics say 1.1648. Use 1.16 s.
- Problem: the story says "identical logical work" (line 145). The pandas tasks read all eight columns; sqlite and the others prune. Replace with an accurate statement and disclose the asymmetry.
- Problem: the parity claim ("match check before timing starts", `story.yaml` 16; "hard gate", README 60, docs 33–34). Do not reword yet. Kimi: trace `src/data_engineering/harness.py` and `cli.py` and report in `OPEN_QUESTIONS.md` whether cross-engine parity is checked in the real run. Do not change copy until that is answered.
- Problem: pandas 2.3 is one major version behind (pandas 3.0 out 2026-01-21), and Polars 2.0 runs streaming by default. State both in the article.

### 11. Project 13: footprint figure and "noise" wording
- Problem: story 223–225 says the footprint figure includes the slim image; it does not. Either add the slim bar from `reports/docker_slim.json` in a new analysis key (no run), or correct the copy. Prefer the figure fix.
- Problem: "not prove these host-specific gaps are noise" (story 191–192) contradicts the slope figure subtitle and docs 81. Make them agree.
- Problem: the latency figure title says "degrades gently to c=16"; native p50 goes from 3.7 to 26.5 ms, about 7×. Correct the title.
- Problem: the ONNX repeat spread is not reported. Add min–max to the table, from committed repeats.
- Do NOT rerun the threading check in this round. Leave the threading confound disclosed in copy: "native is pinned to one thread; ONNX uses the runtime default; the paired comparison is therefore not fully symmetric."

### 12. Project 15: DVC lock and post-hoc labelling
- Problem (verified): `dvc.lock` md5 for `reports/metrics.json` is `3403a7603e61b455649fcf8c9febef8b`; the file's md5 is `331ced1c9385349ea6df4b2a169d18cb`. `dvc.yaml` has no stage for `analyse_gap_by_slice`.
- Fix: do not write into `seal_read`'s output. Have the analysis write to its own file, e.g. `reports/gap_by_slice.json`, with its own DVC stage in `dvc.yaml`, and restore `metrics.json` to its prior analysis-free state with the `analysis` key moved to that file. Then update `dvc.lock` through `dvc` (not by hand). If `dvc` cannot run without a rerun, stop and report.
- Problem: the slice analysis was computed after the sealed read and isn't corrected for multiple comparisons. Say that in the story, MODEL_CARD, and docs.
- Problem: say "statistically tied in the most-sensitive third" (CI includes zero).
- Problem: cite Gallego and van Ryzin (1994) for why a fixed price is hard to beat under known demand and inventory limits.

### 13. Project 02: M5 winner gap and reproduce command
- Fix: add one plain sentence on the gap to the M5 winner (about 0.520 WRMSSE against 0.621 here, roughly 19% worse), noting the winner used the same final window but a different training protocol. Source: Nixtla datasetsforecast M5 docs (`https://nixtlaverse.nixtla.io/datasetsforecast/m5.html.md`).
- Problem: README line 213 offers `dvc repro` for the M5 headline. It doesn't reproduce it. Say DVC covers the synthetic and UCI tracks only, unless a DVC stage is added (not this round).
- Problem: story line 184 repeats the per-origin "beats the floor every time" claim twice. Delete one.
- Problem: README 32 and 172 cite `data_m5/raw/PROVENANCE.md`; the file is `data_m5/PROVENANCE.md`.
- Problem: `src/demand_forecasting/m5_full.py` lines 1 and 8 and `reports_m5_full/metrics.json` `ensemble.rule` use process wording ("wave", "wave-30 screen"). Replace with plain names.

### 14. Projects 09 (stays 9.0)
- Problem: the repeat-stability claim (two hosted passes, 15/15 answers, one step-budget miss each) has no committed records. Either commit the records to `reports/` (copy them from the existing output if they exist locally and are not gitignored), or delete the claim from `story.yaml` (~297, 351, 370) and README (116–129).
- Problem: headline "pass^5 = 17/19 within budget" (`story.yaml` 2): both repeat failures were budget misses. Reword. Background (`story.yaml` 22): clarify that the 60 s deadline was tuned on the hosted model and all seven misses were local tasks.

## Gates

After all edits, run and record exit codes in `collaboration/reviews/20261127-grade-review-all/phase-corrections-gates.md`:

```bash
uv run python scripts/lint_story_language.py
uv run python scripts/check_headline_numbers.py
uv run python scripts/check_docs.py
uv run python scripts/check_short_copy.py --check
uv run python scripts/gen_static_registry.py --check
uv run python scripts/gen_story_short.py --check
uv run python scripts/stamp_metrics_meta.py --check
uv run mkdocs build --strict
git diff --check
```

Also run each project's test suite from its own directory with `-o addopts=""` and `--no-cov`, and record the result per project. Do not treat the repo-wide 80% coverage floor failure from a single-project run as a project failure; note it.

For any generated artifact you changed, regenerate it through its script. Do not hand-edit.

## Report back

For each numbered item: files changed, what changed (one line), gate result, and anything left open or moved to `OPEN_QUESTIONS.md`. List any item you could not complete and why.

## Open questions to resolve in `OPEN_QUESTIONS.md` (do not guess)

- Item 11: whether cross-engine parity is checked in the real run.
- Item 12: whether `dvc` can update the lock without a rerun.
- Item 8: confirm the 25-hour offset with a committed-data script before changing copy.
