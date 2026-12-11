"""M5 full-panel experiment — protocol ``m5_full_v1``.

The headline metric of the M5 competition is the OFFICIAL hierarchical WRMSSE
over all 12 aggregation levels (42,840 series), not the flat per-series
metrics the subset track (``m5_track.py``, protocol ``m5_direct_v1``) reports.
This module is the full-scale study on the pinned 30,490-series panel under
``data_m5/raw/``: same feature pipeline and booster contract as the subset
track, official-style hierarchical scoring, and the stability-screened convex
ensemble over a compact pool.

Protocol (machine-readable in evaluation_metadata.json):

- **Weekly rolling origins, end-anchored**: the LAST origin is
  ``n_dates - horizon - 1`` exactly, so the scored-once window is precisely
  the last 28 days of the panel (the M5 competition evaluation window,
  2016-05-23 → 2016-06-19 — the full panel extends through d_1969, unlike the
  subset track's lattice which leaves the final 5 days unscored); earlier
  origins step back 7 days. ``N_ORIGINS = 10`` by default: the first
  ``n_origins - 1`` are SELECTION (ensemble weights), the final origin is
  TEST — scored once, never read for selection. ``MIN_TRAIN_DAYS = 1096``
  (same floor as the subset track).
- **Series universe**: the full 30,490 panel by default; the deterministic
  ladder fallback (``series_cap=10000``: the top-1,000 items by total panel
  units x all 10 stores) is a CLI flag, selected by the wave's feasibility
  gate — see the module docstring of the wave plan.
- **Candidates**: ``seasonal_naive`` (vectorized floor, no statsforecast),
  ``lgbm`` (global LightGBM, committed params.yaml ``m5_lgbm`` values,
  mlforecast recursive strategy — the subset track's wave-25/27 feature
  space), ``lgbm_tweedie`` (same pipeline, objective ``tweedie`` at variance
  power 1.1), ``lgbm_pool_store`` / ``lgbm_pool_storecat`` /
  ``lgbm_pool_dept`` (pooled-global LightGBM: one fit per sorted group,
  same booster config; ``--pooled-strategy direct`` fits one model per
  (group, horizon) — the classic M5 direct-multi-horizon arm — while
  ``recursive`` reuses the subset track's mlforecast per-group fits;
  the feasibility gate decides which the overnight run can afford),
  ``auto_ets`` (statsforecast AutoETS, season 7), and ``convex_ensemble``
  (the headline).
- **Official-style hierarchical WRMSSE** (pure, hand-tested in
  ``tests/test_m5_full.py``): bottom forecasts aggregate bottom-up through
  all 12 levels (total / state / store / cat / dept / state x cat / state x dept
  / store x cat / store x dept / item / state x item / item x store — node sets from
  S_df, never hardcoded counts); per-node RMSSE uses the OFFICIAL M5
  denominator — the mean squared first difference of the node's TRAIN window
  (the subset track's naive-28 denominator is deliberately NOT reused here);
  node weights = revenue (units x sell_price, from the price exog) over the
  28 days preceding the scored window, aggregated bottom-up, normalized
  across all 42,840 nodes — equal total per level, revenue-weighted within a
  level, exactly the official scheme. Zero-denominator nodes are excluded
  with renormalization (counted, logged — the official data has none at
  aggregate levels).
- **Metrics per candidate**: official WRMSSE (hierarchy-wide, per origin +
  per-level breakdown), bottom-level pooled WAPE, bias, zero-day accuracy
  (pooled + intermittent class via ADI/CV² on real history), selection
  fold-stability (population std of the per-origin official WRMSSE over the
  selection origins).
- **Ensemble** (wave-30 screen, headline-metric variant): the pool is ranked
  on the selection origins by mean + 1.0 x population std of the per-origin
  OFFICIAL WRMSSE (computed exactly from the blended bottom forecasts
  re-aggregated through the hierarchy — a forecast-level blend metric, never
  a weighted mean of member metrics); the best three get simplex-grid
  weights (step 0.05) minimising the same screen, applied unchanged to every
  origin including test.
- **Honesty/determinism**: no candidate sees test rows at fit/selection
  time; LightGBM runs ``n_jobs=1`` + fixed seed + ``force_row_wise`` (the
  repo's byte-identity contract) in every arm; ``auto_ets`` MAY run
  multi-process (``--n-jobs-ets``, loky workers) — ETS model selection is
  closed-form and seed-free, so parallelism changes wall time only, never
  values; the seasonal_naive floor is numpy-vectorized; ensemble grids are
  lexicographic deterministic. The subset track (m5_track.py) and its
  artifacts are untouched — everything here reuses its helpers read-only.
"""

