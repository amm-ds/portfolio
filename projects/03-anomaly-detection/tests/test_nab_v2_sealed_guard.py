"""Offline unit tests for R3 sealed guard, DEV label isolation, and static AST confinement."""

import ast
import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from anomaly_detection import nab_corpus, nab_v2_sealed, nab_v2_select
from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig, NabV2Config
from anomaly_detection.nab_corpus import (
    CORPUS_KEYS,
    DEV_KEYS,
    SealedAccessError,
    SealedReadToken,
    load_dev_frame,
    load_dev_labels,
    load_split,
    seal_split,
)
from anomaly_detection.nab_v2_sealed import (
    GuardError,
    append_read_log,
    compute_g1,
    run_nab_v2_sealed,
    verify_preconditions,
)
from anomaly_detection.nab_v2_select import run_nab_v2_dev, scoring_core_sha256


class _FakeGit:
    def __init__(
        self,
        *,
        clean: bool = True,
        split_utc: datetime | None = None,
        champ_utc: datetime | None = None,
    ) -> None:
        self.clean = clean
        self.split_utc = split_utc or datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC)
        self.champ_utc = champ_utc or datetime(2026, 12, 17, 10, 0, 0, tzinfo=UTC)

    def is_tracked_and_clean(self, path: Path) -> bool:
        _ = path
        return self.clean

    def last_commit_utc(self, path: Path) -> datetime:
        if "split" in path.name:
            return self.split_utc
        return self.champ_utc

    def first_commit_utc(self, path: Path) -> datetime:
        return self.last_commit_utc(path)

    def head_sha(self) -> str:
        return "b" * 40


def _write_csv(path: Path, n_rows: int = 160) -> None:
    start = datetime(2014, 2, 14, 0, 0, 0)
    lines = ["timestamp,value"]
    for i in range(n_rows):
        ts = (start + timedelta(minutes=60 * i)).strftime("%Y-%m-%d %H:%M:%S")
        val = 10.0 + (2.0 if i % 24 < 12 else -2.0) + (6.0 if i == 120 else 0.0)
        lines.append(f"{ts},{val:.4f}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _setup_sealed_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[AnomalyConfig, dict[str, Any], dict[str, Path]]:
    fixture_dir = tmp_path / "fixtures"
    fixture_paths: dict[str, Path] = {}
    fixture_pins: dict[str, str] = {}
    for key in CORPUS_KEYS:
        fam, name = key.split("/", 1)
        p = fixture_dir / f"{fam}__{name}.csv"
        _write_csv(p, n_rows=160)
        fixture_paths[key] = p
        if key in DEV_KEYS:
            fixture_pins[key] = hashlib.sha256(p.read_bytes()).hexdigest()

    fake_labels = {
        key: [["2014-02-18 22:00:00.000000", "2014-02-19 04:00:00.000000"]]
        if not key.startswith("artificialNoAnomaly/")
        else []
        for key in CORPUS_KEYS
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
            n_boot=20,
            random_band_seeds=4,
            n_jobs=1,
        ),
    )
    split = seal_split(cfg, datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC))
    return cfg, split, fixture_paths


def _write_fake_champion_manifest(cfg: AnomalyConfig) -> None:
    out_dir = cfg.nab_v2_reports_path
    out_dir.mkdir(parents=True, exist_ok=True)
    split_sha = hashlib.sha256(cfg.nab_v2_split_path.read_bytes()).hexdigest()
    core_sha = scoring_core_sha256(PROJECT_ROOT, cfg)
    man = {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "frozen_at_utc": "2026-12-17T10:00:00Z",
        "git_head_at_freeze": "b" * 40,
        "scoring_core_sha256": core_sha,
        "split_manifest_sha256": split_sha,
        "selection": {"g0": {"pass": True}},
        "champion": {
            "config_id": "c1z_k3|b0.02|p1of1|soff|c24",
            "scorer": {"id": "c1z_k3", "class": "SeasonalZ", "params": {"k": 3}, "members": []},
            "paging": {
                "budget": 0.02,
                "persistence": [1, 1],
                "severity_q": None,
                "cooldown_hours": 24.0,
                "window_days": 14.0,
                "trim_frac": 0.005,
                "update_hours": 1.0,
            },
        },
    }
    raw = (json.dumps(man, indent=2, sort_keys=True) + "\n").encode("utf-8")
    (out_dir / "champion_manifest.json").write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    (out_dir / "champion_manifest.sha256").write_text(
        f"{digest}  champion_manifest.json\n", encoding="utf-8"
    )
    # Minimal dev_run_log for G1
    (out_dir / "dev_run_log.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "protocol_id": "nab_v2",
                "events": [{"run_index": 1, "event": "started", "utc": "2026-12-17T09:30:00Z"}],
            }
        ),
        encoding="utf-8",
    )


