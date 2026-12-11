"""Constants and result container for the M5 subset track (protocol ``m5_direct_v1``)."""

from dataclasses import dataclass
from typing import Any

import pandas as pd

PROTOCOL = "m5_direct_v1"
HORIZON = 28
N_ORIGINS = 10
N_SELECTION_ORIGINS = 8  # the LAST N_ORIGINS - this many are scored-once test
MIN_TRAIN_DAYS = 1096  # >= 3 years of training history per origin
ORIGIN_SPACING_DAYS = 7
SEED = 42
BOOTSTRAP_REPS = 2000
# Default LightGBM config, used when params.yaml has no ``m5_lgbm`` block
# (the wave-24 fixed config; wave 25 tuned values live in params.yaml, written
# by ``cli tune-m5`` and read by ``evaluate-m5`` — see load_m5_lgbm_params).
LGBM_KWARGS: dict[str, Any] = {
    "n_estimators": 300,
    "learning_rate": 0.05,
    "num_leaves": 63,
    "min_child_samples": 20,
}
# Keys a params.yaml ``m5_lgbm`` block may set (anything else is ignored);
# colsample_bytree defaults to LightGBM's 1.0 when absent.
LGBM_PARAM_KEYS = (
    "n_estimators",
    "learning_rate",
    "num_leaves",
    "min_child_samples",
    "colsample_bytree",
)
#: wave 28 — the pure-L2 arm's tree count: one deterministic early-stopping
#: pass on the tuner's nested split (mirrors m5_tune's protocol, but the eval
#: metric is l2 instead of l1; the cap mirrors m5_tune.TUNE_N_ESTIMATORS_CAP —
#: the constant is duplicated here to keep m5_track importable without the
#: tuner (m5_tune imports m5_track, not the other way round)).
LGBM_L2_ES_DAYS = 56
LGBM_L2_ES_ROUNDS = 50
LGBM_L2_ES_CAP = 800
#: wave 29 — the tweedie arm's variance power: 1 < p < 2 is the
#: compound-Poisson regime the panel's zero-inflated count demand suggests;
#: fixed a priori (NO re-tuning — every other booster param is held at the
#: committed params.yaml ``m5_lgbm`` values).
LGBM_TWEEDIE_POWER = 1.1
# TSB smoothing constants — repo convention (intermittent.ALPHA), fixed a priori.
TSB_ALPHA_D = 0.1
TSB_ALPHA_P = 0.1
# Ensemble grid: simplex over the pool members, step 0.05 (wave 25; the
# wave-24 two-candidate 0.01 grid is retired with the best-two rule). Wave 27:
# the pool widens to four — xgb (a second global booster, different bias
# profile) earned its slot on selection WAPE (0.4694 vs lgbm 0.4718 on the
# wave-27 feature space) and improved the best-three blend (0.4603 vs 0.4616).
# Wave 28: the pool widens again to five with lgbm_l2 (the pure-L2 arm) — the
# WAPE-ranked convex_ensemble keeps its headline semantics; ensemble_l2 is
# the same rule under selection WRMSSE (comparison/demo material). Wave 29:
# the pool widens to eight with the tweedie arm and the two pooled-global
# arms (below). Wave 30: the ranking + weight-fitting criterion changes to
# the stability screen (see ENSEMBLE_STABILITY_LAMBDA) — the pool, the
# best-three rule, the 0.05 simplex grid and the bitwise-identity dedup are
# unchanged.
ENSEMBLE_GRID_STEP = 0.05
#: wave 30 — the stability screen's volatility penalty. Both ensembles rank
#: their pool and fit their simplex weights by
#: mean(per-origin pooled metric) + LAMBDA * population-std(...) over the 8
#: selection origins (level + fold-to-fold stability, per the M5 literature's
#: standing advice). Lambda = 1.0 fixed a priori: the wave-29 mean-only rule
#: picked a selection-fitting blend (+0.0048 test WAPE worse than wave 28),
#: and a unit volatility penalty is the neutral first calibration.
ENSEMBLE_STABILITY_LAMBDA = 1.0
ENSEMBLE_POOL = (
    "lgbm",
    "lgbm_l2",
    "xgb",
    "auto_ets",
    "auto_ces",
    "lgbm_tweedie",
    "lgbm_pool_store",
    "lgbm_pool_storecat",
)
ENSEMBLE_TOP_K = 3  # best three of the pool by the ensemble's metric enter the blend
STATISTICAL_CANDIDATES = ("seasonal_naive", "window_avg_28", "adida", "tsb")
CANDIDATES = (
    *STATISTICAL_CANDIDATES,
    "auto_ets",
    "auto_ces",
    "lgbm",
    "lgbm_l2",
    "xgb",
    "lgbm_tweedie",
    "lgbm_pool_store",
    "lgbm_pool_storecat",
    "convex_ensemble",
    "ensemble_l2",
)
NAIVE = "seasonal_naive"
DENSE_CLASSES = ("smooth", "erratic")
#: demo catalog quota per (store x class) cell -> 3 stores x 2 classes x 4 = 24.
CATALOG_PER_CELL = 4
#: candidates whose per-series curves the demo sidecar retains (every shipped
#: curve candidate plus any candidate the demo blend needs verifiable — the
#: payload raises if a committed ensemble member has no sidecar curves).
#: wave 28: lgbm_l2 and ensemble_l2 join (the demo ships both L1/L2 curves).
#: wave 29: the tweedie/pooled arms join, so a wave-29 pool member admitted to
#: the committed blend always has sidecar curves (the payload guard above).
SIDECAR_CANDIDATES = (
    "seasonal_naive",
    "auto_ets",
    "auto_ces",
    "lgbm",
    "lgbm_l2",
    "xgb",
    "lgbm_tweedie",
    "lgbm_pool_store",
    "lgbm_pool_storecat",
    "convex_ensemble",
    "ensemble_l2",
)
#: the demo sidecar artifact (per-series catalog curves at the test origins).
CATALOG_FORECASTS_NAME = "catalog_forecasts.parquet"
CATALOG_RULE = (
    "deterministic: within each (store, class) cell, series are ordered by "
    "total panel volume descending (ties -> unique_id) and the evenly spaced "
    "ranks [0, 1, len//2, len-1] (first CATALOG_PER_CELL of them) are picked, "
    "so every cell spans high/mid/low volume"
)

