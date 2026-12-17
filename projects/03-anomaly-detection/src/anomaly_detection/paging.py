"""Causal streaming paging layer for NAB v2 (P1-P4) and causal v1-port paging."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

import numpy as np


@dataclass(frozen=True)
class PagingConfig:
    """Configuration for one causal paging operating point (P1-P4)."""

    budget: float
    persistence: tuple[int, int]
    severity_q: float | None
    cooldown_hours: float
    window_days: float = 14.0
    trim_frac: float = 0.005
    update_hours: float = 1.0

    @property
    def id(self) -> str:
        k, n = self.persistence
        sev = f"{self.severity_q:g}" if self.severity_q is not None else "off"
        return f"b{self.budget:g}|p{k}of{n}|s{sev}|c{self.cooldown_hours:g}"


PAGING_GRID: Final[tuple[PagingConfig, ...]] = tuple(
    PagingConfig(
        budget=b,
        persistence=p,
        severity_q=s,
        cooldown_hours=c,
    )
    for b in (0.01, 0.02)
    for p in ((1, 1), (2, 3))
    for s in (None, 0.995)
    for c in (12.0, 24.0, 48.0)
)


@dataclass(frozen=True)
class PageResult:
    """Causal paging outputs for one series."""

    pages: np.ndarray  # int64 row indices (>= probation), strictly increasing
    tau: np.ndarray  # (n,) threshold in force per row (NaN in probation)
    sigma: np.ndarray | None
    n_above: int
    n_episodes: int
    n_suppressed_cooldown: int
    n_suppressed_severity: int


def compute_rolling_thresholds(
    ts: np.ndarray,
    scores: np.ndarray,
    probation: int,
    *,
    budget: float,
    severity_q: float | None,
    window_days: float = 14.0,
    trim_frac: float = 0.005,
    update_hours: float = 1.0,
) -> tuple[np.ndarray, np.ndarray | None]:
    """Compute strictly past-only piecewise-constant ``(tau, sigma)`` schedules."""
    ts_ns = ts.astype("datetime64[ns]").astype(np.int64)
    sc = np.asarray(scores, dtype=np.float64)
    n = sc.shape[0]
    tau = np.full(n, np.nan, dtype=np.float64)
    sigma = np.full(n, np.nan, dtype=np.float64) if severity_q is not None else None
    if probation >= n:
        return tau, sigma

    step_ns = float(np.median(np.diff(ts_ns))) if n > 1 else 300e9
    update_ns = max(round(update_hours * 3600.0 * 1e9), round(max(step_ns, 1.0)))
    window_ns = round(window_days * 24.0 * 3600.0 * 1e9)
    min_ref = max(24, round((24.0 * 3600.0 * 1e9) / max(step_ns, 1.0)))

    t_prob = int(ts_ns[probation])
    last_slot = -1
    cur_tau = np.nan
    cur_sigma = np.nan

    for t in range(probation, n):
        slot = int((int(ts_ns[t]) - t_prob) // update_ns)
        if slot != last_slot:
            last_slot = slot
            u = t_prob + slot * update_ns
            hi = int(np.searchsorted(ts_ns, u, side="left"))
            lo = int(np.searchsorted(ts_ns, u - window_ns, side="left"))
            ref = sc[lo:hi]
            ref = ref[np.isfinite(ref)]
            if ref.size < min_ref and lo > 0:
                ref = sc[:hi]
                ref = ref[np.isfinite(ref)]
            if ref.size == 0:
                cur_tau = np.nan
                cur_sigma = np.nan
            else:
                ref_sorted = np.sort(ref)
                n_trim = math.ceil(trim_frac * ref_sorted.size)
                keep = max(1, ref_sorted.size - n_trim)
                cur_tau = float(np.quantile(ref_sorted[:keep], 1.0 - budget))
                if severity_q is not None:
                    cur_sigma = float(np.quantile(ref_sorted, severity_q))
        tau[t] = cur_tau
        if sigma is not None:
            sigma[t] = cur_sigma

    return tau, sigma


def _apply_persistence(
    above: np.ndarray, probation: int, persistence: tuple[int, int]
) -> np.ndarray:
    k_req, win_n = persistence
    n = above.shape[0]
    cand = np.zeros(n, dtype=bool)
    if k_req <= 1 and win_n <= 1:
        cand[probation:] = above[probation:]
        return cand
    for t in range(probation, n):
        if above[t] and int(above[max(probation, t - win_n + 1) : t + 1].sum()) >= k_req:
            cand[t] = True
    return cand


def _emit_episodes(
    ts_ns: np.ndarray,
    sc: np.ndarray,
    cand: np.ndarray,
    sigma: np.ndarray | None,
    probation: int,
    cooldown_ns: int,
) -> tuple[np.ndarray, int, int, int]:
    pages: list[int] = []
    n_episodes = 0
    n_suppressed_cooldown = 0
    n_suppressed_severity = 0
    in_episode = False
    ep_qualified = False
    ep_peak = -np.inf
    last_emitted_ns: int | None = None

    for t in range(probation, sc.shape[0]):
        if cand[t]:
            val = float(sc[t])
            if not in_episode:
                in_episode = True
                n_episodes += 1
                ep_qualified = False
                ep_peak = val
            elif val > ep_peak:
                ep_peak = val
            if not ep_qualified:
                qualifies = sigma is None or (np.isfinite(sigma[t]) and ep_peak > float(sigma[t]))
                if qualifies:
                    ep_qualified = True
                    cur_ts = int(ts_ns[t])
                    if last_emitted_ns is None or (cur_ts - last_emitted_ns) >= cooldown_ns:
                        pages.append(t)
                        last_emitted_ns = cur_ts
                    else:
                        n_suppressed_cooldown += 1
        elif in_episode:
            if not ep_qualified:
                n_suppressed_severity += 1
            in_episode = False

    if in_episode and not ep_qualified:
        n_suppressed_severity += 1
    return (
        np.asarray(pages, dtype=np.int64),
        n_episodes,
        n_suppressed_cooldown,
        n_suppressed_severity,
    )


def page_stream(
    ts: np.ndarray,
    scores: np.ndarray,
    probation: int,
    cfg: PagingConfig,
    *,
    precomputed: tuple[np.ndarray, np.ndarray | None] | None = None,
) -> PageResult:
    """Apply causal P1-P4 paging in a single forward pass."""
    ts_ns = ts.astype("datetime64[ns]").astype(np.int64)
    sc = np.asarray(scores, dtype=np.float64)
    n = sc.shape[0]
    if precomputed is not None:
        tau, sigma = precomputed
    else:
        tau, sigma = compute_rolling_thresholds(
            ts,
            sc,
            probation,
            budget=cfg.budget,
            severity_q=cfg.severity_q,
            window_days=cfg.window_days,
            trim_frac=cfg.trim_frac,
            update_hours=cfg.update_hours,
        )

    above = np.zeros(n, dtype=bool)
    if probation < n:
        scored_sc = sc[probation:]
        scored_tau = tau[probation:]
        above[probation:] = (
            np.isfinite(scored_sc) & np.isfinite(scored_tau) & (scored_sc > scored_tau)
        )
    cand = _apply_persistence(above, probation, cfg.persistence)
    cooldown_ns = round(cfg.cooldown_hours * 3600.0 * 1e9)
    pages, n_episodes, n_sup_cd, n_sup_sev = _emit_episodes(
        ts_ns, sc, cand, sigma, probation, cooldown_ns
    )
    return PageResult(
        pages=pages,
        tau=tau,
        sigma=sigma,
        n_above=int(above.sum()),
        n_episodes=n_episodes,
        n_suppressed_cooldown=n_sup_cd,
        n_suppressed_severity=n_sup_sev,
    )


def page_v1_port(
    ts: np.ndarray,
    scores: np.ndarray,
    probation: int,
    segment_refs: Sequence[tuple[int, int, np.ndarray]],
    budget: float = 0.02,
    cooldown_hours: float = 24.0,
) -> PageResult:
    """Causal v1-port paging: segment-fit quantile, first-row episode firing, 24h cooldown."""
    ts_ns = ts.astype("datetime64[ns]").astype(np.int64)
    sc = np.asarray(scores, dtype=np.float64)
    n = sc.shape[0]
    tau = np.full(n, np.nan, dtype=np.float64)

    for seg_start, seg_end, ref in segment_refs:
        fin = np.asarray(ref, dtype=np.float64)
        fin = fin[np.isfinite(fin)]
        if fin.size > 0:
            tau[seg_start:seg_end] = float(np.quantile(fin, 1.0 - budget))

    above = np.zeros(n, dtype=bool)
    if probation < n:
        scored_sc = sc[probation:]
        scored_tau = tau[probation:]
        above[probation:] = (
            np.isfinite(scored_sc) & np.isfinite(scored_tau) & (scored_sc > scored_tau)
        )
    cooldown_ns = round(cooldown_hours * 3600.0 * 1e9)
    pages, n_episodes, n_sup_cd, _ = _emit_episodes(ts_ns, sc, above, None, probation, cooldown_ns)
    return PageResult(
        pages=pages,
        tau=tau,
        sigma=None,
        n_above=int(above.sum()),
        n_episodes=n_episodes,
        n_suppressed_cooldown=n_sup_cd,
        n_suppressed_severity=0,
    )
