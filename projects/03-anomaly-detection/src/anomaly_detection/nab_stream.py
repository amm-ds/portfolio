"""Causal streaming context, refit schedule, and row-wise scorer runner for NAB v2."""

import math
import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
import polars as pl

from anomaly_detection.config import NabV2Config
from anomaly_detection.nab_corpus import probation_rows


@dataclass(frozen=True)
class SeriesContext:
    """Immutable per-series metadata computed strictly from probation and timestamps."""

    key: str
    ts: np.ndarray  # datetime64[ns], strictly increasing
    values: np.ndarray  # float64
    step_s: float  # median step in seconds
    probation: int
    refit_points: tuple[int, ...]
    period_rows: int
    period_hours: float
    period_detected: bool
    scale_floor: float


def refit_points(n: int, probation: int, every_frac: float) -> tuple[int, ...]:
    """Expanding/sliding refit boundaries: ``r_0 = probation``, step ``ceil(every_frac * n)``."""
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    if not 0 < probation < n:
        raise ValueError(f"probation ({probation}) must satisfy 0 < probation < n ({n})")
    if not 0 < every_frac <= 0.5:
        raise ValueError(f"every_frac must be in (0, 0.5], got {every_frac}")
    step = max(1, math.ceil(every_frac * n))
    pts: list[int] = []
    pos = probation
    while pos < n:
        pts.append(pos)
        pos += step
    return tuple(pts)


def detect_period(
    ts: np.ndarray,
    values: np.ndarray,
    probation: int,
    step_s: float,
    candidates_hours: Sequence[float],
    min_acf: float,
) -> tuple[int, float, bool]:
    """Detect dominant period strictly on ``values[:probation]`` using biased sample ACF.

    Candidate lag ``L = round(h * 3600 / step_s)`` is eligible iff ``1 <= L`` and
    ``2 * L <= probation``. Picks the candidate with highest sample ACF ``>= min_acf``;
    otherwise falls back to ``(max(1, round(24 * 3600 / step_s)), 24.0, False)``.
    """
    _ = ts
    v = np.asarray(values[:probation], dtype=np.float64)
    v_centered = v - float(np.mean(v)) if v.size > 0 else v
    denom = float(np.dot(v_centered, v_centered))

    best_acf = -np.inf
    best_lag: int | None = None
    best_hours: float | None = None

    for h in candidates_hours:
        lag = round(h * 3600.0 / max(step_s, 1e-9))
        if lag < 1 or 2 * lag > probation:
            continue
        acf = 0.0 if denom <= 0.0 else float(np.dot(v_centered[:-lag], v_centered[lag:]) / denom)
        if acf >= min_acf and acf > best_acf:
            best_acf = acf
            best_lag = lag
            best_hours = float(h)

    if best_lag is not None and best_hours is not None:
        return best_lag, best_hours, True

    fallback_lag = max(1, round(24.0 * 3600.0 / max(step_s, 1e-9)))
    return fallback_lag, 24.0, False


def build_context(key: str, df: pl.DataFrame, cfg: NabV2Config) -> SeriesContext:
    """Build a causal :class:`SeriesContext` from one NAB series DataFrame."""
    sorted_df = df.sort("timestamp", maintain_order=True)
    ts = sorted_df["timestamp"].to_numpy().astype("datetime64[ns]")
    values = sorted_df["value"].to_numpy().astype(np.float64)
    n = len(values)
    if n < 3:
        raise ValueError(f"series {key!r} has too few rows: {n}")

    diffs_ns = np.diff(ts.astype(np.int64))
    if np.any(diffs_ns < 0):
        raise ValueError(f"series {key!r} timestamps must be non-decreasing")
    pos_diffs = diffs_ns[diffs_ns > 0]
    if pos_diffs.size == 0:
        raise ValueError(f"series {key!r} has zero positive timestamp steps")
    step_s = float(np.median(pos_diffs) / 1e9)
    prob = probation_rows(n, percent=cfg.probation_percent, cap=cfg.probation_cap_rows)
    r_pts = refit_points(n, prob, cfg.refit_every_frac)
    period_rows, period_hours, period_detected = detect_period(
        ts,
        values,
        prob,
        step_s,
        cfg.period_candidates_hours,
        cfg.period_min_acf,
    )
    p1, p99 = np.percentile(values[:prob], [1.0, 99.0])
    scale_floor = float(cfg.scale_floor_frac * (float(p99) - float(p1)) + 1e-12)
    return SeriesContext(
        key=key,
        ts=ts,
        values=values,
        step_s=step_s,
        probation=prob,
        refit_points=r_pts,
        period_rows=period_rows,
        period_hours=period_hours,
        period_detected=period_detected,
        scale_floor=scale_floor,
    )


