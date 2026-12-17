"""NAB v2 corpus registry, split sealing, and strict DEV/SEALED isolation.

This module is the single authorized reader of NAB label windows for the
``nab_v2`` protocol. It pins all 58 series from ``numenta/NAB`` at commit
``ea702d75cc2258d9d7dd35ca8e5e2539d71f3140`` and enforces the D1=B split:

- ``DEV`` (12 series): the 12 series already consumed by protocol v1
  (``anomaly_detection.nab.NAB_SERIES``).
- ``SEALED`` (46 series): the remaining 46 series under ``data/`` in NAB.
"""

import hashlib
import json
from datetime import UTC, datetime
from importlib import resources
from math import floor
from pathlib import Path
from typing import Any, Final, final

import numpy as np
import polars as pl
from portfolio_core.io import fetch, sha256_of
from portfolio_core.logging import get_logger

from anomaly_detection.config import AnomalyConfig
from anomaly_detection.nab import NAB_LABELS_SHA256, NAB_SERIES, parse_series_csv

logger = get_logger(__name__)

NAB_REPO_URL: Final[str] = "https://github.com/numenta/NAB"
NAB_COMMIT: Final[str] = "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140"
NAB_RAW_PINNED: Final[str] = f"https://raw.githubusercontent.com/numenta/NAB/{NAB_COMMIT}"
VENDORED_LABELS_REL: Final[str] = "src/anomaly_detection/vendor/nab_combined_windows.json"

CORPUS_KEYS: Final[tuple[str, ...]] = (
    "artificialNoAnomaly/art_daily_no_noise",
    "artificialNoAnomaly/art_daily_perfect_square_wave",
    "artificialNoAnomaly/art_daily_small_noise",
    "artificialNoAnomaly/art_flatline",
    "artificialNoAnomaly/art_noisy",
    "artificialWithAnomaly/art_daily_flatmiddle",
    "artificialWithAnomaly/art_daily_jumpsdown",
    "artificialWithAnomaly/art_daily_jumpsup",
    "artificialWithAnomaly/art_daily_nojump",
    "artificialWithAnomaly/art_increase_spike_density",
    "artificialWithAnomaly/art_load_balancer_spikes",
    "realAWSCloudwatch/ec2_cpu_utilization_24ae8d",
    "realAWSCloudwatch/ec2_cpu_utilization_53ea38",
    "realAWSCloudwatch/ec2_cpu_utilization_5f5533",
    "realAWSCloudwatch/ec2_cpu_utilization_77c1ca",
    "realAWSCloudwatch/ec2_cpu_utilization_825cc2",
    "realAWSCloudwatch/ec2_cpu_utilization_ac20cd",
    "realAWSCloudwatch/ec2_cpu_utilization_c6585a",
    "realAWSCloudwatch/ec2_cpu_utilization_fe7f93",
    "realAWSCloudwatch/ec2_disk_write_bytes_1ef3de",
    "realAWSCloudwatch/ec2_disk_write_bytes_c0d644",
    "realAWSCloudwatch/ec2_network_in_257a54",
    "realAWSCloudwatch/ec2_network_in_5abac7",
    "realAWSCloudwatch/elb_request_count_8c0756",
    "realAWSCloudwatch/grok_asg_anomaly",
    "realAWSCloudwatch/iio_us-east-1_i-a2eb1cd9_NetworkIn",
    "realAWSCloudwatch/rds_cpu_utilization_cc0c53",
    "realAWSCloudwatch/rds_cpu_utilization_e47b3b",
    "realAdExchange/exchange-2_cpc_results",
    "realAdExchange/exchange-2_cpm_results",
    "realAdExchange/exchange-3_cpc_results",
    "realAdExchange/exchange-3_cpm_results",
    "realAdExchange/exchange-4_cpc_results",
    "realAdExchange/exchange-4_cpm_results",
    "realKnownCause/ambient_temperature_system_failure",
    "realKnownCause/cpu_utilization_asg_misconfiguration",
    "realKnownCause/ec2_request_latency_system_failure",
    "realKnownCause/machine_temperature_system_failure",
    "realKnownCause/nyc_taxi",
    "realKnownCause/rogue_agent_key_hold",
    "realKnownCause/rogue_agent_key_updown",
    "realTraffic/TravelTime_387",
    "realTraffic/TravelTime_451",
    "realTraffic/occupancy_6005",
    "realTraffic/occupancy_t4013",
    "realTraffic/speed_6005",
    "realTraffic/speed_7578",
    "realTraffic/speed_t4013",
    "realTweets/Twitter_volume_AAPL",
    "realTweets/Twitter_volume_AMZN",
    "realTweets/Twitter_volume_CRM",
    "realTweets/Twitter_volume_CVS",
    "realTweets/Twitter_volume_FB",
    "realTweets/Twitter_volume_GOOG",
    "realTweets/Twitter_volume_IBM",
    "realTweets/Twitter_volume_KO",
    "realTweets/Twitter_volume_PFE",
    "realTweets/Twitter_volume_UPS",
)

