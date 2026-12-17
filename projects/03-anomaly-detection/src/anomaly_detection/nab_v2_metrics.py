"""Per-series metrics, aggregation, and paired bootstrap/Wilcoxon statistics for NAB v2."""

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from scipy.stats import wilcoxon  # type: ignore[import-untyped]

from anomaly_detection.config import NabV2Config
from anomaly_detection.nab import match_events, range_f1, windows_to_mask
from anomaly_detection.nab_vus import paired_series_bootstrap
from anomaly_detection.range_pr import vus_pr

_UNSET: Any = object()


def series_metrics(
    ts: np.ndarray,
    scores: np.ndarray,
    pages: np.ndarray,
    probation: int,
    windows: list[list[str]],
    cfg: NabV2Config,
    *,
    precomputed_vus: Any = _UNSET,
) -> dict[str, Any]:
    """Compute operational and ranking metrics for one series' paged stream (lead = 0)."""
    ts_ns = ts.astype("datetime64[ns]")
    page_idx = np.asarray(pages, dtype=np.int64)
    page_ts = ts_ns[page_idx] if page_idx.size > 0 else np.array([], dtype="datetime64[ns]")

    n_windows = len(windows)
    if n_windows > 0:
        detected_flags, in_window = match_events(page_ts, windows, lead_steps=0, step_ns=None)
        n_detected = int(sum(detected_flags))
        false_pages = int((~in_window).sum())
        rf = range_f1(detected_flags, false_pages)
    else:
        detected_flags = []
        n_detected = 0
        false_pages = int(page_idx.size)
        rf = {"range_precision": 0.0, "range_recall": 0.0, "range_f1": 0.0}

    n_pages = int(page_idx.size)
    span_s = float((ts_ns[-1] - ts_ns[probation]).astype("timedelta64[s]").astype(np.float64))
    span_days = span_s / 86_400.0
    fp_per_week = float(false_pages / (span_days / 7.0)) if span_days > 0.0 else 0.0
    outside_share = float(false_pages / n_pages) if n_pages > 0 else 0.0

    vus_val: float | None
    if precomputed_vus is not _UNSET:
        vus_val = None if precomputed_vus is None else float(precomputed_vus)
    elif n_windows == 0:
        vus_val = None
    else:
        scored_ts = ts_ns[probation:]
        y_mask = windows_to_mask(scored_ts, windows)
        if not bool(y_mask.any()):
            vus_val = None
        else:
            sc = np.asarray(scores[probation:], dtype=np.float64).copy()
            fin = np.isfinite(sc)
            if not np.all(fin):
                fill = float(np.min(sc[fin])) if np.any(fin) else 0.0
                sc[~fin] = fill
            vus_val = float(
                vus_pr(
                    sc,
                    y_mask,
                    max_buffer=cfg.vus_max_buffer,
                    step=cfg.vus_buffer_step,
                    n_thresholds=cfg.vus_n_thresholds,
                )
            )

    return {
        "n_windows": n_windows,
        "detected": n_detected,
        "detected_flags": [bool(flag) for flag in detected_flags],
        "pages": n_pages,
        "false_pages": false_pages,
        "range_precision": float(rf["range_precision"]),
        "range_recall": float(rf["range_recall"]),
        "range_f1": float(rf["range_f1"]),
        "span_days": span_days,
        "false_pages_per_week": fp_per_week,
        "vus_pr": vus_val,
        "outside_share": outside_share,
    }


def compute_series_vus(
    ts: np.ndarray,
    scores: np.ndarray,
    probation: int,
    windows: list[list[str]],
    cfg: NabV2Config,
) -> float | None:
    """Compute VUS-PR on the scored span for a series (``None`` when ``n_windows == 0``)."""
    if not windows:
        return None
    ts_ns = ts.astype("datetime64[ns]")
    y_mask = windows_to_mask(ts_ns[probation:], windows)
    if not bool(y_mask.any()):
        return None
    sc = np.asarray(scores[probation:], dtype=np.float64).copy()
    fin = np.isfinite(sc)
    if not np.all(fin):
        fill = float(np.min(sc[fin])) if np.any(fin) else 0.0
        sc[~fin] = fill
    return float(
        vus_pr(
            sc,
            y_mask,
            max_buffer=cfg.vus_max_buffer,
            step=cfg.vus_buffer_step,
            n_thresholds=cfg.vus_n_thresholds,
        )
    )


