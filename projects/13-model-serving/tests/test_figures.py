"""Regression tests for serving-figure bands, axes, and units."""

import json
from pathlib import Path

import pytest
from model_serving.figures import (
    backend_comparison_slope,
    batch_throughput_curve,
    footprint_cost_bars,
    latency_concurrency_lines,
)


def _metrics() -> dict[str, object]:
    return json.loads((Path(__file__).resolve().parents[1] / "reports/metrics.json").read_text())


def test_concurrency_figures_use_increasing_levels() -> None:
    metrics = _metrics()

    latency = latency_concurrency_lines(metrics)
    for trace in latency.data:
        assert list(trace.x) == sorted(trace.x)

    slope = backend_comparison_slope(metrics)
    slope_levels = [int(trace.name.removeprefix("c=")) for trace in slope.data]
    assert slope_levels == sorted(slope_levels)


def test_latency_bands_pair_each_p95_max_with_its_min() -> None:
    fig = latency_concurrency_lines(_metrics())

    for offset in (3, 8):
        high, low = fig.data[offset : offset + 2]
        assert high.name == "p95 repeat max"
        assert low.name == "p95 repeat min"
        assert low.fill == "tonexty"
        assert all(hi >= lo for hi, lo in zip(high.y, low.y, strict=True))


def test_batch_axes_and_footprint_units_are_explicit() -> None:
    metrics = _metrics()
    batch = batch_throughput_curve(metrics)
    footprint = footprint_cost_bars(metrics)

    assert batch.layout.yaxis.title.text == "throughput (rows/s)"
    assert batch.layout.yaxis2.title.text == "p50 latency (s/request)"
    assert footprint.layout.yaxis.title.text == "RSS (MB)"
    assert footprint.layout.yaxis2.title.text == "image size (MB)"
    assert footprint.layout.yaxis3.title.text == "USD per 1k predictions"


def test_committed_mixed_image_units_are_explicit() -> None:
    metrics = _metrics()
    metrics["docker"].pop("size_unit", None)
    footprint = footprint_cost_bars(metrics)
    docker = metrics["docker"]
    title = footprint.layout.title.text

    assert footprint.layout.yaxis2.title.text == "image size (mixed MB/MiB)"
    assert f"base {docker['base_python_slim_mb']:.0f} MB" in title
    assert f"venv {docker['venv_mb']:.0f} MiB" in title
    assert f"model {docker['models_mb']:.0f} MiB" in title
    assert f"full image total {docker['total_mb']:.0f} MB" in title
    assert "parts do not sum" in title
    assert title.count("<br>") >= 3  # explicit wrapping keeps the subtitle visible


def test_decimal_image_units_replace_legacy_mixed_unit_warning() -> None:
    metrics = _metrics()
    metrics["docker"]["size_unit"] = "MB"

    footprint = footprint_cost_bars(metrics)
    title = footprint.layout.title.text

    assert footprint.layout.yaxis2.title.text == "image size (MB)"
    assert "Image measurements use decimal MB" in title
    assert "parts do not sum" not in title


def test_committed_figure_titles_state_their_own_data() -> None:
    """Committed figure titles agree with the committed metrics they depict."""
    reports = Path(__file__).resolve().parents[1] / "reports"
    figures = reports / "figures"
    metrics = json.loads((reports / "metrics.json").read_text())

    latency = json.loads((figures / "latency_concurrency_lines.json").read_text())
    ltitle = latency["layout"]["title"]["text"]
    assert ltitle.startswith("Native p95 stays under")
    c4_p95 = metrics["serving"]["native"]["concurrency"]["c4"]["p95_s"]
    assert f"under {c4_p95 * 1000:.0f} ms" in ltitle
    assert latency["layout"]["xaxis"]["tickvals"] == [1, 4, 16, 64]
    assert latency["layout"]["yaxis"]["type"] == "log"
    native_p95 = next(t for t in latency["data"] if t["name"] == "native (lightgbm) p95")
    by_c = dict(zip(native_p95["x"], native_p95["y"], strict=True))
    assert all(v < 2 * c4_p95 for c, v in by_c.items() if c <= 4)
    assert by_c[64] > by_c[16]  # the climb past 16

    batch = json.loads((figures / "batch_throughput_curve.json").read_text())
    btitle = batch["layout"]["title"]["text"]
    largest = max(int(c[1:]) for c in metrics["serving"]["native"]["batch"])
    native_t = metrics["serving"]["native"]["batch"][f"b{largest}"]["throughput_rps"]
    onnx_t = metrics["serving"]["onnx"]["batch"][f"b{largest}"]["throughput_rps"]
    assert btitle.startswith(
        f"Batches of {largest} rows reach {native_t / 1000:.0f}k rows/s native"
    )
    assert f"{onnx_t / 1000:.0f}k ONNX" in btitle
    throughput = [t for t in batch["data"] if max(t["y"]) > 1000]
    assert len(throughput) == 2
    seen = []
    for trace in throughput:
        seen.append(dict(zip(trace["x"], trace["y"], strict=True))[largest])
    # the two traces are the two backends' throughputs at the largest batch
    assert sorted(seen) == pytest.approx(sorted([native_t, onnx_t]))

    slope = json.loads((figures / "backend_comparison_slope.json").read_text())
    stitle = slope["layout"]["title"]["text"]
    ratios = []
    for trace in slope["data"]:
        native_p50, onnx_p50 = trace["y"]
        ratios.append(onnx_p50 / native_p50)
    times = "\u00d7"
    dash = "\u2013"
    span = f"(ONNX {times}{min(ratios):.2f}{dash}{times}{max(ratios):.2f})"
    if all(r > 1.0 for r in ratios):
        assert f"Native p50 is lower at every concurrency level {span}" in stitle
    elif all(r < 1.0 for r in ratios):
        assert f"ONNX p50 is lower at every concurrency level {span}" in stitle
    else:
        assert span in stitle
    assert "point labels show ONNX/native p50 ratio" in stitle

    footprint = json.loads((figures / "footprint_cost_bars.json").read_text())
    ftitle = footprint["layout"]["title"]["text"]
    docker = metrics["docker"]
    assert f"{docker['total_mb']:.0f} MB" in ftitle
    assert "Image measurements use decimal MB" in ftitle
    venv_bar = next(t for t in footprint["data"] if "venv (deps)" in t["x"])
    assert venv_bar["y"][venv_bar["x"].index("venv (deps)")] > 0.5 * docker["total_mb"]
    slim = metrics["analysis"]["docker_slim"]
    slim_bar = next(t for t in footprint["data"] if "ONNX-only slim" in t["x"])
    assert slim_bar["y"][slim_bar["x"].index("ONNX-only slim")] == slim["total_mb"]
