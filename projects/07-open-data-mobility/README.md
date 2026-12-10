# 07 — Urban Mobility Demand Intelligence

Next-hour NYC taxi-demand forecasts by zone, built from **41.2 million real
2024 yellow-taxi trips** and NOAA GHCN-Daily weather at Central Park. Lazy and
streaming Polars keeps the pipeline within a laptop memory budget.

The curated grain is one row per zone-hour: 265 zones × 8,784 hours =
2,327,760 rows, with zero-filled demand. Every feature precedes the prediction
instant. The primary evaluation is the October–December 2024 temporal holdout.

## Reproduce

```bash
cd projects/07-open-data-mobility
uv run python -m mobility.cli all      # download → validate → join → features → train → evaluate → aligned baselines

# individual stages
uv run python -m mobility.cli download
uv run python -m mobility.cli validate
uv run python -m mobility.cli join
uv run python -m mobility.cli features
uv run python -m mobility.cli tune
uv run python -m mobility.cli train-baselines
uv run python -m mobility.cli train-arms
uv run python -m mobility.cli train-nn
uv run python -m mobility.cli transfer
uv run python -m mobility.cli build-serving-artifact
uv run python -m mobility.cli evaluate
uv run python -m mobility.cli aligned-naive  # timestamp-corrected baseline analysis
uv run python -m mobility.cli dq-report

# DVC equivalent and offline tests
uv run dvc repro
uv run dvc metrics show
uv run pytest . -q
```

The first run downloads about 1.5 GB: 12 monthly Parquet files, the zone lookup,
and NOAA weather. `data/raw/checksums.json` pins the inputs and every run
verifies them.

## Design

The pipeline validates each monthly extract, aggregates trips to the complete
zone-hour grid, joins weather, and builds lag and calendar features. Each
forecast is issued one hour before its target hour begins; `lag_1` is the
latest completed hour at issue time. Validation uses time-ordered validation on
the last ~20% of the training hours (all 265 zones), with a 24-hour gap before
it; the Q4 test window remains outside model and serving selection.

The serving command writes the tuned yellow GBM and p90 model, a green-taxi
bundle trained on green's own history, zone reference data, and a typed
`services.json` registry. The API accepts `service=yellow|green`, defaulting to
yellow and rejecting unknown services with 422. See [DESIGN.md](DESIGN.md) for
scale decisions, alternatives, SLOs, and history.

## Results

The holdout contains **584,855 zone-hours**. MAE and RMSE use pickups/hour;
lower is better. The stored `naive_lag24` is a target−25 h lag, not
same-hour-yesterday. The committed table retains its legacy MASE and ΔMAE values
against that stored lag:

| run | MAE | RMSE | MAPE | legacy MASE (25 h scale) | ΔMAE vs stored 25 h lag |
|---|---:|---:|---:|---:|---:|
| naive_lag24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 | — |
| gbm_mean | 4.626 | 15.140 | 61.4% | 0.755 | −29.0% |
| gbm_tuned (30 Optuna trials) | 4.674 | 15.190 | 61.4% | 0.762 | −28.3% |
| gbm_xgb_tuned (15 trials) | 4.515 | 14.932 | **58.5%** | 0.736 | −30.7% |
| **gbm_lgbm_tuned (15 trials, served)** | **4.507** | **14.507** | 60.7% | **0.735** | **−30.9%** |
| temporal_net | 6.131 | 21.473 | 63.3% | 1.000 | −5.9% |
| temporal_net_tuned | 6.431 | 26.103 | 63.1% | 1.049 | −1.3% |

**Served arm changed after fixing the validation split:** under the unchanged
validation-MAE serving rule (`select_serving_arm`), `gbm_lgbm_tuned` replaces
`gbm_tuned` as the served artifact.

