"""Offline unit tests for Phase D TSB-AD-U-Eva external check."""

import json
from pathlib import Path

import numpy as np
import pytest
from anomaly_detection import nab_v2_tsbad
from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig, NabV2Config
from anomaly_detection.nab_v2_sealed import GuardError, append_read_log
from anomaly_detection.nab_v2_select import scoring_core_sha256
from anomaly_detection.nab_v2_tsbad import (
    build_tsbad_context,
    is_nab_filename,
    parse_dataset_name,
    parse_tr_prefix,
    period_to_step_seconds,
    score_tsbad_series,
    verify_tsbad_preconditions,
)


class _FakeGit:
    def __init__(self, clean: bool = True) -> None:
        self.clean = clean

    def is_tracked_and_clean(self, path: Path) -> bool:
        _ = path
        return self.clean

    def head_sha(self) -> str:
        return "c" * 40


def test_parse_tr_and_dataset_and_nab_exclusion() -> None:
    assert parse_tr_prefix("001_NAB_id_1_Facility_tr_1007_1st_2014.csv") == 1007
    assert parse_tr_prefix("123_ECG_id_4_tr_2500_1st_3000.csv") == 2500
    assert parse_dataset_name("123_ECG_id_4_tr_2500_1st_3000.csv") == "ECG"
    with pytest.raises(ValueError, match="missing _tr_"):
        parse_tr_prefix("bad_filename.csv")

    fake_eva = [f"{i:03d}_NAB_id_{i}_tr_500.csv" for i in range(23)] + [
        f"{i:03d}_ECG_id_{i}_tr_500.csv" for i in range(327)
    ]
    kept = [n for n in fake_eva if not is_nab_filename(n)]
    excluded = [n for n in fake_eva if is_nab_filename(n)]
    assert len(kept) == 327
    assert len(excluded) == 23


def test_period_to_hour_mapping() -> None:
    # P* = 48 -> 2 readings/hour -> step_s = 1800s
    assert period_to_step_seconds(48) == pytest.approx(1800.0)
    # P* = 12 -> clamped to min 1 reading/hour -> step_s = 3600s
    assert period_to_step_seconds(12) == pytest.approx(3600.0)

    n = 400
    vals = np.sin(2.0 * np.pi * np.arange(n) / 48.0)
    ctx, sw = build_tsbad_context("001_ECG_id_1_tr_200.csv", vals, tr=200, cfg=NabV2Config())
    assert ctx.probation == 200
    assert sw >= 1
    assert ctx.period_hours == 24.0
    assert ctx.step_s == pytest.approx(period_to_step_seconds(sw))


def test_failure_scored_as_constant(monkeypatch: pytest.MonkeyPatch) -> None:
    n = 300
    vals = np.sin(2.0 * np.pi * np.arange(n) / 24.0)
    labels = np.zeros(n, dtype=np.int64)
    labels[220:230] = 1

    def _boom(scorer_id: str, cfg: AnomalyConfig) -> object:
        _ = (scorer_id, cfg)
        raise RuntimeError("injected scorer error")

    monkeypatch.setattr(nab_v2_tsbad, "make_scorer", _boom)
    res = score_tsbad_series(
        "001_ECG_tr_100.csv", vals, labels, 100, "c2c_subif_q4", AnomalyConfig()
    )
    assert res["failed"] is True
    assert "RuntimeError" in str(res["error"])
    assert np.isfinite(res["vus_pr"])


def test_tsbad_guard_refusals(tmp_path: Path) -> None:
    cfg = AnomalyConfig(
        data_dir=str(tmp_path / "data"),
        reports_dir=str(tmp_path / "reports"),
        nab_v2=NabV2Config(split_manifest=str(tmp_path / "manifests" / "nab_v2_split.json")),
    )
    out_dir = cfg.nab_v2_reports_path
    out_dir.mkdir(parents=True, exist_ok=True)
    man_path = tmp_path / "manifests" / "tsbad_u_eva.json"
    man_path.parent.mkdir(parents=True, exist_ok=True)

    # Monkeypatch manifest path resolution via config.resolve override? Use relative path cleanly
    cfg_abs_root = cfg

    # Missing sealed_verdict -> GuardError
    with pytest.raises(GuardError, match="missing required Phase D"):
        verify_tsbad_preconditions(cfg_abs_root, _FakeGit(clean=True))  # type: ignore[arg-type]

    # Populate files and test core sha drift + second read refusal
    (out_dir / "sealed_verdict.json").write_text("{}", encoding="utf-8")
    core_sha = scoring_core_sha256(PROJECT_ROOT, cfg)
    champ = {
        "scoring_core_sha256": core_sha,
        "champion": {
            "config_id": "c2c_subif_q4|b0.01|p2of3|s0.995|c12",
            "scorer": {"id": "c2c_subif_q4"},
        },
    }
    (out_dir / "champion_manifest.json").write_text(json.dumps(champ), encoding="utf-8")
    man_path.write_text(json.dumps({"files": []}), encoding="utf-8")

    # Point tsbad_manifest_path to tmp manifest
    orig = nab_v2_tsbad.tsbad_manifest_path
    try:
        nab_v2_tsbad.tsbad_manifest_path = lambda _c: man_path
        # Dirty git -> GuardError
        with pytest.raises(GuardError, match="untracked or dirty"):
            verify_tsbad_preconditions(cfg, _FakeGit(clean=False))  # type: ignore[arg-type]

        # Valid -> ok
        st = verify_tsbad_preconditions(cfg, _FakeGit(clean=True))  # type: ignore[arg-type]
        assert st["champion_scorer_id"] == "c2c_subif_q4"

        # Prior started read -> GuardError
        append_read_log(out_dir / "tsbad_read_log.json", {"read_index": 1, "event": "started"})
        with pytest.raises(GuardError, match="refusing second read"):
            verify_tsbad_preconditions(cfg, _FakeGit(clean=True))  # type: ignore[arg-type]

        # Drift core sha -> GuardError
        (out_dir / "tsbad_read_log.json").unlink()
        champ["scoring_core_sha256"] = "0" * 64
        (out_dir / "champion_manifest.json").write_text(json.dumps(champ), encoding="utf-8")
        with pytest.raises(GuardError, match="scoring_core_sha256 drift"):
            verify_tsbad_preconditions(cfg, _FakeGit(clean=True))  # type: ignore[arg-type]
    finally:
        nab_v2_tsbad.tsbad_manifest_path = orig
