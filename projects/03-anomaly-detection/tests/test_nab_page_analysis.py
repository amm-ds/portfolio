"""Tests for offline page-share derivation from NAB sweep metrics."""

import json
from pathlib import Path

import pytest
from anomaly_detection.nab_page_analysis import (
    ANALYSIS_PATH,
    budgeted_page_shares,
    page_share_figure,
    write_analysis,
    write_figure,
)


def _series(alerts: int, detected: int, precision: float) -> dict[str, object]:
    return {
        "streams": {
            "budgeted": {
                "alerts_fired": alerts,
                "events_detected": detected,
                "range_precision": precision,
            }
        }
    }


def test_budgeted_page_shares_recovers_outside_counts() -> None:
    report = {
        "series": {
            f"a|{cell}": _series(4, 1, 0.25)
            for cell in ("isolation_forest+rolling", "ensemble+rolling")
        }
    }
    report["series"]["b|isolation_forest+rolling"] = _series(2, 0, 0.0)

    result = budgeted_page_shares(report)

    assert result["cells"]["isolation_forest+rolling"] == {
        "pages": 6,
        "pages_inside_windows": 1,
        "pages_outside_windows": 5,
        "outside_share": pytest.approx(5 / 6),
    }
    assert result["cells"]["ensemble+rolling"]["pages_outside_windows"] == 3


def test_write_analysis_leaves_sweep_unchanged(tmp_path: Path) -> None:
    sweep_path = tmp_path / "nab_sweep.json"
    output_path = tmp_path / "nab_page_analysis.json"
    report = {
        "series": {
            f"a|{cell}": _series(1, 1, 1.0)
            for cell in ("isolation_forest+rolling", "ensemble+rolling")
        },
    }
    sweep_path.write_text(json.dumps(report))
    original_sweep = sweep_path.read_text()

    write_analysis(sweep_path, output_path)

    assert sweep_path.read_text() == original_sweep
    written = json.loads(output_path.read_text())
    assert set(written["budgeted_page_shares"]["cells"]) == {
        "isolation_forest+rolling",
        "ensemble+rolling",
    }


def test_committed_analysis_is_standalone() -> None:
    written = json.loads(ANALYSIS_PATH.read_text())

    assert written["budgeted_page_shares"]["cells"] == {
        "isolation_forest+rolling": {
            "pages": 66,
            "pages_inside_windows": 19,
            "pages_outside_windows": 47,
            "outside_share": 47 / 66,
        },
        "ensemble+rolling": {
            "pages": 35,
            "pages_inside_windows": 16,
            "pages_outside_windows": 19,
            "outside_share": 19 / 35,
        },
    }


def test_page_share_figure_compares_committed_cells(tmp_path: Path) -> None:
    shares = json.loads(ANALYSIS_PATH.read_text())["budgeted_page_shares"]

    figure = page_share_figure(shares)

    assert [trace.name for trace in figure.data] == [
        "Inside labelled windows",
        "Outside labelled windows",
    ]
    assert list(figure.data[0].y) == [19, 16]
    assert list(figure.data[1].y) == [47, 19]
    assert list(figure.data[1].customdata) == [66, 35]

    output_path = tmp_path / "nab_page_shares.json"
    write_figure(shares, output_path)
    assert json.loads(output_path.read_text())["data"]


def test_committed_ensemble_bootstrap_reproduces() -> None:
    from anomaly_detection.nab_page_analysis import (
        BOOTSTRAP_PATH,
        compute_ensemble_vs_if_bootstrap,
    )

    committed = json.loads(BOOTSTRAP_PATH.read_text())
    rebuilt = compute_ensemble_vs_if_bootstrap(n_boot=committed["n_boot"], seed=committed["seed"])
    assert rebuilt == committed
    assert committed["delta_pages_12_series"]["point"] == -31
    assert committed["delta_pages_12_series"]["ci95"][1] < 0
    assert committed["delta_range_f1_12_series"]["ci95"][0] > 0
