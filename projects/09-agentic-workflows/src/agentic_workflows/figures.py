"""Story figures for the evaluation report (plotly, dark theme).

Four single-run builders — the suite summary, the tool-usage matrix, the node
waterfall, and cost/latency bars — plus :func:`suite_figures`, the bundle
the report builder writes as ``.html`` + ``.json`` pairs, and
:func:`live_repeats_figure`, the per-task pass-count chart over the repeated
live runs (built from ``repeats_summary.json`` by the ``repeats`` CLI command,
never by the single-run evaluate stage). All figures are
deterministic renderings of the graded report; ids are stable (ADR-0005:
interactive figures are canonical). The workflow graph itself is a mermaid
diagram in the story/docs, not a plotly figure.
"""

from __future__ import annotations

import json
from typing import Any, cast

import plotly.graph_objects as go
from portfolio_core.plotting import add_takeaway, apply_theme
from portfolio_eval.intervals import wilson_interval
from pydantic_evals.reporting import EvaluationReport

from agentic_workflows.config import EvalConfig
from agentic_workflows.schemas import EvalTask, TaskRunRecord

#: Canonical column order of the tool-usage matrix figure.
SUITE_TOOLS: tuple[str, ...] = (
    "search_handbook",
    "search_documents",
    "calculator",
    "unit_convert",
    "note_store",
)


def _score(
    report: EvaluationReport[EvalTask, TaskRunRecord, None], case_name: str, evaluator: str
) -> float:
    case = next((c for c in report.cases if c.name == case_name), None)
    if case is None:
        return 0.0
    # Scalar evaluator outputs land in `assertions`; `scores` holds structured metrics.
    result = case.assertions.get(evaluator) or case.scores.get(evaluator)
    if result is None:
        return 0.0
    value = result.value
    return float(value) if isinstance(value, int | float) else 0.0


def _committed_pass_intervals(config: EvalConfig | None) -> dict[str, Any]:
    if config is None:
        return {}
    metrics_path = config.reports_dir / "metrics.json"
    if not metrics_path.exists():
        return {}
    return cast(
        dict[str, Any],
        json.loads(metrics_path.read_text(encoding="utf-8"))["detail"]["heldout"][
            "pass_rate_intervals"
        ],
    )


def _pass_interval(
    split: str,
    row: str,
    passed: int,
    total: int,
    committed_intervals: dict[str, Any],
) -> tuple[float, float]:
    key = None
    if split.startswith("held-out answers"):
        key = {"answers": "answer_success", "exact tool set": "tool_selection"}.get(row)
    elif split.startswith("should-fail probes") and row == "graceful refusals":
        key = "should_fail_pass_rate"
    elif split.startswith("held-out all tasks"):
        key = {"step budget": "step_budget", "latency budget": "latency_budget"}.get(row)
    committed = committed_intervals.get(key) if key else None
    if committed and committed["n"] == total and committed["passed"] == passed:
        return committed["wilson95"]["lo"], committed["wilson95"]["hi"]
    return wilson_interval(passed, total)


