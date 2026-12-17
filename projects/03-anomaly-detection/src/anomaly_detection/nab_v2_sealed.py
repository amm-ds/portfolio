"""Single guarded SEALED read, G1-G6 verdict, and NAB official v2 scoring.

This module is the ONLY authorized caller of ``nab_corpus._issue_token``,
``nab_corpus.load_sealed_frame``, and ``nab_corpus.load_sealed_labels``.
"""

import hashlib
import json
import os
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import joblib
import numpy as np
from portfolio_core.logging import get_logger

from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig, NabV2Config
from anomaly_detection.nab_corpus import (
    CORPUS_KEYS,
    DEV_KEYS,
    SplitIntegrityError,
    _issue_token,
    load_dev_frame,
    load_dev_labels,
    load_sealed_frame,
    load_sealed_labels,
    load_split,
)
from anomaly_detection.nab_official import (
    SANITY_TOLERANCE,
    UPSTREAM_COMMIT,
    _baseline_corpus,
    load_profiles,
)
from anomaly_detection.nab_stream import SeriesContext, StreamResult, build_context, run_stream
from anomaly_detection.nab_v2_metrics import (
    aggregate,
    family_stratified_bootstrap,
    paired_delta,
    series_metrics,
    wilcoxon_delta,
    window_level_recall_bootstrap,
)
from anomaly_detection.nab_v2_select import (
    GitProbe as GitProbe,
)
from anomaly_detection.nab_v2_select import (
    _atomic_write_bytes,
    _utc_now_iso,
    _write_json,
    scoring_core_sha256,
)
from anomaly_detection.paging import PagingConfig, page_stream, page_v1_port
from anomaly_detection.ts_detectors import (
    COMPARATORS,
    RandomScorer,
    ecdf_midrank,
    make_scorer,
)
from anomaly_detection.vendor import nab_scorer

logger = get_logger(__name__)

G4_MARGIN: Final[float] = -0.05
G5_MARGIN: Final[float] = -0.02
G6_PERCENTILE: Final[float] = 97.5
RANDOM_SEEDS: Final[tuple[int, ...]] = tuple(range(42, 58))

_DAY_NS: Final[int] = 24 * 3600 * 1_000_000_000


class GuardError(RuntimeError):
    """Raised when any S4 pre-flight, integrity, or single-read guard fails."""


def _event_digest(event: Mapping[str, Any]) -> str:
    body = {k: v for k, v in event.items() if k != "event_sha256"}
    raw = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _verify_read_log_chain(data: Mapping[str, Any]) -> list[dict[str, Any]]:
    events = data.get("events")
    if not isinstance(events, list):
        raise GuardError("sealed_read_log.json has malformed 'events' field")
    prev_hash = "genesis"
    for idx, ev in enumerate(events):
        if not isinstance(ev, dict):
            raise GuardError(f"sealed_read_log.json entry {idx} is not an object")
        if "prev_sha256" in ev or "event_sha256" in ev:
            if ev.get("prev_sha256") != prev_hash:
                raise GuardError(
                    f"sealed_read_log.json chain broken at entry {idx}: tampered history"
                )
            expected = _event_digest(ev)
            if ev.get("event_sha256") != expected:
                raise GuardError(
                    f"sealed_read_log.json checksum mismatch at entry {idx}: tampered entry"
                )
            prev_hash = expected
        else:
            prev_hash = _event_digest(ev)
    return list(events)


def append_read_log(path: Path, event: dict[str, Any]) -> None:
    """Append one event to the append-only sealed read log, verifying prior chain."""
    events: list[dict[str, Any]] = []
    prev_hash = "genesis"
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise GuardError(f"sealed_read_log.json is corrupt: {exc}") from exc
        events = _verify_read_log_chain(existing)
        if events:
            last = events[-1]
            prev_hash = str(last.get("event_sha256") or _event_digest(last))

    entry = dict(event)
    entry["prev_sha256"] = prev_hash
    entry["event_sha256"] = _event_digest(entry)
    events.append(entry)

    payload = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "events": events,
    }
    raw = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    _atomic_write_bytes(path, raw)