METRIC_DEFINITIONS = {
    "mae": "mean |actual - forecast| over the scored (series x day) cells",
    "wape": "sum |actual - forecast| / sum actual over the scored cells "
    "(pooled volume-weighted absolute percentage error)",
    "rmae": "candidate pooled MAE / seasonal_naive pooled MAE over the same "
    "cells (< 1 beats the naive floor); a zero naive MAE floors the ratio at 1.0",
    "wrmsse": "per (series x origin) unit: sqrt(MSE over the 28 scored days / "
    "in-sample MSE of the one-step seasonal-naive-28 over the series' training "
    "window); zero-denominator units excluded; 'wrmsse' = mean over units, "
    "'wrmsse_weighted' = weighted by the training-window volume. NOTE: the "
    "official M5 denominator is the lag-1 random walk; this track uses the "
    "seasonal-naive-28 denominator per the wave-24 plan (a stricter scale for "
    "weekly-seasonal dense demand)",
    "peak_mae": "MAE on the window's top-decile-by-actual days (k = ceil(0.1*28) = 3)",
    "win_rate_vs_naive": "share of series whose pooled test |error| is below the "
    "seasonal_naive pooled test |error|",
    "pinball": "mean pinball loss at the stated quantile over the test cells",
    "coverage_80": "share of test actuals inside the per-series scaled "
    "split-conformal 80% band (pooled and by volume class)",
    "next_week_wape": "pooled WAPE over h=1..7 of EVERY rolling origin (each "
    "origin's first-week forecast is one deployed weekly forecast, so the 10 "
    "origins are 10 weekly service evaluations rolled together) — the rolling "
    "next-week service number; reported pooled, per volume class, and with "
    "the paired cluster-bootstrap gap vs seasonal_naive",
    "weekly_block_wape": "pooled WAPE per 7-day block of the 28-day horizon "
    "(wk1 = h1-7, wk2 = h8-14, wk3 = h15-21, wk4 = h22-28) over the 2 "
    "scored-once test origins — the honest error-growth shape of the "
    "month-ahead view",
    "bias": "mean(forecast - actual) / mean(actual) over the scored cells — "
    "the pooled relative over/under-forecast (positive = over-forecast); "
    "NaN when the scored volume is 0",
    "stability": "population std (ddof=0) of the per-origin pooled WAPE across "
    "the 8 selection origins — how steadily a candidate scores origin to "
    "origin, selection data only",
    "zero_day_accuracy": "share of scored points with actual == 0 whose "
    "forecast is < 0.5 (a 'quiet-day hit'); NaN when the scored block has no "
    "zero-actual points — reported pooled and for the intermittent class",
    "ensemble_screen": "wave-30 ensemble criterion: mean + 1.0 x population std "
    "of the per-origin pooled metric (WAPE for convex_ensemble, WRMSSE for "
    "ensemble_l2) across the 8 selection origins; ranks the pool AND fits the "
    "simplex weights (blend values computed exactly from the forecast-level "
    "convex combination, not from member metric summaries). Motivation: the "
    "M5 literature's advice to weigh fold-to-fold stability alongside average "
    "accuracy — the wave-29 mean-only (pooled) rule picked a blend +0.0048 "
    "test WAPE worse than wave 28",
}


@dataclass
class M5Result:
    """In-memory result: the JSON blocks plus the report-figure payload."""

    metrics: dict[str, Any]
    probabilistic: dict[str, Any]
    metadata: dict[str, Any]
    catalog_frame: pd.DataFrame
    catalog_meta: dict[str, Any]
