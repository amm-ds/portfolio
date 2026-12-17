"""Phase D external non-NAB check on TSB-AD-U-Eva (327 files, single guarded read).

Evaluates the frozen NAB v2 champion and ``c0_v1port`` with zero re-selection
using the vendored Apache-2.0 TSB-AD VUS-PR scorer.
"""

import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.request
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Final

import joblib
import numpy as np
from portfolio_core.io import fetch, sha256_of
from portfolio_core.logging import get_logger

from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig, NabV2Config
from anomaly_detection.nab_stream import SeriesContext, refit_points, run_stream
from anomaly_detection.nab_v2_metrics import paired_delta
from anomaly_detection.nab_v2_sealed import GuardError, append_read_log
from anomaly_detection.nab_v2_select import (
    GitProbe,
    _atomic_write_bytes,
    _utc_now_iso,
    _write_json,
    scoring_core_sha256,
)
from anomaly_detection.ts_detectors import make_scorer
from anomaly_detection.vendor.tsb_ad.metrics import get_metrics
from anomaly_detection.vendor.tsb_ad.slidingWindows import find_length_rank

logger = get_logger(__name__)

TSBAD_COMMIT: Final[str] = "303dffbfc11612995b17b06633f8c9d0ea0e38e5"
TSBAD_FILE_LIST_URL: Final[str] = (
    f"https://raw.githubusercontent.com/TheDatumOrg/TSB-AD/{TSBAD_COMMIT}/"
    "Datasets/File_List/TSB-AD-U-Eva.csv"
)
TSBAD_ZIP_URL: Final[str] = "https://www.thedatum.org/datasets/TSB-AD-U.zip"
EXPECTED_NON_NAB_COUNT: Final[int] = 327
EXPECTED_NAB_EXCLUDED: Final[int] = 23

_TR_RE = re.compile(r"_tr_(\d+)")


def is_nab_filename(name: str) -> bool:
    """Return True if a TSB-AD-U filename originates from NAB."""
    return "_NAB_" in name


def parse_tr_prefix(filename: str) -> int:
    """Extract the integer ``tr_<n>`` training prefix length from a TSB-AD filename."""
    match = _TR_RE.search(filename)
    if match is None:
        raise ValueError(f"missing _tr_<n> token in TSB-AD filename: {filename!r}")
    return int(match.group(1))


def parse_dataset_name(filename: str) -> str:
    """Extract the dataset family name (second underscore token) from a TSB-AD filename."""
    parts = filename.split("_")
    if len(parts) < 2:
        raise ValueError(f"unexpected TSB-AD filename format: {filename!r}")
    return parts[1]


def tsbad_manifest_path(config: AnomalyConfig) -> Path:
    return config.resolve("manifests/tsbad_u_eva.json")


def _tsbad_dir(config: AnomalyConfig) -> Path:
    return config.data_path / "tsbad"


def _fetch_zip_with_headers(url: str, dest: Path) -> str | None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "amm-ds-portfolio/1.0"}
    last_modified: str | None = None
    if not dest.exists():
        logger.info("fetching %s -> %s", url, dest)
        req = urllib.request.Request(url, headers=headers)  # noqa: S310
        with urllib.request.urlopen(req, timeout=600) as resp, open(dest, "wb") as fh:  # noqa: S310
            last_modified = resp.headers.get("Last-Modified")
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
    else:
        logger.info("cached %s (%d bytes)", dest, dest.stat().st_size)
        try:
            req = urllib.request.Request(url, method="HEAD", headers=headers)  # noqa: S310
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
                last_modified = resp.headers.get("Last-Modified")
        except OSError:
            last_modified = None
    return last_modified


def _parse_eva_file_list(csv_bytes: bytes) -> list[str]:
    text = csv_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    names: list[str] = []
    if reader.fieldnames:
        col = "file_name" if "file_name" in reader.fieldnames else reader.fieldnames[0]
        for row in reader:
            val = (row.get(col) or "").strip()
            if val:
                names.append(val)
    return names


