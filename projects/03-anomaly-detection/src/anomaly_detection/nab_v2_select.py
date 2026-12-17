"""DEV-only grid evaluation, grouped CV, G0/R12 checks, and champion freeze for NAB v2.

This module MUST NEVER import or call any SEALED loader or ``nab_v2_sealed``.
"""

import hashlib
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import joblib
import numpy as np
import polars as pl
import scipy  # type: ignore[import-untyped]
import sklearn
from portfolio_core.logging import get_logger

from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig
from anomaly_detection.nab_corpus import (
    DEV_KEYS,
    load_dev_frame,
    load_dev_labels,
    load_split,
)
from anomaly_detection.nab_stream import SeriesContext, StreamResult, build_context, run_stream
from anomaly_detection.nab_v2_metrics import aggregate, compute_series_vus, series_metrics
from anomaly_detection.paging import (
    PAGING_GRID,
    PagingConfig,
    compute_rolling_thresholds,
    page_stream,
    page_v1_port,
)
from anomaly_detection.ts_detectors import (
    CANDIDATE_SCORERS,
    COMPARATORS,
    RandomScorer,
    make_scorer,
)

logger = get_logger(__name__)

GRID: Final[tuple[tuple[str, PagingConfig], ...]] = tuple(
    (scorer_id, pcfg) for scorer_id in CANDIDATE_SCORERS for pcfg in PAGING_GRID
)

SCORING_CORE: Final[tuple[str, ...]] = (
    "src/anomaly_detection/nab_corpus.py",
    "src/anomaly_detection/nab_stream.py",
    "src/anomaly_detection/ts_detectors.py",
    "src/anomaly_detection/paging.py",
    "src/anomaly_detection/nab_v2_metrics.py",
    "src/anomaly_detection/nab_v2_select.py",
    "src/anomaly_detection/nab.py",
    "src/anomaly_detection/model.py",
    "src/anomaly_detection/nab_sweep.py",
    "src/anomaly_detection/range_pr.py",
    "src/anomaly_detection/nab_vus.py",
)

_THREAD_ENV_KEYS: Final[tuple[str, ...]] = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "POLARS_MAX_THREADS",
)

_GATES_VERBATIM: Final[dict[str, str]] = {
    "G1": (
        "the sealed manifest was committed before the first DEV run, the champion manifest "
        "before the sealed read, and the read log shows exactly one read"
    ),
    "G2": "Δ budgeted range-F1 > 0, with the 95% CI lower bound > 0",
    "G3": "Δ false pages per series-week ≤ 0, with the CI upper bound ≤ 0",
    "G4": "non-inferior range recall, with a Δ lower bound ≥ \u22120.05",
    "G5": "VUS-PR non-inferior, with a Δ lower bound ≥ \u22120.02",
    "G6": "budgeted range precision above the 97.5th percentile of the random band",
}


