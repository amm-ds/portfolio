"""Forecasting arms, erratic-quadrant gating, and screened ensemble for M5 full."""

from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.m5_full_constants import (
    ENSEMBLE_POOL,
    ENSEMBLE_TOP_K,
    PEAK_WEIGHTS,
)
from demand_forecasting.m5_full_hierarchy import wrmsse_nodes
from demand_forecasting.m5_track_constants import (
    ENSEMBLE_GRID_STEP,
    ENSEMBLE_STABILITY_LAMBDA,
    HORIZON,
)
from demand_forecasting.m5_track_models import _mlforecast_for

logger = get_logger("demand_forecasting.m5_full")


def _seasonal_naive_forecast(train_wide: np.ndarray, horizon: int) -> np.ndarray:
    """Vectorized seasonal-naive floor: repeat the train window's last 7 days.

    ``train_wide`` is the (n_series, n_train_days) calendar grid (pre-
    introduction zeros included, the official convention). Pure numpy,
    no statsforecast — the batch dependency stays out of the floor.
    """
    if train_wide.shape[1] < 7:
        raise ValueError("seasonal_naive needs at least 7 days of history")
    last_week = train_wide[:, -7:]
    reps = int(np.ceil(horizon / 7))
    return np.tile(last_week, (1, reps))[:, :horizon].astype(float)


def _auto_ets_forecast(
    train: pd.DataFrame, series_ids: list[str], horizon: int, n_jobs: int
) -> np.ndarray:
    """auto_ets via statsforecast (AutoETS season 7), re-indexed to the caller's
    series order. Parallel workers are allowed in principle (ETS selection is
    closed-form and seed-free — determinism note in the module docstring);
    Phase-0 finding on this host: loky spawn under ``uv run`` HANGS the batch
    (verified twice), so the committed/overnight runs use ``n_jobs=1`` — the
    per-series fallback after a batch failure stays the documented degradation
    (fixed loop order, no RNG)."""
    from statsforecast import StatsForecast
    from statsforecast.models import AutoETS

    n_series = len(series_ids)
    idx = {sid: i for i, sid in enumerate(series_ids)}
    try:
        sf = StatsForecast(
            models=[AutoETS(season_length=7, alias="auto_ets")], freq="D", n_jobs=n_jobs
        )
        fc: Any = sf.fit_predict(
            h=horizon, df=train, id_col="unique_id", time_col="ds", target_col="y"
        )
        # fc is LONG: one row per (series, horizon step) — statsforecast's
        # _make_future_df repeats each uid h times, series-major. The model
        # column reshapes to (n_series, h) in that same order.
        mat_any = fc["auto_ets"].to_numpy(dtype=float).reshape(-1, horizon)
        # Wave-32 fix: the pre-fix code argsorted the per-ROW positions (one
        # per fc row, values 0..n_series*h-1) into the (n_series, h) matrix —
        # the first out-of-bounds index is exactly n_series ("index 30490 is
        # out of bounds for axis 0 with size 30490" at the full panel), the
        # batch failed at EVERY origin and the per-series fallback silently
        # did the work (177 min/origin overnight). Collapse the row positions
        # to one per series (each series block is exactly h rows) BEFORE the
        # argsort.
        order = fc["unique_id"].map(idx).to_numpy().reshape(-1, horizon)[:, 0]
        mat: np.ndarray = mat_any[np.argsort(order, kind="stable")]
        if mat.shape != (n_series, horizon):
            raise ValueError(f"auto_ets batch shape drifted: {mat.shape} != {(n_series, horizon)}")
        if np.isnan(mat).any():
            raise ValueError("auto_ets produced NaNs at this origin")
        return mat
    except Exception as exc:
        logger.warning("batch auto_ets failed (%s); per-series fallback", exc)
    out = np.zeros((n_series, horizon))
    for i, sid in enumerate(series_ids):
        s_train = train[train["unique_id"] == sid]
        try:
            sf = StatsForecast(
                models=[AutoETS(season_length=7, alias="auto_ets")], freq="D", n_jobs=1
            )
            fc = sf.fit_predict(
                h=horizon, df=s_train, id_col="unique_id", time_col="ds", target_col="y"
            )
            out[i] = fc["auto_ets"].to_numpy(dtype=float)
        except Exception as exc:
            logger.warning("auto_ets failed on %s (%s); seasonal_naive fallback", sid, exc)
            out[i] = np.resize(s_train["y"].to_numpy(dtype=float)[-7:], horizon)
    return out


