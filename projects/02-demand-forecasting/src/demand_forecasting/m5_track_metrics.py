"""Accuracy, probabilistic, and ensemble-weighting metrics for the M5 subset track."""

from typing import Any

import numpy as np

from demand_forecasting.m5_track_constants import (
    ENSEMBLE_GRID_STEP,
    HORIZON,
)


def wape(y: np.ndarray, pred: np.ndarray) -> float:
    """Pooled WAPE: sum |err| / sum y (NaN when the scored volume is 0)."""
    den = float(np.sum(y))
    if den <= 0:
        return float("nan")
    return float(np.sum(np.abs(pred - y)) / den)


def rmae(cand_mae: float, naive_mae: float) -> float:
    """Pooled-MAE ratio vs the seasonal_naive floor, floored at 1.0."""
    if naive_mae <= 0:
        return 1.0
    return float(cand_mae / naive_mae)


def naive28_scale(train_y: np.ndarray) -> float:
    """In-sample one-step seasonal-naive-28 MSE over a training series.

    ``mean((y[t] - y[t-28])^2)`` over the contiguous real history; NaN when
    the window has fewer than 29 days (unit excluded from WRMSSE).
    """
    y = np.asarray(train_y, dtype=float)
    if y.size <= HORIZON:
        return float("nan")
    return float(np.mean((y[HORIZON:] - y[:-HORIZON]) ** 2))


def wrmsse_units(
    err_windows: np.ndarray, scales: np.ndarray, volumes: np.ndarray
) -> tuple[float, float]:
    """(pooled, volume-weighted) WRMSSE from per-(series x origin) units.

    ``err_windows`` (n_units, h) scored errors, ``scales``/``volumes`` (n_units,)
    in-sample naive-28 MSEs and training volumes. Zero/NaN-scale units are
    excluded; NaN when every unit is excluded.
    """
    units: list[float] = []
    w_num = 0.0
    w_den = 0.0
    for i in range(err_windows.shape[0]):
        s2 = scales[i]
        if np.isnan(s2) or s2 <= 0:
            continue
        r = float(np.sqrt(np.mean(err_windows[i] ** 2) / s2))
        units.append(r)
        w_num += volumes[i] * r
        w_den += volumes[i]
    if not units:
        return float("nan"), float("nan")
    return float(np.mean(units)), (w_num / w_den if w_den > 0 else float("nan"))


def peak_mae(y: np.ndarray, pred: np.ndarray) -> float:
    """MAE on the top-decile-by-actual scored days (whole scored block)."""
    y = np.asarray(y, dtype=float).reshape(-1)
    pred = np.asarray(pred, dtype=float).reshape(-1)
    k = max(1, int(np.ceil(0.1 * y.size)))
    top = np.argsort(y)[::-1][:k]
    return float(np.mean(np.abs(pred[top] - y[top])))


def bias_metric(y: np.ndarray, pred: np.ndarray) -> float:
    """Pooled relative bias: mean(forecast - actual) / mean(actual).

    Positive = over-forecast, negative = under-forecast; NaN when the scored
    volume is 0. Wave 29 — reported per candidate on the scored-once test
    origins (the canonical block) and identically on the selection origins.
    """
    y = np.asarray(y, dtype=float)
    pred = np.asarray(pred, dtype=float)
    den = float(np.mean(y))
    if den <= 0:
        return float("nan")
    return float((np.mean(pred) - den) / den)


def zero_day_accuracy(y: np.ndarray, pred: np.ndarray) -> float:
    """Share of zero-actual scored points whose forecast is < 0.5 — wave 29.

    The 'quiet-day hit' rate: over the scored cells with actual == 0, the
    fraction the candidate keeps below half a unit. NaN when the scored block
    has no zero-actual points (json-safe via None). Reported pooled and for
    the intermittent volume class.
    """
    y = np.asarray(y, dtype=float).reshape(-1)
    pred = np.asarray(pred, dtype=float).reshape(-1)
    zero = y == 0
    if not bool(zero.any()):
        return float("nan")
    return float((pred[zero] < 0.5).mean())


def pinball_loss(y: np.ndarray, pred: np.ndarray, tau: float) -> float:
    """Mean pinball loss at quantile ``tau``."""
    diff = np.asarray(y, dtype=float) - np.asarray(pred, dtype=float)
    return float(np.mean(np.maximum(tau * diff, (tau - 1.0) * diff)))