import json
import time
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.intermittent import classify_demand
from demand_forecasting.m5_data import _repo_rel
from demand_forecasting.m5_full_challenger import (
    _cached_forecast,
    _challenger_origin_block,
    _challenger_summary,
    _champion_blend_weights,
    _erratic_challenger_forecast,
    _panel_cache_key,
    _pool_member_fit,
    run_erratic_challenger,
)
from demand_forecasting.m5_full_constants import (
    CANDIDATES,
    CHALLENGER_CACHE_VERSION,
    DENSE_CLASSES,
    ENSEMBLE_POOL,
    ENSEMBLE_TOP_K,
    ERRATIC_BOOT_REPS,
    ERRATIC_CHALLENGER,
    FULL_CHECKSUMS,
    FULL_PANEL_LEVEL_COUNTS,
    HUBER_ALPHA,
    M5_LEVELS,
    METRIC_DEFINITIONS,
    MIN_SERIES_HISTORY_DAYS,
    N_ORIGINS,
    ORIGIN_SPACING_DAYS,
    PEAK_CANDIDATE,
    PEAK_WEIGHT_COL,
    PEAK_WEIGHTS,
    POOL_CANDIDATES,
    PROTOCOL,
    ROUTED_CANDIDATE,
    ROUTED_HUBER,
    STATISTICAL_CANDIDATES,
    M5FullResult,
)
from demand_forecasting.m5_full_hierarchy import (
    aggregation_stack,
    apply_series_cap,
    build_aggregation,
    first_diff_scale,
    load_m5_full,
    m5_full_origins,
    official_wrmsse,
    per_level_wrmsse,
    revenue_weights,
    verify_m5_full_checksums,
    wide_panel,
    wrmsse_nodes,
)
from demand_forecasting.m5_full_models import (
    _auto_ets_forecast,
    _blend_wrmsse_per_origin,
    _choose_peak_weight,
    _class_win_rate,
    _direct_prep,
    _erratic_gate,
    _lgbm_pool_direct_forecast,
    _peak_train_weights,
    _route_erratic,
    _screen,
    _seasonal_naive_forecast,
    _wrmsse_delta_bootstrap,
    screened_ensemble,
)
from demand_forecasting.m5_full_panel import (
    _assert_min_history,
    _FullPanel,
    _origin_forecasts,
    _package_versions,
    _prepare_panel,
)
from demand_forecasting.m5_track import (
    HORIZON,
    MIN_TRAIN_DAYS,
    NAIVE,
    SEED,
    _actual_window,
    _series_train_history,
    bias_metric,
    wape,
    zero_day_accuracy,
)

logger = get_logger(__name__)

