"""HTML report builder for 14-llm-finetuning using ``portfolio_eval.report.EvalReport``."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from portfolio_eval.report import EvalReport


def build_report(metrics: dict[str, Any], out_path: Path) -> Path:
    """Render ``reports/report.html`` from committed ``metrics.json``."""
    rep = EvalReport(title="14 — LLM Fine-Tuning for Text-to-SQL")
    adopted = str(metrics.get("adopted_system", "P1"))
    sp_ex = float(metrics.get("arms", {}).get(adopted, {}).get("spider_test", {}).get("ex", 0.0))
    verdict = str(metrics.get("verdict", {}).get("sentence", ""))

    h1_verdict = html.escape(str(metrics.get("verdict", {}).get("H1", "pending")))
    rep.add_html(
        "Verdict",
        f"<p><strong>Adopted:</strong> {html.escape(adopted)} · "
        f"<strong>Spider test EX:</strong> {sp_ex * 100:.1f}% · "
        f"<strong>H1:</strong> {h1_verdict}</p>"
        f"<p>{html.escape(verdict)}</p>",
    )

    lines = [
        "| Arm | Spider test EX | BIRD dev EX | Mean out tokens |",
        "|---|---|---|---|",
    ]
    for arm, splits in sorted(metrics.get("arms", {}).items()):
        sp = splits.get("spider_test", {})
        bd = splits.get("bird_dev", {})
        sp_s = f"{float(sp.get('ex', 0.0)) * 100:.2f}%" if sp else "—"
        bd_s = f"{float(bd.get('ex', 0.0)) * 100:.2f}%" if bd else "—"
        ot_s = str(sp.get("mean_output_tokens", "—")) if sp else "—"
        lines.append(f"| {arm} | {sp_s} | {bd_s} | {ot_s} |")
    rep.add_markdown_table("Execution accuracy summary", "\n".join(lines))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    rep.write(out_path)
    return out_path
