"""Tie labels derive from ordered engine names, not a hard-coded winner."""

from data_engineering.figures import task_times_dotplot
from data_engineering.report import headline_table


def _cell(median: float, low: float, high: float) -> dict:
    return {
        "time_median_s": median,
        "time_min_s": low,
        "time_max_s": high,
        "time_all_s": [low, median, high],
    }


def test_report_and_figure_tallies_use_ordered_engine_names() -> None:
    metrics = {
        "tasks": {
            "read_csv": {
                "engines": {
                    "polars": _cell(1.0, 0.9, 1.1),
                    "duckdb": _cell(0.5, 0.4, 0.6),
                }
            },
            "groupby": {
                "engines": {
                    "polars": _cell(0.5, 0.4, 0.6),
                    "duckdb": _cell(0.55, 0.45, 0.65),
                }
            },
        }
    }

    table = headline_table(metrics)
    assert "| read_csv |" in table and "| DuckDB |" in table
    assert "Polars / DuckDB (tie)" in table

    title = task_times_dotplot(metrics).layout.title.text
    assert "DuckDB clearly fastest on 1 of 2 tasks" in title
    assert "Polars and DuckDB overlap within repeat noise on 1" in title
