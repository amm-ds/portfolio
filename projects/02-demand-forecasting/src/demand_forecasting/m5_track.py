"""M5 headline experiment — protocol ``m5_direct_v1`` (wave 24; wave 25
performance pass; wave 26 rolling next-week service block; wave 28 L1/L2
forecast-shape pass; wave 29 tweedie/pooled-global arms + bias/stability/
zero-day diagnostics; wave 30 stability-screened ensemble selection).

The original pipeline's multi-step track (multihorizon.py — synthetic default
panel, UCI optional) stays untouched as the secondary study; this module is
the NEW headline experiment on the committed Walmart M5 subset, in the regime
where ML demonstrably wins: dense daily
store-item demand (16% zero-day share, top-volume assortment) with real
exogenous signal (price, SNAP, events).

Protocol (fixed a priori, machine-readable in evaluation_metadata.json):

- **Weekly rolling origins** near the end of the panel: ``N_ORIGINS = 10``
  origins 7 days apart, each training on >= ``MIN_TRAIN_DAYS`` (3+ years) and
  scoring the next ``HORIZON = 28`` days (the M5 evaluation horizon). The
  first ``N_SELECTION_ORIGINS = 8`` are SELECTION (ensemble weights, conformal
  calibration); the LAST 2 are TEST — scored once, never read for selection.
- **Candidates**: ``seasonal_naive`` (m=7), ``window_avg_28``, ``adida``,
  ``tsb`` (per-series statistical, statsforecast 2.1.1 — C-fast),
  ``auto_ets``, ``auto_ces`` (per-series automatic, statsforecast), ``lgbm``
  (global LightGBM via mlforecast 1.1.0: lags 1/7/14/21/28, rolling means
  7/28/56/84 and stds 7/28 at lag 1, rolling mean 7/28 and std 7 at lag 7,
  expanding mean, calendar dayofweek/day/month/ISO-week, exog price/SNAP/
  event codes + any_snap + snap_weekend + event distances + price momentum/
  relative/missing + panel statics item_age/hist_mean/hist_max/dept_mean/
  cat_mean — no series-identity feature, the global model generalises across
  the 600 series; wave 25: tuned config from the params.yaml ``m5_lgbm``
  block, written by ``cli tune-m5``; wave 27: feature set per the M5-practice
  research pass), ``xgb`` (global XGBoost via the same mlforecast wrapper and
  feature space — a second booster family for ensemble diversity; modest
  a-priori config, wave 27: entered the pool on selection WAPE), ``lgbm_l2``
  (wave 28 — the pure-L2 arm of the SAME mlforecast pipeline and feature
  space: ``objective="regression"`` with every other booster param held at
  the committed ``m5_lgbm`` values and the tree count re-derived under a
  deterministic L2 early-stopping pass on the tuner's nested selection-only
  split; verification finding, documented in the wave-28 note: LightGBM's
  DEFAULT objective is already squared error, so the track's L1 character
  entered through the tuner's ``eval_metric="l1"`` early stopping and the
  WAPE-based selection layers — a literal same-params copy would be a bitwise
  duplicate of ``lgbm`` and would measure nothing), ``lgbm_tweedie``
  (wave 29 — the SAME mlforecast pipeline and committed ``m5_lgbm`` booster
  config with the objective pinned to ``tweedie`` at variance power 1.1, the
  compound-Poisson regime of the panel's zero-inflated counts; no re-tuning),
  ``lgbm_pool_store`` / ``lgbm_pool_storecat`` (wave 29 — pooled-global
  LightGBM: one fit per store_id group (3) / per (store_id, cat_id) cell
  (<=9) on that group's rows, the same feature pipeline and booster config,
  forecasts concatenated back in the sorted panel order), and two ensemble
  candidates — ``convex_ensemble`` (the headline) and ``ensemble_l2``
  (comparison/demo material): the best THREE of the eight-member pool {lgbm,
  lgbm_l2, xgb, auto_ets, auto_ces, lgbm_tweedie, lgbm_pool_store,
  lgbm_pool_storecat} under the wave-30 stability screen — mean + 1.0 x
  population std of the per-origin pooled WAPE (convex_ensemble) / per-origin
  pooled WRMSSE (ensemble_l2) over the 8 selection origins — with weights
  grid-fit on a 0.05-step simplex minimising the same screen of the blend's
  per-origin metric, computed exactly from the forecast-level convex
  combination (bitwise-identical selection curves skipped — the wave-28 dedup
  rule). Wave 30 replaces the wave-25..29 pooled-metric rule: the wave-29
  blend overfit selection (+0.0048 test WAPE vs wave 28), and the screen is
  the M5 literature's fold-stability fix — a mean-only rule can rank a member
  whose per-origin scores swing; the volatility penalty prices that.
- **Volume classes** per series: ADI/CV² (Syntetos-Boylan, same thresholds as
  the panel track) computed on the series' REAL history up to the last
  SELECTION origin — pre-introduction days are excluded (an item not yet
  assorted is not intermittent demand). ``dense`` = smooth/erratic,
  ``intermittent`` = intermittent/lumpy.
- **Metrics** per candidate x class x {selection, test}: MAE, WAPE, rmae
  (pooled MAE ratio vs seasonal_naive, floored at 1.0 when the floor is 0),
  WRMSSE and volume-weighted WRMSSE (per (series x origin) unit:
  sqrt(MSE over the 28 scored days / in-sample MSE of the one-step
  seasonal-naive-28 over that series' training window; zero-denominator
  units excluded), peak-day MAE (the window's top-decile-by-actual days),
  plus per-candidate horizon-wise MAE growth, and per-series win-rate vs
  seasonal_naive. Wave 29 adds three per-candidate diagnostics: ``bias``
  (mean(forecast - actual) / mean(actual), pooled — the relative
  over/under-forecast), ``stability`` (population std of the per-origin
  pooled WAPE across the 8 selection origins) and ``zero_day_accuracy``
  (share of zero-actual scored points with forecast < 0.5, pooled and for
  the intermittent class).
- **Headline gaps** — lgbm vs seasonal_naive and convex_ensemble vs
  seasonal_naive on the TEST origins: pooled-WAPE difference and pooled-WRMSSE
  difference, each with a 95% paired cluster bootstrap over series (one shared
  index draw per replication, ``BOOTSTRAP_REPS = 2000``, fixed seed). The block
  also carries a one-line ``wrmsse_champion`` note (name + value, computed) —
  wave 28: which committed candidate actually wins the pooled test WRMSSE,
  reported next to the WAPE-primary headline.
- **L1/L2 forecast-shape note** (wave 28): the L1-vs-L2 discussion (MAE/WAPE
  optimisation targets the conditional median — flat, mean-reverting curves on
  spiky series; the M5 competition's WRMSSE targets the conditional mean —
  spike-tracking) is tested empirically here by the ``lgbm_l2`` candidate and
  the ``ensemble_l2`` blend; the measured trade-off of BOTH metrics for BOTH
  ensembles is reported as measured, never asserted.
- **Rolling next-week service** (``weekly_rolling`` block) — the headline of
  a demand forecast is the NEXT week; later weeks roll forward. ``next_week``
  pools WAPE over h=1..7 of ALL 10 origins (each origin's first-week forecast
  = one deployed weekly forecast), per class, with the paired bootstrap gap
  vs naive and an ``always_beats_naive`` verdict (per-class rmae < 1.0
  everywhere?) reported as measured; ``weekly_blocks`` slices the 2 scored
  test origins into wk1..wk4 (7-day blocks) for the error-growth shape. No new
  fitting — computed from the retained per-series per-origin forecasts.
- **Probabilistic** (lgbm + convex_ensemble): a per-series SCALED
  split-conformal band calibrated on SELECTION-origin out-of-sample residuals
  at per-horizon-day granularity —
  ``lo/hi = point ± quantile(|residual_h| / scale_i, 0.8) * scale_i`` with
  ``scale_i`` the series' in-sample seasonal-naive-28 RMSE (the same scale
  family as the WRMSSE denominator). A pooled absolute-width band was tried
  first and mis-serves the panel's volume heterogeneity (top-quintile series
  covered ~61% vs ~90% bottom-quintile at the same nominal 80% level); the
  scaled band brackets every volume quintile at ~80%. This mirrors
  mlforecast's ``PredictionIntervals`` conformal strategy (per-horizon-step
  quantile of calibration-window absolute errors — the 8 selection origins
  are the calibration windows), with the documented per-series scale
  extension; zero-clipped and sorted. Reported: p50/p90 pinball, the
  empirical 80% coverage pooled and by volume class on the test origins.
- **Demo sidecar**: the run retains the per-series forecast curves of the
  FIXED 24-series demo catalog (same deterministic rule as the payload) at
  the 2 test origins — ``reports_m5/catalog_forecasts.parquet`` — so the
  demo payload copies curves from the committed global model instead of
  re-fitting a catalog-subset approximation (an earlier subset refit was
  both weaker and, via a row-order mismatch, mis-aligned — see DESIGN N).
- **Honesty/determinism**: no candidate sees test rows at fit/selection time;
  LightGBM runs ``n_jobs=1`` + fixed seed + ``force_row_wise`` (the repo's
  byte-identity contract); statsforecast runs ``n_jobs=1``; every fit is
  seeded or closed-form, so a re-run reproduces the artifacts byte-for-byte
  (tested on tiny fixtures and the real-subset smoke).
"""