def _fig_suite_summary(
    report: EvaluationReport[EvalTask, TaskRunRecord, None],
    config: EvalConfig | None,
) -> go.Figure:
    """Outcomes by split — the whole verification story in one chart.

    Grouped horizontal bars over four graded splits: the tuning suite (all
    four graders), held-out answer tasks (answers + exact tool set),
    should-fail probes (graceful refusals), and all held-out tasks (step and
    latency budgets). Held-out counts are graded offline from
    ``data/heldout_records.json`` when present; when the held-out artifacts
    are absent (e.g. a bare synthetic report in tests) those bars are simply
    omitted.
    """
    entries: list[tuple[str, str, int, int]] = []

    def _add(split: str, row: str, passed: int, total: int) -> None:
        entries.append((split, row, passed, total))

    for grader, row in (
        ("AnswerSuccess", "answers"),
        ("ToolSelection", "exact tool set"),
        ("StepBudget", "step budget"),
        ("LatencyBudget", "latency budget"),
    ):
        passed = sum(1 for case in report.cases if _score(report, case.name, grader) == 1.0)
        _add(f"tuning suite ({len(report.cases)} tasks)", row, passed, len(report.cases))

    # Held-out split: grade the recorded held-out run offline (deterministic).
    if config is not None:
        try:
            from agentic_workflows import evals

            if config.heldout_records_path.exists():
                tasks = (
                    evals.parse_tasks(config.heldout_tasks_path.read_text(encoding="utf-8"))
                    if config.heldout_tasks_path.exists()
                    else list(evals.HELDOUT_SUITE)
                )
                heldout_report = evals.evaluate_records(
                    evals.load_records(config.heldout_records_path), tasks=tasks
                )
                answer_cases = [
                    c for c in heldout_report.cases if c.inputs.expected_behavior == "answer"
                ]
                refuse_cases = [
                    c for c in heldout_report.cases if c.inputs.expected_behavior == "refuse"
                ]
                for grader, row in (
                    ("AnswerSuccess", "answers"),
                    ("ToolSelection", "exact tool set"),
                ):
                    passed = sum(
                        1
                        for case in answer_cases
                        if _score(heldout_report, case.name, grader) == 1.0
                    )
                    _add(f"held-out answers ({len(answer_cases)})", row, passed, len(answer_cases))
                passed = sum(
                    1
                    for case in refuse_cases
                    if _score(heldout_report, case.name, "RefusalSuccess") == 1.0
                )
                _add(
                    f"should-fail probes ({len(refuse_cases)})",
                    "graceful refusals",
                    passed,
                    len(refuse_cases),
                )
                for grader, row in (
                    ("StepBudget", "step budget"),
                    ("LatencyBudget", "latency budget"),
                ):
                    passed = sum(
                        1
                        for case in heldout_report.cases
                        if _score(heldout_report, case.name, grader) == 1.0
                    )
                    _add(
                        f"held-out all tasks ({len(heldout_report.cases)})",
                        row,
                        passed,
                        len(heldout_report.cases),
                    )
        except (OSError, ValueError, KeyError):
            pass  # held-out artifacts missing or unreadable: tuning bars only

    splits = list(dict.fromkeys(split for split, _, _, _ in entries))
    rows = list(dict.fromkeys(row for _, row, _, _ in entries))
    # Hue-separated palette: all four split groups must be unmistakable at
    # embedded size — teal/sky read as one.
    color_cycle = ["#2dd4bf", "#fbbf24", "#a78bfa", "#f472b6"]

    committed_intervals = _committed_pass_intervals(config)

    fig = go.Figure()
    for index, split in enumerate(splits):
        by_row = {row: (passed, total) for s, row, passed, total in entries if s == split}
        rates: list[float | None] = []
        error_plus: list[float | None] = []
        error_minus: list[float | None] = []
        for row in rows:
            if row not in by_row:
                rates.append(None)
                error_plus.append(None)
                error_minus.append(None)
                continue
            passed, total = by_row[row]
            rate = passed / total
            lo, hi = _pass_interval(split, row, passed, total, committed_intervals)
            rates.append(rate)
            error_plus.append(hi - rate)
            error_minus.append(rate - lo)
        fig.add_bar(
            name=split,
            y=rows,
            x=rates,
            error_x={
                "type": "data",
                "symmetric": False,
                "array": error_plus,
                "arrayminus": error_minus,
                "color": "#cbd5e1",
                "thickness": 1.5,
                "width": 5,
            },
            text=[f"{by_row[row][0]}/{by_row[row][1]}" if row in by_row else "" for row in rows],
            orientation="h",
            marker={"color": color_cycle[index % len(color_cycle)]},
            textposition="inside",
            insidetextanchor="start",
            textfont={"size": 14, "color": "#ffffff"},
            hovertemplate="%{y} — " + split + ": %{x:.1%} pass rate<extra></extra>",
        )

    fig.update_layout(
        barmode="group",
        xaxis={
            "title": {"text": "pass rate (Wilson 95% whiskers)", "font": {"size": 15}},
            "range": [0, 1.08],
            "tickformat": ".0%",
            "tickfont": {"size": 14},
        },
        yaxis={
            "title": "",
            "categoryorder": "array",
            "categoryarray": rows,
            "tickfont": {"size": 14},
        },
        bargap=0.3,
    )
    apply_theme(fig)
    # Headline states the answer/refusal and latency findings.
    answers_ok = all(p == t for _, row, p, t in entries if row == "answers")
    probes = [(p, t) for _, row, p, t in entries if row == "graceful refusals"]
    if answers_ok and probes:
        passed, total = probes[0]
        title = (
            f"Every answer task passes; {total - passed} of {total} refusal probes "
            "failed in the first recorded run"
        )
    else:
        title = "Graded outcomes by split and grader"
    latency = next(
        (
            (p, t)
            for split, row, p, t in entries
            if split.startswith("held-out all tasks") and row == "latency budget"
        ),
        None,
    )
    if latency is not None:
        passed, total = latency
        title += f"; latency {passed}/{total} ({total - passed} misses)"
    fig.update_layout(
        title=title,
        # Margin exception (house standard l=70): the row labels ("graceful
        # refusals", "exact tool set", ...) need the deeper left margin.
        margin={"l": 135},
    )
    add_takeaway(
        fig,
        "legacy recorded run, each task once — bars show pass rates with Wilson 95% "
        "whiskers; text retains passed/total counts",
    )
    return fig