def test_dev_loader_returns_only_dev_keys(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, split, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    labels = load_dev_labels(cfg, split)
    assert set(labels) == set(DEV_KEYS)


def test_dev_loader_raises_on_sealed_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, split, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    sealed_key = next(k for k in CORPUS_KEYS if k not in DEV_KEYS)
    with pytest.raises(SealedAccessError):
        load_dev_frame(cfg, split, sealed_key)

    # Tampered manifest moving a sealed key into role='dev' (even if re-hashed) must raise
    bad_split = json.loads(json.dumps(split))
    for entry in bad_split["series"]:
        if entry["key"] == sealed_key:
            entry["role"] = "dev"
    raw = (json.dumps(bad_split, indent=2, sort_keys=True) + "\n").encode("utf-8")
    cfg.nab_v2_split_path.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    cfg.nab_v2_split_path.with_suffix(".sha256").write_text(
        f"{digest}  {cfg.nab_v2_split_path.name}\n", encoding="utf-8"
    )
    reloaded = load_split(cfg)
    with pytest.raises(SealedAccessError):
        load_dev_labels(cfg, reloaded)


def test_run_dev_never_touches_sealed_loader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)

    def _boom(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("DEV touched sealed loader!")

    monkeypatch.setattr(nab_corpus, "load_sealed_labels", _boom)
    monkeypatch.setattr(nab_corpus, "load_sealed_frame", _boom)
    monkeypatch.setattr(nab_corpus, "_issue_token", _boom)
    monkeypatch.setattr(nab_v2_select, "CANDIDATE_SCORERS", ("c1z_k3",))
    monkeypatch.setattr(
        nab_v2_select, "GRID", tuple(("c1z_k3", p) for p in nab_v2_select.PAGING_GRID[:2])
    )
    res = run_nab_v2_dev(cfg, n_jobs=1, git=_FakeGit(clean=True))  # type: ignore[arg-type]
    assert "g0" in res


def test_label_file_access_is_confined() -> None:
    v1_exempt = {
        "nab.py",
        "nab_official.py",
        "nab_sweep.py",
        "nab_tune.py",
        "nab_refinement.py",
        "nab_vus.py",
        "nab_page_analysis.py",
    }
    src_dir = PROJECT_ROOT / "src" / "anomaly_detection"
    for py_path in sorted(src_dir.glob("*.py")):
        if py_path.name in v1_exempt:
            continue
        text = py_path.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(py_path))

        if py_path.name != "nab_corpus.py":
            assert "combined_windows" not in text, f"{py_path.name} references combined_windows"

        called_names: set[str] = set()
        imported_names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    called_names.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    called_names.add(node.func.attr)
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imported_names.add(alias.name)

        touched = called_names | imported_names
        assert "fetch_labels" not in touched, f"{py_path.name} touches fetch_labels"
        assert "load_official_windows" not in touched, (
            f"{py_path.name} touches load_official_windows"
        )
        if py_path.name != "nab_corpus.py":
            assert "_read_label_file" not in touched, f"{py_path.name} touches _read_label_file"
        if py_path.name not in ("nab_v2_sealed.py", "nab_corpus.py"):
            for forbidden in ("_issue_token", "load_sealed_labels", "load_sealed_frame"):
                assert forbidden not in touched, f"{py_path.name} touches {forbidden}"


def test_sealed_token_cannot_be_constructed() -> None:
    with pytest.raises(TypeError):
        SealedReadToken()


def test_guard_refuses_split_hash_mismatch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    _write_fake_champion_manifest(cfg)
    raw = cfg.nab_v2_split_path.read_bytes()
    cfg.nab_v2_split_path.write_bytes(raw + b" ")
    with pytest.raises(GuardError, match="split manifest"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]
    assert not (cfg.nab_v2_reports_path / "sealed_read_log.json").exists()


