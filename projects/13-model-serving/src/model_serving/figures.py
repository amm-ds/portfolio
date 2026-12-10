"""Committed figures for the serving study — the house plotly theme.

Four chart types, deliberately diverse (11's first cut was all bars):

- ``latency_concurrency_lines`` — p50/p95/p99 vs concurrency per backend,
  min/max band across repeats on the p95 (the SLO line);
- ``batch_throughput_curve`` — throughput rows/s and per-request p50 latency
  vs batch size, two panels;
- ``backend_comparison_slope`` — paired native→ONNX p50 slope graph per
  concurrency cell, annotated with the ratio;
- ``footprint_cost_bars`` — fresh-process RSS, image size breakdown, and the
  electricity cost per 1k predictions, three panels.
"""

from typing import Any

import plotly.graph_objects as go
from plotly.subplots import make_subplots
from portfolio_core.plotting import add_takeaway, apply_theme

BACKEND_COLORS = {"native": "#38bdf8", "onnx": "#2dd4bf"}
BACKEND_LABELS = {"native": "native (lightgbm)", "onnx": "ONNX Runtime"}
#: Repeat-min/max band fills, keyed by backend (matching line colors at 12%).
_BAND_RGBA = {"native": "rgba(56, 189, 248, 0.12)", "onnx": "rgba(45, 212, 191, 0.12)"}


def _backend_cells(metrics: dict[str, Any], backend: str, block: str) -> dict[str, Any]:
    cells: dict[str, Any] = metrics["serving"][backend][block]
    return cells


def latency_concurrency_lines(metrics: dict[str, Any]) -> go.Figure:
    """Median p50/p95/p99 latency vs concurrency; band = repeat min/max."""
    levels = sorted(int(c[1:]) for c in metrics["serving"]["native"]["concurrency"])
    fig = go.Figure()
    dash = {"p50_s": "solid", "p95_s": "dash", "p99_s": "dot"}
    for backend in ("native", "onnx"):
        cells = _backend_cells(metrics, backend, "concurrency")
        for metric in ("p50_s", "p95_s", "p99_s"):
            ys = [cells[f"c{c}"][metric] for c in levels]
            fig.add_scatter(
                x=levels,
                y=ys,
                mode="lines+markers",
                name=f"{BACKEND_LABELS[backend]} {metric[:3]}",
                line={"color": BACKEND_COLORS[backend], "dash": dash[metric], "width": 2},
                marker={"color": BACKEND_COLORS[backend], "size": 8},
            )
        lo = [cells[f"c{c}"]["p95_s_min"] for c in levels]
        hi = [cells[f"c{c}"]["p95_s_max"] for c in levels]
        fig.add_scatter(
            x=levels,
            y=hi,
            mode="lines",
            name="p95 repeat max",
            line={"color": BACKEND_COLORS[backend], "width": 0},
            showlegend=False,
        )
        fig.add_scatter(
            x=levels,
            y=lo,
            mode="lines",
            name="p95 repeat min",
            line={"color": BACKEND_COLORS[backend], "width": 0},
            fill="tonexty",
            fillcolor=_BAND_RGBA[backend],
            showlegend=False,
        )
    apply_theme(fig, height=620)
    native_c4_p95 = metrics["serving"]["native"]["concurrency"]["c4"]["p95_s"]
    native_c16_p95 = metrics["serving"]["native"]["concurrency"]["c16"]["p95_s"]
    fig.update_layout(
        title=(
            f"Native p95 stays under {native_c4_p95 * 1000:.0f} ms to c=4, "
            f"then reaches {native_c16_p95 * 1000:.0f} ms at c=16"
        ),
        xaxis_title="concurrency (clients)",
        yaxis_title="latency (log scale)",
        margin={"l": 90, "r": 140, "t": 140, "b": 70},
    )
    fig.update_xaxes(type="log", tickmode="array", tickvals=levels)
    fig.update_yaxes(
        type="log",
        tickmode="array",
        tickvals=[0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5],
        ticktext=["1 ms", "2 ms", "5 ms", "10 ms", "20 ms", "50 ms", "100 ms", "200 ms", "500 ms"],
    )
    best = min(
        metrics["serving"], key=lambda b: metrics["serving"][b]["concurrency"]["c1"]["p50_s"]
    )
    native_c4_p50 = metrics["serving"]["native"]["concurrency"]["c4"]["p50_s"]
    native_c16_p50 = metrics["serving"]["native"]["concurrency"]["c16"]["p50_s"]
    add_takeaway(
        fig,
        f"Single uvicorn worker on one laptop: native p50 rises from "
        f"{native_c4_p50 * 1000:.1f} ms at c=4 to {native_c16_p50 * 1000:.1f} ms at c=16 "
        f"({native_c16_p50 / native_c4_p50:.1f}x), then continues rising; shared-CPU "
        f"contention is a hypothesis.<br>Fastest single-request backend: "
        f"{BACKEND_LABELS[best]}. Warm-up excluded; median of "
        f"{metrics['serving']['native']['concurrency']['c1']['repeats']} repeats.<br>"
        f"n = {metrics['serving']['native']['concurrency']['c1']['n_requests']} requests per cell.",
    )
    return fig


