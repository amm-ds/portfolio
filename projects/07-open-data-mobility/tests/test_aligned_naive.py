"""Timestamp alignment for the seasonal-naive correction."""

import json
from datetime import datetime, timedelta

import polars as pl
import pytest
from mobility.aligned_naive import (
    ANALYSIS_KEY,
    aligned_naive,
    build_aligned_analysis,
    verify_stored_lag_24,
)
from mobility.cli import app
from mobility.config import MobilityConfig
from typer.testing import CliRunner

runner = CliRunner()


def _features(periods: int = 200) -> tuple[pl.DataFrame, list[int]]:
    start = datetime(2024, 1, 1)
    counts = [i % 24 + (i // 24) for i in range(periods + 1)]
    rows = []
    for i in range(periods):
        rows.append(
            {
                "zone_id": 1,
                "ts": start + timedelta(hours=i),
                "target": counts[i + 1],
                "lag_24": counts[i - 24] if i >= 24 else None,
                "lag_168": counts[i - 168] if i >= 168 else None,
            }
        )
    return pl.DataFrame(rows, infer_schema_length=periods).drop_nulls(), counts


def test_aligned_naive_uses_target_hour_not_stored_offset() -> None:
    frame, counts = _features()
    start = datetime(2024, 1, 1)
    for hours in (24, 168):
        aligned = aligned_naive(frame, hours)
        for row in aligned.iter_rows(named=True):
            issue_index = int((row["ts"] - start).total_seconds() // 3600)
            assert row["target"] == counts[issue_index + 1]
            assert row["prediction"] == counts[issue_index + 1 - hours]


def test_stored_lag_24_is_target_minus_25_hours() -> None:
    frame, _ = _features()
    verification = verify_stored_lag_24(frame)
    assert verification["target_offset_hours"] == 25
    assert verification["n_rows"] > 0
    assert verification["n_matches"] == verification["n_rows"]
    assert verification["match_fraction"] == 1.0


def test_aligned_naive_cli_writes_key_from_fixture_parquets(
    cfg: MobilityConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The standalone command writes only the aligned analysis on tiny fixtures."""
    frame, _ = _features()
    frame.write_parquet(cfg.features_dir / "train.parquet")
    frame.write_parquet(cfg.features_dir / "test.parquet")
    predictions = frame.select("zone_id", "ts", "target").with_columns(
        y_gbm_tuned=pl.col("target") * 0.5,
        y_gbm_xgb_tuned=pl.col("target") * 0.75,
    )
    cfg.models_dir.mkdir(parents=True, exist_ok=True)
    predictions.write_parquet(cfg.models_dir / "predictions.parquet")
    cfg.reports_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = cfg.reports_dir / "metrics.json"
    metrics_path.write_text(
        json.dumps({"_meta": {"schema_version": 1}, "analysis": {"prior_key": "kept"}})
    )
    monkeypatch.setattr("mobility.cli._cfg", lambda: cfg)

    result = runner.invoke(app, ["aligned-naive"])

    assert result.exit_code == 0, result.output
    written = json.loads(metrics_path.read_text())
    assert written["_meta"] == {"schema_version": 1}
    assert written["analysis"]["prior_key"] == "kept"
    expected = build_aligned_analysis(frame, frame, predictions)
    assert written["analysis"][ANALYSIS_KEY] == expected
    assert expected["test_seasonal_naive_24h"]["n_rows"] > 0
    assert expected["test_seasonal_naive_168h"]["n_rows"] > 0
    intervals = expected["paired_intervals"]
    assert intervals["n_resamples"] == 2_000
    assert intervals["seed"] == 42
    assert intervals["day_block_length"] == 7
    for model in ("gbm_tuned", "gbm_xgb_tuned"):
        for hours in (24, 168):
            comparison_key = f"{model}_vs_{hours}h"
            comparison = expected[comparison_key]
            interval = intervals["comparisons"][comparison_key]
            assert comparison["n_rows"] == interval["n_rows"]
            assert interval["baseline"] == f"aligned_{hours}h"
            for protocol in ("day_block", "zone_cluster"):
                assert interval[protocol]["point_mae_delta"] == pytest.approx(
                    comparison["mae_delta"]
                )
                assert len(interval[protocol]["ci95"]) == 2
