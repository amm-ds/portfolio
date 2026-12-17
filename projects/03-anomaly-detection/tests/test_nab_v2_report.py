"""Tests for nab_v2_report (headline.json + v2 Plotly figures)."""

import ast
import json
from pathlib import Path

from anomaly_detection.cli import get_config
from anomaly_detection.config import PROJECT_ROOT
from anomaly_detection.nab_v2_report import (
    MINUS,
    build_gates_figure,
    build_headline,
    build_pages_by_family_figure,
    fmt_int,
    fmt_num,
)

REPORT_SRC = PROJECT_ROOT / "src" / "anomaly_detection" / "nab_v2_report.py"


def test_single_formatter_precision_and_unicode_minus() -> None:
    assert fmt_num(0.8074999999999999, 3) == "0.807"
    assert fmt_num(0.4654220779, 3) == "0.465"
    assert fmt_num(0.25850609, 3, signed=True) == "+0.259"
    assert fmt_num(-2.78475025, 2, signed=True) == f"{MINUS}2.78"
    assert fmt_num(-0.0001, 3) == "0.000"
    assert fmt_num(-0.0001, 3, signed=True) == "+0.000"
    assert fmt_int(1609) == "1,609"
    assert fmt_int(-31) == f"{MINUS}31"


def test_report_module_never_imports_nab_corpus() -> None:
    tree = ast.parse(REPORT_SRC.read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    assert not any("nab_corpus" in name for name in imported)


def test_headline_matches_committed_artifacts() -> None:
    config = get_config()
    headline = build_headline(config)

    assert headline["protocol_id"] == "nab_v2"
    assert headline["verdict"]["all_pass"] is False
    assert headline["verdict"]["headline_claim_machine"] == "negative_result"
    assert headline["verdict"]["copy_label"] == "mixed"
    assert headline["verdict"]["improvement_claim"] is False

    gates = headline["verdict"]["gates"]
    assert gates["G1"]["pass"] is True
    assert gates["G2"]["champion"] == "0.465"
    assert gates["G2"]["comparator"] == "0.207"
    assert gates["G2"]["delta"] == "+0.259"
    assert gates["G2"]["ci95"] == ["+0.167", "+0.351"]
    assert gates["G3"]["champion"] == "1.02"
    assert gates["G3"]["comparator"] == "3.80"
    assert gates["G3"]["delta"] == f"{MINUS}2.78"
    assert gates["G4"]["pass"] is False
    assert gates["G4"]["champion"] == "0.645"
    assert gates["G4"]["comparator"] == "0.807"
    assert gates["G4"]["margin"] == f"{MINUS}0.05"
    assert gates["G5"]["pass"] is False
    assert gates["G5"]["champion"] == "0.340"
    assert gates["G5"]["comparator"] == "0.324"
    assert gates["G5"]["margin"] == f"{MINUS}0.02"
    assert gates["G6"]["pass"] is True
    assert gates["G6"]["champion"] == "0.434"
    assert gates["G6"]["random_p97_5"] == "0.179"

    assert headline["counts"]["series_sealed"] == 46
    assert headline["counts"]["series_with_windows"] == 40
    assert headline["counts"]["windows"] == 85
    assert headline["counts"]["pages"]["champion"] == 196
    assert headline["counts"]["false_pages"]["champion"] == 134
    assert headline["counts"]["outside_share_pct"]["champion"] == "68.4"

    decomp = headline["decomposition"]
    assert decomp["paging_share_of_delta_F_pct"] == "82"
    assert decomp["post_hoc_paired_bootstrap"]["champion_minus_c0p"]["F"]["delta"] == "+0.045"
    assert decomp["post_hoc_paired_bootstrap"]["c0p_minus_c0"]["F"]["delta"] == "+0.213"

    assert headline["phase_d"]["n_files"] == 327
    assert headline["phase_d"]["failures"] == 0
    assert headline["phase_d"]["champion"] == "0.3335"
    assert headline["phase_d"]["c0"] == "0.3748"
    assert headline["phase_d"]["delta"] == f"{MINUS}0.041"

    assert headline["nab_official_v2"]["a"]["champion"] == ["48.46", "40.13", "52.70"]
    assert headline["nab_official_v2"]["b"]["champion"] == ["0.00", "0.00", "19.40"]

    committed_path = config.nab_v2_reports_path / "headline.json"
    assert committed_path.exists()
    assert json.loads(committed_path.read_text(encoding="utf-8")) == headline


def test_v2_figures_have_axis_titles_and_data() -> None:
    config = get_config()
    verdict = json.loads((config.nab_v2_reports_path / "sealed_verdict.json").read_text())

    gates_fig = build_gates_figure(verdict)
    assert gates_fig.layout.xaxis.title.text == f"Champion {MINUS} C0 (95% CI)"
    assert gates_fig.layout.xaxis2.title.text == f"Champion {MINUS} C0, false pages per series-week"
    assert len(gates_fig.data) >= 4

    fam_fig = build_pages_by_family_figure(verdict)
    assert fam_fig.layout.yaxis.title.text == "Pages on sealed series"
    assert len(fam_fig.data) == 6
    for name in ("nab_v2_gates.json", "nab_v2_pages_by_family.json"):
        path: Path = config.figures_dir / name
        assert path.exists()
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload["data"]
