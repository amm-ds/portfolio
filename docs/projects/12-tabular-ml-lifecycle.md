# 12 · Tabular ML & Deep Learning Lifecycle

**Domain:** classical ML + deep learning ·
**Data:** UCI Bike Sharing, Capital Bikeshare hourly (17,379 rows, real, sha256-pinned) + seeded synthetic CI twin ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/)

> The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE
> on a frozen 8-week test window, against 73.0 for repeating last week: a gain of
> 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why
> it, not my neural network, is served.

My first forecast of hourly bike rentals had two quiet bugs. Its lag features,
the counts from an hour, a day and a week earlier, counted rows instead of
hours. The series has missing hours, so after a 36-hour hole in October 2012
the feature called "one hour ago" read a count from a day and a half earlier. A
pruning rule meant to keep the more informative of two near-identical
temperature columns dropped it instead.

I built the forecast for Capital Bikeshare in Washington, D.C., from public
data, and its job is to beat the rule a planner would use by habit: expect the
count from the same hour last week. Fixing both bugs made my hand-written
neural network worse and the tuned boosted trees (LightGBM) better, so the
model I serve changed. The lifecycle around it is the other deliverable: a
pinned download, 26 data-quality checks, a written feature-selection contract,
a seeded five-model ladder, and a test window no choice touches.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle)

The chart shows each candidate's single test score against three naive rules,
and that the served model is the validation leader rather than a test-score pick.

![The scored-once test window: one MAE per candidate with dashed lag 1 h, 24 h, and 168 h references — lag 24 h is the strongest naive baseline and the served LightGBM is the validation leader.](../assets/projects/12-tabular-ml-lifecycle/model_comparison.png){ width="100%" }

## How the pipeline works

Every stage follows one contract. The raw UCI zip passes a sha256 gate, then
26 data-quality checks (nulls, ranges, grid gaps) before any model is fit. The
`casual` and `registered` columns sum to the target, so I drop both at load:
keeping them would be target leakage. The series has 165 missing hours (~1%),
most of them in early 2011, plus a 36-hour gap on 2012-10-29/30 inside
validation. Lag features join on the exact wall-clock hour (`timestamp - h`)
and are NaN when that hour is missing. NaN-lag rows leave training and
validation, and the frozen test window keeps every row, with those few lag
cells median-imputed from training. The split is time-based throughout: the
final 8 weeks (1,344 rows) are the scored-once test window, the 8 weeks before
are validation (1,301 rows), and everything earlier, 14,273 rows after the lag
warm-up and the complete-case drop, is training.

Feature selection runs on evidence, not habit. Mutual information on the
training window ranks the three past-count lags first (MI 1.00 / 0.88 / 0.78
nats), and validation permutation importance gives them the same order.
Permutation does not arbitrate the near-duplicate temperature pair (`temp`
2.75 versus `atemp` −0.08), so the higher-MI rule keeps `atemp` at |r| = 0.987.
Fifteen features survive into a fully seeded ladder: seasonal naive, ridge,
random forest, LightGBM under a time-budgeted Optuna study (50 trials, 240 s),
and a PyTorch MLP with an hour embedding, Huber loss in standardized-y space,
and early stopping. Loss curves, learning curves, and a 2x2x2 regularization
ablation are committed as overfitting evidence.

## Key results (real run: UCI Bike Sharing, 17,379 rows → 1,344-row scored-once test window)

LightGBM wins clearly, against an honest bar. Validation chose it at 31.9 MAE
against the MLP's 35.1, and on the test window it misses by 23.8 rentals an
hour against 73.0 for the same hour last week. Four behaviours sit behind that
average: it misses most on late-December evenings, which it over-forecasts;
it splits by time of day and weather; it runs low on the busiest hours; and a
network variant from the ablation beats it on validation but was never a
candidate. MAE in rentals per hour is the metric, with RMSE secondary and MAPE
floored at 1 rental (near-zero hours at 4h keep MAPE high for everyone; read
MAE first). Every candidate's one test score:

| candidate | val MAE | test MAE | test RMSE | test MAPE % |
|---|---|---|---|---|
| seasonal naive (floor) | 62.4 | 73.0 | 120.0 | 129.9 |
| ridge | 56.6 | 48.7 | 72.2 | 101.1 |
| random forest | 36.2 | 26.1 | 42.4 | 62.5 |
| LightGBM (Optuna HPO) ← served | 31.9 | 23.8 | 37.1 | 53.3 |
| tabular MLP (PyTorch) | 35.1 | 27.2 | 40.4 | 47.7 |

Served LightGBM vs floor: +49.2 rentals/hour point estimate over 2,000 paired
bootstrap resamples. The hourly 95% CI is [44.4, 54.0]; day-block and
week-block sensitivity intervals are [37.4, 61.2] and [33.0, 63.8]. The
168-hour interval rests on 8 blocks. All exclude zero, and the wider block
intervals expose serial dependence rather than providing independent
confirmation.

The seasonal-naive floor is the weakest of three naive baselines: persistence
(lag 1 h) scores 65.5 test MAE and same-hour-yesterday (lag 24 h) scores 64.1,
versus 73.0 for lag 168 h (`analysis.naive_baselines`). Against the strongest,
lag 24 h, LightGBM's point gain is 40.30 rentals/hour with hourly paired-bootstrap
95% CI [35.99, 44.80], day-block CI [29.70, 52.29], and week-block CI
[33.04, 47.09] (2,000 resamples each, seeds 46/47/48; the week interval uses
8 blocks; persisted in committed `reports/metrics.json` under
`analysis.naive_baselines.gain_vs_lag_24h_ci`).