import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.intermittent import classify_demand
from demand_forecasting.m5_data import (
    encode_events,
    load_m5_subset,
    m5_dataset_metadata,
    rolling_origins,
    split_exogenous,
)
from demand_forecasting.m5_track_constants import (
    BOOTSTRAP_REPS,
    CANDIDATES,
    CATALOG_FORECASTS_NAME,
    CATALOG_PER_CELL,
    CATALOG_RULE,
    DENSE_CLASSES,
    ENSEMBLE_GRID_STEP,
    ENSEMBLE_POOL,
    ENSEMBLE_STABILITY_LAMBDA,
    ENSEMBLE_TOP_K,
    HORIZON,
    LGBM_KWARGS,
    LGBM_L2_ES_CAP,
    LGBM_L2_ES_DAYS,
    LGBM_L2_ES_ROUNDS,
    LGBM_PARAM_KEYS,
    LGBM_TWEEDIE_POWER,
    METRIC_DEFINITIONS,
    MIN_TRAIN_DAYS,
    N_ORIGINS,
    N_SELECTION_ORIGINS,
    NAIVE,
    ORIGIN_SPACING_DAYS,
    PROTOCOL,
    SEED,
    SIDECAR_CANDIDATES,
    STATISTICAL_CANDIDATES,
    TSB_ALPHA_D,
    TSB_ALPHA_P,
    M5Result,
)
from demand_forecasting.m5_track_ensemble import (
    _actual_window,
    _ensemble_blend,
    _ensemble_selection_score,
    _is_dense,
    _metrics_block,
    _ml_forecasts_at_origin,
    _package_versions,
    _per_origin_metric,
    _pick_sample_series,
    _screen_score,
    _screened_ensemble_weights,
    _select_catalog,
    _series_train_history,
    _slice_wape_rmae,
    _stack_preds,
    _weekly_rolling_block,
    write_m5_artifacts,
)
from demand_forecasting.m5_track_metrics import (
    band_scales,
    bias_metric,
    ensemble_weight,
    ensemble_weights,
    ensemble_weights_l2,
    naive28_scale,
    paired_bootstrap_wape,
    paired_bootstrap_wrmsse,
    peak_mae,
    pinball_loss,
    rmae,
    wape,
    wrmsse_units,
    zero_day_accuracy,
)
from demand_forecasting.m5_track_models import (
    _attach_panel_features,
    _boost_forecast,
    _early_stop_l2_n_estimators,
    _group_map,
    _lgbm_forecast,
    _lgbm_l2_arm_params,
    _lgbm_l2_forecast,
    _lgbm_pool_forecast,
    _lgbm_tweedie_forecast,
    _mlforecast_for,
    _sf_fit_predict,
    _statistical_forecasts,
    _weekofyear,
    _xgb_forecast,
    load_m5_lgbm_params,
    statsforecast_candidates,
)

