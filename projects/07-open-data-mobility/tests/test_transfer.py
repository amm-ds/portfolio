"""Cross-service transfer: honest-takeaway figure + result structure."""

from mobility.transfer import fig_green_transfer


def _result() -> dict:
    return {
        "window": "2024-03 green taxi (n=100 zone-hours)",
        "features_from": "green Jan-Feb history",
        "overall": {
            "naive_lag24": {"mae": 0.212, "rmse": 1.10, "mape_pct": 81.8},
            "gbm_mean": {"mae": 0.294, "rmse": 0.911, "mape_pct": 66.6},
            "gbm_tuned": {"mae": 0.296, "rmse": 0.908, "mape_pct": 66.7},
        },
        "mae_by_borough": {
            "gbm_tuned": {"Manhattan": 0.42},
            "naive_lag24": {"Manhattan": 0.37},
        },
    }


def test_transfer_figure_marks_mixed_result() -> None:
    """When naive beats the GBM on MAE, the takeaway must say so plainly."""
    fig = fig_green_transfer(_result())
    # The takeaway rides in the title as a second line (add_takeaway).
    assert "Mixed transfer" in fig.layout.title.text
    assert "negative = lower error" in fig.layout.title.text
    assert "MAE 0.30 vs naive 0.21 (+40%)" in fig.layout.title.text
    assert "RMSE (-17%)" in fig.layout.title.text
    assert "MAPE 66.7% vs naive 81.8%" in fig.layout.title.text
    assert list(fig.data[0].x) == ["naive_lag24", "gbm_mean", "gbm_tuned"]  # reference first


def test_transfer_figure_includes_green_retrained_arm() -> None:
    """The per-service retraining control renders as the fourth bar, last."""
    result = {
        "window": "2024-03 green taxi (n=100 zone-hours)",
        "features_from": "green Jan-Feb history",
        "overall": {
            "naive_lag24": {"mae": 0.212, "rmse": 1.10, "mape_pct": 81.8},
            "gbm_mean": {"mae": 0.294, "rmse": 0.911, "mape_pct": 66.6},
            "gbm_tuned": {"mae": 0.296, "rmse": 0.908, "mape_pct": 66.7},
            "gbm_green_retrained": {"mae": 0.205, "rmse": 0.87, "mape_pct": 70.1},
        },
    }
    fig = fig_green_transfer(result)
    assert list(fig.data[0].x) == [
        "naive_lag24",
        "gbm_mean",
        "gbm_tuned",
        "gbm_green_retrained",
    ]
    assert "green-trained control" in fig.layout.title.text


def test_gbm_vs_nn_names_and_colors_stored_lag_grey() -> None:
    from mobility.evaluate import fig_gbm_vs_nn
    from portfolio_eval.metrics import MetricResult, RunResult

    runs = [
        RunResult(
            name="naive_lag24",
            metrics=[
                MetricResult(name="mae", value=6.5),
                MetricResult(name="mape_pct", value=80.0),
            ],
        ),
        RunResult(
            name="gbm_tuned",
            metrics=[
                MetricResult(name="mae", value=4.7),
                MetricResult(name="mape_pct", value=50.0),
            ],
        ),
    ]
    fig = fig_gbm_vs_nn(runs)
    assert fig.data[0].x[0] == "stored 25 h lag"
    assert fig.data[0].marker.color[0] == "#64748b"
    assert fig.data[0].marker.color[1] == "#2dd4bf"