DEV_KEYS: Final[tuple[str, ...]] = tuple(
    sorted(f"{fam}/{name}" for fam, items in NAB_SERIES.items() for name, _ in items)
)

_DEV_PINS: Final[dict[str, str]] = {
    f"{fam}/{name}": sha for fam, items in NAB_SERIES.items() for name, sha in items
}


class SealedAccessError(RuntimeError):
    """Raised when unguarded or DEV-only code attempts to access SEALED data."""


class SplitIntegrityError(RuntimeError):
    """Raised when the sealed split manifest fails hash or structural integrity checks."""


def _split_sha_path(manifest_path: Path) -> Path:
    return manifest_path.with_suffix(".sha256")


def _series_cache_path(config: AnomalyConfig, key: str) -> Path:
    family, name = key.split("/", 1)
    return config.data_path / "nab_v2" / f"{family}__{name}.csv"


def _series_url(key: str, commit: str = NAB_COMMIT) -> str:
    return f"https://raw.githubusercontent.com/numenta/NAB/{commit}/data/{key}.csv"


def _read_label_file() -> dict[str, list[list[str]]]:
    """Read and checksum-verify the vendored NAB combined_windows.json."""
    label_res = resources.files("anomaly_detection.vendor").joinpath("nab_combined_windows.json")
    raw = label_res.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != NAB_LABELS_SHA256:
        raise SplitIntegrityError(
            f"vendored labels sha256 mismatch: expected {NAB_LABELS_SHA256}, got {actual}"
        )
    parsed: dict[str, list[list[str]]] = json.loads(raw.decode("utf-8"))
    return {(k[:-4] if k.endswith(".csv") else k): windows for k, windows in parsed.items()}


def _verify_pinned_remote_labels(config: AnomalyConfig) -> Path:
    """Fetch and verify labels/combined_windows.json at the pinned NAB commit."""
    commit = config.nab_v2.nab_commit
    url = f"https://raw.githubusercontent.com/numenta/NAB/{commit}/labels/combined_windows.json"
    dest = config.data_path / "nab_v2" / "combined_windows.json"
    return fetch(url, dest, expected_sha256=NAB_LABELS_SHA256)


def probation_rows(n: int, percent: float = 0.15, cap: int = 750) -> int:
    """Return NAB probationary row count: ``min(floor(percent * n), cap)``.

    With the default ``percent=0.15, cap=750``, this matches upstream
    ``Sweeper._getProbationaryLength`` (``min(floor(0.15 * n), 0.15 * 5000)``).
    """
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    return int(min(floor(percent * n), cap))


def _format_window_ts(ts: np.datetime64) -> str:
    """Format a numpy datetime64 as NAB's microsecond timestamp string."""
    ts_us = ts.astype("datetime64[us]").item()
    if isinstance(ts_us, datetime):
        return ts_us.isoformat(sep=" ", timespec="microseconds")
    raise TypeError(f"expected datetime64 timestamp, got {type(ts_us)!r}")


def _format_iso_seconds(ts: datetime) -> str:
    return ts.isoformat(timespec="seconds")


