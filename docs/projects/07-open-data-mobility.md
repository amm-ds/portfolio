# 07 · Urban Mobility Demand Intelligence

**Domain:** data engineering + ML · **Data:** NYC TLC yellow-taxi 2024 (41.2M
trips) + NOAA GHCN-Daily weather · **Status:** flagship — complete

> Next-hour NYC taxi demand on 41.2M 2024 trips + weather: on Oct–Dec holdout, served GBM cuts MAE 15.0% vs yesterday (4.68 vs 5.50) and 8.4% vs last-week (within 7-day-block noise, CI [−1.139, 0.192]); 90% band hits 90.8% coverage.
>
> **TL;DR:** NYC taxi fleet planners staging vehicles and driver shifts one hour
> ahead across 265 zones — demand must be forecast before it arrives.
> The served tuned GBM removes **8.4% of forecast error** vs timestamp-aligned
> same-hour-last-week (within seven-day-block noise; significant under zone clusters) and **15.0%** vs same-hour-yesterday on paired holdout rows,
> with a p90 staffing band that covered 90.8% of test zone-hours (84.7% in zones without a borough).
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility)

![Zone-hour pickup demand concentrates in Midtown/Manhattan cores and the JFK/EWR airports — the busiest zone averages 213.9 pickups/hour across the 265-zone grid.](../assets/projects/07-open-data-mobility/zone_demand_map.png){ width="100%" }

**Flagship — complete.** End-to-end next-hour forecasting on 41.2M NYC
yellow-taxi trips (2024) joined with NOAA GHCN-Daily weather. Lazy/streaming
Polars runs within an 8 GB memory budget (peak RSS is not committed); monthly
data-quality gates and an embargoed temporal split keep the Q4 test window
out of model selection. Each forecast is issued one hour before its target
hour begins; `lag_1` is the latest completed hour at issue time.

## Acceptance gates

- Cut MAE at least 20% below same-hour-yesterday on the frozen Q4 holdout.
- Reach 90% p90 coverage within about two percentage points overall, while
  reporting the separate no-borough exception and demand-group coverage.
- Keep the full pipeline under 8 GB RAM and reproducible with one command.
- Select on embargoed validation only; a better test score cannot promote a
  challenger after the freeze.

The original accuracy comparison used a stored target−25 h lag. Against the
correctly aligned 24 h baseline, the served model's 15.0% reduction does not
meet the stated 20% gate.

## Key results (temporal holdout Oct–Dec 2024, 584,855 zone-hours)

The served `gbm_tuned` removes **8.4% of forecast error** vs timestamp-aligned
same-hour-last-week (within seven-day-block noise: CI `[−1.139, 0.192]` MAE)
and **15.0%** vs same-hour-yesterday (4.676 vs 5.107 and
5.504 MAE on 584,590 paired rows). Tuning versus the default GBM remains a
test-side within-noise observation. Validation margins are separate: served GBM 3.165 at 30 trials, LightGBM 3.173
and XGBoost 3.182 at 15 trials each. Paired validation intervals
(`reports/validation_paired_intervals.json`) exclude zero under seven-day blocks
(vs LightGBM ΔMAE −0.013, CI [−0.024, −0.004]; vs XGBoost ΔMAE −0.020, CI
[−0.037, −0.003]) and cross zero under whole-zone clusters ([−0.058, 0.017] and
[−0.059, 0.014] across 16 zones in the HPO slice). The xGB challenger wins on Q4 (`4.487` vs `4.676`)
but loses on embargoed validation (`3.182` vs `3.165`), so it is not promoted
on test performance.
Corrected MASE is 0.892 using the aligned in-sample 24 h scale of 5.243
pickups/hour.

The committed run table below retains its legacy MASE values and ΔMAE against
the stored target−25 h lag, now labelled explicitly:

| run | MAE | RMSE | MAPE | legacy MASE (25 h scale) | ΔMAE vs stored 25 h lag |
|---|---|---|---|---|---|
| naive lag-24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 | — |
| GBM mean | 4.667 | 15.096 | 62.0% | 0.761 | −28.4% |
| GBM tuned (30 Optuna trials) ← served | 4.676 | 15.189 | 61.6% | 0.763 | −28.3% |
| **GBM xgb tuned (15 trials) ← best test MAE** | **4.487** | **14.785** | **58.2%** | **0.732** | **−31.2%** |
| GBM lgbm tuned (15 trials) | 4.582 | 14.794 | 59.9% | 0.747 | −29.7% |
| TemporalNet (torch, log1p target) | 5.510 | 19.686 | 54.5% | 0.899 | −15.5% |
| TemporalNet tuned (10 trials) | 5.178 | 21.580 | 57.5% | 0.845 | −20.5% |

