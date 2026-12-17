"""Offline unit tests for NAB v2 causal time-series detectors."""

import inspect
import math
from datetime import datetime, timedelta

import numpy as np
import polars as pl
import pytest
from anomaly_detection import ts_detectors
from anomaly_detection.config import AnomalyConfig, NabV2Config
from anomaly_detection.nab_stream import build_context, run_stream
from anomaly_detection.ts_detectors import (
    CANDIDATE_SCORERS,
    COMPARATORS,
    CusumLevelShift,
    RankEnsembleV2,
    SubPCA,
    V1EnsemblePort,
    ecdf_midrank,
    left_matrix_profile,
    make_scorer,
    seasonal_residual,
)


def _bruteforce_left_mp(x: np.ndarray, m: int, excl: int, history: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    for t in range(m - 1, n):
        lo = max(m - 1, t - history)
        hi = t - excl
        if hi < lo:
            continue
        q = x[t - m + 1 : t + 1]
        q_std = float(np.std(q))
        best = np.inf
        for j in range(lo, hi + 1):
            c = x[j - m + 1 : j + 1]
            c_std = float(np.std(c))
            if q_std < 1e-7 and c_std < 1e-7:
                d = 0.0
            elif q_std < 1e-7 or c_std < 1e-7:
                d = math.sqrt(m)
            else:
                qz = (q - np.mean(q)) / q_std
                cz = (c - np.mean(c)) / c_std
                d = float(np.linalg.norm(qz - cz))
            if d < best:
                best = d
        out[t] = best
    return out


def _make_df(values: np.ndarray, step_min: int = 5, irregular: bool = False) -> pl.DataFrame:
    start = datetime(2024, 1, 1, 0, 0, 0)
    if not irregular:
        ts = [start + timedelta(minutes=step_min * i) for i in range(len(values))]
    else:
        rng = np.random.default_rng(7)
        ts = [start]
        for i in range(1, len(values)):
            jitter = int(rng.integers(-1, 2))
            ts.append(start + timedelta(minutes=step_min * i + jitter))
    return pl.DataFrame({"timestamp": ts, "value": values.astype(np.float64)})


@pytest.mark.parametrize("history", [10_000, 50])
def test_left_mp_equals_bruteforce(history: int) -> None:
    rng = np.random.default_rng(42)
    x = np.sin(np.linspace(0, 20, 300)) + rng.normal(0.0, 0.2, size=300)
    got = left_matrix_profile(x, m=16, excl=4, history=history, block=32)
    expected = _bruteforce_left_mp(x, m=16, excl=4, history=history)
    assert np.allclose(got, expected, rtol=0.0, atol=1e-8, equal_nan=True)


def test_left_mp_constant_rule() -> None:
    m = 10
    x = np.concatenate([np.full(40, 5.0), np.sin(np.linspace(0, 6, 40)), np.full(40, 5.0)])
    mp = left_matrix_profile(x, m=m, excl=3, history=100)
    # Both constant at t=25 -> distance 0
    assert mp[25] == pytest.approx(0.0, abs=1e-12)
    # First non-constant window comparing only against constant past -> sqrt(m)
    assert mp[40] == pytest.approx(math.sqrt(m), abs=1e-12)
    assert np.all(np.isfinite(mp[m - 1 + 3 :]))


def test_left_mp_no_fft() -> None:
    src = inspect.getsource(ts_detectors)
    assert "np.fft" not in src
    assert "scipy.fft" not in src


def test_seasonal_residual_zero_on_periodic() -> None:
    # Exact hourly 24h periodic series, 10 days = 240 rows
    n = 240
    t_h = np.arange(n, dtype=np.float64)
    vals = 20.0 + 5.0 * np.sin(2.0 * np.pi * t_h / 24.0)
    df = _make_df(vals, step_min=60)
    cfg = NabV2Config(probation_percent=0.30, probation_cap_rows=750)
    ctx = build_context("test/periodic", df, cfg)
    r, _, _ = seasonal_residual(ctx, k=3)
    assert np.all(np.abs(r[72:]) < 1e-9)

    # Irregular timestamps within +-0.5 step still match via timestamp lookup
    df_irr = _make_df(vals, step_min=60, irregular=True)
    ctx_irr = build_context("test/periodic_irr", df_irr, cfg)
    r_irr, _, _ = seasonal_residual(ctx_irr, k=3)
    assert np.all(np.abs(r_irr[72:]) < 1e-9)


def test_scale_floor_on_constant_series() -> None:
    vals = np.full(300, 7.0)
    df = _make_df(vals, step_min=60)
    ctx = build_context("test/const", df, NabV2Config())
    r, scale, z = seasonal_residual(ctx, k=3)
    assert ctx.scale_floor > 0.0
    assert np.allclose(scale, ctx.scale_floor)
    assert np.all(np.isfinite(z[1:]))
    assert np.allclose(r[1:], 0.0)


def test_cusum_grows_on_level_shift_and_decays() -> None:
    n = 400
    rng = np.random.default_rng(1)
    vals = 10.0 + rng.normal(0.0, 0.2, size=n)
    vals[250:] += 5.0  # persistent level shift
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig()
    ctx = build_context("test/shift", df, cfg.nab_v2)

    s05 = CusumLevelShift(0.5, cfg).features(ctx)[:, 0]
    s10 = CusumLevelShift(1.0, cfg).features(ctx)[:, 0]

    # Monotonically rises for >= 3 readings at shift onset
    assert s05[251] > s05[250]
    assert s05[252] > s05[251]
    assert s05[253] > s05[252]

    # Larger slack kappa=1.0 is <= kappa=0.5 pointwise
    fin = np.isfinite(s05) & np.isfinite(s10)
    assert np.all(s10[fin] <= s05[fin] + 1e-12)


def test_subpca_flags_shape_anomaly() -> None:
    n = 600
    t = np.arange(n, dtype=np.float64)
    vals = np.sin(2.0 * np.pi * t / 24.0)
    # Inject a sharp square-tooth shape anomaly well after probation
    vals[450:456] = np.array([2.5, -2.5, 2.5, -2.5, 2.5, -2.5])
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig()
    ctx = build_context("test/shape", df, cfg.nab_v2)
    res = run_stream(SubPCA(div=4, config=cfg), ctx, cfg.nab_v2)
    normal_med = float(np.nanmedian(res.scores[ctx.probation : 440]))
    anom_peak = float(np.nanmax(res.scores[450:465]))
    assert anom_peak > normal_med * 10.0


def test_ecdf_midrank() -> None:
    ref = np.array([1.0, 2.0, 2.0, 4.0])
    got = ecdf_midrank(ref, np.array([0.5, 1.0, 2.0, 3.0, 4.0, 5.0]))
    expected = np.array([0.0, 0.125, 0.5, 0.75, 0.875, 1.0])
    assert np.allclose(got, expected)
    assert np.all(np.diff(got) >= 0.0)
    assert np.all((got >= 0.0) & (got <= 1.0))


def test_ensemble_is_mean_of_member_ecdf() -> None:
    n = 400
    rng = np.random.default_rng(11)
    vals = np.sin(2.0 * np.pi * np.arange(n) / 24.0) + rng.normal(0.0, 0.2, size=n)
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig(n_estimators=20, nab_v2=NabV2Config(if_n_estimators=20))
    ctx = build_context("test/ens", df, cfg.nab_v2)

    ens = make_scorer("c4_e1", cfg)
    assert isinstance(ens, RankEnsembleV2)
    f_all = ens.features(ctx)
    f_fit = f_all[: ctx.probation]
    f_fit = f_fit[np.all(np.isfinite(f_fit), axis=1)]
    fitted_ens = ens.fit(f_fit, ctx, 0)

    f_test = f_all[ctx.probation :]
    f_test = f_test[np.all(np.isfinite(f_test), axis=1)]
    got = fitted_ens(f_test)

    member_u = []
    for sl, m in zip(ens._slices, ens.members, strict=True):
        fm = m.fit(f_fit[:, sl], ctx, 0)
        member_u.append(ecdf_midrank(np.sort(fm.reference), fm(f_test[:, sl])))
    expected = np.mean(member_u, axis=0)
    assert np.allclose(got, expected, rtol=0.0, atol=1e-12)


def test_rowwise_scoring() -> None:
    n = 350
    rng = np.random.default_rng(3)
    vals = np.sin(2.0 * np.pi * np.arange(n) / 24.0) + rng.normal(0.0, 0.3, size=n)
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig(n_estimators=15, nab_v2=NabV2Config(if_n_estimators=15))
    ctx = build_context("test/rowwise", df, cfg.nab_v2)

    for sid in (*CANDIDATE_SCORERS, *COMPARATORS, "random"):
        scorer = make_scorer(sid, cfg)
        f_all = scorer.features(ctx)
        f_fit = f_all[: ctx.probation]
        f_fit = f_fit[np.all(np.isfinite(f_fit), axis=1)]
        if f_fit.shape[0] < 2:
            continue
        fitted = scorer.fit(f_fit, ctx, 0)
        f_test = f_all[ctx.probation : ctx.probation + 20]
        f_test = f_test[np.all(np.isfinite(f_test), axis=1)]
        batch = fitted(f_test)
        for i in range(f_test.shape[0]):
            single = fitted(f_test[i : i + 1])[0]
            assert batch[i] == single, f"{sid} row {i}: {batch[i]} != {single}"


def test_ocsvm_subsample_cap_and_determinism() -> None:
    rng = np.random.default_rng(5)
    f_big = rng.normal(0.0, 1.0, size=(6000, 5))
    df = _make_df(rng.normal(0.0, 1.0, size=200), step_min=60)
    cfg = AnomalyConfig(n_estimators=10, nab_v2=NabV2Config(ocsvm_max_fit_rows=500))
    ctx = build_context("test/svm", df, cfg.nab_v2)

    port = V1EnsemblePort(cfg)
    f1 = port.fit(f_big, ctx, segment=2)
    f2 = port.fit(f_big, ctx, segment=2)
    assert getattr(f1, "ocsvm_fit_rows", 0) == 500
    assert getattr(f1, "ocsvm_fit_rows", 0) <= 5000
    probe = rng.normal(0.0, 1.0, size=(30, 5))
    assert np.array_equal(f1(probe), f2(probe))


def test_all_scorers_finite_on_constant_series() -> None:
    vals = np.full(600, 42.0)
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig(n_estimators=15, nab_v2=NabV2Config(if_n_estimators=15))
    ctx = build_context("test/const_all", df, cfg.nab_v2)

    for sid in (*CANDIDATE_SCORERS, *COMPARATORS, "random"):
        res = run_stream(make_scorer(sid, cfg), ctx, cfg.nab_v2)
        post = res.scores[ctx.probation :]
        assert not np.any(np.isinf(post)), f"{sid} produced inf on constant series"
        assert np.all(np.isfinite(post)), f"{sid} produced NaN after probation on constant series"


def test_v1port_ranks_not_batch_relative() -> None:
    rng = np.random.default_rng(19)
    vals = rng.normal(0.0, 1.0, size=300)
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig(n_estimators=20)
    ctx = build_context("test/rc8", df, cfg.nab_v2)
    port = V1EnsemblePort(cfg)
    f_all = port.features(ctx)
    f_fit = f_all[:150]
    f_fit = f_fit[np.all(np.isfinite(f_fit), axis=1)]
    fitted = port.fit(f_fit, ctx, 0)

    f_block = f_all[150:250]
    f_block = f_block[np.all(np.isfinite(f_block), axis=1)]
    f_ext = np.vstack([f_block, rng.normal(50.0, 20.0, size=(500, f_block.shape[1]))])
    s_short = fitted(f_block)
    s_long = fitted(f_ext)[: f_block.shape[0]]
    assert np.array_equal(s_short, s_long)


def test_v1port_lof_reference_is_leave_self_out() -> None:
    rng = np.random.default_rng(23)
    vals = rng.normal(0.0, 1.0, size=300)
    df = _make_df(vals, step_min=60)
    cfg = AnomalyConfig(n_estimators=15)
    ctx = build_context("test/b2_lof", df, cfg.nab_v2)
    port = V1EnsemblePort(cfg)
    f_all = port.features(ctx)
    f_fit = f_all[:200]
    f_fit = f_fit[np.all(np.isfinite(f_fit), axis=1)]
    fitted = port.fit(f_fit, ctx, 0)
    expected = np.sort(-np.asarray(fitted.lof_model.negative_outlier_factor_, dtype=np.float64))  # type: ignore[attr-defined]
    assert np.array_equal(fitted.lof_ref_sorted, expected)  # type: ignore[attr-defined]