def evaluable_windows(
    windows: list[list[str]],
    first_scored: np.datetime64,
) -> tuple[list[list[str]], int, int]:
    """Filter and clip anomaly windows against ``first_scored`` (lead = 0).

    Returns ``(kept_windows, n_dropped, n_clipped)``:
    - windows ending strictly before ``first_scored`` are dropped;
    - windows straddling ``first_scored`` have their start clipped to ``first_scored``;
    - windows starting on or after ``first_scored`` are kept unchanged.
    """
    kept: list[list[str]] = []
    n_dropped = 0
    n_clipped = 0
    first_ns = first_scored.astype("datetime64[ns]")
    for start_s, end_s in windows:
        start_ns = np.datetime64(datetime.fromisoformat(start_s), "ns")
        end_ns = np.datetime64(datetime.fromisoformat(end_s), "ns")
        if end_ns < first_ns:
            n_dropped += 1
        elif start_ns < first_ns:
            n_clipped += 1
            kept.append([_format_window_ts(first_ns), end_s])
        else:
            kept.append([start_s, end_s])
    return kept, n_dropped, n_clipped


def fetch_corpus_series(
    config: AnomalyConfig,
    key: str,
    expected_sha256: str | None,
) -> Path:
    """Fetch one NAB series CSV from the pinned commit into ``data/nab_v2/``."""
    if key not in CORPUS_KEYS:
        raise KeyError(f"unknown NAB corpus key: {key!r}")
    url = _series_url(key, commit=config.nab_v2.nab_commit)
    dest = _series_cache_path(config, key)
    return fetch(url, dest, expected_sha256=expected_sha256)