def prepare_tsbad_manifest(config: AnomalyConfig) -> dict[str, Any]:
    """Download TSB-AD-U.zip + Eva file list at pinned commit and write manifest (327 files)."""
    manifest_path = tsbad_manifest_path(config)
    if manifest_path.exists():
        raise FileExistsError(f"TSB-AD manifest already exists: {manifest_path}")

    base_dir = _tsbad_dir(config)
    zip_path = base_dir / "TSB-AD-U.zip"
    list_path = base_dir / "TSB-AD-U-Eva.csv"
    files_dir = base_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)

    fetch(TSBAD_FILE_LIST_URL, list_path, expected_sha256=None)
    list_bytes = list_path.read_bytes()
    list_sha = hashlib.sha256(list_bytes).hexdigest()
    all_names = _parse_eva_file_list(list_bytes)

    excluded_nab = sorted(n for n in all_names if is_nab_filename(n))
    kept_names = sorted(n for n in all_names if not is_nab_filename(n))
    if len(kept_names) != EXPECTED_NON_NAB_COUNT:
        raise RuntimeError(
            f"expected {EXPECTED_NON_NAB_COUNT} non-NAB TSB-AD-U-Eva files, got {len(kept_names)}"
        )

    last_modified = _fetch_zip_with_headers(TSBAD_ZIP_URL, zip_path)
    zip_bytes_n = zip_path.stat().st_size
    zip_sha = sha256_of(zip_path)

    file_entries: list[dict[str, Any]] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        member_by_base = {Path(m).name: m for m in zf.namelist() if not m.endswith("/")}
        for name in kept_names:
            member = member_by_base.get(name)
            if member is None:
                raise FileNotFoundError(f"{name!r} listed in TSB-AD-U-Eva.csv not found in zip")
            raw = zf.read(member)
            out_path = files_dir / name
            out_path.write_bytes(raw)
            n_rows = max(0, raw.count(b"\n") - 1)
            file_entries.append(
                {
                    "name": name,
                    "dataset": parse_dataset_name(name),
                    "tr": parse_tr_prefix(name),
                    "n_rows": n_rows,
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
            )

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "prepared_at_utc": _utc_now_iso(),
        "source_commit": TSBAD_COMMIT,
        "file_list_url": TSBAD_FILE_LIST_URL,
        "file_list_sha256": list_sha,
        "zip": {
            "url": TSBAD_ZIP_URL,
            "bytes": zip_bytes_n,
            "sha256": zip_sha,
            "last_modified": last_modified,
        },
        "rule": "all TSB-AD-U-Eva rows whose filename lacks `_NAB_`",
        "files": file_entries,
        "excluded_nab": excluded_nab,
    }
    digest = _write_json(manifest_path, manifest)
    _atomic_write_bytes(
        manifest_path.with_suffix(".sha256"),
        f"{digest}  {manifest_path.name}\n".encode(),
    )
    logger.info("prepared TSB-AD manifest (%d files) sha256=%s", len(file_entries), digest)
    return manifest


def period_to_step_seconds(period_rows: int) -> float:
    """Pre-declared mapping: detected period ``P*`` maps to 24 h (min 1 reading/h)."""
    readings_per_hour = max(1.0, float(period_rows) / 24.0)
    return 3600.0 / readings_per_hour


def build_tsbad_context(
    name: str,
    values: np.ndarray,
    tr: int,
    cfg: NabV2Config,
) -> tuple[SeriesContext, int]:
    """Build a synthetic-timestamp :class:`SeriesContext` from a timestamp-free TSB-AD series."""
    vals = np.asarray(values, dtype=np.float64)
    n = vals.shape[0]
    prob = max(2, min(int(tr), n - 1))
    detected_p = int(find_length_rank(vals[:prob], rank=1))  # type: ignore[no-untyped-call]
    sliding_window = max(1, detected_p)
    step_s = period_to_step_seconds(sliding_window)
    step_ns = max(1, round(step_s * 1e9))
    base_ns = int(np.datetime64("2024-01-01T00:00:00", "ns").astype(np.int64))
    ts = (base_ns + np.arange(n, dtype=np.int64) * step_ns).astype("datetime64[ns]")
    r_pts = refit_points(n, prob, cfg.refit_every_frac)
    p1, p99 = np.percentile(vals[:prob], [1.0, 99.0])
    scale_floor = float(cfg.scale_floor_frac * (float(p99) - float(p1)) + 1e-12)
    ctx = SeriesContext(
        key=name,
        ts=ts,
        values=vals,
        step_s=step_s,
        probation=prob,
        refit_points=r_pts,
        period_rows=sliding_window,
        period_hours=24.0,
        period_detected=True,
        scale_floor=scale_floor,
    )
    return ctx, sliding_window


def _fill_nan_scores(scores: np.ndarray) -> np.ndarray:
    arr = np.asarray(scores, dtype=np.float64).copy()
    fin = np.isfinite(arr)
    if not np.all(fin):
        fill = float(np.min(arr[fin])) if np.any(fin) else 0.0
        arr[~fin] = fill
    return arr


def _load_tsbad_csv(path: Path) -> tuple[np.ndarray, np.ndarray]:
    data = np.loadtxt(path, delimiter=",", skiprows=1, dtype=np.float64)
    if data.ndim == 1:
        data = data[None, :]
    values = np.asarray(data[:, 0], dtype=np.float64)
    labels = np.asarray(data[:, -1] > 0.0, dtype=np.int64)
    return values, labels