__all__ = [
    "CANDIDATES",
    "CHALLENGER_CACHE_VERSION",
    "DENSE_CLASSES",
    "ENSEMBLE_POOL",
    "ENSEMBLE_TOP_K",
    "ERRATIC_BOOT_REPS",
    "ERRATIC_CHALLENGER",
    "FULL_CHECKSUMS",
    "FULL_PANEL_LEVEL_COUNTS",
    "HUBER_ALPHA",
    "M5_LEVELS",
    "METRIC_DEFINITIONS",
    "MIN_SERIES_HISTORY_DAYS",
    "N_ORIGINS",
    "ORIGIN_SPACING_DAYS",
    "PEAK_CANDIDATE",
    "PEAK_WEIGHTS",
    "PEAK_WEIGHT_COL",
    "POOL_CANDIDATES",
    "PROTOCOL",
    "ROUTED_CANDIDATE",
    "ROUTED_HUBER",
    "STATISTICAL_CANDIDATES",
    "M5FullResult",
    "_FullPanel",
    "_assert_min_history",
    "_auto_ets_forecast",
    "_blend_wrmsse_per_origin",
    "_cached_forecast",
    "_challenger_origin_block",
    "_challenger_summary",
    "_champion_blend_weights",
    "_choose_peak_weight",
    "_class_win_rate",
    "_direct_prep",
    "_erratic_challenger_forecast",
    "_erratic_gate",
    "_lgbm_pool_direct_forecast",
    "_origin_forecasts",
    "_package_versions",
    "_panel_cache_key",
    "_peak_train_weights",
    "_pool_member_fit",
    "_prepare_panel",
    "_route_erratic",
    "_screen",
    "_seasonal_naive_forecast",
    "_wrmsse_delta_bootstrap",
    "aggregation_stack",
    "apply_series_cap",
    "build_aggregation",
    "first_diff_scale",
    "load_m5_full",
    "m5_full_origins",
    "official_wrmsse",
    "per_level_wrmsse",
    "revenue_weights",
    "run_erratic_challenger",
    "run_m5_full",
    "screened_ensemble",
    "verify_m5_full_checksums",
    "wide_panel",
    "write_m5_full_artifacts",
    "wrmsse_nodes",
]