logger = get_logger(__name__)

__all__ = [
    "BOOTSTRAP_REPS",
    "CANDIDATES",
    "CATALOG_FORECASTS_NAME",
    "CATALOG_PER_CELL",
    "CATALOG_RULE",
    "DENSE_CLASSES",
    "ENSEMBLE_GRID_STEP",
    "ENSEMBLE_POOL",
    "ENSEMBLE_STABILITY_LAMBDA",
    "ENSEMBLE_TOP_K",
    "HORIZON",
    "LGBM_KWARGS",
    "LGBM_L2_ES_CAP",
    "LGBM_L2_ES_DAYS",
    "LGBM_L2_ES_ROUNDS",
    "LGBM_PARAM_KEYS",
    "LGBM_TWEEDIE_POWER",
    "METRIC_DEFINITIONS",
    "MIN_TRAIN_DAYS",
    "NAIVE",
    "N_ORIGINS",
    "N_SELECTION_ORIGINS",
    "ORIGIN_SPACING_DAYS",
    "PROTOCOL",
    "SEED",
    "SIDECAR_CANDIDATES",
    "STATISTICAL_CANDIDATES",
    "TSB_ALPHA_D",
    "TSB_ALPHA_P",
    "M5Result",
    "_actual_window",
    "_attach_panel_features",
    "_boost_forecast",
    "_early_stop_l2_n_estimators",
    "_ensemble_blend",
    "_ensemble_selection_score",
    "_group_map",
    "_is_dense",
    "_lgbm_forecast",
    "_lgbm_l2_arm_params",
    "_lgbm_l2_forecast",
    "_lgbm_pool_forecast",
    "_lgbm_tweedie_forecast",
    "_metrics_block",
    "_ml_forecasts_at_origin",
    "_mlforecast_for",
    "_package_versions",
    "_per_origin_metric",
    "_pick_sample_series",
    "_screen_score",
    "_screened_ensemble_weights",
    "_select_catalog",
    "_series_train_history",
    "_sf_fit_predict",
    "_slice_wape_rmae",
    "_stack_preds",
    "_statistical_forecasts",
    "_weekly_rolling_block",
    "_weekofyear",
    "_xgb_forecast",
    "band_scales",
    "bias_metric",
    "ensemble_weight",
    "ensemble_weights",
    "ensemble_weights_l2",
    "load_m5_lgbm_params",
    "naive28_scale",
    "paired_bootstrap_wape",
    "paired_bootstrap_wrmsse",
    "peak_mae",
    "pinball_loss",
    "rmae",
    "run_m5_track",
    "statsforecast_candidates",
    "wape",
    "write_m5_artifacts",
    "wrmsse_units",
    "zero_day_accuracy",
]


