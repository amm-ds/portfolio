"""Footprint report wording follows the recorded image-size unit."""

import json
from pathlib import Path
from typing import Any

from model_serving.report import _footprint_table


def _metrics() -> dict[str, Any]:
    return json.loads((Path(__file__).resolve().parents[1] / "reports/metrics.json").read_text())


def test_legacy_mixed_image_units_are_not_printed_as_a_sum() -> None:
    metrics = _metrics()
    metrics["docker"].pop("size_unit", None)
    table = _footprint_table(metrics)

    assert "mixed units, not additive" in table
    assert "base 145 + venv" not in table


def test_decimal_image_units_are_printed_consistently() -> None:
    metrics = _metrics()
    docker = metrics["docker"]

    table = _footprint_table(metrics)

    assert (
        f"base {docker['base_python_slim_mb']:.0f} MB; "
        f"venv {docker['venv_mb']:.0f} MB; "
        f"model {docker['models_mb']:.1f} MB (all decimal MB)"
    ) in table
    assert "mixed units" not in table
