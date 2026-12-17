"""Offline unit tests for NAB v2 causal paging layer (P1-P4 and v1-port)."""

import math
from datetime import datetime, timedelta

import numpy as np
import pytest
from anomaly_detection.paging import PAGING_GRID, PagingConfig, page_stream, page_v1_port


def _make_ts(n: int, step_min: int = 60) -> np.ndarray:
    start = datetime(2024, 1, 1, 0, 0, 0)
    return np.array(
        [np.datetime64(start + timedelta(minutes=step_min * i), "ns") for i in range(n)]
    )


def test_tau_uses_only_strictly_past_scores() -> None:
    n = 300
    ts = _make_ts(n, step_min=60)
    rng = np.random.default_rng(0)
    scores1 = rng.normal(0.0, 1.0, size=n)
    scores2 = scores1.copy()
    # Update instant u = ts[100] (probation=100, step=1h, update_hours=1h)
    scores2[100] = 9999.0
    cfg = PagingConfig(budget=0.02, persistence=(1, 1), severity_q=0.995, cooldown_hours=24.0)
    r1 = page_stream(ts, scores1, probation=100, cfg=cfg)
    r2 = page_stream(ts, scores2, probation=100, cfg=cfg)
    assert r1.tau[100] == r2.tau[100]
    assert r1.sigma is not None and r2.sigma is not None
    assert r1.sigma[100] == r2.sigma[100]


def test_trimmed_quantile_math() -> None:
    n = 250
    ts = _make_ts(n, step_min=60)
    scores = np.arange(n, dtype=np.float64)
    prob = 200
    cfg = PagingConfig(
        budget=0.01,
        persistence=(1, 1),
        severity_q=0.995,
        cooldown_hours=24.0,
        window_days=14.0,
        trim_frac=0.005,
        update_hours=1.0,
    )
    res = page_stream(ts, scores, probation=prob, cfg=cfg)
    ref = np.sort(scores[:prob])
    n_trim = math.ceil(0.005 * prob)
    expected_tau = float(np.quantile(ref[: prob - n_trim], 0.99))
    expected_sigma = float(np.quantile(ref, 0.995))
    assert res.tau[prob] == pytest.approx(expected_tau, abs=1e-12)
    assert res.sigma is not None
    assert res.sigma[prob] == pytest.approx(expected_sigma, abs=1e-12)


def test_persistence_2_of_3() -> None:
    n = 150
    ts = _make_ts(n, step_min=60)
    base = np.zeros(n, dtype=np.float64)
    # Pattern [1, 0, 1] at rows 110, 111, 112 -> candidate at 112
    s_hit = base.copy()
    s_hit[110] = 10.0
    s_hit[112] = 10.0
    cfg = PagingConfig(budget=0.02, persistence=(2, 3), severity_q=None, cooldown_hours=12.0)
    r_hit = page_stream(ts, s_hit, probation=100, cfg=cfg)
    assert list(r_hit.pages) == [112]

    # Pattern [1, 0, 0, 1] at rows 110, 113 -> no candidate
    s_miss = base.copy()
    s_miss[110] = 10.0
    s_miss[113] = 10.0
    r_miss = page_stream(ts, s_miss, probation=100, cfg=cfg)
    assert list(r_miss.pages) == []


def test_severity_floor_delays_or_blocks() -> None:
    n = 250
    ts = _make_ts(n, step_min=60)
    scores = np.zeros(n, dtype=np.float64)
    scores[:200] = np.linspace(0.0, 1.0, 200)
    # At row 200: tau ~ 0.98, sigma ~ 0.995
    # Episode 1 (rows 205..207): peaks at 0.990 (> tau, <= sigma) -> blocked
    scores[205:208] = [0.985, 0.990, 0.988]
    # Episode 2 (rows 220..223): crosses sigma at row 222 -> pages at 222
    scores[220:224] = [0.985, 0.990, 1.500, 1.600]
    cfg = PagingConfig(budget=0.02, persistence=(1, 1), severity_q=0.995, cooldown_hours=12.0)
    res = page_stream(ts, scores, probation=200, cfg=cfg)
    assert list(res.pages) == [222]
    assert res.n_suppressed_severity == 1


