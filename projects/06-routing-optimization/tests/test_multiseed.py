"""Fast unit tests for routing_optimization.multiseed aggregation (WP3 / F7)."""

from __future__ import annotations

import statistics

import pytest
from routing_optimization.multiseed import summarize_multiseed


def test_summarize_multiseed_mean_sd_and_max() -> None:
    """Aggregation computes exact mean and sample sd over fake per-seed rows."""
    per_seed = [
        {
            "seed": 42,
            "mean_gap_pct": 4.2,
            "max_gap_pct": 19.5,
            "mean_vehicles": 11.0,
            "mean_runtime_s": 0.8,
        },
        {
            "seed": 43,
            "mean_gap_pct": 4.6,
            "max_gap_pct": 20.5,
            "mean_vehicles": 10.8,
            "mean_runtime_s": 0.9,
        },
        {
            "seed": 44,
            "mean_gap_pct": 4.4,
            "max_gap_pct": 19.5,
            "mean_vehicles": 11.2,
            "mean_runtime_s": 1.0,
        },
    ]
    summary = summarize_multiseed(per_seed)
    assert summary["mean_gap_pct_mean"] == round(statistics.mean([4.2, 4.6, 4.4]), 4)
    assert summary["mean_gap_pct_std"] == round(statistics.stdev([4.2, 4.6, 4.4]), 4)
    assert summary["max_gap_pct_mean"] == round(statistics.mean([19.5, 20.5, 19.5]), 4)
    assert summary["max_gap_pct_std"] == round(statistics.stdev([19.5, 20.5, 19.5]), 4)
    assert summary["mean_vehicles_mean"] == round(statistics.mean([11.0, 10.8, 11.2]), 4)
    assert summary["mean_vehicles_std"] == round(statistics.stdev([11.0, 10.8, 11.2]), 4)
    assert summary["mean_runtime_s_mean"] == round(statistics.mean([0.8, 0.9, 1.0]), 4)


def test_summarize_multiseed_single_seed_and_empty() -> None:
    """Single seed yields zero sd; empty input raises ValueError."""
    single = summarize_multiseed(
        [
            {
                "seed": 42,
                "mean_gap_pct": 4.25,
                "max_gap_pct": 19.5,
                "mean_vehicles": 10.9,
                "mean_runtime_s": 0.75,
            }
        ]
    )
    assert single["mean_gap_pct_std"] == 0.0
    assert single["max_gap_pct_std"] == 0.0
    assert single["mean_vehicles_std"] == 0.0

    with pytest.raises(ValueError, match="non-empty"):
        summarize_multiseed([])