def batch_throughput_curve(metrics: dict[str, Any]) -> go.Figure:
    """Throughput (rows/s) and per-request p50 latency vs batch size."""
    sizes = [int(c[1:]) for c in metrics["serving"]["native"]["batch"]]
    # Largest batch cell, robust to metrics.json key order (sorted on disk).
    largest = max(sizes)
    fig = make_subplots(
        rows=1,
        cols=2,
        column_titles=["throughput (rows/s)", "per-request p50 latency (s)"],
        horizontal_spacing=0.09,
    )
    for backend in ("native", "onnx"):
        cells = _backend_cells(metrics, backend, "batch")
        fig.add_scatter(
            x=sizes,
            y=[cells[f"b{b}"]["throughput_rps"] for b in sizes],
            mode="lines+markers",
            name=BACKEND_LABELS[backend],
            legendgroup=backend,
            line={"color": BACKEND_COLORS[backend], "width": 2},
            marker={"color": BACKEND_COLORS[backend], "size": 8},
            row=1,
            col=1,
        )
        fig.add_scatter(
            x=sizes,
            y=[cells[f"b{b}"]["p50_s"] for b in sizes],
            mode="lines+markers",
            name=BACKEND_LABELS[backend],
            legendgroup=backend,
            showlegend=False,
            line={"color": BACKEND_COLORS[backend], "width": 2, "dash": "dash"},
            marker={"color": BACKEND_COLORS[backend], "size": 8},
            row=1,
            col=2,
        )
    apply_theme(fig, height=600)
    onnx_t = metrics["serving"]["onnx"]["batch"][f"b{largest}"]["throughput_rps"]
    native_t = metrics["serving"]["native"]["batch"][f"b{largest}"]["throughput_rps"]
    onnx_growth = onnx_t / metrics["serving"]["onnx"]["batch"]["b1"]["throughput_rps"]
    native_growth = native_t / metrics["serving"]["native"]["batch"]["b1"]["throughput_rps"]
    fig.update_layout(
        title=(
            f"Batches of {largest} rows reach {native_t / 1000:.0f}k rows/s native, "
            f"{onnx_t / 1000:.0f}k ONNX"
        ),
        margin={"l": 90, "r": 140, "t": 140, "b": 70},
    )
    fig.update_xaxes(type="log", title_text="batch size (rows/request)", row=1, col=1)
    fig.update_xaxes(type="log", title_text="batch size (rows/request)", row=1, col=2)
    fig.update_yaxes(title_text="throughput (rows/s)", row=1, col=1)
    fig.update_yaxes(title_text="p50 latency (s/request)", row=1, col=2)
    native_b32 = metrics["serving"]["native"]["batch"].get("b32", {}).get("p50_s")
    native_b128 = metrics["serving"]["native"]["batch"].get("b128", {}).get("p50_s")
    ratio_note = (
        f"native p50 rises {native_b128 / native_b32:.1f}x from batch 32 to 128"
        if native_b32 and native_b128
        else "native p50 rises with batch size"
    )
    add_takeaway(
        fig,
        f"Batch cells run saturated (all {metrics['bench_protocol']['batch_requests_per_size']} "
        f"requests in flight); {ratio_note}<br>"
        f"(queueing and computation not separated). Throughput rises native "
        f"{native_growth:.0f}x and ONNX {onnx_growth:.0f}x from size 1 to {largest} "
        f"({native_t:.0f} and {onnx_t:.0f} rows/s).",
    )
    return fig


