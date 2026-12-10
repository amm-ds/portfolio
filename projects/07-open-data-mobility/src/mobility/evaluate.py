"""Evaluation: metrics, figures, business insights, report assembly.

Pure read stage: consumes ``reports/models/predictions.parquet`` (written by
the train stages) plus the curated zone-hour table for the demand figures.
Everything lands in ``reports/``: metrics.json, report.html, figures/*.html
(+ *.json for the showcase app). The ``dashboard`` command re-runs
:func:`build_report` alone so DVC has a dedicated report-assembly stage.
"""

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots
from portfolio_core.logging import get_logger
from portfolio_core.plotting import add_takeaway, apply_theme, save_html, save_json
from portfolio_eval.metrics import MetricResult, RunResult, compare_runs
from portfolio_eval.ml import RunComparison, regression_metrics
from portfolio_eval.report import EvalReport

from mobility.config import MobilityConfig, get_config
from mobility.features import FEATURE_COLUMNS

logger = get_logger(__name__)

#: All candidate (run name, predictions column) pairs, in run-ladder order.
MODEL_PREDS = [
    ("naive_lag24", "y_naive"),
    ("gbm_mean", "y_gbm"),
    ("gbm_tuned", "y_gbm_tuned"),
    ("gbm_xgb_tuned", "y_gbm_xgb_tuned"),
    ("gbm_lgbm_tuned", "y_gbm_lgbm_tuned"),
    ("temporal_net", "y_nn"),
    ("temporal_net_tuned", "y_nn_tuned"),
]
#: Tuned variants improve on their predecessor; deltas are also reported pairwise.
TUNED_PAIRS = [
    ("gbm_tuned", "gbm_mean"),
    ("gbm_xgb_tuned", "gbm_tuned"),
    ("gbm_lgbm_tuned", "gbm_tuned"),
    ("temporal_net_tuned", "temporal_net"),
]
#: Frozen uncertainty protocol: the served model and both challengers against
#: persistence, plus the xGB challenger against the served model.
PAIRED_INTERVAL_COMPARISONS = (
    ("gbm_tuned", "naive_lag24"),
    ("gbm_xgb_tuned", "naive_lag24"),
    ("gbm_lgbm_tuned", "naive_lag24"),
    ("gbm_xgb_tuned", "gbm_tuned"),
)
PAIRED_BOOTSTRAP_RESAMPLES = 2_000
PAIRED_BOOTSTRAP_SEED = 42
PAIRED_DAY_BLOCK_LENGTH = 7
WEEK_START = datetime(2024, 10, 7)  # first full Monday of the test window


def available_runs(preds: pl.DataFrame) -> list[tuple[str, str]]:
    """(run name, column) pairs whose prediction column actually exists."""
    return [(n, c) for n, c in MODEL_PREDS if c in preds.columns]


_NAIVE_SCALE: float | None = None


def naive_scale(cfg: MobilityConfig) -> float | None:
    """Legacy in-sample stored-lag-24 error (target minus 25 hours) over train.

    Legacy MASE denominator; None when the train matrix is unavailable (unit
    tests). See ``mobility.aligned_naive`` for the corrected 24 h scale.
    """
    global _NAIVE_SCALE
    if _NAIVE_SCALE is not None:
        return _NAIVE_SCALE
    path = cfg.features_dir / "train.parquet"
    if not path.exists():
        return None
    train = pl.read_parquet(path)
    diff = (train["target"] - train["lag_24"]).abs().mean()
    scale = cast(float, diff) if diff is not None else None
    _NAIVE_SCALE = scale if scale is not None and scale > 0 else None
    return _NAIVE_SCALE


def _run_metrics(preds: pl.DataFrame, name: str, col: str, scale: float | None = None) -> RunResult:
    results = regression_metrics(preds["y_true"].to_list(), preds[col].to_list())
    out = [MetricResult(m.name, m.value, higher_is_better=False, split="test") for m in results]
    if scale:
        mae = next(m.value for m in results if m.name == "mae")
        out.append(MetricResult("mase", mae / scale, higher_is_better=False, split="test"))
    return RunResult(name=name, metrics=out)


def overall_metrics(preds: pl.DataFrame, scale: float | None = None) -> list[RunResult]:
    """MAE/RMSE/MAPE (+MASE when the naive scale is available) per model."""
    return [_run_metrics(preds, name, col, scale) for name, col in available_runs(preds)]


def baseline_deltas(runs: list[RunResult], baseline: str = "naive_lag24") -> dict[str, Any]:
    """Relative MAE/MAPE reduction vs the persistence baseline, plus tuned-vs-untuned.

    A zero baseline metric (possible on degenerate fixtures) yields no delta
    for that metric rather than a ZeroDivisionError.
    """
    base = next(r for r in runs if r.name == baseline)
    out: dict[str, Any] = {"baseline": baseline}
    for metric in ("mae", "mape_pct"):
        base_val = base.get(metric)
        assert base_val is not None  # noqa: S101 - base run always has these metrics
        if base_val.value == 0:
            continue
        for r in runs:
            if r.name == baseline:
                continue
            m = r.get(metric)
            assert m is not None  # noqa: S101 - comparison run has same metric set
            out.setdefault(r.name, {})[f"{metric}_reduction_pct"] = round(
                (base_val.value - m.value) / base_val.value * 100, 2
            )
    by_name = {r.name: r for r in runs}
    for tuned, untuned in TUNED_PAIRS:
        if tuned in by_name and untuned in by_name:
            pair: dict[str, float] = {}
            for metric in ("mae", "mape_pct"):
                t, u = by_name[tuned].get(metric), by_name[untuned].get(metric)
                assert t is not None and u is not None  # noqa: S101 - tuned and untuned runs share metrics
                if u.value != 0:
                    pair[f"{metric}_reduction_pct_vs_{untuned}"] = round(
                        (u.value - t.value) / u.value * 100, 2
                    )
            if pair:
                out.setdefault(tuned, {}).update(pair)
    return out


