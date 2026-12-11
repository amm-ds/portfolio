"""Ensemble selection, reporting blocks, catalog selection, and artifact writer for M5 subset."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.m5_track_constants import (
    CANDIDATES,
    CATALOG_FORECASTS_NAME,
    CATALOG_PER_CELL,
    DENSE_CLASSES,
    ENSEMBLE_GRID_STEP,
    ENSEMBLE_POOL,
    ENSEMBLE_STABILITY_LAMBDA,
    ENSEMBLE_TOP_K,
    HORIZON,
    NAIVE,
    M5Result,
)
from demand_forecasting.m5_track_metrics import (
    bias_metric,
    paired_bootstrap_wape,
    peak_mae,
    rmae,
    wape,
    wrmsse_units,
    zero_day_accuracy,
)
from demand_forecasting.m5_track_models import (
    _lgbm_forecast,
    _lgbm_l2_forecast,
    _lgbm_pool_forecast,
    _lgbm_tweedie_forecast,
    _xgb_forecast,
)

logger = get_logger("demand_forecasting.m5_track")


def _actual_window(
    y: pd.DataFrame, series_ids: list[str], origin_date: pd.Timestamp, horizon: int
) -> np.ndarray:
    """(n_series, h) actuals for the window after ``origin_date``."""
    lo = origin_date + pd.to_timedelta(1, unit="D")
    hi = origin_date + pd.to_timedelta(horizon, unit="D")
    win = y[(y["ds"] >= lo) & (y["ds"] <= hi)]
    grid = win.pivot(index="unique_id", columns="ds", values="y").reindex(series_ids)
    if grid.shape != (len(series_ids), horizon) or grid.isna().any().any():
        raise ValueError(f"scored window after {origin_date.date()} is not a full grid")
    arr: np.ndarray = grid.to_numpy(dtype=float)
    return arr


def _series_train_history(
    y: pd.DataFrame, series_ids: list[str], upto: pd.Timestamp
) -> dict[str, np.ndarray]:
    """Per-series REAL history (contiguous from first sale) up to ``upto``."""
    keep = set(series_ids)
    hist = y[y["ds"] <= upto]
    return {
        sid: g.sort_values("ds")["y"].to_numpy(dtype=float)
        for sid, g in hist.groupby("unique_id")
        if sid in keep
    }


def _ensemble_selection_score(
    forecasts: dict[str, dict[int, np.ndarray]],
    selection: list[int],
    act_sel: np.ndarray,
    scale_sel: np.ndarray,
    vol_sel: np.ndarray,
    metric: str,
    cand: str,
) -> float:
    """One pool member's pooled selection score under the ensemble's metric
    (stacked over all selection origins) — reported next to the wave-30
    screen for continuity; the SELECTION itself uses the screen.

    ``wape`` = pooled WAPE of the stacked selection forecasts; ``wrmsse`` =
    pooled WRMSSE over the stacked (series x origin) units (the wave-28
    ``ensemble_l2`` metric — the L2 view the M5 metric would pick).
    """
    stacked = _stack_preds(forecasts, selection, cand)
    if metric == "wape":
        return wape(act_sel, stacked)
    if metric == "wrmsse":
        err_windows = (stacked - act_sel).reshape(-1, stacked.shape[-1])
        pooled, _ = wrmsse_units(err_windows, scale_sel, vol_sel)
        return pooled
    raise ValueError(f"unknown ensemble metric {metric!r}")


def _per_origin_metric(
    pred_po: np.ndarray,
    act_po: np.ndarray,
    scale_po: np.ndarray,
    vol_po: np.ndarray,
    *,
    metric: str,
) -> np.ndarray:
    """(n_origins,) exact per-origin pooled metric of a (n_origins, n_series, h)
    forecast block (a member or a convex blend — computed from the combined
    forecasts, NOT a weighted mean of member metrics: pooled WAPE is a ratio
    of sums, so the blend's per-origin value needs the forecast-level combo).

    ``wape`` = pooled WAPE per origin; ``wrmsse`` = pooled per-origin WRMSSE
    (mean over that origin's valid series units).
    """
    n_o = act_po.shape[0]
    if metric == "wape":
        return np.array([wape(act_po[i], pred_po[i]) for i in range(n_o)])
    if metric == "wrmsse":
        h = act_po.shape[-1]
        out = np.empty(n_o)
        for i in range(n_o):
            pooled, _ = wrmsse_units(
                (pred_po[i] - act_po[i]).reshape(-1, h), scale_po[i], vol_po[i]
            )
            out[i] = pooled
        return out
    raise ValueError(f"unknown ensemble metric {metric!r}")


def _screen_score(vals: np.ndarray) -> float:
    """The wave-30 stability screen: mean + ENSEMBLE_STABILITY_LAMBDA x
    population std over the per-origin metrics (NaN propagates -> ranks last)."""
    vals = np.asarray(vals, dtype=float)
    return float(np.mean(vals) + ENSEMBLE_STABILITY_LAMBDA * np.std(vals))


def _screened_ensemble_weights(
    members: list[str],
    forecasts: dict[str, dict[int, np.ndarray]],
    selection: list[int],
    act_po: np.ndarray,
    scale_po: np.ndarray,
    vol_po: np.ndarray,
    metric: str,
) -> np.ndarray:
    """Simplex-grid weights (step 0.05) minimising the wave-30 screen of the
    BLEND's per-origin metric — :func:`_screen_score` of
    :func:`_per_origin_metric` applied to the forecast-level convex
    combination. Same lexicographic grid walk and tie conventions as
    :func:`ensemble_weights` (first grid point on improvement > 1e-12, NaN
    scores rank last); only the objective changes vs the wave-25..29
    pooled-metric fit. Pure, hand-testable.
    """
    k = len(members)
    member_preds = [np.stack([forecasts[m][o] for o in selection]) for m in members]
    grid = np.round(np.arange(0.0, 1.0 + 1e-9, ENSEMBLE_GRID_STEP), 2)
    best_w: np.ndarray | None = None
    best = float("inf")

    def _walk(depth: int, prefix: list[float]) -> None:
        nonlocal best_w, best
        if depth == k - 1:
            w = np.array([*prefix, 1.0 - sum(prefix)])
            if w[-1] < -1e-9:
                return
            w = np.clip(w, 0.0, 1.0)
            combo = np.zeros_like(member_preds[0])
            for wi, p in zip(w, member_preds, strict=True):
                combo += wi * p
            s = _screen_score(_per_origin_metric(combo, act_po, scale_po, vol_po, metric=metric))
            if s != s:
                s = float("inf")  # NaN screen ranks last
            if s < best - 1e-12:
                best, best_w = s, w
            return
        for g in grid:
            if sum(prefix) + g > 1.0 + 1e-9:
                break
            _walk(depth + 1, [*prefix, float(g)])

    _walk(0, [])
    if best_w is None:  # pragma: no cover - the all-zero prefix always fits
        raise ValueError("no point on the ensemble simplex grid")
    return best_w


def _ensemble_blend(
    forecasts: dict[str, dict[int, np.ndarray]],
    selection: list[int],
    act_sel: np.ndarray,
    scale_sel: np.ndarray,
    vol_sel: np.ndarray,
    *,
    metric: str,
    name: str,
) -> tuple[list[str], np.ndarray, dict[str, float], dict[str, dict[str, float]]]:
    """Fit and apply a convex ensemble: best THREE of :data:`ENSEMBLE_POOL`.

    Wave-30 rule: the pool is ranked on the SELECTION origins by the
    stability screen — :func:`_screen_score` of the per-origin pooled metric
    (``wape`` for the headline ``convex_ensemble``; ``wrmsse`` for the
    wave-28 ``ensemble_l2`` comparison blend) — and the top-ranked
    :data:`ENSEMBLE_TOP_K` members get weights simplex-grid-fit (step 0.05)
    minimising the SAME screen of the blend's per-origin metric, computed
    exactly from the forecast-level convex combination. The wave-25..29 rule
    ranked and weighted by the pooled stacked metric; its wave-29 blend
    overfit selection (+0.0048 test WAPE vs wave 28 — a mean-only rule can
    pick a member whose folds swing), which is what the screen's volatility
    penalty fixes. Wave-28 dedup rule (unchanged): a candidate whose stacked
    selection forecasts are BITWISE identical to an already-admitted member
    is skipped — it carries no new information and would only displace a
    diverse member (measured: lgbm_l2 coincides with lgbm — LightGBM's
    default loss is already squared error and the L2 early stop re-derived
    the same tree count). The deduped candidate's metrics row stays
    committed; only the blend skips it. The blend is written into
    ``forecasts[name]`` for EVERY origin (test origins included — the same
    convex combo, never re-fit on test). Returns (members, weights, pooled
    selection scores per pool member, per-member screen stats). Deterministic:
    NaN scores rank last, ties resolve to the pool-member name, the ranked
    order fixes the dedup admission order.
    """
    n_o = len(selection)
    n_series = act_sel.shape[0] // n_o
    act_po = act_sel.reshape(n_o, n_series, HORIZON)
    scale_po = scale_sel.reshape(n_o, n_series)
    vol_po = vol_sel.reshape(n_o, n_series)
    scores = {
        c: _ensemble_selection_score(forecasts, selection, act_sel, scale_sel, vol_sel, metric, c)
        for c in ENSEMBLE_POOL
    }
    per_origin = {
        c: _per_origin_metric(
            np.stack([forecasts[c][o] for o in selection]),
            act_po,
            scale_po,
            vol_po,
            metric=metric,
        )
        for c in ENSEMBLE_POOL
    }
    screen = {
        c: {"mean": float(np.mean(v)), "std": float(np.std(v)), "score": _screen_score(v)}
        for c, v in per_origin.items()
    }
    ranked = sorted(
        ENSEMBLE_POOL,
        key=lambda c: (
            float("inf") if screen[c]["score"] != screen[c]["score"] else screen[c]["score"],
            c,
        ),
    )
    members: list[str] = []
    member_bytes: list[bytes] = []
    for cand in ranked:
        if len(members) >= ENSEMBLE_TOP_K:
            break
        stacked = _stack_preds(forecasts, selection, cand)
        stacked_bytes = stacked.tobytes()
        if stacked_bytes in member_bytes:
            logger.info(
                "m5 ensemble %s (%s): %s skipped — selection forecasts bitwise "
                "identical to an admitted member (no new information)",
                name,
                metric,
                cand,
            )
            continue
        members.append(cand)
        member_bytes.append(stacked_bytes)
    ens_w = _screened_ensemble_weights(
        members, forecasts, selection, act_po, scale_po, vol_po, metric
    )
    for o in forecasts[members[0]]:
        combo = np.zeros_like(forecasts[members[0]][o])
        for wi, member in zip(ens_w, members, strict=True):
            combo += wi * forecasts[member][o]
        forecasts[name][o] = combo
    logger.info(
        "m5 ensemble %s (%s): %s screen %s (pooled %s); weights %s",
        name,
        metric,
        members,
        {c: round(v["score"], 4) for c, v in screen.items()},
        {c: round(v, 4) for c, v in scores.items()},
        {m: round(float(w), 2) for m, w in zip(members, ens_w, strict=True)},
    )
    return members, ens_w, scores, screen


def _stack_preds(
    forecasts: dict[str, dict[int, np.ndarray]], subset: list[int], cand: str
) -> np.ndarray:
    """(n_cells,) stacked candidate forecast over ``subset`` origins."""
    return np.concatenate([forecasts[cand][o] for o in subset])


def _ml_forecasts_at_origin(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    *,
    series_ids: list[str],
    lgbm_params: dict[str, Any],
    lgbm_l2_params: dict[str, Any],
    n_estimators: int | None,
    store_groups: dict[str, list[str]],
    storecat_groups: dict[str, list[str]],
) -> dict[str, np.ndarray]:
    """The global/pooled booster forecasts at one origin: {name -> (n_series, h)}.

    The wave-25/27/28 global arms (lgbm, the pure-L2 arm, xgb) plus the
    wave-29 arms (tweedie, pooled-by-store, pooled-by-store/category); every
    arm shares the mlforecast feature space attached on the full frames.
    """
    return {
        "lgbm": _lgbm_forecast(
            train, hist_exog, future_exog, seed, series_ids=series_ids, lgbm_params=lgbm_params
        ),
        "lgbm_l2": _lgbm_l2_forecast(
            train,
            hist_exog,
            future_exog,
            seed,
            n_estimators=n_estimators,
            series_ids=series_ids,
            lgbm_params=lgbm_l2_params,
        ),
        "xgb": _xgb_forecast(train, hist_exog, future_exog, seed, series_ids=series_ids),
        "lgbm_tweedie": _lgbm_tweedie_forecast(
            train,
            hist_exog,
            future_exog,
            seed,
            n_estimators=n_estimators,
            series_ids=series_ids,
            lgbm_params=lgbm_params,
        ),
        "lgbm_pool_store": _lgbm_pool_forecast(
            train,
            hist_exog,
            future_exog,
            seed,
            series_ids=series_ids,
            groups=store_groups,
            lgbm_params=lgbm_params,
            name="lgbm_pool_store",
        ),
        "lgbm_pool_storecat": _lgbm_pool_forecast(
            train,
            hist_exog,
            future_exog,
            seed,
            series_ids=series_ids,
            groups=storecat_groups,
            lgbm_params=lgbm_params,
            name="lgbm_pool_storecat",
        ),
    }


def _metrics_block(
    forecasts: dict[str, dict[int, np.ndarray]],
    actuals: dict[int, np.ndarray],
    scales: dict[int, np.ndarray],
    volumes: dict[int, np.ndarray],
    subset: list[int],
    dense_mask: np.ndarray,
    n_series: int,
) -> dict[str, Any]:
    """The pooled/by-class/horizon/win-rate metric block for one origin subset.

    Stacks the per-origin (n_series, h) forecast/actual matrices origin-major
    and computes every metric per candidate; volume classes absent from the
    subset get None (json-safe) instead of NaN.
    """

    def _stack(cand: str) -> tuple[np.ndarray, np.ndarray]:
        return np.concatenate([forecasts[cand][o] for o in subset]), np.concatenate(
            [actuals[o] for o in subset]
        )

    def _rate(err_c: np.ndarray, err_n: np.ndarray, mask: np.ndarray) -> float | None:
        if int(mask.sum()) == 0:
            return None
        return float((err_c[mask] < err_n[mask]).mean())

    n_o = len(subset)
    per_cand: dict[str, Any] = {}
    horizon_mae: dict[str, list[float]] = {}
    for c in CANDIDATES:
        pred, act = _stack(c)
        abs_err = np.abs(pred - act)
        naive_abs = np.abs(_stack(NAIVE)[0] - act)
        mae = float(abs_err.mean())
        naive_mae = float(naive_abs.mean())
        # per-(series x origin) units for WRMSSE (origin-major stacking)
        err_signed = (pred - act).reshape(n_o, n_series, HORIZON)
        sc = np.concatenate([scales[o] for o in subset]).reshape(n_o, n_series)
        vol = np.concatenate([volumes[o] for o in subset]).reshape(n_o, n_series)
        pooled, weighted = wrmsse_units(
            err_signed.reshape(-1, HORIZON), sc.reshape(-1), vol.reshape(-1)
        )
        per_cand[c] = {
            "pooled": {
                "mae": mae,
                "wape": wape(act, pred),
                "rmae": rmae(mae, naive_mae),
                "wrmsse": pooled,
                "wrmsse_weighted": weighted,
                "peak_mae": peak_mae(act, pred),
                "bias": bias_metric(act, pred),
                "zero_day_accuracy": zero_day_accuracy(act, pred),
            }
        }
        for cls_name, mask in (("dense", dense_mask), ("intermittent", ~dense_mask)):
            if int(mask.sum()) == 0:
                per_cand[c][cls_name] = None  # class absent from this subset
                continue
            m = np.tile(mask, n_o)
            cls_mae = float(abs_err[m].mean())
            pooled_c, weighted_c = wrmsse_units(
                (pred - act)[m].reshape(-1, HORIZON),
                np.concatenate([scales[o][mask] for o in subset]),
                np.concatenate([volumes[o][mask] for o in subset]),
            )
            cls_entry: dict[str, Any] = {
                "mae": cls_mae,
                "wape": wape(act[m], pred[m]),
                "rmae": rmae(cls_mae, float(naive_abs[m].mean())),
                "wrmsse": pooled_c,
                "wrmsse_weighted": weighted_c,
                "peak_mae": peak_mae(act[m], pred[m]),
                "bias": bias_metric(act[m], pred[m]),
            }
            if cls_name == "intermittent":
                # wave 29 — the quiet-day metric matters most where the zeros
                # live; the dense block keeps the classic set for comparability
                cls_entry["zero_day_accuracy"] = zero_day_accuracy(act[m], pred[m])
            per_cand[c][cls_name] = cls_entry
        # horizon-wise MAE (pooled over series and origins)
        horizon_mae[c] = [
            float(
                np.abs(
                    pred.reshape(n_o, n_series, HORIZON)[:, :, h]
                    - act.reshape(n_o, n_series, HORIZON)[:, :, h]
                ).mean()
            )
            for h in range(HORIZON)
        ]
    # win rate vs naive per class (per-series pooled |err| over the subset)
    pred_naive, act_n = _stack(NAIVE)
    win_rates: dict[str, Any] = {}
    for c in CANDIDATES:
        pred, act = _stack(c)
        err_c = np.abs(pred - act).reshape(n_o, n_series, HORIZON).sum(axis=(0, 2))
        err_n = np.abs(pred_naive - act_n).reshape(n_o, n_series, HORIZON).sum(axis=(0, 2))
        win_rates[c] = {
            "pooled": float((err_c < err_n).mean()),
            "dense": _rate(err_c, err_n, dense_mask),
            "intermittent": _rate(err_c, err_n, ~dense_mask),
        }
    return {
        "pooled": {c: per_cand[c]["pooled"] for c in CANDIDATES},
        "by_class": {
            c: {k: v for k, v in per_cand[c].items() if k != "pooled"} for c in CANDIDATES
        },
        "horizon_mae": horizon_mae,
        "win_rate_vs_naive": win_rates,
    }


def _slice_wape_rmae(pred: np.ndarray, act: np.ndarray, naive_pred: np.ndarray) -> dict[str, float]:
    """(wape, rmae) of ``pred`` on ``act`` against the naive floor's MAE.

    Same conventions as the 28-day block: pooled WAPE = Σ|err|/Σy, rmae =
    pooled-MAE ratio vs seasonal_naive floored at 1.0.
    """
    mae = float(np.abs(pred - act).mean())
    naive_mae = float(np.abs(naive_pred - act).mean())
    return {"wape": wape(act, pred), "rmae": rmae(mae, naive_mae)}


def _weekly_rolling_block(
    forecasts: dict[str, dict[int, np.ndarray]],
    actuals: dict[int, np.ndarray],
    origins: list[int],
    test: list[int],
    dense_mask: np.ndarray,
    n_series: int,
    bootstrap_reps: int,
    seed: int,
) -> dict[str, Any]:
    """The rolling next-week service block — no new fitting, retained forecasts only.

    ``next_week`` pools WAPE over h=1..7 of EVERY origin: each origin's
    first-week forecast is one deployed weekly forecast, so the 10 origins
    are 10 weekly service evaluations rolled together (the deployment
    shape of the service). Pooled and per volume class, with the paired
    cluster-bootstrap gap vs naive for lgbm/convex_ensemble and an
    ``always_beats_naive`` verdict per candidate (per-class rmae < 1.0
    everywhere — reported as measured, never asserted). ``weekly_blocks``
    slices the 2 scored-once test origins into the four 7-day blocks of
    the 28-day horizon — the honest error-growth shape of the month view.
    A class with no series (or a zero-volume slice) gets None, json-safe.
    """
    week = 7

    def _stack_h(subset: list[int], cand: str, h_lo: int, h_hi: int) -> np.ndarray:
        return np.concatenate([forecasts[cand][o][:, h_lo:h_hi] for o in subset])

    def _stack_act(subset: list[int], h_lo: int, h_hi: int) -> np.ndarray:
        return np.concatenate([actuals[o][:, h_lo:h_hi] for o in subset])

    n_o = len(origins)
    act_nw = _stack_act(origins, 0, week)
    naive_nw = _stack_h(origins, NAIVE, 0, week)
    pooled: dict[str, dict[str, float]] = {}
    by_class: dict[str, dict[str, Any]] = {}
    for c in CANDIDATES:
        pred_nw = _stack_h(origins, c, 0, week)
        pooled[c] = _slice_wape_rmae(pred_nw, act_nw, naive_nw)
        cls_out: dict[str, Any] = {}
        for cls_name, mask in (("dense", dense_mask), ("intermittent", ~dense_mask)):
            m = np.tile(mask, n_o)
            if int(mask.sum()) == 0 or float(act_nw[m].sum()) <= 0:
                cls_out[cls_name] = None  # class absent or zero-volume slice
                continue
            cls_out[cls_name] = _slice_wape_rmae(pred_nw[m], act_nw[m], naive_nw[m])
        by_class[c] = cls_out

    # paired cluster bootstrap of the next-week WAPE gap vs the floor
    # (one shared series-index draw per replication, seeds after the 28-day
    # headline gaps' 11..14)
    ser_cells = np.repeat(np.tile(np.arange(n_series), n_o), week)
    err_naive = np.abs(naive_nw - act_nw).reshape(-1)
    demand_cells = act_nw.reshape(-1)
    gaps: dict[str, Any] = {}
    for c, offset in (("lgbm", 15), ("convex_ensemble", 16)):
        err_c = np.abs(_stack_h(origins, c, 0, week) - act_nw).reshape(-1)
        gaps[f"{c}_vs_naive"] = {
            "wape": paired_bootstrap_wape(
                err_c, err_naive, demand_cells, ser_cells, bootstrap_reps, seed + offset
            )
        }

    verdicts: dict[str, Any] = {}
    for c in CANDIDATES:
        per_class = {cls: (entry["rmae"] if entry else None) for cls, entry in by_class[c].items()}
        verdicts[c] = {
            "wins_everywhere": all(v is not None and v < 1.0 for v in per_class.values()),
            "per_class_rmae": per_class,
            "pooled_rmae": pooled[c]["rmae"],
        }

    act_t = _stack_act(test, 0, HORIZON)
    block_demand = {
        f"wk{k + 1}": float(act_t[:, k * week : (k + 1) * week].sum())
        for k in range(HORIZON // week)
    }
    weekly_blocks: dict[str, dict[str, float]] = {}
    for c in CANDIDATES:
        pred_t = np.concatenate([forecasts[c][o] for o in test])
        weekly_blocks[c] = {
            f"wk{k + 1}": wape(
                act_t[:, k * week : (k + 1) * week], pred_t[:, k * week : (k + 1) * week]
            )
            for k in range(HORIZON // week)
        }

    return {
        "method": "next_week: pooled WAPE over h=1..7 of ALL origins (each origin's "
        "first-week forecast = one deployed weekly forecast; the 8 selection "
        "origins are included, so this is the rolling weekly SERVICE number, "
        "not a held-out estimate — the held-out estimate stays the 28-day test "
        "block below). weekly_blocks: pooled WAPE per 7-day block (wk1 h1-7 .. "
        "wk4 h22-28) over the 2 scored-once test origins; weekly_block_demand "
        "holds the per-block Σ actual (turning WAPE gaps into absolute-error "
        "reductions).",
        "next_week": {
            "horizon_days": [1, week],
            "n_origins": n_o,
            "pooled": pooled,
            "by_class": by_class,
            "gaps": gaps,
            "always_beats_naive": verdicts,
            "baseline": NAIVE,
        },
        "weekly_blocks": weekly_blocks,
        # Σ actual per block on the test origins — turns per-block WAPE gaps
        # into absolute-error reductions (the report's value-share sentence)
        "weekly_block_demand": block_demand,
    }


def _is_dense(syntetos_boylan_class: str) -> bool:
    return syntetos_boylan_class in DENSE_CLASSES


def _select_catalog(
    y: pd.DataFrame,
    classes: dict[str, dict[str, Any]],
    stores: pd.Series,
    *,
    per_cell: int = CATALOG_PER_CELL,
) -> list[str]:
    """Deterministic demo catalog: balanced across stores x {dense, intermittent}.

    Rule (documented in the payload): within each cell, series are ordered by
    total panel volume descending (ties -> unique_id); the evenly spaced
    ranks [0, 1, len//2, len-1] — first ``per_cell`` of them — are picked, so
    every cell spans high/mid/low volume. Shared by the track (which retains
    the catalog curves in the demo sidecar) and the payload builder.
    """
    volume = y.groupby("unique_id")["y"].sum()
    picked: list[str] = []
    for store in sorted(stores.unique()):
        members_store = [s for s in stores.index if stores.loc[s] == store]
        for cls in ("dense", "intermittent"):
            members = sorted(
                (s for s in members_store if _is_dense(classes[s]["class"]) == (cls == "dense")),
                key=lambda s: (-float(volume.loc[s]), s),
            )
            if not members:
                continue
            # evenly spaced ranks [0, 1, mid, last], clamped to the cell and
            # deduplicated (a 1-member cell contributes only rank 0)
            rank_pool = (0, 1, len(members) // 2, len(members) - 1)
            ranks = sorted({min(r, len(members) - 1) for r in rank_pool})[:per_cell]
            picked.extend(members[r] for r in ranks)
    return picked


def _pick_sample_series(
    series_ids: list[str], volume: np.ndarray, s: pd.DataFrame, k: int = 4
) -> list[str]:
    """Representative sample for the report figure: the top-volume series of
    each store (deterministic — volume order, then id)."""
    stores = s.drop_duplicates("unique_id").set_index("unique_id")["store_id"]
    order = np.argsort(-volume, kind="stable")
    picked: list[str] = []
    seen_stores: set[str] = set()
    for i in order:
        if len(picked) >= k:
            break
        sid = series_ids[int(i)]
        st = str(stores.loc[sid])
        if st not in seen_stores:
            picked.append(sid)
            seen_stores.add(st)
    # top-up with plain volume order if fewer than k stores exist
    for i in order:
        if len(picked) >= k:
            break
        sid = series_ids[int(i)]
        if sid not in picked:
            picked.append(sid)
    return picked[:k]


def _package_versions() -> dict[str, str]:
    from importlib.metadata import version

    out: dict[str, str] = {}
    pkgs = (
        "statsforecast",
        "mlforecast",
        "lightgbm",
        "xgboost",
        "datasetsforecast",
        "polars",
        "numpy",
    )
    for pkg in pkgs:
        try:
            out[pkg] = version(pkg)
        except Exception:  # pragma: no cover - package metadata always present
            out[pkg] = "unknown"
    return out


def write_m5_artifacts(result: M5Result, reports_dir: Path) -> None:
    """Persist metrics/probabilistic/evaluation_metadata JSON + the demo sidecar.

    The sidecar parquet carries the per-series catalog curves (actuals, every
    shipped candidate, the lgbm band edges) at the test origins, plus the
    full-panel pooled test WAPEs in its schema metadata for the payload's
    drift guard.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq

    from demand_forecasting.evaluate import _json_safe

    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "metrics.json").write_text(
        json.dumps(_json_safe(result.metrics), indent=2) + "\n"
    )
    (reports_dir / "probabilistic.json").write_text(
        json.dumps(_json_safe(result.probabilistic), indent=2) + "\n"
    )
    (reports_dir / "evaluation_metadata.json").write_text(
        json.dumps(_json_safe(result.metadata), indent=2) + "\n"
    )
    table = pa.Table.from_pandas(result.catalog_frame, preserve_index=False)
    meta = {key.encode(): json.dumps(value).encode() for key, value in result.catalog_meta.items()}
    table = table.replace_schema_metadata({**dict(table.schema.metadata or {}), **meta})
    pq.write_table(table, reports_dir / CATALOG_FORECASTS_NAME)
    logger.info("m5 artifacts -> %s", reports_dir)
