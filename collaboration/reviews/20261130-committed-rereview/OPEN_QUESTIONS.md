# Open questions — committed-tree re-review (2026-11-30)

Items discovered during execution of `cover-issues-plan.md` that require a new model fit, benchmark, or metric/lock change and are therefore skipped per `cover-issues-approval.md`.

## Group A (02 + 12)

1. **02 · Paired node-bootstrap interval for `convex_ensemble − lgbm_pool_store` (Item 5):**
   - `convex_ensemble − seasonal_naive` was computed read-only from the two cached E9 member forecasts (`lgbm_pool_storecat@1940.parquet`, `lgbm_pool_dept@1940.parquet`) plus deterministic lag-7 `seasonal_naive` and written to `projects/02-demand-forecasting/reports_m5_full/paired_intervals.json` (`-0.2718`, 95% CI `[-0.3000, -0.2461]`, 41,957 valid nodes, 2,000 draws, seed `3643`, reproduction `abs_delta = 0.0`).
   - `lgbm_pool_store@1940.parquet` is **not** present in `projects/02-demand-forecasting/data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/`. Computing the paired interval for the `0.0009` edge (`convex_ensemble − lgbm_pool_store`) requires refitting `lgbm_pool_store` at test origin `2016-05-22` (~4–5 CPU-hours).
   - **Decision needed:** Approve a targeted refit of `lgbm_pool_store` at origin `1940` to populate `convex_ensemble_vs_lgbm_pool_store` in `paired_intervals.json`, or keep the `0.0009` edge disclosed without a paired interval.

2. **02 · Pre-existing `dvc.yaml` `evaluate_m5_full` stage has no `dvc.lock` entry:**
   - `projects/02-demand-forecasting/dvc.yaml:65-78` gained the `evaluate_m5_full` stage during the 2026-11-28 `A-keep-result.md` pass (`02.14`), predating this round.
   - **Decision needed:** Keep the stage and run owner-only `dvc commit` / lock update, or revert the `dvc.yaml` stage before committing.

## Group G (08 + 05)

3. **05 · Committed `reports/metrics.json` lacks the `analysis` block and `dvc.lock` hashes are stale (Item 2):**
   - `projects/05-ml-pipeline-churn/src/churn_pipeline/cli.py:411-428` writes a top-level `analysis` block (`cost_delta_ci`, `cost_delta_ci_logreg`, thresholds, slices) that downstream `sensitivity` and `demo-payload` commands read; committed `reports/metrics.json` predates that schema, and `dvc.lock:242-245` hashes do not match committed `metrics.json` or `report.html`.
   - Per `cover-issues-approval.md` (no `dvc repro`, no `metrics.json` / `dvc.lock` edits, no `_meta` restamps), the gap is disclosed in copy (`README.md`, `docs/projects/05-ml-pipeline-churn.md`).
   - **Decision needed:** Approve an owner `evaluate` rerun to populate `analysis` (and restore `cost_delta_ci_logreg`), update `dvc.lock`, and restamp `_meta` in a separate commit.

## Group D (01 + 10)

4. **01 · `dvc.lock:122-126` stale against `dvc.yaml` and `failure_taxonomy.json` two-writer ownership (Item 16):**
   - `projects/01-rag-agent/dvc.lock:122-126` still records `reports/figures` as a directory output of `evaluate_retrieval` (14 files) whereas `dvc.yaml:47-61` lists individual figure files and `evaluate_kimi` has no lock entry; additionally, `dvc.yaml:61` lists `reports/figures/failure_taxonomy.json` under `evaluate_retrieval` while the committed story figure is written by `scripts/build_final_figures.py`.
   - Per `cover-issues-approval.md` (no `dvc.lock` edits, no `dvc repro`), left untouched for owner decision.
   - **Decision needed:** Drop `failure_taxonomy.*` from `evaluate_retrieval` outs (or rename one file) and refresh `dvc.lock` via owner-only `dvc commit`.

5. **10 · Uncertainty bands on `uplift_by_decile`, `cost_sensitivity`, and full-curve `profit_frontier` (Item 7):**
   - `profit_frontier.json` now carries the committed 95% paired-bootstrap CI whisker at the `25%` policy budget (`analysis.ci.policies.t_learner.profit_at_budget_ci = [$4,430, $9,370]`).
   - Full-curve frontier bands (`f ∈ [0, 1]`), per-cost bands on `cost_sensitivity.json`, and per-decile binomial SEs on `uplift_by_decile.json` cannot be computed without fabricating because `metrics.json` `analysis.deciles` omits per-decile `p_t`/`p_c` and `data/scores.parquet` is a DVC-tracked output not committed to git.
   - **Decision needed:** Approve a future `evaluate` run (using `data/scores.parquet`) to persist per-decile arm rates and full-curve / per-cost bootstrap bands, or keep the committed `f = 0.25` CI whisker + explicit copy disclosure.

## Group F (07)

6. **07 · `dvc.yaml:109-129` `validate_and_split ↔ evaluate` cycle and stale `aligned_naive` lock (Item 10):**
   - `projects/07-open-data-mobility/dvc.yaml:109-129` has `evaluate` depending on `reports/aligned_naive.json` while `aligned_naive` or `validate_and_split` creates a DAG cycle (`validate_and_split -> evaluate -> validate_and_split`), and `dvc.lock` is stale relative to `dvc.yaml`.
   - Per `cover-issues-approval.md` (no `dvc.lock` edits, no `dvc repro`), left untouched for owner decision.
   - **Decision needed:** Break the `dvc.yaml` cycle and refresh `dvc.lock` in an owner-approved commit.
