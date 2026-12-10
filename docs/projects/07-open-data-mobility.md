# 07 · Urban Mobility Demand Intelligence

**Domain:** data engineering + ML · **Data:** NYC TLC yellow-taxi 2024 (41.2M
trips) + NOAA GHCN-Daily weather · **Status:** flagship — complete

> Next-hour NYC taxi demand on 41.2M 2024 trips + weather: on Oct–Dec holdout, served LightGBM cuts MAE 18.1% vs yesterday (4.51 vs 5.50) and 11.8% vs last-week (within 7-day-block noise, CI [−1.321, 0.038]); 90% band hits 90.9% coverage.
>
> **TL;DR:** NYC taxi fleet planners staging vehicles and driver shifts one hour
> ahead across 265 zones — demand must be forecast before it arrives.
> The served `gbm_lgbm_tuned` (promoted over `gbm_tuned` under the unchanged
> validation-MAE rule) removes **11.8% of forecast error** vs timestamp-aligned
> same-hour-last-week (within seven-day-block noise; significant under zone clusters) and **18.1%** vs same-hour-yesterday on paired holdout rows,
> with a p90 staffing band that covered 90.9% of test zone-hours (84.7% in zones without a borough).
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility)

![Zone-hour pickup demand concentrates in Midtown/Manhattan cores and the JFK/EWR airports — the busiest zone averages 213.9 pickups/hour across the 265-zone grid.](../assets/projects/07-open-data-mobility/zone_demand_map.png){ width="100%" }

**Flagship — complete.** End-to-end next-hour forecasting on 41.2M NYC
yellow-taxi trips (2024) joined with NOAA GHCN-Daily weather. Lazy/streaming
Polars runs within an 8 GB memory budget (peak RSS is not committed); monthly
data-quality gates and time-ordered validation on the last ~20% of the training
hours (all 265 zones), with a 24-hour gap before it, keep the Q4 test window
out of model selection. Each forecast is issued one hour before its target
hour begins; `lag_1` is the latest completed hour at issue time.

## Acceptance gates

- Cut MAE at least 20% below same-hour-yesterday on the frozen Q4 holdout.
- Reach 90% p90 coverage within about two percentage points overall, while
  reporting the separate no-borough exception and demand-group coverage.
- Keep the full pipeline under 8 GB RAM and reproducible with one command.
- Select on time-ordered validation (last ~20% of training hours across all 265
  zones, with a 24-hour gap before it) only; a better test score cannot promote
  a challenger after the freeze.

The original accuracy comparison used a stored target−25 h lag. Against the
correctly aligned 24 h baseline, the served model's 18.1% reduction does not
meet the stated 20% gate.

## Key results (temporal holdout Oct–Dec 2024, 584,855 zone-hours)

**Served arm changed after fixing the validation split:** under the unchanged
validation-MAE serving rule, `gbm_lgbm_tuned` replaces `gbm_tuned` as the served
model. The served `gbm_lgbm_tuned` removes **11.8% of forecast error** vs
timestamp-aligned same-hour-last-week (within seven-day-block noise: CI
`[−1.321, 0.038]` MAE) and **18.1%** vs same-hour-yesterday (4.506 vs 5.107 and
5.504 MAE on 584,590 paired rows). On time-ordered validation on the last ~20%
of the training hours (all 265 zones, `2024-09-15 06:00` to `2024-09-30 23:00`,
with a 24-hour gap after `2024-09-14 05:00`), `gbm_lgbm_tuned` scores **4.557**
HPO `best_val_mae` at 15 trials vs `gbm_xgb_tuned` **4.572** at 15 trials and
`gbm_tuned` **4.595** at 30 trials (used by `select_serving_arm`). Paired
validation intervals (`reports/validation_paired_intervals.json`, 265 zones, 16
one-day blocks, computed from refits of the frozen `best_params` at `seed=42`:
`refit_val_mae` 4.556 LightGBM, 4.579 XGBoost, 4.644 `gbm_tuned`) show
`gbm_lgbm_tuned` beats `gbm_tuned` under both protocols (`gbm_tuned` minus
LightGBM ΔMAE +0.088, 1-day-block CI [0.027, 0.144], zone-cluster CI
[0.010, 0.176]), while `gbm_tuned` minus XGBoost (ΔMAE +0.065) crosses zero on
1-day blocks ([−0.008, 0.148]) and excludes zero on zone clusters
([0.001, 0.127]); the LightGBM edge over XGBoost (ΔMAE −0.022) crosses zero
under both ([−0.062, 0.028] and [−0.077, 0.025]). `gbm_lgbm_tuned` also achieves
the lowest Q4 test MAE (`4.507` vs `4.515` for `gbm_xgb_tuned` and `4.674` for
`gbm_tuned`).
Corrected MASE is 0.859 using the aligned in-sample 24 h scale of 5.243
pickups/hour.

