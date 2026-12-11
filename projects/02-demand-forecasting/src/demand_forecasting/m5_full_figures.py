"""M5 FULL-panel story figures — standalone builder (offline).

``build-figures-m5-full`` reads ONLY the committed artifacts
(``reports_m5_full/metrics.json``, ``catalog_forecasts.parquet``,
``catalog_meta.json`` and the demo payload for the 56-day history tails) and
writes the Plotly figures the story.yaml references into
``reports_m5_full/figures/`` — no re-running anything, same contract as
:mod:`demand_forecasting.m5_full_report`.

Figure ids (referenced by story.yaml, prefix-free — the showcase API resolves
them through ``reports_m5_full/figures/`` first):

- ``m5_full_per_level_wrmsse`` — per-level official WRMSSE on the test window:
  ensemble vs seasonal-naive floor vs best single candidate.
- ``m5_full_sample_series`` — three catalog series (top-units, hardest
  intermittent, mid-volume): 56-day history + 28-day actual + the committed
  0.6211 blend curve with the member-envelope band.
- ``m5_full_candidate_ranking`` — all 8 candidates ranked by official WRMSSE.
- ``m5_full_pooling_panel`` — full-panel bias and zero-day accuracy for all
  candidates, including the pooled fits and blend.
- ``m5_full_selection_origins`` — official WRMSSE at each selection origin for
  the blend, best single on test, and seasonal-naive floor.
"""

import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from portfolio_core.logging import get_logger
from portfolio_core.plotting import add_takeaway, apply_theme, save_html, save_json

from demand_forecasting.m5_full import CANDIDATES
from demand_forecasting.m5_full_report import (
    DISPLAY,
    fig_per_level_bars,
    load_artifacts,
)
from demand_forecasting.m5_track import NAIVE

logger = get_logger(__name__)

#: the three sample series: one top-units, one hardest-intermittent, one
#: mid-volume (ranks from catalog_meta.json, kept as literals so a catalog
#: re-pick fails here loudly instead of silently shipping other series).
SAMPLE_SERIES: tuple[tuple[str, str], ...] = (
    ("FOODS_3_090_CA_3", "top-units (rank 0 by last-28-day units)"),
    ("HOUSEHOLD_1_336_CA_3", "hardest intermittent (rank 0)"),
    ("HOUSEHOLD_1_110_TX_2", "mid-volume (rank 260 of 30,490, smooth dense)"),
)

PAYLOAD_NAME = "demo_payload.json"