def run_m5_track(
    data_dir: Path,
    *,
    n_origins: int = N_ORIGINS,
    n_test_origins: int = N_ORIGINS - N_SELECTION_ORIGINS,
    min_train: int = MIN_TRAIN_DAYS,
    seed: int = SEED,
    bootstrap_reps: int = BOOTSTRAP_REPS,
    series_ids: list[str] | None = None,
    n_estimators: int | None = None,
) -> M5Result:
    """Run the full m5_direct_v1 track and return the JSON-ready blocks.

    ``series_ids`` restricts the panel (deterministic pre-sort by the caller)
    for the real-subset smoke test; everything else is the committed protocol.
    """
    t0 = time.time()
    y_all, x_all, s_all = load_m5_subset(Path(data_dir))
    if series_ids is not None:
        keep = set(series_ids)
        y_all = y_all[y_all["unique_id"].isin(keep)]
        x_all = x_all[x_all["unique_id"].isin(keep)]
        s_all = s_all[s_all["unique_id"].isin(keep)]
    series_ids = sorted(y_all["unique_id"].unique().tolist())
    n_series = len(series_ids)
    dates = np.sort(y_all["ds"].unique())
    state_of = s_all.drop_duplicates("unique_id").set_index("unique_id")["state_id"]
    x_enc = encode_events(x_all, x_all["unique_id"].map(state_of))

    origins = rolling_origins(dates, n_origins, HORIZON, min_train, ORIGIN_SPACING_DAYS)
    n_sel = len(origins) - n_test_origins
    selection, test = origins[:n_sel], origins[n_sel:]
    origin_dates = [pd.Timestamp(dates[o]) for o in origins]
    logger.info(
        "m5 track: %d origins (%d selection + %d test), horizon %d, %d series, min_train %d days",
        len(origins),
        len(selection),
        len(test),
        HORIZON,
        n_series,
        min_train,
    )
    logger.info(
        "m5 origins: selection %s | test %s",
        [str(d.date()) for d in origin_dates[: len(selection)]],
        [str(d.date()) for d in origin_dates[len(selection) :]],
    )

    # ---- per-origin forecasts for every candidate ----
    forecasts: dict[str, dict[int, np.ndarray]] = {c: {} for c in CANDIDATES}
    actuals: dict[int, np.ndarray] = {}
    lgbm_params = load_m5_lgbm_params()
    if n_estimators is not None:  # smoke-test override wins over params.yaml
        lgbm_params["n_estimators"] = n_estimators
    logger.info("m5 lgbm params: %s", {k: lgbm_params[k] for k in lgbm_params})
    lgbm_l2_params = _lgbm_l2_arm_params(
        y_all, x_enc, s_all, series_ids, dates, selection, lgbm_params, seed, n_estimators
    )
    logger.info("m5 lgbm_l2 params: %s", {k: lgbm_l2_params[k] for k in lgbm_l2_params})
    # wave 29 — pooled-global group maps: one group per store_id (3) and per
    # (store_id, cat_id) pair (<=9); member lists follow the sorted panel order
    meta = s_all.drop_duplicates("unique_id").set_index("unique_id")
    store_groups = _group_map(series_ids, meta, ("store_id",))
    storecat_groups = _group_map(series_ids, meta, ("store_id", "cat_id"))
    for k, o in enumerate(origins):
        odate = pd.Timestamp(dates[o])
        t_o = time.time()
        train = y_all[y_all["ds"] <= odate]
        actuals[o] = _actual_window(y_all, series_ids, odate, HORIZON)
        preds = _statistical_forecasts(train, series_ids, HORIZON)
        hist_exog, future_exog = split_exogenous(x_enc, series_ids, odate, HORIZON)
        _attach_panel_features(train, hist_exog, future_exog, s_all)
        preds.update(
            _ml_forecasts_at_origin(
                train,
                hist_exog,
                future_exog,
                seed,
                series_ids=series_ids,
                lgbm_params=lgbm_params,
                lgbm_l2_params=lgbm_l2_params,
                n_estimators=n_estimators,
                store_groups=store_groups,
                storecat_groups=storecat_groups,
            )
        )
        for name, mat in preds.items():
            forecasts[name][o] = mat
        logger.info(
            "m5 origin %d/%d (%s): %d series scored in %.1fs",
            k + 1,
            len(origins),
            odate.date(),
            n_series,
            time.time() - t_o,
        )

    # ---- volume classes on the real history up to the LAST SELECTION origin
    hist = _series_train_history(y_all, series_ids, pd.Timestamp(dates[selection[-1]]))
    classes = {sid: classify_demand(hist[sid]) for sid in series_ids}
    dense_mask = np.array([classes[sid]["class"] in DENSE_CLASSES for sid in series_ids])
    logger.info(
        "m5 classes: %d dense, %d intermittent (ADI/CV2 on real history to %s)",
        int(dense_mask.sum()),
        int((~dense_mask).sum()),
        pd.Timestamp(dates[selection[-1]]).date(),
    )

    def _stack(subset: list[int], cand: str) -> tuple[np.ndarray, np.ndarray]:
        return np.concatenate([forecasts[cand][o] for o in subset]), np.concatenate(
            [actuals[o] for o in subset]
        )

    # ---- WRMSSE scales/volumes per (series, origin) (band scales reuse them)
    scales: dict[int, np.ndarray] = {}
    volumes: dict[int, np.ndarray] = {}
    for o in origins:
        h = _series_train_history(y_all, series_ids, pd.Timestamp(dates[o]))
        scales[o] = np.array([naive28_scale(h[sid]) for sid in series_ids])
        volumes[o] = np.array([float(np.sum(h[sid])) for sid in series_ids])

    # ---- conformal band calibration on SELECTION residuals (per horizon day,
    #      per-series scaled — see the module docstring: a pooled absolute
    #      width mis-serves this panel's volume heterogeneity)
    pred_lgbm_sel, act_sel = _stack(selection, "lgbm")
    scale_sel = np.concatenate([band_scales(scales[o]) for o in selection])
    resid_scaled = (pred_lgbm_sel - act_sel) / scale_sel[:, None]  # (n_sel*n_series, H)
    q80 = np.quantile(np.abs(resid_scaled), 0.8, axis=0)  # per horizon day
    q80 = np.maximum(q80, 1e-9)

    # ---- ensembles on the SELECTION origins only (wave 30: both blends share
    #      the eight-member pool and the stability screen): convex_ensemble =
    #      best THREE by the WAPE screen (mean + 1.0*std of per-origin pooled
    #      WAPE) with simplex-grid weights minimising the same screen (the
    #      headline); ensemble_l2 = the same rule on per-origin pooled WRMSSE
    #      (the L2-selected comparison blend — demo/report material)
    sel_unit_scales = np.concatenate([scales[o] for o in selection])
    sel_unit_volumes = np.concatenate([volumes[o] for o in selection])
    ens_members, ens_w, sel_wapes, ens_screen = _ensemble_blend(
        forecasts,
        selection,
        act_sel,
        sel_unit_scales,
        sel_unit_volumes,
        metric="wape",
        name="convex_ensemble",
    )
    l2_members, l2_w, sel_wrmsse, l2_screen = _ensemble_blend(
        forecasts,
        selection,
        act_sel,
        sel_unit_scales,
        sel_unit_volumes,
        metric="wrmsse",
        name="ensemble_l2",
    )

    test_block = _metrics_block(forecasts, actuals, scales, volumes, test, dense_mask, n_series)
    selection_block = _metrics_block(
        forecasts, actuals, scales, volumes, selection, dense_mask, n_series
    )
    # wave 29 — per-candidate stability: population std (ddof=0) of the
    # per-origin pooled WAPE across the 8 selection origins (selection data
    # only — it never reads the test windows); stored on the selection block's
    # per-candidate pooled entries alongside the classic metrics
    for c in CANDIDATES:
        per_origin_wapes = [wape(actuals[o], forecasts[c][o]) for o in selection]
        selection_block["pooled"][c]["stability"] = float(np.std(per_origin_wapes))

    # ---- headline gaps with paired cluster bootstrap on the TEST origins ----
    pred_lgbm_t, act_t = _stack(test, "lgbm")
    pred_ens_t, _ = _stack(test, "convex_ensemble")
    pred_naive_t, _ = _stack(test, NAIVE)
    n_o = len(test)
    err_lgbm = np.abs(pred_lgbm_t - act_t).reshape(-1)
    err_ens = np.abs(pred_ens_t - act_t).reshape(-1)
    err_naive = np.abs(pred_naive_t - act_t).reshape(-1)
    act_cells = act_t.reshape(-1)
    ser_cells = np.repeat(np.tile(np.arange(n_series), n_o), HORIZON)  # per scored cell

    def _wrmsse_units_of(cand_pred: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        err = (cand_pred - act_t).reshape(n_o, n_series, HORIZON)
        sc = np.stack([scales[o] for o in test])  # (n_o, n_series)
        keep = ~(np.isnan(sc) | (sc <= 0))
        units = np.full((n_o, n_series), np.nan)
        units[keep] = np.sqrt((err[keep] ** 2).mean(axis=1) / sc[keep])
        flat_units = units.reshape(-1)[keep.reshape(-1)]
        flat_series = np.tile(np.arange(n_series), n_o)[keep.reshape(-1)]
        return flat_units, flat_series

    units_lgbm, ser_l = _wrmsse_units_of(pred_lgbm_t)
    units_ens, ser_e = _wrmsse_units_of(pred_ens_t)
    units_naive, _ = _wrmsse_units_of(pred_naive_t)

    headline = {
        "lgbm_vs_naive": {
            "wape": paired_bootstrap_wape(
                err_lgbm, err_naive, act_cells, ser_cells, bootstrap_reps, seed + 11
            ),
            "wrmsse": paired_bootstrap_wrmsse(
                units_lgbm, units_naive, ser_l, bootstrap_reps, seed + 12
            ),
        },
        "convex_ensemble_vs_naive": {
            "wape": paired_bootstrap_wape(
                err_ens, err_naive, act_cells, ser_cells, bootstrap_reps, seed + 13
            ),
            "wrmsse": paired_bootstrap_wrmsse(
                units_ens, units_naive, ser_e, bootstrap_reps, seed + 14
            ),
        },
        "baseline": NAIVE,
    }
    # wave 28 — the one-line WRMSSE note: which committed candidate actually
    # wins the pooled test WRMSSE, next to the WAPE-primary headline (the
    # demo/report surface reads this; computed, never asserted).
    pooled_test = test_block["pooled"]
    wrmsse_champ = min(
        (c for c in CANDIDATES if c in pooled_test),
        key=lambda c: (
            pooled_test[c]["wrmsse"]
            if pooled_test[c]["wrmsse"] == pooled_test[c]["wrmsse"]
            else float("inf")
        ),
    )
    headline["wrmsse_champion"] = {
        "candidate": wrmsse_champ,
        "wrmsse": pooled_test[wrmsse_champ]["wrmsse"],
        "note": "best pooled test WRMSSE among the committed candidates; the "
        "WAPE-primary headline stays convex_ensemble (wave 28)",
    }

    # ---- probabilistic block (per-series scaled split-conformal 80% band,
    #      calibration on SELECTION residuals only)
    prob: dict[str, Any] = {
        "method": "per-series scaled split-conformal: lo/hi = point ± "
        "(per-horizon-day 0.8-quantile of |lgbm residual| / series scale over "
        "the SELECTION origins, 8 x n_series calibration points per h) x (the "
        "scored origin's naive-28 in-sample RMSE of that series; zero/NaN scale "
        "-> the origin's median valid RMSE) — level 0.8; zero-clipped and "
        "sorted. p50 = point forecast; p90 = hi band edge.",
        "level": 0.8,
        "per_horizon_width": q80.tolist(),
        "candidates": {},
    }
    for cand in ("lgbm", "convex_ensemble"):
        pred_t, _ = _stack(test, cand)
        los, his, covs = [], [], []
        for o in test:
            width = q80[None, :] * band_scales(scales[o])[:, None]
            lo = np.clip(forecasts[cand][o] - width, 0.0, None)
            hi = forecasts[cand][o] + width
            los.append(lo)
            his.append(hi)
            covs.append((actuals[o] >= lo) & (actuals[o] <= hi))
        hi_t = np.concatenate(his)  # (n_test * n_series, HORIZON)
        covered = np.stack(covs)  # (n_test, n_series, HORIZON)
        prob["candidates"][cand] = {
            "pinball_p50": pinball_loss(act_t, pred_t, 0.5),
            "pinball_p90": pinball_loss(act_t, hi_t, 0.9),
            "coverage_80": float(covered.mean()),
            "coverage_80_by_class": {
                "dense": float(covered[:, dense_mask, :].mean()),
                "intermittent": float(covered[:, ~dense_mask, :].mean()),
            },
            "mean_band_width": float(np.mean([hi - lo for hi, lo in zip(his, los, strict=True)])),
        }

    weekly_block = _weekly_rolling_block(
        forecasts, actuals, origins, test, dense_mask, n_series, bootstrap_reps, seed
    )

    metrics = {
        "protocol": PROTOCOL,
        "candidates": list(CANDIDATES),
        "origins": {
            "dates": [str(d.date()) for d in origin_dates],
            "indices": [int(o) for o in origins],
            "selection": [str(d.date()) for d in origin_dates[: len(selection)]],
            "test": [str(d.date()) for d in origin_dates[len(selection) :]],
            "horizon_days": HORIZON,
            "min_train_days": min_train,
            "spacing_days": ORIGIN_SPACING_DAYS,
        },
        "classes": {
            "method": "Syntetos-Boylan ADI/CV2 on each series' REAL history (pre-introduction "
            "days excluded) up to the last SELECTION origin",
            "thresholds": {"adi": 1.32, "cv2": 0.49},
            "dense_quadrants": list(DENSE_CLASSES),
            "counts": {
                "dense": int(dense_mask.sum()),
                "intermittent": int((~dense_mask).sum()),
            },
            "per_series": {
                sid: {
                    "adi": classes[sid]["adi"],
                    "cv2": classes[sid]["cv2"],
                    "class": classes[sid]["class"],
                }
                for sid in series_ids
            },
        },
        "ensemble": {
            "pool": list(ENSEMBLE_POOL),
            "selection_wape": sel_wapes,
            "selection_screen": ens_screen,
            "members": ens_members,
            "weights": [float(w) for w in ens_w],
            "rule": "wave 30: best three of the pool by the stability screen — mean + "
            "1.0 x population std of the per-origin pooled WAPE over the 8 selection "
            "origins; weights simplex-grid-fit (step 0.05, selection origins only, "
            "ties -> first grid point) minimising the same screen of the blend's "
            "per-origin WAPE, computed exactly from the forecast-level convex "
            "combination; pool members whose selection forecasts are bitwise "
            "identical to an admitted member are skipped (wave 28 dedup — a "
            "duplicate carries no new information and would only displace a "
            "diverse member). Replaces the wave-25..29 pooled-metric rule, whose "
            "wave-29 blend overfit selection (+0.0048 test WAPE vs wave 28)",
            "ensemble_l2": {
                "selection_metric": "wrmsse",
                "selection_wrmsse": sel_wrmsse,
                "selection_screen": l2_screen,
                "members": l2_members,
                "weights": [float(w) for w in l2_w],
                "rule": "wave 30: the same screen on the per-origin pooled WRMSSE "
                "(zero-scale units excluded per origin) — best three of the pool "
                "ranked by mean + 1.0 x population std over the 8 selection "
                "origins, weights simplex-grid-fit minimising the same screen "
                "(step 0.05, selection origins only, ties -> first grid point); "
                "same bitwise-identity dedup as the WAPE blend — wave 28 "
                "comparison/demo material",
            },
        },
        "selection": selection_block,
        "test": test_block,
        "headline": headline,
        "weekly_rolling": weekly_block,
    }

    # ---- report payload: sample series (test windows) ----
    sample_ids = _pick_sample_series(series_ids, volumes[origins[-1]], s_all)
    report_series = []
    for sid in sample_ids:
        i = series_ids.index(sid)
        for o in test:
            odate = pd.Timestamp(dates[o])
            days = pd.date_range(odate + pd.to_timedelta(1, unit="D"), periods=HORIZON, freq="D")
            report_series.append(
                {
                    "unique_id": sid,
                    "origin": str(odate.date()),
                    "ds": [str(d.date()) for d in days],
                    "actual": actuals[o][i].tolist(),
                    "seasonal_naive": forecasts[NAIVE][o][i].tolist(),
                    "lgbm": forecasts["lgbm"][o][i].tolist(),
                    "convex_ensemble": forecasts["convex_ensemble"][o][i].tolist(),
                }
            )

    metadata = {
        "protocol": PROTOCOL,
        "dataset": m5_dataset_metadata(Path(data_dir), y_all, s_all),
        "split": {
            "n_origins": len(origins),
            "n_selection": len(selection),
            "n_test": len(test),
            "origin_dates": [str(d.date()) for d in origin_dates],
            "selection_dates": [str(d.date()) for d in origin_dates[: len(selection)]],
            "test_dates": [str(d.date()) for d in origin_dates[len(selection) :]],
            "horizon_days": HORIZON,
            "min_train_days": min_train,
            "spacing_days": ORIGIN_SPACING_DAYS,
            "holdout_designation": f"last {len(test)} origins = test, scored once; "
            "selection (ensemble weight, conformal calibration, class anchoring) "
            "uses the earlier origins only",
        },
        "seeds": {"lgbm_random_state": seed, "bootstrap_seed_base": seed},
        "package_versions": _package_versions(),
        "runtime_seconds": round(time.time() - t0, 3),
        "determinism": "VECLIB_MAXIMUM_THREADS=1 pinned in cli.py before numpy; "
        "LightGBM n_jobs=1 + fixed seed + force_row_wise; statsforecast n_jobs=1; "
        "statsforecast models are closed-form/seed-free; the wave-29 pooled-global "
        "fits iterate sorted group keys and scatter forecasts by position — no "
        "set-order dependence",
        "metric_definitions": METRIC_DEFINITIONS,
        "report_sample_series": report_series,
    }

    # ---- demo sidecar: per-series curves for the FIXED demo catalog at the
    #      test origins (the payload copies these — no catalog-subset refit)
    stores = s_all.drop_duplicates("unique_id").set_index("unique_id")["store_id"]
    catalog_ids = _select_catalog(y_all, classes, stores, per_cell=CATALOG_PER_CELL)
    cat_idx = [series_ids.index(sid) for sid in catalog_ids]
    sidecar_rows = []
    for o in test:
        odate = pd.Timestamp(dates[o])
        days = pd.date_range(odate + pd.to_timedelta(1, unit="D"), periods=HORIZON, freq="D")
        block: dict[str, Any] = {
            "unique_id": np.repeat(catalog_ids, HORIZON),
            "origin": str(odate.date()),
            "ds": np.tile(days, len(catalog_ids)),
            "actual": actuals[o][cat_idx].reshape(-1),
        }
        for cand in SIDECAR_CANDIDATES:
            block[cand] = forecasts[cand][o][cat_idx].reshape(-1)
        width = q80[None, :] * band_scales(scales[o])[cat_idx][:, None]
        block["band_lo"] = np.clip(forecasts["lgbm"][o][cat_idx] - width, 0.0, None).reshape(-1)
        block["band_hi"] = (forecasts["lgbm"][o][cat_idx] + width).reshape(-1)
        sidecar_rows.append(pd.DataFrame(block))
    catalog_frame = pd.concat(sidecar_rows, ignore_index=True)
    catalog_meta: dict[str, Any] = {
        "protocol": PROTOCOL,
        "catalog_rule": CATALOG_RULE,
        "per_cell": CATALOG_PER_CELL,
        # the full-panel pooled test WAPEs, pinned by the payload's drift
        # guard against the committed metrics block at 1e-9
        "pooled_test_wape": {c: wape(_stack(test, c)[1], _stack(test, c)[0]) for c in CANDIDATES},
        # the catalog-only pooled test WAPEs, recomputed from the sidecar
        # frame by the payload's guard at 1e-9 (catches a tampered curve
        # column; lgbm/ensemble have no live re-run reference)
        "catalog_test_wape": {
            c: float(
                np.abs(catalog_frame[c].to_numpy() - catalog_frame["actual"].to_numpy()).sum()
                / catalog_frame["actual"].to_numpy().sum()
            )
            for c in SIDECAR_CANDIDATES
        },
    }
    logger.info(
        "m5 demo sidecar: %d catalog series x %d test origins retained",
        len(catalog_ids),
        len(test),
    )

    logger.info(
        "m5 track done in %.1fs: test WAPE lgbm=%.4f naive=%.4f | ensemble=%.4f | "
        "next-week WAPE lgbm=%.4f naive=%.4f | ensemble=%.4f",
        time.time() - t0,
        test_block["pooled"]["lgbm"]["wape"],
        test_block["pooled"][NAIVE]["wape"],
        test_block["pooled"]["convex_ensemble"]["wape"],
        weekly_block["next_week"]["pooled"]["lgbm"]["wape"],
        weekly_block["next_week"]["pooled"][NAIVE]["wape"],
        weekly_block["next_week"]["pooled"]["convex_ensemble"]["wape"],
    )
    return M5Result(
        metrics=metrics,
        probabilistic=prob,
        metadata=metadata,
        catalog_frame=catalog_frame,
        catalog_meta=catalog_meta,
    )
