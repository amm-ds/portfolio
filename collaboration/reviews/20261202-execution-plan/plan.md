# Execution plan after the 2026-12-01 committed-tree re-review

Date: 2026-12-02
Basis: 14 re-reviews in `collaboration/reviews/20261201-committed-rereview/` (working tree at HEAD `2c23aa20` plus uncommitted edits).
Governing scope: `collaboration/reviews/20261130-committed-rereview/cover-issues-approval.md` (still in force).
Status: REFINED DRAFT. Nothing in this plan has been run. Phase 1 runs only after the owner approves it. Every Phase 2 item needs its own owner yes.

## Changes from draft

Claude checked each item against the reports and the tree (grep of the cited file and line).

Corrected:
1. Status table: 06 is 9.0 by rounding (8.9875). The draft said "by 0.0125", which reads as a margin above 9.0. The tree has 145 `git status` entries, counting this plan's folder.
2. Section 1, item 3 is removed. No `metrics.json` differs from HEAD (`git status` shows none), so `stamp_metrics_meta --check` exiting 0 is expected. Nothing needs a restamp unless a Phase 2 run changes a payload.
3. The Group B hold and owner decision 3 are removed. The 13 `DESIGN.md`, `README.md` and docs edits are attributed to Group B in `20261130-committed-rereview/B-result.md:13-16,48`.
4. 12 `README.md:217` was tied to rerun R2 by mistake. It is a link to a gitignored HTML file (`reports/.gitignore:7`). The fix is an owner force-add (O6).
5. 12 day-block and week-block intervals: the reviewer computed these in memory. The `naive-gain-interval` CLI prints the hourly interval only (`stages.py:648-671`). A1-8 now extends the CLI first, and the copy quotes the values only once the CLI reproduces them.
6. 01 "refusal precision": the phrase is at `story.yaml:170` and docs `:85` only. README `:9`, `:16` and `:109` need a pointer to the definition, not a rename.
7. 15 "ceiling" list: added docs `:63` and `story.yaml:159`.
8. R5 no longer includes a "local `small_case_cp_sat.json` run". The 06 report asks for a rewording, not that run. R9 (new sealed set, cross-family judge) is project 01's ceiling, not 04's.
9. Gate exit codes go to `H-result.md` in this folder, not to the 2026-11-27 round's `phase-corrections-gates.md`.

Dropped or moved out of Phase 1:
- 13 `dockerbuild.py:105-106` MB/MiB: the code already converts du KiB to decimal MB (`dockerbuild.py:101-102`). Only the committed record is mixed, and fixing it needs a Docker rebuild. Moved to R11.
- 05 "restate the logistic comparator as a point-cost comparison": already done (05 report, prior gap 2: "the copy no longer claims an interval it lacks").
- 04 "commit the five untracked files" and 08 "commit `latency_bootstrap.json`": commits are owner-only. These files are in the commit manifest (section 3).
- These edit pipeline outputs, recorded gate outputs, DVC stages or git state, so they need an owner yes (section 5): 05 `serving/meta.json` `NaN`, 05 `naive_majority` key, 05 committing the 2,523 figure, 08 `remeasure_gate.json` wording, 02 `evaluation_metadata.json` hand fix, 02 `evaluate_m5_full` `cache: false`, 03 `nab_page_analysis` outs, 12 html force-add.

Added from the reports (copy, test or figure-only; no runs): 02 banned stale phrases test and themed axes; 03 nine-series interval; 04 docs lead and AURC citation; 01 rerun-comparison whiskers; 07 MAPE win in the transfer subtitle; 08 CLI test, n=40 p95 note and ratio assumption; 10 figure-title tests and bullet move; 11 README reflow; 13 README links to PNGs; 06 per-instance figure (stretch).

Ownership: shared files (root `README.md`, `scripts/export_readme_figures.py`, generated `storyShort.ts`/`staticRegistry.ts`, hand-kept `cardCopy.ts`) move to a central Group H that runs last. See section 2.

## 0. Status

| Project | 11/30 | 12/01 | 9.0+ on working tree |
|---|---|---|---|
| 01 RAG | 8.6 | 8.7 | no |
| 02 Demand | 8.1 | 8.6 | no |
| 03 Anomaly | 8.7 | 9.0 (8.975) | yes, if the two untracked artifacts are committed |
| 04 NLP | 8.5 | 8.7 | no |
| 05 Churn | 8.3 | 8.4 | no |
| 06 Routing | 8.9 | 9.0 (8.9875) | yes, thin; rounds up |
| 07 Mobility | 8.8 | 8.9 | no |
| 08 Serving | 8.7 | 8.9 | no |
| 09 Agentic | 9.1 | 9.1 | yes; this round added a false cap claim |
| 10 Uplift | 8.3 | 8.6 | no |
| 11 Data eng | 8.9 | 9.0 | yes; story tally and caption are stale |
| 12 Tabular | 8.9 | 9.0 | yes; the lag-24 h CI comes from a CLI printout |
| 13 Serving | 8.4 | 8.6 | no |
| 15 RL | 9.1 | 9.2 | yes |

Six of fourteen are at 9.0 or above on the working tree, up from two. Recorded grades remain the owner's decision.

## 1. Rules for every group (from the approval, unchanged)