def test_cooldown_by_timestamp_irregular() -> None:
    # Irregular gaps: probation rows 0..49 hourly; scored rows with explicit timestamps
    start = datetime(2024, 1, 1, 0, 0, 0)
    ts_list = [start + timedelta(hours=i) for i in range(50)]
    t0 = ts_list[-1] + timedelta(hours=1)
    # Row 50: t0 (page 1)
    # Row 51: t0 + 1h (below)
    # Row 52: t0 + 10h (suppressed by 12h cooldown; MUST NOT reset cooldown)
    # Row 53: t0 + 11h (below)
    # Row 54: t0 + 12h (exact 12h from row 50 -> emits page 2!)
    ts_list.extend(
        [
            t0,
            t0 + timedelta(hours=1),
            t0 + timedelta(hours=10),
            t0 + timedelta(hours=11),
            t0 + timedelta(hours=12),
        ]
    )
    ts = np.array([np.datetime64(t, "ns") for t in ts_list])
    scores = np.zeros(len(ts), dtype=np.float64)
    scores[50] = 10.0
    scores[52] = 10.0
    scores[54] = 10.0
    cfg = PagingConfig(budget=0.02, persistence=(1, 1), severity_q=None, cooldown_hours=12.0)
    res = page_stream(ts, scores, probation=50, cfg=cfg)
    assert list(res.pages) == [50, 54]
    assert res.n_suppressed_cooldown == 1


def test_one_page_per_episode_at_first_qualifying_row() -> None:
    ts = _make_ts(120, step_min=60)
    scores = np.zeros(120, dtype=np.float64)
    # Contiguous run 102..106 with max at 105 -> must fire at FIRST row 102 (RC9)
    scores[102:107] = [2.0, 3.0, 4.0, 9.0, 2.0]
    cfg = PagingConfig(budget=0.02, persistence=(1, 1), severity_q=None, cooldown_hours=24.0)
    res = page_stream(ts, scores, probation=100, cfg=cfg)
    assert list(res.pages) == [102]
    assert res.n_episodes == 1

    res_v1 = page_v1_port(ts, scores, probation=100, segment_refs=[(100, 120, scores[:100])])
    assert list(res_v1.pages) == [102]


def test_constant_scores_never_page() -> None:
    ts = _make_ts(150, step_min=60)
    scores = np.full(150, 3.14, dtype=np.float64)
    for pcfg in PAGING_GRID:
        res = page_stream(ts, scores, probation=100, cfg=pcfg)
        assert res.pages.size == 0
    res_v1 = page_v1_port(ts, scores, probation=100, segment_refs=[(100, 150, scores[:100])])
    assert res_v1.pages.size == 0


def test_longer_cooldown_never_more_pages() -> None:
    rng = np.random.default_rng(77)
    ts = _make_ts(500, step_min=60)
    scores = rng.normal(0.0, 1.0, size=500)
    scores[200::15] += 8.0
    counts = []
    for c in (12.0, 24.0, 48.0):
        cfg = PagingConfig(budget=0.02, persistence=(1, 1), severity_q=None, cooldown_hours=c)
        counts.append(int(page_stream(ts, scores, probation=100, cfg=cfg).pages.size))
    assert counts[0] >= counts[1] >= counts[2]


def test_paging_grid_size_and_order() -> None:
    assert len(PAGING_GRID) == 24
    ids = [p.id for p in PAGING_GRID]
    assert len(set(ids)) == 24
    assert PAGING_GRID[0] == PagingConfig(0.01, (1, 1), None, 12.0)
    assert PAGING_GRID[1] == PagingConfig(0.01, (1, 1), None, 24.0)
    assert PAGING_GRID[2] == PagingConfig(0.01, (1, 1), None, 48.0)
    assert PAGING_GRID[3] == PagingConfig(0.01, (1, 1), 0.995, 12.0)
    assert PAGING_GRID[6] == PagingConfig(0.01, (2, 3), None, 12.0)
    assert PAGING_GRID[12] == PagingConfig(0.02, (1, 1), None, 12.0)
    assert PAGING_GRID[-1] == PagingConfig(0.02, (2, 3), 0.995, 48.0)