def _paired_interval(
    delta_sums: np.ndarray,
    counts: np.ndarray,
    indices: np.ndarray,
    confidence_level: float,
) -> dict[str, Any]:
    """Percentile interval for paired MAE deltas under the supplied resamples."""
    sampled_counts = counts[indices].sum(axis=1)
    deltas = delta_sums[indices].sum(axis=1) / sampled_counts
    tail = (1.0 - confidence_level) / 2.0
    interval = np.quantile(deltas, [tail, 1.0 - tail])
    return {
        "point_mae_delta": float(delta_sums.sum() / counts.sum()),
        "ci95": [float(interval[0]), float(interval[1])],
    }


def paired_prediction_intervals(
    preds: pl.DataFrame,
    comparisons: tuple[tuple[str, str, str], ...],
    *,
    n_resamples: int = PAIRED_BOOTSTRAP_RESAMPLES,
    confidence_level: float = 0.95,
    day_block_length: int = PAIRED_DAY_BLOCK_LENGTH,
    seed: int = PAIRED_BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Bootstrap named (challenger column, baseline column) MAE comparisons.

    The protocol is fixed independently of the observed intervals: 2,000
    percentile-bootstrap resamples, circular seven-day moving blocks for
    serial dependence, and whole-zone clusters for spatial dependence. Both
    models in a pair are scored on exactly the same resampled rows. Negative
    deltas favor the challenger; these intervals quantify holdout uncertainty,
    not validation-based model selection.
    """
    required = {"y_true", "ts", "zone_id"} | {
        column for _, challenger, baseline in comparisons for column in (challenger, baseline)
    }
    missing = sorted(required - set(preds.columns))
    if missing:
        raise ValueError(f"missing columns for paired MAE intervals: {missing}")
    if n_resamples < 1 or day_block_length < 1 or not 0 < confidence_level < 1:
        raise ValueError("invalid paired-bootstrap protocol settings")

    prepared = preds.with_columns(day=pl.col("ts").dt.date())
    n_days = prepared["day"].n_unique()
    n_zones = prepared["zone_id"].n_unique()
    rng = np.random.default_rng(seed)
    block_length = min(day_block_length, n_days)
    starts = rng.integers(0, n_days, size=(n_resamples, math.ceil(n_days / block_length)))
    day_indices = (starts[..., None] + np.arange(block_length)).reshape(n_resamples, -1)[
        :, :n_days
    ] % n_days
    zone_indices = rng.integers(0, n_zones, size=(n_resamples, n_zones))

    results: dict[str, Any] = {}
    for name, challenger_col, baseline_col in comparisons:
        paired = prepared.with_columns(
            abs_error_delta=(
                (pl.col(challenger_col) - pl.col("y_true")).abs()
                - (pl.col(baseline_col) - pl.col("y_true")).abs()
            )
        )
        result: dict[str, Any] = {
            "challenger": challenger_col,
            "baseline": baseline_col,
            "n_rows": paired.height,
        }
        for protocol, group, indices in (
            ("day_block", "day", day_indices),
            ("zone_cluster", "zone_id", zone_indices),
        ):
            grouped = (
                paired.group_by(group)
                .agg(pl.col("abs_error_delta").sum().alias("delta"), pl.len().alias("n"))
                .sort(group)
            )
            block = _paired_interval(
                grouped["delta"].to_numpy(),
                grouped["n"].to_numpy(),
                indices,
                confidence_level,
            )
            block["n_resamples"] = n_resamples
            if protocol == "day_block":
                block["n_days"] = n_days
                block["block_length_days"] = block_length
            else:
                block["n_zones"] = n_zones
            result[protocol] = block
        results[name] = result

    return {
        "method": "paired percentile bootstrap of challenger-minus-baseline MAE deltas; "
        "circular moving day blocks and whole-zone clusters on frozen test predictions",
        "confidence_level": confidence_level,
        "n_resamples": n_resamples,
        "seed": seed,
        "day_block_length": day_block_length,
        "comparisons": results,
    }


def paired_mae_intervals(
    preds: pl.DataFrame,
    *,
    n_resamples: int = PAIRED_BOOTSTRAP_RESAMPLES,
    confidence_level: float = 0.95,
    day_block_length: int = PAIRED_DAY_BLOCK_LENGTH,
    seed: int = PAIRED_BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Predeclared paired intervals for the stored target-minus-25 h baseline."""
    pred_cols = dict(MODEL_PREDS)
    comparisons = tuple(
        (f"{challenger}_vs_{baseline}", pred_cols[challenger], pred_cols[baseline])
        for challenger, baseline in PAIRED_INTERVAL_COMPARISONS
    )
    result = paired_prediction_intervals(
        preds,
        comparisons,
        n_resamples=n_resamples,
        confidence_level=confidence_level,
        day_block_length=day_block_length,
        seed=seed,
    )
    for (challenger, baseline), (name, _, _) in zip(
        PAIRED_INTERVAL_COMPARISONS, comparisons, strict=True
    ):
        comparison = result["comparisons"][name]
        comparison["challenger"] = challenger
        comparison["baseline"] = baseline
        comparison.pop("n_rows")
    return result


def per_borough_mae(preds: pl.DataFrame, col: str = "y_gbm") -> pl.DataFrame:
    """Zone-hour absolute error grouped by borough (honest groupby, no model)."""
    return (
        preds.with_columns(abs_err=(pl.col(col) - pl.col("y_true")).abs())
        .group_by("borough")
        .agg(pl.col("abs_err").mean().alias("mae"), pl.len().alias("n_rows"))
        .sort("mae", descending=True)
    )


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------


def fig_eda_trips_profile(demand: pl.DataFrame) -> go.Figure:
    """EDA: mean pickups by hour-of-day, one series per borough (curated grain)."""
    by_hour = (
        demand.with_columns(hour=pl.col("ts").dt.hour())
        .group_by(["borough", "hour"])
        .agg(pl.col("pickup_count").mean().alias("mean_pickups"))
        .sort(["borough", "hour"])
    )
    fig = go.Figure()
    for borough in by_hour["borough"].unique().sort().to_list():
        b = by_hour.filter(pl.col("borough") == borough)
        fig.add_scatter(
            x=b["hour"].to_list(),
            y=b["mean_pickups"].to_list(),
            name=borough,
            mode="lines+markers",
        )
    fig.update_layout(
        title="Mean pickups by hour of day and borough",
        xaxis_title="hour of day",
        yaxis_title="mean pickups per zone-hour",
        xaxis={"dtick": 1},
    )
    return add_takeaway(
        apply_theme(fig),
        "full-year 2024 curated zone-hour grid; one series per borough.",
    )


def fig_hour_borough_heatmap(demand: pl.DataFrame) -> go.Figure:
    """Hour x borough mean-pickups heatmap over the full-year curated grid.

    Pre-aggregated companion to ``fig_eda_trips_profile``: identical numbers
    (mean pickups per zone-hour by hour of day and borough) rendered as a
    heatmap so the twin weekday peaks and the Manhattan/everything-else volume
    gap read as one picture. Tiny payload (8 x 24 cells), safe as a lead
    results figure.
    """
    by_hour = (
        demand.with_columns(hour=pl.col("ts").dt.hour())
        .group_by(["borough", "hour"])
        .agg(pl.col("pickup_count").mean().alias("mean_pickups"))
        .sort(["borough", "hour"])
    )
    boroughs = by_hour["borough"].unique().sort().to_list()
    hours = list(range(24))
    z = [
        by_hour.filter(pl.col("borough") == b).sort("hour")["mean_pickups"].to_list()
        for b in boroughs
    ]
    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=[f"{h:02d}:00" for h in hours],
            y=boroughs,
            colorscale="Teal",
            colorbar={"title": "mean pickups<br>per zone-hour"},
            hovertemplate="%{y} %{x}: %{z:.2f} pickups/zone-hour<extra></extra>",
        )
    )
    title = "Mean pickups by hour of day x borough"
    if "Manhattan" in boroughs and "Bronx" in boroughs:
        manhattan = z[boroughs.index("Manhattan")]
        bronx = z[boroughs.index("Bronx")]
        peak_hour = max(range(len(hours)), key=lambda h: manhattan[h])
        title = (
            "Same hourly borough means as eda_trips_profile: "
            f"Manhattan peaks at {manhattan[peak_hour]:.1f} pickups/zone-hour "
            f"at {peak_hour:02d}:00; the Bronx tops out at {max(bronx):.2f}"
        )
    fig.update_layout(
        title=title,
        xaxis_title="hour of day",
        yaxis_title="borough",
    )
    return add_takeaway(
        apply_theme(fig, height=420),
        "full-year 2024 curated zone-hour grid; identical data to eda_trips_profile.",
    )


