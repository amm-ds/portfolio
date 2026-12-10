"""Five-seed ALNS stability run across all 56 Solomon instances (R5).

Reuses the frozen ``solver_best`` and ``alns_best`` configuration from
``params.yaml`` across seeds ``[42, 43, 44, 45, 46]`` without re-tuning,
measuring seed-to-seed variance in mean distance gap, worst-case gap,
mean vehicle count, and per-instance runtime.

Artifact: ``reports/multiseed_alns.json``.
"""

from __future__ import annotations

import hashlib
import json
import statistics
import time
from pathlib import Path
from typing import Any

from portfolio_core.logging import get_logger

from routing_optimization.config import VRPConfig
from routing_optimization.evaluate import load_best_known, solve_with_timing
from routing_optimization.parser import parse_solomon_file
from routing_optimization.solver import alns, two_opt
from routing_optimization.tuning import best_start, restart_plans

logger = get_logger(__name__)

DEFAULT_SEEDS = (42, 43, 44, 45, 46)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def summarize_multiseed(per_seed: list[dict[str, Any]]) -> dict[str, float]:
    """Aggregate per-seed metrics into mean, sample sd, and worst-case max."""
    if not per_seed:
        raise ValueError("per_seed must be non-empty")
    mean_gaps = [float(r["mean_gap_pct"]) for r in per_seed]
    max_gaps = [float(r["max_gap_pct"]) for r in per_seed]
    mean_vehs = [float(r["mean_vehicles"]) for r in per_seed]
    mean_rts = [float(r["mean_runtime_s"]) for r in per_seed]
    multi = len(per_seed) > 1
    return {
        "mean_gap_pct_mean": round(statistics.mean(mean_gaps), 4),
        "mean_gap_pct_std": round(statistics.stdev(mean_gaps), 4) if multi else 0.0,
        "max_gap_pct_mean": round(statistics.mean(max_gaps), 4),
        "max_gap_pct_std": round(statistics.stdev(max_gaps), 4) if multi else 0.0,
        "mean_vehicles_mean": round(statistics.mean(mean_vehs), 4),
        "mean_vehicles_std": round(statistics.stdev(mean_vehs), 4) if multi else 0.0,
        "mean_runtime_s_mean": round(statistics.mean(mean_rts), 4),
    }


def run_multiseed(cfg: VRPConfig, seeds: tuple[int, ...] = DEFAULT_SEEDS) -> Path:
    """Run ALNS across ``seeds`` on all configured instances and write JSON summary."""
    bks = load_best_known(cfg.best_known_path, cfg.best_known_supplement_path)
    problems = [
        parse_solomon_file(cfg.raw_dir / f"{inst}.txt", name=inst) for inst in cfg.instances
    ]

    # Deterministic base start (nearest_neighbor vs clarke_wright, independent of ALNS seed).
    bases: dict[str, Any] = {}
    for problem in problems:
        _, plans = solve_with_timing(problem, cfg.max_two_opt_iterations, seed=cfg.seed)
        bases[problem.name] = min(
            (plans["nearest_neighbor"], plans["clarke_wright"]),
            key=lambda p: p.total_distance,
        )

    per_seed: list[dict[str, Any]] = []
    for seed in seeds:
        gaps: list[float] = []
        vehicles: list[int] = []
        runtimes: list[float] = []
        for problem in problems:
            restarts = restart_plans(problem, seed=seed, restarts=1)
            start = best_start(bases[problem.name], restarts)
            tuned = two_opt(
                problem,
                start,
                max_iterations=50,
                acceptance="best",
                tail_exchange=True,
            )
            t0 = time.perf_counter()
            plan = alns(
                problem,
                start=tuned,
                seed=seed,
                max_iterations=cfg.alns_max_iterations,
                segment_length=100,
                reaction_factor=0.5,
                init_weights="uniform",
                destroy_q=cfg.alns_destroy_q,
            )
            dt = time.perf_counter() - t0
            ref = bks[problem.name]
            gaps.append((plan.total_distance - ref) / ref * 100.0)
            vehicles.append(plan.n_vehicles)
            runtimes.append(dt)
        per_seed.append(
            {
                "seed": seed,
                "mean_gap_pct": round(statistics.mean(gaps), 4),
                "max_gap_pct": round(max(gaps), 4),
                "mean_vehicles": round(statistics.mean(vehicles), 4),
                "mean_runtime_s": round(statistics.mean(runtimes), 4),
            }
        )
        logger.info(
            "multiseed seed=%d mean_gap=%.2f%% max_gap=%.2f%% mean_veh=%.2f",
            seed,
            per_seed[-1]["mean_gap_pct"],
            per_seed[-1]["max_gap_pct"],
            per_seed[-1]["mean_vehicles"],
        )

    inputs_sha256: dict[str, str] = {}
    for label, path in (
        ("best_known", cfg.best_known_path),
        ("best_known_supplement", cfg.best_known_supplement_path),
        ("params.yaml", Path(__file__).resolve().parents[2] / "params.yaml"),
    ):
        if path.exists():
            inputs_sha256[label] = _sha256_file(path)

    doc: dict[str, Any] = {
        "generated_by": "routing_optimization.cli multiseed",
        "inputs_sha256": inputs_sha256,
        "n_instances": len(problems),
        "n_seeds": len(seeds),
        "seeds": list(seeds),
        "alns_config": {
            "max_iterations": cfg.alns_max_iterations,
            "destroy_q": cfg.alns_destroy_q,
            "segment_length": 100,
            "reaction_factor": 0.5,
            "init_weights": "uniform",
        },
        "per_seed": per_seed,
        "summary": summarize_multiseed(per_seed),
    }
    out = cfg.reports_dir / "multiseed_alns.json"
    out.write_text(json.dumps(doc, indent=2) + "\n")
    return out