class GitProbe:
    """Read-only git query wrapper (injectable in offline unit tests)."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or PROJECT_ROOT.parents[1]

    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        git_bin = shutil.which("git") or "/usr/bin/git"
        return subprocess.run(  # noqa: S603
            [git_bin, *args],
            cwd=str(self.repo_root),
            capture_output=True,
            text=True,
            check=False,
        )

    def _rel(self, path: Path) -> str:
        resolved = path.resolve()
        try:
            return str(resolved.relative_to(self.repo_root.resolve()))
        except ValueError:
            return str(resolved)

    def is_tracked_and_clean(self, path: Path) -> bool:
        rel = self._rel(path)
        tracked = self._run("ls-files", "--error-unmatch", "--", rel)
        if tracked.returncode != 0:
            return False
        status = self._run("status", "--porcelain", "--", rel)
        return status.returncode == 0 and status.stdout.strip() == ""

    def last_commit_utc(self, path: Path) -> datetime:
        rel = self._rel(path)
        res = self._run("log", "-1", "--format=%cI", "--", rel)
        out = res.stdout.strip()
        if res.returncode != 0 or not out:
            raise RuntimeError(f"git log returned no commit timestamp for {rel}")
        return datetime.fromisoformat(out).astimezone(UTC)

    def first_commit_utc(self, path: Path) -> datetime:
        rel = self._rel(path)
        res = self._run("log", "--diff-filter=A", "--format=%cI", "--", rel)
        lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
        if res.returncode != 0 or not lines:
            raise RuntimeError(f"git log returned no initial commit timestamp for {rel}")
        return datetime.fromisoformat(lines[-1]).astimezone(UTC)

    def head_sha(self) -> str:
        res = self._run("rev-parse", "HEAD")
        out = res.stdout.strip()
        if res.returncode != 0 or not out:
            raise RuntimeError("git rev-parse HEAD failed")
        return out


def config_id(scorer_id: str, pcfg: PagingConfig | None = None) -> str:
    """Canonical configuration id: ``<scorer_id>|<paging_id>`` or ``<scorer_id>|v1port``."""
    if pcfg is None:
        return f"{scorer_id}|v1port"
    return f"{scorer_id}|{pcfg.id}"


def fold_of(keys: Sequence[str], n_folds: int) -> dict[str, int]:
    """Deterministic hash-sorted fold assignment: ``sha256(key)`` order mod ``n_folds``."""
    if n_folds < 2:
        raise ValueError(f"n_folds must be >= 2, got {n_folds}")
    ordered = sorted(keys, key=lambda k: hashlib.sha256(k.encode("utf-8")).hexdigest())
    return {k: idx % n_folds for idx, k in enumerate(ordered)}


_ADMISSIBILITY_RULE: Final[str] = (
    "FP <= FP(C0) and recall >= recall(C0) - 0.05 and VUS >= VUS(C0) - 0.02"
)
_SELECTION_RULE_RS31: Final[str] = (
    "admissible (DEV point analogues of G3/G4/G5 vs C0) -> "
    "near-tie 0.01 -> min false pages/series-week -> max VUS-PR -> grid index"
)
_RULE_REVISION_RS31: Final[str] = (
    "R-S3-1, collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-dev.md"
)
_R12_WAIVER_TEXT: Final[str] = (
    "Pre-granted per 04-review-dev.md §3.1: B1/B2/R-S3-1 applied, only dev_delta_F fires, "
    "F(C0+P) - F(C0) >= 0.5 * delta_F, and CV optimism_mean >= 0."
)


def _is_admissible(agg: Mapping[str, Any], c0_agg: Mapping[str, Any], eps: float = 1e-12) -> bool:
    fp_ok = float(agg["FP_per_week"]) <= float(c0_agg["FP_per_week"]) + eps
    rec_ok = float(agg["recall"]) + eps >= float(c0_agg["recall"]) - 0.05
    c0_vus = c0_agg.get("VUS")
    cand_vus = agg.get("VUS")
    if c0_vus is None:
        vus_ok = True
    elif cand_vus is None:
        vus_ok = False
    else:
        vus_ok = float(cand_vus) + eps >= float(c0_vus) - 0.02
    return bool(fp_ok and rec_ok and vus_ok)


def select(
    table: Mapping[str, Mapping[str, Mapping[str, Any]]],
    keys: Sequence[str],
    near_tie: float,
    comparator_rows: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Apply the R-S3-1 DEV selection rule over the candidate grid.

    When ``comparator_rows`` (C0 per-series rows) is supplied, candidates are
    first filtered to the admissible set satisfying the DEV point analogues of
    G3, G4, and G5 against C0 aggregated over ``keys``. Within the admissible
    set, maximizes mean range-F1, keeps near-tie candidates within ``near_tie``,
    minimizes mean ``false_pages_per_week``, breaks remaining ties by highest
    mean ``vus_pr``, then lowest grid index.
    """
    grid_ids = [config_id(s, p) for s, p in GRID if config_id(s, p) in table]
    if not grid_ids:
        grid_ids = list(table.keys())
    if not grid_ids:
        raise ValueError("selection table is empty")

    key_set = list(keys)
    aggs: dict[str, dict[str, Any]] = {
        cid: aggregate({k: table[cid][k] for k in key_set}) for cid in grid_ids
    }

    if comparator_rows is not None:
        c0_agg = aggregate({k: comparator_rows[k] for k in key_set})
        admissible = [c for c in grid_ids if _is_admissible(aggs[c], c0_agg)]
    else:
        admissible = list(grid_ids)

    if not admissible:
        return {
            "admissibility_rule": _ADMISSIBILITY_RULE,
            "admissible": [],
            "Fmax": None,
            "near_tie": float(near_tie),
            "candidates": [],
            "after_fp": [],
            "after_vus": [],
            "champion": None,
        }

    f_max = max(float(aggs[c]["F"]) for c in admissible)
    eps = 1e-12
    candidates = [c for c in admissible if float(aggs[c]["F"]) + eps >= f_max - near_tie]

    min_fp = min(float(aggs[c]["FP_per_week"]) for c in candidates)
    after_fp = [c for c in candidates if float(aggs[c]["FP_per_week"]) <= min_fp + eps]

    def _vus_val(cid: str) -> float:
        v = aggs[cid]["VUS"]
        return float(v) if v is not None else -1.0

    max_vus = max(_vus_val(c) for c in after_fp)
    after_vus = [c for c in after_fp if _vus_val(c) + eps >= max_vus]
    champion = after_vus[0]

    return {
        "admissibility_rule": _ADMISSIBILITY_RULE,
        "admissible": admissible,
        "Fmax": f_max,
        "near_tie": float(near_tie),
        "candidates": candidates,
        "after_fp": after_fp,
        "after_vus": after_vus,
        "champion": champion,
    }