def verify_preconditions(
    config: AnomalyConfig,
    reread_reason: str | None,
    git: GitProbe,
) -> dict[str, Any]:
    """Verify all 6 pre-flight guards BEFORE any sealed label or frame is loaded."""
    try:
        split = load_split(config)
    except SplitIntegrityError as exc:
        raise GuardError(f"split manifest integrity check failed: {exc}") from exc

    split_path = config.nab_v2_split_path
    split_sha_path = split_path.with_suffix(".sha256")
    split_sha = hashlib.sha256(split_path.read_bytes()).hexdigest()

    out_dir = config.nab_v2_reports_path
    champ_path = out_dir / "champion_manifest.json"
    champ_sha_path = out_dir / "champion_manifest.sha256"
    if not champ_path.exists() or not champ_sha_path.exists():
        raise GuardError(f"missing champion manifest or .sha256 sidecar: {champ_path}")

    champ_bytes = champ_path.read_bytes()
    champ_sha = hashlib.sha256(champ_bytes).hexdigest()
    expected_champ_line = champ_sha_path.read_text(encoding="utf-8").strip()
    expected_champ_sha = expected_champ_line.split()[0] if expected_champ_line else ""
    if champ_sha != expected_champ_sha:
        raise GuardError(
            f"champion manifest sha256 mismatch: expected {expected_champ_sha}, got {champ_sha}"
        )
    champion_manifest: dict[str, Any] = json.loads(champ_bytes.decode("utf-8"))

    for req_path in (split_path, split_sha_path, champ_path, champ_sha_path):
        if not git.is_tracked_and_clean(req_path):
            raise GuardError(f"required file is untracked or dirty in git: {req_path}")

    current_core_sha = scoring_core_sha256(PROJECT_ROOT, config)
    manifest_core_sha = champion_manifest.get("scoring_core_sha256")
    if current_core_sha != manifest_core_sha:
        raise GuardError(
            f"scoring_core_sha256 drift detected: manifest={manifest_core_sha}, "
            f"current={current_core_sha}"
        )

    if champion_manifest.get("split_manifest_sha256") != split_sha:
        raise GuardError("champion manifest split_manifest_sha256 does not match current split")

    if not champion_manifest.get("selection", {}).get("g0", {}).get("pass", False):
        raise GuardError(
            "champion manifest selection.g0.pass is not True; refusing sealed read (S3 gate)"
        )

    read_log_path = out_dir / "sealed_read_log.json"
    prior_started = 0
    if read_log_path.exists():
        try:
            raw_log = json.loads(read_log_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise GuardError(f"sealed_read_log.json is corrupt: {exc}") from exc
        events = _verify_read_log_chain(raw_log)
        prior_started = sum(1 for e in events if e.get("event") == "started")

    if prior_started > 0 and (reread_reason is None or not reread_reason.strip()):
        raise GuardError(
            f"sealed read already started ({prior_started} prior started event(s)); "
            "refusing second read without non-empty --disclosed-reread reason (R3)"
        )

    return {
        "split": split,
        "split_sha256": split_sha,
        "champion_manifest": champion_manifest,
        "champion_manifest_sha256": champ_sha,
        "scoring_core_sha256": current_core_sha,
        "read_index": prior_started + 1,
        "disclosed_reread_reason": reread_reason.strip() if reread_reason else None,
    }


def compute_g1(
    config: AnomalyConfig,
    read_log: Mapping[str, Any],
    dev_run_log: Mapping[str, Any],
    git: GitProbe,
) -> dict[str, Any]:
    """Compute Gate G1 (pre-registration integrity) from git timestamps and logs."""
    split_commit = git.last_commit_utc(config.nab_v2_split_path)
    champ_commit = git.last_commit_utc(config.nab_v2_reports_path / "champion_manifest.json")

    dev_starts = [e for e in dev_run_log.get("events", []) if e.get("event") == "started"]
    read_starts = [e for e in read_log.get("events", []) if e.get("event") == "started"]

    first_dev_utc = (
        datetime.fromisoformat(str(dev_starts[0]["utc"]).replace("Z", "+00:00")).astimezone(UTC)
        if dev_starts
        else None
    )
    sealed_start_utc = (
        datetime.fromisoformat(str(read_starts[0]["utc"]).replace("Z", "+00:00")).astimezone(UTC)
        if read_starts
        else None
    )

    split_before_dev = bool(first_dev_utc is not None and split_commit < first_dev_utc)
    champion_before_read = bool(sealed_start_utc is not None and champ_commit < sealed_start_utc)
    n_started = len(read_starts)
    passed = bool(split_before_dev and champion_before_read and n_started == 1)

    return {
        "name": "integrity",
        "verbatim": (
            "the sealed manifest was committed before the first DEV run, the champion manifest "
            "before the sealed read, and the read log shows exactly one read"
        ),
        "checks": {
            "split_commit_utc": split_commit.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "first_dev_run_started_utc": (
                first_dev_utc.strftime("%Y-%m-%dT%H:%M:%SZ") if first_dev_utc else None
            ),
            "split_before_dev": split_before_dev,
            "champion_commit_utc": champ_commit.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sealed_read_started_utc": (
                sealed_start_utc.strftime("%Y-%m-%dT%H:%M:%SZ") if sealed_start_utc else None
            ),
            "champion_before_read": champion_before_read,
            "read_log_started_events": n_started,
        },
        "pass": passed,
    }


