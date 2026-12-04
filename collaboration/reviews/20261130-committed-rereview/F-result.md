# Group F Result (`07-open-data-mobility`)

## Item 10 — `07-open-data-mobility`
- **Aligned 168 h noise & validation margin qualifiers**:
  - `projects/07-open-data-mobility/story.yaml`, `projects/07-open-data-mobility/README.md`, `docs/projects/07-open-data-mobility.md`: added the seven-day-block bootstrap CI (`[−1.139, 0.192]` MAE, crossing zero) whenever citing the `8.4%` improvement over aligned 168 h, disclosed the `30` vs `15` Optuna trial imbalance and absence of validation CIs for the `0.008` / `0.017` MAE validation margins, clarified `gbm_mean` vs `gbm_tuned` per-borough vs city-wide totals, and tightened `"hours on rain days"`.
- **Peak RAM claim**:
  - `projects/07-open-data-mobility/story.yaml`, `docs/projects/07-open-data-mobility.md`: dropped unbacked `"≈2 GB"` peak RAM claim while keeping the `8 GB` memory budget (`peak RSS is not committed`).
- **Offline figure & label fixes**:
  - `projects/07-open-data-mobility/src/mobility/evaluate.py`: changed `actual_vs_pred_top5` legend trace `"gbm"` → `"gbm_tuned"`, takeaway `"day over day"` → `"stored 25 h lag"`, and `gbm_vs_nn` x-axis tick `"naive_lag24"` → `"stored 25 h lag"`.
  - `projects/07-open-data-mobility/src/mobility/transfer.py`: aligned `fig_green_transfer` takeaway sign convention (`negative = lower error` across MAE and RMSE, keeping `"wins on RMSE (-17%)"` for `tests/test_transfer.py`).
  - Regenerated offline from saved artifacts (`reports/metrics.json`, `reports/models/predictions.parquet`, `reports/green_transfer.json`): `reports/figures/{gbm_vs_nn,borough_mae,actual_vs_pred_top5,green_transfer}.{html,json}` and `docs/assets/projects/07-open-data-mobility/{gbm_vs_nn,borough_mae}.png` (inspected visually).
- **DVC cycle & stale lock (`OPEN_QUESTIONS.md`)**:
  - Recorded `dvc.yaml:109-129` `validate_and_split ↔ evaluate` cycle and stale `aligned_naive` `dvc.lock` in `collaboration/reviews/20261130-committed-rereview/OPEN_QUESTIONS.md` (untouched per `cover-issues-approval.md`).
- **Verification**:
  - `cd projects/07-open-data-mobility && uv run ruff format --check src tests && uv run ruff check src tests && uv run mypy src && uv run pytest -q -o addopts=""` → exit `0` (`34 files already formatted`, `19 source files` clean, `70 passed in 41.40s`).