The `analysis.aligned_seasonal_naive` reanalysis gives timestamp-aligned 24 h and
168 h MAEs of **5.504** and **5.107** on 584,590 paired rows. The served
`gbm_lgbm_tuned` removes **11.8% of MAE** against the stronger aligned 168 h
baseline (within seven-day-block noise, CI [−1.321, 0.038]; significant under
zone clusters [−0.837, −0.379]) and **18.1%** against aligned 24 h (4.506 MAE;
robust under both protocols). `gbm_xgb_tuned` removes **11.6%** and **18.0%**,
and `gbm_tuned` removes **8.5%** and **15.1%**. Selection uses time-ordered
validation on the last ~20% of the training hours (all 265 zones, `2024-09-15
06:00` to `2024-09-30 23:00`), with a 24-hour gap after `2024-09-14 05:00`:
`gbm_lgbm_tuned` scores **4.557** HPO `best_val_mae` at 15 trials vs
`gbm_xgb_tuned` **4.572** at 15 trials and `gbm_tuned` **4.595** at 30 trials
(used by `select_serving_arm`). Paired validation intervals
(`reports/validation_paired_intervals.json`, 265 zones, 16 one-day blocks,
computed from refits of the frozen `best_params` at `seed=42`: `refit_val_mae`
4.556 LightGBM, 4.579 XGBoost, 4.644 `gbm_tuned`) show `gbm_lgbm_tuned` beats
`gbm_tuned` under both protocols (`gbm_tuned` minus LightGBM ΔMAE +0.088,
1-day-block CI [0.027, 0.144], zone-cluster CI [0.010, 0.176]), while
`gbm_tuned` minus XGBoost (ΔMAE +0.065) crosses zero on 1-day blocks
([−0.008, 0.148]) and excludes zero on zone clusters ([0.001, 0.127]); the
LightGBM edge over XGBoost (ΔMAE −0.022) crosses zero under both
([−0.062, 0.028] and [−0.077, 0.025]). The served `gbm_lgbm_tuned` has
corrected MASE **0.859** using the aligned in-sample 24 h scale of 5.243
pickups/hour.

The aligned `paired_intervals` block applies the same 2,000-resample protocol to
the tuned tree models and both baselines. Deltas are challenger minus baseline
MAE in pickups/hour; negative values favor the challenger.

| comparison | point ΔMAE | seven-day block 95% CI | zone-cluster 95% CI |
|---|---:|---:|---:|
| served gbm_lgbm_tuned versus aligned 24 h | −0.997 | [−1.399, −0.525] | [−1.417, −0.626] |
| XGBoost versus aligned 24 h | −0.989 | [−1.414, −0.499] | [−1.393, −0.633] |
| gbm_tuned versus aligned 24 h | −0.830 | [−1.227, −0.370] | [−1.213, −0.488] |
| served gbm_lgbm_tuned versus aligned 168 h | −0.600 | [−1.321, 0.038] | [−0.837, −0.379] |
| XGBoost versus aligned 168 h | −0.592 | [−1.297, 0.030] | [−0.810, −0.392] |
| gbm_tuned versus aligned 168 h | −0.433 | [−1.163, 0.218] | [−0.632, −0.243] |

All 24 h intervals exclude zero under both protocols. All 168 h day-block
intervals include zero, while their zone-cluster intervals exclude it. The
original 20% accuracy gate is not met against the aligned 24 h baseline (18.1%).
The served `gbm_lgbm_tuned` 90% upper band covers **90.9%** of holdout
zone-hours. Coverage is 91.5% in Manhattan, 89.7% in Queens, 88.5% in Brooklyn,
and 91.6% in the Bronx. The N/A (no-borough) bucket under-covers at 84.7%;
Staten Island over-covers at 99.2%. The no-borough bucket is distinct from the
demand-sparse conformal tercile.

Under the time-ordered validation split, `gbm_lgbm_tuned` wins validation MAE
(4.557 vs 4.572 for XGBoost and 4.595 for `gbm_tuned`) and also achieves the
lowest Q4 test MAE (4.507 vs 4.515 and 4.674), so serving promotes
`gbm_lgbm_tuned` strictly on validation. The challengers run in a torch-free
subprocess because their OpenMP runtime conflicts with torch on macOS. MAPE is
secondary because zero and low-demand zone-hours make percentage errors
unstable.

Predeclared post-freeze intervals use 2,000 paired resamples, seed 42, circular
seven-day blocks, and whole-zone clusters. Deltas are challenger minus baseline
MAE in pickups/hour; negative values favor the challenger and do not affect
serving. Here naive is the stored target−25 h lag, not the corrected baseline.