def run_m5_full(
    raw_dir: Path,
    *,
    n_origins: int = N_ORIGINS,
    series_cap: int | None = None,
    pooled_strategy: Literal["direct", "recursive"] = "direct",
    n_estimators: int | None = None,
    n_jobs_ets: int = 1,
    min_train: int = MIN_TRAIN_DAYS,
    seed: int = SEED,
    params_path: Path | str = "params.yaml",
) -> M5FullResult:
    """Run the m5_full_v1 track on the pinned full panel and return the
    JSON-ready blocks. ``series_cap`` activates the deterministic ladder
    fallback; ``pooled_strategy`` selects direct-per-horizon vs the subset
    track's recursive pooled fits (the feasibility gate decides which the
    overnight run can afford); ``n_estimators`` is the smoke-test override
    (wins over params.yaml for every lgbm arm, like the subset track).
    """
    t0 = time.time()
    panel = _prepare_panel(
        raw_dir,
        series_cap=series_cap,
        seed=seed,
        params_path=params_path,
        n_estimators=n_estimators,
    )
    y_all, s_all = panel.y_all, panel.s_all
    series_ids, dates, n_dates = panel.series_ids, panel.dates, panel.n_dates
    n_series = panel.n_series
    a_all, y_wide, x_wide = panel.a_all, panel.y_wide, panel.x_wide
    agg, node_ids = panel.agg, panel.node_ids
    level_names, level_slices = panel.level_names, panel.level_slices

    origins = m5_full_origins(n_dates, n_origins, HORIZON, min_train, ORIGIN_SPACING_DAYS)
    selection, test = origins[:-1], origins[-1:]
    origin_dates = [pd.Timestamp(dates[o]) for o in origins]
    _assert_min_history(y_all, origin_dates[0])
    logger.info(
        "m5_full track: %d series, %d origins (%d selection + 1 test), horizon %d, "
        "pooled=%s, min_train %d",
        n_series,
        len(origins),
        len(selection),
        HORIZON,
        pooled_strategy,
        min_train,
    )
    logger.info(
        "m5_full origins: selection %s | test %s",
        [str(d.date()) for d in origin_dates[:-1]],
        [str(d.date()) for d in origin_dates[-1:]],
    )

    # ---- per-origin hierarchy context (shared across candidates) ----
    origin_ctx: dict[int, dict[str, Any]] = {}
    for o in origins:
        train_nodes = np.asarray(a_all @ y_wide[:, : o + 1])
        actual_nodes = np.asarray(a_all @ y_wide[:, o + 1 : o + 1 + HORIZON])
        scale = first_diff_scale(train_nodes)
        w = revenue_weights(y_wide, x_wide, slice(o - HORIZON + 1, o + 1), a_all)
        ctx: dict[str, Any] = {
            "actual_nodes": actual_nodes,
            "scale": scale,
            "weights": w,
        }
        ctx["wrmsse_fn"] = lambda pred, ctx=ctx: official_wrmsse(
            pred, ctx["actual_nodes"], ctx["scale"], ctx["weights"], a_all
        )[0]
        origin_ctx[o] = ctx

    # ---- per-origin forecasts ----
    forecasts: dict[str, dict[int, np.ndarray]] = {c: {} for c in CANDIDATES}
    actuals: dict[int, np.ndarray] = {}
    runtime: dict[str, dict[int, float]] = {c: {} for c in CANDIDATES}
    peak_variants: dict[float, dict[int, np.ndarray]] = {w: {} for w in PEAK_WEIGHTS}
    peak_runtime: dict[float, dict[int, float]] = {w: {} for w in PEAK_WEIGHTS}
    for k, o in enumerate(origins):
        odate = pd.Timestamp(dates[o])
        t_o = time.time()
        actuals[o] = _actual_window(y_all, series_ids, odate, HORIZON)
        preds, times = _origin_forecasts(
            panel,
            o,
            seed=seed,
            pooled_strategy=pooled_strategy,
            n_estimators=n_estimators,
            n_jobs_ets=n_jobs_ets,
            refinement=True,
        )
        for pw in PEAK_WEIGHTS:
            peak_variants[pw][o] = preds.pop(f"{PEAK_CANDIDATE}@{pw}")
            peak_runtime[pw][o] = times.pop(f"{PEAK_CANDIDATE}@{pw}")
        for name, mat in preds.items():
            forecasts[name][o] = mat
        for name, dt in times.items():
            runtime[name][o] = dt
        logger.info(
            "m5_full origin %d/%d (%s): %d series in %.1fs",
            k + 1,
            len(origins),
            odate.date(),
            n_series,
            time.time() - t_o,
        )

    # ---- volume classes on real history up to the LAST SELECTION origin
    hist = _series_train_history(y_all, series_ids, pd.Timestamp(dates[selection[-1]]))
    classes = {sid: classify_demand(hist[sid]) for sid in series_ids}
    dense_mask = np.array([classes[sid]["class"] in DENSE_CLASSES for sid in series_ids])
    inter_mask = ~dense_mask
    logger.info(
        "m5_full classes: %d dense, %d intermittent (ADI/CV2 on real history to %s)",
        int(dense_mask.sum()),
        int(inter_mask.sum()),
        pd.Timestamp(dates[selection[-1]]).date(),
    )

    # ---- ensemble on the selection origins (wave-30 screen, official metric)
    ens_members, ens_weights, ens_screen = screened_ensemble(forecasts, selection, origin_ctx)

    # ---- wave-33 erratic-quadrant refinement: both choices read the
    # SELECTION origins only; the test origin is scored exactly once ----
    classes_arr = np.array([classes[sid]["class"] for sid in series_ids], dtype=object)
    erratic_mask = classes_arr == "erratic"
    peak_choice = _choose_peak_weight(peak_variants, selection, origin_ctx)
    peak_preds = peak_variants[float(peak_choice["chosen"])]
    use_peak = _route_erratic(
        forecasts["convex_ensemble"], peak_preds, selection, actuals, erratic_mask
    )
    routed_preds: dict[int, np.ndarray] = {}
    for o in forecasts["convex_ensemble"]:
        routed = forecasts["convex_ensemble"][o].copy()
        routed[use_peak] = peak_preds[o][use_peak]
        routed_preds[o] = routed

    o_test = test[-1]
    ctx_t = origin_ctx[o_test]
    act_t = actuals[o_test]
    floor_t = forecasts[NAIVE][o_test]
    refinement_test = {
        "official_wrmsse": {
            "convex_ensemble": ctx_t["wrmsse_fn"](forecasts["convex_ensemble"][o_test]),
            PEAK_CANDIDATE: ctx_t["wrmsse_fn"](peak_preds[o_test]),
            ROUTED_CANDIDATE: ctx_t["wrmsse_fn"](routed_preds[o_test]),
        },
        "erratic_win_rate_vs_floor": {
            "convex_ensemble": _class_win_rate(
                forecasts["convex_ensemble"][o_test], floor_t, act_t, erratic_mask
            ),
            PEAK_CANDIDATE: _class_win_rate(peak_preds[o_test], floor_t, act_t, erratic_mask),
            ROUTED_CANDIDATE: _class_win_rate(routed_preds[o_test], floor_t, act_t, erratic_mask),
        },
    }
    delta_boot = _wrmsse_delta_bootstrap(
        routed_preds[o_test],
        forecasts["convex_ensemble"][o_test],
        ctx_t,
        a_all,
        n_boot=ERRATIC_BOOT_REPS,
        seed=seed + 3301,
    )
    adoption_gate = _erratic_gate(
        win_rate_champion=refinement_test["erratic_win_rate_vs_floor"]["convex_ensemble"][
            "win_rate"
        ],
        win_rate_routed=refinement_test["erratic_win_rate_vs_floor"][ROUTED_CANDIDATE]["win_rate"],
        wrmsse_delta=refinement_test["official_wrmsse"][ROUTED_CANDIDATE]
        - refinement_test["official_wrmsse"]["convex_ensemble"],
        noise_tol=delta_boot["noise_tol"],
    )
    logger.info(
        "m5_full erratic refinement: weight %s | routed %d/%d erratic to peak | "
        "test WRMSSE routed %.4f vs champion %.4f | win-rate %.4f vs %.4f | adopted %s",
        peak_choice["chosen"],
        int(use_peak.sum()),
        int(erratic_mask.sum()),
        refinement_test["official_wrmsse"][ROUTED_CANDIDATE],
        refinement_test["official_wrmsse"]["convex_ensemble"],
        refinement_test["erratic_win_rate_vs_floor"][ROUTED_CANDIDATE]["win_rate"] or -1.0,
        refinement_test["erratic_win_rate_vs_floor"]["convex_ensemble"]["win_rate"] or -1.0,
        adoption_gate["adopted"],
    )

    # ---- metric blocks ----
    def _candidate_block(cand: str, o: int) -> dict[str, Any]:
        pred = forecasts[cand][o]
        act = actuals[o]
        score, excluded = official_wrmsse(
            pred,
            origin_ctx[o]["actual_nodes"],
            origin_ctx[o]["scale"],
            origin_ctx[o]["weights"],
            a_all,
        )
        levels = per_level_wrmsse(
            pred,
            origin_ctx[o]["actual_nodes"],
            origin_ctx[o]["scale"],
            origin_ctx[o]["weights"],
            a_all,
            level_slices,
        )
        return {
            "official_wrmsse": score,
            "excluded_zero_scale_nodes": excluded,
            "per_level_wrmsse": levels,
            "bottom_wape": wape(act, pred),
            "bias": bias_metric(act, pred),
            "zero_day_accuracy": zero_day_accuracy(act, pred),
            "zero_day_accuracy_intermittent": (
                zero_day_accuracy(act[inter_mask], pred[inter_mask])
                if int(inter_mask.sum())
                else None
            ),
        }

    def _subset_block(subset: list[int]) -> dict[str, Any]:
        per_origin_scores = {
            c: np.array([origin_ctx[o]["wrmsse_fn"](forecasts[c][o]) for o in subset])
            for c in CANDIDATES
        }
        out: dict[str, Any] = {}
        for c in CANDIDATES:
            scores = per_origin_scores[c]
            block_blocks = [_candidate_block(c, o) for o in subset]
            out[c] = {
                "official_wrmsse_mean": float(np.mean(scores)),
                "official_wrmsse_per_origin": [float(v) for v in scores],
                "stability": float(np.std(scores)),
                "bottom_wape_mean": float(np.mean([b["bottom_wape"] for b in block_blocks])),
                "bias_mean": float(np.mean([b["bias"] for b in block_blocks])),
                "zero_day_accuracy_mean": float(
                    np.nanmean([b["zero_day_accuracy"] for b in block_blocks])
                ),
                "zero_day_accuracy_intermittent_mean": float(
                    np.nanmean(
                        [
                            b["zero_day_accuracy_intermittent"]
                            for b in block_blocks
                            if b["zero_day_accuracy_intermittent"] is not None
                        ]
                    )
                ),
            }
        return out

    def _test_block() -> dict[str, Any]:
        o = test[-1]
        return {c: _candidate_block(c, o) for c in CANDIDATES}

    metrics: dict[str, Any] = {
        "protocol": PROTOCOL,
        "candidates": list(CANDIDATES),
        "pooled_strategy": pooled_strategy,
        "series_universe": {
            "n_series": n_series,
            "ladder_cap": series_cap,
            "ladder_rule": (
                f"top-{series_cap // 10} items by total panel units "
                "(ties -> item_id) x all 10 stores"
                if series_cap is not None
                else None
            ),
        },
        "origins": {
            "dates": [str(d.date()) for d in origin_dates],
            "indices": [int(o) for o in origins],
            "selection": [str(d.date()) for d in origin_dates[:-1]],
            "test": [str(d.date()) for d in origin_dates[-1:]],
            "horizon_days": HORIZON,
            "min_train_days": min_train,
            "spacing_days": ORIGIN_SPACING_DAYS,
        },
        "hierarchy": {
            "levels": level_names,
            "n_nodes_total": len(node_ids),
            "level_node_counts": {name: len(agg[name]["node_ids"]) for name in level_names},
            "wrmsse": METRIC_DEFINITIONS["official_wrmsse"],
        },
        "classes": {
            "method": "Syntetos-Boylan ADI/CV2 on each series' REAL history up to the "
            "last SELECTION origin",
            "thresholds": {"adi": 1.32, "cv2": 0.49},
            "dense_quadrants": list(DENSE_CLASSES),
            "counts": {
                "dense": int(dense_mask.sum()),
                "intermittent": int(inter_mask.sum()),
            },
        },
        "ensemble": {
            "pool": list(ENSEMBLE_POOL),
            "selection_screen": ens_screen,
            "members": ens_members,
            "weights": [float(w) for w in ens_weights],
            "rule": "stability screen on the official WRMSSE: best three of the pool by "
            "mean + 1.0 x population std of the per-origin official WRMSSE over the "
            "selection origins; simplex-grid weights (step 0.05, ties -> first grid "
            "point) minimising the same screen of the blend's per-origin WRMSSE, "
            "computed exactly from the forecast-level convex combination "
            "re-aggregated through the hierarchy",
        },
        "erratic_refinement": {
            "goal": "improve forecast quality on highly erratic dense series "
            "(ADI < 1.32, CV2 >= 0.49) — better spike amplitude capture — without "
            "regressing the pooled official test WRMSSE; a rejected verdict keeps "
            "the committed champion (measured-and-rejected)",
            "peak_candidate": PEAK_CANDIDATE,
            "routed_candidate": ROUTED_CANDIDATE,
            "n_erratic_series": int(erratic_mask.sum()),
            "peak_weight_choice": peak_choice,
            "routing": {
                "rule": "erratic-class series swap the screened blend for the peak "
                "arm when the peak arm's summed |error| over the selection origins' "
                "scored cells is strictly lower; chosen on selection origins only",
                "n_routed_to_peak": int(use_peak.sum()),
                "selection_only": True,
            },
            "selection_per_origin_official_wrmsse": {
                "convex_ensemble": [
                    float(origin_ctx[o]["wrmsse_fn"](forecasts["convex_ensemble"][o]))
                    for o in selection
                ],
                PEAK_CANDIDATE: [
                    float(origin_ctx[o]["wrmsse_fn"](peak_preds[o])) for o in selection
                ],
                ROUTED_CANDIDATE: [
                    float(origin_ctx[o]["wrmsse_fn"](routed_preds[o])) for o in selection
                ],
            },
            "test": refinement_test,
            "wrmsse_delta_bootstrap_routed_vs_champion": delta_boot,
            "adoption_gate": adoption_gate,
        },
        "selection": _subset_block(selection),
        "test": _test_block(),
        "metric_definitions": METRIC_DEFINITIONS,
    }

    metadata = {
        "protocol": PROTOCOL,
        "dataset": {
            "dataset": "M5 Forecasting Competition (Walmart) — accuracy track FULL panel",
            "provenance_ref": _repo_rel(Path(raw_dir).parent / "PROVENANCE.md"),
            "checksums_sha256": dict(FULL_CHECKSUMS),
            "observed_panel": {
                "date_start": str(y_all["ds"].min().date()),
                "date_end": str(y_all["ds"].max().date()),
                "n_days": int(n_dates),
                "n_rows": len(y_all),
                "n_series": n_series,
                "zero_share": float((y_all["y"] == 0).mean()),
                "stores": sorted(s_all["store_id"].unique().tolist()),
            },
            "citation": "Makridakis et al., M5 competition companion, International "
            "Journal of Forecasting (2022); research use with attribution per "
            "competition terms",
        },
        "split": {
            "n_origins": len(origins),
            "n_selection": len(selection),
            "n_test": 1,
            "origin_dates": [str(d.date()) for d in origin_dates],
            "selection_dates": [str(d.date()) for d in origin_dates[:-1]],
            "test_dates": [str(d.date()) for d in origin_dates[-1:]],
            "horizon_days": HORIZON,
            "min_train_days": min_train,
            "spacing_days": ORIGIN_SPACING_DAYS,
            "holdout_designation": "the final origin (last 28 days of the panel) is "
            "test, scored once; all earlier origins select (ensemble weights)",
        },
        "seeds": {"lgbm_random_state": seed},
        "package_versions": _package_versions(),
        "runtime_seconds": round(time.time() - t0, 3),
        "runtime_seconds_per_candidate_origin": {
            c: {str(k): round(v, 3) for k, v in runtime[c].items()} for c in CANDIDATES
        },
        "runtime_seconds_peak_variant_origin": {
            str(w): {str(k): round(v, 3) for k, v in peak_runtime[w].items()} for w in PEAK_WEIGHTS
        },
        "determinism": "VECLIB_MAXIMUM_THREADS=1 pinned in cli.py before numpy; every "
        "LightGBM fit n_jobs=1 + fixed seed + force_row_wise (direct pooled arms "
        "iterate sorted group keys and h=1..28 in fixed order); auto_ets may run "
        "n_jobs>1 (ETS selection is closed-form/seed-free — parallelism changes "
        "wall time only); seasonal_naive is numpy-vectorized; ensemble grid is "
        "lexicographic deterministic; the peak-weight variants add a deterministic "
        "per-row sample_weight (fixed grid {2, 3}, chosen on selection origins)",
        "lgbm_params": {k: panel.lgbm_params[k] for k in panel.lgbm_params},
        "pooled_strategy": pooled_strategy,
        "n_jobs_ets": n_jobs_ets,
    }
    logger.info(
        "m5_full track done in %.1fs: test official WRMSSE lgbm=%.4f naive=%.4f ensemble=%.4f",
        time.time() - t0,
        metrics["test"]["lgbm"]["official_wrmsse"],
        metrics["test"][NAIVE]["official_wrmsse"],
        metrics["test"]["convex_ensemble"]["official_wrmsse"],
    )
    return M5FullResult(metrics=metrics, metadata=metadata)


def write_m5_full_artifacts(result: M5FullResult, reports_dir: Path) -> None:
    """Persist metrics.json + evaluation_metadata.json under reports_dir."""
    from demand_forecasting.evaluate import _json_safe

    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "metrics.json").write_text(
        json.dumps(_json_safe(result.metrics), indent=2) + "\n"
    )
    (reports_dir / "evaluation_metadata.json").write_text(
        json.dumps(_json_safe(result.metadata), indent=2) + "\n"
    )