def evaluate_gates(
    champion_rows: Mapping[str, Mapping[str, Any]],
    c0_rows: Mapping[str, Mapping[str, Any]],
    random_draws: Sequence[float],
    keys_w: Sequence[str],
    keys_all: Sequence[str],
    cfg: NabV2Config,
) -> dict[str, Any]:
    """Compute pre-registered operational gates G2-G6 from sealed per-series rows."""
    f1_boot = paired_delta(
        {k: float(champion_rows[k]["range_f1"]) for k in keys_w},
        {k: float(c0_rows[k]["range_f1"]) for k in keys_w},
        keys_w,
        cfg.n_boot,
        cfg.bootstrap_seed,
    )
    g2_pass = bool(f1_boot["delta"] > 0.0 and f1_boot["ci95"][0] > 0.0)

    fp_boot = paired_delta(
        {k: float(champion_rows[k]["false_pages_per_week"]) for k in keys_all},
        {k: float(c0_rows[k]["false_pages_per_week"]) for k in keys_all},
        keys_all,
        cfg.n_boot,
        cfg.bootstrap_seed,
    )
    g3_pass = bool(fp_boot["delta"] <= 0.0 and fp_boot["ci95"][1] <= 0.0)

    rec_boot = paired_delta(
        {k: float(champion_rows[k]["range_recall"]) for k in keys_w},
        {k: float(c0_rows[k]["range_recall"]) for k in keys_w},
        keys_w,
        cfg.n_boot,
        cfg.bootstrap_seed,
    )
    g4_pass = bool(rec_boot["ci95"][0] >= G4_MARGIN)

    vus_keys = [
        k
        for k in keys_w
        if champion_rows[k].get("vus_pr") is not None and c0_rows[k].get("vus_pr") is not None
    ]
    vus_boot = paired_delta(
        {k: float(champion_rows[k]["vus_pr"]) for k in vus_keys},
        {k: float(c0_rows[k]["vus_pr"]) for k in vus_keys},
        vus_keys,
        cfg.n_boot,
        cfg.bootstrap_seed,
    )
    g5_pass = bool(vus_boot["ci95"][0] >= G5_MARGIN)

    champ_prec = float(np.mean([float(champion_rows[k]["range_precision"]) for k in keys_w]))
    draws_arr = np.asarray(random_draws, dtype=np.float64)
    p97_5 = float(np.percentile(draws_arr, G6_PERCENTILE))
    g6_pass = bool(champ_prec > p97_5)

    return {
        "G2": {
            "name": "primary",
            "verbatim": "Δ budgeted range-F1 > 0, with the 95% CI lower bound > 0",
            "metric": "range_f1",
            "unit": "series",
            "n": len(keys_w),
            "champion": f1_boot["champion"],
            "comparator": f1_boot["comparator"],
            "delta": f1_boot["delta"],
            "ci95": f1_boot["ci95"],
            "rule": "delta > 0 and ci95[0] > 0",
            "pass": g2_pass,
        },
        "G3": {
            "name": "false pages",
            "verbatim": "Δ false pages per series-week ≤ 0, with the CI upper bound ≤ 0",
            "metric": "false_pages_per_week",
            "unit": "series",
            "n": len(keys_all),
            "champion": fp_boot["champion"],
            "comparator": fp_boot["comparator"],
            "delta": fp_boot["delta"],
            "ci95": fp_boot["ci95"],
            "rule": "delta <= 0 and ci95[1] <= 0",
            "pass": g3_pass,
        },
        "G4": {
            "name": "coverage",
            "verbatim": "non-inferior range recall, with a Δ lower bound ≥ \u22120.05",
            "metric": "range_recall",
            "unit": "series",
            "n": len(keys_w),
            "champion": rec_boot["champion"],
            "comparator": rec_boot["comparator"],
            "delta": rec_boot["delta"],
            "ci95": rec_boot["ci95"],
            "rule": "ci95[0] >= -0.05",
            "pass": g4_pass,
        },
        "G5": {
            "name": "ranking",
            "verbatim": "VUS-PR non-inferior, with a Δ lower bound ≥ \u22120.02",
            "metric": "vus_pr",
            "unit": "series",
            "n": len(vus_keys),
            "champion": vus_boot["champion"],
            "comparator": vus_boot["comparator"],
            "delta": vus_boot["delta"],
            "ci95": vus_boot["ci95"],
            "rule": "ci95[0] >= -0.02",
            "pass": g5_pass,
        },
        "G6": {
            "name": "skill floor",
            "verbatim": "budgeted range precision above the 97.5th percentile of the random band",
            "metric": "range_precision",
            "champion": champ_prec,
            "random_band": {
                "seeds": [RANDOM_SEEDS[0], RANDOM_SEEDS[-1]],
                "draws": [float(v) for v in draws_arr],
                "mean": float(np.mean(draws_arr)),
                "p97_5": p97_5,
            },
            "rule": "champion > p97_5",
            "pass": g6_pass,
        },
    }


