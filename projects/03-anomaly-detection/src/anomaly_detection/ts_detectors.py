"""Causal time-series anomaly detectors for NAB v2 (C1-C4, C0, B-IF, B-SN, RANDOM).

Every detector implements :class:`anomaly_detection.nab_stream.StreamScorer`:
- ``features(ctx)`` is strictly causal (row ``t`` reads only ``<= t``).
- ``fit(f_fit, ctx, segment)`` returns a stateless row-wise :class:`FittedScorer`.
- Exact pure-NumPy block-GEMM left matrix profile (no FFT/MASS, no stumpy/numba).
- Every sklearn estimator runs with ``n_jobs=1`` and deterministic seed 42;
  OneClassSVM and SubPCA cap fit rows at ``<= 5,000`` via seeded subsampling.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Final

import numpy as np
import polars as pl
from numpy.lib.stride_tricks import sliding_window_view
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM

from anomaly_detection.config import AnomalyConfig, NabV2Config
from anomaly_detection.model import _lof_test_scores
from anomaly_detection.nab import build_series_features
from anomaly_detection.nab_stream import FittedScorer, SeriesContext, StreamScorer

CANDIDATE_SCORERS: Final[tuple[str, ...]] = (
    "c1z_k3",
    "c1z_k5",
    "c1if_k3",
    "c1if_k5",
    "c2a_pca_q4",
    "c2b_mp_q4",
    "c2b_mp_q2",
    "c2c_subif_q4",
    "c3_cusum_k05",
    "c3_cusum_k10",
    "c4_e1",
    "c4_e2",
)
COMPARATORS: Final[tuple[str, ...]] = ("c0_v1port", "b_if", "b_sn")

_CONST_STD_EPS: Final[float] = 1e-7
_DAY_NS: Final[int] = 24 * 3600 * 1_000_000_000
_WEEK_NS: Final[int] = 7 * _DAY_NS


def left_matrix_profile(
    x: np.ndarray,
    m: int,
    excl: int,
    history: int,
    block: int = 256,
) -> np.ndarray:
    """Exact causal left matrix profile via block GEMM (z-normalized Euclidean).

    ``out[t] = min_{j in [max(m - 1, t - history), t - excl]} d(T_t, T_j)``
    where ``T_i = x[i - m + 1 : i + 1]``. Rows with no valid past candidate are
    ``NaN``. Per-window mean and standard deviation are computed directly from
    ``sliding_window_view`` (no cumsum, no FFT) for bit-exact R10 causality.
    Constant-window rule matches stumpy: ``0.0`` if both windows have
    ``std < 1e-7``, ``sqrt(m)`` if exactly one does.
    """
    arr = np.asarray(x, dtype=np.float64)
    n = arr.shape[0]
    out = np.full(n, np.nan, dtype=np.float64)
    if m < 1 or n < m:
        return out
    excl_eff = max(1, int(excl))
    hist_eff = max(excl_eff, int(history))

    windows = sliding_window_view(arr, m)  # (n_win, m), row k ends at t = k + m - 1
    n_win = windows.shape[0]
    mu = np.mean(windows, axis=1)
    centered = windows - mu[:, None]
    std = np.sqrt(np.mean(centered * centered, axis=1))
    is_const = std < _CONST_STD_EPS

    z_win = np.zeros_like(windows, dtype=np.float64)
    non_const = ~is_const
    if np.any(non_const):
        z_win[non_const] = centered[non_const] / std[non_const, None]

    sqrt_m = math.sqrt(float(m))
    two_m = 2.0 * float(m)

    for q_start in range(0, n_win, block):
        q_end = min(n_win, q_start + block)
        c_lo = max(0, q_start - hist_eff)
        c_hi = q_end - excl_eff  # exclusive upper bound on candidate window index
        if c_hi <= c_lo:
            continue

        q_z = z_win[q_start:q_end]
        c_z = z_win[c_lo:c_hi]
        dots = q_z @ c_z.T
        d2 = np.maximum(0.0, two_m - 2.0 * dots)
        dists = np.sqrt(d2)

        q_const = is_const[q_start:q_end][:, None]
        c_const = is_const[c_lo:c_hi][None, :]
        both_const = q_const & c_const
        one_const = q_const ^ c_const
        dists = np.where(both_const, 0.0, np.where(one_const, sqrt_m, dists))

        q_idx = np.arange(q_start, q_end)[:, None]
        c_idx = np.arange(c_lo, c_hi)[None, :]
        valid = (c_idx <= q_idx - excl_eff) & (c_idx >= q_idx - hist_eff)
        masked = np.where(valid, dists, np.inf)
        has_any = np.any(valid, axis=1)
        row_min = np.min(masked, axis=1)
        out_slice = out[q_start + m - 1 : q_end + m - 1]
        out_slice[has_any] = row_min[has_any]

    return out


def subseq_len(period_rows: int, divisor: int, bounds: tuple[int, int]) -> int:
    """Compute subsequence length ``clamp(round(period_rows / divisor), bounds)``."""
    lo, hi = bounds
    return int(max(lo, min(hi, round(period_rows / divisor))))


def _timestamp_lag_lookup(
    ts_ns: np.ndarray,
    values: np.ndarray,
    lag_ns: int,
    tol_ns: float,
) -> np.ndarray:
    """Strictly past lookup of ``values(t - lag_ns)`` within ``±tol_ns``."""
    n = ts_ns.shape[0]
    out = np.full(n, np.nan, dtype=np.float64)
    if n < 2:
        return out
    targets = ts_ns - lag_ns
    # Largest index with ts_ns[idx] <= target + tol_ns
    idx = np.searchsorted(ts_ns, targets + tol_ns, side="right") - 1
    row_idx = np.arange(n)
    clipped = np.clip(idx, 0, n - 1)
    valid = (idx >= 0) & (idx < row_idx) & (np.abs(ts_ns[clipped] - targets) <= tol_ns)
    out[valid] = values[clipped[valid]]
    return out


def seasonal_residual(ctx: SeriesContext, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Causal seasonal-profile residual, rolling 7-day MAD scale, and robust z-score.

    - ``r_t = x_t - median{x(t - j * P_time) : j = 1..k, available}``, looked up by
      timestamp within ``±0.5 * step_s`` (latest strictly past reading).
    - When no lag is available, falls back to the strictly past 24 h rolling median
      of ``x`` over ``[t - 24h, t)`` (``t == 0`` stays ``NaN``).
    - ``scale_t = max(1.4826 * MAD(r over [t - 7d, t)), ctx.scale_floor)``.
    - ``z_t = r_t / scale_t``.
    """
    ts_ns = ctx.ts.astype(np.int64)
    values = ctx.values
    n = values.shape[0]
    period_ns = round(ctx.period_hours * 3600.0 * 1e9)
    tol_ns = 0.5 * ctx.step_s * 1e9

    lag_matrix = np.full((k, n), np.nan, dtype=np.float64)
    for j in range(1, k + 1):
        lag_matrix[j - 1] = _timestamp_lag_lookup(ts_ns, values, j * period_ns, tol_ns)

    any_lag = np.any(np.isfinite(lag_matrix), axis=0)
    baseline = np.full(n, np.nan, dtype=np.float64)
    if np.any(any_lag):
        baseline[any_lag] = np.nanmedian(lag_matrix[:, any_lag], axis=0)

    fallback_rows = np.flatnonzero(~any_lag)
    if fallback_rows.size > 0:
        day_lo = np.searchsorted(ts_ns, ts_ns[fallback_rows] - _DAY_NS, side="left")
        for pos, t in enumerate(fallback_rows):
            t_i = int(t)
            if t_i == 0:
                continue
            lo = int(day_lo[pos])
            if lo < t_i:
                baseline[t_i] = float(np.median(values[lo:t_i]))
            else:
                baseline[t_i] = float(values[t_i - 1])

    r = values - baseline

    scale = np.full(n, ctx.scale_floor, dtype=np.float64)
    week_lo = np.searchsorted(ts_ns, ts_ns - _WEEK_NS, side="left")
    for t_i in range(1, n):
        lo = int(week_lo[t_i])
        window = r[lo:t_i]
        fin = window[np.isfinite(window)]
        if fin.size > 0:
            med = float(np.median(fin))
            mad = float(np.median(np.abs(fin - med)))
            scale[t_i] = max(1.4826 * mad, ctx.scale_floor)

    z = r / scale
    return r, scale, z


