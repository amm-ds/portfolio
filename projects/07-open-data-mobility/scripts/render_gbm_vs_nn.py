"""Re-render the corrected run-ladder and borough figures from saved artifacts.

No model is fit and no pipeline metric is rewritten. The static docs PNGs use
the same dimensions as ``scripts/export_readme_figures.py``.
"""

import json
from pathlib import Path

import kaleido  # type: ignore[import-untyped]
import plotly.graph_objects as go
import polars as pl
from mobility.config import PROJECT_ROOT, get_config
from mobility.evaluate import fig_borough_mae, fig_gbm_vs_nn, naive_scale, overall_metrics
from portfolio_core.plotting import add_takeaway, save_html, save_json


def _write_figure(fig: go.Figure, name: str, figures_dir: Path, docs_dir: Path) -> None:
    save_html(fig, figures_dir / f"{name}.html")
    save_json(fig, figures_dir / f"{name}.json")
    docs_png = docs_dir / f"{name}.png"
    docs_png.write_bytes(
        kaleido.calc_fig_sync(
            fig,
            opts={"format": "png", "width": 1200, "height": 700, "scale": 2},
            kopts={"timeout": 300},
        )
    )
    print(f"wrote {figures_dir / f'{name}.json'}")
    print(f"wrote {figures_dir / f'{name}.html'}")
    print(f"wrote {docs_png}")


def main() -> None:
    cfg = get_config()
    metrics = json.loads((cfg.reports_dir / "metrics.json").read_text())
    aligned = metrics["analysis"]["aligned_seasonal_naive"]
    preds = pl.read_parquet(cfg.models_dir / "predictions.parquet")
    runs = overall_metrics(preds, naive_scale(cfg))
    ladder = add_takeaway(
        fig_gbm_vs_nn(runs, aligned),
        "dashed = aligned 24 h/168 h MAE; grey = stored target - 25 h lag; "
        "teal = served GBM; "
        f"{preds.height:,} zone-hour holdout",
    )

    figures_dir = cfg.reports_dir / "figures"
    docs_dir = PROJECT_ROOT.parent.parent / "docs" / "assets" / "projects" / "07-open-data-mobility"
    docs_dir.mkdir(parents=True, exist_ok=True)
    _write_figure(ladder, "gbm_vs_nn", figures_dir, docs_dir)
    _write_figure(fig_borough_mae(preds), "borough_mae", figures_dir, docs_dir)


if __name__ == "__main__":
    main()