- No commits, pushes, stashes, checkouts or resets. The owner commits.
- No `dvc repro`, `dvc commit`, `seal_read`, hosted or paid calls, benchmarks, training, refits or Docker builds.
- No edits to any `dvc.lock`, `dvc.yaml`, `params.yaml`, `_meta` block or `metrics.json`. No change to any committed metric, sealed or RL value.
- `sealed_access.json`, `test_episodes.json` and `projects/08-inference-serving/data/bench_run_repeat.json` stay byte-identical to HEAD.
- No edits to the grades report (`collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md`) or to any re-review report.
- Owner-decision exclusions stay unacted: 02 selection rule, 03 NAB lock, 07 `aligned_naive` lock and DVC cycle, 15 `gap_by_slice` lock, 13 `dvc.lock` stale entries, the project 04 `dvc dag` exit 255.
- Edit only files your group owns (section 2). If an item needs another group's file, write the request in your result file and leave the file alone.
- **Regeneration rule.** Before you rebuild any figure, report or payload, copy the target files to the scratchpad. Afterwards, check that only the intended strings or layout changed and that data arrays are unchanged. If any data value moved, copy the originals back and mark the item `blocked` with the diff.
- **PNG rule.** Render only the PNGs you need, by importing `render_png` from `scripts/export_readme_figures.py` (by file path). Do not run its `main()`, because it rewrites every project's PNGs. Look at every PNG you render.
- **Protected-path check** (run at the end of each group; output must be empty):
  `git diff --stat HEAD -- '*dvc.lock' '*dvc.yaml' '*params.yaml' '*metrics.json' '*sealed_access.json' '*test_episodes.json' 'projects/08-inference-serving/data/bench_run_repeat.json'`
  Exception: `projects/02-demand-forecasting/dvc.yaml` and `projects/03-anomaly-detection/dvc.yaml` already differ from HEAD from the earlier round. Their diff must not grow. Save `git diff` of both files before you start and compare at the end.
  Second exception: `collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md` already differs from HEAD (+36 lines from an earlier uncommitted edit). Save its `git diff` before you start and compare at the end; it must not grow. No group edits it.

## 2. File ownership

| Group | Owns (may edit) | Must not edit |
|---|---|---|
| A | `projects/02-demand-forecasting/**`, `docs/projects/02-demand-forecasting.md`, `projects/12-tabular-ml-lifecycle/**`, `docs/projects/12-tabular-ml-lifecycle.md`, `docs/assets/projects/12-tabular-ml-lifecycle/**` | `dvc.yaml`, `params.yaml`, `reports*/metrics.json`, `evaluation_metadata.json`, `headline_interval.json`, `paired_intervals.json`, `catalog_*` |
| B | `projects/13-model-serving/**`, `docs/projects/13-model-serving.md`, `docs/assets/projects/13-model-serving/**`, `projects/15-dynamic-pricing-rl/**`, `docs/projects/15-dynamic-pricing-rl.md`, `docs/assets/projects/15-dynamic-pricing-rl/**`, `scripts/check_headline_numbers.py` | 15 `reports/{metrics,test_episodes,sealed_access,gap_by_slice,baselines_val}.json`, 13 `reports/*.json` records |
| C | `projects/03-anomaly-detection/**`, `docs/projects/03-anomaly-detection.md`, `projects/04-nlp-classification/**`, `docs/projects/04-nlp-classification.md` | 03 `dvc.yaml`, `reports/*.json` except as noted in C2; 04 `reports/**` |
| D | `projects/01-rag-agent/**`, `docs/projects/01-rag-agent.md`, `docs/assets/projects/01-rag-agent/**`, `docs/assets/readme/rag-retrieval-ladder.png`, `projects/10-uplift-experimentation/**`, `docs/projects/10-uplift-experimentation.md`, `docs/assets/projects/10-uplift-experimentation/**` | 01 `dvc.yaml`, `reports/**/*.json` except `reports/figures/*`; 10 `reports/metrics.json` |
| E | `projects/06-routing-optimization/**`, `docs/projects/06-routing-optimization.md`, `apps/showcase-web/scripts/mermaid-to-flow.mjs`, `apps/showcase-web/src/diagrams/auto/06-routing-optimization-4.ts`, `projects/11-data-engineering/**`, `docs/projects/11-data-engineering.md`, `docs/assets/projects/11-data-engineering/**` | 06 `reports/{metrics,solutions}.json`; 11 `reports/metrics.json`, raw results |
| F | `projects/07-open-data-mobility/**`, `docs/projects/07-open-data-mobility.md`, `docs/assets/projects/07-open-data-mobility/**`, `projects/08-inference-serving/**`, `docs/projects/08-inference-serving.md`, `docs/assets/projects/08-inference-serving/**` | 07 `reports/*.json` except `reports/figures/*`, `predictions.parquet`; 08 `data/**`, `reports/metrics.json`, `reports/remeasure_gate.json`, `reports/latency_bootstrap.json` |
| G | `projects/05-ml-pipeline-churn/**`, `docs/projects/05-ml-pipeline-churn.md`, `projects/09-agentic-workflows/**`, `docs/projects/09-agentic-workflows.md`, `docs/assets/projects/09-agentic-workflows/**` | 05 `reports/**`, `data/**`; 09 `reports/**/*.json`, `collaboration/reviews/20261118-live-confirmation/**` (read only) |
| H (central, last) | root `README.md`, `scripts/export_readme_figures.py`, `apps/showcase-web/src/lib/{storyShort,staticRegistry,cardCopy}.ts`, `collaboration/reviews/20261202-execution-plan/H-result.md` | everything a group owns |

Each group also writes its own `collaboration/reviews/20261202-execution-plan/<group>-result.md`.

A group may edit `short_version` in a story only where an item says so. It must list each such change in its result file, because Group H syncs the generated and hand-kept card copy.

## 3. Commit manifest (owner commits; listed here so nothing is cited before it lands)

These untracked files back scores or cited copy. None is gitignored (each was checked with `git status`). The owner should commit each in the same change as the copy that cites it:
- `projects/02-demand-forecasting/reports_m5_full/paired_intervals.json`
- `projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.{html,json}`
- `projects/03-anomaly-detection/reports/nab_ensemble_bootstrap.json`
- `projects/03-anomaly-detection/reports/figures/nab_page_shares.json`
- `projects/04-nlp-classification/reports/hpo_selection_summary.json`
- `projects/04-nlp-classification/reports/figures/confusion_matrix_full_data.json`
- `docs/assets/projects/04-nlp-classification/{confusion_matrix_full_data,llm_cascade_comparison,scale_ladder}.png`
- `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png`
- `projects/08-inference-serving/reports/latency_bootstrap.json`
- `projects/10-uplift-experimentation/scripts/rebuild_committed_figures.py`

