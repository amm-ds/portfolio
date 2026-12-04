#!/usr/bin/env python3
"""Regenerate Project 10 committed figures from committed metrics and curves.

Reads only committed ``reports/metrics.json`` and existing figure traces (no
model refit, no ``metrics.json`` write, no ``dvc.lock`` or ``_meta`` edit).
"""

import base64
import json
from pathlib import Path

import numpy as np
from portfolio_core.plotting import save_html, save_json
from uplift_experimentation.config import UpliftConfig
from uplift_experimentation.evaluate import profit_figure, recommended_arm_figure

PROJECT = Path(__file__).resolve().parents[1]
REPORTS = PROJECT / "reports"
FIGURES = REPORTS / "figures"

_DTYPE_MAP = {"f8": np.float64, "f4": np.float32, "i4": np.int32}


def _decode_axis(raw: object) -> np.ndarray:
    if isinstance(raw, dict) and "bdata" in raw:
        return np.frombuffer(
            base64.b64decode(raw["bdata"]), dtype=_DTYPE_MAP[str(raw["dtype"])]
        ).astype(float)
    return np.asarray(raw, dtype=float)


def main() -> None:
    metrics = json.loads((REPORTS / "metrics.json").read_text(encoding="utf-8"))
    cost_model = metrics["analysis"]["cost_model"]
    cfg = UpliftConfig(
        policy_budget=float(metrics["analysis"]["cost_sensitivity"]["policy_budget"]),
        revenue_per_conversion=float(cost_model["revenue_per_conversion"]),
        cost_per_email=float(cost_model["cost_per_email"]),
    )
    n_total = int(metrics["multi_arm"]["per_arm"]["mens"]["n_rows"])

    # 1. Regenerate recommended_arm_distribution from committed shares (data byte-equal).
    shares = metrics["multi_arm"]["recommended_arm_shares"]
    rec_fig = recommended_arm_figure(shares)
    save_html(rec_fig, FIGURES / "recommended_arm_distribution.html")
    save_json(rec_fig, FIGURES / "recommended_arm_distribution.json")

    # 2. Regenerate profit_frontier from committed curve traces + analysis.ci.policies.
    old_profit = json.loads((FIGURES / "profit_frontier.json").read_text(encoding="utf-8"))
    curves: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for trace in old_profit["data"]:
        name = str(trace.get("name", ""))
        if name in ("response", "t_learner", "x_learner", "random", "treat-everyone"):
            fr = _decode_axis(trace["x"])
            prof = _decode_axis(trace["y"])
            inc = (prof + fr * n_total * cfg.cost_per_email) / cfg.revenue_per_conversion
            curves[name] = (fr, inc)
    budget_profits_override = {
        policy: float(metrics[policy]["profit_at_budget"])
        for policy in ("response", "t_learner", "x_learner", "random")
    }
    prof_fig = profit_figure(
        cfg,
        curves,
        n_total,
        budget_ci=metrics["analysis"]["ci"]["policies"],
        budget_profits_override=budget_profits_override,
    )
    save_html(prof_fig, FIGURES / "profit_frontier.html")
    save_json(prof_fig, FIGURES / "profit_frontier.json")
    print("Regenerated recommended_arm_distribution and profit_frontier via evaluate.py")


if __name__ == "__main__":
    main()