The committed run table below retains its legacy MASE values and ΔMAE against
the stored target−25 h lag, now labelled explicitly:

| run | MAE | RMSE | MAPE | legacy MASE (25 h scale) | ΔMAE vs stored 25 h lag |
|---|---|---|---|---|---|
| naive lag-24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 | — |
| GBM mean | 4.626 | 15.140 | 61.4% | 0.755 | −29.0% |
| GBM tuned (30 Optuna trials) | 4.674 | 15.190 | 61.4% | 0.762 | −28.3% |
| GBM xgb tuned (15 trials) | 4.515 | 14.932 | 58.5% | 0.736 | −30.7% |
| **GBM lgbm tuned (15 trials) ← served & best test MAE** | **4.507** | **14.507** | **60.7%** | **0.735** | **−30.9%** |
| TemporalNet (torch, log1p target) | 6.131 | 21.473 | 63.3% | 1.000 | −5.9% |
| TemporalNet tuned (10 trials) | 6.431 | 26.103 | 63.1% | 1.049 | −1.3% |

The TemporalNet ΔMAE values above are only against the stored 25 h lag. Both
TemporalNet arms trail the aligned 24 h baseline (`6.131` and `6.431` vs `5.504`
MAE). This comparison crosses row sets: model scores use 584,855 holdout rows,
while aligned baselines use 584,590 inner-joined rows.

`analysis.aligned_seasonal_naive` adds correctly aligned 24 h and 168 h MAEs of
5.504 and 5.107, respectively, on 584,590 paired rows. Against aligned 168 h,
the served LightGBM reduces MAE by 11.8%, xGB by 11.6%, and `gbm_tuned` by
8.5%; against aligned 24 h, the reductions are 18.1%, 18.0%, and 15.1%.

The aligned `paired_intervals` block applies the same frozen-prediction protocol
to the tuned tree models and baselines. Negative ΔMAE favors the challenger.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| served LightGBM versus aligned 24 h | −0.997 | [−1.399, −0.525] | [−1.417, −0.626] |
| xGB versus aligned 24 h | −0.989 | [−1.414, −0.499] | [−1.393, −0.633] |
| GBM tuned versus aligned 24 h | −0.830 | [−1.227, −0.370] | [−1.213, −0.488] |
| served LightGBM versus aligned 168 h | −0.600 | [−1.321, 0.038] | [−0.837, −0.379] |
| xGB versus aligned 168 h | −0.592 | [−1.297, 0.030] | [−0.810, −0.392] |
| GBM tuned versus aligned 168 h | −0.433 | [−1.163, 0.218] | [−0.632, −0.243] |

All 24 h intervals exclude zero under both protocols. All 168 h day-block
intervals include zero, while their zone-cluster intervals exclude it.

![Q4 run ladder with timestamp-aligned 24 h and 168 h MAE reference lines. Validation-selected LightGBM (teal) removes 11.8% of forecast error vs aligned same-hour-last-week and 18.1% vs same-hour-yesterday and also posts the lowest Q4 test MAE (4.507).](../assets/projects/07-open-data-mobility/gbm_vs_nn.png){ width="100%" }

Four predeclared post-freeze comparisons quantify uncertainty without changing
serving selection. For challenger-minus-baseline MAE, negative values favor the
challenger; 2,000 resamples use circular seven-day blocks or whole-zone clusters.
Here naive is the stored target−25 h lag, not the corrected 24 h baseline.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| GBM tuned versus naive | −1.843 | [−2.304, −1.298] | [−2.456, −1.276] |
| xGB versus naive | −2.003 | [−2.495, −1.435] | [−2.657, −1.402] |
| served LightGBM versus naive | −2.011 | [−2.478, −1.460] | [−2.675, −1.392] |
| xGB versus GBM tuned | −0.159 | [−0.207, −0.109] | [−0.225, −0.103] |