def test_guard_refuses_uncommitted_or_missing_champion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    # Missing champion manifest
    with pytest.raises(GuardError, match="missing champion manifest"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]

    # Present but dirty in git
    _write_fake_champion_manifest(cfg)
    with pytest.raises(GuardError, match="untracked or dirty"):
        verify_preconditions(cfg, None, _FakeGit(clean=False))  # type: ignore[arg-type]

    # Present and clean, but selection.g0.pass == False -> GuardError
    man_path = cfg.nab_v2_reports_path / "champion_manifest.json"
    man_data = json.loads(man_path.read_text(encoding="utf-8"))
    man_data["selection"]["g0"]["pass"] = False
    raw = (json.dumps(man_data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    man_path.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    (cfg.nab_v2_reports_path / "champion_manifest.sha256").write_text(
        f"{digest}  champion_manifest.json\n", encoding="utf-8"
    )
    with pytest.raises(GuardError, match=r"g0\.pass"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]


def test_guard_refuses_scoring_core_drift(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    _write_fake_champion_manifest(cfg)
    monkeypatch.setattr(nab_v2_sealed, "scoring_core_sha256", lambda _root, _cfg: "f" * 64)
    with pytest.raises(GuardError, match="scoring_core_sha256 drift"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]


def test_second_read_requires_disclosed_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    _write_fake_champion_manifest(cfg)
    log_path = cfg.nab_v2_reports_path / "sealed_read_log.json"
    append_read_log(log_path, {"read_index": 1, "event": "started", "utc": "2026-12-17T10:05:00Z"})
    append_read_log(
        log_path, {"read_index": 1, "event": "completed", "utc": "2026-12-17T10:06:00Z"}
    )

    with pytest.raises(GuardError, match="refusing second read"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]
    with pytest.raises(GuardError, match="refusing second read"):
        verify_preconditions(cfg, "   ", _FakeGit(clean=True))  # type: ignore[arg-type]

    state = verify_preconditions(cfg, "approved crash recovery", _FakeGit(clean=True))  # type: ignore[arg-type]
    assert state["read_index"] == 2
    assert state["disclosed_reread_reason"] == "approved crash recovery"


def test_crash_after_start_counts_as_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    _write_fake_champion_manifest(cfg)

    def _crash(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("simulated mid-read crash")

    monkeypatch.setattr(nab_v2_sealed, "load_sealed_labels", _crash)
    with pytest.raises(RuntimeError, match="simulated mid-read crash"):
        run_nab_v2_sealed(cfg, None, n_jobs=1, git=_FakeGit(clean=True))  # type: ignore[arg-type]

    log_path = cfg.nab_v2_reports_path / "sealed_read_log.json"
    events = json.loads(log_path.read_text(encoding="utf-8"))["events"]
    assert [e["event"] for e in events] == ["started"]

    with pytest.raises(GuardError, match="refusing second read"):
        verify_preconditions(cfg, None, _FakeGit(clean=True))  # type: ignore[arg-type]


def test_read_log_is_append_only(tmp_path: Path) -> None:
    log_path = tmp_path / "sealed_read_log.json"
    append_read_log(log_path, {"read_index": 1, "event": "started", "utc": "2026-12-17T10:05:00Z"})
    append_read_log(
        log_path, {"read_index": 1, "event": "completed", "utc": "2026-12-17T10:06:00Z"}
    )

    # Tamper earlier entry
    data = json.loads(log_path.read_text(encoding="utf-8"))
    data["events"][0]["utc"] = "2020-01-01T00:00:00Z"
    log_path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(GuardError, match="tampered"):
        append_read_log(
            log_path, {"read_index": 2, "event": "started", "utc": "2026-12-17T11:00:00Z"}
        )


def test_log_written_before_labels_loaded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg, _, _ = _setup_sealed_workspace(tmp_path, monkeypatch)
    _write_fake_champion_manifest(cfg)
    order: list[str] = []

    orig_append = nab_v2_sealed.append_read_log

    def _spy_append(path: Path, event: dict[str, Any]) -> None:
        order.append(f"log:{event['event']}")
        orig_append(path, event)

    def _spy_labels(*args: Any, **kwargs: Any) -> Any:
        order.append("load_sealed_labels")
        raise RuntimeError("stop after order check")

    monkeypatch.setattr(nab_v2_sealed, "append_read_log", _spy_append)
    monkeypatch.setattr(nab_v2_sealed, "load_sealed_labels", _spy_labels)

    with pytest.raises(RuntimeError, match="stop after order check"):
        run_nab_v2_sealed(cfg, None, n_jobs=1, git=_FakeGit(clean=True))  # type: ignore[arg-type]

    assert order[:2] == ["log:started", "load_sealed_labels"]


def test_compute_g1_from_fake_git(tmp_path: Path) -> None:
    cfg = AnomalyConfig(
        data_dir=str(tmp_path / "data"),
        reports_dir=str(tmp_path / "reports"),
        nab_v2=NabV2Config(split_manifest=str(tmp_path / "manifests" / "nab_v2_split.json")),
    )
    dev_log = {"events": [{"run_index": 1, "event": "started", "utc": "2026-12-17T09:30:00Z"}]}
    read_log = {"events": [{"read_index": 1, "event": "started", "utc": "2026-12-17T10:30:00Z"}]}

    # All valid -> pass
    git_ok = _FakeGit(
        split_utc=datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC),
        champ_utc=datetime(2026, 12, 17, 10, 0, 0, tzinfo=UTC),
    )
    assert compute_g1(cfg, read_log, dev_log, git_ok)["pass"] is True  # type: ignore[arg-type]

    # Split committed after DEV start -> fail
    git_bad_split = _FakeGit(
        split_utc=datetime(2026, 12, 17, 9, 45, 0, tzinfo=UTC),
        champ_utc=datetime(2026, 12, 17, 10, 0, 0, tzinfo=UTC),
    )
    assert compute_g1(cfg, read_log, dev_log, git_bad_split)["pass"] is False  # type: ignore[arg-type]

    # Champion committed after sealed read -> fail
    git_bad_champ = _FakeGit(
        split_utc=datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC),
        champ_utc=datetime(2026, 12, 17, 10, 45, 0, tzinfo=UTC),
    )
    assert compute_g1(cfg, read_log, dev_log, git_bad_champ)["pass"] is False  # type: ignore[arg-type]

    # Two reads -> fail
    read_log_two = {
        "events": [
            {"read_index": 1, "event": "started", "utc": "2026-12-17T10:30:00Z"},
            {"read_index": 2, "event": "started", "utc": "2026-12-17T11:30:00Z"},
        ]
    }
    assert compute_g1(cfg, read_log_two, dev_log, git_ok)["pass"] is False  # type: ignore[arg-type]
