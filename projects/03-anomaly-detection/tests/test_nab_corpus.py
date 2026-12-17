"""Offline unit tests for NAB v2 corpus registry and split sealing (S1)."""

import hashlib
import json
from collections import Counter
from datetime import UTC, datetime, timedelta
from importlib import resources
from pathlib import Path

import numpy as np
import pytest
from anomaly_detection import nab_corpus
from anomaly_detection.config import AnomalyConfig
from anomaly_detection.nab import NAB_SERIES
from anomaly_detection.nab_corpus import (
    CORPUS_KEYS,
    DEV_KEYS,
    SplitIntegrityError,
    evaluable_windows,
    load_split,
    probation_rows,
    seal_split,
)
from anomaly_detection.vendor.nab_scorer import Sweeper


def _write_fixture_csv(path: Path, n_rows: int = 120, step_min: int = 5) -> None:
    start = datetime(2014, 2, 14, 0, 0, 0)
    lines = ["timestamp,value"]
    for i in range(n_rows):
        ts = (start + timedelta(minutes=step_min * i)).strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{ts},{float(i):.4f}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_corpus_has_58_keys_and_family_counts() -> None:
    assert len(CORPUS_KEYS) == 58
    assert tuple(sorted(CORPUS_KEYS)) == CORPUS_KEYS
    fam_counts = Counter(k.split("/", 1)[0] for k in CORPUS_KEYS)
    assert dict(fam_counts) == {
        "realAWSCloudwatch": 17,
        "realTweets": 10,
        "realKnownCause": 7,
        "realTraffic": 7,
        "artificialWithAnomaly": 6,
        "realAdExchange": 6,
        "artificialNoAnomaly": 5,
    }
    raw = json.loads(
        resources.files("anomaly_detection.vendor")
        .joinpath("nab_combined_windows.json")
        .read_text(encoding="utf-8")
    )
    assert set(CORPUS_KEYS) == {k[:-4] for k in raw}


def test_dev_keys_equal_v1_series() -> None:
    expected = tuple(
        sorted(f"{fam}/{name}" for fam, items in NAB_SERIES.items() for name, _ in items)
    )
    assert expected == DEV_KEYS
    assert len(DEV_KEYS) == 12
    assert set(DEV_KEYS).issubset(set(CORPUS_KEYS))


def test_probation_rows_matches_nab() -> None:
    assert probation_rows(4032) == 604
    assert probation_rows(22695) == 750
    assert probation_rows(1127) == 169
    assert probation_rows(2500) == 375
    assert probation_rows(7267) == 750
    sweeper = Sweeper(0.15)
    for n in range(10, 30000, 997):
        assert probation_rows(n) == int(sweeper._get_probationary_length(n))


def test_evaluable_windows_drop_clip_keep() -> None:
    first_scored = np.datetime64("2014-02-15T12:00:00")
    windows = [
        ["2014-02-14 00:00:00.000000", "2014-02-15 11:55:00.000000"],  # dropped
        ["2014-02-15 11:00:00.000000", "2014-02-15 13:00:00.000000"],  # clipped
        ["2014-02-15 12:00:00.000000", "2014-02-15 14:00:00.000000"],  # kept (exact boundary)
        ["2014-02-16 00:00:00.000000", "2014-02-16 02:00:00.000000"],  # kept
    ]
    kept, n_dropped, n_clipped = evaluable_windows(windows, first_scored)
    assert n_dropped == 1
    assert n_clipped == 1
    assert len(kept) == 3
    assert kept[0] == ["2014-02-15 12:00:00.000000", "2014-02-15 13:00:00.000000"]
    assert kept[1] == windows[2]
    assert kept[2] == windows[3]


