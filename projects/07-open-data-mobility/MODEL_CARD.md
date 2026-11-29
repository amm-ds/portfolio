# Model Card — Urban Mobility Demand Intelligence (Project 07)

## Intended use

Next-hour yellow-taxi pickup-demand forecasts per NYC taxi zone (265 zones),
with a p90 upper uncertainty band, served at
`POST /projects/07-open-data-mobility/forecast`. The request accepts an
optional `service=yellow|green` field (default `yellow`) selecting the
per-service serving bundle; the response echoes the selected service.
Intended for operational planning: fleet staging, driver shift timing, and
staffing buffers. Horizon is **one hour**; the model is a point forecaster +
quantile band, not a long-range planner, and not a causal model of demand.

## Data

| source | slice | license |
|---|---|---|
| NYC TLC yellow taxi trips | 2024-01…2024-12, 41.2M trips (12 monthly Parquet, checksum-pinned) | NYC TLC terms of use |
| NYC TLC green taxi trips | 2024-01…2024-03 (bounded transfer study only) | NYC TLC terms of use |
| TLC taxi-zone lookup + `taxi_zones.zip` boundaries | all 265 zones | NYC TLC terms of use |
| NOAA GHCN-Daily USW00094728 (Central Park) | daily PRCP/SNOW/TMAX/TMIN, QC flags honoured | public domain (US Gov) |

Features: per-zone lags [1, 2, 24, 168], calendar (hour, day-of-week, month),
same-day weather. Target: next-hour pickups. Train < 2024-10-01 ≤ test
(pure temporal split); HPO validation = last expanding-window fold with a
24 h embargo, train side only.

**Green-taxi transfer caveat:** yellow-trained weights do **not** transfer
cleanly to green demand (March 2024: MAE 0.296 vs persistence 0.212 — wins
RMSE/MAPE, loses MAE). Per-service retraining is required before serving any
non-yellow service class — and now exists for green: `gbm_green_served`
(bundle under `reports/models/serving/green/`, wave 15) applies the measured
control recipe to all curated green history and is served via the endpoint's
`service` field; its honest out-of-sample evidence remains the wave-14
control (beats green persistence on MAE/RMSE/MAPE at two months of history).

## Metrics (Q4 2024 holdout, 584,855 zone-hours)

| run | MAE | RMSE | MAPE | legacy MASE (25 h scale) |
|---|---|---|---|---|
| naive_lag24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 |
| gbm_mean | 4.667 | 15.096 | 62.0% | 0.761 |
| **gbm_tuned (served)** | 4.676 | 15.189 | 61.6% | 0.763 |
| gbm_xgb_tuned | 4.487 | 14.785 | 58.2% | 0.732 |
| gbm_lgbm_tuned | 4.582 | 14.794 | 59.9% | 0.747 |
| temporal_net | 5.510 | 19.686 | 54.5% | 0.899 |
| temporal_net_tuned | 5.178 | 21.580 | 57.5% | 0.845 |

The stored `naive_lag24` is a target−25 h lag, not same-hour-yesterday. The
timestamp-aligned reanalysis (`analysis.aligned_seasonal_naive`) gives 24 h and
168 h seasonal-naive MAEs of 5.504 and 5.107 on 584,590 paired rows. Against
aligned 168 h, served `gbm_tuned` reduces MAE by 8.4% and xGB by 12.2%; against
aligned 24 h, the reductions are 15.0% and 18.5%. Corrected served MASE is 0.892
on the aligned in-sample 24 h scale of 5.243 pickups/hour. The model-comparison
keys and aligned `paired_intervals` block record these results directly. Both
168 h day-block intervals include zero, while both zone-cluster intervals exclude
it; both 24 h intervals exclude zero under either protocol. Each feature row
is issued at `ts` for the target hour starting at `ts + 1h`. All features are
observed at issue time, including `lag_1` from the latest completed hour. MAPE
is secondary because zero and low-demand zone-hours make it unstable.

Default-model slices (gbm_mean): per-borough test MAE — Manhattan 14.2,
Unknown 4.5, Queens 2.2, Brooklyn 1.2, N/A 0.9, Bronx 0.5, EWR 0.3,
Staten Island 0.2 pickups/hour. p90 band coverage 90.8% overall (target 90%).
Split conformal moves second-half coverage from 90.7% to 91.5%, with mean band
height rising from 7.032 to 7.124 pickups (+0.091).

Predeclared paired 95% intervals for challenger-minus-baseline MAE (2,000 frozen-
prediction resamples, seed 42) use the stored target−25 h lag as naive:

| comparison | point ΔMAE | seven-day block CI | zone-cluster CI |
|---|---:|---:|---:|
| served gbm_tuned versus naive | −1.841 | [−2.338, −1.258] | [−2.464, −1.266] |
| XGBoost versus naive | −2.031 | [−2.503, −1.495] | [−2.691, −1.421] |
| LightGBM versus naive | −1.935 | [−2.433, −1.350] | [−2.606, −1.340] |
| XGBoost versus served gbm_tuned | −0.190 | [−0.265, −0.115] | [−0.240, −0.143] |

## Limits

- **No-borough bucket:** N/A zones under-cover at 84.7%; do not staff against
  those bands. This assignment bucket is not the demand-sparse conformal stratum.
- **Weather is associative, not causal:** rain/dry ratios are raw groupbys
  without hour-of-week normalisation.
- **Per-service retraining required** for green/FHV classes (see caveat).
- **Manhattan dominates absolute error** because its demand volume is largest;
  no cross-borough relative-error comparability claim is made.
- **Serving selection is validation-based:** challengers that beat the served
  model on test (xgb −4.1% MAE) were not promoted because they lost on the
  embargoed validation window; switching on test results would be leakage.

## Reproduce

`uv run python -m mobility.cli all` (see README); metrics via
`uv run dvc metrics show`; serving artifact via `build-serving-artifact`.