def seal_split(config: AnomalyConfig, now_utc: datetime) -> dict[str, Any]:
    """Fetch all 58 pinned NAB CSVs and write the immutable split manifest + .sha256.

    Refuses with ``FileExistsError`` if the manifest already exists.
    Verifies the vendored and pinned-commit labels hash and all 12 DEV CSV pins.
    """
    manifest_path = config.nab_v2_split_path
    sha_path = _split_sha_path(manifest_path)
    if manifest_path.exists():
        raise FileExistsError(f"split manifest already exists and is immutable: {manifest_path}")

    labels = _read_label_file()
    if set(labels) != set(CORPUS_KEYS):
        raise SplitIntegrityError(
            f"vendored labels keys ({len(labels)}) do not match CORPUS_KEYS ({len(CORPUS_KEYS)})"
        )
    _verify_pinned_remote_labels(config)

    cfg = config.nab_v2
    series_entries: list[dict[str, Any]] = []
    counts: dict[str, dict[str, int]] = {
        "dev": {
            "series": 0,
            "series_with_windows": 0,
            "windows_total": 0,
            "windows_kept": 0,
            "windows_clipped": 0,
            "windows_dropped": 0,
        },
        "sealed": {
            "series": 0,
            "series_with_windows": 0,
            "windows_total": 0,
            "windows_kept": 0,
            "windows_clipped": 0,
            "windows_dropped": 0,
        },
    }

    dev_set = set(DEV_KEYS)
    for key in CORPUS_KEYS:
        role = "dev" if key in dev_set else "sealed"
        family, name = key.split("/", 1)
        expected_pin = _DEV_PINS.get(key)
        csv_path = fetch_corpus_series(config, key, expected_sha256=expected_pin)
        actual_sha = sha256_of(csv_path)
        if expected_pin is not None and actual_sha != expected_pin.lower():
            raise SplitIntegrityError(
                f"DEV series checksum mismatch for {key}: expected {expected_pin}, got {actual_sha}"
            )

        df = parse_series_csv(csv_path).sort("timestamp", maintain_order=True)
        n_rows = df.height
        if n_rows < 2:
            raise SplitIntegrityError(f"series {key} has too few rows: {n_rows}")

        ts_col = df["timestamp"].to_list()
        ts_np = df["timestamp"].to_numpy().astype("datetime64[ns]")
        diffs_s = np.diff(ts_np).astype("timedelta64[s]").astype(np.float64)
        med_s = float(np.median(diffs_s))
        median_step_s: int | float = int(med_s) if med_s.is_integer() else med_s

        p_rows = probation_rows(n_rows, percent=cfg.probation_percent, cap=cfg.probation_cap_rows)
        first_scored_dt = ts_col[p_rows]
        first_scored_np = ts_np[p_rows]

        raw_windows = labels[key]
        kept, n_dropped, n_clipped = evaluable_windows(raw_windows, first_scored_np)

        bucket = counts[role]
        bucket["series"] += 1
        if kept:
            bucket["series_with_windows"] += 1
        bucket["windows_total"] += len(raw_windows)
        bucket["windows_kept"] += len(kept)
        bucket["windows_clipped"] += n_clipped
        bucket["windows_dropped"] += n_dropped

        series_entries.append(
            {
                "key": key,
                "role": role,
                "family": family,
                "name": name,
                "url": _series_url(key, commit=cfg.nab_commit),
                "sha256": actual_sha,
                "n_rows": n_rows,
                "first_ts": _format_iso_seconds(ts_col[0]),
                "last_ts": _format_iso_seconds(ts_col[-1]),
                "median_step_s": median_step_s,
                "probation_rows": p_rows,
                "first_scored_ts": _format_iso_seconds(first_scored_dt),
                "n_windows_total": len(raw_windows),
                "n_windows_kept": len(kept),
                "n_windows_clipped": n_clipped,
                "n_windows_dropped": n_dropped,
            }
        )

    sealed_at = now_utc.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "sealed_at_utc": sealed_at,
        "rule": (
            "DEV = the 12 series consumed by protocol v1 (anomaly_detection.nab.NAB_SERIES); "
            "SEALED = the other 46 series under data/ of numenta/NAB at the pinned commit. "
            "Assignment is by name, fixed before any v2 detector exists."
        ),
        "source": {
            "repo": NAB_REPO_URL,
            "commit": cfg.nab_commit,
            "labels_path": "labels/combined_windows.json",
            "labels_sha256": NAB_LABELS_SHA256,
            "vendored_labels_path": VENDORED_LABELS_REL,
        },
        "probation": {
            "percent": cfg.probation_percent,
            "cap_rows": cfg.probation_cap_rows,
            "rule": "min(floor(0.15*n), 0.15*5000) rows (NAB Sweeper._getProbationaryLength)",
        },
        "window_rule": (
            "drop windows ending before ts[probation]; "
            "clip windows straddling it to ts[probation]; keep the rest; lead 0"
        ),
        "refit_rule": (
            "r_0 = probation; r_k = probation + k*ceil(0.10*n) while < n; "
            f"fit rows [max(0, r_k-{cfg.max_fit_rows}), r_k)"
        ),
        "counts": counts,
        "series": series_entries,
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    manifest_path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    sha_path.write_text(f"{digest}  {manifest_path.name}\n", encoding="utf-8")
    logger.info("sealed nab_v2 split manifest (%s) sha256=%s", manifest_path, digest)
    return manifest


def load_split(config: AnomalyConfig) -> dict[str, Any]:
    """Load and verify the sealed split manifest against its ``.sha256`` sidecar."""
    manifest_path = config.nab_v2_split_path
    sha_path = _split_sha_path(manifest_path)
    if not manifest_path.exists() or not sha_path.exists():
        raise SplitIntegrityError(
            f"missing split manifest or sha256 sidecar: {manifest_path} / {sha_path}"
        )
    raw = manifest_path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    expected_line = sha_path.read_text(encoding="utf-8").strip()
    expected = expected_line.split()[0] if expected_line else ""
    if actual != expected:
        raise SplitIntegrityError(
            f"split manifest sha256 mismatch: expected {expected}, got {actual}"
        )
    data: dict[str, Any] = json.loads(raw.decode("utf-8"))
    return data


_TOKEN_SENTINEL: Final[object] = object()


@final
class SealedReadToken:
    """Capability token granting guarded access to SEALED frames and labels.

    Direct construction raises ``TypeError``; only :func:`_issue_token` (called
    by ``nab_v2_sealed`` after all preconditions and read-log writes succeed)
    may mint a token.
    """

    def __init__(self, _sentinel: object = None) -> None:
        if _sentinel is not _TOKEN_SENTINEL:
            raise TypeError(
                "SealedReadToken cannot be constructed directly; "
                "use _issue_token() via nab_v2_sealed"
            )


