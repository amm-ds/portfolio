# Open Questions — Post-Wave-3 Fixes (`20261209`)

Items paused because executing them would exceed the approved scope of
[03-implementation-handoff.md](03-implementation-handoff.md) or requires an
owner decision.

## OQ-1 — WP5 5.6 (Project 02, R3): `lgbm_pool_store@1940.parquet` missing from local forecast cache

- **What was requested:** A paired block/node-bootstrap interval for the `0.0009`
  `convex_ensemble` vs `lgbm_pool_store` WRMSSE edge (`0.6211` vs `0.6220`),
  from committed per-series errors if they exist, or a scoped re-score **with no refit**.
- **What was verified on disk:**
  - `projects/02-demand-forecasting/data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/`
    contains only `lgbm_pool_dept@{1877,1940}.parquet`,
    `lgbm_pool_storecat@{1877,1940}.parquet`, `lgbm_erratic_huber@1877.parquet`,
    and `seasonal_naive@{1877,1884,1898,1912,1926}.parquet`.
  - Neither `lgbm_pool_store@1940.parquet`, per-series error tables for
    `lgbm_pool_store`, nor fitted `lgbm_pool_store` model pickles exist anywhere
    in `projects/02-demand-forecasting/`.
  - `reports_m5_full/paired_intervals.json` already records:
    `"status": "not_computed"` because computing it requires refitting
    `lgbm_pool_store` at origin `1940` (~4–5 CPU-h).
- **What was done without refitting:**
  - Computed zero-refit paired node-level bootstrap intervals (`n_boot = 2000`)
    for `convex_ensemble` against both cached active members
    (`lgbm_pool_dept@1940` and `lgbm_pool_storecat@1940`) in
    `reports_m5_full/paired_intervals.json`.
  - Closed **O2** by setting `cache: false` on `evaluate_m5_full` `outs` and
    `metrics` in `projects/02-demand-forecasting/dvc.yaml`.
  - Paused the `convex_ensemble − lgbm_pool_store` interval per the handoff's
    `"with no refit"` constraint.
- **Decision needed from owner:**
  - **Option A:** Approve a one-off single-origin (`origin=1940`) refit of
    `lgbm_pool_store` (~4–5 CPU-h) to populate `lgbm_pool_store@1940.parquet`
    and compute the exact `0.0009` paired interval.
  - **Option B:** Keep `convex_ensemble_vs_lgbm_pool_store` as `not_computed`
    and treat the `0.0009` margin over `lgbm_pool_store` as an explicitly
    un-bootstrapped near-tie alongside the cached `lgbm_pool_dept` and
    `lgbm_pool_storecat` paired intervals.

## OQ-2 — Monorepo DVC overlapping outputs in `projects/04-nlp-classification/dvc.yaml` (blocks WP4 `dvc commit` / `dvc status`)

- **Observed error when running `uv run dvc status` / `dvc repro`:**
  `projects/04-nlp-classification/dvc.yaml` declares overlapping outputs
  (`reports/figures` directory on `evaluate` and
  `reports/figures/llm_cascade_comparison.json` on `llm_cascade`), which causes
  DVC to abort across the monorepo before resolving stages in other projects.
- **Impact on WP4 (owner action):** Before running `uv run dvc commit -f <stage>`
  after `stamp_metrics_meta.py`, the owner will need to resolve that overlap in
  `projects/04-nlp-classification/dvc.yaml` (for example, listing individual
  figure files under `evaluate` or placing `llm_cascade_comparison.json` under
  a separate directory). Untouched in this round because it is outside the
  approved handoff.

## Owner decisions (2026-12-09)

- **OQ-1:** Option A approved. A one-off refit of `lgbm_pool_store` at origin 1940 (about 4–5 CPU-h) to compute the exact paired interval for the 0.0009 edge.
- **OQ-2:** approved as a small fix in the follow-up round. List `evaluate`'s figure files individually in `projects/04-nlp-classification/dvc.yaml`.
- **Follow-up round** (F8–F11 and the nits in `../../reviews/20261209-post-wave3-rereview/POST-EXEC-REVIEW.md`): approved. The message is in `kimi-followup-message.md`.
