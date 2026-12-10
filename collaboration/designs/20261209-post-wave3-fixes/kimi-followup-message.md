Kimi — follow-up round for the post-Wave-3 fixes. The owner **approved** this round on 2026-12-09, including the OQ-1 refit and the OQ-2 fix.

Read first:
- `collaboration/reviews/20261209-post-wave3-rereview/POST-EXEC-REVIEW.md`, "Required changes".
- `collaboration/designs/20261209-post-wave3-fixes/OPEN_QUESTIONS.md`, "Owner decisions".

Start the long job first, then do the rest while it runs.

**0. OQ-1 (02): refit `lgbm_pool_store` at origin 1940. About 4–5 CPU-h. Start this first.**
- Use the existing member-fit path in `src/demand_forecasting/m5_full*.py`. Same config, features, seed and origin as the committed run. Write `lgbm_pool_store@1940.parquet` to the same forecast cache (`data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/`).
- **Reproduction gate.** The refit's standalone WRMSSE must match the committed `lgbm_pool_store` value (0.6220) within ±0.0005. If it does not, stop. Do not compute the interval. Report the gap.
- If it reproduces, extend `compute_paired_vs_floor_interval` so it fills `convex_ensemble_vs_lgbm_pool_store`. Use the same node bootstrap: 41,957 nodes, 2,000 resamples, seed 3646. Replace the `not_computed` entry in `reports_m5_full/paired_intervals.json`, and record the reproduction delta.
- Do **not** touch `reports_m5_full/metrics.json`, `demo_payload.json` or `groups.ensemble.rule`.
- Update the 02 copy (`README.md`, `story.yaml`, `docs/projects/02-demand-forecasting.md`) from the new JSON. Report the result whatever it is, including if the CI spans zero ("a near-tie").
- If one fit runs past 8 CPU-h, stop and report.

**1. F8 (07 drift).** In `src/mobility/drift.py`:
- Derive the pinned run from the serving bundle (`meta["train_runs"][0]`) instead of `PINNED_RUN = "gbm_tuned"`. Fail loudly if `metrics.json` has no entry for that run.
- Add a test that the pinned run equals the served run.
- Re-score 2024-11, 2024-12 and 2025-01 from `data/drift/cleaned/`.
- Regenerate the drift table in `README.md` and the docs page, and the `story.yaml:344` wording, from the new `reports/drift/*.json`.

**2. F10 (07 validation CI).** In `scripts/val_paired_intervals.py`:
- Use 1-day blocks for validation and record `block_days` and `n_blocks`. If that is not defensible, drop the block CI and keep the zone-cluster CI.
- Remove the duplicate `comparisons` / `comparisons_negative_favors_first` and `n_zones` / `n_zones_val` keys.
- Label the refit `val_mae` so it is distinct from the HPO `best_val_mae`.
- Re-run the script and update `README.md:91-112` and `story.yaml:185`.

**3. F9 (07 copy).** Rewrite the `story.yaml:546` and `:549` roadmap details from the current artifacts. Re-quote `drift.month: '2025-01'` in `params.yaml`.

**4. F11 (05 fairness figure).** Plot the served-policy slices from `analysis.slices_calibrated`, alone or as a second trace. Label zero-height bars with their counts. Re-render the figure and view the PNG.

**5. Nits:**
- 07: compute permutation importance on the served arm, or say in the copy why it is not.
- 13: rename "95% CI" to "5-repeat bootstrap band" in copy and JSON, and add a `median_cell` unit test.
- 03: change "Published VUS-PR" to "VUS-PR (Paparrizos et al. 2022 definition, reimplemented)".

**6. OQ-2 (04 DVC).** In `projects/04-nlp-classification/dvc.yaml`, list `evaluate`'s figure files individually instead of the `reports/figures` directory. Confirm that `uv run dvc status` now runs from the repo root without the overlap error. Do not run `dvc commit`.

Rules:
- Same non-negotiables as the main handoff.
- No 07 HPO re-run.
- No git mutations.
- No `_meta` restamp.
- Run the regenerate commands and every gate the main handoff lists. Run `ruff format --check .` on the **whole repo**.
- Run the 02 suite, `npm test && npm run lint && npm run build`, and `mkdocs build --strict`.

Report: append a "Follow-up round" section to `collaboration/reviews/20261209-post-wave3-rereview/EXEC-result.md` with:
- per item: files changed, commands and results;
- the 02 refit's reproduction delta, wall time and the new interval;
- old → new drift numbers;
- the new validation block count and CIs;
- the list of `metrics.json` files that need an owner restamp and `dvc commit`.

Claude re-grades after your report.
