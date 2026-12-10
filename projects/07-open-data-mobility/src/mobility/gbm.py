"""Torch-free GBM factory + HPO result accessor (extracted from model.py).

Wave 15: ``model.py`` imports torch at module level (TemporalNet), which made
every consumer of the GBM factory pull torch into its process — including the
drift-check path (``drift`` → ``serving``). The GBM helpers live here so
``serving``/``drift``/``transfer`` stay torch-free; ``model`` and ``tune``
re-export them for compatibility (same wave-11 rationale that keeps
xgboost/lightgbm out of the torch process — this module imports neither).
"""

import json
import math
from typing import Any

import numpy as np
import polars as pl
from sklearn.ensemble import HistGradientBoostingRegressor

from mobility.config import MobilityConfig


def _time_ordered(frame: pl.DataFrame) -> pl.DataFrame:
    """Rows in (ts, zone_id) order so any tail/split is a time cut, not a zone cut."""
    return frame.sort(["ts", "zone_id"])


def _temporal_val_split_ts(
    ts: np.ndarray | pl.Series, *, val_frac: float = 0.2, gap_hours: int = 24
) -> tuple[np.ndarray, np.ndarray]:
    """Fit = ts < val_from - gap; val = ts >= val_from; val_from on unique timestamps."""
    if not 0.0 < val_frac < 1.0:
        raise ValueError(f"val_frac must be in (0, 1), got {val_frac}")
    if gap_hours < 0:
        raise ValueError(f"gap_hours must be >= 0, got {gap_hours}")
    ts_arr = ts.to_numpy() if isinstance(ts, pl.Series) else np.asarray(ts)
    if ts_arr.size == 0:
        raise ValueError("ts must be non-empty")
    unique_ts = np.unique(ts_arr)
    pos = math.floor((1.0 - val_frac) * unique_ts.size)
    if pos <= 0 or pos >= unique_ts.size:
        raise ValueError(
            f"cannot split {unique_ts.size} unique timestamps with val_frac={val_frac}"
        )
    val_from = unique_ts[pos]
    fit_cutoff = val_from - np.timedelta64(gap_hours, "h")
    fit_idx = np.flatnonzero(ts_arr < fit_cutoff)
    val_idx = np.flatnonzero(ts_arr >= val_from)
    if fit_idx.size == 0 or val_idx.size == 0:
        raise ValueError(
            f"temporal split produced an empty side (fit={fit_idx.size}, val={val_idx.size})"
        )
    return fit_idx, val_idx


def _val_window_bounds(
    train: pl.DataFrame,
    fit_idx: np.ndarray,
    val_idx: np.ndarray,
    *,
    gap_hours: int = 24,
) -> dict[str, Any]:
    """Actual fit/val timestamp bounds, zone coverage, and gap length."""
    fit_frame = train[fit_idx]
    val_frame = train[val_idx]
    return {
        "fit_until": str(fit_frame["ts"].max()),
        "val_from": str(val_frame["ts"].min()),
        "n_zones_fit": int(fit_frame["zone_id"].n_unique()),
        "n_zones_val": int(val_frame["zone_id"].n_unique()),
        "gap_hours": int(gap_hours),
    }


def _make_gbm(
    params: dict[str, Any], *, seed: int, quantile: float | None = None
) -> HistGradientBoostingRegressor:
    """GBM from a plain param dict (HPO output); quantile=None → squared error."""
    max_iter = (
        int(params.get("quantile_max_iter", 200))
        if quantile is not None
        else int(params["max_iter"])
    )
    return HistGradientBoostingRegressor(
        loss="quantile" if quantile is not None else "squared_error",
        quantile=quantile,
        max_iter=max_iter,
        learning_rate=float(params["learning_rate"]),
        max_leaf_nodes=int(params["max_leaf_nodes"]),
        min_samples_leaf=int(params["min_samples_leaf"]),
        l2_regularization=float(params["l2_regularization"]),
        max_features=float(params.get("max_features", 1.0)),
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=20,
        random_state=seed,
    )


def hpo_result(cfg: MobilityConfig, kind: str) -> dict[str, Any] | None:
    """Best HPO params for ``kind`` ∈ {gbm, nn}; None when tuning has not run."""
    path = cfg.models_dir / f"hpo_{kind}.json"
    if not path.exists():
        return None
    result: dict[str, Any] = json.loads(path.read_text())
    return result
