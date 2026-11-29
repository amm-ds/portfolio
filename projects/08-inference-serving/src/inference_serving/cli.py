"""Typer entrypoints: one command per DVC stage plus interactive runs.

Typical session (from the project directory, Ollama running)::

    uv run python -m inference_serving.cli prepare   # materialize prompts.json
    uv run python -m inference_serving.cli bench      # bounded run (~<45 min)
    uv run python -m inference_serving.cli bench --full  # + extra arms (~hours)
    uv run python -m inference_serving.cli report     # offline figures + report.html
"""

from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path
from typing import Annotated

import typer

from inference_serving import bench as bench_mod
from inference_serving import report as report_mod
from inference_serving.config import ModelSpec, load_config
from inference_serving.schemas import BenchRun, CellResult

app = typer.Typer(help=__doc__, add_completion=False)


@app.command()
def prepare(config: str = "params.yaml") -> None:
    """Prepare stage: materialize the fixed prompt suite into data/prompts.json."""
    cfg = load_config(Path(config))
    cfg.prompts_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [p.model_dump() for p in bench_mod.PROMPTS]
    cfg.prompts_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    typer.echo(f"prompts ready: {len(payload)} fixed prompts at {cfg.prompts_path}")


@app.command()
def bench(
    config: str = "params.yaml",
    full: Annotated[
        bool, typer.Option("--full", help="Run all arms incl. extra quants/engines.")
    ] = False,
) -> None:
    """Bench stage: async load benchmark against Ollama → data/bench_run.json."""
    cfg = load_config(Path(config))
    cells = bench_mod.plan_cells(cfg, full) + bench_mod.plan_quality_cells(cfg, full)
    typer.echo(
        f"bench: {len(cells)} cells "
        f"({len(set(m.name for m, _ in cells))} models), "
        f"concurrency {cfg.concurrency(full)}, {cfg.repeats} repeats/cell — starting"
    )

    def _show(cell: CellResult) -> None:
        typer.echo(
            f"  {cell.model} c={cell.concurrency}: p95={cell.p95_latency_s or -1:.2f}s "
            f"tok/s={cell.agg_tok_per_s or -1:.1f} valid={cell.schema_valid_rate:.2f} "
            f"fail={cell.n_failures}"
        )

    run = asyncio.run(bench_mod.run_bench(cfg, full=full, on_cell=_show))
    cfg.run_path.parent.mkdir(parents=True, exist_ok=True)
    cfg.run_path.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    typer.echo(f"bench complete: {len(run.cells)} cells → {cfg.run_path}")


@app.command()
def report(config: str = "params.yaml") -> None:
    """Report stage (offline): figures + metrics.json + report.html from bench data."""
    cfg = load_config(Path(config))
    if not cfg.run_path.exists():
        raise typer.BadParameter(
            f"no bench run at {cfg.run_path}; run `bench` first (needs a live Ollama)"
        )
    run = BenchRun.model_validate_json(cfg.run_path.read_text(encoding="utf-8"))
    out = report_mod.build_report(run, cfg)
    typer.echo(f"report written: {out}")


def _git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],  # noqa: S607 (git is on PATH in every gate env)
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


@app.command()
def remeasure(
    config: str = "params.yaml",
    model: str = "qwen3.6:35b-a3b-q4_K_M",
    tolerance_pct: float = 10.0,
    out: Annotated[Path, typer.Option(help="Gate artifact path.")] = Path(
        "reports/remeasure_gate.json"
    ),
) -> None:
    """Re-measurement gate: re-run one committed cell; exit 1 when drift exceeds tolerance."""
    cfg = load_config(Path(config))
    metrics_path = cfg.reports_dir / "metrics.json"
    committed_cells = json.loads(metrics_path.read_text(encoding="utf-8"))["cells"]
    committed = next(c for c in committed_cells if c["model"] == model and c["concurrency"] == 1)
    gate_cfg = cfg.model_copy(
        update={
            "models": [ModelSpec(name=model, runner="llamacpp")],
            "full_models": [],
            "quality_models": [],
            "engine_models": [],
            "concurrency_default": [1],
        }
    )
    run = asyncio.run(bench_mod.run_bench(gate_cfg, full=False))
    cell = run.cells[0]
    measured = cell.agg_tok_per_s or 0.0
    committed_tps = float(committed["agg_tok_per_s"])
    drift_pct = (measured - committed_tps) / committed_tps * 100.0
    payload = {
        "artifact": "remeasure_gate",
        "model": model,
        "concurrency": 1,
        "committed_agg_tok_per_s": committed_tps,
        "committed_ollama_version": json.loads(metrics_path.read_text(encoding="utf-8")).get(
            "ollama_version", ""
        ),
        "measured_agg_tok_per_s": measured,
        "measured_cell": cell.model_dump(),
        "drift_pct": drift_pct,
        "tolerance_pct": tolerance_pct,
        "passed": abs(drift_pct) <= tolerance_pct,
        "ollama_version": run.ollama_version,
        "platform": run.platform,
        "git_sha": _git_sha(),
    }
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    status = "PASS" if payload["passed"] else "FAIL"
    typer.echo(
        f"remeasure gate: committed {committed_tps:.2f} tok/s vs measured {measured:.2f} "
        f"({drift_pct:+.1f}%, tolerance ±{tolerance_pct:.0f}%) → {status}"
    )
    if not payload["passed"]:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
