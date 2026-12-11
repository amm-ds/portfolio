"""SHA-pinned loader, 12-level hierarchy aggregation, and official WRMSSE for M5 full."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.io import sha256_of
from portfolio_core.logging import get_logger

from demand_forecasting.m5_full_constants import (
    M5_LEVELS,
)

logger = get_logger("demand_forecasting.m5_full")


def verify_m5_full_checksums(raw_dir: Path) -> dict[str, str]:
    """Check the downloaded zip + parquet cache against their pins.

    Missing files and pin mismatches raise ValueError (the track must never
    silently evaluate a drifted dataset), exactly like
    :func:`demand_forecasting.m5_data.verify_m5_checksums` does for the subset.
    """
    out: dict[str, str] = {}
    from demand_forecasting import m5_full

    for rel, expected in m5_full.FULL_CHECKSUMS.items():
        path = Path(raw_dir) / rel
        if not path.exists():
            raise ValueError(f"missing M5 full-panel file: {path}")
        actual = sha256_of(path)
        if actual != expected:
            raise ValueError(
                f"M5 full-panel checksum changed for {rel}: {actual}. "
                "The pinned panel no longer matches the Phase-0 pin."
            )
        out[rel] = actual
    return out


def load_m5_full(raw_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load (Y, X, S) of the pinned full panel from the datasetsforecast cache.

    ``raw_dir`` is the ``data_m5/raw`` directory holding ``m5/datasets/m5.zip``
    and ``.cache/m5/m5/*.parquet``. Checks the Phase-0 pins, asserts the long
    schema, casts to pandas, and validates the panel shape generically (series
    run contiguously to the panel end; enough history for the lag-28 features
    at any legal origin). Generic — not hardcoded to 30,490/1,969 — so the
    toy fixtures in the tests exercise the same code path; the real-panel
    cardinalities are pinned by the checksums and asserted in the test suite.
    """
    raw_dir = Path(raw_dir)
    verify_m5_full_checksums(raw_dir)
    cache = raw_dir / ".cache" / "m5" / "m5"
    y = pd.read_parquet(cache / "Y_df.parquet")
    x = pd.read_parquet(cache / "X_df.parquet")
    s = pd.read_parquet(cache / "S_df.parquet")
    if tuple(y.columns) != ("unique_id", "ds", "y"):
        raise ValueError(f"full-panel Y schema drifted: {y.columns.tolist()}")
    if tuple(s.columns) != ("unique_id", "item_id", "dept_id", "cat_id", "store_id", "state_id"):
        raise ValueError(f"full-panel S schema drifted: {s.columns.tolist()}")
    expected_x = (
        "unique_id",
        "ds",
        "event_name_1",
        "event_type_1",
        "event_name_2",
        "event_type_2",
        "snap_CA",
        "snap_TX",
        "snap_WI",
        "sell_price",
    )
    if tuple(x.columns) != expected_x:
        raise ValueError(f"full-panel X schema drifted: {x.columns.tolist()}")
    for frame in (y, x):
        frame["ds"] = pd.to_datetime(frame["ds"])
        frame.sort_values(["unique_id", "ds"], inplace=True, ignore_index=True)
    n_series = s["unique_id"].nunique()
    if y["unique_id"].nunique() != n_series or x["unique_id"].nunique() != n_series:
        raise ValueError("Y/X/S disagree on the series set")
    per_series = y.groupby("unique_id")["ds"].agg(["min", "max", "count"])
    if not (per_series["max"] == y["ds"].max()).all():
        raise ValueError("every series must run to the panel end date")
    if bool((per_series["count"] != (per_series["max"] - per_series["min"]).dt.days + 1).any()):
        raise ValueError("series must be contiguous (no mid-series holes)")
    logger.info(
        "m5 full panel: %d series, %d days (%s..%s), %d rows, first-sale span %s..%s",
        n_series,
        y["ds"].nunique(),
        y["ds"].min().date(),
        y["ds"].max().date(),
        len(y),
        per_series["min"].min().date(),
        per_series["min"].max().date(),
    )
    return y, x, s


