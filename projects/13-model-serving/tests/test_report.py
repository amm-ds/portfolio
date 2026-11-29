"""Footprint report wording follows the recorded image-size unit."""

import json
from pathlib import Path
from typing import Any

from model_serving.report import _footprint_table


def _metrics() -> dict[str, Any]:
    return json.loads((Path(__file__).resolve().parents[1] / "reports/metrics.json").read_text())


def test_legacy_mixed_image_units_are_not_printed_as_a_sum() -> None:
    table = _footprint_table(_metrics())

    assert "base 145 MB; venv 983 MiB; model 2.0 MiB (mixed units, not additive)" in table
    assert "base 145 + venv" not in table


def test_decimal_image_units_are_printed_consistently() -> None:
    metrics = _metrics()
    metrics["docker"]["size_unit"] = "MB"

    table = _footprint_table(metrics)

    assert "base 145 MB; venv 983 MB; model 2.0 MB (all decimal MB)" in table
    assert "mixed units" not in table
