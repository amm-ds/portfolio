"""HTML + markdown report assembly over the committed artifacts.

The HTML report embeds the figures as interactive Plotly divs (the shared
:class:`portfolio_eval.report.EvalReport` builder) and the same mermaid
diagrams the case study carries; ``results.md`` mirrors the tables for the
repo reader. ``build_report_offline`` regenerates the figures and both reports
from ``metrics.json`` — no benchmark re-run needed.
"""

from pathlib import Path
from typing import Any

from portfolio_core.plotting import save_html, save_json
from portfolio_eval.report import EvalReport, mermaid_blocks_from_story

from data_engineering.metrics import ENGINE_ORDER
from data_engineering.tasks import TASKS

REPORT_TITLE = "11 — Data Engineering: pandas vs Polars vs DuckDB vs sqlite"
_LABELS = {"pandas": "pandas", "polars": "Polars", "duckdb": "DuckDB", "sqlite": "sqlite"}
_NA = "n/a"


def _fmt_s(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.3f}" if value < 10 else f"{value:.1f}"


def _fmt_x(value: float | None) -> str:
    return "—" if value is None else f"x{value:.1f}"


def headline_table(metrics: dict[str, Any]) -> str:
    """Task x engine median-time table with speedup columns (sqlite n/a honest)."""
    lines = [
        "| task | pandas | Polars | DuckDB | sqlite | Polars x | DuckDB x | sqlite x | fastest |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for task in TASKS:
        block = metrics["tasks"].get(task.name)
        if block is None:
            continue
        engines = block["engines"]
        ordered = sorted(engines, key=lambda e: engines[e]["time_median_s"])
        fastest = ordered[0]
        fastest_label = _LABELS[fastest]
        if len(ordered) >= 2:
            e0, e1 = engines[ordered[0]], engines[ordered[1]]
            if e0["time_max_s"] >= e1["time_min_s"]:
                fastest_label = f"{_LABELS[ordered[0]]} / {_LABELS[ordered[1]]} (tie)"
        cells = [_fmt_s(engines[e]["time_median_s"]) if e in engines else _NA for e in ENGINE_ORDER]
        speed = [
            _fmt_x(engines[e].get("speedup_vs_pandas")) if e in engines else _NA
            for e in ENGINE_ORDER[1:]
        ]
        lines.append(
            f"| {task.name} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} "
            f"| {speed[0]} | {speed[1]} | {speed[2]} | {fastest_label} |"
        )
    return "\n".join(lines)


def memory_table(metrics: dict[str, Any]) -> str:
    """Task x engine peak-RSS table (fresh-process probes)."""
    lines = [
        "| task | pandas | Polars | DuckDB | sqlite |",
        "|---|---|---|---|---|",
    ]
    for task in TASKS:
        block = metrics["tasks"].get(task.name)
        if block is None:
            continue
        engines = block["engines"]
        cells = [
            (
                f"{engines[e]['peak_rss_mb']:.0f} MB"
                if engines.get(e, {}).get("peak_rss_mb")
                else _NA
            )
            for e in ENGINE_ORDER
        ]
        lines.append(f"| {task.name} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} |")
    return "\n".join(lines)


def cold_table(metrics: dict[str, Any]) -> str:
    """Cold fresh-process read vs warm median for the IO tasks."""
    header = "| IO task | " + " | ".join(f"{_LABELS[e]} cold → warm" for e in ENGINE_ORDER) + " |"
    lines = [
        header,
        "|---|---|---|---|---|",
    ]
    for task in TASKS:
        block = metrics["tasks"].get(task.name)
        if block is None or block["category"] != "io":
            continue
        engines = block["engines"]
        cells = []
        for e in ENGINE_ORDER:
            eng = engines.get(e, {})
            cold, warm = eng.get("cold_s"), eng.get("time_median_s")
            cells.append(f"{_fmt_s(cold)} → {_fmt_s(warm)}" if cold is not None else _NA)
        lines.append(f"| {task.name} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} |")
    return "\n".join(lines)


def scalability_table(metrics: dict[str, Any]) -> str:
    """Scalability study — median seconds per size and log-log slope, per engine."""
    scale = metrics.get("scalability")
    if not scale:
        return ""
    sizes = [int(n) for n in scale["sizes"]]
    header_sizes = " | ".join(
        f"{n // 1_000_000}M" if n % 1_000_000 == 0 else f"{n:,}" for n in sizes
    )
    lines = [
        f"| task | engine | {header_sizes} | log-log slope |",
        "|---|---|---|---|",
    ]
    for task_name, block in scale["tasks"].items():
        for engine in ENGINE_ORDER:
            eng = block["engines"].get(engine)
            if eng is None:
                continue
            times = " | ".join(_fmt_s(eng["by_size"][str(n)]["time_median_s"]) for n in sizes)
            lines.append(
                f"| {task_name} | {_LABELS[engine]} | {times} | {eng['loglog_slope']:.2f} |"
            )
    return "\n".join(lines)


def write_figures(figures: dict[str, Any], figures_dir: Path) -> None:
    """Persist every figure as showcase JSON + docs HTML, dropping stale ones."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    for stale in figures_dir.glob("*.json"):
        if stale.stem not in figures:
            stale.unlink()
            (figures_dir / f"{stale.stem}.html").unlink(missing_ok=True)
    for name, fig in figures.items():
        save_json(fig, figures_dir / f"{name}.json")
        save_html(fig, figures_dir / f"{name}.html")


def build_report(
    metrics: dict[str, Any],
    metadata: dict[str, Any] | None,
    figures: dict[str, Any],
    reports_dir: Path,
    *,
    project_dir: Path,
) -> Path:
    """Assemble report.html + results.md from measured metrics + figures."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    report = EvalReport(title=REPORT_TITLE)
    report.add_html(
        "Protocol",
        "<p>{}</p>".format(metadata["protocol_statement"] if metadata else ""),
    )
    if metadata and "scalability" in metadata:
        report.add_html(
            "Scalability protocol",
            "<p>{}</p>".format(metadata["scalability"]["protocol_statement"]),
        )
    report.add_markdown_table(
        "Headline — median wall time per task (s) + speedup vs pandas", headline_table(metrics)
    )
    report.add_markdown_table(
        "Memory — peak RSS per task (MB, fresh-process probe)", memory_table(metrics)
    )
    report.add_markdown_table(
        "IO tasks — cold fresh-process read → warm median (s)", cold_table(metrics)
    )
    scale_table = scalability_table(metrics)
    if scale_table:
        report.add_markdown_table(
            "Scalability — median time by seeded size (s) + log-log slope", scale_table
        )
    first_plotly = True
    for name, fig in figures.items():
        report.add_figure(
            name.replace("_", " ").title(),
            fig,
            include_plotlyjs=first_plotly,
        )
        first_plotly = False
    for heading, code in mermaid_blocks_from_story(project_dir).items():
        report.add_mermaid(heading, code)
    report.write(reports_dir / "report.html")

    summary = metrics["summary"]["by_engine"]
    geo_lines = "\n".join(
        f"- {_LABELS[e]}: total median time {summary[e]['total_time_s']:.2f}s, "
        f"geomean speedup vs pandas x{summary[e]['geomean_speedup_vs_pandas']}"
        for e in ENGINE_ORDER
        if e in summary
    )
    (reports_dir / "results.md").write_text(
        f"# {REPORT_TITLE}\n\n"
        f"## Headline — median wall time per task (s)\n\n{headline_table(metrics)}\n\n"
        f"## Memory — peak RSS per task (MB)\n\n{memory_table(metrics)}\n\n"
        f"## IO tasks — cold → warm (s)\n\n{cold_table(metrics)}\n\n"
        + (
            f"## Scalability — median time by seeded size (s)\n\n{scale_table}\n\n"
            if scale_table
            else ""
        )
        + f"## By engine\n\n{geo_lines}\n\n"
        "Figures: `reports/figures/` (JSON + HTML). "
        "Full record: `reports/metrics.json`, `reports/evaluation_metadata.json`.\n"
    )
    return reports_dir / "report.html"


def build_report_offline(reports_dir: Path, project_dir: Path) -> Path:
    """Regenerate figures, report.html and results.md from committed metrics."""
    import json

    from data_engineering.figures import build_figures

    metrics = json.loads((reports_dir / "metrics.json").read_text())
    figures = build_figures(metrics)
    write_figures(figures, reports_dir / "figures")
    return build_report(metrics, None, figures, reports_dir, project_dir=project_dir)