def score_tsbad_series(
    name: str,
    values: np.ndarray,
    labels: np.ndarray,
    tr: int,
    scorer_id: str,
    config: AnomalyConfig,
) -> dict[str, Any]:
    """Score one TSB-AD file with one frozen scorer; exceptions fall back to constant 0."""
    n = values.shape[0]
    failed = False
    error_msg: str | None = None
    ctx, sliding_window = build_tsbad_context(name, values, tr, config.nab_v2)

    try:
        scorer = make_scorer(scorer_id, config)
        res = run_stream(scorer, ctx, config.nab_v2)
        scores = _fill_nan_scores(res.scores)
    except Exception as exc:
        failed = True
        error_msg = f"{type(exc).__name__}: {exc}"
        scores = np.zeros(n, dtype=np.float64)

    full_metrics = get_metrics(scores, labels.astype(int), slidingWindow=sliding_window)  # type: ignore[no-untyped-call]
    vus_full = float(full_metrics["VUS-PR"])

    scored_labels = labels[ctx.probation :]
    vus_scored: float | None = None
    if bool(np.any(scored_labels > 0)):
        scored_metrics = get_metrics(  # type: ignore[no-untyped-call]
            scores[ctx.probation :], scored_labels.astype(int), slidingWindow=sliding_window
        )
        vus_scored = float(scored_metrics["VUS-PR"])

    return {
        "vus_pr": vus_full,
        "vus_pr_scored_span": vus_scored,
        "sliding_window": sliding_window,
        "tr": ctx.probation,
        "n_rows": n,
        "failed": failed,
        "error": error_msg,
    }


def verify_tsbad_preconditions(config: AnomalyConfig, git: GitProbe) -> dict[str, Any]:
    """Guard for Phase D: sealed_verdict committed, core sha unchanged, 0 prior reads."""
    out_dir = config.nab_v2_reports_path
    verdict_path = out_dir / "sealed_verdict.json"
    champ_path = out_dir / "champion_manifest.json"
    manifest_path = tsbad_manifest_path(config)
    log_path = out_dir / "tsbad_read_log.json"

    for req in (verdict_path, champ_path, manifest_path):
        if not req.exists():
            raise GuardError(f"missing required Phase D precondition file: {req}")
        if not git.is_tracked_and_clean(req):
            raise GuardError(f"required Phase D file is untracked or dirty in git: {req}")

    champ = json.loads(champ_path.read_text(encoding="utf-8"))
    current_core = scoring_core_sha256(PROJECT_ROOT, config)
    if champ.get("scoring_core_sha256") != current_core:
        raise GuardError(
            f"scoring_core_sha256 drift before Phase D: manifest={champ.get('scoring_core_sha256')}"
            f", current={current_core}"
        )

    if log_path.exists():
        raw_log = json.loads(log_path.read_text(encoding="utf-8"))
        prior = sum(1 for e in raw_log.get("events", []) if e.get("event") == "started")
        if prior > 0:
            raise GuardError("TSB-AD Phase D read already executed; refusing second read (R3)")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        "champion_manifest": champ,
        "champion_scorer_id": str(champ["champion"]["scorer"]["id"]),
        "champion_config_id": str(champ["champion"]["config_id"]),
        "scoring_core_sha256": current_core,
        "tsbad_manifest": manifest,
        "tsbad_manifest_sha256": sha256_of(manifest_path),
    }


def _eval_file_pair(
    entry: Mapping[str, Any],
    files_dir: Path,
    champ_scorer_id: str,
    config: AnomalyConfig,
) -> tuple[str, str, dict[str, Any], dict[str, Any]]:
    name = str(entry["name"])
    dataset = str(entry["dataset"])
    tr = int(entry["tr"])
    values, labels = _load_tsbad_csv(files_dir / name)
    ch = score_tsbad_series(name, values, labels, tr, champ_scorer_id, config)
    c0 = score_tsbad_series(name, values, labels, tr, "c0_v1port", config)
    return name, dataset, ch, c0