def fig_zone_hour_heatmap(demand: pl.DataFrame, top_n: int = 30) -> go.Figure:
    """Demand heatmap: top-N zones x hour-of-week for the selected test week.

    ``demand`` must carry ``zone`` and ``borough`` labels (joined from
    zones.parquet). Y-axis is grouped by borough and ordered by volume so the
    two dominant patterns (Midtown peaks vs airport flatness) read clearly.
    """
    week = demand.filter(
        pl.col("ts").is_between(WEEK_START, WEEK_START + pl.duration(days=7), closed="left")
    )
    top_zones = (
        week.group_by(["zone_id", "zone", "borough"])
        .agg(pl.col("pickup_count").sum().alias("volume"))
        .sort("volume", descending=True)
        .head(top_n)
    )
    hourly = (
        week.join(top_zones.select("zone_id"), on="zone_id")
        .with_columns(hour_of_week=(pl.col("ts").dt.weekday() - 1) * 24 + pl.col("ts").dt.hour())
        .group_by(["zone_id", "hour_of_week"])
        .agg(pl.col("pickup_count").mean())
    )
    ordered_zones = top_zones.sort(["borough", "volume"], descending=[False, True])
    labels = [f"{row['borough']} / {row['zone']}" for row in ordered_zones.iter_rows(named=True)]
    hours = list(range(7 * 24))
    z = []
    for row in ordered_zones.iter_rows(named=True):
        zone_hours = hourly.filter(pl.col("zone_id") == row["zone_id"])
        values = dict(
            zip(
                zone_hours["hour_of_week"].to_list(),
                zone_hours["pickup_count"].to_list(),
                strict=True,
            )
        )
        z.append([values.get(hour) for hour in hours])
    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=[f"D{h // 24 + 1} {h % 24:02d}h" for h in hours],
            y=labels,
            colorscale="Teal",
            colorbar={"title": "pickups/h"},
        )
    )
    fig.update_layout(
        title="Hour-of-week demand, top zones",
        xaxis_title="hour of week (Mon → Sun)",
        yaxis_title="zone (grouped by borough)",
    )
    fig.update_xaxes(
        tickmode="array",
        tickvals=[f"D{h // 24 + 1} {h % 24:02d}h" for h in hours][::6],
        tickangle=-45,
    )
    return add_takeaway(
        apply_theme(fig, height=760),
        f"outer boroughs run sparse; top {top_n} zones by volume, week of {WEEK_START.date()}",
    )


