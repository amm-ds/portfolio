"""Regression tests for compact, non-duplicated forecast figures."""

import polars as pl
import pytest
from demand_forecasting.evaluate import figure_eda_units_distribution
from demand_forecasting.m5_full import CANDIDATES
from demand_forecasting.m5_full_figures import fig_pooling_panel, fig_selection_origins


def test_units_distribution_is_prebinned() -> None:
    units = [0, 0, 1, 2, 3, 5, 8, 13]
    fig = figure_eda_units_distribution(pl.DataFrame({"units": units}))

    assert len(fig.data) == 1
    assert fig.data[0].type == "bar"
    assert len(fig.data[0].x) == 60
    assert sum(fig.data[0].y) == len(units)
    assert fig.data[0].customdata.shape == (60, 2)


def test_pooling_panel_uses_full_panel_bias_and_zero_day_metrics() -> None:
    test = {
        candidate: {
            "bias": index / 100.0,
            "zero_day_accuracy": 0.5 + index / 100.0,
            "zero_day_accuracy_intermittent": 0.6 + index / 100.0,
        }
        for index, candidate in enumerate(CANDIDATES)
    }
    fig = fig_pooling_panel({"test": test})

    assert len(fig.data) == 3
    assert fig.data[0].name == "bias"
    assert list(fig.data[0].y) == pytest.approx(list(range(len(CANDIDATES))))
    assert fig.data[1].name == "all zero-actual days"
    assert fig.data[2].name == "intermittent series"
    assert "Forecast bias and quiet-day accuracy" in str(fig.layout.title.text)


def test_selection_origins_uses_committed_nine_origin_scores() -> None:
    origins = [f"2016-03-{day:02d}" for day in range(20, 29)]
    selection = {
        candidate: {"official_wrmsse_per_origin": [index + offset for index in range(9)]}
        for candidate, offset in (
            ("seasonal_naive", 0.9),
            ("lgbm_pool_store", 0.6),
            ("convex_ensemble", 0.5),
        )
    }
    fig = fig_selection_origins({"origins": {"selection": origins}, "selection": selection})

    assert len(fig.data) == 3
    assert all(list(trace.x) == origins for trace in fig.data)
    assert list(fig.data[1].y) == pytest.approx([0.6 + index for index in range(9)])
    assert fig.layout.xaxis.title.text == "selection origin"