Phase 1 adds new files: 13 PNGs and its test, 08 `toks_per_s.png`, and new test files. Group H appends every new untracked file to this list in `H-result.md`, with the `git check-ignore` exit code for each (1 = not ignored).

Keep local only: `catalog_forecasts.parquet` (`.gitignore:29` ignores `*.parquet`).

## 4. Phase 1 (approved by the owner on 2026-12-02; no runs except the two named below)

Approved runs, by name only: A2-8's read-only `naive-gain-interval` CLI, and C1-2's `nab-page-analysis` CLI. Nothing else runs.

Run the groups in this order: A, B, C, D, E, F, G, then H. Inside a group, do code before regeneration, regeneration before PNG rendering, and PNGs before the copy that cites them. Each item ends with **Done when**.

### Group A (02 + 12)

- **A1-1 (02) Fix the provenance writer at the source.** In `src/demand_forecasting/m5_full.py:1627`, make `provenance_ref` point to `data_m5/PROVENANCE.md`. Add a unit test for the writer's path. Keep the `.replace()` at `m5_full_report.py:224` and add a comment that it stays until the owner re-runs `evaluate-m5-full` (O1). Do not edit `evaluation_metadata.json`. **Done when:** the new test passes and `evaluation_metadata.json` is byte-identical to HEAD.
- **A1-2 (02) Figure text.**
  - `m5_full_candidate_ranking`: the subtitle explains the whisker ("whisker: node-bootstrap 95% CI of the blend level; other bars have none"). Use the same words in the caption at `story.yaml:244`.
  - `m5_full_selection_origins` (`m5_full_figures.py:310` area): the subtitle says "best single on test" for `lgbm_pool_store`.
  - Theme the tick, grid and line colours on `m5_full_pooling_panel` `xaxis2` and `m5_full_sample_series` `xaxis2`, and the title fonts on `xaxis3`/`yaxis3`.
  - Regenerate with `uv run python -m demand_forecasting.cli build-figures-m5-full`.
  - **Done when:** the four figure JSONs carry the new strings and colours, and every `x`/`y`/`error_y` array is unchanged (regeneration rule).
- **A1-3 (02) Report heading.** Change `m5_full_report.py:418` "Figure: wave-32 catalog curves" to a label that names the E9 0.6211 blend and the carried-over members. Rebuild with `build-report-m5-full`, after A1-2. **Done when:** `grep -c "wave-32 catalog curves" reports_m5_full/report.html` is 0, and `test_served_report_html_has_current_protocol_and_e9_curves` passes.
- **A1-4 (02) Demo payload provenance.** Reword `curve_provenance` in `m5_full_payload.py:339-341` to match the carried-over note in `catalog_meta.json`. Regenerate with `demo-payload-m5-full`. **Done when:** the only diff in `demo_payload.json` is the `curve_provenance` string. If anything else changes, restore the file and mark the item blocked.
- **A1-5 (02) Limit lines.** `README.md:151-153` and docs `:79` deny the paired interval. Reword both: "the vs-floor gap's paired interval is in `paired_intervals.json`; the edge over `lgbm_pool_store` has none". Add both old phrases to `tests/test_readme_numbers.py` as banned stale phrases. **Done when:** a grep for "has no paired" and "no paired bootstrap CI" on the README and docs page returns nothing, and the test passes.
- **A1-6 (02) Manifest techniques.** In `portfolio.yaml:4-10`, remove PyTorch, Optuna, conformal bands and MinT, or tag each as synthetic/UCI-track, so the list matches the presented M5 track. **Done when:** no listed technique is one the M5 copy says is absent, unless it is tagged. Note for H: `staticRegistry.ts` must be regenerated.
- **A2-7 (12) Ablation number.** At `story.yaml:361-362`, change "their `23.4` test score" to "their `23.4` and `23.6` test scores". These are the committed 23.441 and 23.571. **Done when:** the grep shows the new text.
- **A2-8 (12) Day-block and week-block intervals.**
  - Extend `naive_gain_interval_core` (`stages.py:648`) to also return the day-block and week-block intervals. Use the same helpers and seed offsets as `stages.py:466-495`.
  - Add a test.
  - Run the project's `naive-gain-interval` CLI command (`cli.py:117`). It is read-only and loads local `data/features_test.parquet` and `data/models/lightgbm.pkl`. **Approved by the owner by name, 2026-12-02.** It is the one permitted run in Group A.
  - Only if it prints hourly [35.99, 44.80], day [29.70, 52.29] and week [33.04, 47.09] (8 blocks): add the day and week intervals to `story.yaml:252-255`, `README.md:89-91` and docs `:80-82`. Keep the existing wording that the values come from the CLI and are not yet in committed `metrics.json`.
  - **Done when:** the CLI output is pasted in the result file and the copy matches it. If the local data is missing or the values differ, mark the item blocked and change no copy.

**Group A gates:**
- `uv run ruff check projects/02-demand-forecasting projects/12-tabular-ml-lifecycle`
- `uv run ruff format --check` on the same two directories
- `uv run mypy projects/02-demand-forecasting/src projects/12-tabular-ml-lifecycle/src`
- `uv run pytest projects/02-demand-forecasting projects/12-tabular-ml-lifecycle -q -o addopts="" -p no:cacheprovider`
- `uv run python scripts/lint_story_language.py`
- `uv run python scripts/check_headline_numbers.py --check`
- `uv run python scripts/check_docs.py`
- the protected-path check

### Group B (13 + 15 + `scripts/check_headline_numbers.py`)