def _causal_14d_ecdf_scores(
    ts: np.ndarray,
    scores: np.ndarray,
    probation: int,
    window_days: float = 14.0,
) -> list[float]:
    """Causal rolling 14-day ECDF midrank score in [0, 1] (0.0 in probation) for NAB (b)."""
    ts_ns = ts.astype("datetime64[ns]").astype(np.int64)
    sc = np.asarray(scores, dtype=np.float64)
    n = sc.shape[0]
    out = np.zeros(n, dtype=np.float64)
    if probation >= n:
        return [float(x) for x in out]

    step_ns = float(np.median(np.diff(ts_ns))) if n > 1 else 300e9
    update_ns = max(round(3600.0 * 1e9), round(max(step_ns, 1.0)))
    window_ns = round(window_days * float(_DAY_NS))
    min_ref = max(24, round(float(_DAY_NS) / max(step_ns, 1.0)))

    t_prob = int(ts_ns[probation])
    last_slot = -1
    ref_sorted = np.empty(0, dtype=np.float64)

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
            ref_sorted = np.sort(ref)
        val = sc[t]
        if ref_sorted.size > 0 and np.isfinite(val):
            out[t] = float(ecdf_midrank(ref_sorted, np.array([val]))[0])
        else:
            out[t] = 0.0
    return [float(x) for x in out]


def _align_windows_to_ns(
    ts_ns: list[int],
    windows: list[list[str]],
) -> list[tuple[int, int]]:
    ts_arr = np.asarray(ts_ns, dtype=np.int64)
    ts_set = set(ts_ns)
    aligned: list[tuple[int, int]] = []
    for start_s, end_s in windows:
        s = int(np.datetime64(datetime.fromisoformat(start_s), "ns").astype(np.int64))
        e = int(np.datetime64(datetime.fromisoformat(end_s), "ns").astype(np.int64))
        if s not in ts_set:
            s = int(ts_arr[int(np.argmin(np.abs(ts_arr - s)))])
        if e not in ts_set:
            e = int(ts_arr[int(np.argmin(np.abs(ts_arr - e)))])
        aligned.append((s, e))
    return aligned


def _score_nab_variant(
    corpus_by_arm: Mapping[str, list[nab_scorer.SeriesInput]],
    *,
    probation_percent: float,
    fixed_threshold: float | None,
) -> tuple[dict[str, Any], dict[str, dict[str, float]]]:
    profiles = load_profiles()
    first_corpus = next(iter(corpus_by_arm.values()))
    null_corpus = _baseline_corpus(first_corpus, "null")
    perfect_corpus = _baseline_corpus(first_corpus, "perfect")
    tp_count = sum(len(s.windows) for s in first_corpus)

    sanity: dict[str, dict[str, float]] = {"null": {}, "perfect": {}}
    null_raw: dict[str, float] = {}
    perfect_possible: dict[str, float] = {}

    for profile_name, cost_matrix in profiles.items():
        tp_weight = cost_matrix["tpWeight"]
        perf_raw = nab_scorer.perfect_score_possible(tp_count, tp_weight)
        perfect_possible[profile_name] = perf_raw

        null_best = nab_scorer.optimize_threshold(null_corpus, cost_matrix, probation_percent)
        null_totals, _ = nab_scorer.score_corpus(
            null_best.threshold, null_corpus, cost_matrix, probation_percent
        )
        null_raw[profile_name] = null_totals.score

        perf_best = nab_scorer.optimize_threshold(perfect_corpus, cost_matrix, probation_percent)
        perf_totals, _ = nab_scorer.score_corpus(
            perf_best.threshold, perfect_corpus, cost_matrix, probation_percent
        )
        if abs(perf_totals.score - perf_raw) > SANITY_TOLERANCE:
            raise ValueError(
                f"{profile_name}: perfect raw {perf_totals.score} != analytic {perf_raw}"
            )
        null_norm = nab_scorer.normalized_score(null_totals.score, null_totals.score, perf_raw)
        perf_norm = nab_scorer.normalized_score(perf_totals.score, null_totals.score, perf_raw)
        if abs(null_norm) > SANITY_TOLERANCE or abs(perf_norm - 100.0) > SANITY_TOLERANCE:
            raise ValueError(
                f"{profile_name}: sanity failed (null={null_norm}, perfect={perf_norm})"
            )
        sanity["null"][profile_name] = float(null_norm)
        sanity["perfect"][profile_name] = float(perf_norm)

    results: dict[str, Any] = {}
    for arm, corpus in corpus_by_arm.items():
        arm_out: dict[str, Any] = {}
        for profile_name, cost_matrix in profiles.items():
            if fixed_threshold is not None:
                thresh = fixed_threshold
            else:
                best = nab_scorer.optimize_threshold(corpus, cost_matrix, probation_percent)
                thresh = best.threshold
            totals, _ = nab_scorer.score_corpus(thresh, corpus, cost_matrix, probation_percent)
            norm = nab_scorer.normalized_score(
                totals.score, null_raw[profile_name], perfect_possible[profile_name]
            )
            arm_out[profile_name] = {
                "score": float(norm),
                "threshold": float(thresh),
                "raw": float(totals.score),
                "null_raw": float(null_raw[profile_name]),
                "perfect_raw": float(perfect_possible[profile_name]),
                "counts": {
                    "tp": int(totals.tp),
                    "tn": int(totals.tn),
                    "fp": int(totals.fp),
                    "fn": int(totals.fn),
                    "total": int(totals.total),
                },
            }
        results[arm] = arm_out
    return results, sanity