class FittedScorer(Protocol):
    """Row-wise stateless scorer produced by :meth:`StreamScorer.fit`."""

    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray: ...


class StreamScorer(Protocol):
    """Causal streaming detector interface."""

    id: str

    def features(self, ctx: SeriesContext) -> np.ndarray: ...

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer: ...


@dataclass(frozen=True)
class StreamResult:
    """Per-series causal streaming output."""

    scorer_id: str
    scores: np.ndarray
    fit_ranges: tuple[tuple[int, int], ...]
    segment_of_row: np.ndarray
    runtime_s: float
    segment_references: tuple[tuple[int, int, np.ndarray], ...] = ()
    unfit_segments: tuple[int, ...] = ()
    metadata: tuple[tuple[str, int], ...] = ()


def run_stream(scorer: StreamScorer, ctx: SeriesContext, cfg: NabV2Config) -> StreamResult:
    """Run one :class:`StreamScorer` causally across all refit segments of ``ctx``."""
    t0 = time.perf_counter()
    f_all = np.asarray(scorer.features(ctx), dtype=np.float64)
    n = len(ctx.values)
    if f_all.ndim == 1:
        f_all = f_all[:, None]
    if f_all.shape[0] != n:
        raise ValueError(f"scorer {scorer.id!r} returned {f_all.shape[0]} feature rows for n={n}")

    scores = np.full(n, np.nan, dtype=np.float64)
    segment_of_row = np.full(n, -1, dtype=np.int64)
    fit_ranges: list[tuple[int, int]] = []
    segment_refs: list[tuple[int, int, np.ndarray]] = []
    unfit_segments: list[int] = []
    ocsvm_fit_rows_max = 0

    for seg_idx, r_k in enumerate(ctx.refit_points):
        seg_end = ctx.refit_points[seg_idx + 1] if seg_idx + 1 < len(ctx.refit_points) else n
        fit_lo = max(0, r_k - cfg.max_fit_rows)
        fit_hi = r_k
        fit_ranges.append((fit_lo, fit_hi))
        segment_of_row[r_k:seg_end] = seg_idx

        f_window = f_all[fit_lo:fit_hi]
        finite_fit = np.all(np.isfinite(f_window), axis=1)
        f_fit = f_window[finite_fit]

        if f_fit.shape[0] < 2:
            unfit_segments.append(seg_idx)
            segment_refs.append((r_k, seg_end, np.array([], dtype=np.float64)))
            continue

        fitted = scorer.fit(f_fit, ctx, seg_idx)
        ocsvm_rows = getattr(fitted, "ocsvm_fit_rows", 0)
        if isinstance(ocsvm_rows, int) and ocsvm_rows > ocsvm_fit_rows_max:
            ocsvm_fit_rows_max = ocsvm_rows

        if seg_idx == 0:
            f_prob = f_all[: ctx.probation]
            finite_prob = np.all(np.isfinite(f_prob), axis=1)
            if np.any(finite_prob):
                scores[: ctx.probation][finite_prob] = np.asarray(
                    fitted(f_prob[finite_prob]), dtype=np.float64
                )

        f_seg = f_all[r_k:seg_end]
        finite_seg = np.all(np.isfinite(f_seg), axis=1)
        if np.any(finite_seg):
            scores[r_k:seg_end][finite_seg] = np.asarray(
                fitted(f_seg[finite_seg]), dtype=np.float64
            )

        segment_refs.append((r_k, seg_end, np.asarray(fitted.reference, dtype=np.float64)))

    runtime_s = time.perf_counter() - t0
    meta: tuple[tuple[str, int], ...] = (
        (("ocsvm_fit_rows_max", ocsvm_fit_rows_max),) if ocsvm_fit_rows_max > 0 else ()
    )
    return StreamResult(
        scorer_id=scorer.id,
        scores=scores,
        fit_ranges=tuple(fit_ranges),
        segment_of_row=segment_of_row,
        runtime_s=runtime_s,
        segment_references=tuple(segment_refs),
        unfit_segments=tuple(unfit_segments),
        metadata=meta,
    )