def fig_sample_series(
    catalog: pd.DataFrame, cat_meta: dict[str, Any], payload: dict[str, Any]
) -> go.Figure:
    """56-day history + 28-day actual + ensemble curve for the three samples.

    The history tails ship only in the demo payload (sliced from the raw
    panel); the scored window (actuals, curves, band) comes from the committed
    ``catalog_forecasts.parquet`` — the payload's curves are verbatim copies
    of it (self-check drift 0.0), so the two join exactly.
    """
    history_of = {e["series_id"]: e["windows"]["history"] for e in payload["catalog"]}
    ranks = {d["unique_id"]: d for d in cat_meta["series"]}
    n = len(SAMPLE_SERIES)
    fig = make_subplots(
        rows=n,
        cols=1,
        shared_xaxes=True,
        subplot_titles=[
            f"{sid} — {label} · {ranks[sid]['units_last_28d']:.0f} units/28d, "
            f"{ranks[sid]['class']} (ADI {ranks[sid]['adi']:.2f})"
            for sid, label in SAMPLE_SERIES
        ],
        vertical_spacing=0.08,
    )
    origin = cat_meta["origin"]
    x_hist = [f"d{i - 55}" for i in range(56)]
    x_fcst = [str(d.date()) for d in sorted(catalog["ds"].unique())]
    colors = {"history": "#94a3b8", "actual": "#f472b6", "convex_ensemble": "#fbbf24"}
    shown: set[str] = set()
    for i, (sid, _label) in enumerate(SAMPLE_SERIES, start=1):
        row = catalog[catalog["unique_id"] == sid].sort_values("ds")
        for key, y in (
            ("history", history_of[sid]),
            ("actual", list(row["actual"])),
            ("convex_ensemble", list(row["convex_ensemble"])),
        ):
            show = key not in shown
            shown.add(key)
            fig.add_scatter(
                x=x_hist if key == "history" else x_fcst,
                y=y,
                name=key,
                mode="lines",
                line={"color": colors[key], "width": 2.5 if key == "convex_ensemble" else 1.5},
                showlegend=show,
                row=i,
                col=1,
            )
        fig.add_scatter(
            x=x_fcst,
            y=list(row["band_lo"]),
            name="member envelope lo",
            mode="lines",
            line={"color": "#fbbf24", "width": 0.5, "dash": "dot"},
            showlegend=False,
            row=i,
            col=1,
        )
        fig.add_scatter(
            x=x_fcst,
            y=list(row["band_hi"]),
            name="member envelope hi",
            mode="lines",
            fill="tonexty",
            fillcolor="rgba(251, 191, 36, 0.12)",
            line={"color": "#fbbf24", "width": 0.5, "dash": "dot"},
            showlegend=False,
            row=i,
            col=1,
        )
    fig.update_layout(
        title=(
            f"Sample catalog series at {origin}: history, actuals, and the committed 0.6211 blend"
        )
    )
    for row_idx in range(1, n + 1):
        fig.update_yaxes(title_text="units / day", row=row_idx, col=1)
    fig.update_xaxes(
        title_text="date (history d-55..d0 + 28-day test window)",
        tickangle=-45,
        nticks=20,
        automargin=True,
        title_standoff=16,
        row=n,
        col=1,
    )
    themed = apply_theme(fig, height=300 * n)
    # Propagate the base-axis theme to every secondary row, including axis titles.
    base_x = themed.layout.xaxis.to_plotly_json()
    base_y = themed.layout.yaxis.to_plotly_json()
    for row_idx in range(2, n + 1):
        themed.update_xaxes(
            gridcolor=base_x.get("gridcolor"),
            linecolor=base_x.get("linecolor"),
            tickfont=base_x.get("tickfont"),
            title_font=base_x.get("titlefont"),
            row=row_idx,
            col=1,
        )
        themed.update_yaxes(
            gridcolor=base_y.get("gridcolor"),
            linecolor=base_y.get("linecolor"),
            tickfont=base_y.get("tickfont"),
            title_font=base_y.get("titlefont"),
            row=row_idx,
            col=1,
        )
    themed = add_takeaway(
        themed,
        "the committed 0.6211 blend (weights 0.95 store-cat / 0.05 department) "
        "tracks the weekly shape on dense volume<br>and stays near zero on the "
        "hardest intermittent series; the member envelope is not a calibrated interval",
    )
    themed.update_layout(margin={"t": 145, "b": 125})
    return themed