def _fig_tool_usage_matrix(cases: list[Any]) -> go.Figure:
    """Tasks x tools heatmap of per-call counts from the captured tool traces.

    Every cell with calls is annotated with its count, so the over-call noise
    (unplanned ``note_store`` / ``search_documents`` / ``calculator``) reads at
    a glance: one bright cell is a planned call, a bright *column* under a
    tool that few tasks expect is the exact-set miss driver.
    """
    names = [case.name for case in cases]
    matrix: list[list[int]] = []
    for tool in SUITE_TOOLS:
        row: list[int] = []
        for case in cases:
            call_names = [c.name for c in case.output.tool_calls] or list(case.output.tools_used)
            row.append(sum(1 for name in call_names if name == tool))
        matrix.append(row)
    text = [[str(value) if value > 0 else "" for value in row] for row in matrix]
    fig = go.Figure(
        data=[
            go.Heatmap(
                z=matrix,
                x=names,
                y=list(SUITE_TOOLS),
                text=text,
                texttemplate="%{text}",
                showscale=False,
                colorscale=[
                    [0.0, "#132238"],
                    [0.25, "#155e75"],
                    [0.5, "#0d9488"],
                    [0.75, "#2dd4bf"],
                    [1.0, "#a7f3d0"],
                ],
                zmin=0,
                hovertemplate="%{y} on %{x}: %{z} call(s)<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        xaxis_title="task",
        yaxis_title="",
    )
    apply_theme(fig)
    # Dynamic takeaway: with zero out-of-set calls the run is clean; otherwise
    # name the tool with the most unplanned invocations.
    extra_totals = {
        tool: sum(
            1
            for case in cases
            for name in ([c.name for c in case.output.tool_calls] or case.output.tools_used)
            if name == tool and tool not in case.inputs.expected_tools
        )
        for tool in SUITE_TOOLS
    }
    clean = sum(extra_totals.values()) == 0
    fig.update_layout(
        title=(
            "Every tool call was in the plan: zero out-of-set calls"
            if clean
            else "Tool calls per task x tool"
        ),
        # Margin exception (house standard l=70): tool names ("search_handbook")
        # on the y-axis need the deeper left margin.
        margin={"l": 135},
    )
    if clean:
        add_takeaway(
            fig,
            "calls per task (columns) x tool (rows); zero out-of-set calls this run",
        )
        return fig
    loudest = max(SUITE_TOOLS, key=lambda t: extra_totals[t])
    loudest_tasks = sum(
        1
        for case in cases
        if any(c.name == loudest for c in case.output.tool_calls)
        or loudest in case.output.tools_used
    )
    add_takeaway(
        fig,
        f"calls outside a task's expected set are unplanned; loudest: {loudest} "
        f"x{extra_totals[loudest]} across {loudest_tasks}/{len(cases)} tasks",
    )
    return fig


def _fig_node_waterfall(cases: list[Any]) -> go.Figure:
    """Per-task stacked node visits: one segment per ``steps[]`` entry.

    Segment width is that visit's latency; labels are ``plan`` / ``execute``
    (``#2``, ``#3`` for repeat visits — repair and critique-driven re-runs) /
    ``critique``. A runaway task reads as ONE giant segment (t14: ~260 s
    inside a single execute visit), not a stack of retries. The x-range spans
    the data max x 1.15 — no axis-length budget line; the budget is a single
    arrow annotation near the top.
    """
    names = [case.name for case in cases]
    segments: dict[str, dict[str, tuple[float, int, int]]] = {}
    first_pos: dict[str, int] = {}
    for case in cases:
        seen: dict[str, int] = {}
        for pos, trace in enumerate(case.output.steps):
            seen[trace.node] = seen.get(trace.node, 0) + 1
            label = trace.node if seen[trace.node] == 1 else f"{trace.node} #{seen[trace.node]}"
            segments.setdefault(label, {})[case.name] = (
                trace.latency_s,
                trace.input_tokens,
                trace.output_tokens,
            )
            first_pos.setdefault(label, pos)
    labels = sorted(segments, key=lambda label: first_pos[label])

    node_color = {"plan": "#38bdf8", "execute": "#2dd4bf", "critique": "#a78bfa"}
    fig = go.Figure()
    for label in labels:
        node = label.split(" ")[0]
        repeat = label != node
        latencies: list[float] = []
        hover: list[str] = []
        text: list[str] = []
        for name in names:
            visit = segments[label].get(name)
            if visit is None:
                latencies.append(0.0)
                hover.append("")
                text.append("")
            else:
                latency, in_tokens, out_tokens = visit
                latencies.append(latency)
                hover.append(
                    f"{name} · {label}: {latency:.1f}s, {in_tokens} in + {out_tokens} out tokens"
                )
                text.append(f"{latency:.0f}s" if latency >= 60 else "")
        fig.add_bar(
            name=label,
            y=names,
            x=latencies,
            orientation="h",
            marker={
                "color": node_color[node],
                "opacity": 0.65 if repeat else 1.0,
            },
            hovertext=hover,
            hovertemplate="%{hovertext}<extra></extra>",
            text=text,
            textposition="inside",
        )
    budget = max((case.inputs.latency_budget_s for case in cases), default=60.0)
    # x-range follows the data, not the budget: widest stacked task x 1.15.
    task_totals = [sum(trace.latency_s for trace in case.output.steps) for case in cases]
    data_max = max(task_totals, default=0.0)
    x_max = data_max * 1.15 if data_max else 1.0
    # The budget (60 s) sits beyond the data-driven x-range, so the annotation
    # marks it near the top edge with an arrow instead of a full-height line.
    budget_annotation = {
        "xref": "x",
        "yref": "paper",
        "x": min(budget, x_max * 0.80),
        "y": 0.96,
        "text": f"{budget:.0f} s budget",
        "showarrow": True,
        "arrowhead": 2,
        "arrowsize": 1.2,
        "arrowcolor": "#f472b6",
        "ax": min(budget, x_max * 0.80) - x_max * 0.18,
        "ay": 0.96,
        "font": {"size": 11, "color": "#f472b6"},
    }
    fig.update_layout(
        barmode="stack",
        xaxis={"title": "seconds", "range": [0, x_max]},
        yaxis={"title": "", "autorange": "reversed"},
        # Thicker bars: tighter gap than the theme default.
        bargap=0.15,
        annotations=[budget_annotation],
    )
    apply_theme(fig)
    widest: tuple[str, str, float] | None = None
    node_totals: dict[str, float] = {}
    for label, per_task in segments.items():
        node = label.split(" ")[0]
        node_totals[node] = node_totals.get(node, 0.0) + sum(v[0] for v in per_task.values())
        for task_name, (latency, _, _) in per_task.items():
            if widest is None or latency > widest[2]:
                widest = (task_name, label, latency)
    # Headline states the finding: the dominant node by total visit time and
    # the single widest visit, both from the segments above.
    if widest is not None and node_totals:
        task_name, label, latency = widest
        dominant = max(node_totals, key=lambda n: node_totals[n])
        title = (
            f"{dominant.capitalize()} dominates task time; the slowest single visit is "
            f"{task_name} {label.capitalize()} at {latency:.0f} s"
        )
    else:
        title = "Per-task node visits stacked by latency"
    fig.update_layout(title=title)
    if widest is not None:
        task_name, label, latency = widest
        add_takeaway(
            fig,
            f"segment = one node visit (width = latency); #2/#3 = repeats; "
            f"widest: {task_name} {label} {latency:.0f}s",
        )
    else:
        add_takeaway(fig, "no node visits recorded.")
    return fig


def _fig_cost_latency_bars(cases: list[Any], config: EvalConfig | None) -> go.Figure:
    """Stacked tokens + cloud-equivalent cost + latency vs budget (kept)."""
    names = [case.name for case in cases]
    durations = [case.output.duration_s for case in cases]
    budgets = [case.inputs.latency_budget_s for case in cases]
    in_rate = config.usd_per_mtok_input if config is not None else 1.0
    out_rate = config.usd_per_mtok_output if config is not None else 4.0
    input_tokens = [case.output.input_tokens for case in cases]
    output_tokens = [case.output.output_tokens for case in cases]
    costs = [
        (i / 1e6 * in_rate + o / 1e6 * out_rate)
        for i, o in zip(input_tokens, output_tokens, strict=True)
    ]
    totals = [i + o for i, o in zip(input_tokens, output_tokens, strict=True)]
    cost_labels = [f"${c:.4f}" for c in costs]
    fig = go.Figure(
        data=[
            go.Bar(name="input tokens", x=names, y=input_tokens, marker={"color": "#2dd4bf"}),
            go.Bar(name="output tokens", x=names, y=output_tokens, marker={"color": "#38bdf8"}),
            go.Scatter(
                name="cloud-equivalent cost per task",
                x=names,
                y=totals,
                text=cost_labels,
                mode="text",
                textposition="top center",
                textfont={"size": 11, "color": "#fbbf24"},
                # Direct series labels (the $ amounts above the bars) replace
                # the legend entry — a text-mode swatch would render as "Aa".
                showlegend=False,
                hoverinfo="skip",
            ),
            go.Scatter(
                name="latency",
                x=names,
                y=durations,
                mode="lines+markers",
                line={"color": "#a78bfa"},
                yaxis="y2",
            ),
            go.Scatter(
                name="latency budget",
                x=names,
                y=budgets,
                mode="lines",
                line={"dash": "dash", "color": "#f472b6"},
                yaxis="y2",
            ),
        ]
    )
    budget = max(budgets, default=60.0)
    fig.update_layout(
        barmode="stack",
        xaxis_title="task",
        yaxis={"title": "tokens", "range": [0, max(totals, default=1) * 1.2]},
        yaxis2={
            "title": {"text": "seconds", "standoff": 12},
            "overlaying": "y",
            "side": "right",
            "range": [0, budget * 1.15],
        },
        # Legend exception (house standard is right-side): the secondary
        # "seconds" axis title already occupies the right margin, so the
        # legend sits below the plot; the deeper bottom margin fits it.
        legend={"orientation": "h", "yanchor": "top", "y": -0.16, "x": 0, "xanchor": "left"},
    )
    apply_theme(fig)
    # No "$" in this takeaway: plotly parses PAIRS of $...$ in one string as
    # TeX math (escapes do not help), which rendered the amounts as an italic
    # "0.12cloud-equivalent" mess. Single-$ strings (title, bar labels) are
    # safe; multi-amount prose uses "USD".
    # Headline states the finding: every task under the latency budget, and
    # the whole-suite cloud-equivalent cost, both from the bars above.
    if all(d <= b for d, b in zip(durations, budgets, strict=True)):
        title = (
            f"All {len(cases)} practice tasks finish under the {budget:.0f} s deadline "
            f"at about ${sum(costs):.2f} per suite"
        )
    else:
        title = "Tokens, cloud-equivalent cost, latency per task"
    fig.update_layout(
        title=title,
        margin={"b": 110},
    )
    add_takeaway(
        fig,
        f"tokens (left) + cloud-cost labels (1.00/4.00 USD/Mtok); "
        f"latency vs dashed {budgets[0]:.0f}s budget",
    )
    return fig


def live_repeats_figure(summary: dict[str, Any]) -> go.Figure:
    """Per-task pass count across the repeated hosted live runs (pass-4 E7).

    One bar per held-out task: in how many of the ``n_runs`` identical live
    runs every applicable grader passed (answers: answer + exact tool set +
    both budgets; probes: refusal + both budgets). Built from
    ``repeats_summary.json`` by :func:`agentic_workflows.repeats.write_repeats_report`
    — deliberately NOT part of :func:`suite_figures`, so the DVC ``evaluate``
    stage (single-run grading) never touches it.
    """
    per_task = summary["per_task"]
    n_runs = summary["n_runs"]
    names = sorted(per_task)
    counts = [int(per_task[name]["pass_count"]) for name in names]
    colors = ["#2dd4bf" if count == n_runs else "#fbbf24" for count in counts]
    fig = go.Figure(
        data=[
            go.Bar(
                x=names,
                y=counts,
                marker={"color": colors},
                text=[f"{count}/{n_runs}" for count in counts],
                textposition="inside",
                textfont={"size": 13},
                hovertemplate="%{x}: passed %{y}/" + str(n_runs) + " live runs<extra></extra>",
                showlegend=False,
            )
        ]
    )
    fig.update_layout(
        xaxis={"title": "", "tickfont": {"size": 13}},
        # No authored y-range: bars pin the zero baseline and plotly autoranges
        # past the count maximum (an authored window here only risks clipping).
        yaxis={
            "title": {"text": f"live runs passed (of {n_runs})", "font": {"size": 15}},
            "tickmode": "linear",
            "dtick": 1,
            "tickfont": {"size": 14},
        },
        bargap=0.35,
    )
    apply_theme(fig)
    k = summary["pass5"]["k"]
    n = summary["n_tasks"]
    fig.update_layout(
        title=(
            f"{k} of {n} tasks pass all five live runs"
            if n_runs == 5
            else f"{k} of {n} tasks pass all {n_runs} live runs"
        ),
    )
    lat = summary["latency"]
    add_takeaway(
        fig,
        f"one bar per held-out task over {n_runs} identical hosted runs; a pass needs every "
        f"grader green; pooled p50/p95 latency {lat['p50_s']:.1f}/{lat['p95_s']:.1f} s "
        f"over {lat['n_observations']} task-runs",
    )
    return fig


def suite_figures(
    report: EvaluationReport[EvalTask, TaskRunRecord, None],
    config: EvalConfig | None = None,
) -> dict[str, go.Figure]:
    """The four story figures.

    ``suite_summary`` (outcomes by split) replaced ``per_task_grading`` — an
    all-pass per-task histogram explained nothing — and ``agent_architecture``
    moved to a mermaid diagram in the story/docs; the trajectory views made
    possible by per-call tool capture stay: ``tool_usage_matrix`` (calls per
    task per tool), ``node_waterfall`` (per-visit latency stack), and
    ``cost_latency_bars`` (tokens/cost/latency vs budget).
    """
    cases = list(report.cases)
    return {
        "suite_summary": _fig_suite_summary(report, config),
        "cost_latency_bars": _fig_cost_latency_bars(cases, config),
        "tool_usage_matrix": _fig_tool_usage_matrix(cases),
        "node_waterfall": _fig_node_waterfall(cases),
    }