def nab_official_v2(
    sealed_contexts: Mapping[str, SeriesContext],
    sealed_raw_labels: Mapping[str, list[list[str]]],
    sealed_pages_by_arm: Mapping[str, Mapping[str, np.ndarray]],
    all_contexts: Mapping[str, SeriesContext],
    all_raw_labels: Mapping[str, list[list[str]]],
    all_scores_by_arm: Mapping[str, Mapping[str, np.ndarray]],
    cfg: NabV2Config,
) -> dict[str, Any]:
    """Compute NAB official v2 variants (a) SEALED-46 frozen pages and (b) 58-series ECDF."""
    prob_pct = float(cfg.probation_percent)

    # Variant (a): 46 SEALED series, binary page scores (1.0 at page, 0.0 elsewhere), threshold=1.0
    corpus_a: dict[str, list[nab_scorer.SeriesInput]] = {}
    for arm, pages_map in sealed_pages_by_arm.items():
        series_inputs: list[nab_scorer.SeriesInput] = []
        for key in sorted(sealed_contexts):
            ctx = sealed_contexts[key]
            ts_ns = [int(t) for t in ctx.ts.astype(np.int64)]
            sc = np.zeros(len(ts_ns), dtype=np.float64)
            p_idx = np.asarray(pages_map[key], dtype=np.int64)
            if p_idx.size > 0:
                sc[p_idx] = 1.0
            wins = _align_windows_to_ns(ts_ns, sealed_raw_labels[key])
            series_inputs.append(nab_scorer.SeriesInput(key, ts_ns, [float(v) for v in sc], wins))
        corpus_a[arm] = series_inputs

    res_a, sanity_a = _score_nab_variant(corpus_a, probation_percent=prob_pct, fixed_threshold=1.0)

    # Variant (b): all 58 series, causal 14-day ECDF score, optimize_threshold per profile
    corpus_b: dict[str, list[nab_scorer.SeriesInput]] = {}
    for arm, scores_map in all_scores_by_arm.items():
        series_inputs = []
        for key in sorted(all_contexts):
            ctx = all_contexts[key]
            ts_ns = [int(t) for t in ctx.ts.astype(np.int64)]
            ecdf_sc = _causal_14d_ecdf_scores(
                ctx.ts, scores_map[key], ctx.probation, window_days=cfg.paging_window_days
            )
            wins = _align_windows_to_ns(ts_ns, all_raw_labels[key])
            series_inputs.append(nab_scorer.SeriesInput(key, ts_ns, ecdf_sc, wins))
        corpus_b[arm] = series_inputs

    res_b, sanity_b = _score_nab_variant(corpus_b, probation_percent=prob_pct, fixed_threshold=None)

    return {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "a": res_a,
        "b": res_b,
        "sanity": {
            "a": sanity_a,
            "b": sanity_b,
            "null": sanity_a["null"],
            "perfect": sanity_a["perfect"],
        },
        "provenance": {
            "scorer_commit": UPSTREAM_COMMIT,
            "probation_percent": prob_pct,
        },
    }


def _stream_sealed_job(
    key: str,
    scorer_id: str,
    ctx: SeriesContext,
    config: AnomalyConfig,
) -> tuple[str, str, StreamResult]:
    scorer = make_scorer(scorer_id, config)
    return key, scorer_id, run_stream(scorer, ctx, config.nab_v2)


