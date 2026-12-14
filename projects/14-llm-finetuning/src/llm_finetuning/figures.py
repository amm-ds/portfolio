"""Plotly figure builders for 14-llm-finetuning (themed via ``portfolio_core.plotting``)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import plotly.graph_objects as go
from portfolio_core.plotting import apply_theme, save_html, save_json


def build_figures(
    metrics: dict[str, Any],
    *,
    sft_runs: dict[str, Any] | None = None,
) -> dict[str, go.Figure]:
    """Build the core Plotly figures from committed ``metrics.json`` and dev SFT curves."""
    figs: dict[str, go.Figure] = {}
    arms: dict[str, Any] = metrics.get("arms", {})
    adopted = str(metrics.get("adopted_system", "P1"))

    # 1. ex_ladder: EX + 95% CI per arm on Spider test and BIRD dev
    arm_order = [a for a in ("F0", "F1", "F2", "F3", "F4", "F5", "P1", "P2") if a in arms]
    fig_ladder = go.Figure()
    for split_key, label in (
        ("spider_test", "Spider test (sealed)"),
        ("bird_dev", "BIRD dev (sealed OOD)"),
    ):
        xs: list[str] = []
        ys: list[float] = []
        err_hi: list[float] = []
        err_lo: list[float] = []
        for a in arm_order:
            cell = arms[a].get(split_key)
            if not cell:
                continue
            ex_pct = float(cell["ex"]) * 100.0
            ci = cell.get("ci95", [cell["ex"], cell["ex"]])
            xs.append(a)
            ys.append(ex_pct)
            err_hi.append(max(0.0, float(ci[1]) * 100.0 - ex_pct))
            err_lo.append(max(0.0, ex_pct - float(ci[0]) * 100.0))
        if xs:
            fig_ladder.add_trace(
                go.Bar(
                    name=label,
                    x=xs,
                    y=ys,
                    error_y={
                        "type": "data",
                        "symmetric": False,
                        "array": err_hi,
                        "arrayminus": err_lo,
                    },
                )
            )
    fig_ladder.update_layout(
        title="Execution Accuracy (EX) Across Baseline Ladder and Tuned Model",
        xaxis_title="System arm",
        yaxis_title="Execution accuracy (%)",
        barmode="group",
    )
    figs["ex_ladder"] = apply_theme(fig_ladder)

    # 2. ex_vs_tokens: EX vs mean output tokens on Spider test
    fig_tok = go.Figure()
    tx: list[float] = []
    ty: list[float] = []
    labels: list[str] = []
    for a in arm_order:
        cell = arms[a].get("spider_test")
        if cell:
            tx.append(float(cell.get("mean_output_tokens", 0.0)))
            ty.append(float(cell["ex"]) * 100.0)
            labels.append(a)
    fig_tok.add_trace(
        go.Scatter(x=tx, y=ty, text=labels, mode="markers+text", textposition="top center")
    )
    fig_tok.update_layout(
        title="Execution Accuracy vs Mean Output Tokens (Spider Test)",
        xaxis_title="Mean output tokens per query",
        yaxis_title="Execution accuracy (%)",
    )
    figs["ex_vs_tokens"] = apply_theme(fig_tok)

    # 3. error_taxonomy_shift: F1 vs adopted
    fig_err = go.Figure()
    f1_ec = dict(arms.get("F1", {}).get("spider_test", {}).get("error_classes", {}))
    p_ec = dict(arms.get(adopted, {}).get("spider_test", {}).get("error_classes", {}))
    classes = sorted(set(f1_ec) | set(p_ec))
    fig_err.add_trace(
        go.Bar(name="F1 (base zero-shot)", x=classes, y=[f1_ec.get(c, 0) for c in classes])
    )
    fig_err.add_trace(
        go.Bar(name=f"{adopted} (tuned)", x=classes, y=[p_ec.get(c, 0) for c in classes])
    )
    fig_err.update_layout(
        title="Error Taxonomy Shift: Base Zero-Shot vs Tuned Model",
        xaxis_title="Error class",
        yaxis_title="Error count",
        barmode="group",
    )
    figs["error_taxonomy_shift"] = apply_theme(fig_err)

    # 4. sft_dev_curve
    fig_sft = go.Figure()
    for run in (sft_runs or {}).get("runs", []):
        pts = run.get("checkpoints", [])
        if pts:
            fig_sft.add_trace(
                go.Scatter(
                    name=str(run["id"]),
                    x=[int(p["step"]) for p in pts],
                    y=[float(p["dev_ex"]) * 100.0 for p in pts],
                    mode="lines+markers",
                )
            )
    fig_sft.update_layout(
        title="Spider Dev Execution Accuracy by LoRA Training Step",
        xaxis_title="Training iteration",
        yaxis_title="Spider dev EX (%)",
    )
    figs["sft_dev_curve"] = apply_theme(fig_sft)

    # 5. forgetting
    fig_fgt = go.Figure()
    fgt = metrics.get("forgetting", {})
    base_f = fgt.get("base", {})
    p_f = fgt.get("Pstar", {})
    suites = ["MMLU-Pro", "IFEval (prompt strict)"]
    fig_fgt.add_trace(
        go.Bar(
            name="Base model",
            x=suites,
            y=[
                float(base_f.get("mmlu_pro_acc", 0.0)) * 100.0,
                float(base_f.get("ifeval_strict_acc", 0.0)) * 100.0,
            ],
        )
    )
    fig_fgt.add_trace(
        go.Bar(
            name=f"{adopted} (tuned)",
            x=suites,
            y=[
                float(p_f.get("mmlu_pro_acc", 0.0)) * 100.0,
                float(p_f.get("ifeval_strict_acc", 0.0)) * 100.0,
            ],
        )
    )
    fig_fgt.update_layout(
        title="Catastrophic Forgetting Check: Base vs Tuned",
        xaxis_title="Benchmark",
        yaxis_title="Accuracy (%)",
        barmode="group",
    )
    figs["forgetting"] = apply_theme(fig_fgt)

    return figs


def write_figures(figs: dict[str, go.Figure], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, fig in figs.items():
        json_path = out_dir / f"{name}.json"
        html_path = out_dir / f"{name}.html"
        save_json(fig, json_path)
        save_html(fig, html_path)
        written.extend([json_path, html_path])
    return written