- **B1-1 (13) Service docstring.** `src/model_serving/service/__init__.py:1-5` should describe the v2 LightGBM native backend and ONNX, with no "champion MLP" and no torch. **Done when:** `grep -n "MLP\|torch"` on that file returns nothing.
- **B1-2 (13) DESIGN text.** `DESIGN.md:85-86`: the slim image is ONNX-only, and the full image differs by lightgbm, not torch. **Done when:** the grep shows no claim that the full image carries torch.
- **B1-3 (13) Prose-to-metrics test.** Add `tests/test_readme_numbers.py`, modelled on project 02's test of the same name. Read the values from `reports/metrics.json` and the docker JSONs, not from literals. Check that README, DESIGN and `docs/projects/13-model-serving.md` quote the reproduction MAE 23.7636, the parity 2.65e-4 / 6.79e-3, and the images 1,060 / 292 MB. **Done when:** the test passes and its assertions read from the committed files.
- **B1-4 (13) PNGs for the two figures without them.**
  - Render `backend_comparison_slope.png` and `batch_throughput_curve.png` into `docs/assets/projects/13-model-serving/` (PNG rule).
  - Embed both in the docs page with alt text.
  - Change the README figure table (`README.md:132-139`) to link the PNGs and the docs page. The JSON specs can stay as secondary links.
  - **Done when:** both PNGs exist and were viewed, and `check_docs.py` passes. Note for H: add both stems to `DOCS_FIGURES`.
- **B2-5 (15) Headline gate covers the docs page.** Add `"//docs/projects/15-dynamic-pricing-rl.md"` to the 15 claim's `surfaces` (`scripts/check_headline_numbers.py:310`). Project 04 uses the same pattern at `:370`. **Done when:** `check_headline_numbers.py --check` exits 0 with 0 findings.
- **B2-6 (15) B2 grid corner.** Next to the B1 cap sentence (`story.yaml:75`, `README.md:40-41`, docs `:41-42`), add one clause: B2's tuned optimum (behind 20%, ahead 5%) sits at a grid corner, so B2 may be under-tuned. First confirm the values in `reports/baselines_val.json` `train.best_b2` and the grid bounds in `params.yaml`. **Done when:** the clause is on all three surfaces and the values match.
- **B2-7 (15) Slice figure.**
  - In `src/dynamic_pricing/figures.py:273`, give `gap_by_slice` a tighter range, about [-0.025, 0.005], that still contains zero and every interval. Do not change the shared `_padded_range` default, which `:87` also uses.
  - Render `|ε|` in the labels at `:232-234`.
  - Regenerate with `uv run python -m dynamic_pricing.cli figures` (from the project directory). This rebuilds figures without evaluating any policy (`cli.py:82-85`).
  - Re-render `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png`.
  - **Done when:** sha256 of `reports/{metrics,test_episodes,sealed_access,gap_by_slice}.json` is unchanged; only `reports/figures/*` and `report.html` changed; other figures' data arrays are unchanged; the PNG was viewed.
- **B2-8 (15) "Ceiling" wording.**
  - Rename the table row to "UB — expected-profit bound" at `README.md:55`, `story.yaml:115` and docs `:63`.
  - Reword "ceiling" at `story.yaml:128,141,159,202,224` and the heading at `DESIGN.md:33`.
  - Keep `story.yaml:168` ("not a per-episode ceiling").
  - **Done when:** `grep -ni ceiling` on these surfaces returns only `story.yaml:168`.

**Group B gates:**
- `uv run ruff check projects/13-model-serving projects/15-dynamic-pricing-rl scripts/check_headline_numbers.py`
- `uv run ruff format --check` on the same paths
- `uv run mypy projects/13-model-serving/src projects/15-dynamic-pricing-rl/src`
- `uv run pytest projects/13-model-serving projects/15-dynamic-pricing-rl scripts/tests -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- the protected-path check, plus sha256 of `projects/15-dynamic-pricing-rl/reports/{sealed_access,test_episodes}.json` against HEAD (`git show HEAD:<path> | shasum -a 256`)

### Group C (03 + 04)

- **C1-1 (03) Prevalence floor at the headline.** Add "against a ≈0.23 test-span prevalence floor" next to PR-AUC 0.527 at `README.md:60-62`, at `story.yaml:7` (section body, not `short_version`), and beside the results table at docs `:33-36`. **Done when:** all three sites carry the floor.
- **C1-2 (03) Producer for the bootstrap.** Call `write_ensemble_bootstrap()` (`nab_page_analysis.py:217`) from `cli nab-page-analysis` (`cli.py:225-232`). Extend the CLI test. Run `uv run python -m anomaly_detection.cli nab-page-analysis` once. Do not edit `dvc.yaml` (O3). **Approved by the owner by name, 2026-12-02.** It is the one permitted run in Group C. **Done when:** sha256 of `reports/nab_page_analysis.json`, `reports/nab_ensemble_bootstrap.json` and `reports/figures/nab_page_shares.json` is the same before and after the run, and the test passes.
- **C1-3 (03) Nine-series interval.** Next to the 12-series Δrange-F1 interval (`README.md:115-118`, `story.yaml:161`, docs `:99`), add the nine-series value +0.194 [+0.002, +0.377] from `nab_ensemble_bootstrap.json`, and say that its lower bound nearly touches zero. **Done when:** the values match the file on all three surfaces.
- **C2-4 (04) Calibration claims.**
  - Remove `README.md:323-324` ("cuts ECE by 37%") and docs `:109-111`.
  - Reword the `story.yaml:499-500` key concept so it defines ECE without claiming a cut.
  - Mark `DESIGN.md:113-114` as a local result with no committed artifact and no claim.
  - **Done when:** `grep -n "cuts ECE\|cut this error\|cuts selected-model"` on README, docs and story returns nothing.
- **C2-5 (04) Scaling points.** Replace the 24/250 → 15/250 → 14/250 points at `README.md:222` and docs `:112-114` with the story's committed 25/250 → 14/250 wording. **Done when:** `grep -n "24/250\|15/250"` returns nothing on README and docs.
- **C2-6 (04) Router description.** `story.yaml:457-461` and the `:495-496` key concept still describe the keyword-first router. Reword them to the selected cascade, which gates on full-data transformer softmax (`story.yaml:209-211`). **Done when:** "Keyword-first router" is gone, or is explicitly labelled as an earlier baseline with no committed evidence.
- **C2-7 (04) Silent skip.** In `tests/test_evaluate.py:185-192`, when `hpo_seeds.json` is absent, assert that `hpo_selection_summary.json` exists instead of skipping silently. **Done when:** the test passes and the result file quotes the assert line.
- **C2-8 (04) Lead and AURC.**
  - Reword docs `:8` so it says the decision flips on re-run even though the divergence is within the 0.003 tolerance.
  - Add one sentence where τ is justified that cites `reports/risk_coverage/metrics.json` (AURC 0.0068, CI [0.0037, 0.0106]). Read the values from the file first.
  - **Done when:** both edits are in place and the values match the file.

**Group C gates:**
- ruff check, ruff format --check and mypy on `projects/03-anomaly-detection` and `projects/04-nlp-classification`
- `uv run pytest projects/03-anomaly-detection projects/04-nlp-classification -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- the protected-path check, with the 03 `dvc.yaml` diff unchanged