The ladder is honest about its tuning budgets. LightGBM received 50 Optuna
trials (or 240 s) while the MLP used one hand-fixed configuration
(`params.yaml`), so validation picking LightGBM (31.9 vs the MLP's 35.1; paired
validation interval +3.2 [CI +1.8, +4.5]) partly reflects tuning effort. The
ablation shows that early stopping helps when dropout is off and hurts when
dropout is on: with dropout on, turning it off improves validation MAE from
35.13 to 32.81 with weight decay and from 35.21 to 33.36 without it. Two
dropout-off rows reach 29.52 and 29.64 validation MAE, both below the served
LightGBM's 31.94, and stay post-freeze diagnostics. An equal-budget MLP HPO or
a frozen-protocol run of the best ablation variant is the next-round remedy.

The residual slices say where the remaining error lives. Late-December
evenings, which the dataset codes as "spring" because its season codes run one
season early, are over-forecast by up to 61 rentals at 17h; "winter" mornings
are under-forecast by up to 32 at 7h. Mean residual is +4.3 rentals, rising to
+13.7 for forecasts of 300–600, so the model runs low on busy hours. Holidays
enter only as binary flags, which makes calendar-event features the next test.

For outside context, [Grinsztajn et al. (NeurIPS 2022)](https://arxiv.org/abs/2207.08815)
find tree-based models state of the art on medium-sized tabular data.
[TabArena](https://arxiv.org/abs/2506.16791) finds GBDTs still strong,
foundation models leading on small IID datasets, and cross-model ensembles
advancing the state of the art. [TabPFN-TS](https://arxiv.org/abs/2501.02945)
reports the strongest covariate-informed results on fev-bench and competitive
univariate results on GIFT-Eval. I ran no foundation-model or cross-model
ensemble baseline, so these references frame the method choice rather than
supply a comparable score. The hand-written MLP losing to tuned LightGBM is
consistent with that evidence, not a general verdict on deep learning.

The histograms show the gain over the floor under all three resampling schemes;
every interval clears zero, and the block intervals are the more cautious reading.

![Three histograms of 2,000 paired resamples each: hourly rows, 24-hour blocks, and 168-hour blocks. All three 95% intervals exclude zero; the wider block intervals show serial-dependence sensitivity on the same test window.](../assets/projects/12-tabular-ml-lifecycle/bootstrap_ci.png){ width="100%" }

## Development history

The numbers in this section come from the superseded first run (v1). They use
a different recipe and a different floor, so do not combine them with the
final results above.

The first run had two defects, both now fixed. The v1 pruning rule dropped
`atemp` (the higher-information member of the `temp`/`atemp` pair), and v1 lags
shifted positionally across the missing hours, drifting up to 36 hours after
the October 2012 gap. The corrected MLP is worse (27.16 vs 25.43); the
corrected LightGBM is better (23.76 vs 25.37) and is now the served model. In
v1 the two were tied on validation (MLP − LightGBM −0.18, 95% CI [−1.71,
+1.21]), so the validation leader, the MLP, was served. The v1 floor read
positional lags too and scored 83.2, so its 57.8 gain is not comparable with
the current 49.2. The v1 run is preserved under `previous_runs.v1` in
`reports/metrics.json`, and the paired v1→v2 comparison with block-bootstrap
CIs stays in `reports/sensitivity_pruning_lags.json`. Paired on the same test
hours with 24-hour blocks, the MLP's change is +1.73 [+0.64, +2.77] and
LightGBM's is −1.61 [−2.98, −0.38].

## Limits

- Single-city, two-year UCI Bike Sharing dataset (`17,379` rows, `1,344`-row scored-once test window); transfer to other cities or demand regimes is unmeasured. Holidays are binary flags, and the late-December over-forecast and under-forecast bias (mean residual +4.3) remain open.
- Model selection and early stopping used validation only; ablation test scores are post-freeze diagnostics, not selection evidence. Day-block and week-block intervals are sensitivity analyses on the same test window, not independent confirmations.
- The seasonal-naive floor is the weakest of three naive rules. Day-block (`[29.70, 52.29]`) and week-block (`[33.04, 47.09]`) intervals against `lag_24` are persisted in `reports/metrics.json` (`analysis.naive_baselines.gain_vs_lag_24h_ci`); the week interval uses 8 blocks.
- LightGBM got a 50-trial search and the MLP one hand-fixed configuration, so part of the validation gap is tuning effort. The best ablation row (29.5 validation MAE) beats the served LightGBM (31.9) but was never a candidate and needs its own frozen-protocol run.
- MAPE denominators are floored at 1 rental; read MAE first.

## Artifacts and reproduction

The full protocol (time-based split, judging rules, 2,000 paired bootstrap
resamples of the per-row MAE delta), versions and hardware live in
`reports/evaluation_metadata.json`; per-candidate tables and figures in
`reports/`. A seeded synthetic twin regenerates the same schema offline
and runs the whole path in CI without touching the network.