def fig_actual_vs_pred(preds: pl.DataFrame, top_n: int = 5, days: int = 14) -> go.Figure:
    """(b) Actual vs predicted for the top-N busiest zones (test window slice).

    Headline predictions prefer the tuned variants when present.
    """
    gbm_col = "y_gbm_tuned" if "y_gbm_tuned" in preds.columns else "y_gbm"
    nn_col = "y_nn_tuned" if "y_nn_tuned" in preds.columns else "y_nn"
    top_zones = (
        preds.group_by(["zone_id", "borough"])
        .agg(pl.col("y_true").sum())
        .sort("y_true", descending=True)
        .head(top_n)["zone_id"]
        .to_list()
    )
    window = preds.filter(
        pl.col("ts").is_between(WEEK_START, WEEK_START + pl.duration(days=days), closed="left"),
        pl.col("zone_id").is_in(top_zones),
    )
    fig = make_subplots(
        rows=len(top_zones),
        cols=1,
        shared_xaxes=True,
        subplot_titles=[f"zone {z}" for z in top_zones],
        vertical_spacing=0.05,
    )
    for i, zid in enumerate(top_zones, start=1):
        zdf = window.filter(pl.col("zone_id") == zid).sort("ts")
        fig.add_trace(
            go.Scatter(x=zdf["ts"].to_list(), y=zdf["y_true"].to_list(), name="actual"),
            row=i,
            col=1,
        )
        fig.add_trace(
            go.Scatter(x=zdf["ts"].to_list(), y=zdf[gbm_col].to_list(), name="gbm_tuned"),
            row=i,
            col=1,
        )
        fig.add_trace(
            go.Scatter(x=zdf["ts"].to_list(), y=zdf[nn_col].to_list(), name="temporal_net"),
            row=i,
            col=1,
        )

    def _mae(col: str) -> float | None:
        if col not in preds.columns:
            return None
        return cast(float, (preds[col] - preds["y_true"]).abs().mean())

    gbm_mae, naive_mae = _mae(gbm_col), _mae("y_naive")
    if gbm_mae is not None and naive_mae is not None:
        takeaway = (
            f"Full Q4 holdout: served GBM MAE {gbm_mae:.2f} vs stored 25 h lag "
            f"{naive_mae:.2f}; panels show the first {days} days"
        )
    else:
        takeaway = f"Stored 25 h lag reference; panels show the first {days} days"
    fig.update_layout(
        title=f"Actual vs predicted demand, top {top_n} zones",
        hovermode="x unified",
    )
    return add_takeaway(apply_theme(fig, height=300 * len(top_zones)), takeaway)


def fig_borough_mae(preds: pl.DataFrame) -> go.Figure:
    """(c) Per-borough MAE for every available run (naive included as reference)."""
    fig = go.Figure()
    for name, col in available_runs(preds):
        mae = (
            preds.with_columns(abs_err=(pl.col(col) - pl.col("y_true")).abs())
            .group_by("borough")
            .agg(pl.col("abs_err").mean())
            .sort("borough")
        )
        fig.add_bar(name=name, x=mae["borough"].to_list(), y=mae["abs_err"].to_list())
    takeaway = "stored target-25 h lag (naive_lag24) is the grey reference across boroughs"
    title = "Test MAE by borough and run"
    served_col = "y_gbm_tuned" if "y_gbm_tuned" in preds.columns else "y_gbm"
    if "y_naive" in preds.columns and served_col in preds.columns:
        bronx = preds.filter(pl.col("borough") == "Bronx").select(
            [
                (pl.col("y_naive") - pl.col("y_true")).abs().mean().alias("naive_mae"),
                (pl.col(served_col) - pl.col("y_true")).abs().mean().alias("gbm_mae"),
            ]
        )
        if bronx.height > 0:
            row = bronx.row(0, named=True)
            if row["naive_mae"] is not None and row["gbm_mae"] is not None:
                winner, w_mae, l_mae = (
                    ("stored 25 h lag", row["naive_mae"], row["gbm_mae"])
                    if row["naive_mae"] < row["gbm_mae"]
                    else ("served GBM", row["gbm_mae"], row["naive_mae"])
                )
                takeaway = (
                    f"naive_lag24 (stored target-25 h lag) in grey; Bronx — "
                    f"{winner} {w_mae:.2f} vs {l_mae:.2f} MAE"
                )
                if winner == "stored 25 h lag":
                    title = (
                        "Stored 25 h lag beats served GBM in the Bronx "
                        f"({w_mae:.2f} vs {l_mae:.2f} MAE)"
                    )
    fig.update_layout(
        barmode="group",
        title=title,
        yaxis_title="MAE (pickups/hour)",
    )
    return add_takeaway(apply_theme(fig), takeaway)


def weather_elasticity(preds: pl.DataFrame, demand: pl.DataFrame) -> pl.DataFrame:
    """(d) Honest rain-vs-dry demand ratio per borough on the test window.

    Joins predictions back to the curated weather columns, then a plain
    groupby: dry (PRCP = 0) vs rain (PRCP ≥ 1 mm) hourly demand, with sample
    counts. Caveat (reported alongside): hour-of-week mix is not normalised.
    """
    weather = demand.select(["zone_id", "ts", "prcp_mm", "tmax_c"])
    joined = preds.join(weather, on=["zone_id", "ts"], how="left").with_columns(
        condition=pl.when(pl.col("prcp_mm") >= 1.0).then(pl.lit("rain")).otherwise(pl.lit("dry"))
    )
    by_borough = (
        joined.group_by(["borough", "condition"])
        .agg(pl.col("y_true").mean().alias("mean_pickups"), pl.len().alias("n_hours"))
        .pivot(on="condition", index="borough", values=["mean_pickups", "n_hours"])
    )
    for col in ("mean_pickups_rain", "n_hours_rain"):
        if col not in by_borough.columns:
            by_borough = by_borough.with_columns(**{col: pl.lit(None, dtype=pl.Float64)})
    return by_borough.with_columns(
        rain_vs_dry_ratio=(pl.col("mean_pickups_rain") / pl.col("mean_pickups_dry"))
    ).sort("rain_vs_dry_ratio")