| comparison | point ΔMAE | seven-day block 95% CI | zone-cluster 95% CI |
|---|---:|---:|---:|
| gbm_tuned versus naive | −1.843 | [−2.304, −1.298] | [−2.456, −1.276] |
| XGBoost versus naive | −2.003 | [−2.495, −1.435] | [−2.657, −1.402] |
| served LightGBM versus naive | −2.011 | [−2.478, −1.460] | [−2.675, −1.392] |
| XGBoost versus gbm_tuned | −0.159 | [−0.207, −0.109] | [−0.225, −0.103] |

Split conformal moves second-half coverage from 91.1% to 90.1% (sparse 95.3% →
90.2%, mid 88.3% → 89.9%, dense 89.6% → 90.3%); mean band height above the point
forecast rises from 7.448 to 7.536 pickups, a +0.088 width cost. Offsets and
both coverage/width measurements remain in `reports/metrics.json`.

Permutation importance (committed figure `reports/figures/gbm_feature_importance.json`,
computed on `gbm_tuned` rather than the served `gbm_lgbm_tuned` because `evaluate`
runs in the torch-enabled process and keeps scikit-learn HistGBM separate from
LightGBM's OpenMP runtime on macOS; both arms share the same 11 features) ranks
`lag_168` (3.59 mean MAE increase), `lag_1` (3.38), and `lag_24` (2.38) first,
with `lag_2` at 1.19 and `hour` at 1.05. Weather contributes approximately zero
to point MAE; its useful evidence is the descriptive rain/dry association below.

### Green-taxi transfer and serving

The transfer study scores March 2024 on 197,160 green-taxi zone-hours. The
control model trains on green's own January–February history.

| run | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| green naive lag-24 | 0.212 | 1.100 | 81.8% |
| yellow-trained gbm_mean | 0.297 | 0.904 | 66.4% |
| yellow-trained gbm_tuned | 0.309 | 0.915 | 66.4% |
| **green-retrained gbm_green_retrained** | **0.180** | **0.688** | **66.4%** |

Yellow-trained models lose MAE to green persistence but improve RMSE and MAPE.
Retraining on green history improves all three metrics: MAE −15%, RMSE −37%,
and MAPE −18.8% versus green persistence. The served green bundle applies this
per-service recipe to all 534,240 curated green zone-hours.

Example API contract:

```text
POST /projects/07-open-data-mobility/forecast {"zone_id": 132, "features": {...}}
→ {"zone_id":132,"borough":"Queens","zone":"JFK Airport","prediction":216.71,"p90":263.405,"service":"yellow"}
```

Per-borough test MAE for `gbm_mean` (pre-HPO default; `gbm_tuned` in `borough_mae`
scores 14.3 in Manhattan and 0.51 in the Bronx), in pickups/hour: Manhattan 14.2, Unknown
4.5, Queens 2.2, Brooklyn 1.2, N/A 0.9, Bronx 0.5, EWR 0.3, and Staten Island
0.2. Manhattan dominates absolute error because it dominates trip volume.

## Drift observatory

The pinned serving model scores newly published TLC months without retraining:

```bash
uv run python -m mobility.cli drift-check --month 2025-03 [--fail-on-regression] [--tolerance 0.15]
```

Regression is `(month MAE − pinned MAE) / pinned MAE > drift.tolerance`.
Reports land in `reports/drift/`, with a machine-readable JSON file, DQ detail,
figures, and a running digest. Exit code 0 means within tolerance; code 1 means
a regression when `--fail-on-regression` is set; code 2 means an unpublished or
invalid month. Without the flag, a regression still writes evidence and exits 0.

| month | MAE (`gbm_lgbm_tuned`) | versus pinned 4.507 | p90 coverage |
|---|---:|---:|---:|
| 2024-11 | 4.908 | +8.9%, within tolerance | 91.0% |
| 2024-12 | 4.776 | +6.0%, within tolerance | 91.5% |
| 2025-01 | **4.441** | **−1.5%, within tolerance** | 87.7% |

The 2025-01 run also reports 59.6% MAPE and a 34.7% MAE improvement over
same-month naive persistence (the stored 25 h lag). All three scored months
remain within the ±15% tolerance against the pinned `gbm_lgbm_tuned` baseline
derived from `reports/models/serving/meta.json`.

## Weather and artifacts

For hours on rain days (daily GHCN PRCP ≥ 1 mm broadcast to all 24 hours), raw
mean-pickup ratios versus dry days are
about 0.90× for Unknown/N/A, 0.92× for Queens, and 0.93× for Staten Island.
Manhattan is 0.97×, Bronx 1.03×, and EWR 1.08×. These raw group ratios do not
normalize hour-of-week mix and are descriptive associations, not causal effects.

The report and metrics are [`reports/report.html`](reports/report.html) and
[`reports/metrics.json`](reports/metrics.json). `reports/figures/` contains the
zone-demand and per-zone MAE maps, hour-borough profiles, forecast fans, p90
calibration, feature importance, transfer, and model-comparison figures. The
served model contract is in [MODEL_CARD.md](MODEL_CARD.md) and SERVING.md.

## Limits

Before 2026-12, validation split zones rather than time (fixed; earlier
selection margins are superseded). The N/A (no-borough) bucket under-covers at
84.7% against the 90% target, which is separate from demand-sparse conformal
strata. Weather contributes approximately zero to point MAE, and the rain/dry
ratios do not support causal claims. Longer-horizon forecasts and causal weather
estimates require different study contracts.

[Chronos-2](https://arxiv.org/abs/2510.15821) (Ansari et al., 2025) supports
zero-shot univariate, multivariate, and covariate-informed forecasting. Its
covariate support makes a future same-holdout arm with the weather features a
relevant comparison, but no Chronos-2 arm was run here.

Published NYC-taxi graph models such as
[Forecaster](https://arxiv.org/abs/1909.04019) and
[DMVST-VGNN](https://arxiv.org/abs/2007.15189) use different spatial grids and
experimental protocols. Without matching this study's 265-zone grid, one-hour
horizon, Q4-2024 split, and paired-row MAE, their published errors are not
comparable. This lag-and-weather GBM study establishes no ranking against either
model family.

## Common errors

| symptom | cause | fix |
|---|---|---|
| a stage above `download` fails on a missing raw parquet | stages do not fetch; `data/raw/` must be materialized first | run `uv run python -m mobility.cli download` or `uv run python -m mobility.cli all`; on a tight-RAM machine close memory hogs, since the bounded 12-month yellow slice is the supported configuration |

## Figures

| figure | file |
|---|---|
| actual vs pred top5 | [reports/figures/actual_vs_pred_top5.html](reports/figures/actual_vs_pred_top5.html) |
| borough mae | [reports/figures/borough_mae.html](reports/figures/borough_mae.html) |
| conformal coverage | [reports/figures/conformal_coverage.html](reports/figures/conformal_coverage.html) |
| eda trips profile | [reports/figures/eda_trips_profile.html](reports/figures/eda_trips_profile.html) |
| gbm feature importance | [reports/figures/gbm_feature_importance.html](reports/figures/gbm_feature_importance.html) |
| gbm vs nn | [reports/figures/gbm_vs_nn.html](reports/figures/gbm_vs_nn.html) |
| green transfer | [reports/figures/green_transfer.html](reports/figures/green_transfer.html) |
| hour borough heatmap | [reports/figures/hour_borough_heatmap.html](reports/figures/hour_borough_heatmap.html) |
| p90 band | [reports/figures/p90_band.html](reports/figures/p90_band.html) |
| p90 calibration | [reports/figures/p90_calibration.html](reports/figures/p90_calibration.html) |
| weather elasticity | [reports/figures/weather_elasticity.html](reports/figures/weather_elasticity.html) |
| zone demand map | [reports/figures/zone_demand_map.html](reports/figures/zone_demand_map.html) |
| zone fan | [reports/figures/zone_fan.html](reports/figures/zone_fan.html) |
| zone hour heatmap | [reports/figures/zone_hour_heatmap.html](reports/figures/zone_hour_heatmap.html) |
| zone residual map | [reports/figures/zone_residual_map.html](reports/figures/zone_residual_map.html) |