def grouped_cv(
    table: Mapping[str, Mapping[str, Mapping[str, Any]]],
    keys: Sequence[str],
    n_folds: int,
    near_tie: float,
    comparator_rows: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """4-fold series-grouped CV measuring in-sample vs held-out selection optimism."""
    folds = fold_of(keys, n_folds)
    per_fold: list[dict[str, Any]] = []
    family_counts: Counter[str] = Counter()

    for fold in range(n_folds):
        test_keys = sorted(k for k, f in folds.items() if f == fold)
        train_keys = sorted(k for k, f in folds.items() if f != fold)
        trace = select(table, train_keys, near_tie, comparator_rows=comparator_rows)
        chosen = trace["champion"]
        if chosen is None:
            in_f = 0.0
            out_f = 0.0
            family_counts["none"] += 1
        else:
            in_agg = aggregate({k: table[chosen][k] for k in train_keys})
            out_agg = aggregate({k: table[chosen][k] for k in test_keys})
            in_f = float(in_agg["F"])
            out_f = float(out_agg["F"])
            family_counts[chosen.split("|", 1)[0]] += 1
        per_fold.append(
            {
                "fold": fold,
                "train_keys": train_keys,
                "test_keys": test_keys,
                "selected": chosen,
                "n_admissible": len(trace["admissible"]),
                "in_sample_F": in_f,
                "held_out_F": out_f,
            }
        )

    in_mean = float(np.mean([row["in_sample_F"] for row in per_fold]))
    out_mean = float(np.mean([row["held_out_F"] for row in per_fold]))
    optimism_mean = float(np.mean([row["in_sample_F"] - row["held_out_F"] for row in per_fold]))
    return {
        "folds": folds,
        "per_fold": per_fold,
        "in_sample_F_mean": in_mean,
        "held_out_F_mean": out_mean,
        "optimism_mean": optimism_mean,
        "family_selection_counts": dict(sorted(family_counts.items())),
    }


def g0(
    champion_agg: Mapping[str, Any] | None,
    c0_agg: Mapping[str, Any],
    *,
    random_p97_5: float | None = None,
) -> dict[str, Any]:
    """Extended pre-sealed DEV go/no-go check (R-S3-1: DEV point analogues of G2-G6)."""
    c0_f = float(c0_agg["F"])
    c0_fp = float(c0_agg["FP_per_week"])
    c0_rec = float(c0_agg["recall"])
    c0_vus = c0_agg.get("VUS")
    if champion_agg is None:
        return {
            "champion_F": None,
            "c0_F": c0_f,
            "champion_FP": None,
            "c0_FP": c0_fp,
            "champion_recall": None,
            "c0_recall": c0_rec,
            "champion_VUS": None,
            "c0_VUS": c0_vus,
            "champion_precision": None,
            "random_p97_5": random_p97_5,
            "conjuncts": {
                "f_gt_c0": False,
                "fp_le_c0": False,
                "recall_ge_margin": False,
                "vus_ge_margin": False,
                "precision_gt_random": False,
            },
            "pass": False,
        }

    eps = 1e-12
    champ_f = float(champion_agg["F"])
    champ_fp = float(champion_agg["FP_per_week"])
    champ_rec = float(champion_agg["recall"])
    champ_vus = champion_agg.get("VUS")
    champ_prec = float(champion_agg["precision"])

    f_gt_c0 = bool(champ_f > c0_f)
    fp_le_c0 = bool(champ_fp <= c0_fp + eps)
    recall_ge_margin = bool(champ_rec + eps >= c0_rec - 0.05)
    if c0_vus is None:
        vus_ge_margin = True
    elif champ_vus is None:
        vus_ge_margin = False
    else:
        vus_ge_margin = bool(float(champ_vus) + eps >= float(c0_vus) - 0.02)
    precision_gt_random = bool(True if random_p97_5 is None else champ_prec > random_p97_5)
    passed = bool(
        f_gt_c0 and fp_le_c0 and recall_ge_margin and vus_ge_margin and precision_gt_random
    )
    return {
        "champion_F": champ_f,
        "c0_F": c0_f,
        "champion_FP": champ_fp,
        "c0_FP": c0_fp,
        "champion_recall": champ_rec,
        "c0_recall": c0_rec,
        "champion_VUS": champ_vus,
        "c0_VUS": c0_vus,
        "champion_precision": champ_prec,
        "random_p97_5": random_p97_5,
        "conjuncts": {
            "f_gt_c0": f_gt_c0,
            "fp_le_c0": fp_le_c0,
            "recall_ge_margin": recall_ge_margin,
            "vus_ge_margin": vus_ge_margin,
            "precision_gt_random": precision_gt_random,
        },
        "pass": passed,
    }


def r12_flags(
    champion_agg: Mapping[str, Any] | None,
    c0_agg: Mapping[str, Any],
    cv: Mapping[str, Any],
) -> list[str]:
    """Check R12 surprise stop triggers on DEV outputs."""
    if champion_agg is None:
        return []
    flags: list[str] = []
    champ_f = float(champion_agg["F"])
    c0_f = float(c0_agg["F"])
    vus = champion_agg.get("VUS")
    if champ_f >= 0.90:
        flags.append(f"champion_dev_F={champ_f:.4f} >= 0.90")
    if vus is not None and float(vus) >= 0.85:
        flags.append(f"champion_dev_VUS={float(vus):.4f} >= 0.85")
    if (champ_f - c0_f) > 0.30:
        flags.append(f"dev_delta_F={champ_f - c0_f:.4f} > 0.30")
    held_out = float(cv.get("held_out_F_mean", 0.0))
    in_sample = float(cv.get("in_sample_F_mean", 0.0))
    if held_out > in_sample + 0.05:
        flags.append(f"cv_held_out_F={held_out:.4f} > in_sample_F+0.05={in_sample + 0.05:.4f}")
    return flags


def scoring_core_sha256(project_root: Path, config: AnomalyConfig) -> str:
    """Hash all ``SCORING_CORE`` source files plus canonical scoring configuration."""
    file_hashes: list[list[str]] = []
    for rel in sorted(SCORING_CORE):
        p = project_root / rel
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        file_hashes.append([rel, digest])

    payload = {
        "files": file_hashes,
        "nab_v2": config.nab_v2.model_dump(mode="json"),
        "v1_params": {
            "seed": config.seed,
            "windows": list(config.windows),
            "n_estimators": config.n_estimators,
            "contamination": config.contamination,
            "lof_neighbors": config.lof_neighbors,
            "ocsvm_nu": config.ocsvm_nu,
        },
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mb() -> float:
    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # macOS reports ru_maxrss in bytes; Linux in KiB
    if sys.platform == "darwin":
        return float(usage) / (1024.0 * 1024.0)
    return float(usage) / 1024.0


def _atomic_write_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp.{os.getpid()}")
    tmp.write_bytes(payload)
    os.replace(tmp, path)


def _write_json(path: Path, data: Any, *, indent: int | None = 2) -> str:
    raw = (json.dumps(data, indent=indent, sort_keys=True) + "\n").encode("utf-8")
    _atomic_write_bytes(path, raw)
    return hashlib.sha256(raw).hexdigest()


def _append_dev_log(path: Path, event: dict[str, Any]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        events = list(existing.get("events", []))
    events.append(event)
    payload = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "events": events,
    }
    _write_json(path, payload)
    return events


def _stream_job(
    key: str,
    scorer_id: str,
    ctx: SeriesContext,
    config: AnomalyConfig,
) -> tuple[str, str, StreamResult]:
    scorer = make_scorer(scorer_id, config)
    res = run_stream(scorer, ctx, config.nab_v2)
    return key, scorer_id, res


def _scorer_descriptor(scorer_id: str, config: AnomalyConfig) -> dict[str, Any]:
    scorer = make_scorer(scorer_id, config)
    members: list[str] = []
    if hasattr(scorer, "members"):
        members = [m.id for m in scorer.members]
    params: dict[str, Any] = {}
    for attr in ("k", "div", "kappa"):
        if hasattr(scorer, attr):
            params[attr] = getattr(scorer, attr)
    return {
        "id": scorer_id,
        "class": type(scorer).__name__,
        "params": params,
        "members": members,
    }


def _strip_flags(row: Mapping[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in row.items() if k != "detected_flags"}


def _evaluate_candidate_grid(
    contexts: Mapping[str, SeriesContext],
    stream_map: Mapping[tuple[str, str], StreamResult],
    dev_labels: Mapping[str, list[list[str]]],
    vus_cache: Mapping[tuple[str, str], float | None],
    config: AnomalyConfig,
) -> dict[str, dict[str, dict[str, Any]]]:
    cfg = config.nab_v2
    candidate_table: dict[str, dict[str, dict[str, Any]]] = {}
    thresh_cache: dict[
        tuple[str, str, float, float | None], tuple[np.ndarray, np.ndarray | None]
    ] = {}
    for sid, pcfg in GRID:
        cid = config_id(sid, pcfg)
        per_s: dict[str, dict[str, Any]] = {}
        for key in DEV_KEYS:
            ctx = contexts[key]
            sr = stream_map[(key, sid)]
            tkey = (key, sid, pcfg.budget, pcfg.severity_q)
            if tkey not in thresh_cache:
                thresh_cache[tkey] = compute_rolling_thresholds(
                    ctx.ts,
                    sr.scores,
                    ctx.probation,
                    budget=pcfg.budget,
                    severity_q=pcfg.severity_q,
                    window_days=pcfg.window_days,
                    trim_frac=pcfg.trim_frac,
                    update_hours=pcfg.update_hours,
                )
            paged = page_stream(
                ctx.ts, sr.scores, ctx.probation, pcfg, precomputed=thresh_cache[tkey]
            )
            per_s[key] = series_metrics(
                ctx.ts,
                sr.scores,
                paged.pages,
                ctx.probation,
                dev_labels[key],
                cfg,
                precomputed_vus=vus_cache[(key, sid)],
            )
        candidate_table[cid] = per_s
    return candidate_table


def _evaluate_comparators_and_random(
    contexts: Mapping[str, SeriesContext],
    stream_map: Mapping[tuple[str, str], StreamResult],
    dev_labels: Mapping[str, list[list[str]]],
    vus_cache: Mapping[tuple[str, str], float | None],
    config: AnomalyConfig,
) -> tuple[dict[str, dict[str, dict[str, Any]]], list[int], list[float], list[float]]:
    cfg = config.nab_v2
    comparator_table: dict[str, dict[str, dict[str, Any]]] = {}
    for sid in COMPARATORS:
        cid = config_id(sid, None)
        per_s: dict[str, dict[str, Any]] = {}
        for key in DEV_KEYS:
            ctx = contexts[key]
            sr = stream_map[(key, sid)]
            paged = page_v1_port(
                ctx.ts,
                sr.scores,
                ctx.probation,
                sr.segment_references,
                budget=config.contamination,
                cooldown_hours=24.0,
            )
            per_s[key] = series_metrics(
                ctx.ts,
                sr.scores,
                paged.pages,
                ctx.probation,
                dev_labels[key],
                cfg,
                precomputed_vus=vus_cache[(key, sid)],
            )
        comparator_table[cid] = per_s

    random_seeds = list(range(cfg.bootstrap_seed, cfg.bootstrap_seed + cfg.random_band_seeds))
    rand_prec_draws: list[float] = []
    rand_f1_draws: list[float] = []
    for rseed in random_seeds:
        r_per_s: dict[str, dict[str, Any]] = {}
        r_scorer = RandomScorer(seed=rseed)
        for key in DEV_KEYS:
            ctx = contexts[key]
            sr = run_stream(r_scorer, ctx, cfg)
            paged = page_v1_port(
                ctx.ts,
                sr.scores,
                ctx.probation,
                sr.segment_references,
                budget=config.contamination,
                cooldown_hours=24.0,
            )
            r_per_s[key] = series_metrics(
                ctx.ts,
                sr.scores,
                paged.pages,
                ctx.probation,
                dev_labels[key],
                cfg,
                precomputed_vus=None,
            )
        r_agg = aggregate(r_per_s)
        rand_prec_draws.append(float(r_agg["precision"]))
        rand_f1_draws.append(float(r_agg["F"]))
    return comparator_table, random_seeds, rand_prec_draws, rand_f1_draws


def _evaluate_champion_paging_controls(
    contexts: Mapping[str, SeriesContext],
    stream_map: Mapping[tuple[str, str], StreamResult],
    dev_labels: Mapping[str, list[list[str]]],
    vus_cache: Mapping[tuple[str, str], float | None],
    random_seeds: Sequence[int],
    champ_paging: PagingConfig,
    config: AnomalyConfig,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Compute RANDOM band, C0+P, and B-IF+P under the selected champion's paging (R-S3-1)."""
    cfg = config.nab_v2
    rand_draws: list[float] = []
    rand_f1: list[float] = []
    for rseed in random_seeds:
        r_scorer = RandomScorer(seed=rseed)
        r_per_s: dict[str, dict[str, Any]] = {}
        for key in DEV_KEYS:
            ctx = contexts[key]
            sr = run_stream(r_scorer, ctx, cfg)
            pg = page_stream(ctx.ts, sr.scores, ctx.probation, champ_paging)
            r_per_s[key] = series_metrics(
                ctx.ts,
                sr.scores,
                pg.pages,
                ctx.probation,
                dev_labels[key],
                cfg,
                precomputed_vus=None,
            )
        agg = aggregate(r_per_s)
        rand_draws.append(float(agg["precision"]))
        rand_f1.append(float(agg["F"]))

    random_band = {
        "seeds": [int(random_seeds[0]), int(random_seeds[-1])],
        "draws": rand_draws,
        "f1_draws": rand_f1,
        "p2_5": float(np.percentile(rand_draws, 2.5)),
        "p97_5": float(np.percentile(rand_draws, 97.5)),
    }

    def _arm_under_champ(sid: str) -> dict[str, Any]:
        per_s: dict[str, dict[str, Any]] = {}
        for key in DEV_KEYS:
            ctx = contexts[key]
            sr = stream_map[(key, sid)]
            pg = page_stream(ctx.ts, sr.scores, ctx.probation, champ_paging)
            per_s[key] = series_metrics(
                ctx.ts,
                sr.scores,
                pg.pages,
                ctx.probation,
                dev_labels[key],
                cfg,
                precomputed_vus=vus_cache[(key, sid)],
            )
        return {
            "aggregate": aggregate(per_s),
            "per_series": {k: _strip_flags(v) for k, v in per_s.items()},
        }

    return random_band, _arm_under_champ("c0_v1port"), _arm_under_champ("b_if")


def _r12_waiver_if_eligible(
    r12: Sequence[str],
    champion_agg: Mapping[str, Any] | None,
    c0_agg: Mapping[str, Any],
    c0_with_champ_p: Mapping[str, Any] | None,
    cv_result: Mapping[str, Any],
) -> str | None:
    if not r12 or champion_agg is None or c0_with_champ_p is None:
        return None
    if not all(flag.startswith("dev_delta_F=") for flag in r12):
        return None
    delta_f = float(champion_agg["F"]) - float(c0_agg["F"])
    paging_gain = float(c0_with_champ_p["aggregate"]["F"]) - float(c0_agg["F"])
    optimism = float(cv_result.get("optimism_mean", -1.0))
    if paging_gain >= 0.5 * delta_f and optimism >= 0.0:
        return _R12_WAIVER_TEXT
    return None


def _build_champion_manifest(
    *,
    config: AnomalyConfig,
    split: Mapping[str, Any],
    git: GitProbe,
    core_sha: str,
    split_sha: str,
    artifact_shas: Mapping[str, str],
    champion_cid: str | None,
    champ_paging: PagingConfig | None,
    champion_agg: Mapping[str, Any] | None,
    cv_result: Mapping[str, Any],
    g0_result: Mapping[str, Any],
    r12: Sequence[str],
    waiver: str | None,
    configs_evaluated: int,
    random_seeds: Sequence[int],
) -> dict[str, Any]:
    cfg = config.nab_v2
    champ_block: dict[str, Any] | None = None
    if champion_cid is not None and champ_paging is not None:
        champ_scorer_id = champion_cid.split("|", 1)[0]
        champ_block = {
            "config_id": champion_cid,
            "scorer": _scorer_descriptor(champ_scorer_id, config),
            "paging": {
                "budget": float(champ_paging.budget),
                "persistence": [
                    int(champ_paging.persistence[0]),
                    int(champ_paging.persistence[1]),
                ],
                "severity_q": champ_paging.severity_q,
                "cooldown_hours": float(champ_paging.cooldown_hours),
                "window_days": float(champ_paging.window_days),
                "trim_frac": float(champ_paging.trim_frac),
                "update_hours": float(champ_paging.update_hours),
            },
        }
    return {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "frozen_at_utc": _utc_now_iso(),
        "git_head_at_freeze": git.head_sha(),
        "scoring_core_sha256": core_sha,
        "split_manifest_sha256": split_sha,
        "selection": {
            "objective": "mean budgeted range-F1 over 12 DEV series",
            "rule": _SELECTION_RULE_RS31,
            "rule_revision": _RULE_REVISION_RS31,
            "grid_size": len(GRID),
            "configs_evaluated": configs_evaluated,
            "dev_series": len(DEV_KEYS),
            "dev_windows": int(split["counts"]["dev"]["windows_kept"]),
            "dev_artifacts": dict(artifact_shas),
            "dev_aggregate": (
                None
                if champion_agg is None
                else {
                    "F": float(champion_agg["F"]),
                    "FP_per_week": float(champion_agg["FP_per_week"]),
                    "VUS": champion_agg["VUS"],
                }
            ),
            "cv": {
                "optimism_mean": float(cv_result["optimism_mean"]),
                "held_out_F_mean": float(cv_result["held_out_F_mean"]),
            },
            "g0": dict(g0_result),
            "r12_flags": list(r12),
            "r12_waiver": waiver,
        },
        "champion": champ_block,
        "comparators": {
            "c0_v1port": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
            "b_if": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
            "b_sn": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
            "random": {
                "seeds": [int(random_seeds[0]), int(random_seeds[-1])],
                "paging": "champion",
            },
            "c0_with_champion_paging": {"role": "diagnostic, not gated"},
        },
        "gates": {
            **_GATES_VERBATIM,
            "interval": (
                f"series-level paired percentile bootstrap, {cfg.n_boot} resamples, "
                f"seed {cfg.bootstrap_seed}, 95%"
            ),
        },
        "nab_official": {
            "a": "SEALED 46, frozen pages, threshold 1.0, probation 0.15",
            "b": "58 series, causal 14d ECDF score, optimize_threshold (disclosed test-tuned)",
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scikit-learn": sklearn.__version__,
            "scipy": scipy.__version__,
            "polars": pl.__version__,
        },
    }


def run_nab_v2_dev(
    config: AnomalyConfig,
    n_jobs: int,
    git: GitProbe,
) -> dict[str, Any]:
    """Run Phase A + B on the 12 DEV series, write DEV artifacts and champion manifest."""
    if not 1 <= n_jobs <= 8:
        raise ValueError(f"n_jobs must be in [1, 8] (Project 14 guard), got {n_jobs}")

    split = load_split(config)
    split_path = config.nab_v2_split_path
    split_sha_path = split_path.with_suffix(".sha256")
    if not git.is_tracked_and_clean(split_path) or not git.is_tracked_and_clean(split_sha_path):
        raise RuntimeError(
            "manifests/nab_v2_split.json and .sha256 must be tracked and clean in git before DEV"
        )

    out_dir = config.nab_v2_reports_path
    sealed_log_path = out_dir / "sealed_read_log.json"
    if sealed_log_path.exists():
        raise RuntimeError("DEV re-selection after the sealed read is banned (R7)")

    split_sha = hashlib.sha256(split_path.read_bytes()).hexdigest()
    core_sha = scoring_core_sha256(PROJECT_ROOT, config)
    dev_log_path = out_dir / "dev_run_log.json"
    prior_runs = 0
    if dev_log_path.exists():
        prior_events = json.loads(dev_log_path.read_text(encoding="utf-8")).get("events", [])
        prior_runs = sum(1 for e in prior_events if e.get("event") == "started")
    run_index = prior_runs + 1

    thread_env = {k: os.environ.get(k, "") for k in _THREAD_ENV_KEYS}
    t0 = time.perf_counter()
    _append_dev_log(
        dev_log_path,
        {
            "run_index": run_index,
            "event": "started",
            "utc": _utc_now_iso(),
            "git_head": git.head_sha(),
            "split_manifest_sha256": split_sha,
            "scoring_core_sha256": core_sha,
            "argv": list(sys.argv),
            "n_jobs": int(n_jobs),
            "host": {"cpu_count": os.cpu_count() or 1, "thread_env": thread_env},
        },
    )

    cfg = config.nab_v2
    dev_labels = load_dev_labels(config, split)
    contexts: dict[str, SeriesContext] = {
        key: build_context(key, load_dev_frame(config, split, key), cfg) for key in DEV_KEYS
    }

    all_scorers = tuple(dict.fromkeys((*CANDIDATE_SCORERS, *COMPARATORS)))
    jobs = [(key, sid) for key in DEV_KEYS for sid in all_scorers]

    logger.info("streaming %d (series, scorer) jobs on DEV with n_jobs=%d", len(jobs), n_jobs)
    with joblib.parallel_config(backend="loky", inner_max_num_threads=1):
        stream_outputs: list[tuple[str, str, StreamResult]] = joblib.Parallel(n_jobs=n_jobs)(
            joblib.delayed(_stream_job)(key, sid, contexts[key], config) for key, sid in jobs
        )

    stream_map: dict[tuple[str, str], StreamResult] = {
        (k, sid): res for k, sid, res in stream_outputs
    }

    vus_cache: dict[tuple[str, str], float | None] = {}
    runtime_s_map: dict[str, dict[str, float]] = {}
    ocsvm_rows_map: dict[str, int] = {}
    unfit_map: dict[str, list[int]] = {}
    for key in DEV_KEYS:
        ctx = contexts[key]
        runtime_s_map[key] = {}
        for sid in all_scorers:
            sr = stream_map[(key, sid)]
            runtime_s_map[key][sid] = float(sr.runtime_s)
            vus_cache[(key, sid)] = compute_series_vus(
                ctx.ts, sr.scores, ctx.probation, dev_labels[key], cfg
            )
            if sr.unfit_segments:
                unfit_map[f"{key}|{sid}"] = list(sr.unfit_segments)
            for mk, mv in sr.metadata:
                if mk == "ocsvm_fit_rows_max":
                    ocsvm_rows_map[f"{key}|{sid}"] = int(mv)

    candidate_table = _evaluate_candidate_grid(contexts, stream_map, dev_labels, vus_cache, config)
    comparator_table, random_seeds, rand_prec_draws, rand_f1_draws = (
        _evaluate_comparators_and_random(contexts, stream_map, dev_labels, vus_cache, config)
    )

    c0_rows = comparator_table["c0_v1port|v1port"]
    selection_trace = select(candidate_table, DEV_KEYS, cfg.near_tie_f1, comparator_rows=c0_rows)
    cv_result = grouped_cv(
        candidate_table, DEV_KEYS, cfg.cv_folds, cfg.near_tie_f1, comparator_rows=c0_rows
    )

    champion_cid = selection_trace["champion"]
    champion_agg = aggregate(candidate_table[champion_cid]) if champion_cid is not None else None
    c0_agg = aggregate(c0_rows)
    champ_paging = (
        next(p for s, p in GRID if config_id(s, p) == champion_cid)
        if champion_cid is not None
        else None
    )

    # RANDOM under champion paging + C0+P / B-IF+P diagnostics in code (R-S3-1 items 4-5)
    random_champ_band: dict[str, Any] | None = None
    c0_with_champ_p: dict[str, Any] | None = None
    b_if_with_champ_p: dict[str, Any] | None = None
    if champ_paging is not None:
        random_champ_band, c0_with_champ_p, b_if_with_champ_p = _evaluate_champion_paging_controls(
            contexts, stream_map, dev_labels, vus_cache, random_seeds, champ_paging, config
        )

    g0_result = g0(
        champion_agg,
        c0_agg,
        random_p97_5=None if random_champ_band is None else float(random_champ_band["p97_5"]),
    )
    r12 = r12_flags(champion_agg, c0_agg, cv_result)
    waiver = _r12_waiver_if_eligible(r12, champion_agg, c0_agg, c0_with_champ_p, cv_result)

    # Assemble artifacts
    from anomaly_detection.ts_detectors import subseq_len

    context_summary = {
        key: {
            "n_rows": int(ctx.values.shape[0]),
            "probation": int(ctx.probation),
            "refit_points": list(ctx.refit_points),
            "step_s": float(ctx.step_s),
            "period_rows": int(ctx.period_rows),
            "period_hours": float(ctx.period_hours),
            "period_detected": bool(ctx.period_detected),
            "m_q4": subseq_len(ctx.period_rows, 4, cfg.subseq_len_bounds),
            "m_q2": subseq_len(ctx.period_rows, 2, cfg.subseq_len_bounds),
        }
        for key, ctx in contexts.items()
    }

    dev_baselines = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "protocol": {
            "rule": split["rule"],
            "probation": split["probation"],
            "window_rule": split["window_rule"],
            "refit_rule": split["refit_rule"],
        },
        "contexts": context_summary,
        "comparators": {
            sid: {
                "aggregate": aggregate(comparator_table[config_id(sid, None)]),
                "per_series": {
                    k: _strip_flags(v) for k, v in comparator_table[config_id(sid, None)].items()
                },
            }
            for sid in COMPARATORS
        },
        "c0_with_champion_paging": c0_with_champ_p,
        "b_if_with_champion_paging": b_if_with_champ_p,
        "random_band_v1port": {
            "seeds": [random_seeds[0], random_seeds[-1]],
            "macro_precision_draws": rand_prec_draws,
            "f1_draws": rand_f1_draws,
            "p2_5": float(np.percentile(rand_prec_draws, 2.5)),
            "p97_5": float(np.percentile(rand_prec_draws, 97.5)),
        },
        "random_band_champion_paging": random_champ_band,
        "runtime_s": runtime_s_map,
        "ocsvm_fit_rows_max": ocsvm_rows_map,
        "unfit_segments": unfit_map,
    }

    all_table: dict[str, dict[str, dict[str, Any]]] = {**candidate_table, **comparator_table}
    all_aggregates = {cid: aggregate(rows) for cid, rows in all_table.items()}
    compact_per_series = {
        cid: {k: _strip_flags(v) for k, v in rows.items()} for cid, rows in all_table.items()
    }

    completed_before = 0
    started_total = run_index
    if dev_log_path.exists():
        ev_now = json.loads(dev_log_path.read_text(encoding="utf-8")).get("events", [])
        completed_before = sum(1 for e in ev_now if e.get("event") == "completed")
        started_total = sum(1 for e in ev_now if e.get("event") == "started")

    dev_selection = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "grid": {
            "scorers": list(CANDIDATE_SCORERS),
            "paging": [p.id for p in PAGING_GRID],
            "size": len(GRID),
        },
        "configs_evaluated": len(all_table),
        "run_count_disclosure": {
            "dev_runs_started": started_total,
            "dev_runs_completed": completed_before + 1,
            "configs_per_run": len(all_table),
        },
        "aggregates": all_aggregates,
        "per_series": compact_per_series,
        "selection_trace": selection_trace,
        "g0": g0_result,
        "r12_flags": r12,
        "r12_waiver": waiver,
    }

    dev_cv = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        **cv_result,
    }

    baselines_sha = _write_json(out_dir / "dev_baselines.json", dev_baselines)
    selection_sha = _write_json(out_dir / "dev_selection.json", dev_selection, indent=None)
    cv_sha = _write_json(out_dir / "dev_cv.json", dev_cv)

    if sealed_log_path.exists():
        raise RuntimeError("DEV re-selection after the sealed read is banned (R7)")

    champion_manifest = _build_champion_manifest(
        config=config,
        split=split,
        git=git,
        core_sha=core_sha,
        split_sha=split_sha,
        artifact_shas={
            "dev_selection.json": selection_sha,
            "dev_cv.json": cv_sha,
            "dev_baselines.json": baselines_sha,
        },
        champion_cid=champion_cid,
        champ_paging=champ_paging,
        champion_agg=champion_agg,
        cv_result=cv_result,
        g0_result=g0_result,
        r12=r12,
        waiver=waiver,
        configs_evaluated=len(all_table),
        random_seeds=random_seeds,
    )

    manifest_path = out_dir / "champion_manifest.json"
    manifest_sha = _write_json(manifest_path, champion_manifest)
    _atomic_write_bytes(
        out_dir / "champion_manifest.sha256",
        f"{manifest_sha}  {manifest_path.name}\n".encode(),
    )

    runtime_total = time.perf_counter() - t0
    _append_dev_log(
        dev_log_path,
        {
            "run_index": run_index,
            "event": "completed",
            "utc": _utc_now_iso(),
            "configs_evaluated": len(all_table),
            "champion_config_id": champion_cid,
            "runtime_s": float(runtime_total),
            "peak_rss_mb": _peak_rss_mb(),
        },
    )
    logger.info(
        "DEV complete in %.1fs: champion=%s F=%s FP/wk=%s G0=%s r12=%s",
        runtime_total,
        champion_cid,
        None if champion_agg is None else f"{champion_agg['F']:.4f}",
        None if champion_agg is None else f"{champion_agg['FP_per_week']:.3f}",
        g0_result["pass"],
        r12,
    )
    return {
        "champion_config_id": champion_cid,
        "champion_aggregate": champion_agg,
        "c0_aggregate": c0_agg,
        "g0": g0_result,
        "r12_flags": r12,
        "r12_waiver": waiver,
        "cv": cv_result,
        "runtime_s": runtime_total,
    }