def fig_candidate_ranking(
    metrics: dict[str, Any], headline_interval: dict[str, Any] | None = None
) -> go.Figure:
    """All 8 candidates ranked by official WRMSSE on the test window."""
    test = metrics["test"]
    ranked = sorted(CANDIDATES, key=lambda c: test[c]["official_wrmsse"])
    vals = [test[c]["official_wrmsse"] for c in ranked]
    rel = [100.0 * (v / test[NAIVE]["official_wrmsse"] - 1.0) for v in vals]
    has_whisker = headline_interval is not None and "ci95" in headline_interval
    labels = [DISPLAY[c] for c in ranked]
    if has_whisker and headline_interval is not None:
        lo, hi = headline_interval["ci95"]
        ens_idx = ranked.index("convex_ensemble")
        ens_val = vals[ens_idx]
        other_pairs = [
            (c, v, r) for c, v, r in zip(ranked, vals, rel, strict=True) if c != "convex_ensemble"
        ]
        # Separate the blend bar into its own trace so Plotly renders no
        # zero-length error-bar caps on the non-blend bars.
        fig = go.Figure(
            data=[
                go.Bar(
                    x=[DISPLAY["convex_ensemble"]],
                    y=[ens_val],
                    text=[""],
                    textposition="outside",
                    showlegend=False,
                    marker_color=["#fbbf24"],
                    error_y={
                        "type": "data",
                        "symmetric": False,
                        "array": [max(0.0, float(hi) - ens_val)],
                        "arrayminus": [max(0.0, ens_val - float(lo))],
                        "color": "#e2e8f0",
                        "thickness": 1.5,
                        "width": 5,
                    },
                ),
                go.Bar(
                    x=[DISPLAY[c] for c, _, _ in other_pairs],
                    y=[v for _, v, _ in other_pairs],
                    text=[f"{v:.4f} ({r:+.1f}%)" for _, v, r in other_pairs],
                    textposition="outside",
                    showlegend=False,
                    marker_color=[
                        "#64748b" if c == NAIVE else "#2dd4bf" for c, _, _ in other_pairs
                    ],
                ),
            ]
        )
        fig.add_annotation(
            x=DISPLAY["convex_ensemble"],
            y=float(hi) + 0.032,
            text=f"{ens_val:.4f} ({rel[ens_idx]:+.1f}%)",
            showarrow=False,
            font={"size": 12, "color": "#e2e8f0"},
        )
    else:
        fig = go.Figure(
            data=go.Bar(
                x=labels,
                y=vals,
                text=[f"{v:.4f} ({r:+.1f}%)" for v, r in zip(vals, rel, strict=True)],
                textposition="outside",
                showlegend=False,
                marker_color=[
                    "#64748b" if c == NAIVE else "#fbbf24" if c == "convex_ensemble" else "#2dd4bf"
                    for c in ranked
                ],
            )
        )
    fig.update_layout(
        title="Official WRMSSE on the competition window, ranked (42,840 nodes)",
        barmode="overlay",
        xaxis={"title": "candidate", "categoryorder": "array", "categoryarray": labels},
        yaxis_title="official WRMSSE (lower is better)",
        yaxis={"range": [0, max(vals) * 1.15]},
    )
    themed = add_takeaway(
        apply_theme(fig),
        f"the stability-screened convex ensemble leads at {vals[0]:.4f}, under "
        f"0.001 ahead of the best pooled arm;<br>direct pooled and recursive global "
        f"fits differ in both grouping and forecasting strategy; whisker: "
        f"node-bootstrap 95% CI of the blend level (other bars have none)",
    )
    themed.update_layout(margin={"t": 125})
    return themed


def fig_pooling_panel(metrics: dict[str, Any]) -> go.Figure:
    """Panel-level bias and quiet-day outcomes for every candidate.

    These full-panel diagnostics replace a single-series overlay that could not
    show pooling. Bias is signed; zero-day accuracy counts forecasts below 0.5
    when actual sales are zero.
    """
    test = metrics["test"]
    labels = [DISPLAY[c] for c in CANDIDATES]
    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("signed bias (%)", "zero-day accuracy"),
    )
    fig.add_bar(
        x=labels,
        y=[100.0 * test[c]["bias"] for c in CANDIDATES],
        name="bias",
        marker_color="#38bdf8",
        showlegend=False,
        row=1,
        col=1,
    )
    fig.add_bar(
        x=labels,
        y=[test[c]["zero_day_accuracy"] for c in CANDIDATES],
        name="all zero-actual days",
        marker_color="#2dd4bf",
        row=1,
        col=2,
    )
    fig.add_bar(
        x=labels,
        y=[test[c]["zero_day_accuracy_intermittent"] for c in CANDIDATES],
        name="intermittent series",
        marker_color="#fbbf24",
        row=1,
        col=2,
    )
    fig.add_hline(y=0.0, line={"dash": "dot", "color": "#64748b"}, row=1, col=1)
    fig.update_xaxes(tickangle=-35, title_text="candidate", automargin=True, title_standoff=18)
    fig.update_yaxes(title="signed bias (% of actual mean)", row=1, col=1)
    fig.update_yaxes(title="share correct", range=[0, 1], row=1, col=2)
    ens = test["convex_ensemble"]
    floor_zda = test[NAIVE]["zero_day_accuracy"]
    blend_zda = ens["zero_day_accuracy"]
    if floor_zda > blend_zda and ens["bias"] > 0:
        title = (
            f"The floor wins on zero-sales days ({floor_zda:.1%} vs "
            f"{blend_zda:.1%}); the blend over-forecasts slightly "
            f"(bias {100.0 * ens['bias']:+.1f}%)"
        )
    else:
        title = "Forecast bias and quiet-day accuracy by candidate"
    fig.update_layout(
        title=title,
        barmode="group",
    )
    floor = test[NAIVE]["zero_day_accuracy"]
    blend = test["convex_ensemble"]["zero_day_accuracy"]
    themed = apply_theme(fig)
    base_x = themed.layout.xaxis.to_plotly_json()
    themed.update_xaxes(
        gridcolor=base_x.get("gridcolor"),
        linecolor=base_x.get("linecolor"),
        tickfont=base_x.get("tickfont"),
        automargin=True,
        title_standoff=18,
        row=1,
        col=2,
    )
    themed = add_takeaway(
        themed,
        f"30,490 bottom series; positive bias = over-forecast; zero-day accuracy = "
        f"forecast < 0.5 when actual = 0 — floor {floor:.1%} vs blend {blend:.1%}",
    )
    themed.update_layout(margin={"b": 140})
    return themed