def band_scales(scales: np.ndarray) -> np.ndarray:
    """Per-series band scale: the seasonal-naive-28 in-sample RMSE.

    ``scales`` are the per-series naive-28 in-sample MSEs (see
    :func:`naive28_scale`); the band scale is their square root — the same
    scale family as the WRMSSE denominator, so loud and quiet series get
    proportionally wide/narrow conformal bands. Zero/NaN scales (constant or
    too-short training windows) fall back to the origin's median valid RMSE
    (then to 1.0 if no scale is valid at all).
    """
    rmse = np.sqrt(np.where(np.isnan(scales) | (scales <= 0), np.nan, scales))
    fallback = float(np.nanmedian(rmse))
    if not np.isfinite(fallback) or fallback <= 0:
        fallback = 1.0
    out = np.where(np.isnan(rmse), fallback, rmse)
    return np.maximum(out, 1e-9)


def ensemble_weight(pred_a: np.ndarray, pred_b: np.ndarray, y: np.ndarray) -> float:
    """Grid-fit convex weight minimising pooled WAPE of w*A + (1-w)*B.

    Retained for the two-candidate case (unit-tested); the track blends
    :func:`ensemble_weights` over the top-K pool instead.
    """
    best_w, best_err = 0.0, float("inf")
    for w in ENSEMBLE_TOP_K_GRID_01:
        err = float(np.sum(np.abs(w * pred_a + (1.0 - w) * pred_b - y)))
        if err < best_err - 1e-12:
            best_err, best_w = err, float(w)
    return best_w


#: the retired wave-24 grid (0..1 step 0.01), kept only for ensemble_weight.
ENSEMBLE_TOP_K_GRID_01 = np.round(np.arange(0.0, 1.0 + 1e-9, 0.01), 2)


def ensemble_weights(preds: list[np.ndarray], y: np.ndarray) -> np.ndarray:
    """Simplex-grid weights over K candidates minimising pooled Σ|err|.

    The grid steps :data:`ENSEMBLE_GRID_STEP` over the first K-1 weights
    (the last is ``1 - sum(w)``); ties resolve to the first grid point in
    lexicographic order — deterministic. ``preds[i]`` is (n, h) for member i;
    returns a (K,) weight vector summing to 1. Pure, hand-testable.
    """
    k = len(preds)
    if k < 2:
        raise ValueError("ensemble needs at least two members")
    grid = np.round(np.arange(0.0, 1.0 + 1e-9, ENSEMBLE_GRID_STEP), 2)
    best_w: np.ndarray | None = None
    best_err = float("inf")

    def _walk(depth: int, prefix: list[float]) -> None:
        nonlocal best_w, best_err
        if depth == k - 1:
            w = np.array([*prefix, 1.0 - sum(prefix)])
            if w[-1] < -1e-9:
                return
            w = np.clip(w, 0.0, 1.0)
            combo = np.zeros_like(preds[0], dtype=float)
            for wi, pi in zip(w, preds, strict=True):
                combo += wi * pi
            err = float(np.sum(np.abs(combo - y)))
            if err < best_err - 1e-12:
                best_err, best_w = err, w
            return
        for g in grid:
            if sum(prefix) + g > 1.0 + 1e-9:
                break
            _walk(depth + 1, [*prefix, float(g)])

    _walk(0, [])
    if best_w is None:  # pragma: no cover - the all-zero prefix always fits
        raise ValueError("no point on the ensemble simplex grid")
    return best_w


