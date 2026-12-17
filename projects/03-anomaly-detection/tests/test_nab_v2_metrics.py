"""Offline unit tests for NAB v2 per-series metrics, aggregation, and gate boundaries."""

from datetime import datetime, timedelta

import numpy as np
import pytest
from anomaly_detection.config import NabV2Config
from anomaly_detection.nab import match_events, range_f1
from anomaly_detection.nab_v2_metrics import aggregate, paired_delta, series_metrics
from anomaly_detection.nab_v2_sealed import evaluate_gates


def _make_ts(n: int, step_min: int = 60) -> np.ndarray:
    start = datetime(2024, 1, 1, 0, 0, 0)
    return np.array(
        [np.datetime64(start + timedelta(minutes=step_min * i), "ns") for i in range(n)]
    )


def test_series_metrics_matches_v1_range_f1() -> None:
    # 14 days scored (336h) after 24h probation -> span_days = 14.0 -> 2.0 weeks
    n = 24 + 337
    ts = _make_ts(n, step_min=60)
    scores = np.zeros(n, dtype=np.float64)
    scores[100:110] = 5.0
    windows = [
        ["2024-01-05 04:00:00.000000", "2024-01-05 14:00:00.000000"],  # rows 100..110
        ["2024-01-10 00:00:00.000000", "2024-01-10 10:00:00.000000"],  # missed
    ]
    pages = np.array([105, 250], dtype=np.int64)  # 1 hit, 1 false page
    cfg = NabV2Config(vus_max_buffer=10, vus_buffer_step=5, vus_n_thresholds=20)
    got = series_metrics(ts, scores, pages, probation=24, windows=windows, cfg=cfg)

    det, in_w = match_events(ts[pages], windows, lead_steps=0, step_ns=None)
    expected_rf = range_f1(det, int((~in_w).sum()))
    assert got["range_precision"] == pytest.approx(expected_rf["range_precision"])
    assert got["range_recall"] == pytest.approx(expected_rf["range_recall"])
    assert got["range_f1"] == pytest.approx(expected_rf["range_f1"])
    assert got["span_days"] == pytest.approx(14.0)
    assert got["false_pages_per_week"] == pytest.approx(0.5)
    assert got["vus_pr"] is not None


def test_no_window_series_counts_only_in_fp() -> None:
    rows = {
        "fam/with_w": {
            "n_windows": 2,
            "detected": 1,
            "pages": 2,
            "false_pages": 1,
            "range_precision": 0.5,
            "range_recall": 0.5,
            "range_f1": 0.5,
            "false_pages_per_week": 1.0,
            "vus_pr": 0.6,
        },
        "fam/no_w": {
            "n_windows": 0,
            "detected": 0,
            "pages": 3,
            "false_pages": 3,
            "range_precision": 0.0,
            "range_recall": 0.0,
            "range_f1": 0.0,
            "false_pages_per_week": 3.0,
            "vus_pr": None,
        },
    }
    agg = aggregate(rows)
    assert agg["n_w"] == 1
    assert agg["n_series"] == 2
    assert agg["F"] == pytest.approx(0.5)
    assert agg["VUS"] == pytest.approx(0.6)
    assert agg["FP_per_week"] == pytest.approx(2.0)


def test_gate_rules_boundaries() -> None:
    cfg = NabV2Config(n_boot=200, bootstrap_seed=42)
    keys = [f"fam/s{i}" for i in range(10)]

    def _rows(
        f1: float, fp: float, rec: float, vus: float, prec: float
    ) -> dict[str, dict[str, float]]:
        return {
            k: {
                "range_f1": f1,
                "false_pages_per_week": fp,
                "range_recall": rec,
                "vus_pr": vus,
                "range_precision": prec,
            }
            for k in keys
        }

    # Exact boundary cases (constant per-series delta -> degenerate CI == [delta, delta])
    c0 = _rows(0.50, 1.00, 0.70, 0.02, 0.40)
    # G2 fails at ci95[0] == 0; G3 passes at ci95[1] == 0; G4 passes at -0.05;
    # G5 passes at -0.02 (0.00 - 0.02 exact); G6 fails at equality with p97.5
    ch = _rows(0.50, 1.00, 0.65, 0.00, 0.30)
    rand_draws = [0.30] * 16
    gates = evaluate_gates(ch, c0, rand_draws, keys, keys, cfg)
    assert gates["G2"]["pass"] is False
    assert gates["G3"]["pass"] is True
    assert gates["G4"]["pass"] is True
    assert gates["G5"]["pass"] is True
    assert gates["G6"]["pass"] is False

    # Passing all G2..G6 strictly
    ch_pass = _rows(0.60, 0.80, 0.66, 0.01, 0.31)
    gates_pass = evaluate_gates(ch_pass, c0, rand_draws, keys, keys, cfg)
    assert all(gates_pass[g]["pass"] is True for g in ("G2", "G3", "G4", "G5", "G6"))


def test_bootstrap_deterministic() -> None:
    keys = [f"fam/s{i}" for i in range(12)]
    a = {k: 0.1 * i for i, k in enumerate(keys)}
    b = {k: 0.05 * i for i, k in enumerate(keys)}
    r1 = paired_delta(a, b, keys, n_boot=2000, seed=42)
    r2 = paired_delta(a, b, list(reversed(keys)), n_boot=2000, seed=42)
    assert r1 == r2
    assert r1["n_boot"] == 2000
    assert r1["seed"] == 42