def fig_selection_origins(metrics: dict[str, Any]) -> go.Figure:
    """Official WRMSSE at each of the nine committed selection origins."""
    origins = metrics["origins"]["selection"]
    selection = metrics["selection"]
    fig = go.Figure()
    for candidate, color in (
        (NAIVE, "#64748b"),
        ("lgbm_pool_store", "#2dd4bf"),
        ("convex_ensemble", "#fbbf24"),
    ):
        values = selection[candidate]["official_wrmsse_per_origin"]
        if len(values) != len(origins):
            raise ValueError(f"{candidate} has {len(values)} scores for {len(origins)} origins")
        fig.add_scatter(
            x=origins,
            y=values,
            mode="lines+markers",
            name=DISPLAY[candidate],
            line={"color": color, "width": 2.5 if candidate == "convex_ensemble" else 2},
            marker={"size": 7},
            hovertemplate="origin %{x}<br>WRMSSE %{y:.4f}<extra></extra>",
        )
    fig.update_layout(
        title="Official WRMSSE across the nine selection origins",
        xaxis_title="selection origin",
        yaxis_title="official WRMSSE",
    )
    return add_takeaway(
        apply_theme(fig),
        "selection data, not independent tests: the blend and best single on test track "
        "closely across origins, while the seasonal-naive floor scores higher",
    )


def build_figures_full(reports_dir: Path) -> Path:
    """Write figures/*.html + *.json for the story from committed artifacts."""
    reports_dir = Path(reports_dir)
    art = load_artifacts(reports_dir)
    metrics = art["metrics"]
    from demand_forecasting.m5_full_catalog import CATALOG_FORECASTS_NAME, CATALOG_META_NAME

    frame = pd.read_parquet(reports_dir / CATALOG_FORECASTS_NAME)
    cat_meta = json.loads((reports_dir / CATALOG_META_NAME).read_text())
    payload = json.loads((reports_dir / PAYLOAD_NAME).read_text())
    interval_path = reports_dir / "headline_interval.json"
    headline_interval = json.loads(interval_path.read_text()) if interval_path.exists() else None

    figures: dict[str, go.Figure] = {
        "m5_full_per_level_wrmsse": fig_per_level_bars(metrics),
        "m5_full_sample_series": fig_sample_series(frame, cat_meta, payload),
        "m5_full_candidate_ranking": fig_candidate_ranking(metrics, headline_interval),
        "m5_full_pooling_panel": fig_pooling_panel(metrics),
        "m5_full_selection_origins": fig_selection_origins(metrics),
    }
    figures_dir = reports_dir / "figures"
    for name, fig in figures.items():
        save_html(fig, figures_dir / f"{name}.html")
        save_json(fig, figures_dir / f"{name}.json")
    logger.info("m5 full figures -> %s", figures_dir)
    return figures_dir
