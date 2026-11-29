"""Derive pooled budgeted page shares from the committed NAB sweep artifact.

Run with ``uv run python -m anomaly_detection.nab_page_analysis``. This reads
only ``reports/nab_sweep.json``; it does not fit detectors or rerun the sweep.
"""

import json
import math
from pathlib import Path
from typing import Any

from anomaly_detection.config import PROJECT_ROOT

SWEEP_PATH = PROJECT_ROOT / "reports" / "nab_sweep.json"
ANALYSIS_PATH = PROJECT_ROOT / "reports" / "nab_page_analysis.json"
CELLS = ("isolation_forest+rolling", "ensemble+rolling")


def _outside_pages(stream: dict[str, Any]) -> int:
    """Recover out-of-window pages from the range-precision contract."""
    alerts = int(stream["alerts_fired"])
    detected = int(stream["events_detected"])
    precision = float(stream["range_precision"])
    if detected == 0:
        return alerts
    if precision <= 0.0:
        raise ValueError("a stream with detected windows must have positive range precision")
    outside = detected / precision - detected
    rounded = round(outside)
    if not math.isclose(outside, rounded, abs_tol=1e-8):
        raise ValueError(f"non-integral out-of-window page count: {outside}")
    if not 0 <= rounded <= alerts:
        raise ValueError(f"invalid out-of-window page count: {rounded} of {alerts}")
    return int(rounded)


def budgeted_page_shares(report: dict[str, Any]) -> dict[str, Any]:
    """Pool page counts for the two compared rolling cells across all series."""
    cells: dict[str, Any] = {}
    for cell in CELLS:
        rows = [
            row["streams"]["budgeted"]
            for key, row in report["series"].items()
            if key.endswith(f"|{cell}")
        ]
        if not rows:
            raise ValueError(f"no series rows found for {cell}")
        pages = sum(int(row["alerts_fired"]) for row in rows)
        outside = sum(_outside_pages(row) for row in rows)
        cells[cell] = {
            "pages": pages,
            "pages_inside_windows": pages - outside,
            "pages_outside_windows": outside,
            "outside_share": outside / pages if pages else None,
        }
    return {
        "definition": (
            "out-of-window pages / all budgeted pages, pooled across all 12 series; "
            "distinct from macro-averaged range precision"
        ),
        "derivation": (
            "per series, out-of-window pages = detected windows / range precision - "
            "detected windows; when no window is detected, all pages are outside windows"
        ),
        "cells": cells,
    }


def write_analysis(
    sweep_path: Path = SWEEP_PATH, output_path: Path = ANALYSIS_PATH
) -> dict[str, Any]:
    """Write page shares separately without modifying the sweep artifact."""
    report: dict[str, Any] = json.loads(sweep_path.read_text())
    shares = budgeted_page_shares(report)
    output_path.write_text(json.dumps({"budgeted_page_shares": shares}, indent=2))
    return shares


def main() -> None:
    """Regenerate the page-share analysis without running the NAB pipeline."""
    write_analysis()
    print(f"updated budgeted_page_shares in {ANALYSIS_PATH}")


if __name__ == "__main__":
    main()
