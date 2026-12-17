"""Derive pooled budgeted page shares from the committed NAB sweep artifact.

Run with ``uv run python -m anomaly_detection.nab_page_analysis``. This reads
only ``reports/nab_sweep.json``; it does not fit detectors or rerun the sweep.
"""

import json
import math
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
from portfolio_core.plotting import apply_theme, save_json

from anomaly_detection.config import PROJECT_ROOT, V1_ARCHIVE_SUBDIR

SWEEP_PATH = PROJECT_ROOT / "reports" / V1_ARCHIVE_SUBDIR / "nab_sweep.json"
ANALYSIS_PATH = PROJECT_ROOT / "reports" / V1_ARCHIVE_SUBDIR / "nab_page_analysis.json"
FIGURE_PATH = PROJECT_ROOT / "reports" / "figures" / "nab_page_shares.json"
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


def page_share_figure(shares: dict[str, Any]) -> go.Figure:
    """Draw pooled inside/outside-window pages for IF and the ensemble."""
    labels = ["IsolationForest", "Ensemble"]
    cells = [shares["cells"][cell] for cell in CELLS]
    fig = go.Figure()
    for key, name, color in (
        ("pages_inside_windows", "Inside labelled windows", "#38bdf8"),
        ("pages_outside_windows", "Outside labelled windows", "#f472b6"),
    ):
        values = [int(cell[key]) for cell in cells]
        fig.add_bar(
            x=labels,
            y=values,
            name=name,
            marker={"color": color},
            text=[str(value) for value in values],
            textposition="inside",
            customdata=[int(cell["pages"]) for cell in cells],
            hovertemplate="%{x}<br>" + name + ": %{y} of %{customdata} pages<extra></extra>",
        )
    fig.update_layout(
        title="Budgeted pages on the default rolling cell",
        barmode="stack",
        xaxis_title="Detector (12 NAB series pooled)",
        yaxis_title="Pages",
        legend={"orientation": "h", "y": 1.12},
    )
    return apply_theme(fig)


def write_figure(shares: dict[str, Any], output_path: Path = FIGURE_PATH) -> None:
    """Write the ensemble-vs-IF page panel without changing analysis values."""
    save_json(page_share_figure(shares), output_path)


BOOTSTRAP_PATH = ANALYSIS_PATH.parent / "nab_ensemble_bootstrap.json"


def compute_ensemble_vs_if_bootstrap(
    sweep_path: Path = SWEEP_PATH, *, n_boot: int = 2000, seed: int = 42
) -> dict[str, Any]:
    """Paired series-level bootstrap of ensemble+rolling minus IF+rolling.

    Reads committed ``reports/nab_sweep.json`` per-series ``streams.budgeted``
    rows (no new run). Resamples paired series with replacement (``n_boot``
    draws, deterministic ``seed``) and returns percentile 95% CIs for total
    pooled ``delta_pages`` (over all 12 series) and mean ``delta_range_f1``
    (over both all 12 series and the 9 series with labelled test windows).
    """
    import numpy as np

    sweep = json.loads(sweep_path.read_text(encoding="utf-8"))
    series_map = sweep["series"]
    if_cell, ens_cell = CELLS  # ("isolation_forest+rolling", "ensemble+rolling")
    series_ids = sorted({key.split("|", 1)[0] for key in series_map if key.endswith(f"|{if_cell}")})
    if_pages = np.array(
        [
            series_map[f"{sid}|{if_cell}"]["streams"]["budgeted"]["alerts_fired"]
            for sid in series_ids
        ],
        dtype=float,
    )
    ens_pages = np.array(
        [
            series_map[f"{sid}|{ens_cell}"]["streams"]["budgeted"]["alerts_fired"]
            for sid in series_ids
        ],
        dtype=float,
    )
    if_f1 = np.array(
        [series_map[f"{sid}|{if_cell}"]["streams"]["budgeted"]["range_f1"] for sid in series_ids],
        dtype=float,
    )
    ens_f1 = np.array(
        [series_map[f"{sid}|{ens_cell}"]["streams"]["budgeted"]["range_f1"] for sid in series_ids],
        dtype=float,
    )
    has_events = np.array(
        [
            (
                series_map[f"{sid}|{if_cell}"]["streams"]["budgeted"]["events_detected"]
                + series_map[f"{sid}|{if_cell}"]["streams"]["budgeted"]["events_missed"]
            )
            > 0
            for sid in series_ids
        ],
        dtype=bool,
    )

    rng = np.random.default_rng(seed)
    n12 = len(series_ids)
    idx12 = rng.integers(0, n12, size=(n_boot, n12))
    dp_draws = (ens_pages[idx12] - if_pages[idx12]).sum(axis=1)
    df1_12_draws = (ens_f1[idx12] - if_f1[idx12]).mean(axis=1)

    n9 = int(has_events.sum())
    idx9 = rng.integers(0, n9, size=(n_boot, n9))
    df1_9_draws = (ens_f1[has_events][idx9] - if_f1[has_events][idx9]).mean(axis=1)

    return {
        "source": "reports/nab_sweep.json",
        "comparison": f"{ens_cell} minus {if_cell} (streams.budgeted)",
        "method": "paired series-level nonparametric bootstrap (percentile 2.5/97.5)",
        "n_boot": n_boot,
        "seed": seed,
        "n_series_all": n12,
        "n_series_scored": n9,
        "delta_pages_12_series": {
            "if_total": int(if_pages.sum()),
            "ensemble_total": int(ens_pages.sum()),
            "point": int((ens_pages - if_pages).sum()),
            "ci95": [float(np.percentile(dp_draws, 2.5)), float(np.percentile(dp_draws, 97.5))],
        },
        "delta_range_f1_12_series": {
            "if_mean": float(if_f1.mean()),
            "ensemble_mean": float(ens_f1.mean()),
            "point": float((ens_f1 - if_f1).mean()),
            "ci95": [
                float(np.percentile(df1_12_draws, 2.5)),
                float(np.percentile(df1_12_draws, 97.5)),
            ],
        },
        "delta_range_f1_9_scored_series": {
            "if_mean": float(if_f1[has_events].mean()),
            "ensemble_mean": float(ens_f1[has_events].mean()),
            "point": float((ens_f1[has_events] - if_f1[has_events]).mean()),
            "ci95": [
                float(np.percentile(df1_9_draws, 2.5)),
                float(np.percentile(df1_9_draws, 97.5)),
            ],
        },
    }


def write_ensemble_bootstrap(
    sweep_path: Path = SWEEP_PATH,
    output_path: Path = BOOTSTRAP_PATH,
    *,
    n_boot: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Write the paired series-level ensemble-vs-IF bootstrap JSON."""
    payload = compute_ensemble_vs_if_bootstrap(sweep_path, n_boot=n_boot, seed=seed)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    """Regenerate the page-share analysis and figure without the NAB pipeline."""
    shares = write_analysis()
    write_figure(shares)
    print(f"updated budgeted_page_shares in {ANALYSIS_PATH} and {FIGURE_PATH}")


if __name__ == "__main__":
    main()