def fig_weather_elasticity(by_borough: pl.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=go.Bar(
            x=by_borough["borough"].to_list(),
            y=by_borough["rain_vs_dry_ratio"].to_list(),
            name="rain / dry ratio",
            marker_color="#38bdf8",
            text=[
                f"{v:.3f}" if v is not None else "-"
                for v in by_borough["rain_vs_dry_ratio"].to_list()
            ],
            textposition="outside",
        )
    )
    fig.add_hline(y=1.0, line_dash="dash", line_color="#f472b6")
    obs = by_borough.drop_nulls("rain_vs_dry_ratio")
    title = "Rain vs dry demand ratio by borough"
    below = obs.filter(pl.col("rain_vs_dry_ratio") < 1.0)
    selected = ("Manhattan", "Queens", "Staten Island")
    if set(selected) <= set(below["borough"].to_list()):
        drops = (1.0 - below.filter(pl.col("borough").is_in(selected))["rain_vs_dry_ratio"]) * 100.0
        lo = cast(float, drops.min())
        hi = cast(float, drops.max())
        title = (
            f"Raw rainy-hour means are {lo:.1f}\u2013{hi:.1f}% lower "
            "in Manhattan, Queens and Staten Island (association, not causation)"
        )
    fig.update_layout(
        title=title,
        yaxis_title="rain / dry ratio",
    )
    if obs.height > 0:
        takeaway = (
            "mean pickup ratio, rain (≥1 mm) vs dry hours; directional — hour-of-week unnormalised"
        )
    else:
        takeaway = "No rainy hours in the window — elasticity not applicable."
    return add_takeaway(apply_theme(fig), takeaway)


def fig_p90_band(preds: pl.DataFrame, days: int = 14) -> go.Figure:
    """Uncertainty band: actual vs GBM mean + p90 upper band, city-wide.

    Prefers the tuned predictions when the tuned models are present.
    """
    gbm_col = "y_gbm_tuned" if "y_gbm_tuned" in preds.columns else "y_gbm"
    p90_col = "y_p90_tuned" if "y_p90_tuned" in preds.columns else "y_p90"
    window = preds.filter(
        pl.col("ts").is_between(WEEK_START, WEEK_START + pl.duration(days=days), closed="left")
    )
    city = (
        window.group_by("ts")
        .agg([pl.col(c).sum() for c in ["y_true", gbm_col, p90_col]] + [pl.len().alias("n_zones")])
        .sort("ts")
    )
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=city["ts"].to_list(),
            y=city[p90_col].to_list(),
            name="p90 band (upper)",
            line={"dash": "dot", "color": "#fbbf24"},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=city["ts"].to_list(),
            y=city[gbm_col].to_list(),
            name="gbm mean",
            line={"color": "#2dd4bf"},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=city["ts"].to_list(),
            y=city["y_true"].to_list(),
            name="actual",
            line={"color": "#f472b6"},
        )
    )
    coverage = p90_coverage(preds, p90_col) * 100
    fig.update_layout(title="City-wide actual vs GBM mean + p90 band")
    return add_takeaway(
        apply_theme(fig),
        f"city-wide over 265 zones, {days} days from {WEEK_START.date()}; "
        f"target 90% (empirical {coverage:.1f}%)",
    )


def fig_zone_fan(preds: pl.DataFrame, top_n: int = 2, days: int = 14) -> go.Figure:
    """Per-zone forecast fan: actual + GBM mean + p90 band for the busiest zones."""
    gbm_col = "y_gbm_tuned" if "y_gbm_tuned" in preds.columns else "y_gbm"
    p90_col = "y_p90_tuned" if "y_p90_tuned" in preds.columns else "y_p90"
    top_zones = (
        preds.group_by(["zone_id", "borough"])
        .agg(pl.col("y_true").sum())
        .sort("y_true", descending=True)
        .head(top_n)["zone_id"]
        .to_list()
    )
    window = preds.filter(
        pl.col("ts").is_between(WEEK_START, WEEK_START + pl.duration(days=days), closed="left"),
        pl.col("zone_id").is_in(top_zones),
    )
    fig = make_subplots(
        rows=top_n,
        cols=1,
        shared_xaxes=True,
        subplot_titles=[f"zone {z}" for z in top_zones],
        vertical_spacing=0.08,
    )
    for i, zid in enumerate(top_zones, start=1):
        zdf = window.filter(pl.col("zone_id") == zid).sort("ts")
        x = zdf["ts"].to_list()
        mean = zdf[gbm_col].to_list()
        upper = zdf[p90_col].to_list()
        fig.add_trace(
            go.Scatter(x=x, y=upper, name="p90", line={"width": 0}, showlegend=i == 1),
            row=i,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=x,
                y=mean,
                name="gbm mean",
                line={"color": "#2dd4bf"},
                fill="tonexty",
                fillcolor="rgba(45,212,191,0.25)",
                showlegend=i == 1,
            ),
            row=i,
            col=1,
        )
        fig.add_trace(
            go.Scatter(x=x, y=zdf["y_true"].to_list(), name="actual", line={"color": "#f472b6"}),
            row=i,
            col=1,
        )
    fig.update_layout(
        title="Zone forecast fan: actual, GBM mean, p90 band",
        hovermode="x unified",
    )
    return add_takeaway(
        apply_theme(fig, height=340 * top_n),
        f"mean + p90 for the top {top_n} busiest zones; same {days}-day window as the "
        "city-wide band",
    )