def ensemble_weights_l2(
    preds: list[np.ndarray],
    y: np.ndarray,
    scales: np.ndarray,
    volumes: np.ndarray,
) -> np.ndarray:
    """Simplex-grid weights over K candidates minimising pooled WRMSSE — wave 28.

    Identical grid/walk/tie conventions to :func:`ensemble_weights`
    (:data:`ENSEMBLE_GRID_STEP` 0.05, ties resolve to the first grid point in
    lexicographic order — deterministic); only the objective changes: the
    pooled WRMSSE (unweighted mean of the per-(series x origin) unit ratios,
    zero/NaN-scale units excluded — :func:`wrmsse_units`) of the convex
    combination over the stacked selection units. ``preds[i]`` is (n, h) for
    member i; ``scales``/``volumes`` are (n,) per-unit naive-28 MSEs and
    training volumes, origin-major stacked like ``y``. Returns a (K,) weight
    vector summing to 1. Pure, hand-testable.
    """
    k = len(preds)
    if k < 2:
        raise ValueError("ensemble needs at least two members")
    y = np.asarray(y, dtype=float)
    scales = np.asarray(scales, dtype=float)
    volumes = np.asarray(volumes, dtype=float)
    h = int(np.asarray(preds[0]).shape[-1])  # unit window length (HORIZON in the track)
    grid = np.round(np.arange(0.0, 1.0 + 1e-9, ENSEMBLE_GRID_STEP), 2)
    best_w: np.ndarray | None = None
    best_err = float("inf")

    def _walk(depth: int, prefix: list[float]) -> None:
        nonlocal best_w, best_err
        if depth == k - 1:
            w = np.array([*prefix, 1.0 - sum(prefix)])
            if w[-1] < -1e-9:
                return
            w = np.clip(w, 0.0, 1.0)
            combo = np.zeros_like(preds[0], dtype=float)
            for wi, pi in zip(w, preds, strict=True):
                combo += wi * pi
            err_windows = (combo - y).reshape(-1, h)
            pooled, _ = wrmsse_units(err_windows, scales, volumes)
            score = pooled if pooled == pooled else float("inf")  # NaN ranks last
            if score < best_err - 1e-12:
                best_err, best_w = score, w
            return
        for g in grid:
            if sum(prefix) + g > 1.0 + 1e-9:
                break
            _walk(depth + 1, [*prefix, float(g)])

    _walk(0, [])
    if best_w is None:  # pragma: no cover - the all-zero prefix always fits
        raise ValueError("no point on the ensemble simplex grid")
    return best_w


def paired_bootstrap_wape(
    abs_err_a: np.ndarray,
    abs_err_b: np.ndarray,
    demand: np.ndarray,
    series_of: np.ndarray,
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """95% CI on pooled-WAPE(A) - pooled-WAPE(B), cluster bootstrap over series.

    The replicated statistic is the resampled error-ratio difference
    ``(sum |err_A| - sum |err_B|) / sum demand`` — i.e. a WAPE-gap, not an MAE
    gap (units matter: WAPE is volume-normalised). One shared series-index
    draw per replication (the projects/05/10 pattern) keeps the difference
    paired; percentile interval; zero-demand resamples are skipped (NaN).
    """
    uniques = np.unique(series_of)
    sum_a = np.array([abs_err_a[series_of == i].sum() for i in uniques])
    sum_b = np.array([abs_err_b[series_of == i].sum() for i in uniques])
    vol = np.array([demand[series_of == i].sum() for i in uniques])
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(uniques), len(uniques))
        denom = vol[idx].sum()
        diffs[b] = (sum_a[idx].sum() - sum_b[idx].sum()) / denom if denom > 0 else np.nan
    lo, hi = np.nanquantile(diffs, [0.025, 0.975])
    denom = float(demand.sum())
    point = float((abs_err_a.sum() - abs_err_b.sum()) / denom) if denom > 0 else float("nan")
    return {
        "diff": point,
        "ci95": [float(lo), float(hi)],
        "spans_zero": bool(lo <= 0.0 <= hi),
        "n_boot": n_boot,
        "seed": seed,
    }


def paired_bootstrap_wrmsse(
    units_a: np.ndarray, units_b: np.ndarray, series_of: np.ndarray, n_boot: int, seed: int
) -> dict[str, Any]:
    """95% CI on pooled-WRMSSE(A) - pooled-WRMSSE(B), cluster bootstrap over series.

    ``units_*`` are per-(series x origin) RMSSE ratios (zero-scale units
    already excluded, pairwise aligned); the replicated statistic is the
    resampled mean difference.
    """
    uniques = np.unique(series_of)
    a_of = np.array([units_a[series_of == i].mean() for i in uniques])
    b_of = np.array([units_b[series_of == i].mean() for i in uniques])
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(uniques), len(uniques))
        diffs[b] = a_of[idx].mean() - b_of[idx].mean()
    lo, hi = np.quantile(diffs, [0.025, 0.975])
    return {
        "diff": float(units_a.mean() - units_b.mean()),
        "ci95": [float(lo), float(hi)],
        "spans_zero": bool(lo <= 0.0 <= hi),
        "n_boot": n_boot,
        "seed": seed,
    }