def backend_comparison_slope(metrics: dict[str, Any]) -> go.Figure:
    """Paired native→ONNX p50 slope graph per concurrency cell."""
    levels = sorted(int(c[1:]) for c in metrics["serving"]["native"]["concurrency"])
    fig = go.Figure()
    ratios: list[float] = []
    for c in levels:
        native_p50 = metrics["serving"]["native"]["concurrency"][f"c{c}"]["p50_s"]
        onnx_p50 = metrics["serving"]["onnx"]["concurrency"][f"c{c}"]["p50_s"]
        ratio = onnx_p50 / native_p50 if native_p50 else float("nan")
        ratios.append(ratio)
        fig.add_scatter(
            x=[0, 1],
            y=[native_p50, onnx_p50],
            mode="lines+markers+text",
            name=f"c={c}",
            text=["", f"x{ratio:.2f}"],
            textposition="middle right",
            line={"width": 2},
            marker={"size": 10},
        )
    fig.add_annotation(x=0, y=1.02, yref="paper", text="native", showarrow=False)
    fig.add_annotation(x=1, y=1.02, yref="paper", text="onnx", showarrow=False)
    apply_theme(fig, height=600)
    times = "\u00d7"
    dash = "\u2013"
    span = f"(ONNX {times}{min(ratios):.2f}{dash}{times}{max(ratios):.2f})" if ratios else ""
    if ratios and all(r > 1.0 for r in ratios):
        title = f"Native p50 is lower at every concurrency level {span}"
    elif ratios and all(r < 1.0 for r in ratios):
        title = f"ONNX p50 is lower at every concurrency level {span}"
    else:
        title = f"Native vs ONNX p50 across concurrency levels {span}"
    fig.update_layout(
        title=title,
        yaxis_title="p50 latency (s)",
        margin={"l": 90, "r": 160, "t": 140, "b": 70},
    )
    fig.update_xaxes(range=[-0.15, 1.25], showticklabels=False, title_text="backend")
    add_takeaway(
        fig,
        "Paired on identical request streams (seed 42; backends run sequentially, not "
        "interleaved); point labels show ONNX/native p50 ratio (< 1.0 means ONNX is faster).<br>"
        "Both backends pinned to 1 thread (LightGBM num_threads=1; ONNX "
        "intra/inter_op_num_threads=1); parity is gated at the artifact level.",
    )
    return fig