def _direct_prep(train: pd.DataFrame, hist_exog: pd.DataFrame, seed: int) -> Any:
    """The shared mlforecast-preprocessed frame for the direct pooled arms.

    One preprocess pass per origin serves all (group, horizon) fits of the
    three pooled arms — the feature space is the subset track's exact
    ``_mlforecast_for`` config (lags 1/7/14/21/28, rolling means/stds,
    expanding mean, calendar, exog + panel statics attached upstream).
    """
    from lightgbm import LGBMRegressor

    train_m = train.merge(hist_exog, on=["unique_id", "ds"], how="left", validate="1:1")
    if train_m.drop(columns=["unique_id", "ds", "y"]).isna().any().any():
        raise ValueError("exogenous merge produced NaNs in the direct-prep frame")
    prep = _mlforecast_for(
        LGBMRegressor(
            random_state=seed, verbosity=-1, n_jobs=1, force_row_wise=True, n_estimators=10
        )
    ).preprocess(train_m, id_col="unique_id", time_col="ds", target_col="y", static_features=[])
    return prep.sort_values(["unique_id", "ds"], ignore_index=True)


def _lgbm_pool_direct_forecast(
    prep: pd.DataFrame,
    seed: int,
    *,
    series_ids: list[str],
    groups: dict[str, list[str]],
    lgbm_params: dict[str, Any],
    name: str,
    horizon: int = HORIZON,
    n_estimators: int | None = None,
    peak_weight: float | None = None,
) -> np.ndarray:
    """Direct per-horizon pooled LightGBM: ONE fit per (sorted group, h).

    The classic M5 direct-multi-horizon arm: every horizon h = 1..28 gets its
    own fit on the group's rows (features at day t -> y_{t+h}), sharing the
    origin's single preprocessed frame; the prediction rows are each series'
    last train row (features known at the origin). Determinism: groups iterate
    in sorted-key order, h in fixed 1..28 order, every fit n_jobs=1 + fixed
    seed + force_row_wise. A series whose last-row features are NaN (shorter
    than the deepest lag window — only possible for < ~85 days of history)
    degrades to that series' seasonal_naive row, documented and counted.
    ``peak_weight`` (the wave-33 peak arm) up-weights each series' top-decile
    training targets by that factor via ``sample_weight``; ``None`` is the
    classic unweighted fit.
    """
    from lightgbm import LGBMRegressor

    params = dict(lgbm_params)
    if n_estimators is not None:
        params["n_estimators"] = n_estimators
    feature_cols = [c for c in prep.columns if c not in ("unique_id", "ds", "y")]
    uids = prep["unique_id"].to_numpy()
    # prep is sorted by (unique_id, ds): per-series contiguous blocks
    change = np.empty(len(uids), dtype=bool)
    change[0] = True
    change[1:] = uids[1:] != uids[:-1]
    starts = np.flatnonzero(change)
    lengths = np.diff(np.append(starts, len(uids)))
    block_start = dict(zip(uids[starts].tolist(), starts.tolist(), strict=True))
    block_len = dict(zip(uids[starts].tolist(), lengths.tolist(), strict=True))

    out = np.empty((len(series_ids), horizon), dtype=float)
    pos = {sid: i for i, sid in enumerate(series_ids)}
    n_fallback = 0
    # wave-33: per-row peak weights over the WHOLE prep frame once (the rule
    # is per series, so group slices of this array stay aligned with sub)
    w_all = (
        _peak_train_weights(
            prep["y"].to_numpy(dtype=float), prep["unique_id"].to_numpy(), peak_weight
        )
        if peak_weight is not None
        else None
    )
    for gkey in sorted(groups):
        members = sorted(groups[gkey])
        row_idx = np.concatenate(
            [np.arange(block_start[m], block_start[m] + block_len[m]) for m in members]
        )
        sub = prep.iloc[row_idx]
        sub_uid = sub["unique_id"].to_numpy()
        y_all = sub["y"].to_numpy(dtype=float)
        x_all = sub[feature_cols].to_numpy(dtype=float)
        # per-series boundaries inside the group frame (member-sorted order)
        g_change = np.empty(len(sub_uid), dtype=bool)
        g_change[0] = True
        g_change[1:] = sub_uid[1:] != sub_uid[:-1]
        g_starts = np.flatnonzero(g_change)
        g_lengths = np.diff(np.append(g_starts, len(sub_uid)))
        last_rows = g_starts + g_lengths - 1
        # rows whose features are fully observed (lag warmup) — same mask for
        # every h; per-h target availability is applied on top
        feat_ok = np.isfinite(x_all).all(axis=1)
        pred_x = x_all[last_rows]
        pred_ok = np.isfinite(pred_x).all(axis=1)
        g_pred = np.empty((len(members), horizon), dtype=float)
        w_sub = w_all[row_idx] if w_all is not None else None
        for h in range(1, horizon + 1):
            # target: y shifted -h within each series block (row t -> y[t+h])
            y_h = np.full(len(y_all), np.nan)
            for st, ln in zip(g_starts, g_lengths, strict=True):
                y_h[st : st + ln - h] = y_all[st + h : st + ln]
            fit_mask = feat_ok & np.isfinite(y_h)
            model = LGBMRegressor(
                random_state=seed, verbosity=-1, n_jobs=1, force_row_wise=True, **params
            )
            if w_sub is None:
                model.fit(x_all[fit_mask], y_h[fit_mask])
            else:
                model.fit(x_all[fit_mask], y_h[fit_mask], sample_weight=w_sub[fit_mask])
            g_pred[:, h - 1] = model.predict(pred_x)
        # NaN-feature prediction rows -> seasonal_naive degradation (counted)
        if not pred_ok.all():
            n_fallback += int((~pred_ok).sum())
            last7 = np.stack([y_all[lr - 6 : lr + 1] for lr in last_rows])
            naive_rows = np.tile(last7, (1, 4))[:, :horizon]
            g_pred[~pred_ok] = naive_rows[~pred_ok]
        for j, sid in enumerate(members):
            out[pos[sid]] = g_pred[j]
    if not np.isfinite(out).all():
        raise ValueError(f"{name} forecast contains non-finite values")
    if n_fallback:
        logger.warning(
            "%s: %d series fell back to seasonal_naive (short history)", name, n_fallback
        )
    clipped: np.ndarray = np.clip(out, 0.0, None)
    return clipped


