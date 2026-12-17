"""Offline unit tests for NAB v2 causal streaming and R10 future-perturbation bit-identity."""

from datetime import datetime, timedelta

import numpy as np
import polars as pl
import pytest
from anomaly_detection.config import AnomalyConfig, NabV2Config
from anomaly_detection.nab_stream import (
    FittedScorer,
    SeriesContext,
    build_context,
    detect_period,
    refit_points,
    run_stream,
)
from anomaly_detection.paging import PAGING_GRID, PagingConfig, page_stream, page_v1_port
from anomaly_detection.ts_detectors import CANDIDATE_SCORERS, COMPARATORS, make_scorer

ALL_SCORER_IDS: tuple[str, ...] = (*CANDIDATE_SCORERS, *COMPARATORS, "random")
PERTURB_CUTS: tuple[str, ...] = ("prob_plus_7", "mid", "tail")
PERTURB_KINDS: tuple[str, ...] = ("noise", "shift", "dup_block")


def make_series(n: int = 1500, step_min: int = 5, seed: int = 0) -> pl.DataFrame:
    """Synthetic daily sinusoid + noise with a spike at 1100 and level shift at 1300."""
    rng = np.random.default_rng(seed)
    start = datetime(2024, 1, 1, 0, 0, 0)
    ts = [start + timedelta(minutes=step_min * i) for i in range(n)]
    t_hours = np.arange(n, dtype=np.float64) * (step_min / 60.0)
    values = 10.0 + 3.0 * np.sin(2.0 * np.pi * t_hours / 24.0) + rng.normal(0.0, 0.25, size=n)
    if n > 1105:
        values[1100:1103] += 8.0
    if n > 1300:
        values[1300:] += 4.5
    return pl.DataFrame({"timestamp": ts, "value": values})


def make_irregular_series(n: int = 900, seed: int = 1) -> pl.DataFrame:
    """Irregularly spaced timestamps (random 3-12 min gaps)."""
    rng = np.random.default_rng(seed)
    gaps = rng.integers(3, 13, size=n - 1)
    ts = [datetime(2024, 1, 1, 0, 0, 0)]
    for g in gaps:
        ts.append(ts[-1] + timedelta(minutes=int(g)))
    t_hours = np.array([(t - ts[0]).total_seconds() / 3600.0 for t in ts], dtype=np.float64)
    values = 5.0 + 2.0 * np.sin(2.0 * np.pi * t_hours / 24.0) + rng.normal(0.0, 0.2, size=n)
    return pl.DataFrame({"timestamp": ts, "value": values})


def _small_config() -> AnomalyConfig:
    return AnomalyConfig(
        n_estimators=20,
        nab_v2=NabV2Config(if_n_estimators=20),
    )


class _RecordingFitted:
    def __init__(self, ref: np.ndarray) -> None:
        self.reference = ref

    def __call__(self, f: np.ndarray) -> np.ndarray:
        return np.asarray(f[:, 0], dtype=np.float64)


class RecordingScorer:
    """Instrumented scorer verifying exact fit ranges per segment."""

    id = "recording"

    def __init__(self) -> None:
        self.seen_segments: list[tuple[int, int]] = []

    def features(self, ctx: SeriesContext) -> np.ndarray:
        return ctx.values[:, None]

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = ctx
        self.seen_segments.append((segment, int(f_fit.shape[0])))
        return _RecordingFitted(np.asarray(f_fit[:, 0], dtype=np.float64).copy())


def test_refit_points_rule() -> None:
    pts = refit_points(4032, 604, 0.10)
    assert pts[0] == 604
    assert pts[1] == 1008
    assert pts[2] == 1412
    assert all(p < 4032 for p in pts)
    assert all(pts[i + 1] - pts[i] == 404 for i in range(len(pts) - 1))