def footprint_cost_bars(metrics: dict[str, Any]) -> go.Figure:
    """Three panels: RSS, image size breakdown, electricity cost per 1k preds."""
    # H8: short bar labels in this dense 1x3 — the full BACKEND_LABELS strings
    # rotated into the neighbouring panel at narrow widths.
    short_backend = {"native": "lgbm", "onnx": "ONNX"}
    docker = metrics["docker"]
    mixed_units = bool(docker.get("measured")) and docker.get("size_unit") != "MB"
    image_axis = "image size (mixed MB/MiB)" if mixed_units else "image size (MB)"
    fig = make_subplots(
        rows=1,
        cols=3,
        column_titles=[
            "fresh-process RSS (MB)",
            image_axis,
            "cost per 1k predictions (USD)",
        ],
        horizontal_spacing=0.12,
    )
    backends = ["native", "onnx"]
    fig.add_bar(
        x=[short_backend[b] for b in backends],
        y=[metrics["serving"][b]["rss_mb"]["median"] for b in backends],
        marker={"color": [BACKEND_COLORS[b] for b in backends]},
        showlegend=False,
        row=1,
        col=1,
    )
    slim = metrics["analysis"].get("docker_slim", {})
    if docker.get("measured"):
        image_x = ["runtime base", "venv (deps)", "model"]
        image_y = [docker["base_python_slim_mb"], docker["venv_mb"], docker["models_mb"]]
        image_colors = ["#64748b", "#a78bfa", "#2dd4bf"]
        if slim.get("measured"):
            image_x.append("ONNX-only slim")
            image_y.append(slim["total_mb"])
            image_colors.append("#fbbf24")
        fig.add_bar(
            x=image_x,
            y=image_y,
            marker={"color": image_colors},
            showlegend=False,
            row=1,
            col=2,
        )
    cost = metrics["cost"]["cost_per_1k_predictions_usd"]
    fig.add_bar(
        x=[short_backend[b] for b in backends],
        y=[cost[b] for b in backends],
        marker={"color": [BACKEND_COLORS[b] for b in backends]},
        showlegend=False,
        row=1,
        col=3,
    )
    apply_theme(fig, height=600)
    if docker.get("measured"):
        fp_title = f"Full image {docker['total_mb']:.0f} MB" + (
            f"; ONNX-only slim {slim['total_mb']:.0f} MB" if slim.get("measured") else ""
        )
    else:
        fp_title = "Image size not measured (daemon unavailable); RSS and cost measured"
    fig.update_layout(
        title=fp_title,
        margin={"l": 90, "r": 140, "t": 180, "b": 70},
    )
    fig.update_yaxes(title_text="RSS (MB)", row=1, col=1)
    fig.update_yaxes(title_text=image_axis, row=1, col=2)
    fig.update_yaxes(title_text="USD per 1k predictions", row=1, col=3)
    if docker.get("measured"):
        slim_text = (
            f"ONNX-only slim total {slim['total_mb']:.0f} MB; the slim-build delta supports "
            "framework weight; no per-package split was measured.<br>"
            if slim.get("measured")
            else ""
        )
        if mixed_units:
            image_text = (
                f"Committed image measurements mix units: base "
                f"{docker['base_python_slim_mb']:.0f} MB and full image total "
                f"{docker['total_mb']:.0f} MB; venv {docker['venv_mb']:.0f} MiB and model "
                f"{docker['models_mb']:.0f} MiB, so the parts do not sum to the total.<br>"
            )
        else:
            image_text = (
                f"Image measurements use decimal MB: base {docker['base_python_slim_mb']:.0f}; "
                f"venv {docker['venv_mb']:.0f}; model {docker['models_mb']:.0f}; full image "
                f"total {docker['total_mb']:.0f}.<br>"
            )
        add_takeaway(
            fig,
            f"{image_text}{slim_text}Cost uses measured throughput at concurrency 16; the "
            f"{metrics['cost']['system_load_watts']:.0f} W / "
            f"${metrics['cost']['usd_per_kwh']:.2f} per kWh figures are declared assumptions "
            f"(no wall meter), the same framing as experiment 08.",
        )
    else:
        add_takeaway(
            fig,
            "Docker daemon unavailable at bench time — image size not measured; cost uses "
            "measured throughput at concurrency 16 (wattage declared, no wall meter).",
        )
    return fig


def build_figures(metrics: dict[str, Any]) -> dict[str, go.Figure]:
    """The committed figure set, keyed by filename stem."""
    return {
        "latency_concurrency_lines": latency_concurrency_lines(metrics),
        "batch_throughput_curve": batch_throughput_curve(metrics),
        "backend_comparison_slope": backend_comparison_slope(metrics),
        "footprint_cost_bars": footprint_cost_bars(metrics),
    }