### Group D (01 + 10)

- **D1-1 (01) Precision wording.**
  - Replace "refusal precision" at `story.yaml:170` and docs `:85` with wording that says how rarely an unanswerable question escaped a clean refusal (4 of 84 positives). Keep the "not % of shipped answers right" clause.
  - Add a short pointer to that definition at `README.md:9`, `:16` and `:109`.
  - **Done when:** "refusal precision" is gone from all 01 surfaces and the three README lines point to the definition.
- **D1-2 (01) Figures.**
  - In `src/rag_agent/figures.py`, change the ladder title at `:581` to "0.924 → 0.946 (85→87 of 92); Wilson intervals overlap".
  - Relabel the FN bar at `:624` "FN<br>not correct".
  - Move the ladder value labels clear of the whiskers (`:531-571`).
  - Add Wilson whiskers to `rerun_comparison` for the refusal counts. Read the counts from `reports/final_v3_e2e/f1_summary.json` and the rerun file; the report gives 24/28 vs 11/28.
  - Regenerate with `uv run python scripts/build_final_figures.py` (project directory). Render `retrieval_ladder`, `final_outcome` and `rerun_comparison` PNGs into `docs/assets/projects/01-rag-agent/`, and `docs/assets/readme/rag-retrieval-ladder.png` from `retrieval_ladder`.
  - Update the docs `:115` caption and the "rose" at `story.yaml:253`.
  - **Done when:** the regeneration rule holds, the PNGs were viewed, and `grep -n "lifts"` on the docs caption and `figures.py` returns nothing.
- **D2-3 (10) Scale caveat in the story.** Add the two-arm sample-scale caveat wherever `story.yaml` prints $16,103, +$2,812 or ≈$0.30: lines 14, 20-21, 46-47, 208, 233-234, 287, 433 and 446. Also add a short qualifier to `short_version` (line 3) and list it for H. State that the $0.20 grid read is on sample scale and that the population-scale grid was not computed. **Done when:** each listed line carries or sits under the caveat, and the population-scale numbers match README/DESIGN ($32.6k, +$5.6k, ≈$0.60).
- **D2-4 (10) Frontier title.**
  - Replace "Mail-everyone peaks at" (`evaluate.py:894`) with wording that does not claim a peak. The model curves reach $16.2k–$16.5k near 97% budget.
  - Fix `story.yaml:20` "maximizes" the same way.
  - Regenerate with `uv run python scripts/rebuild_committed_figures.py` and re-render `profit_frontier.png`.
  - **Done when:** the title changed, the curve and whisker arrays are unchanged, and the PNG was viewed.
- **D2-5 (10) Revenue per conversion.** Next to the $114 cost-model text (`story.yaml:394` area, plus README/docs where the three-arm DR is quoted), note that $114 is reused for three-arm results where the measured value is 116.36. Confirm 116.36 in `metrics.json` first. **Done when:** the note is present and the value matches.
- **D2-6 (10) Bullet placement.** Move the story CI/omission sentence out of the "Prospective validation" bullet. **Done when:** that bullet holds only prospective-validation content.
- **D2-7 (10) Title tests.** Extend `tests/test_figure_titles.py` to cover the `qini_curves`, `profit_frontier` and `recommended_arm_distribution` titles, and the whisker endpoints against `analysis.ci.policies`. **Done when:** the tests pass and read their expected values from `metrics.json`.

