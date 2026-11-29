#!/usr/bin/env python3
"""Rebuild the decile chart from committed metrics, without model fitting."""

import json
from pathlib import Path

from portfolio_core.plotting import save_html, save_json
from uplift_experimentation.evaluate import decile_figure

PROJECT = Path(__file__).resolve().parents[1]
REPORTS = PROJECT / "reports"


def main() -> None:
    metrics = json.loads((REPORTS / "metrics.json").read_text(encoding="utf-8"))
    deciles = metrics["analysis"]["deciles"]
    fig = decile_figure(deciles, "t_learner")
    save_html(fig, REPORTS / "figures" / "uplift_by_decile.html")
    save_json(fig, REPORTS / "figures" / "uplift_by_decile.json")
    ratio = deciles["mean_score"][0] / deciles["empirical_uplift"][0]
    print(f"wrote uplift_by_decile (top-decile predicted/observed ratio {ratio:.2f}x)")


if __name__ == "__main__":
    main()