def run_nab_v2_tsbad(
    config: AnomalyConfig,
    *,
    n_jobs: int = 4,
    git: GitProbe | None = None,
) -> dict[str, Any]:
    """Run the single guarded Phase D external check across all 327 non-NAB TSB-AD files."""
    if not 1 <= n_jobs <= 8:
        raise ValueError(f"n_jobs must be in [1, 8], got {n_jobs}")
    probe = git or GitProbe()
    state = verify_tsbad_preconditions(config, probe)

    out_dir = config.nab_v2_reports_path
    log_path = out_dir / "tsbad_read_log.json"
    t0 = time.perf_counter()
    append_read_log(
        log_path,
        {
            "read_index": 1,
            "event": "started",
            "utc": _utc_now_iso(),
            "git_head": probe.head_sha(),
            "tsbad_manifest_sha256": state["tsbad_manifest_sha256"],
            "scoring_core_sha256": state["scoring_core_sha256"],
            "argv": list(sys.argv),
            "n_jobs": int(n_jobs),
            "host": {"cpu_count": os.cpu_count() or 1},
        },
    )

    files_dir = _tsbad_dir(config) / "files"
    entries = state["tsbad_manifest"]["files"]
    champ_scorer_id = state["champion_scorer_id"]

    logger.info(
        "Phase D TSB-AD-U-Eva: scoring %d non-NAB files (%s vs c0_v1port) with n_jobs=%d",
        len(entries),
        champ_scorer_id,
        n_jobs,
    )
    with joblib.parallel_config(backend="loky", inner_max_num_threads=1):
        results: list[tuple[str, str, dict[str, Any], dict[str, Any]]] = joblib.Parallel(
            n_jobs=n_jobs
        )(
            joblib.delayed(_eval_file_pair)(entry, files_dir, champ_scorer_id, config)
            for entry in entries
        )

    per_file: dict[str, dict[str, Any]] = {}
    champ_vus: dict[str, float] = {}
    c0_vus: dict[str, float] = {}
    champ_scored: dict[str, float] = {}
    c0_scored: dict[str, float] = {}
    by_dataset: dict[str, list[str]] = {}
    failures: list[dict[str, Any]] = []

    for name, dataset, ch, c0 in results:
        per_file[name] = {"dataset": dataset, "champion": ch, "c0_v1port": c0}
        champ_vus[name] = float(ch["vus_pr"])
        c0_vus[name] = float(c0["vus_pr"])
        if ch["vus_pr_scored_span"] is not None and c0["vus_pr_scored_span"] is not None:
            champ_scored[name] = float(ch["vus_pr_scored_span"])
            c0_scored[name] = float(c0["vus_pr_scored_span"])
        by_dataset.setdefault(dataset, []).append(name)
        if ch["failed"]:
            failures.append({"file": name, "arm": "champion", "error": ch["error"]})
        if c0["failed"]:
            failures.append({"file": name, "arm": "c0_v1port", "error": c0["error"]})

    all_keys = sorted(per_file)
    scored_keys = sorted(champ_scored)
    cfg = config.nab_v2
    boot_full = paired_delta(champ_vus, c0_vus, all_keys, cfg.n_boot, cfg.bootstrap_seed)
    boot_scored = (
        paired_delta(champ_scored, c0_scored, scored_keys, cfg.n_boot, cfg.bootstrap_seed)
        if scored_keys
        else None
    )

    per_dataset: dict[str, dict[str, Any]] = {}
    for ds, ds_keys in sorted(by_dataset.items()):
        ch_m = float(np.mean([champ_vus[k] for k in ds_keys]))
        c0_m = float(np.mean([c0_vus[k] for k in ds_keys]))
        per_dataset[ds] = {
            "n_files": len(ds_keys),
            "champion_mean_vus_pr": ch_m,
            "c0_mean_vus_pr": c0_m,
            "delta": ch_m - c0_m,
        }

    artifact = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_at_utc": _utc_now_iso(),
        "champion_config_id": state["champion_config_id"],
        "champion_scorer_id": champ_scorer_id,
        "comparator": "c0_v1port",
        "source_commit": TSBAD_COMMIT,
        "tsbad_manifest_sha256": state["tsbad_manifest_sha256"],
        "n_files": len(all_keys),
        "champion_mean_vus_pr": boot_full["champion"],
        "c0_mean_vus_pr": boot_full["comparator"],
        "paired_bootstrap_full": boot_full,
        "paired_bootstrap_scored_span": boot_scored,
        "per_dataset": per_dataset,
        "failures": failures,
        "per_file": per_file,
    }
    out_path = out_dir / "tsbad_external.json"
    out_sha = _write_json(out_path, artifact)

    runtime_s = time.perf_counter() - t0
    append_read_log(
        log_path,
        {
            "read_index": 1,
            "event": "completed",
            "utc": _utc_now_iso(),
            "runtime_s": float(runtime_s),
            "artifacts": {"tsbad_external.json": out_sha},
        },
    )
    logger.info(
        "Phase D TSB-AD-U-Eva complete in %.1fs: n=%d champ VUS-PR=%.4f vs C0=%.4f (delta=%+.4f)",
        runtime_s,
        len(all_keys),
        boot_full["champion"],
        boot_full["comparator"],
        boot_full["delta"],
    )
    return artifact