**Group D gates:**
- ruff check, ruff format --check and mypy on `projects/01-rag-agent` and `projects/10-uplift-experimentation`
- `uv run pytest projects/01-rag-agent projects/10-uplift-experimentation -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- the protected-path check

### Group E (06 + 11)

- **E1-1 (06) Small-case wording.**
  - Change the `SPEC_OVERRIDES` label in `apps/showcase-web/scripts/mermaid-to-flow.mjs:66-70` to "exact solver: · hinted cross-check, UNKNOWN on 56/56".
  - Hand-edit the same string at `src/diagrams/auto/06-routing-optimization-4.ts:31`. The generator does not re-emit converted fences.
  - Drop the clause at `story.yaml:331-332`.
  - Reword `DESIGN.md:53` to match the Limits line.
  - **Done when:** `grep -n "solved locally\|solved to optimality\|small-case optimality runs"` on these files returns only the `DESIGN.md:155` changelog.
- **E1-2 (06) Frontier caveat.** Add to the story frontier bullet (`story.yaml:268-275`) the docs `:71-75` sentence: the 10 s distance-only gap is not a better headline than the 120-iteration budget. **Done when:** the sentence is present.
- **E1-3 (06, stretch, last) Per-instance figure.** Add a gap% vs vehicle-delta scatter by family, built from committed `metrics.json:instances` (no run). Wire it into `story.yaml` figures and the docs page. List it for H, which regenerates `staticRegistry.ts`. **Done when:** the figure JSON and PNG exist, the negative-gap instances (R202, R207, R211, RC105, RC202) are visible, and the 06 tests pass. Optional, owner-marked stretch item: skip if time is short. It is not needed for 9.0.
- **E2-4 (11) Story tally.** At `story.yaml:207-212`, change the column to "Clearly fastest": Polars 2 / 10 (read_csv, partitioned_read), DuckDB 0 / 10, "8 within noise". Make `:282` match. Confirm against `reports/results.md` first. **Done when:** "9 / 10" and "wins `9` of `10`" are gone.
- **E2-5 (11) Caption.** Change the `story.yaml:438-440` caption to "end-to-end from-files workflow (load plus query)". **Done when:** "cost of loading files" is gone.
- **E2-6 (11) Tie logic.** In `figures.py:107-121`, build the subtitle from the ordered engine names, not hard-coded "Polars" and "Polars and DuckDB". Add `tests/test_report.py` with a synthetic metrics dict (one overlapping task, one separated task) that covers `report.py:45-51` and the figure tally. **Done when:** the new tests pass and the committed subtitle text is unchanged after regeneration.
- **E2-7 (11) Right-panel axis.**
  - Add an x-axis title for `col=2` ("x faster than sqlite") and a matching left title (`figures.py:188-196`).
  - Regenerate with the project's `build-report` CLI command, which rebuilds from existing results without a benchmark.
  - Re-render `docs/assets/projects/11-data-engineering/speedup_overview.png`.
  - **Done when:** `xaxis2.title` is set in the JSON, data arrays and `results.md` values are unchanged, and the PNG was viewed.
- **E2-8 (11) Reflow.** Reflow `README.md:167-169` to the surrounding width. **Done when:** no line in that paragraph is over 100 characters.

**Group E gates:**
- ruff check, ruff format --check and mypy on `projects/06-routing-optimization` and `projects/11-data-engineering`
- `uv run pytest projects/06-routing-optimization projects/11-data-engineering -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- `cd apps/showcase-web && npm test && npm run lint`
- `uv run python scripts/check_diagram_fences.py`
- the protected-path check

### Group F (07 + 08)

- **F1-1 (07) Validation MAEs.** Split the docs `:43-45` sentence. Keep tuning vs default as a test-side "within noise" claim. Name the validation margins per challenger: lgbm 3.173 and xgb 3.182 vs gbm 3.165, at 30 vs 15 trials. Use 3.173 at `README.md:80` and docs `:44`. **Done when:** `grep -n "3.174"` on the 07 surfaces returns nothing.
- **F1-2 (07) Top-5 subtitle.**
  - Change the takeaway at `src/mobility/evaluate.py:482-487` to "Full Q4 holdout: served GBM MAE 4.68 vs stored 25 h lag 6.52; panels show the first 14 days".
  - Regenerate `actual_vs_pred_top5` offline from `reports/models/predictions.parquet` by calling the figure function. The precedent is `20261130-committed-rereview/F-result.md:11`. Do not run the `evaluate` stage.
  - **Done when:** the subtitle changed, the traces are unchanged, and `metrics.json` is byte-identical.
- **F1-3 (07) Transfer subtitle.** In `transfer.py:171-185`, restore the MAPE win (66.7% vs 81.8%, read from `green_transfer.json`) and use one precision for all deltas. Regenerate `green_transfer` offline. **Done when:** the title has the MAPE win, all deltas use one precision, and the data is unchanged.
- **F1-4 (07) Tests, after F1-3.**
  - In `tests/test_transfer.py`, assert "negative = lower error", the MAE "+40%" and the RMSE "-17%" in the title, using the format chosen in F1-3.
  - Add a test that `fig_gbm_vs_nn` x[0] is "stored 25 h lag" with the grey colour.
  - **Done when:** the tests pass, and the result file explains why flipping the sign would now fail them.
- **F1-5 (07) Weather wording.** Change docs `:110` to "hours on rain days". Add sample counts for the EWR and Staten Island ratios only if a committed artifact holds them. Otherwise say that the counts are not committed. **Done when:** "rainy-hour" is gone and each ratio has either a cited n or the note.
- **F2-6 (08) Plain-terms line.** Change `story.yaml:63` to "On a 128 GB MacBook (author-reported, host state unrecorded)". **Done when:** the qualifier is present. Root `README.md:57` "quantization frontier" is a request to H.
- **F2-7 (08) Drift wording.**
  - At docs `:41-44` and `story.yaml:131-133`, change "±20%" to "+6% to +20% (one-sided)".
  - Add a clause that the n=40 p95 bootstrap upper bound equals the cell maximum, so it is coarse.
  - Add "assuming similar drift on both cells" where the drift band is applied to the 2.9× and +53% ratios.
  - **Done when:** "±20%" is gone and both clauses are present.
- **F2-8 (08) Latency chart.**
  - In `src/inference_serving/figures.py:65-67,126`, use a categorical or log2 x-axis with markers on measured rungs only, so no line runs through c = 3, 5, 6 or 7.
  - Regenerate the figures from a scratch copy. Copy the params file to a scratch directory, set its `run_path` and `reports_dir` to absolute paths there, and run `inference_serving.cli report` with that copy. The `report` command has no `--reports-dir` option, so without this step it overwrites the protected `metrics.json`. Copy back only `reports/figures/*`.
  - Re-render `latency_concurrency.png`. Render `toks_per_s.png` and embed it on the docs page.
  - **Done when:** `bench_run.json`, `bench_run_repeat.json`, `metrics.json`, `latency_bootstrap.json` and `remeasure_gate.json` are byte-identical; the PNGs were viewed. Note for H: add the `toks_per_s` stem to `DOCS_FIGURES`.
- **F2-9 (08) CLI test.** Add a Typer `CliRunner` test of `report` against the committed run into `tmp_path`. Assert that `report.html` is written and that the built `metrics.json` equals the committed one. **Done when:** the test passes and `cli.py` coverage is above 0%.