def test_seal_split_writes_manifest_and_sha_and_refuses_overwrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture_dir = tmp_path / "fixtures"
    fixture_paths: dict[str, Path] = {}
    fixture_pins: dict[str, str] = {}
    for idx, key in enumerate(CORPUS_KEYS):
        family, name = key.split("/", 1)
        p = fixture_dir / f"{family}__{name}.csv"
        _write_fixture_csv(p, n_rows=100 + (idx % 5) * 10)
        fixture_paths[key] = p
        if key in DEV_KEYS:
            fixture_pins[key] = hashlib.sha256(p.read_bytes()).hexdigest()

    monkeypatch.setattr(nab_corpus, "_DEV_PINS", fixture_pins)
    monkeypatch.setattr(
        nab_corpus,
        "_verify_pinned_remote_labels",
        lambda _cfg: tmp_path / "combined_windows.json",
    )
    monkeypatch.setattr(
        nab_corpus,
        "fetch_corpus_series",
        lambda _cfg, key, expected_sha256: fixture_paths[key],
    )

    now = datetime(2026, 12, 18, 9, 0, 0, tzinfo=UTC)
    cfg1 = AnomalyConfig(
        data_dir=str(tmp_path / "data1"),
        reports_dir=str(tmp_path / "reports1"),
        nab_v2={"split_manifest": str(tmp_path / "m1" / "nab_v2_split.json")},  # type: ignore[arg-type]
    )
    manifest = seal_split(cfg1, now)

    expected_top_keys = {
        "schema_version",
        "protocol_id",
        "sealed_at_utc",
        "rule",
        "source",
        "probation",
        "window_rule",
        "refit_rule",
        "counts",
        "series",
    }
    assert set(manifest) == expected_top_keys
    assert manifest["schema_version"] == 1
    assert manifest["protocol_id"] == "nab_v2"
    assert manifest["sealed_at_utc"] == "2026-12-18T09:00:00Z"
    assert len(manifest["series"]) == 58
    assert manifest["counts"]["dev"]["series"] == 12
    assert manifest["counts"]["sealed"]["series"] == 46

    manifest_path = cfg1.nab_v2_split_path
    sha_path = manifest_path.with_suffix(".sha256")
    raw1 = manifest_path.read_bytes()
    expected_sha = hashlib.sha256(raw1).hexdigest()
    assert sha_path.read_text(encoding="utf-8") == f"{expected_sha}  {manifest_path.name}\n"

    # Second call refuses to overwrite
    with pytest.raises(FileExistsError):
        seal_split(cfg1, now)

    # Identical inputs + now_utc produce byte-identical manifest
    cfg2 = AnomalyConfig(
        data_dir=str(tmp_path / "data2"),
        reports_dir=str(tmp_path / "reports2"),
        nab_v2={"split_manifest": str(tmp_path / "m2" / "nab_v2_split.json")},  # type: ignore[arg-type]
    )
    seal_split(cfg2, now)
    assert cfg2.nab_v2_split_path.read_bytes() == raw1

    # load_split validates successfully
    loaded = load_split(cfg1)
    assert loaded == manifest


def test_seal_rejects_dev_hash_mismatch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fixture_dir = tmp_path / "fixtures"
    fixture_paths: dict[str, Path] = {}
    for key in CORPUS_KEYS:
        family, name = key.split("/", 1)
        p = fixture_dir / f"{family}__{name}.csv"
        _write_fixture_csv(p, n_rows=100)
        fixture_paths[key] = p

    # Leave real _DEV_PINS intact so synthetic DEV CSVs will mismatch
    monkeypatch.setattr(
        nab_corpus,
        "_verify_pinned_remote_labels",
        lambda _cfg: tmp_path / "combined_windows.json",
    )
    monkeypatch.setattr(
        nab_corpus,
        "fetch_corpus_series",
        lambda _cfg, key, expected_sha256: fixture_paths[key],
    )
    cfg = AnomalyConfig(
        data_dir=str(tmp_path / "data"),
        reports_dir=str(tmp_path / "reports"),
        nab_v2={"split_manifest": str(tmp_path / "m" / "nab_v2_split.json")},  # type: ignore[arg-type]
    )
    with pytest.raises(SplitIntegrityError, match="DEV series checksum mismatch"):
        seal_split(cfg, datetime(2026, 12, 18, 9, 0, 0, tzinfo=UTC))


def test_load_split_detects_tamper(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fixture_dir = tmp_path / "fixtures"
    fixture_paths: dict[str, Path] = {}
    fixture_pins: dict[str, str] = {}
    for key in CORPUS_KEYS:
        family, name = key.split("/", 1)
        p = fixture_dir / f"{family}__{name}.csv"
        _write_fixture_csv(p, n_rows=100)
        fixture_paths[key] = p
        if key in DEV_KEYS:
            fixture_pins[key] = hashlib.sha256(p.read_bytes()).hexdigest()

    monkeypatch.setattr(nab_corpus, "_DEV_PINS", fixture_pins)
    monkeypatch.setattr(
        nab_corpus,
        "_verify_pinned_remote_labels",
        lambda _cfg: tmp_path / "combined_windows.json",
    )
    monkeypatch.setattr(
        nab_corpus,
        "fetch_corpus_series",
        lambda _cfg, key, expected_sha256: fixture_paths[key],
    )

    cfg = AnomalyConfig(
        data_dir=str(tmp_path / "data"),
        reports_dir=str(tmp_path / "reports"),
        nab_v2={"split_manifest": str(tmp_path / "m" / "nab_v2_split.json")},  # type: ignore[arg-type]
    )
    seal_split(cfg, datetime(2026, 12, 18, 9, 0, 0, tzinfo=UTC))

    raw = bytearray(cfg.nab_v2_split_path.read_bytes())
    raw[-2] = ord(" ") if raw[-2] != ord(" ") else ord("\t")
    cfg.nab_v2_split_path.write_bytes(bytes(raw))

    with pytest.raises(SplitIntegrityError, match="sha256 mismatch"):
        load_split(cfg)
