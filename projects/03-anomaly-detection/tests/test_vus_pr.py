"""Fast offline unit tests for VUS-PR (Paparrizos et al. 2022) and seasonal-naive baseline."""

import numpy as np
import pytest
from anomaly_detection.nab_vus import paired_series_bootstrap, seasonal_naive_residual_scores
from anomaly_detection.range_pr import extend_positive_range, range_auc_pr, vus_pr


def test_extend_positive_range_symmetric_slopes() -> None:
    y = np.zeros(20, dtype=int)
    y[8:12] = 1
    ext = extend_positive_range(y, buffer_len=6)  # half = 3
    assert np.all(ext[8:12] == 1.0)
    # symmetric slopes decreasing away from [8, 11]
    assert ext[7] == pytest.approx(ext[12])
    assert ext[6] == pytest.approx(ext[13])
    assert ext[5] == pytest.approx(ext[14])
    assert 0.0 < ext[5] < ext[6] < ext[7] < 1.0
    assert ext[4] == 0.0 and ext[15] == 0.0


def test_vus_pr_perfect_beats_random_and_constant() -> None:
    y = np.zeros(200, dtype=int)
    y[40:55] = 1
    y[130:145] = 1
    perfect = y.astype(float)
    rng = np.random.default_rng(7)
    noise = rng.random(200)
    constant = np.zeros(200, dtype=float)

    v_perf = vus_pr(perfect, y, max_buffer=20, step=2, n_thresholds=100)
    v_noise = vus_pr(noise, y, max_buffer=20, step=2, n_thresholds=100)
    v_const = vus_pr(constant, y, max_buffer=20, step=2, n_thresholds=100)

    assert range_auc_pr(perfect, y, buffer_len=0) == pytest.approx(1.0)
    assert range_auc_pr(constant, y, buffer_len=0) == pytest.approx(y.mean())
    assert v_perf > 0.85
    assert v_perf > v_noise + 0.4
    assert 0.0 < v_const < 0.35


def test_vus_pr_rewards_near_miss_with_buffer() -> None:
    y = np.zeros(100, dtype=int)
    y[50:56] = 1
    # Shifted spike inside the leading edge + one point inside window for existence
    shifted = np.zeros(100, dtype=float)
    shifted[46:51] = 1.0
    auc0 = range_auc_pr(shifted, y, buffer_len=0)
    auc20 = range_auc_pr(shifted, y, buffer_len=20)
    assert auc20 > auc0


def test_seasonal_naive_residual_detects_daily_spike_causally() -> None:
    # 6 days of hourly sinusoid (period = 24); spike on day 5
    t = np.arange(24 * 6, dtype=float)
    values = 10.0 + 3.0 * np.sin(2.0 * np.pi * t / 24.0)
    values[24 * 5 + 6] += 15.0  # test spike
    step_ns = 3_600_000_000_000.0
    n_train = 24 * 4
    ref_scores, test_scores, period = seasonal_naive_residual_scores(values, n_train, step_ns)
    assert period == 24
    assert len(ref_scores) == n_train and len(test_scores) == len(values) - n_train
    # The test spike index is (24*5 + 6) - 24*4 = 30
    assert int(np.argmax(test_scores)) == 30
    assert test_scores[30] > 10.0 * np.median(ref_scores)


def test_paired_series_bootstrap_deterministic_and_exact_sign() -> None:
    a = np.array([0.8, 0.7, 0.9, 0.6, 0.85])
    b = np.array([0.2, 0.3, 0.4, 0.25, 0.35])
    r1 = paired_series_bootstrap(a, b, agg="mean", n_boot=500, seed=42)
    r2 = paired_series_bootstrap(a, b, agg="mean", n_boot=500, seed=42)
    assert r1 == r2
    assert r1["point"] == pytest.approx(float((a - b).mean()))
    assert r1["ci95"][0] > 0.0 and not r1["spans_zero"]