The served LightGBM p90 band covers **90.9%** of outcomes overall against a 90%
target. The N/A **no-borough** bucket under-covers at 84.7% and is flagged
separately from the demand-sparse conformal tercile; those are different
groupings. Per-borough GBM MAE peaks in Manhattan where volume peaks.
Permutation importance (computed on `gbm_tuned` rather than served
`gbm_lgbm_tuned` so the torch-enabled evaluation process stays separate from
LightGBM's OpenMP runtime on macOS; both arms share the same 11 features) ranks
`lag_168` first (3.59 mean MAE increase), then `lag_1` (3.38) and `lag_24`
(2.38); weather adds approximately zero to point MAE.

The weather figure shows raw mean-pickup ratios for hours on rain days versus
dry days: Queens 0.92×, Staten Island 0.93×, Manhattan 0.97×, and EWR 1.08×.
Per-group sample counts are not committed. They have no hour-of-week
normalization and describe associations only, not weather effects.

![Raw rain-versus-dry mean-pickup ratios on the test window; these descriptive associations are not causal weather effects](../assets/projects/07-open-data-mobility/weather_elasticity.png){ width="100%" }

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

## Drift observatory

Monitoring is running software, not just a runbook: the scheduled
`.github/workflows/drift-observatory.yml` workflow scores each newly published
TLC month against the persisted serving model with training-identical
features, no retraining (mechanics, exit codes, and response steps:
[project README](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility)
and [drift-response runbook](../runbooks/drift-response.md)). The pinned
baseline derives dynamically from `reports/models/serving/meta.json`
(`gbm_lgbm_tuned`, pinned Q4 MAE `4.507`). Three months scored: 2024-11 at MAE
**4.908** (**+8.9%**, p90 91.0%) and 2024-12 at MAE **4.776** (**+6.0%**, p90
91.5%) from the local snapshot, and the first genuinely unseen month
**2025-01**, fetched live through the checksum machinery — MAE **4.441** vs
pinned 4.507 (**−1.5%**, within tolerance), MAPE 59.6%, ΔMAE vs stored 25 h
lag −34.7%, p90 coverage 87.7% (slight under-cover vs the 90% target).
Unseen-window behavior is now measured: no month has regressed through 2025-01,
so the alarm path remains unwalked only because no scored month exceeded
tolerance. Reports accumulate in `reports/drift/`.

## Cross-service transfer (green taxi)

Yellow-trained weights transfer mixed: they lose green-taxi MAE to green
persistence (0.309 vs 0.212) but win RMSE (−17%) and MAPE (−18.9%). The control
arm settles why — a GBM retrained on green's own two months of history
(`gbm_green_retrained`, 337k zone-hours) beats green persistence on **all
three** metrics (MAE 0.180 vs 0.212, RMSE 0.688 vs 1.100, MAPE 66.4% vs
81.8%): the gap is a service-distribution difference with a measured fix, so
budget a per-service retraining run before extending to a new vehicle class.

Per-service retraining is productionized: the green model is fit on
all **534,240** curated green zone-hours with the measured control recipe
(default GBM family on the service's own history + quantile-0.9 p90 twin) and
persisted as `gbm_green_served` under `reports/models/serving/green/` in the
identical three-file contract, indexed by a typed `services.json` registry
(`yellow` root, `green` subdir). The showcase API forecast endpoint routes it:
`service` is an optional request field (default `"yellow"`, response echoes
the selected service; unknown service → 422), verified by deterministic API
tests against the committed bundles.

## Serving

The served `gbm_lgbm_tuned` pair is persisted per `SERVING.md`; the showcase API
forecast endpoint is verified live (JFK zone 132 → 216.710 point / 263.405 p90),
for both the yellow bundle and the per-service green bundle above.

## Limits

- Before 2026-12, validation split zones rather than time (fixed; earlier selection margins are superseded).
- Against aligned same-hour-last-week (168 h), the 11.8% MAE reduction sits within seven-day-block bootstrap noise (CI `[−1.321, 0.038]`), though zone-cluster intervals exclude zero (`[−0.837, −0.379]`); the 18.1% reduction vs aligned 24 h does not meet the original 20% accuracy gate.
- Paired validation intervals (`reports/validation_paired_intervals.json`, 265 zones, 16 one-day blocks, from `seed=42` refits with `refit_val_mae` 4.556 LightGBM / 4.579 XGBoost / 4.644 `gbm_tuned` vs HPO `best_val_mae` 4.557 / 4.572 / 4.595) confirm `gbm_lgbm_tuned` beats `gbm_tuned` under both protocols (`gbm_tuned` minus LightGBM +0.088, 1-day-block CI `[0.027, 0.144]`, zone CI `[0.010, 0.176]`), while `gbm_tuned` minus XGBoost (+0.065) crosses zero on 1-day blocks (`[−0.008, 0.148]`) and excludes zero on zone clusters (`[0.001, 0.127]`); the LightGBM-vs-XGBoost margin (−0.022) crosses zero under both (`[−0.062, 0.028]` and `[−0.077, 0.025]`). Peak RSS is not committed (pipeline targets an 8 GB memory budget).

## Where things live

- Code + design: [projects/07-open-data-mobility](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility) — pipeline `mobility download|validate|join|features|tune|train-baselines|train-nn|evaluate|aligned-naive|dashboard|dq-report|all`, DVC stages in `dvc.yaml`
- Dataset cards: [NYC TLC](../data-registry/nyc-tlc.md) · [NOAA GHCN](../data-registry/noaa-ghcn.md)

## Data attribution

- **NYC TLC Trip Records** — NYC TLC terms of use; free, anonymous download.
  Monthly yellow-taxi Parquet, snapshot 2026-10-12, checksum-pinned.
- **NOAA GHCN-Daily** (station USW00094728, Central Park) — public domain
  (US Government work).

Both are downloaded by the pipeline itself; nothing raw is committed to git
(DVC tracks the derived data products).
