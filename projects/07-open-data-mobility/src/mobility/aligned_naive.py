"""Timestamp-aligned seasonal-naive analysis over committed feature parquet files.

A feature row is issued at ``ts`` for a target at ``ts + 1h``. The stored
``lag_h`` therefore refers to ``target - (h + 1)h``. For an aligned h-hour
seasonal-naive prediction, look up ``lag_h`` on the same-zone row issued at the
target hour; that value is already observed at the original issue time.
"""

import json
from typing import Any, cast

import polars as pl
from portfolio_core.logging import get_logger

from mobility.config import MobilityConfig, get_config
from mobility.evaluate import paired_prediction_intervals

logger = get_logger(__name__)

ANALYSIS_KEY = "aligned_seasonal_naive"


def aligned_naive(frame: pl.DataFrame, hours: int) -> pl.DataFrame:
    """Align target with the same-zone seasonal lag exactly ``hours`` earlier."""
    lag = f"lag_{hours}"
    targets = frame.select("zone_id", "ts", "target").with_columns(
        target_ts=pl.col("ts") + pl.duration(hours=1)
    )
    lookup = frame.select("zone_id", "ts", lag).rename({"ts": "target_ts", lag: "prediction"})
    return targets.join(lookup, on=["zone_id", "target_ts"], how="inner", validate="1:1")


def verify_stored_lag_24(frame: pl.DataFrame) -> dict[str, int | float]:
    """Verify that stored lag_24 equals demand 25 hours before the target."""
    targets = frame.select("zone_id", "ts", "target", "lag_24").with_columns(
        target_ts=pl.col("ts") + pl.duration(hours=1)
    )
    targets = targets.with_columns(source_ts=pl.col("target_ts") - pl.duration(hours=25))
    history = frame.select("zone_id", "ts", "target").with_columns(
        source_ts=pl.col("ts") + pl.duration(hours=1)
    )
    joined = targets.join(
        history.select("zone_id", "source_ts", pl.col("target").alias("history_target")),
        on=["zone_id", "source_ts"],
        how="inner",
        validate="1:1",
    )
    matches = joined["lag_24"] == joined["history_target"]
    n_rows = joined.height
    n_matches = int(matches.sum())
    if n_rows == 0 or n_matches != n_rows:
        raise ValueError("stored lag_24 does not consistently match target minus 25 hours")
    return {
        "target_offset_hours": 25,
        "n_rows": n_rows,
        "n_matches": n_matches,
        "match_fraction": n_matches / n_rows,
    }


def _mae(frame: pl.DataFrame, prediction: str = "prediction") -> float:
    value = (frame["target"] - frame[prediction]).abs().mean()
    return cast(float, value)


def _model_comparison(
    aligned: pl.DataFrame, predictions: pl.DataFrame, column: str, scale: float
) -> dict[str, int | float]:
    paired = aligned.join(
        predictions.select("zone_id", "ts", pl.col(column).alias("model_prediction")),
        on=["zone_id", "ts"],
        how="inner",
        validate="1:1",
    )
    model_mae = _mae(paired, "model_prediction")
    naive_mae = _mae(paired)
    return {
        "n_rows": paired.height,
        "mae": model_mae,
        "mae_delta": model_mae - naive_mae,
        "mae_reduction_pct": (naive_mae - model_mae) / naive_mae * 100.0,
        "mase": model_mae / scale,
    }


def _paired_aligned(aligned: pl.DataFrame, predictions: pl.DataFrame) -> pl.DataFrame:
    """Join tuned tree predictions to one aligned-baseline row set."""
    cols = ["zone_id", "ts", "y_gbm_tuned", "y_gbm_xgb_tuned"]
    if "y_gbm_lgbm_tuned" in predictions.columns:
        cols.append("y_gbm_lgbm_tuned")
    return aligned.join(
        predictions.select(cols),
        on=["zone_id", "ts"],
        how="inner",
        validate="1:1",
    ).rename({"target": "y_true"})