def ecdf_midrank(reference_sorted: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Row-wise empirical CDF midrank against a sorted reference vector.

    ``u = (#{R < s} + 0.5 * #{R == s}) / |R|`` in ``[0, 1]``, preserving NaNs.
    """
    ref = np.asarray(reference_sorted, dtype=np.float64)
    arr = np.asarray(s, dtype=np.float64)
    if ref.size == 0:
        return np.full(arr.shape, np.nan, dtype=np.float64)
    out = np.full(arr.shape, np.nan, dtype=np.float64)
    fin = np.isfinite(arr)
    if np.any(fin):
        vals = arr[fin]
        n_less = np.searchsorted(ref, vals, side="left")
        n_le = np.searchsorted(ref, vals, side="right")
        out[fin] = 0.5 * (n_less + n_le) / float(ref.size)
    return out


def paa(windows: np.ndarray, segments: int) -> np.ndarray:
    """Piecewise Aggregate Approximation over window rows ``(K, m) -> (K, min(m, segments))``."""
    w = np.asarray(windows, dtype=np.float64)
    if w.ndim != 2:
        raise ValueError(f"paa expects 2D windows, got shape {w.shape}")
    m = w.shape[1]
    if m <= segments:
        return w.copy()
    splits = np.array_split(np.arange(m), segments)
    return np.column_stack([np.mean(w[:, idx], axis=1) for idx in splits])


@dataclass
class _IdentityFitted:
    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray:
        return np.asarray(f[:, 0], dtype=np.float64)


@dataclass
class _IsolationForestFitted:
    model: IsolationForest
    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray:
        return -np.asarray(self.model.decision_function(f), dtype=np.float64)


@dataclass
class _SubPCAFitted:
    mean: float
    std: float
    pca_mean: np.ndarray
    components: np.ndarray  # (n_comp, m)
    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray:
        xc = (f - self.mean) / self.std - self.pca_mean
        if self.components.shape[0] == 0:
            return np.mean(xc * xc, axis=1)
        # Explicit row-wise contractions guarantee bit-identity across batch sizes
        proj = np.sum(xc[:, None, :] * self.components[None, :, :], axis=2)
        recon = np.sum(proj[:, :, None] * self.components[None, :, :], axis=1)
        diff = xc - recon
        return np.asarray(np.mean(diff * diff, axis=1), dtype=np.float64)


@dataclass
class _SubIFFitted:
    mean: float
    std: float
    paa_segments: int
    model: IsolationForest
    reference: np.ndarray

    def _transform(self, f: np.ndarray) -> np.ndarray:
        z = (f - self.mean) / self.std
        p = paa(z, self.paa_segments)
        w_mean = np.mean(z, axis=1, keepdims=True)
        w_std = np.std(z, axis=1, keepdims=True)
        return np.hstack([p, w_mean, w_std])

    def __call__(self, f: np.ndarray) -> np.ndarray:
        return -np.asarray(self.model.decision_function(self._transform(f)), dtype=np.float64)


@dataclass
class _SeasonalNaiveFitted:
    median: float
    scale: float
    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray:
        return np.abs(np.asarray(f[:, 0], dtype=np.float64) - self.median) / self.scale


@dataclass
class _V1EnsembleFitted:
    if_model: IsolationForest
    lof_model: LocalOutlierFactor
    ocsvm_model: OneClassSVM
    if_ref_sorted: np.ndarray
    lof_ref_sorted: np.ndarray
    ocsvm_ref_sorted: np.ndarray
    reference: np.ndarray
    ocsvm_fit_rows: int

    def __call__(self, f: np.ndarray) -> np.ndarray:
        s_if = -np.asarray(self.if_model.decision_function(f), dtype=np.float64)
        s_lof = np.asarray(_lof_test_scores(self.lof_model, f), dtype=np.float64)
        s_svm = -np.asarray(self.ocsvm_model.decision_function(f), dtype=np.float64)
        u_if = ecdf_midrank(self.if_ref_sorted, s_if)
        u_lof = ecdf_midrank(self.lof_ref_sorted, s_lof)
        u_svm = ecdf_midrank(self.ocsvm_ref_sorted, s_svm)
        return np.asarray((u_if + u_lof + u_svm) / 3.0, dtype=np.float64)


@dataclass
class _RankEnsembleFitted:
    members: tuple[tuple[slice, FittedScorer, np.ndarray], ...]
    reference: np.ndarray

    def __call__(self, f: np.ndarray) -> np.ndarray:
        acc = np.zeros(f.shape[0], dtype=np.float64)
        for sl, member, ref_sorted in self.members:
            acc += ecdf_midrank(ref_sorted, member(f[:, sl]))
        return acc / float(len(self.members))


def _sliding_window_features(values: np.ndarray, m: int) -> np.ndarray:
    """Build ``(n, m)`` trailing subsequence matrix with NaN warm-up for ``t < m - 1``."""
    n = values.shape[0]
    out = np.full((n, m), np.nan, dtype=np.float64)
    if n >= m:
        out[m - 1 :] = sliding_window_view(values, m)
    return out


def _v1_rolling_features(ctx: SeriesContext, windows: list[int]) -> np.ndarray:
    """Row-aligned ``nab.build_series_features(df, windows, 'rolling')`` with NaN warm-up."""
    n = ctx.values.shape[0]
    df = pl.DataFrame({"timestamp": ctx.ts, "value": ctx.values})
    built = build_series_features(df, windows, feature_set="rolling")
    cols = [c for c in built.columns if c != "timestamp"]
    out = np.full((n, len(cols)), np.nan, dtype=np.float64)
    if built.height > 0:
        out[n - built.height :] = built.select(cols).to_numpy().astype(np.float64)
    return out


class SeasonalZ:
    """C1-z: seasonal-profile robust ``|z|``."""

    def __init__(self, k: int) -> None:
        self.k = int(k)
        self.id = f"c1z_k{self.k}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        _, _, z = seasonal_residual(ctx, self.k)
        return np.abs(z)[:, None]

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        return _IdentityFitted(reference=np.asarray(f_fit[:, 0], dtype=np.float64).copy())


class SeasonalIF:
    """C1-IF: IsolationForest on 7 time-windowed seasonal residual features."""

    def __init__(self, k: int, config: AnomalyConfig) -> None:
        self.k = int(k)
        self.config = config
        self.id = f"c1if_k{self.k}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        _, _, z = seasonal_residual(ctx, self.k)
        ts_ns = ctx.ts.astype(np.int64)
        # Tie-break duplicate timestamps by stream order (+1 ns per duplicate) so Polars
        # rolling_*_by(..., closed="right") never looks ahead across identical timestamps (B1).
        dup_rank = np.arange(ts_ns.shape[0], dtype=np.int64) - np.searchsorted(
            ts_ns, ts_ns, side="left"
        )
        key_ts = (ts_ns + dup_rank).astype("datetime64[ns]")
        df = pl.DataFrame({"key_ts": key_ts, "z": z}).with_columns(
            pl.col("z").fill_nan(None).alias("z_clean")
        )
        exprs = [pl.col("z")]
        for w in ("1h", "6h", "24h"):
            exprs.append(
                pl.col("z_clean")
                .rolling_mean_by("key_ts", window_size=w, closed="right")
                .alias(f"mean_{w}")
            )
        for w in ("1h", "6h", "24h"):
            exprs.append(
                pl.col("z_clean")
                .rolling_std_by("key_ts", window_size=w, closed="right", ddof=0)
                .alias(f"std_{w}")
            )
        mat = df.select(exprs).to_numpy().astype(np.float64)
        # Keep rows where z itself is NaN as NaN
        mat[~np.isfinite(z), :] = np.nan
        return mat

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        model = IsolationForest(
            n_estimators=self.config.nab_v2.if_n_estimators,
            random_state=self.config.seed,
            n_jobs=1,
        )
        model.fit(f_fit)
        ref = -np.asarray(model.decision_function(f_fit), dtype=np.float64)
        return _IsolationForestFitted(model=model, reference=ref)


class SubPCA:
    """C2a: Subsequence PCA reconstruction MSE."""

    def __init__(self, div: int, config: AnomalyConfig) -> None:
        self.div = int(div)
        self.config = config
        self.id = f"c2a_pca_q{self.div}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        m = subseq_len(ctx.period_rows, self.div, self.config.nab_v2.subseq_len_bounds)
        return _sliding_window_features(ctx.values, m)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = ctx
        cfg: NabV2Config = self.config.nab_v2
        mean = float(np.mean(f_fit))
        std = float(np.std(f_fit))
        if std < 1e-12:
            std = 1.0
        x_all = (f_fit - mean) / std
        max_rows = cfg.ocsvm_max_fit_rows
        if x_all.shape[0] > max_rows:
            rng = np.random.default_rng((self.config.seed, segment))
            idx = np.sort(rng.choice(x_all.shape[0], size=max_rows, replace=False))
            x_sub = x_all[idx]
        else:
            x_sub = x_all

        m = x_sub.shape[1]
        max_comp = min(cfg.pca_max_components, m, x_sub.shape[0])
        if float(np.var(x_sub)) < 1e-18 or max_comp < 1:
            pca_mean = np.mean(x_sub, axis=0)
            components = np.zeros((0, m), dtype=np.float64)
        else:
            pca = PCA(svd_solver="full")
            pca.fit(x_sub)
            cumvar = np.cumsum(pca.explained_variance_ratio_)
            hits = np.flatnonzero(cumvar >= cfg.pca_variance)
            n_comp = int(hits[0]) + 1 if hits.size > 0 else max_comp
            n_comp = max(1, min(n_comp, max_comp))
            pca_mean = np.asarray(pca.mean_, dtype=np.float64)
            components = np.asarray(pca.components_[:n_comp], dtype=np.float64)

        fitted = _SubPCAFitted(
            mean=mean,
            std=std,
            pca_mean=pca_mean,
            components=components,
            reference=np.empty(0, dtype=np.float64),
        )
        fitted.reference = fitted(f_fit)
        return fitted


class LeftMPDiscord:
    """C2b: Causal left matrix-profile discord score."""

    def __init__(self, div: int, config: AnomalyConfig) -> None:
        self.div = int(div)
        self.config = config
        self.id = f"c2b_mp_q{self.div}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        cfg = self.config.nab_v2
        m = subseq_len(ctx.period_rows, self.div, cfg.subseq_len_bounds)
        excl = math.ceil(m / 4)
        return left_matrix_profile(ctx.values, m, excl, cfg.mp_history_rows)[:, None]

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        return _IdentityFitted(reference=np.asarray(f_fit[:, 0], dtype=np.float64).copy())


class SubIF:
    """C2c: Subsequence IsolationForest on PAA(16) + window mean + std."""

    def __init__(self, div: int, config: AnomalyConfig) -> None:
        self.div = int(div)
        self.config = config
        self.id = f"c2c_subif_q{self.div}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        m = subseq_len(ctx.period_rows, self.div, self.config.nab_v2.subseq_len_bounds)
        return _sliding_window_features(ctx.values, m)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        cfg = self.config.nab_v2
        mean = float(np.mean(f_fit))
        std = float(np.std(f_fit))
        if std < 1e-12:
            std = 1.0
        z = (f_fit - mean) / std
        x_feat = np.hstack(
            [
                paa(z, cfg.paa_segments),
                np.mean(z, axis=1, keepdims=True),
                np.std(z, axis=1, keepdims=True),
            ]
        )
        model = IsolationForest(
            n_estimators=cfg.if_n_estimators,
            random_state=self.config.seed,
            n_jobs=1,
        )
        model.fit(x_feat)
        ref = -np.asarray(model.decision_function(x_feat), dtype=np.float64)
        return _SubIFFitted(
            mean=mean,
            std=std,
            paa_segments=cfg.paa_segments,
            model=model,
            reference=ref,
        )


class CusumLevelShift:
    """C3: Two-sided CUSUM on clipped C1(k=5) seasonal z-score."""

    def __init__(self, kappa: float, config: AnomalyConfig) -> None:
        self.kappa = float(kappa)
        self.config = config
        tag = f"{round(self.kappa * 10):02d}"
        self.id = f"c3_cusum_k{tag}"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        _, _, z = seasonal_residual(ctx, k=5)
        clip = float(self.config.nab_v2.cusum_clip)
        zc = np.clip(z, -clip, clip)
        n = zc.shape[0]
        out = np.full(n, np.nan, dtype=np.float64)
        s_pos = 0.0
        s_neg = 0.0
        for t in range(n):
            val = zc[t]
            if not np.isfinite(val):
                continue
            s_pos = max(0.0, s_pos + float(val) - self.kappa)
            s_neg = max(0.0, s_neg - float(val) - self.kappa)
            out[t] = max(s_pos, s_neg)
        return out[:, None]

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        return _IdentityFitted(reference=np.asarray(f_fit[:, 0], dtype=np.float64).copy())


class V1IsolationForest:
    """B-IF (and ``if_v1roll`` alias): v1 IsolationForest on rolling features."""

    def __init__(self, config: AnomalyConfig, *, scorer_id: str = "b_if") -> None:
        self.config = config
        self.id = scorer_id

    def features(self, ctx: SeriesContext) -> np.ndarray:
        return _v1_rolling_features(ctx, self.config.windows)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        model = IsolationForest(
            n_estimators=self.config.n_estimators,
            contamination=self.config.contamination,
            random_state=self.config.seed,
            n_jobs=1,
        )
        model.fit(f_fit)
        ref = -np.asarray(model.decision_function(f_fit), dtype=np.float64)
        return _IsolationForestFitted(model=model, reference=ref)


class V1EnsemblePort:
    """C0: causal port of v1 IF + LOF + OCSVM ensemble with ECDF midrank fusion.

    Fit-window LOF reference scores use sklearn's leave-self-out
    ``-lof_model.negative_outlier_factor_`` (B2), while out-of-sample segment
    rows use :func:`_lof_test_scores`. Note: probation in-sample scores
    (``fitted(f_prob)``) still pass through ``_lof_test_scores`` and feed only
    the P1 reference of the diagnostic C0+P arm, never any gated metric.
    """

    def __init__(self, config: AnomalyConfig) -> None:
        self.config = config
        self.id = "c0_v1port"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        return _v1_rolling_features(ctx, self.config.windows)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = ctx
        n_rows = f_fit.shape[0]
        if_model = IsolationForest(
            n_estimators=self.config.n_estimators,
            contamination=self.config.contamination,
            random_state=self.config.seed,
            n_jobs=1,
        )
        if_model.fit(f_fit)

        n_neighbors = max(1, min(self.config.lof_neighbors, n_rows - 1))
        lof_model = LocalOutlierFactor(
            n_neighbors=n_neighbors,
            contamination=self.config.contamination,
            novelty=False,
            n_jobs=1,
        )
        lof_model.fit_predict(f_fit)

        max_svm = self.config.nab_v2.ocsvm_max_fit_rows
        if n_rows > max_svm:
            rng = np.random.default_rng((self.config.seed, segment))
            idx = np.sort(rng.choice(n_rows, size=max_svm, replace=False))
            f_svm = f_fit[idx]
        else:
            f_svm = f_fit
        ocsvm_model = OneClassSVM(
            nu=self.config.ocsvm_nu or self.config.contamination,
            kernel="rbf",
            gamma="scale",
        )
        ocsvm_model.fit(f_svm)

        ref_if = -np.asarray(if_model.decision_function(f_fit), dtype=np.float64)
        ref_lof = -np.asarray(lof_model.negative_outlier_factor_, dtype=np.float64)
        ref_svm = -np.asarray(ocsvm_model.decision_function(f_fit), dtype=np.float64)

        if_sorted = np.sort(ref_if)
        lof_sorted = np.sort(ref_lof)
        svm_sorted = np.sort(ref_svm)

        fused_ref = (
            ecdf_midrank(if_sorted, ref_if)
            + ecdf_midrank(lof_sorted, ref_lof)
            + ecdf_midrank(svm_sorted, ref_svm)
        ) / 3.0
        return _V1EnsembleFitted(
            if_model=if_model,
            lof_model=lof_model,
            ocsvm_model=ocsvm_model,
            if_ref_sorted=if_sorted,
            lof_ref_sorted=lof_sorted,
            ocsvm_ref_sorted=svm_sorted,
            reference=fused_ref,
            ocsvm_fit_rows=int(f_svm.shape[0]),
        )


class SeasonalNaive24h:
    """B-SN: 24-hour timestamp-lag residual standardized by fit-window median/MAD."""

    def __init__(self) -> None:
        self.id = "b_sn"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        ts_ns = ctx.ts.astype(np.int64)
        tol_ns = 0.5 * ctx.step_s * 1e9
        lagged = _timestamp_lag_lookup(ts_ns, ctx.values, _DAY_NS, tol_ns)
        return np.asarray((ctx.values - lagged)[:, None], dtype=np.float64)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = segment
        vals = np.asarray(f_fit[:, 0], dtype=np.float64)
        med = float(np.median(vals))
        mad = float(1.4826 * np.median(np.abs(vals - med)))
        scale = max(mad, ctx.scale_floor)
        ref = np.abs(vals - med) / scale
        return _SeasonalNaiveFitted(median=med, scale=scale, reference=ref)


class RankEnsembleV2:
    """C4: causal ECDF midrank ensemble over heterogeneous base scorers."""

    def __init__(self, scorer_id: str, members: tuple[StreamScorer, ...]) -> None:
        self.id = scorer_id
        self.members = members
        self._slices: tuple[slice, ...] = ()

    def features(self, ctx: SeriesContext) -> np.ndarray:
        blocks: list[np.ndarray] = []
        slices: list[slice] = []
        col = 0
        for member in self.members:
            mat = np.asarray(member.features(ctx), dtype=np.float64)
            if mat.ndim == 1:
                mat = mat[:, None]
            width = mat.shape[1]
            blocks.append(mat)
            slices.append(slice(col, col + width))
            col += width
        self._slices = tuple(slices)
        return np.hstack(blocks)

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        if len(self._slices) != len(self.members):
            raise RuntimeError("RankEnsembleV2.features() must be called before fit()")
        fitted_members: list[tuple[slice, FittedScorer, np.ndarray]] = []
        ref_acc = np.zeros(f_fit.shape[0], dtype=np.float64)
        for sl, member in zip(self._slices, self.members, strict=True):
            fm = member.fit(f_fit[:, sl], ctx, segment)
            ref_sorted = np.sort(np.asarray(fm.reference, dtype=np.float64))
            ref_acc += ecdf_midrank(ref_sorted, fm.reference)
            fitted_members.append((sl, fm, ref_sorted))
        return _RankEnsembleFitted(
            members=tuple(fitted_members),
            reference=ref_acc / float(len(self.members)),
        )


class RandomScorer:
    """No-skill i.i.d. U(0, 1) scorer for G6."""

    def __init__(self, seed: int) -> None:
        self.seed = int(seed)
        self.id = "random"

    def features(self, ctx: SeriesContext) -> np.ndarray:
        rng = np.random.default_rng(self.seed)
        return rng.random((ctx.values.shape[0], 1))

    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer:
        _ = (ctx, segment)
        return _IdentityFitted(reference=np.asarray(f_fit[:, 0], dtype=np.float64).copy())


def make_scorer(scorer_id: str, config: AnomalyConfig) -> StreamScorer:
    """Factory mapping canonical NAB v2 scorer ids to :class:`StreamScorer` instances."""
    factories: dict[str, Callable[[], StreamScorer]] = {
        "c1z_k3": lambda: SeasonalZ(k=3),
        "c1z_k5": lambda: SeasonalZ(k=5),
        "c1if_k3": lambda: SeasonalIF(k=3, config=config),
        "c1if_k5": lambda: SeasonalIF(k=5, config=config),
        "c2a_pca_q4": lambda: SubPCA(div=4, config=config),
        "c2b_mp_q4": lambda: LeftMPDiscord(div=4, config=config),
        "c2b_mp_q2": lambda: LeftMPDiscord(div=2, config=config),
        "c2c_subif_q4": lambda: SubIF(div=4, config=config),
        "c3_cusum_k05": lambda: CusumLevelShift(kappa=0.5, config=config),
        "c3_cusum_k10": lambda: CusumLevelShift(kappa=1.0, config=config),
        "c4_e1": lambda: RankEnsembleV2(
            "c4_e1",
            (
                SeasonalIF(k=5, config=config),
                LeftMPDiscord(div=4, config=config),
                CusumLevelShift(kappa=0.5, config=config),
            ),
        ),
        "c4_e2": lambda: RankEnsembleV2(
            "c4_e2",
            (
                SeasonalIF(k=5, config=config),
                LeftMPDiscord(div=4, config=config),
                CusumLevelShift(kappa=0.5, config=config),
                SubPCA(div=4, config=config),
                V1IsolationForest(config=config, scorer_id="if_v1roll"),
            ),
        ),
        "c0_v1port": lambda: V1EnsemblePort(config=config),
        "b_if": lambda: V1IsolationForest(config=config, scorer_id="b_if"),
        "if_v1roll": lambda: V1IsolationForest(config=config, scorer_id="if_v1roll"),
        "b_sn": lambda: SeasonalNaive24h(),
        "random": lambda: RandomScorer(seed=config.seed),
    }
    factory = factories.get(scorer_id)
    if factory is None:
        raise ValueError(f"unknown scorer_id: {scorer_id!r}")
    return factory()