def p90_coverage(preds: pl.DataFrame, col: str = "y_p90") -> float:
    """Fraction of actuals at or below the p90 prediction (~0.9 = calibrated)."""
    return cast(float, (preds["y_true"] <= preds[col]).mean())


def p90_coverage_by_borough(preds: pl.DataFrame, col: str = "y_p90") -> pl.DataFrame:
    """Empirical p90-band coverage per borough plus overall (target 0.90)."""
    per_borough = (
        preds.with_columns(covered=pl.col("y_true") <= pl.col(col))
        .group_by("borough")
        .agg(
            pl.col("covered").mean().alias("coverage"),
            pl.len().cast(pl.Int64).alias("n_hours"),
        )
        .sort("coverage")
    )
    overall = pl.DataFrame(
        {"borough": ["OVERALL"], "coverage": [p90_coverage(preds, col)], "n_hours": [preds.height]}
    )
    return pl.concat([per_borough, overall])


def fig_p90_calibration(coverage: pl.DataFrame) -> go.Figure:
    """Themed coverage bar chart with a 90% reference line."""
    fig = go.Figure(
        data=go.Bar(
            x=coverage["borough"].to_list(),
            y=coverage["coverage"].to_list(),
            marker_color=[
                "#f472b6" if b == "OVERALL" else "#2dd4bf" for b in coverage["borough"].to_list()
            ],
            text=[f"{v:.1%}" for v in coverage["coverage"].to_list()],
            textposition="outside",
        )
    )
    fig.add_hline(y=0.9, line_dash="dash", line_color="#fbbf24")
    fig.add_annotation(x=0, y=0.905, text="target 90%", showarrow=False, yref="y")
    fig.update_layout(
        title="p90 band coverage by borough",
        yaxis_title="share of zone-hours at or below the p90 band",
        yaxis={"range": [0, 1]},
    )
    overall = coverage.filter(pl.col("borough") == "OVERALL")["coverage"].to_list()[0]
    worst = coverage.filter(pl.col("borough") != "OVERALL").sort("coverage").row(0, named=True)
    return add_takeaway(
        apply_theme(fig),
        f"target 90% — overall {overall:.1%}; tightest borough {worst['borough']} at "
        f"{worst['coverage']:.1%}",
    )


def fig_gbm_feature_importance(
    cfg: MobilityConfig, test: pl.DataFrame, model_name: str = "gbm_tuned.joblib"
) -> go.Figure | None:
    """Permutation importance of the tuned GBM on a bounded test slice.

    Uses the persisted model (no retraining); the scoring slice is the first
    ``hpo.perm_importance_rows`` of the chronological test window.
    """
    import joblib
    from sklearn.inspection import permutation_importance

    model_path = cfg.models_dir / model_name
    if not model_path.exists():
        model_path = cfg.models_dir / "gbm_mean.joblib"
        if not model_path.exists():
            return None
    model = joblib.load(model_path)
    n = min(cfg.hpo.perm_importance_rows, test.height)
    sample = test.head(n)
    X = sample.select(FEATURE_COLUMNS).to_numpy().astype(np.float32)
    y = sample["target"].to_numpy().astype(np.float32)
    result = permutation_importance(
        model, X, y, scoring="neg_mean_absolute_error", n_repeats=3, random_state=cfg.seed
    )
    order = np.argsort(result.importances_mean)
    fig = go.Figure(
        data=go.Bar(
            x=result.importances_mean[order],
            y=[FEATURE_COLUMNS[i] for i in order],
            orientation="h",
            marker_color="#38bdf8",
        )
    )
    fig.update_layout(
        title="Permutation importance (MAE increase)",
        xaxis_title="mean MAE increase when shuffled",
        yaxis_title="feature",
    )
    top = FEATURE_COLUMNS[int(np.argmax(result.importances_mean))]
    return add_takeaway(
        apply_theme(fig),
        f"{model_path.stem} on a test slice (n={n:,}); dominant driver: {top}",
    )


def fig_gbm_vs_nn(
    runs: list[RunResult],
    aligned: dict[str, Any] | None = None,
    *,
    served_run: str = "gbm_tuned",
) -> go.Figure:
    """Run ladder with MAE and MAPE panels plus aligned MAE references.

    MAPE is unit-incompatible with pickup-scale errors, so it gets a separate
    panel instead of sharing an axis with MAE. Aligned seasonal-naive references
    stay on the MAE axis; the legacy MASE twin axis is intentionally omitted.
    """
    names = ["stored 25 h lag" if r.name == "naive_lag24" else r.name for r in runs]

    def _value(run: RunResult, metric: str) -> float:
        m = run.get(metric)
        return m.value if m is not None else float("nan")

    mae = [_value(r, "mae") for r in runs]
    mape = [_value(r, "mape_pct") for r in runs]

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("MAE (pickups) + aligned seasonal baselines", "MAPE (%)"),
    )
    base_grey, accent, served = "#64748b", "#38bdf8", "#2dd4bf"
    fig.add_bar(
        x=names,
        y=mae,
        name="mae",
        row=1,
        col=1,
        showlegend=False,
        marker_color=[
            base_grey
            if ("naive" in n or "stored 25 h lag" in n)
            else served
            if n == served_run
            else accent
            for n in names
        ],
    )
    if aligned is not None:
        references = (
            ("test_seasonal_naive_24h", "aligned 24 h", "#2dd4bf", "dash", "bottom"),
            ("test_seasonal_naive_168h", "aligned 168 h", "#fbbf24", "dashdot", "top"),
        )
        for key, label, color, dash, yanchor in references:
            baseline = aligned.get(key)
            if not isinstance(baseline, dict) or not isinstance(baseline.get("mae"), int | float):
                continue
            value = float(baseline["mae"])
            fig.add_shape(
                type="line",
                xref="x domain",
                x0=0,
                x1=1,
                yref="y",
                y0=value,
                y1=value,
                line={"dash": dash, "color": color, "width": 2},
            )
            fig.add_annotation(
                text=f"{label}: {value:.3f} MAE",
                xref="x domain",
                x=0.02,
                xanchor="left",
                yref="y",
                y=value,
                yanchor=yanchor,
                showarrow=False,
                font={"size": 12, "color": color},
                bgcolor="#0f172a",
            )
    fig.add_bar(
        x=names,
        y=mape,
        name="mape_pct",
        row=1,
        col=2,
        showlegend=False,
        marker_color=[base_grey if "naive" in n else "#f472b6" for n in names],
    )
    best_idx = int(np.nanargmin(mae)) if mae else 0
    best_name = runs[best_idx].name if runs else served_run
    if best_name == served_run:
        title = (
            f"Run ladder: validation-selected {served_run} also has the lowest test MAE "
            f"({mae[best_idx]:.3f})"
        )
    else:
        title = (
            f"Run ladder: {best_name} has the lowest test MAE; "
            f"validation-selected {served_run} is served"
        )
    fig.update_layout(
        title=title,
        yaxis_title="MAE (pickups)",
        yaxis2_title="MAPE (%)",
    )
    fig = apply_theme(fig)
    fig.update_layout(margin={"b": 120})
    fig.update_xaxes(tickangle=-30, tickfont={"size": 11}, automargin=True)
    return fig