def apply_series_cap(
    y: pd.DataFrame, x: pd.DataFrame, s: pd.DataFrame, cap: int
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """The deterministic ladder fallback: keep the top-``cap // 10`` items by
    total panel units (ties → item_id) across all 10 stores.

    Deterministic and volume-anchored — every kept item contributes all its
    store series, so the hierarchy structure stays complete (no orphan
    store/category nodes). The actual kept count is logged and recorded (a
    partially-listed item would land below the nominal cap).
    """
    per_store = cap // 10
    units = y.groupby("unique_id")["y"].sum()
    items = s.drop_duplicates("unique_id")[["unique_id", "item_id"]].set_index("unique_id")
    item_units = units.groupby(items["item_id"]).sum()
    keep_items = set(
        item_units.sort_index().sort_values(ascending=False, kind="stable").index[:per_store]
    )
    keep_ids = sorted(sid for sid in units.index if items.loc[sid, "item_id"] in keep_items)
    keep = set(keep_ids)
    logger.info(
        "m5 full ladder: keeping %d items -> %d series (cap %d)",
        len(keep_items),
        len(keep_ids),
        cap,
    )
    return (
        y[y["unique_id"].isin(keep)].copy(),
        x[x["unique_id"].isin(keep)].copy(),
        s[s["unique_id"].isin(keep)].copy(),
    )


# ---------------------------------------------------------------------------
# Hierarchy: aggregation, denominators, revenue weights (pure, hand-testable)
# ---------------------------------------------------------------------------


def build_aggregation(s_meta: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Bottom-up aggregation operators for all 12 levels.

    ``s_meta`` is the S frame (one row per bottom series). For each level:
    ``node_ids`` (sorted "_"-joined static values; ``["total"]`` for the
    root) and ``matrix`` — a CSR (n_nodes, n_bottom) 0/1 matrix whose row j
    sums the bottom series of node j. Node sets derive from the data, never
    from hardcoded counts. Pure and deterministic; hand-verified on a tiny
    3-item x 2-store fixture in the tests.
    """
    from scipy import sparse  # type: ignore[import-untyped]

    s_sorted = s_meta.drop_duplicates("unique_id").sort_values("unique_id", ignore_index=True)
    bottom_ids = s_sorted["unique_id"].tolist()
    out: dict[str, dict[str, Any]] = {}
    for name, cols in M5_LEVELS:
        if not cols:
            node_ids = ["total"]
            rows = np.zeros(len(bottom_ids), dtype=np.int32)
            cols_idx = np.arange(len(bottom_ids), dtype=np.int32)
        else:
            keys = s_sorted[list(cols)].astype(str).agg("_".join, axis=1).to_numpy()
            node_ids = sorted(set(keys.tolist()))
            node_pos = {k: i for i, k in enumerate(node_ids)}
            rows = np.array([node_pos[k] for k in keys], dtype=np.int32)
            cols_idx = np.arange(len(bottom_ids), dtype=np.int32)
        mat = sparse.csr_matrix(
            (np.ones(len(bottom_ids), dtype=np.float32), (rows, cols_idx)),
            shape=(len(node_ids), len(bottom_ids)),
        )
        out[name] = {"node_ids": node_ids, "matrix": mat}
    return out


def aggregation_stack(
    agg: dict[str, dict[str, Any]],
) -> tuple[np.ndarray, list[str], list[str], dict[str, slice]]:
    """The 42,840-node (on the real panel) block-stacked aggregation.

    Returns ``(a_all, node_ids, levels, level_slices)``: CSR (n_nodes_all,
    n_bottom) with one block per level in :data:`M5_LEVELS` order, the flat
    node id list, and the slice of each level's block. Bottom-up aggregation
    of ANY bottom-aligned matrix (actuals, forecasts, revenue) is ``a_all @ x``.
    """
    from scipy import sparse

    mats = [agg[name]["matrix"] for name, _ in M5_LEVELS]
    node_ids: list[str] = []
    slices: dict[str, slice] = {}
    start = 0
    for (name, _), block in zip(M5_LEVELS, mats, strict=True):
        n = block.shape[0]
        slices[name] = slice(start, start + n)
        node_ids.extend(agg[name]["node_ids"])
        start += n
    return sparse.vstack(mats, format="csr"), node_ids, [n for n, _ in M5_LEVELS], slices


def wide_panel(
    y: pd.DataFrame, series_ids: list[str], dates: np.ndarray, value_col: str = "y"
) -> np.ndarray:
    """(n_series, n_dates) float32 calendar grid of ``value_col``; 0 before a
    series' first sale.

    The panel is contiguous only FROM each series' first sale (the loader
    enforces no mid-series holes), so the reindexed grid's remaining NaNs are
    exactly the pre-introduction days — filled with 0, the official M5
    convention (the raw CSVs are full-length): every aggregation node spans
    the full calendar, and the first-difference denominators match the
    official full-length series.
    """
    grid = y.pivot(index="unique_id", columns="ds", values=value_col).reindex(
        index=series_ids, columns=pd.DatetimeIndex(dates)
    )
    if grid.isna().any().any():
        grid = grid.fillna(0.0)
    arr: np.ndarray = grid.to_numpy(dtype=np.float32)
    return arr


def first_diff_scale(train_nodes: np.ndarray) -> np.ndarray:
    """Official M5 denominator: mean squared first difference of the TRAIN
    window, per node (NaN for windows shorter than 2 days)."""
    if train_nodes.shape[1] < 2:
        return np.full(train_nodes.shape[0], np.nan)
    d = np.diff(train_nodes, axis=1)
    return np.mean(d * d, axis=1)


def revenue_weights(
    y_wide: np.ndarray, price_wide: np.ndarray, window: slice, a_all: Any
) -> np.ndarray:
    """Official-scheme node weights: revenue over the 28-day window preceding
    the scored block (train-side — leakage-free), aggregated bottom-up,
    normalized across ALL nodes (so each level carries equal total weight).
    """
    rev_bottom = (y_wide[:, window] * price_wide[:, window]).sum(axis=1)
    rev_nodes = np.asarray(a_all @ rev_bottom).ravel()
    total = float(rev_nodes.sum())
    if total <= 0:
        raise ValueError("revenue weights: the window's total revenue is 0")
    return rev_nodes / total


def wrmsse_nodes(
    err_nodes: np.ndarray, scale: np.ndarray, weights: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Per-node RMSSE and its weight, zero/NaN-denominator nodes excluded.

    Returns ``(rmsse, w)`` where invalid nodes get NaN/0 — the official score
    sums ``w * rmsse`` over valid nodes only (weights renormalized over the
    valid set by :func:`official_wrmsse`).
    """
    num = np.mean(err_nodes * err_nodes, axis=1)
    valid = np.isfinite(scale) & (scale > 0)
    rmsse = np.full(err_nodes.shape[0], np.nan)
    rmsse[valid] = np.sqrt(num[valid] / scale[valid])
    w = np.where(valid, weights, 0.0)
    return rmsse, w


def official_wrmsse(
    pred_bottom: np.ndarray,
    actual_nodes: np.ndarray,
    scale: np.ndarray,
    weights: np.ndarray,
    a_all: Any,
) -> tuple[float, int]:
    """The official-style hierarchical WRMSSE of one (n_bottom, h) forecast.

    ``actual_nodes``/``scale`` are precomputed per origin (hierarchy-wide);
    the forecast aggregates bottom-up here. Returns (score, n_excluded_nodes).
    """
    pred_nodes = np.asarray(a_all @ pred_bottom)
    rmsse, w = wrmsse_nodes(pred_nodes - actual_nodes, scale, weights)
    total_w = float(w.sum())
    if total_w <= 0:
        return float("nan"), int((~(np.isfinite(scale) & (scale > 0))).sum())
    return float(np.sum(w * np.where(np.isnan(rmsse), 0.0, rmsse)) / total_w), int(
        (~(np.isfinite(scale) & (scale > 0))).sum()
    )


def per_level_wrmsse(
    pred_bottom: np.ndarray,
    actual_nodes: np.ndarray,
    scale: np.ndarray,
    weights: np.ndarray,
    a_all: Any,
    level_slices: dict[str, slice],
) -> dict[str, float]:
    """Official WRMSSE restricted to each level (weights renormalized within
    the level) — the per-level breakdown of the report."""
    pred_nodes = np.asarray(a_all @ pred_bottom)
    rmsse, w = wrmsse_nodes(pred_nodes - actual_nodes, scale, weights)
    out: dict[str, float] = {}
    for name, sl in level_slices.items():
        wl = w[sl]
        tot = float(wl.sum())
        if tot <= 0:
            out[name] = float("nan")
            continue
        out[name] = float(np.sum(wl * np.where(np.isnan(rmsse[sl]), 0.0, rmsse[sl])) / tot)
    return out


# ---------------------------------------------------------------------------
# Origin plan
# ---------------------------------------------------------------------------


def m5_full_origins(
    n_dates: int, n_origins: int, horizon: int, min_train: int, spacing_days: int
) -> list[int]:
    """End-anchored weekly origin plan: the LAST origin is ``n_dates - horizon
    - 1`` exactly (the scored-once window is precisely the last ``horizon``
    days of the panel, whatever they are), earlier origins step back at
    ``spacing_days``. Origin o trains on days 0..o (needs ``o + 1 >=
    min_train``). Pure; unit-tested."""
    last = n_dates - horizon - 1
    first = last - spacing_days * (n_origins - 1)
    if last < min_train - 1:
        raise ValueError(
            f"panel too short: {n_dates} dates (min_train={min_train}, horizon={horizon})"
        )
    if first < min_train - 1:
        raise ValueError(
            f"not enough history for {n_origins} origins spaced {spacing_days}d "
            f"with min_train={min_train}: first origin would be day {first}"
        )
    return list(range(first, last + 1, spacing_days))