**Group F gates:**
- ruff check, ruff format --check and mypy on `projects/07-open-data-mobility` and `projects/08-inference-serving`
- `uv run pytest projects/07-open-data-mobility projects/08-inference-serving -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- the protected-path check

### Group G (05 + 09)

- **G1-1 (09) Suite cap.** Restore `reports/live_confirmation_20261119/README.md:19-20` to "`LLM_SUITE_COST_LIMIT_USD=5` (overridden from the `$2.00` default for this run)". Cite `collaboration/reviews/20261118-live-confirmation/run.log:1` and `:256`. **Done when:** "default `$2.00` suite cap" is gone and the log lines are cited.
- **G1-2 (09) Provenance READMEs.**
  - In the same README, `:15-16`: say that `run_label` reads "live confirmation, 2026-11-19" after an offline relabel on 2026-11-29.
  - `:29-30`: drop "byte-identical". Give the current sha256 of `live_grading_metrics.json` (compute the full hash; it starts `73d1933a`) and keep `d3a6fbed…c793` as the hash "as recorded with the run".
  - `reports/live_repeats_20261126/README.md:7-8`: replace "stays byte-untouched" with the same relabel note.
  - **Done when:** "default label", "byte-identical" and "byte-untouched" are gone from both READMEs.
- **G1-3 (09) Driver note.** Add a comment at `run_repeats.sh:40` and a line at `live_repeats_20261126/README.md:16` saying the run labels came from an offline re-grade on 2026-11-29. No `run<i>/run.log` contains `--run-label`. **Done when:** both notes are present.
- **G1-4 (09) Pre-pass counts.** Change docs `:66-67`, `:118-119` and `DESIGN.md:191` to cite "pre-pass run, commit `8f118ec1`, `reports/metrics.json:detail.tooling`". Cite the same source for "8/15" at docs `:43`. First verify 47 calls, `exact_set_rate` 0.533, and extra calls `note_store` 4, `search_documents` 2, `calculator` 2 with `git show 8f118ec1:projects/09-agentic-workflows/reports/metrics.json` (read-only). **Done when:** "not committed" and "no committed artifact" are gone for these counts and the cited values match.
- **G1-5 (09) Suite summary chart.**
  - Change `_fig_suite_summary` (`src/agentic_workflows/figures.py:49`) to plot pass rates with Wilson whiskers, using the committed intervals that match each bar's denominator. Put the latency miss in the title, after confirming 12/19 in `metrics.json`.
  - Regenerate the figure JSON by calling the figure code in-process. Do not run `cli evaluate`, which rewrites `metrics.json`.
  - Re-render `suite_summary.png`.
  - **Done when:** `metrics.json` is byte-identical and the PNG was viewed. If the figure cannot be rebuilt without `cli evaluate`, change only the code and tests, and mark the regeneration blocked.
- **G2-6 (05) External placement.** At docs `:49` and `story.yaml:234`:
  - add the published logistic regression result of 0.845 (arXiv:2611.12942, Table 17) against 0.829 here;
  - say the project reports one split and the study reports a 10-split mean;
  - widen the range so it includes the 0.829 logistic arm;
  - drop "at" from "at or just below".
  - **Done when:** all four changes are on both surfaces.
- **G2-7 (05) Sign convention.** Make `README.md:116-120` use one sign convention for the median and the range. **Done when:** the sentence reads consistently, for example as model-minus-rule throughout.
- **G2-8 (05) Trace captions.** Copy only, with no figure rebuild, because `metrics.json` is stale (R1). In the captions and docs text for `business_cost_curve` and `precision_recall_curve`, say that the base-rate "contact everyone" trace jumps to "contact nobody" above t=0.275, and name the PR trace as the figure does. **Done when:** both captions describe what the figure draws.
- **G2-9 (05) README figure links.** Link the committed PNGs (`business_cost_curve.png`, `bootstrap_ci.png`) and the docs page in `README.md:218-229`. Keep the JSON specs as secondary links. **Done when:** every row has a rendered target or says "spec only".
- **G2-10 (05) The 2,523 figure.** Wherever the $2,523 logistic out-of-fold cost is quoted, say it comes from gitignored `data/operating_policy.json` and is not in a committed artifact. Committing it is O4. **Done when:** each mention carries the note.

**Group G gates:**
- ruff check, ruff format --check and mypy on `projects/05-ml-pipeline-churn` and `projects/09-agentic-workflows`
- `uv run pytest projects/05-ml-pipeline-churn projects/09-agentic-workflows -q -o addopts="" -p no:cacheprovider`
- `lint_story_language`, `check_headline_numbers --check`, `check_docs`
- the protected-path check

### Group H (central, after G)

- **H1.** Apply F's request at root `README.md:57`: replace "quantization frontier" with wording for one Q8_0-vs-QAT pair. **Done when:** `check_short_copy.py --check` exits 0.
- **H2.** Add the `DOCS_FIGURES` stems for 13 (`backend_comparison_slope`, `batch_throughput_curve`), 08 (`toks_per_s`), and 06 if E1-3 landed. Do not run `main()`. **Done when:** every stem in `DOCS_FIGURES` is embedded in its docs page.
- **H3.** Run `gen_story_short.py` and `gen_static_registry.py` (write mode), then `--check`. Update `cardCopy.ts` and the root README rows for any `short_version` the groups changed. **Done when:** `gen_story_short --check`, `gen_static_registry --check` and `check_short_copy --check` exit 0.
- **H4.** Append every new untracked file to the commit manifest in `H-result.md`, with its `git check-ignore` exit code.
- **H5.** Run the central gates below and record each exit code in `H-result.md`.

**Central gates (H5), all from the repo root:**
1. `uv run ruff check .` and `uv run ruff format --check .`
2. `uv run mypy libs projects apps`
3. `uv run pytest -q`; if that is too slow, run the 14 project suites plus `scripts/tests`, and say which
4. `uv run python scripts/lint_story_language.py`
5. `uv run python scripts/check_headline_numbers.py --check`
6. `uv run python scripts/check_docs.py`
7. `uv run python scripts/check_short_copy.py --check`
8. `uv run python scripts/check_demo_contract.py`
9. `uv run python scripts/gen_static_registry.py --check`, `gen_story_short.py --check` and `gen_route_manifest.py --check`
10. `uv run python scripts/stamp_metrics_meta.py --check` (expected 0, because no `metrics.json` changed)
11. `uv run mkdocs build --strict`
12. `git diff --check`
13. `cd apps/showcase-web && npm test && npm run lint && npm run build`
14. the protected-path check over the whole tree

## 5. Phase 2: needs owner yes, item by item (nothing here is scheduled)

Each item is **needs owner yes**. Do not start any of them without the owner's explicit yes for that item number in chat.

| # | Item | Unblocks | Cost | Notes |
|---|---|---|---|---|
| R1 | 05 `evaluate` rerun, then lock and restamp | 05 stale `metrics.json`/`report.html` vs `dvc.lock`; `cost_delta_ci_logreg`; `sensitivity`, `demo-payload`; trace-figure fixes | owner | Owner-decision item. Never hand-edit the lock. |
| R2 | 12 `evaluate` rerun to persist `analysis.naive_baselines.gain_vs_lag_24h_ci` | committed source for the lag-24 h intervals | owner | Changes `metrics.json`; check the values do not move. |
| R3 | 02 refit of `lgbm_pool_store@1940` | interval for the 0.0009 blend-over-store edge | about 4–5 CPU-h | A refit is forbidden without approval. |
| R4 | 05 permutation importance without `gender`/`senior_citizen`, scored on cost at the frozen threshold | 05 permutation-importance gap | light | New artifact. |
| R5 | 06 five-seed ALNS run | single-seed gap (S ≈ 8.8 → 9.1) | about 5 min, local | Optional for 9.0. |
| R6 | 07 validation-window paired bootstrap, or budget-matched lgbm/xgb re-tune at 30 trials | 07 serving-selection noise | owner | Needs a choice of protocol. |
| R7 | 03 VUS-PR (TSB-AD) and one strong univariate baseline | 03 Results gap | new run | Roadmap today. |
| R8 | 10 per-decile binomial CIs and cost-sweep bands in `evaluate.py`, persisted to `analysis.deciles`; persist the MDE; X-learner fixed propensity 0.5; per-frame revenue per conversion | 10 Visualizations and Results gaps | light, but changes `metrics.json` | |
| R9 | 01 new sealed set and cross-family judge | 01 S ceiling | large | Owner decision. |
| R10 | 13 thread-matched rerun; 08 quiet-window re-measure | 13 and 08 host-state claims | owner | Part B. |
| R11 | 13 footprint re-measure in bytes (Docker build); tighten the 13 reproduction tolerance (`params.yaml:26`), assert the frame sha in train, stamp `_meta.data_contract_sha256` | 13 Results R and V | Docker build plus a train-stage run | Changes `params.yaml`/lock. |
| R12 | 01 retrieval-only rerun that saves per-question hits (no LLM cost) | McNemar test for R0→S3 | light | |
| R13 | 04 local CPU pass of a DistilBERT AG News checkpoint over the 7,600-row test set | sturdier SOTA reference | light | |
| R14 | 05 slice the calibrated 0.175 policy for fairness | 05 S/L gap | light | |

Owner-yes edits that need no run but touch artifacts, DVC files or git state:

| # | Item | Why it needs a yes |
|---|---|---|
| O1 | Hand-correct `provenance_ref` in 02 `reports_m5_full/evaluation_metadata.json`, or wait for an `evaluate-m5-full` rerun | edits a DVC stage output |
| O2 | 02 `dvc.yaml` `evaluate_m5_full` outs: `cache: false`; stages for `report.html`/figures/payload | DVC stage edit |
| O3 | 03 `dvc.yaml` `nab_page_analysis` outs: add the bootstrap and `nab_page_shares.json` | touches the excluded NAB lock |
| O4 | 05: remove `NaN` in `reports/models/serving/meta.json`; rename or alias the `naive_majority` key; commit the 2,523 figure in an artifact | pipeline outputs against a stale lock |
| O5 | 08 `reports/remeasure_gate.json:9` "quiet machine" and the unexplained 12.7% in `verdict_reason` | recorded gate output |
| O6 | 12 force-add `reports/figures/sensitivity_pruning_lags.html` so `README.md:217` renders | git mutation (ignored path) |
| O7 | 01 drop `failure_taxonomy.*` from `evaluate_retrieval` outs, then refresh the lock | DVC edit plus lock |
| O8 | 09 placement against AgentAbstain and ReliabilityBench (copy) | the citations need an online check first |

## 6. Phase 3: round close (owner)

1. Read the eight `<group>-result.md` files and `H-result.md`. Claude reviews the diff with `collaboration/templates/04-review-response.md`.
2. The owner commits the payload and the commit manifest (section 3) together. A `_meta` restamp is needed only if a Phase 2 run changed a `metrics.json`, and goes in a separate commit.
3. Re-run the 14 re-reviews on the committed tree and compare with 12/01. Grades stay the owner's decision.

## 7. Decisions needed from the owner

**Answered by the owner, 2026-12-02** (recorded in `phase1-approval.md`): Phase 1 groups A–H approved with the changes above. A1-6 uses tagging by track. The protected-path check exempts `CONSOLIDATED.md`, with its diff saved and not allowed to grow. A2-8 and C1-2 are approved by name. E1-3 is optional. F2-8 uses a scratch params copy. Phase 2 (R1–R14, O1–O8) is still deferred, and the commit decision waits for the gates.

1. Approve Phase 1 (section 4), groups A–H in order.
2. Approve or decline each Phase 2 run (R1–R14) and owner-yes edit (O1–O8), by number.
3. A1-6: choose between scoping the 02 `portfolio.yaml` techniques to the M5 track and tagging them by track. The default is tagging.
4. Decide whether to commit this round after the Phase 1 gates pass.