def test_fit_ranges_strictly_before_segment() -> None:
    df = make_series(n=1500, step_min=5, seed=0)
    cfg = NabV2Config(max_fit_rows=500)
    ctx = build_context("test/series", df, cfg)
    scorer = RecordingScorer()
    res = run_stream(scorer, ctx, cfg)
    assert len(res.fit_ranges) == len(ctx.refit_points)
    for k, (lo, hi) in enumerate(res.fit_ranges):
        r_k = ctx.refit_points[k]
        assert hi == r_k
        assert lo == max(0, r_k - cfg.max_fit_rows)
        assert scorer.seen_segments[k] == (k, hi - lo)


@pytest.fixture(scope="module")
def base_stream_context() -> tuple[pl.DataFrame, SeriesContext, AnomalyConfig]:
    df = make_series(n=1500, step_min=5, seed=0)
    cfg = _small_config()
    ctx = build_context("test/r10", df, cfg.nab_v2)
    return df, ctx, cfg


def _resolve_cut(cut_name: str, ctx: SeriesContext) -> int:
    n = ctx.values.shape[0]
    if cut_name == "prob_plus_7":
        return ctx.probation + 7
    if cut_name == "mid":
        return n // 2
    if cut_name == "tail":
        return n - 50
    raise ValueError(cut_name)


def _apply_dup_block(df: pl.DataFrame, cut: int, block_len: int = 12) -> pl.DataFrame:
    ts = df["timestamp"].to_list()
    end = min(len(ts), cut + block_len)
    for i in range(cut, end):
        ts[i] = ts[cut]
    return df.with_columns(pl.Series("timestamp", ts))


