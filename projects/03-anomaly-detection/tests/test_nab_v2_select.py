"""Offline unit tests for NAB v2 DEV grid selection, CV, G0, R12, and champion manifest."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from anomaly_detection import nab_corpus, nab_v2_select
from anomaly_detection.config import AnomalyConfig, NabV2Config
from anomaly_detection.nab_corpus import CORPUS_KEYS, DEV_KEYS, seal_split
from anomaly_detection.nab_v2_select import (
    GRID,
    config_id,
    fold_of,
    g0,
    r12_flags,
    run_nab_v2_dev,
    select,
)
from anomaly_detection.ts_detectors import COMPARATORS


class _FakeGit:
    def __init__(self, clean: bool = True) -> None:
        self.clean = clean

    def is_tracked_and_clean(self, path: Path) -> bool:
        _ = path
        return self.clean

    def last_commit_utc(self, path: Path) -> datetime:
        _ = path
        return datetime(2026, 12, 17, 10, 0, 0, tzinfo=UTC)

    def first_commit_utc(self, path: Path) -> datetime:
        _ = path
        return datetime(2026, 12, 17, 10, 0, 0, tzinfo=UTC)

    def head_sha(self) -> str:
        return "a" * 40


def test_grid_is_288_and_291_evaluated() -> None:
    assert len(GRID) == 288
    assert len(COMPARATORS) == 3
    ids = [config_id(s, p) for s, p in GRID] + [config_id(c, None) for c in COMPARATORS]
    assert len(ids) == 291
    assert len(set(ids)) == 291


def test_fold_assignment_deterministic() -> None:
    f1 = fold_of(DEV_KEYS, 4)
    f2 = fold_of(list(reversed(DEV_KEYS)), 4)
    assert f1 == f2
    counts = {fold: sum(1 for v in f1.values() if v == fold) for fold in range(4)}
    assert counts == {0: 3, 1: 3, 2: 3, 3: 3}


def test_selection_rule_near_tie_then_fp_then_vus_then_index() -> None:
    keys = ["a/s1", "a/s2"]

    def _entry(f1: float, fp: float, vus: float) -> dict[str, dict[str, float]]:
        return {
            k: {
                "n_windows": 1,
                "detected": 1,
                "pages": 1,
                "false_pages": 0,
                "range_precision": f1,
                "range_recall": f1,
                "range_f1": f1,
                "false_pages_per_week": fp,
                "vus_pr": vus,
            }
            for k in keys
        }

    c0 = config_id(*GRID[0])
    c1 = config_id(*GRID[1])
    c2 = config_id(*GRID[2])
    c3 = config_id(*GRID[3])
    c4 = config_id(*GRID[4])

    # c0 has highest F (0.600) but higher FP (2.0)
    # c1, c2, c3 are within 0.01 near-tie (0.592..0.595) with tied min FP (1.0)
    # c2 and c3 tie on max VUS (0.55) -> c2 wins by lower grid index
    # c4 is outside near-tie (0.580)
    table = {
        c0: _entry(0.600, 2.0, 0.90),
        c1: _entry(0.595, 1.0, 0.40),
        c2: _entry(0.593, 1.0, 0.55),
        c3: _entry(0.594, 1.0, 0.55),
        c4: _entry(0.580, 0.1, 0.99),
    }
    trace = select(table, keys, near_tie=0.01)
    assert trace["Fmax"] == pytest.approx(0.600)
    assert trace["admissible"] == [c0, c1, c2, c3, c4]
    assert trace["candidates"] == [c0, c1, c2, c3]
    assert trace["after_fp"] == [c1, c2, c3]
    assert trace["after_vus"] == [c2, c3]
    assert trace["champion"] == c2


def test_selection_admissibility_filters_before_ranking() -> None:
    keys = ["a/s1", "a/s2"]

    def _entry(f1: float, fp: float, rec: float, vus: float) -> dict[str, dict[str, float]]:
        return {
            k: {
                "n_windows": 1,
                "detected": 1,
                "pages": 1,
                "false_pages": 0,
                "range_precision": f1,
                "range_recall": rec,
                "range_f1": f1,
                "false_pages_per_week": fp,
                "vus_pr": vus,
            }
            for k in keys
        }

    c0_rows = _entry(0.25, 2.0, 0.70, 0.35)
    c_high_f_bad_vus = config_id(*GRID[0])
    c_bad_fp = config_id(*GRID[1])
    c_bad_rec = config_id(*GRID[2])
    c_admissible = config_id(*GRID[3])

    table = {
        c_high_f_bad_vus: _entry(0.55, 0.5, 0.70, 0.28),  # VUS 0.28 < 0.35 - 0.02 -> filtered
        c_bad_fp: _entry(0.52, 2.5, 0.70, 0.36),  # FP 2.5 > 2.0 -> filtered
        c_bad_rec: _entry(0.51, 0.5, 0.60, 0.36),  # recall 0.60 < 0.70 - 0.05 -> filtered
        c_admissible: _entry(0.47, 0.8, 0.68, 0.35),  # passes G3/G4/G5 analogues
    }
    trace = select(table, keys, near_tie=0.01, comparator_rows=c0_rows)
    assert trace["admissible"] == [c_admissible]
    assert trace["Fmax"] == pytest.approx(0.47)
    assert trace["champion"] == c_admissible

    # Empty admissible set returns champion = None
    trace_none = select({c_high_f_bad_vus: table[c_high_f_bad_vus]}, keys, 0.01, c0_rows)
    assert trace_none["admissible"] == []
    assert trace_none["champion"] is None


def test_g0_extended_conjuncts() -> None:
    c0 = {"F": 0.30, "FP_per_week": 2.0, "recall": 0.70, "VUS": 0.35, "precision": 0.20}
    good = {"F": 0.48, "FP_per_week": 0.8, "recall": 0.68, "VUS": 0.35, "precision": 0.45}
    assert g0(good, c0, random_p97_5=0.10)["pass"] is True
    assert g0(None, c0, random_p97_5=0.10)["pass"] is False

    # Each conjunct fails in isolation
    assert g0({**good, "F": 0.30}, c0, random_p97_5=0.10)["pass"] is False
    assert g0({**good, "FP_per_week": 2.1}, c0, random_p97_5=0.10)["pass"] is False
    assert g0({**good, "recall": 0.64}, c0, random_p97_5=0.10)["pass"] is False
    assert g0({**good, "VUS": 0.32}, c0, random_p97_5=0.10)["pass"] is False
    assert g0({**good, "precision": 0.10}, c0, random_p97_5=0.10)["pass"] is False


def test_g0_and_r12_flags() -> None:
    c0 = {"F": 0.50, "FP_per_week": 1.0, "recall": 0.70, "VUS": 0.40, "precision": 0.30}
    good = {"F": 0.65, "FP_per_week": 0.8, "recall": 0.68, "VUS": 0.55, "precision": 0.50}
    cv_ok = {"in_sample_F_mean": 0.65, "held_out_F_mean": 0.60}

    assert g0(good, c0)["pass"] is True
    assert g0({**good, "F": 0.50}, c0)["pass"] is False
    assert g0({**good, "FP_per_week": 1.1}, c0)["pass"] is False
    assert r12_flags(good, c0, cv_ok) == []

    # Trigger each R12 flag in isolation
    assert len(r12_flags({"F": 0.90, "VUS": 0.50}, {"F": 0.70}, cv_ok)) == 1
    assert len(r12_flags({"F": 0.60, "VUS": 0.85}, c0, cv_ok)) == 1
    assert len(r12_flags({"F": 0.81, "VUS": 0.50}, c0, cv_ok)) == 1
    cv_bad = {"in_sample_F_mean": 0.60, "held_out_F_mean": 0.66}
    assert len(r12_flags(good, c0, cv_bad)) == 1


def _write_synthetic_nab_fixture(path: Path, n_rows: int = 160) -> None:
    start = datetime(2014, 2, 14, 0, 0, 0)
    lines = ["timestamp,value"]
    for i in range(n_rows):
        ts = (start + timedelta(minutes=60 * i)).strftime("%Y-%m-%d %H:%M:%S")
        val = 10.0 + (2.0 if i % 24 < 12 else -2.0) + (5.0 if i == 120 else 0.0)
        lines.append(f"{ts},{val:.4f}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_champion_manifest_schema_and_sha(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fixture_dir = tmp_path / "fixtures"
    fixture_paths: dict[str, Path] = {}
    fixture_pins: dict[str, str] = {}
    for key in CORPUS_KEYS:
        fam, name = key.split("/", 1)
        p = fixture_dir / f"{fam}__{name}.csv"
        _write_synthetic_nab_fixture(p, n_rows=160)
        fixture_paths[key] = p
        if key in DEV_KEYS:
            fixture_pins[key] = hashlib.sha256(p.read_bytes()).hexdigest()

    fake_labels = {
        key: [["2014-02-18 22:00:00.000000", "2014-02-19 04:00:00.000000"]] for key in CORPUS_KEYS
    }
    monkeypatch.setattr(nab_corpus, "_DEV_PINS", fixture_pins)
    monkeypatch.setattr(nab_corpus, "_read_label_file", lambda: fake_labels)
    monkeypatch.setattr(
        nab_corpus, "_verify_pinned_remote_labels", lambda _cfg: tmp_path / "cw.json"
    )
    monkeypatch.setattr(
        nab_corpus,
        "fetch_corpus_series",
        lambda _cfg, key, expected_sha256: fixture_paths[key],
    )

    cfg = AnomalyConfig(
        n_estimators=10,
        data_dir=str(tmp_path / "data"),
        reports_dir=str(tmp_path / "reports"),
        nab_v2=NabV2Config(
            split_manifest=str(tmp_path / "manifests" / "nab_v2_split.json"),
            if_n_estimators=10,
            vus_max_buffer=4,
            vus_buffer_step=2,
            vus_n_thresholds=10,
            n_boot=50,
            random_band_seeds=4,
            n_jobs=1,
        ),
    )
    seal_split(cfg, datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC))

    # Fast single-process run for unit test
    monkeypatch.setattr(nab_v2_select, "CANDIDATE_SCORERS", ("c1z_k3",))
    monkeypatch.setattr(
        nab_v2_select, "GRID", tuple(("c1z_k3", p) for p in nab_v2_select.PAGING_GRID[:2])
    )

    run_nab_v2_dev(cfg, n_jobs=1, git=_FakeGit(clean=True))  # type: ignore[arg-type]

    man_path = cfg.nab_v2_reports_path / "champion_manifest.json"
    sha_path = cfg.nab_v2_reports_path / "champion_manifest.sha256"
    assert man_path.exists() and sha_path.exists()
    raw = man_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha_path.read_text(encoding="utf-8").split()[0]
    man = json.loads(raw.decode("utf-8"))
    for req_key in (
        "schema_version",
        "protocol_id",
        "frozen_at_utc",
        "git_head_at_freeze",
        "scoring_core_sha256",
        "split_manifest_sha256",
        "selection",
        "champion",
        "comparators",
        "gates",
        "nab_official",
        "environment",
    ):
        assert req_key in man
    assert "rule_revision" in man["selection"]
    assert "r12_flags" in man["selection"]
    assert "r12_waiver" in man["selection"]
    sel_doc = json.loads((cfg.nab_v2_reports_path / "dev_selection.json").read_text("utf-8"))
    assert "dev_runs_started" in sel_doc["run_count_disclosure"]
    assert "admissible" in sel_doc["selection_trace"]
    base_doc = json.loads((cfg.nab_v2_reports_path / "dev_baselines.json").read_text("utf-8"))
    assert "c0_with_champion_paging" in base_doc
    assert "random_band_champion_paging" in base_doc

    # Refusal when sealed_read_log.json exists
    (cfg.nab_v2_reports_path / "sealed_read_log.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="R7"):
        run_nab_v2_dev(cfg, n_jobs=1, git=_FakeGit(clean=True))  # type: ignore[arg-type]