def aggregate(rows: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Aggregate per-series metrics: F1/P/R/VUS over ``n_windows > 0``; FP/week over all."""
    all_rows = list(rows.values())
    with_w = [r for r in all_rows if int(r["n_windows"]) > 0]

    n_w = len(with_w)
    f1 = float(np.mean([float(r["range_f1"]) for r in with_w])) if n_w > 0 else 0.0
    precision = float(np.mean([float(r["range_precision"]) for r in with_w])) if n_w > 0 else 0.0
    recall = float(np.mean([float(r["range_recall"]) for r in with_w])) if n_w > 0 else 0.0
    vus_vals = [float(r["vus_pr"]) for r in with_w if r.get("vus_pr") is not None]
    vus_mean = float(np.mean(vus_vals)) if vus_vals else None

    fp_per_week = (
        float(np.mean([float(r["false_pages_per_week"]) for r in all_rows])) if all_rows else 0.0
    )
    total_pages = int(sum(int(r["pages"]) for r in all_rows))
    total_fp = int(sum(int(r["false_pages"]) for r in all_rows))
    total_detected = int(sum(int(r["detected"]) for r in all_rows))
    total_windows = int(sum(int(r["n_windows"]) for r in all_rows))
    outside_share = float(total_fp / total_pages) if total_pages > 0 else 0.0

    return {
        "F": f1,
        "FP_per_week": fp_per_week,
        "VUS": vus_mean,
        "precision": precision,
        "recall": recall,
        "pages": total_pages,
        "false_pages": total_fp,
        "detected": total_detected,
        "windows": total_windows,
        "outside_share": outside_share,
        "n_series": len(all_rows),
        "n_w": n_w,
    }


def paired_delta(
    a: Mapping[str, float],
    b: Mapping[str, float],
    keys: Sequence[str],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """Paired series-level percentile bootstrap for ``mean(a - b)`` over sorted ``keys``."""
    ordered = sorted(keys)
    va = np.array([float(a[k]) for k in ordered], dtype=np.float64)
    vb = np.array([float(b[k]) for k in ordered], dtype=np.float64)
    boot = paired_series_bootstrap(va, vb, agg="mean", n_boot=n_boot, seed=seed)
    return {
        "champion": float(boot["a"]),
        "comparator": float(boot["b"]),
        "delta": float(boot["point"]),
        "ci95": [float(boot["ci95"][0]), float(boot["ci95"][1])],
        "spans_zero": bool(boot["spans_zero"]),
        "n_series": int(boot["n_series"]),
        "n_boot": int(boot["n_boot"]),
        "seed": int(boot["seed"]),
    }


def wilcoxon_delta(
    a: Mapping[str, float],
    b: Mapping[str, float],
    keys: Sequence[str],
) -> dict[str, Any]:
    """Two-sided Wilcoxon signed-rank test on paired series differences ``a - b``."""
    ordered = sorted(keys)
    va = np.array([float(a[k]) for k in ordered], dtype=np.float64)
    vb = np.array([float(b[k]) for k in ordered], dtype=np.float64)
    diff = va - vb
    nonzero = int(np.sum(diff != 0.0))
    if nonzero == 0:
        return {
            "statistic": 0.0,
            "pvalue": 1.0,
            "n_series": len(ordered),
            "n_nonzero": 0,
            "median_delta": 0.0,
        }
    res = wilcoxon(diff, alternative="two-sided", zero_method="wilcox")
    return {
        "statistic": float(res.statistic),
        "pvalue": float(res.pvalue),
        "n_series": len(ordered),
        "n_nonzero": nonzero,
        "median_delta": float(np.median(diff)),
    }


def family_stratified_bootstrap(
    a: Mapping[str, float],
    b: Mapping[str, float],
    keys: Sequence[str],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """Paired bootstrap resampling within each NAB family, preserving family sizes."""
    ordered = sorted(keys)
    if not ordered:
        raise ValueError("family_stratified_bootstrap requires at least one key")
    by_family: dict[str, list[float]] = {}
    for k in ordered:
        fam = k.split("/", 1)[0]
        by_family.setdefault(fam, []).append(float(a[k]) - float(b[k]))

    fam_arrays = [np.asarray(by_family[f], dtype=np.float64) for f in sorted(by_family)]
    all_diffs = np.concatenate(fam_arrays)
    point = float(np.mean(all_diffs))

    rng = np.random.default_rng(seed)
    draws = np.empty(n_boot, dtype=np.float64)
    total_n = all_diffs.shape[0]
    for i in range(n_boot):
        acc = 0.0
        for arr in fam_arrays:
            idx = rng.integers(0, arr.shape[0], size=arr.shape[0])
            acc += float(np.sum(arr[idx]))
        draws[i] = acc / float(total_n)

    lo, hi = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))
    return {
        "delta": point,
        "ci95": [lo, hi],
        "spans_zero": bool(lo <= 0.0 <= hi),
        "n_series": total_n,
        "n_families": len(fam_arrays),
        "n_boot": int(n_boot),
        "seed": int(seed),
    }


def window_level_recall_bootstrap(
    det_a: Sequence[bool],
    det_b: Sequence[bool],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """Paired bootstrap over individual ``(series, window)`` detection outcomes."""
    va = np.asarray(det_a, dtype=np.float64)
    vb = np.asarray(det_b, dtype=np.float64)
    if va.shape[0] != vb.shape[0] or va.shape[0] == 0:
        raise ValueError("window_level_recall_bootstrap requires equal non-empty sequences")
    boot = paired_series_bootstrap(va, vb, agg="mean", n_boot=n_boot, seed=seed)
    return {
        "champion": float(boot["a"]),
        "comparator": float(boot["b"]),
        "delta": float(boot["point"]),
        "ci95": [float(boot["ci95"][0]), float(boot["ci95"][1])],
        "spans_zero": bool(boot["spans_zero"]),
        "n_windows": int(boot["n_series"]),
        "n_boot": int(boot["n_boot"]),
        "seed": int(boot["seed"]),
    }