def _perturb_future(df: pl.DataFrame, cut: int, kind: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    base_df = _apply_dup_block(df, cut) if kind == "dup_block" else df
    vals = base_df["value"].to_numpy().astype(np.float64).copy()
    sigma = float(np.std(vals[: cut + 1])) or 1.0
    if kind == "noise":
        rng = np.random.default_rng(12345 + cut)
        vals[cut + 1 :] += rng.normal(0.0, 5.0 * sigma, size=vals.shape[0] - (cut + 1))
    elif kind in ("shift", "dup_block"):
        vals[cut + 1 :] *= 10.0
    else:
        raise ValueError(kind)
    return base_df, base_df.with_columns(pl.Series("value", vals))


@pytest.mark.parametrize("scorer_id", ALL_SCORER_IDS)
@pytest.mark.parametrize("cut_name", PERTURB_CUTS)
@pytest.mark.parametrize("kind", PERTURB_KINDS)
def test_future_perturbation_bit_identity(
    scorer_id: str,
    cut_name: str,
    kind: str,
    base_stream_context: tuple[pl.DataFrame, SeriesContext, AnomalyConfig],
) -> None:
    df, ctx0, cfg = base_stream_context
    cut = _resolve_cut(cut_name, ctx0)
    df1, df2 = _perturb_future(df, cut, kind)
    ctx1 = ctx0 if kind != "dup_block" else build_context("test/r10", df1, cfg.nab_v2)
    ctx2 = build_context("test/r10", df2, cfg.nab_v2)

    res1 = run_stream(make_scorer(scorer_id, cfg), ctx1, cfg.nab_v2)
    res2 = run_stream(make_scorer(scorer_id, cfg), ctx2, cfg.nab_v2)
    assert np.array_equal(res1.scores[: cut + 1], res2.scores[: cut + 1], equal_nan=True)


@pytest.mark.parametrize("paging_cfg", (*PAGING_GRID, None), ids=lambda c: c.id if c else "v1_port")
@pytest.mark.parametrize("cut_name", PERTURB_CUTS)
def test_paging_future_perturbation_bit_identity(
    paging_cfg: PagingConfig | None,
    cut_name: str,
    base_stream_context: tuple[pl.DataFrame, SeriesContext, AnomalyConfig],
) -> None:
    _, ctx, _ = base_stream_context
    cut = _resolve_cut(cut_name, ctx)
    rng = np.random.default_rng(99)
    n = ctx.values.shape[0]
    scores1 = rng.normal(0.0, 1.0, size=n)
    scores1[ctx.probation + 3 : ctx.probation + 10] += 5.0
    scores2 = scores1.copy()
    scores2[cut + 1 :] = scores2[cut + 1 :] * 10.0 + rng.normal(0.0, 5.0, size=n - (cut + 1))

    if paging_cfg is None:
        seg_refs1 = [
            (r_k, ctx.refit_points[i + 1] if i + 1 < len(ctx.refit_points) else n, scores1[:r_k])
            for i, r_k in enumerate(ctx.refit_points)
        ]
        seg_refs2 = [
            (r_k, ctx.refit_points[i + 1] if i + 1 < len(ctx.refit_points) else n, scores2[:r_k])
            for i, r_k in enumerate(ctx.refit_points)
        ]
        p1 = page_v1_port(ctx.ts, scores1, ctx.probation, seg_refs1)
        p2 = page_v1_port(ctx.ts, scores2, ctx.probation, seg_refs2)
    else:
        p1 = page_stream(ctx.ts, scores1, ctx.probation, paging_cfg)
        p2 = page_stream(ctx.ts, scores2, ctx.probation, paging_cfg)

    assert np.array_equal(p1.tau[: cut + 1], p2.tau[: cut + 1], equal_nan=True)
    assert np.array_equal(p1.pages[p1.pages <= cut], p2.pages[p2.pages <= cut])


def test_perturbation_tests_not_skipped(request: pytest.FixtureRequest) -> None:
    expected = (
        (len(CANDIDATE_SCORERS) + len(COMPARATORS) + 1) * len(PERTURB_CUTS) * len(PERTURB_KINDS)
    )
    assert expected == 144
    assert len(ALL_SCORER_IDS) == 16
    assert len(PAGING_GRID) == 24
    collected_scorer = sum(
        1
        for item in request.session.items
        if getattr(item, "originalname", "") == "test_future_perturbation_bit_identity"
    )
    collected_paging = sum(
        1
        for item in request.session.items
        if getattr(item, "originalname", "") == "test_paging_future_perturbation_bit_identity"
    )
    if collected_scorer > 0:
        assert collected_scorer == 144
    if collected_paging > 0:
        assert collected_paging == 75


def test_detect_period_daily_weekly_fallback() -> None:
    # Daily sinusoid at 1h step, probation = 200h (> 2 days, < 2 weeks)
    n_h = 900
    ts_h = np.array([np.datetime64("2024-01-01") + np.timedelta64(i, "h") for i in range(n_h)])
    vals_d = np.sin(2.0 * np.pi * np.arange(n_h) / 24.0)
    lag, hours, detected = detect_period(ts_h, vals_d, 200, 3600.0, [24.0, 168.0], 0.2)
    assert (lag, hours, detected) == (24, 24.0, True)

    # Weekly weekday/weekend pattern with probation >= 2 weeks (600h >= 336h)
    vals_w = np.where((np.arange(n_h) % 168) < 48, 1.0, -1.0)
    lag_w, hours_w, det_w = detect_period(ts_h, vals_w, 600, 3600.0, [24.0, 168.0], 0.2)
    assert (lag_w, hours_w, det_w) == (168, 168.0, True)

    # Probation < 2 days (30h < 48h) -> fallback (24h, False)
    lag_f, hours_f, det_f = detect_period(ts_h, vals_d, 30, 3600.0, [24.0, 168.0], 0.2)
    assert (lag_f, hours_f, det_f) == (24, 24.0, False)


def test_duplicate_timestamps_handled_without_fanout() -> None:
    df = make_series(n=200, step_min=5, seed=2)
    ts = df["timestamp"].to_list()
    # Inject DST-like duplicate timestamps
    ts[120] = ts[119]
    ts[121] = ts[119]
    df_dup = df.with_columns(pl.Series("timestamp", ts))
    cfg = _small_config()
    ctx = build_context("test/dup", df_dup, cfg.nab_v2)
    assert ctx.values.shape[0] == 200
    for sid in ("c1if_k5", "c0_v1port", "b_if", "c4_e2"):
        res = run_stream(make_scorer(sid, cfg), ctx, cfg.nab_v2)
        assert res.scores.shape[0] == 200