# --------------------------------------------------------------------------
# Report assembly
# --------------------------------------------------------------------------


def _markdown(df: pl.DataFrame, floatfmt: str = "{:.4f}") -> str:
    cols = df.columns
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in df.iter_rows(named=True):
        cells = []
        for c in cols:
            v = row[c]
            if v is None:
                cells.append("-")
            elif isinstance(v, float):
                cells.append(floatfmt.format(v))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


_SERVED_PRED_MAP = {
    "gbm_tuned": ("y_gbm_tuned", "y_p90_tuned"),
    "gbm_xgb_tuned": ("y_gbm_xgb_tuned", "y_p90_xgb_tuned"),
    "gbm_lgbm_tuned": ("y_gbm_lgbm_tuned", "y_p90_lgbm_tuned"),
}


def _resolve_served_columns(cfg: MobilityConfig, preds: pl.DataFrame) -> tuple[str, str, str]:
    """Resolve (served_run, point_col, p90_col) from HPO selection or fallback."""
    served_run = "gbm_tuned" if "y_gbm_tuned" in preds.columns else "gbm_mean"
    point_col = "y_gbm_tuned" if "y_gbm_tuned" in preds.columns else "y_gbm"
    p90_col = "y_p90_tuned" if "y_p90_tuned" in preds.columns else "y_p90"
    try:
        from mobility.serving import select_serving_arm

        chosen_run, _, _ = select_serving_arm(cfg)
        cand_point, cand_p90 = _SERVED_PRED_MAP[chosen_run]
        if cand_point in preds.columns and cand_p90 in preds.columns:
            return chosen_run, cand_point, cand_p90
    except FileNotFoundError:
        pass
    return served_run, point_col, p90_col