def _aligned_intervals(paired_24: pl.DataFrame, paired_168: pl.DataFrame) -> dict[str, Any]:
    """Apply the frozen paired bootstrap to tuned tree models and aligned baselines."""
    comparisons: dict[str, Any] = {}
    protocol: dict[str, Any] = {}
    for hours, paired in ((24, paired_24), (168, paired_168)):
        specs: list[tuple[str, str, str]] = [
            (f"gbm_tuned_vs_{hours}h", "y_gbm_tuned", "prediction"),
            (f"gbm_xgb_tuned_vs_{hours}h", "y_gbm_xgb_tuned", "prediction"),
        ]
        if "y_gbm_lgbm_tuned" in paired.columns:
            specs.append((f"gbm_lgbm_tuned_vs_{hours}h", "y_gbm_lgbm_tuned", "prediction"))
        result = paired_prediction_intervals(paired, tuple(specs))
        protocol = {key: value for key, value in result.items() if key != "comparisons"}
        for comparison in result["comparisons"].values():
            comparison["baseline"] = f"aligned_{hours}h"
        comparisons.update(result["comparisons"])
    return protocol | {"comparisons": comparisons}


def build_aligned_analysis(
    train: pl.DataFrame, test: pl.DataFrame, predictions: pl.DataFrame
) -> dict[str, Any]:
    """Compute aligned 24 h/168 h MAEs, model comparisons, and paired intervals."""
    aligned_24 = aligned_naive(test, 24)
    aligned_168 = aligned_naive(test, 168)
    train_24 = aligned_naive(train, 24)
    scale = _mae(train_24)
    if scale <= 0:
        raise ValueError("aligned in-sample seasonal-naive-24 scale must be positive")
    paired_24 = _paired_aligned(aligned_24, predictions)
    paired_168 = _paired_aligned(aligned_168, predictions)
    out: dict[str, Any] = {
        "method": (
            "target_ts = issue_ts + 1h; aligned lag_h is lag_h from the same-zone "
            "row issued at target_ts; metrics use inner-joined rows"
        ),
        "stored_lag_24_verification": verify_stored_lag_24(test),
        "train_seasonal_naive_24h_mae": scale,
        "test_seasonal_naive_24h": {"mae": _mae(aligned_24), "n_rows": aligned_24.height},
        "test_seasonal_naive_168h": {"mae": _mae(aligned_168), "n_rows": aligned_168.height},
        "gbm_tuned_vs_24h": _model_comparison(aligned_24, predictions, "y_gbm_tuned", scale),
        "gbm_xgb_tuned_vs_24h": _model_comparison(
            aligned_24, predictions, "y_gbm_xgb_tuned", scale
        ),
        "gbm_tuned_vs_168h": _model_comparison(aligned_168, predictions, "y_gbm_tuned", scale),
        "gbm_xgb_tuned_vs_168h": _model_comparison(
            aligned_168, predictions, "y_gbm_xgb_tuned", scale
        ),
        "paired_intervals": _aligned_intervals(paired_24, paired_168),
    }
    if "y_gbm_lgbm_tuned" in predictions.columns:
        out["gbm_lgbm_tuned_vs_24h"] = _model_comparison(
            aligned_24, predictions, "y_gbm_lgbm_tuned", scale
        )
        out["gbm_lgbm_tuned_vs_168h"] = _model_comparison(
            aligned_168, predictions, "y_gbm_lgbm_tuned", scale
        )
    return out


def main(cfg: MobilityConfig | None = None) -> None:
    """Add the aligned analysis key without changing any existing metric value."""
    cfg = cfg or get_config()
    train = pl.read_parquet(cfg.features_dir / "train.parquet")
    test = pl.read_parquet(cfg.features_dir / "test.parquet")
    predictions = pl.read_parquet(cfg.models_dir / "predictions.parquet")
    result = build_aligned_analysis(train, test, predictions)

    metrics_path = cfg.reports_dir / "metrics.json"
    metrics = json.loads(metrics_path.read_text())
    analysis = metrics.setdefault("analysis", {})
    analysis[ANALYSIS_KEY] = result
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n")
    logger.info("aligned seasonal-naive analysis -> %s analysis.%s", metrics_path, ANALYSIS_KEY)


if __name__ == "__main__":
    main()
