"""Offline paired analysis for P2: Plan->Execute->Critique graph vs plain baseline.

Reads the 5 interleaved rounds under ``reports/baseline_vs_graph_20261211/``
(``round{1..5}_{graph,baseline}/heldout_live_records.json``) and computes all
pre-stated P2 metrics:

- per-task pass on all criteria, per arm and run;
- pass^5 per arm (share of 19 tasks passing every round);
- pass-rate difference (graph - baseline) with task-cluster bootstrap 95% CI
  (19 clusters, 2,000 resamples, seed 42);
- exact two-sided sign test on per-task pass counts;
- tokens, cost, and latency per task as ratios (graph / baseline) with
  task-cluster bootstrap 95% CIs (19 clusters, 2,000 resamples, seed 42);
- pre-stated gate verdict.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from agentic_workflows import evals

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "reports" / "baseline_vs_graph_20261211"
N_BOOT = 2000
SEED = 42
USD_PER_MTOK_IN = 1.0
USD_PER_MTOK_OUT = 4.0


def _cost_usd(input_tokens: int, output_tokens: int) -> float:
    return (input_tokens * USD_PER_MTOK_IN + output_tokens * USD_PER_MTOK_OUT) / 1_000_000.0


def _ledger_spend_from_log(log_path: Path) -> float | None:
    if not log_path.exists():
        return None
    matches = re.findall(r"estimated spend \$([0-9.]+)", log_path.read_text(encoding="utf-8"))
    return float(matches[-1]) if matches else None


def _task_passed_all(case: Any) -> bool:
    return bool(case.assertions) and all(bool(a.value) for a in case.assertions.values())


def _exact_two_sided_sign_test(n_pos: int, n_neg: int) -> float:
    n = n_pos + n_neg
    if n == 0:
        return 1.0
    k = min(n_pos, n_neg)
    tail = sum(math.comb(n, i) * (0.5**n) for i in range(k + 1))
    return min(1.0, 2.0 * tail)


def _cluster_bootstrap_diff(
    graph_task_means: np.ndarray,
    base_task_means: np.ndarray,
    *,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n = len(graph_task_means)
    diffs = graph_task_means - base_task_means
    point = float(diffs.mean())
    idx = rng.integers(0, n, size=(n_boot, n))
    boot = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {
        "delta": round(point, 6),
        "ci_95": [round(float(lo), 6), round(float(hi), 6)],
        "n_clusters": n,
        "n_bootstrap": n_boot,
        "seed": seed,
    }


def _cluster_bootstrap_ratio(
    graph_vals: np.ndarray,
    base_vals: np.ndarray,
    *,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n = len(graph_vals)
    point = float(graph_vals.mean() / base_vals.mean()) if base_vals.mean() > 0 else float("nan")
    idx = rng.integers(0, n, size=(n_boot, n))
    g_boot = graph_vals[idx].mean(axis=1)
    b_boot = base_vals[idx].mean(axis=1)
    ratios = np.where(b_boot > 0, g_boot / b_boot, np.nan)
    lo, hi = np.nanpercentile(ratios, [2.5, 97.5])
    return {
        "graph_mean": round(float(graph_vals.mean()), 6),
        "baseline_mean": round(float(base_vals.mean()), 6),
        "ratio": round(point, 4),
        "ci_95": [round(float(lo), 4), round(float(hi), 4)],
        "n_clusters": n,
        "n_bootstrap": n_boot,
        "seed": seed,
    }


def analyze(pairs_dir: Path, n_rounds: int = 5) -> dict[str, Any]:
    tasks = list(evals.HELDOUT_SUITE)
    task_ids = [t.id for t in tasks]
    n_tasks = len(task_ids)

    per_arm_runs: dict[str, list[dict[str, Any]]] = {"graph": [], "baseline": []}
    pass_matrix: dict[str, np.ndarray] = {
        "graph": np.zeros((n_rounds, n_tasks), dtype=float),
        "baseline": np.zeros((n_rounds, n_tasks), dtype=float),
    }
    tokens_matrix: dict[str, np.ndarray] = {
        "graph": np.zeros((n_rounds, n_tasks), dtype=float),
        "baseline": np.zeros((n_rounds, n_tasks), dtype=float),
    }
    cost_matrix: dict[str, np.ndarray] = {
        "graph": np.zeros((n_rounds, n_tasks), dtype=float),
        "baseline": np.zeros((n_rounds, n_tasks), dtype=float),
    }
    latency_matrix: dict[str, np.ndarray] = {
        "graph": np.zeros((n_rounds, n_tasks), dtype=float),
        "baseline": np.zeros((n_rounds, n_tasks), dtype=float),
    }

    for r in range(1, n_rounds + 1):
        for arm in ("graph", "baseline"):
            rec_path = pairs_dir / f"round{r}_{arm}" / "heldout_live_records.json"
            records = evals.load_records(rec_path)
            report = evals.evaluate_records(records, tasks=tasks)
            rec_by_id = {rec.task_id: rec for rec in records}
            case_by_id = {c.name: c for c in report.cases}
            run_passed: dict[str, bool] = {}
            for ti, tid in enumerate(task_ids):
                passed = _task_passed_all(case_by_id[tid])
                rec = rec_by_id[tid]
                pass_matrix[arm][r - 1, ti] = 1.0 if passed else 0.0
                tokens_matrix[arm][r - 1, ti] = float(rec.input_tokens + rec.output_tokens)
                cost_matrix[arm][r - 1, ti] = float(_cost_usd(rec.input_tokens, rec.output_tokens))
                latency_matrix[arm][r - 1, ti] = float(rec.duration_s)
                run_passed[tid] = passed
            ledger_spend = _ledger_spend_from_log(pairs_dir / f"round{r}_{arm}" / "run.log")
            per_arm_runs[arm].append(
                {
                    "round": r,
                    "n_passed": int(sum(run_passed.values())),
                    "pass_rate": round(sum(run_passed.values()) / n_tasks, 6),
                    "total_tokens": int(tokens_matrix[arm][r - 1].sum()),
                    "est_cost_usd_card": round(float(cost_matrix[arm][r - 1].sum()), 6),
                    "ledger_spend_usd": ledger_spend,
                    "mean_latency_s": round(float(latency_matrix[arm][r - 1].mean()), 3),
                    "per_task_pass": run_passed,
                }
            )

    graph_task_pass = pass_matrix["graph"].mean(axis=0)
    base_task_pass = pass_matrix["baseline"].mean(axis=0)
    graph_counts = pass_matrix["graph"].sum(axis=0).astype(int)
    base_counts = pass_matrix["baseline"].sum(axis=0).astype(int)

    pass_k_graph = float((graph_counts == n_rounds).mean())
    pass_k_base = float((base_counts == n_rounds).mean())

    n_graph_wins = int(np.sum(graph_counts > base_counts))
    n_base_wins = int(np.sum(base_counts > graph_counts))
    n_ties = int(np.sum(graph_counts == base_counts))
    sign_p = _exact_two_sided_sign_test(n_graph_wins, n_base_wins)

    pass_diff = _cluster_bootstrap_diff(graph_task_pass, base_task_pass)
    tokens_ratio = _cluster_bootstrap_ratio(
        tokens_matrix["graph"].mean(axis=0), tokens_matrix["baseline"].mean(axis=0)
    )
    cost_ratio = _cluster_bootstrap_ratio(
        cost_matrix["graph"].mean(axis=0), cost_matrix["baseline"].mean(axis=0)
    )
    latency_ratio = _cluster_bootstrap_ratio(
        latency_matrix["graph"].mean(axis=0), latency_matrix["baseline"].mean(axis=0)
    )

    lo, hi = pass_diff["ci_95"]
    if lo > 0.0:
        gate_status = "graph_improves"
        verdict_copy = (
            f"the graph raises pass rate by {pass_diff['delta']:+.4f} [{lo:+.4f}, {hi:+.4f}]"
        )
    elif hi < 0.0:
        gate_status = "baseline_improves"
        verdict_copy = (
            f"the graph lowers pass rate by {pass_diff['delta']:+.4f} [{lo:+.4f}, {hi:+.4f}]"
        )
    else:
        gate_status = "not_distinguishable"
        verdict_copy = f"not distinguishable from a plain tool-calling agent on {n_tasks} tasks"

    per_task = [
        {
            "task_id": tid,
            "category": tasks[ti].category,
            "expected_behavior": tasks[ti].expected_behavior,
            "graph_passes": int(graph_counts[ti]),
            "baseline_passes": int(base_counts[ti]),
            "graph_pass_rate": round(float(graph_task_pass[ti]), 4),
            "baseline_pass_rate": round(float(base_task_pass[ti]), 4),
            "graph_mean_tokens": round(float(tokens_matrix["graph"][:, ti].mean()), 1),
            "baseline_mean_tokens": round(float(tokens_matrix["baseline"][:, ti].mean()), 1),
            "graph_mean_latency_s": round(float(latency_matrix["graph"][:, ti].mean()), 3),
            "baseline_mean_latency_s": round(float(latency_matrix["baseline"][:, ti].mean()), 3),
        }
        for ti, tid in enumerate(task_ids)
    ]

    total_est_cost = float(cost_matrix["graph"].sum() + cost_matrix["baseline"].sum())
    ledger_graph = sum(r["ledger_spend_usd"] or 0.0 for r in per_arm_runs["graph"])
    ledger_base = sum(r["ledger_spend_usd"] or 0.0 for r in per_arm_runs["baseline"])
    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "protocol": (
            f"{n_rounds} interleaved rounds (graph then baseline) on the {n_tasks}-task "
            "held-out suite; identical tools, system constraints, $0.25 per-task cap, "
            "8-request limit, and 60s per-task deadline"
        ),
        "n_rounds": n_rounds,
        "n_tasks": n_tasks,
        "arm_summary": {
            "graph": {
                "mean_pass_rate": round(float(graph_task_pass.mean()), 6),
                "total_task_passes": int(pass_matrix["graph"].sum()),
                "total_task_runs": int(n_rounds * n_tasks),
                "pass_hat_5": round(pass_k_graph, 6),
                "pass_hat_5_count": f"{int((graph_counts == n_rounds).sum())}/{n_tasks}",
                "total_est_cost_usd_card": round(float(cost_matrix["graph"].sum()), 6),
                "total_ledger_spend_usd": round(ledger_graph, 6),
            },
            "baseline": {
                "mean_pass_rate": round(float(base_task_pass.mean()), 6),
                "total_task_passes": int(pass_matrix["baseline"].sum()),
                "total_task_runs": int(n_rounds * n_tasks),
                "pass_hat_5": round(pass_k_base, 6),
                "pass_hat_5_count": f"{int((base_counts == n_rounds).sum())}/{n_tasks}",
                "total_est_cost_usd_card": round(float(cost_matrix["baseline"].sum()), 6),
                "total_ledger_spend_usd": round(ledger_base, 6),
            },
        },
        "pass_rate_diff_graph_minus_baseline": pass_diff,
        "sign_test": {
            "graph_wins_tasks": n_graph_wins,
            "baseline_wins_tasks": n_base_wins,
            "ties_tasks": n_ties,
            "two_sided_p_value": round(sign_p, 6),
        },
        "resource_ratios_graph_over_baseline": {
            "tokens_per_task": tokens_ratio,
            "cost_per_task_usd": cost_ratio,
            "latency_per_task_s": latency_ratio,
        },
        "gate": {
            "status": gate_status,
            "verdict_copy": verdict_copy,
        },
        "total_est_cost_usd_card_all_rounds": round(total_est_cost, 6),
        "total_ledger_spend_usd_all_rounds": round(ledger_graph + ledger_base, 6),
        "per_task": per_task,
        "runs": per_arm_runs,
    }
    out_path = pairs_dir / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--rounds", type=int, default=5)
    args = parser.parse_args()
    summary = analyze(args.dir, n_rounds=args.rounds)
    print(
        f"graph={summary['arm_summary']['graph']['mean_pass_rate']:.4f} "
        f"(pass^5={summary['arm_summary']['graph']['pass_hat_5_count']}) vs "
        f"baseline={summary['arm_summary']['baseline']['mean_pass_rate']:.4f} "
        f"(pass^5={summary['arm_summary']['baseline']['pass_hat_5_count']}) | "
        f"diff={summary['pass_rate_diff_graph_minus_baseline']['delta']:+.4f} "
        f"CI={summary['pass_rate_diff_graph_minus_baseline']['ci_95']} | "
        f"sign p={summary['sign_test']['two_sided_p_value']:.4f} | "
        f"gate={summary['gate']['status']}"
    )


if __name__ == "__main__":
    main()