def _strip_flags(row: Mapping[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in row.items() if k != "detected_flags"}


def run_nab_v2_sealed(
    config: AnomalyConfig,
    reread_reason: str | None,
    n_jobs: int,
    git: GitProbe,
) -> dict[str, Any]:
    """Execute the single guarded read over all 46 SEALED series and compute G1-G6."""
    if not 1 <= n_jobs <= 8:
        raise ValueError(f"n_jobs must be in [1, 8] (Project 14 guard), got {n_jobs}")

    # 1. Preconditions BEFORE any sealed label or frame is touched
    state = verify_preconditions(config, reread_reason, git)
    out_dir = config.nab_v2_reports_path
    read_log_path = out_dir / "sealed_read_log.json"

    # 2. Append 'started' event BEFORE issuing token or loading sealed data
    t0 = time.perf_counter()
    append_read_log(
        read_log_path,
        {
            "read_index": state["read_index"],
            "event": "started",
            "utc": _utc_now_iso(),
            "git_head": git.head_sha(),
            "split_manifest_sha256": state["split_sha256"],
            "champion_manifest_sha256": state["champion_manifest_sha256"],
            "scoring_core_sha256": state["scoring_core_sha256"],
            "argv": list(sys.argv),
            "disclosed_reread_reason": state["disclosed_reread_reason"],
            "n_jobs": int(n_jobs),
            "host": {"cpu_count": os.cpu_count() or 1},
        },
    )

    # 3. Issue capability token
    token = _issue_token(state)

    # 4. Load sealed frames & labels (+ DEV frames/labels for NAB official variant b)
    split = state["split"]
    cfg = config.nab_v2
    sealed_keys = sorted(set(CORPUS_KEYS) - set(DEV_KEYS))
    sealed_labels = load_sealed_labels(token, config, split, clip=True)
    sealed_raw_labels = load_sealed_labels(token, config, split, clip=False)
    sealed_contexts: dict[str, SeriesContext] = {}
    for key in sealed_keys:
        df = load_sealed_frame(token, config, split, key)
        sealed_contexts[key] = build_context(key, df, cfg)

    dev_raw_labels = load_dev_labels(config, split, clip=False)
    dev_contexts: dict[str, SeriesContext] = {}
    for key in DEV_KEYS:
        df = load_dev_frame(config, split, key)
        dev_contexts[key] = build_context(key, df, cfg)

    all_contexts: dict[str, SeriesContext] = {**dev_contexts, **sealed_contexts}
    all_raw_labels: dict[str, list[list[str]]] = {**dev_raw_labels, **sealed_raw_labels}

    # 5. Reconstruct frozen champion scorer & paging from manifest
    champ_spec = state["champion_manifest"]["champion"]
    champ_scorer_id = str(champ_spec["scorer"]["id"])
    champ_config_id = str(champ_spec["config_id"])
    p_spec = champ_spec["paging"]
    champ_paging = PagingConfig(
        budget=float(p_spec["budget"]),
        persistence=(int(p_spec["persistence"][0]), int(p_spec["persistence"][1])),
        severity_q=None if p_spec["severity_q"] is None else float(p_spec["severity_q"]),
        cooldown_hours=float(p_spec["cooldown_hours"]),
        window_days=float(p_spec["window_days"]),
        trim_frac=float(p_spec["trim_frac"]),
        update_hours=float(p_spec["update_hours"]),
    )

    # Stream champion + comparators on all 58 series (46 SEALED for gates + a; 58 for b)
    arm_scorers = tuple(dict.fromkeys((champ_scorer_id, *COMPARATORS)))
    jobs = [(key, sid) for key in sorted(all_contexts) for sid in arm_scorers]
    logger.info(
        "sealed read #%d: streaming %d jobs across 58 series (n_jobs=%d)",
        state["read_index"],
        len(jobs),
        n_jobs,
    )
    with joblib.parallel_config(backend="loky", inner_max_num_threads=1):
        stream_out: list[tuple[str, str, StreamResult]] = joblib.Parallel(n_jobs=n_jobs)(
            joblib.delayed(_stream_sealed_job)(key, sid, all_contexts[key], config)
            for key, sid in jobs
        )
    stream_map: dict[tuple[str, str], StreamResult] = {(k, sid): res for k, sid, res in stream_out}

    # Apply paging on SEALED 46 for: champion, c0_v1port, b_if, b_sn, c0_with_champion_paging
    arm_rows: dict[str, dict[str, dict[str, Any]]] = {
        "champion": {},
        "c0_v1port": {},
        "b_if": {},
        "b_sn": {},
        "c0_with_champion_paging": {},
    }
    arm_pages: dict[str, dict[str, np.ndarray]] = {arm: {} for arm in arm_rows}
    arm_page_ts_iso: dict[str, dict[str, list[str]]] = {arm: {} for arm in arm_rows}

    for key in sealed_keys:
        ctx = sealed_contexts[key]
        wins = sealed_labels[key]

        # Champion
        sr_ch = stream_map[(key, champ_scorer_id)]
        pg_ch = page_stream(ctx.ts, sr_ch.scores, ctx.probation, champ_paging)
        arm_pages["champion"][key] = pg_ch.pages
        arm_rows["champion"][key] = series_metrics(
            ctx.ts, sr_ch.scores, pg_ch.pages, ctx.probation, wins, cfg
        )
        arm_page_ts_iso["champion"][key] = [
            str(ctx.ts[i].astype("datetime64[s]")) for i in pg_ch.pages
        ]

        # Comparators with v1-port paging
        for comp in COMPARATORS:
            sr_c = stream_map[(key, comp)]
            pg_c = page_v1_port(
                ctx.ts,
                sr_c.scores,
                ctx.probation,
                sr_c.segment_references,
                budget=config.contamination,
                cooldown_hours=24.0,
            )
            arm_pages[comp][key] = pg_c.pages
            arm_rows[comp][key] = series_metrics(
                ctx.ts, sr_c.scores, pg_c.pages, ctx.probation, wins, cfg
            )
            arm_page_ts_iso[comp][key] = [
                str(ctx.ts[i].astype("datetime64[s]")) for i in pg_c.pages
            ]

        # Diagnostic: C0 with champion paging
        sr_c0 = stream_map[(key, "c0_v1port")]
        pg_c0p = page_stream(ctx.ts, sr_c0.scores, ctx.probation, champ_paging)
        arm_pages["c0_with_champion_paging"][key] = pg_c0p.pages
        arm_rows["c0_with_champion_paging"][key] = series_metrics(
            ctx.ts,
            sr_c0.scores,
            pg_c0p.pages,
            ctx.probation,
            wins,
            cfg,
            precomputed_vus=arm_rows["c0_v1port"][key]["vus_pr"],
        )
        arm_page_ts_iso["c0_with_champion_paging"][key] = [
            str(ctx.ts[i].astype("datetime64[s]")) for i in pg_c0p.pages
        ]

    # RANDOM band (16 seeds) under champion's paging on SEALED 46
    random_aggs: dict[str, dict[str, Any]] = {}
    random_prec_draws: list[float] = []
    for rseed in RANDOM_SEEDS:
        r_scorer = RandomScorer(seed=rseed)
        r_rows: dict[str, dict[str, Any]] = {}
        for key in sealed_keys:
            ctx = sealed_contexts[key]
            sr_r = run_stream(r_scorer, ctx, cfg)
            pg_r = page_stream(ctx.ts, sr_r.scores, ctx.probation, champ_paging)
            r_rows[key] = series_metrics(
                ctx.ts,
                sr_r.scores,
                pg_r.pages,
                ctx.probation,
                sealed_labels[key],
                cfg,
                precomputed_vus=None,
            )
        r_agg = aggregate(r_rows)
        random_aggs[str(rseed)] = r_agg
        random_prec_draws.append(float(r_agg["precision"]))

    # 6. Compute G1-G6 gates + sensitivity analyses + NAB official (a)/(b)
    keys_w = sorted(k for k in sealed_keys if len(sealed_labels[k]) > 0)
    read_log_now = json.loads(read_log_path.read_text(encoding="utf-8"))
    dev_log_path = out_dir / "dev_run_log.json"
    dev_log_now = (
        json.loads(dev_log_path.read_text(encoding="utf-8"))
        if dev_log_path.exists()
        else {"events": []}
    )
    g1 = compute_g1(config, read_log_now, dev_log_now, git)
    g2_g6 = evaluate_gates(
        arm_rows["champion"],
        arm_rows["c0_v1port"],
        random_prec_draws,
        keys_w,
        sealed_keys,
        cfg,
    )
    gates = {"G1": g1, **g2_g6}
    all_pass = all(bool(gates[g]["pass"]) for g in ("G1", "G2", "G3", "G4", "G5", "G6"))
    headline_claim = "improvement" if all_pass else "negative_result"

    # Sensitivity & reported-not-gated diagnostics
    champ_agg = aggregate(arm_rows["champion"])
    c0_agg = aggregate(arm_rows["c0_v1port"])
    b_if_agg = aggregate(arm_rows["b_if"])
    b_sn_agg = aggregate(arm_rows["b_sn"])
    c0p_agg = aggregate(arm_rows["c0_with_champion_paging"])

    wilcoxon_out = {
        "range_f1": wilcoxon_delta(
            {k: float(arm_rows["champion"][k]["range_f1"]) for k in keys_w},
            {k: float(arm_rows["c0_v1port"][k]["range_f1"]) for k in keys_w},
            keys_w,
        ),
        "false_pages_per_week": wilcoxon_delta(
            {k: float(arm_rows["champion"][k]["false_pages_per_week"]) for k in sealed_keys},
            {k: float(arm_rows["c0_v1port"][k]["false_pages_per_week"]) for k in sealed_keys},
            sealed_keys,
        ),
        "range_recall": wilcoxon_delta(
            {k: float(arm_rows["champion"][k]["range_recall"]) for k in keys_w},
            {k: float(arm_rows["c0_v1port"][k]["range_recall"]) for k in keys_w},
            keys_w,
        ),
        "vus_pr": wilcoxon_delta(
            {k: float(arm_rows["champion"][k]["vus_pr"]) for k in keys_w},
            {k: float(arm_rows["c0_v1port"][k]["vus_pr"]) for k in keys_w},
            keys_w,
        ),
    }

    strat_boot = {
        "range_f1": family_stratified_bootstrap(
            {k: float(arm_rows["champion"][k]["range_f1"]) for k in keys_w},
            {k: float(arm_rows["c0_v1port"][k]["range_f1"]) for k in keys_w},
            keys_w,
            cfg.n_boot,
            cfg.bootstrap_seed,
        ),
        "false_pages_per_week": family_stratified_bootstrap(
            {k: float(arm_rows["champion"][k]["false_pages_per_week"]) for k in sealed_keys},
            {k: float(arm_rows["c0_v1port"][k]["false_pages_per_week"]) for k in sealed_keys},
            sealed_keys,
            cfg.n_boot,
            cfg.bootstrap_seed,
        ),
    }

    det_champ = [flag for k in keys_w for flag in arm_rows["champion"][k]["detected_flags"]]
    det_c0 = [flag for k in keys_w for flag in arm_rows["c0_v1port"][k]["detected_flags"]]
    win_recall_boot = window_level_recall_bootstrap(
        det_champ, det_c0, cfg.n_boot, cfg.bootstrap_seed
    )

    families = sorted({k.split("/", 1)[0] for k in sealed_keys})
    per_family: dict[str, dict[str, Any]] = {}
    for fam in families:
        f_keys = [k for k in sealed_keys if k.startswith(f"{fam}/")]
        per_family[fam] = {
            arm: aggregate({k: arm_rows[arm][k] for k in f_keys})
            for arm in ("champion", "c0_v1port", "b_if", "b_sn", "c0_with_champion_paging")
        }

    sealed_verdict = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "read_index": state["read_index"],
        "champion_config_id": champ_config_id,
        "comparator": "c0_v1port",
        "champion_manifest_sha256": state["champion_manifest_sha256"],
        "split_manifest_sha256": state["split_sha256"],
        "n": {
            "series_sealed": len(sealed_keys),
            "series_with_windows": len(keys_w),
            "windows_kept": int(sum(len(sealed_labels[k]) for k in sealed_keys)),
        },
        "interval": {
            "method": "series-level paired percentile bootstrap",
            "n_boot": cfg.n_boot,
            "seed": cfg.bootstrap_seed,
            "level": 0.95,
        },
        "gates": gates,
        "all_pass": all_pass,
        "headline_claim": headline_claim,
        "aggregates": {
            "champion": champ_agg,
            "c0_v1port": c0_agg,
            "b_if": b_if_agg,
            "b_sn": b_sn_agg,
            "c0_with_champion_paging": c0p_agg,
        },
        "reported_not_gated": {
            "outside_window_page_share": {
                "champion": float(champ_agg["outside_share"]),
                "c0_v1port": float(c0_agg["outside_share"]),
                "aspirational_target": 0.33,
            },
            "wilcoxon": wilcoxon_out,
            "family_stratified_bootstrap": strat_boot,
            "window_level_recall_bootstrap": win_recall_boot,
            "c0_with_champion_paging": c0p_agg,
            "b_if": b_if_agg,
            "b_sn": b_sn_agg,
            "per_family": per_family,
        },
    }

    sealed_scores = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "read_index": state["read_index"],
        **{
            arm: {
                key: {**_strip_flags(arm_rows[arm][key]), "page_ts_iso": arm_page_ts_iso[arm][key]}
                for key in sealed_keys
            }
            for arm in ("champion", "c0_v1port", "b_if", "b_sn", "c0_with_champion_paging")
        },
        "random": random_aggs,
    }

    # NAB official v2 (a) and (b)
    nab_arms_a = {
        "champion": arm_pages["champion"],
        "c0_v1port": arm_pages["c0_v1port"],
        "b_if": arm_pages["b_if"],
        "b_sn": arm_pages["b_sn"],
    }
    nab_arms_b = {
        "champion": {k: stream_map[(k, champ_scorer_id)].scores for k in sorted(all_contexts)},
        "c0_v1port": {k: stream_map[(k, "c0_v1port")].scores for k in sorted(all_contexts)},
        "b_if": {k: stream_map[(k, "b_if")].scores for k in sorted(all_contexts)},
        "b_sn": {k: stream_map[(k, "b_sn")].scores for k in sorted(all_contexts)},
    }
    official_v2 = nab_official_v2(
        sealed_contexts,
        sealed_raw_labels,
        nab_arms_a,
        all_contexts,
        all_raw_labels,
        nab_arms_b,
        cfg,
    )

    # 7. Write sealed artifacts
    scores_sha = _write_json(out_dir / "sealed_scores.json", sealed_scores)
    verdict_sha = _write_json(out_dir / "sealed_verdict.json", sealed_verdict)
    official_sha = _write_json(out_dir / "nab_official_v2.json", official_v2)

    # 8. Append 'completed' event
    runtime_s = time.perf_counter() - t0
    append_read_log(
        read_log_path,
        {
            "read_index": state["read_index"],
            "event": "completed",
            "utc": _utc_now_iso(),
            "runtime_s": float(runtime_s),
            "artifacts": {
                "sealed_scores.json": scores_sha,
                "sealed_verdict.json": verdict_sha,
                "nab_official_v2.json": official_sha,
            },
        },
    )
    logger.info(
        "sealed read #%d complete in %.1fs: all_pass=%s headline_claim=%s",
        state["read_index"],
        runtime_s,
        all_pass,
        headline_claim,
    )
    return sealed_verdict