def build_report(cfg: MobilityConfig | None = None) -> Path:
    """Assemble metrics.json + report.html + figures from persisted artifacts."""
    cfg = cfg or get_config()
    preds_path = cfg.models_dir / "predictions.parquet"
    if not preds_path.exists():
        raise FileNotFoundError(f"missing {preds_path} — run the train stages first")
    preds = pl.read_parquet(preds_path)
    demand = pl.read_parquet(cfg.zone_hour_demand_path)
    zones = pl.read_parquet(cfg.zones_path)

    scale = naive_scale(cfg)
    runs = overall_metrics(preds, scale)
    comparison_md = RunComparison(runs).to_markdown()
    ranking = compare_runs(runs, "mae")
    borough_mae = per_borough_mae(preds)
    weather = weather_elasticity(preds, demand)
    demand_zoned = demand.join(
        zones.select(["location_id", "zone"]), left_on="zone_id", right_on="location_id"
    )

    served_run, point_col, p90_col = _resolve_served_columns(cfg, preds)
    coverage = p90_coverage(preds, p90_col)
    coverage_borough = p90_coverage_by_borough(preds, p90_col)
    from mobility.conformal import evaluate_conformal, fig_conformal_coverage

    conformal = evaluate_conformal(preds, p90_col, point_col)
    pred_cols = dict(MODEL_PREDS)
    paired_cols = {pred_cols[name] for pair in PAIRED_INTERVAL_COMPARISONS for name in pair}
    paired = paired_mae_intervals(preds) if paired_cols <= set(preds.columns) else None
    importance_fig = None
    has_gbm_model = (cfg.models_dir / "gbm_tuned.joblib").exists() or (
        cfg.models_dir / "gbm_mean.joblib"
    ).exists()
    test_path = cfg.features_dir / "test.parquet"
    if has_gbm_model and test_path.exists():
        importance_fig = fig_gbm_feature_importance(cfg, pl.read_parquet(test_path))
    metrics_path = cfg.reports_dir / "metrics.json"
    prior_analysis: dict[str, Any] = {}
    if metrics_path.exists():
        prior = json.loads(metrics_path.read_text()).get("analysis")
        if isinstance(prior, dict):
            prior_analysis = prior
    aligned = prior_analysis.get("aligned_seasonal_naive")
    figures = {
        "hour_borough_heatmap": fig_hour_borough_heatmap(demand),
        "eda_trips_profile": fig_eda_trips_profile(demand),
        "zone_hour_heatmap": fig_zone_hour_heatmap(demand_zoned),
        "actual_vs_pred_top5": fig_actual_vs_pred(preds),
        "borough_mae": fig_borough_mae(preds),
        "weather_elasticity": fig_weather_elasticity(weather),
        "p90_band": fig_p90_band(preds),
        "p90_calibration": fig_p90_calibration(coverage_borough),
        "conformal_coverage": fig_conformal_coverage(conformal, overall_coverage=coverage),
        "gbm_vs_nn": add_takeaway(
            fig_gbm_vs_nn(
                runs, aligned if isinstance(aligned, dict) else None, served_run=served_run
            ),
            "dashed = aligned 24 h/168 h MAE; grey = stored target - 25 h lag; "
            f"{preds.height:,} zone-hour holdout",
        ),
    }
    if importance_fig is not None:
        figures["gbm_feature_importance"] = importance_fig
    figures["zone_fan"] = fig_zone_fan(preds)
    try:
        from mobility.geo import fig_zone_demand_map, fig_zone_residual_map

        figures["zone_demand_map"] = fig_zone_demand_map(demand)
        figures["zone_residual_map"] = fig_zone_residual_map(preds)
    except FileNotFoundError as e:
        logger.warning("geo figures skipped: %s", e)

    cfg.reports_dir.mkdir(parents=True, exist_ok=True)
    figures_dir = cfg.reports_dir / "figures"
    for name, fig in figures.items():
        save_html(fig, figures_dir / f"{name}.html")
        save_json(fig, figures_dir / f"{name}.json")

    metrics: dict[str, Any] = {r.name: {m.name: m.value for m in r.metrics} for r in runs}
    # Analysis lives under top-level ``analysis`` (read-modify-write, so keys
    # this stage does not own survive); ``_meta`` is the provenance stamper's
    # key (scripts/stamp_metrics_meta.py replaces it wholesale).
    metrics["analysis"] = prior_analysis | {
        "split": f"temporal holdout from {cfg.train_cutoff.isoformat()}",
        "served_arm": served_run,
        "p90_coverage": coverage,
        "p90_coverage_by_borough": {
            r["borough"]: round(cast(float, r["coverage"]), 4)
            for r in coverage_borough.iter_rows(named=True)
        },
        "n_test_rows": preds.height,
        "mae_ranking": ranking["ranking"],
    }
    metrics["deltas"] = baseline_deltas(runs)
    metrics["conformal"] = conformal
    if paired is not None:
        metrics["paired_intervals"] = paired
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n")

    report = EvalReport(title="Project 07 — Urban Mobility Demand Intelligence")
    report.add_markdown_table("Overall test metrics (next-hour pickups)", comparison_md)
    if paired is not None:
        paired_rows = []
        for name, comparison in paired["comparisons"].items():
            for protocol in ("day_block", "zone_cluster"):
                block = comparison[protocol]
                paired_rows.append(
                    {
                        "comparison": name,
                        "protocol": protocol,
                        "mae_delta": block["point_mae_delta"],
                        "ci95": (f"[{block['ci95'][0]:.3f}, {block['ci95'][1]:.3f}]"),
                    }
                )
        report.add_markdown_table(
            "Paired MAE deltas (challenger minus baseline; negative favors challenger)",
            _markdown(pl.DataFrame(paired_rows), floatfmt="{:.3f}"),
        )
    report.add_markdown_table("Per-borough test MAE (gbm_mean)", _markdown(borough_mae))
    report.add_markdown_table(
        "Rain vs dry demand association by borough",
        _markdown(weather),
    )
    report.add_markdown_table(
        "p90 band empirical coverage by borough (target 0.90)",
        _markdown(coverage_borough, floatfmt="{:.4f}"),
    )
    weather_obs = weather.drop_nulls("rain_vs_dry_ratio")  # boroughs without rain hours
    if weather_obs.height > 0:
        lowest = weather_obs.sort("rain_vs_dry_ratio").row(0, named=True)
        highest = weather_obs.sort("rain_vs_dry_ratio", descending=True).row(0, named=True)
        rain_insight = (
            f"<li><b>Rain/dry association:</b> ratios range from {lowest['borough']} at "
            f"{lowest['rain_vs_dry_ratio']:.3f}x to {highest['borough']} at "
            f"{highest['rain_vs_dry_ratio']:.3f}x dry-hour demand.</li>"
        )
    else:
        rain_insight = (
            "<li>No rainy hours in the evaluation window — rain/dry comparison not applicable.</li>"
        )
    report.add_html(
        "Business insights",
        "<ul>"
        + rain_insight
        + (
            f"<li><b>p90 uncertainty band calibration:</b> {coverage:.1%} of "
            "realised zone-hours fall at or below the quantile-GBM upper band "
            "(target 90%) — usable for fleet/staffing buffers.</li>"
        )
        + (
            f"<li><b>Best model by MAE:</b> {ranking['ranking'][0]} "
            f"({metrics[ranking['ranking'][0]]['mae']:.3f} pickups/hour MAE city-wide).</li>"
        )
        + (
            "<li>Caveat: rain/dry ratios are raw groupbys — hour-of-week mix "
            "is not normalised; treat them as descriptive associations, not "
            "causal estimates.</li>"
        )
        + "</ul>",
    )
    first_plotly = True
    for name in figures:
        # the standalone .html stays on disk for the API figure route; the
        # report itself embeds the div so committed reports self-contain
        report.add_figure(
            name.replace("_", " ").title(), figures[name], include_plotlyjs=first_plotly
        )
        first_plotly = False
    return report.write(cfg.reports_dir / "report.html")


def evaluate(cfg: MobilityConfig | None = None) -> Path:
    """Evaluate entry point (alias kept for the CLI/dvc stage name)."""
    path = build_report(cfg)
    logger.info("report -> %s", path)
    return path