def _issue_token(guard_state: object) -> SealedReadToken:
    """Mint a :class:`SealedReadToken` after precondition verification."""
    if guard_state is None:
        raise SealedAccessError("guard_state is required to issue a SealedReadToken")
    return SealedReadToken(_TOKEN_SENTINEL)


def _split_index(split: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {entry["key"]: entry for entry in split["series"]}


def load_dev_frame(config: AnomalyConfig, split: dict[str, Any], key: str) -> pl.DataFrame:
    """Load one DEV series CSV verified against the sealed split manifest."""
    if key not in DEV_KEYS:
        raise SealedAccessError(f"refusing DEV load for non-DEV key: {key!r}")
    by_key = _split_index(split)
    entry = by_key.get(key)
    if entry is None or entry.get("role") != "dev":
        raise SealedAccessError(f"key {key!r} is not marked role='dev' in split manifest")
    path = fetch_corpus_series(config, key, expected_sha256=entry["sha256"])
    return parse_series_csv(path).sort("timestamp", maintain_order=True)


def load_dev_labels(
    config: AnomalyConfig,
    split: dict[str, Any],
    *,
    clip: bool = True,
) -> dict[str, list[list[str]]]:
    """Load evaluable anomaly windows for the 12 DEV series only."""
    _ = config
    manifest_dev = {entry["key"] for entry in split["series"] if entry.get("role") == "dev"}
    if manifest_dev != set(DEV_KEYS):
        raise SealedAccessError(
            "split manifest DEV keys do not match canonical DEV_KEYS; refusing label load"
        )
    by_key = _split_index(split)
    raw = _read_label_file()
    out: dict[str, list[list[str]]] = {}
    for key in DEV_KEYS:
        windows = raw[key]
        if clip:
            first_scored = np.datetime64(by_key[key]["first_scored_ts"], "ns")
            kept, _, _ = evaluable_windows(windows, first_scored)
            out[key] = kept
        else:
            out[key] = [list(w) for w in windows]
    return out


def load_sealed_frame(
    token: SealedReadToken,
    config: AnomalyConfig,
    split: dict[str, Any],
    key: str,
) -> pl.DataFrame:
    """Load one SEALED series CSV using an authorized :class:`SealedReadToken`."""
    if not isinstance(token, SealedReadToken):
        raise SealedAccessError("valid SealedReadToken required to load SEALED frames")
    if key in DEV_KEYS or key not in CORPUS_KEYS:
        raise SealedAccessError(f"refusing SEALED load for non-SEALED key: {key!r}")
    by_key = _split_index(split)
    entry = by_key.get(key)
    if entry is None or entry.get("role") != "sealed":
        raise SealedAccessError(f"key {key!r} is not marked role='sealed' in split manifest")
    path = fetch_corpus_series(config, key, expected_sha256=entry["sha256"])
    return parse_series_csv(path).sort("timestamp", maintain_order=True)


def load_sealed_labels(
    token: SealedReadToken,
    config: AnomalyConfig,
    split: dict[str, Any],
    *,
    clip: bool = True,
) -> dict[str, list[list[str]]]:
    """Load evaluable anomaly windows for the 46 SEALED series only."""
    _ = config
    if not isinstance(token, SealedReadToken):
        raise SealedAccessError("valid SealedReadToken required to load SEALED labels")
    expected_sealed = set(CORPUS_KEYS) - set(DEV_KEYS)
    manifest_sealed = {entry["key"] for entry in split["series"] if entry.get("role") == "sealed"}
    if manifest_sealed != expected_sealed:
        raise SealedAccessError(
            "split manifest SEALED keys do not match canonical SEALED corpus; refusing label load"
        )
    by_key = _split_index(split)
    raw = _read_label_file()
    out: dict[str, list[list[str]]] = {}
    for key in sorted(expected_sealed):
        windows = raw[key]
        if clip:
            first_scored = np.datetime64(by_key[key]["first_scored_ts"], "ns")
            kept, _, _ = evaluable_windows(windows, first_scored)
            out[key] = kept
        else:
            out[key] = [list(w) for w in windows]
    return out