The TemporalNet ΔMAE values above are only against the stored 25 h lag.
TemporalNet is slightly worse than aligned 24 h (5.510 versus 5.504 MAE), while
tuned TemporalNet beats aligned 24 h (5.178 versus 5.504) but not aligned 168 h
(5.107). This comparison crosses row sets: model scores use 584,855 holdout rows,
while aligned baselines use 584,590 inner-joined rows.

`analysis.aligned_seasonal_naive` adds correctly aligned 24 h and 168 h MAEs of
5.504 and 5.107, respectively, on 584,590 paired rows. Against aligned 168 h,
the served GBM reduces MAE by 8.4% and xGB by 12.2%; against aligned 24 h, the
reductions are 15.0% and 18.5%. The `gbm_tuned_vs_168h` and
`gbm_xgb_tuned_vs_168h` keys record the 168 h comparisons directly.

The aligned `paired_intervals` block applies the same frozen-prediction protocol
to both models and baselines. Negative ΔMAE favors the challenger.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| served GBM tuned versus aligned 24 h | −0.828 | [−1.259, −0.326] | [−1.216, −0.485] |
| xGB versus aligned 24 h | −1.018 | [−1.424, −0.559] | [−1.425, −0.654] |
| served GBM tuned versus aligned 168 h | −0.431 | [−1.139, 0.192] | [−0.636, −0.244] |
| xGB versus aligned 168 h | −0.621 | [−1.349, 0.022] | [−0.849, −0.409] |

Both 24 h intervals exclude zero under both protocols. Both 168 h day-block
intervals include zero, while their zone-cluster intervals exclude it.

![Q4 run ladder with timestamp-aligned 24 h and 168 h MAE reference lines. The served tuned GBM removes 8.4% of forecast error vs aligned same-hour-last-week and 15.0% vs same-hour-yesterday, while the xGB challenger that won the Q4 test window loses on embargoed validation.](../assets/projects/07-open-data-mobility/gbm_vs_nn.png){ width="100%" }

Four predeclared post-freeze comparisons quantify uncertainty without changing
serving selection. For challenger-minus-baseline MAE, negative values favor the
challenger; 2,000 resamples use circular seven-day blocks or whole-zone clusters.
Here naive is the stored target−25 h lag, not the corrected 24 h baseline.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| served GBM tuned versus naive | −1.841 | [−2.338, −1.258] | [−2.464, −1.266] |
| xGB versus naive | −2.031 | [−2.503, −1.495] | [−2.691, −1.421] |
| LightGBM versus naive | −1.935 | [−2.433, −1.350] | [−2.606, −1.340] |
| xGB versus served GBM tuned | −0.190 | [−0.265, −0.115] | [−0.240, −0.143] |

The p90 band covers **90.8%** of outcomes overall against a 90% target. The
N/A **no-borough** bucket under-covers at 84.7% and is flagged separately from
the demand-sparse conformal tercile; those are different groupings. Per-borough
GBM MAE peaks in Manhattan (14.2 pickups/h) where volume peaks. Permutation
importance ranks `lag_1` first (3.31 mean MAE increase), then `lag_168` (2.58)
and `lag_24` (2.48); weather adds approximately zero to point MAE.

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
and [drift-response runbook](../runbooks/drift-response.md)). Three months
scored: 2024-11 at **+8.2%** and 2024-12 at **+7.9%** relative MAE from the
local snapshot, and the first genuinely unseen month **2025-01**, fetched
live through the checksum machinery — MAE **4.442** vs pinned 4.676
(**−5.0%**, within tolerance), MAPE 59.6%, ΔMAE vs stored 25 h lag −34.6%, p90
coverage 87.4% (slight under-cover vs the 90% target). Unseen-window
behavior is now measured: no month has regressed through 2025-01, so the
alarm path remains unwalked only because no scored month exceeded tolerance.
Reports accumulate in `reports/drift/`.

## Cross-service transfer (green taxi)

Yellow-trained weights transfer mixed: they lose green-taxi MAE to green
persistence (0.296 vs 0.212) but win RMSE (−17%) and MAPE (−18.5%). The control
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

The tuned GBM pair is persisted per `SERVING.md`; the showcase API forecast
endpoint is verified live (JFK zone 132 → 223.827 point / 251.811 p90), for
both the yellow bundle and the per-service green bundle above.

## Limits

- Against aligned same-hour-last-week (168 h), the 8.4% MAE reduction sits within seven-day-block bootstrap noise (CI `[−1.139, 0.192]`), though zone-cluster intervals exclude zero; the 15.0% reduction vs aligned 24 h does not meet the original 20% accuracy gate.
- Embargoed validation margins (`0.008–0.017` MAE across 30 vs 15 Optuna trials) carry no validation bootstrap CI; peak RSS is not committed (pipeline targets an 8 GB memory budget).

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
