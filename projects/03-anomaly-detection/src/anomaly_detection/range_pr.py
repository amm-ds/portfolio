"""Range-based PR evaluation with no-skill controls (external evaluation P1).

``average_precision_score`` scores pointwise label/score agreement; the
operational question is different — how do range precision and recall trade
off as the alert threshold moves, under the project's own window-matching
semantics? This module sweeps the threshold over the score quantiles, computes
(range-recall, range-precision) via :func:`anomaly_detection.nab.match_events`,
and integrates the curve (trapezoid, standard (0, 1) start). It also reports
precision/recall at fixed alert budgets (PA%K — the top-k% highest scores
alert), and aggregates a seeded random-scorer ensemble as the no-skill band
every champion number is read against.
"""

from collections.abc import Callable

import numpy as np

from anomaly_detection.nab import LEAD_STEPS, match_events, range_f1


def interp_precision(recalls: np.ndarray, precisions: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Precision interpolated at common recall grid points (for mean curves)."""
    if len(recalls) == 0:
        return np.ones(len(grid))
    return np.asarray(np.interp(grid, recalls, precisions), dtype=float)


def range_pr_points(
    scores: np.ndarray,
    alert_times: np.ndarray,
    windows: list[list[str]],
    step_ns: float,
    lead_steps: int = LEAD_STEPS,
    n_thresholds: int = 16,
) -> tuple[np.ndarray, np.ndarray]:
    """(recall, precision) points over a quantile threshold sweep.

    Thresholds run from the 99th to the 0th score quantile; each point uses
    the window-matching semantics the rest of the evaluation commits to.
    """
    if len(scores) == 0:
        return np.array([0.0]), np.array([1.0])
    # the grid spans the max score down to the minimum quantile: the top
    # threshold fires only the highest scores (precision 1 at low recall),
    # which a pure quantile grid misses when positives sit above the 99th
    # percentile — the operating point an alert system actually lives at
    grid = np.unique(
        np.concatenate(
            (
                [float(scores.max())],
                np.quantile(scores, np.linspace(0.99, 0.0, n_thresholds)),
            )
        )
    )
    recalls: list[float] = []
    precisions: list[float] = []
    # descending thresholds: at each recall level the first point generated is
    # the highest-precision one, so the dedupe below keeps the best
    for threshold in sorted(grid, reverse=True):
        alerts = scores >= float(threshold)
        detected, in_window = match_events(alert_times[alerts], windows, lead_steps, step_ns)
        rf = range_f1(detected, int((~in_window).sum()))
        recalls.append(rf["range_recall"])
        precisions.append(rf["range_precision"])
    order = np.argsort(recalls, kind="stable")
    r = np.asarray(recalls, dtype=float)[order]
    p = np.asarray(precisions, dtype=float)[order]
    # dedupe recall ties, keeping the best precision at each recall level
    keep = np.concatenate(([True], np.diff(r) > 0))
    return np.concatenate(([0.0], r[keep])), np.concatenate(([1.0], p[keep]))


def range_pr_area(
    scores: np.ndarray,
    alert_times: np.ndarray,
    windows: list[list[str]],
    step_ns: float,
    lead_steps: int = LEAD_STEPS,
    n_thresholds: int = 16,
) -> float:
    """Trapezoidal area under the range-PR curve (VUS-PR at lead_steps fixed)."""
    r, p = range_pr_points(scores, alert_times, windows, step_ns, lead_steps, n_thresholds)
    r_ext = np.concatenate((r, [1.0]))
    p_ext = np.concatenate((p, [p[-1] if len(p) else 1.0]))
    area = np.sum((r_ext[1:] - r_ext[:-1]) * (p_ext[1:] + p_ext[:-1]) / 2.0)
    return float(area)


def pa_k(
    scores: np.ndarray,
    alert_times: np.ndarray,
    windows: list[list[str]],
    step_ns: float,
    k_pct: float,
    lead_steps: int = LEAD_STEPS,
) -> dict[str, float]:
    """Precision/recall when only the top-k%% highest scores may alert."""
    n = len(scores)
    k = max(1, round(n * k_pct / 100.0))
    top = np.sort(np.argsort(-scores, kind="stable")[:k])
    detected, in_window = match_events(alert_times[top], windows, lead_steps, step_ns)
    rf = range_f1(detected, int((~in_window).sum()))
    return {
        "k_pct": float(k_pct),
        "alerts": int(k),
        "tp": int(sum(detected)),
        "fp": int((~in_window).sum()),
        **rf,
    }


def band(
    seeds: range,
    measure: Callable[[int], dict[str, float]],
) -> dict[str, dict[str, float]]:
    """Aggregate a seeded no-skill ensemble: mean + 2.5/97.5 percentiles."""
    draws = [measure(seed) for seed in seeds]
    out: dict[str, dict[str, float]] = {}
    for key in ("range_pr_auc", "pa_k_precision", "pa_k_recall"):
        values = np.array([draw[key] for draw in draws], dtype=float)
        out[key] = {
            "mean": float(values.mean()),
            "p2.5": float(np.percentile(values, 2.5)),
            "p97.5": float(np.percentile(values, 97.5)),
        }
    return out


def _contiguous_segments(labels: np.ndarray) -> list[tuple[int, int]]:
    """Return inclusive ``(start, end)`` index pairs for contiguous positive runs."""
    y = np.asarray(labels, dtype=int) > 0
    if not y.any():
        return []
    padded = np.concatenate(([False], y, [False]))
    diff = np.diff(padded.astype(int))
    starts = np.flatnonzero(diff == 1)
    ends = np.flatnonzero(diff == -1) - 1
    return [(int(s), int(e)) for s, e in zip(starts, ends, strict=True)]


def extend_positive_range(labels: np.ndarray, buffer_len: int) -> np.ndarray:
    """Continuous sloped label extension for VUS-PR (Paparrizos et al., PVLDB 2022).

    Each true anomaly segment ``[s, e]`` stays at ``1.0`` and receives symmetric
    half-buffers of length ``h = buffer_len // 2`` on both sides with concave
    slope ``sqrt(1 - (d / (h + 1))**2)`` for ``d = 1..h``. Overlapping buffers
    take the pointwise maximum.
    """
    y = np.asarray(labels, dtype=float)
    extended = np.where(y > 0.0, 1.0, 0.0)
    half = int(buffer_len) // 2
    if half <= 0:
        return extended
    n = len(extended)
    slope = np.sqrt(1.0 - (np.arange(1, half + 1, dtype=float) / (half + 1)) ** 2)
    for start, end in _contiguous_segments(y):
        lo = max(0, start - half)
        left_k = start - lo
        if left_k > 0:
            extended[lo:start] = np.maximum(extended[lo:start], slope[:left_k][::-1])
        hi = min(n, end + 1 + half)
        right_k = hi - (end + 1)
        if right_k > 0:
            extended[end + 1 : hi] = np.maximum(extended[end + 1 : hi], slope[:right_k])
    return extended


def range_auc_pr(
    scores: np.ndarray,
    labels: np.ndarray,
    buffer_len: int,
    *,
    n_thresholds: int = 250,
) -> float:
    """Range-AUC-PR at a single buffer length ``buffer_len`` (Paparrizos et al., 2022).

    Uses continuous buffered labels ``y_ext = extend_positive_range(labels, buffer_len)``,
    existence-weighted range recall ``(y_ext . P) / sum(y_ext) * Existence(y, P)``,
    and buffered range precision ``(y_ext . P) / sum(P)``, integrated via the
    trapezoidal rule over descending score thresholds.
    """
    s = np.asarray(scores, dtype=float)
    y = np.asarray(labels, dtype=int)
    if len(s) != len(y) or len(s) == 0:
        raise ValueError("scores and labels must be non-empty arrays of equal length")
    segments = _contiguous_segments(y)
    if not segments:
        raise ValueError("range_auc_pr requires at least one positive label")

    y_ext = extend_positive_range(y, buffer_len)
    ext_sum = float(y_ext.sum())

    order = np.argsort(-s, kind="stable")
    s_sorted = s[order]
    cum_tp = np.cumsum(y_ext[order])
    seg_max = np.array([float(s[start : end + 1].max()) for start, end in segments], dtype=float)

    uniq = np.unique(s)
    if len(uniq) <= n_thresholds:
        thresholds = uniq[::-1]
    else:
        q_grid = np.quantile(s, np.linspace(1.0, 0.0, n_thresholds))
        thresholds = np.unique(np.concatenate(([float(s.max()), float(s.min())], q_grid)))[::-1]

    recalls = np.empty(len(thresholds) + 1, dtype=float)
    precisions = np.empty(len(thresholds) + 1, dtype=float)
    for i, tau in enumerate(thresholds, start=1):
        n_pred = int(np.searchsorted(-s_sorted, -float(tau), side="right"))
        if n_pred == 0:
            recalls[i] = 0.0
            precisions[i] = 1.0
            continue
        tp = float(cum_tp[n_pred - 1])
        existence = float(np.mean(seg_max >= float(tau)))
        recalls[i] = (tp / ext_sum) * existence
        precisions[i] = tp / float(n_pred)
    recalls[0] = 0.0
    precisions[0] = precisions[1]
    return float(np.sum((recalls[1:] - recalls[:-1]) * (precisions[1:] + precisions[:-1]) / 2.0))


def vus_pr(
    scores: np.ndarray,
    labels: np.ndarray,
    *,
    max_buffer: int = 100,
    step: int = 2,
    n_thresholds: int = 250,
) -> float:
    """Volume Under the Surface for Precision-Recall (Paparrizos et al., PVLDB 2022).

    Averages ``range_auc_pr`` across buffer lengths ``0, step, ..., max_buffer``
    (uniform trapezoidal mean over the buffer axis).
    """
    if max_buffer < 0 or step <= 0:
        raise ValueError("max_buffer must be >= 0 and step must be > 0")
    buffers = list(range(0, max_buffer + 1, step))
    if buffers[-1] != max_buffer:
        buffers.append(max_buffer)
    aucs = np.array(
        [range_auc_pr(scores, labels, b, n_thresholds=n_thresholds) for b in buffers],
        dtype=float,
    )
    if len(buffers) == 1:
        return float(aucs[0])
    b_arr = np.asarray(buffers, dtype=float)
    area = float(np.sum((b_arr[1:] - b_arr[:-1]) * (aucs[1:] + aucs[:-1]) / 2.0))
    return area / float(b_arr[-1] - b_arr[0])