# ---------------------------------------------------------------------------
# Wave-33 erratic-quadrant refinement (ported peak machinery + routing)
# ---------------------------------------------------------------------------


def _peak_train_weights(y: np.ndarray, uids: np.ndarray, weight: float) -> np.ndarray:
    """Per-row training weights: each series' top-decile demand days up-weighted.

    Ports :func:`demand_forecasting.multistep_models.peak_sample_weights` onto
    the full track's long training frame — every row whose target is positive
    AND >= its own series' 90th percentile of positive targets gets ``weight``,
    everything else 1.0 (series without positive targets stay unweighted). The
    vectorized groupby keeps the rule affordable on the 34M-row origin frames;
    identical rule, identical determinism.
    """
    y_s = pd.Series(y, copy=False)
    uids_s = pd.Series(uids, copy=False)
    pos = y > 0
    # both sides carry the same base index, so the boolean mask keeps them
    # aligned (a fresh RangeIndex on the keys would silently drop rows)
    thr = y_s[pos].groupby(uids_s[pos]).quantile(0.9)
    row_thr = thr.reindex(uids).to_numpy()
    w = np.ones(len(y), dtype=float)
    w[pos & (y >= row_thr)] = weight
    return w


def _choose_peak_weight(
    variants: dict[float, dict[int, np.ndarray]],
    selection: list[int],
    origin_ctx: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    """Pick the peak-weight multiplier on the SELECTION origins only.

    Both variants are fit at every origin (the multistep track's contract);
    each is scored here by the unchanged wave-30 screen — mean + 1.0 x
    population std of the per-origin official WRMSSE over the selection
    origins — and the lower screen wins (ties -> the lighter weight). Reads
    no test-origin actual: the choice is a pure function of selection-origin
    scores.
    """
    scores: dict[str, float] = {}
    per_origin: dict[str, list[float]] = {}
    for w in PEAK_WEIGHTS:
        vals = np.array([origin_ctx[o]["wrmsse_fn"](variants[w][o]) for o in selection])
        per_origin[str(w)] = [float(v) for v in vals]
        scores[str(w)] = _screen(vals)
    chosen = float(min(scores, key=lambda k: (scores[k], float(k))))
    return {
        "weights": list(PEAK_WEIGHTS),
        "chosen": chosen,
        "selection_screen": scores,
        "selection_per_origin_wrmsse": per_origin,
        "definition": "wave-30 screen (mean + 1.0 x population std of the per-origin "
        "official WRMSSE over the selection origins) of each weight variant; ties -> "
        "lighter weight; the winner is applied to every origin including test",
    }


def _route_erratic(
    blend: dict[int, np.ndarray],
    peak: dict[int, np.ndarray],
    selection: list[int],
    actuals: dict[int, np.ndarray],
    erratic_mask: np.ndarray,
) -> np.ndarray:
    """Per-series erratic routing on the SELECTION origins only.

    An erratic-class series swaps the screened blend for the peak arm when the
    peak arm's summed |error| over the selection origins' scored cells is
    strictly lower; every other series keeps the blend. Pure post-processing
    of stored forecasts — no refits, no test-origin reads (property-tested).
    """
    blend_err = np.zeros(len(erratic_mask))
    peak_err = np.zeros(len(erratic_mask))
    for o in selection:
        act = actuals[o]
        blend_err += np.abs(blend[o] - act).sum(axis=1)
        peak_err += np.abs(peak[o] - act).sum(axis=1)
    return erratic_mask & (peak_err < blend_err)


def _class_win_rate(
    pred: np.ndarray, floor: np.ndarray, actual: np.ndarray, mask: np.ndarray
) -> dict[str, Any]:
    """Share of ``mask`` series whose pooled scored-window |error| beats the floor's."""
    cand_err = np.abs(pred - actual).sum(axis=1)
    floor_err = np.abs(floor - actual).sum(axis=1)
    sel = np.flatnonzero(mask)
    n = int(sel.size)
    wins = int((cand_err[sel] < floor_err[sel]).sum()) if n else 0
    return {
        "win_rate": float(wins / n) if n else None,
        "beats_floor": wins,
        "n_series": n,
    }


def _wrmsse_delta_bootstrap(
    pred_a: np.ndarray,
    pred_b: np.ndarray,
    ctx: dict[str, Any],
    a_all: Any,
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """Paired node-level bootstrap of the official-WRMSSE difference a - b.

    The official WRMSSE is a revenue-weighted mean of per-node RMSSEs, so its
    sampling noise is estimated by resampling the (weight, rmsse) node pairs
    of BOTH candidates together (paired draws) and recomputing the weighted
    mean difference per replication. Cheap — one 42,840-vector per candidate —
    and deterministic under ``seed``.
    """
    actual_nodes = ctx["actual_nodes"]
    scale = ctx["scale"]
    weights = ctx["weights"]

    def _node_parts(pred: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        nodes = np.asarray(a_all @ pred)
        rmsse, w = wrmsse_nodes(nodes - actual_nodes, scale, weights)
        valid = np.isfinite(rmsse) & (w > 0)
        return rmsse[valid], w[valid]

    ra, wa = _node_parts(pred_a)
    rb, _wb = _node_parts(pred_b)
    if ra.shape != rb.shape:  # pragma: no cover - one ctx guarantees pairing
        raise ValueError("valid-node sets differ between candidates")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, ra.size, size=(n_boot, ra.size))
    delta = (wa[idx] * (ra[idx] - rb[idx])).sum(axis=1) / wa[idx].sum(axis=1)
    lo, hi = np.percentile(delta, [2.5, 97.5])
    return {
        "method": "paired node-level bootstrap of the official WRMSSE difference "
        "(valid nodes resampled with replacement, weights renormalized per draw)",
        "n_valid_nodes": int(ra.size),
        "n_boot": n_boot,
        "seed": seed,
        "delta_point": float((wa * (ra - rb)).sum() / wa.sum()),
        "ci95": [float(lo), float(hi)],
        "noise_tol": float((hi - lo) / 2.0),
    }


def _erratic_gate(
    *,
    win_rate_champion: float | None,
    win_rate_routed: float | None,
    wrmsse_delta: float,
    noise_tol: float,
) -> dict[str, Any]:
    """The wave-33 adoption gate — a hard rule, evaluated in code and committed.

    Adopt the routed arm only if the erratic-class win-rate vs the
    seasonal-naive floor improves over the champion AND the pooled official
    WRMSSE regression vs the champion stays within the metric's own bootstrap
    noise band. A rejected verdict keeps the committed champion — reported as
    measured-and-rejected, never hidden.
    """
    if win_rate_champion is None or win_rate_routed is None:
        win_ok = False
        win_reason = "erratic class absent from the window — cannot improve on nothing"
    else:
        win_ok = win_rate_routed > win_rate_champion
        win_reason = f"routed {win_rate_routed:.4f} vs champion {win_rate_champion:.4f} -> " + (
            "improves" if win_ok else "does not improve"
        )
    wrmsse_ok = wrmsse_delta <= noise_tol
    return {
        "adopted": bool(win_ok and wrmsse_ok),
        "rule": "adopt iff the erratic-class win-rate vs the seasonal-naive floor "
        "improves over the champion AND routed WRMSSE - champion WRMSSE <= the "
        "paired bootstrap noise band (no regression beyond noise); a rejected "
        "verdict keeps the committed champion (measured-and-rejected)",
        "checks": {
            "erratic_win_rate_vs_floor": {
                "champion": win_rate_champion,
                "routed": win_rate_routed,
                "ok": win_ok,
                "reason": win_reason,
            },
            "official_wrmsse_delta_routed_minus_champion": {
                "delta": wrmsse_delta,
                "noise_tol": noise_tol,
                "ok": wrmsse_ok,
                "reason": f"delta {wrmsse_delta:+.6f} vs noise band {noise_tol:.6f} -> "
                + ("within noise" if wrmsse_ok else "regresses beyond noise"),
            },
        },
    }


# ---------------------------------------------------------------------------
# Ensemble (wave-30 stability screen on the official WRMSSE)
# ---------------------------------------------------------------------------


def _screen(vals: np.ndarray) -> float:
    """mean + 1.0 x population std over per-origin official WRMSSEs
    (NaN propagates -> ranks last)."""
    vals = np.asarray(vals, dtype=float)
    return float(np.mean(vals) + ENSEMBLE_STABILITY_LAMBDA * np.std(vals))


def _blend_wrmsse_per_origin(
    member_preds: list[np.ndarray], weights_w: np.ndarray, origin_ctx: dict[int, dict[str, Any]]
) -> np.ndarray:
    """Per-origin official WRMSSE of a convex forecast-level blend — the exact
    blend metric (bottom forecasts combine, THEN re-aggregate through the
    hierarchy), one entry per origin in ``origin_ctx`` order."""
    out = np.empty(len(origin_ctx))
    for k, o in enumerate(origin_ctx):
        combo = np.zeros_like(member_preds[0][k])
        for wi, p in zip(weights_w, member_preds, strict=True):
            combo += wi * p[k]
        out[k] = origin_ctx[o]["wrmsse_fn"](combo)
    return out


def screened_ensemble(
    forecasts: dict[str, dict[int, np.ndarray]],
    selection: list[int],
    origin_ctx: dict[int, dict[str, Any]],
    *,
    pool: tuple[str, ...] = ENSEMBLE_POOL,
    top_k: int = ENSEMBLE_TOP_K,
) -> tuple[list[str], np.ndarray, dict[str, dict[str, float]]]:
    """Wave-30 screen on the official WRMSSE: rank the pool on the selection
    origins by mean + 1.0 x std of the per-origin official WRMSSE; the top
    ``top_k`` get simplex-grid weights (step 0.05, lexicographic walk, ties ->
    first grid point) minimising the same screen of the BLEND's per-origin
    WRMSSE, computed exactly from the forecast-level convex combination.
    Returns (members, weights, per-member screen stats); writes the blend into
    ``forecasts["convex_ensemble"]`` for EVERY origin (test included — the
    same convex combo, never re-fit on test). Deterministic; hand-testable.
    """
    per_origin = {
        c: np.array([origin_ctx[o]["wrmsse_fn"](forecasts[c][o]) for o in selection]) for c in pool
    }
    screen = {
        c: {"mean": float(np.mean(v)), "std": float(np.std(v)), "score": _screen(v)}
        for c, v in per_origin.items()
    }
    ranked = sorted(
        pool,
        key=lambda c: (
            float("inf") if screen[c]["score"] != screen[c]["score"] else screen[c]["score"],
            c,
        ),
    )
    members = ranked[:top_k]
    member_preds = [np.stack([forecasts[m][o] for o in selection]) for m in members]
    grid = np.round(np.arange(0.0, 1.0 + 1e-9, ENSEMBLE_GRID_STEP), 2)
    best_w: np.ndarray | None = None
    best = float("inf")
    k = len(members)

    def _walk(depth: int, prefix: list[float]) -> None:
        nonlocal best_w, best
        if depth == k - 1:
            w = np.array([*prefix, 1.0 - sum(prefix)])
            if w[-1] < -1e-9:
                return
            w = np.clip(w, 0.0, 1.0)
            sel_ctx = {o: origin_ctx[o] for o in selection}
            s = _screen(_blend_wrmsse_per_origin(member_preds, w, sel_ctx))
            if s != s:
                s = float("inf")  # NaN screen ranks last
            if s < best - 1e-12:
                best, best_w = s, w
            return
        for gval in grid:
            if sum(prefix) + gval > 1.0 + 1e-9:
                break
            _walk(depth + 1, [*prefix, float(gval)])

    _walk(0, [])
    if best_w is None:  # pragma: no cover - the all-zero prefix always fits
        raise ValueError("no point on the ensemble simplex grid")
    for o in forecasts[members[0]]:
        combo = np.zeros_like(forecasts[members[0]][o])
        for wi, member in zip(best_w, members, strict=True):
            combo += wi * forecasts[member][o]
        forecasts["convex_ensemble"][o] = combo
    logger.info(
        "m5_full ensemble: members %s screen %s weights %s",
        members,
        {c: round(v["score"], 4) for c, v in screen.items()},
        {m: round(float(wi), 2) for m, wi in zip(members, best_w, strict=True)},
    )
    return members, best_w, screen
