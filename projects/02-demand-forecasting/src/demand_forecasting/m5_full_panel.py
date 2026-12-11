"""Shared panel context and per-origin candidate forecasts for M5 full."""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.m5_data import encode_events, split_exogenous
from demand_forecasting.m5_full_constants import (
    MIN_SERIES_HISTORY_DAYS,
    PEAK_CANDIDATE,
    PEAK_WEIGHT_COL,
    PEAK_WEIGHTS,
)
from demand_forecasting.m5_full_hierarchy import (
    aggregation_stack,
    apply_series_cap,
    build_aggregation,
    load_m5_full,
    wide_panel,
)
from demand_forecasting.m5_full_models import (
    _auto_ets_forecast,
    _direct_prep,
    _lgbm_pool_direct_forecast,
    _peak_train_weights,
    _seasonal_naive_forecast,
)
from demand_forecasting.m5_track import (
    HORIZON,
    NAIVE,
    _attach_panel_features,
    _group_map,
    _lgbm_forecast,
    _lgbm_pool_forecast,
    _lgbm_tweedie_forecast,
    load_m5_lgbm_params,
)

logger = get_logger(__name__)


def _m5_full_mod() -> Any:
    import demand_forecasting.m5_full as _m5_full

    return _m5_full


def _package_versions() -> dict[str, str]:
    from importlib.metadata import version

    out: dict[str, str] = {}
    for pkg in ("statsforecast", "mlforecast", "lightgbm", "datasetsforecast", "numpy"):
        try:
            out[pkg] = version(pkg)
        except Exception:  # pragma: no cover - package metadata always present
            out[pkg] = "unknown"
    return out


@dataclass
class _FullPanel:
    """The static context of one m5_full evaluation: the loaded (and
    optionally ladder-capped) frames plus the hierarchy operators, wide grids,
    encoded exog, pooled-group maps and booster params every origin fit
    needs. Built once by :func:`_prepare_panel` and shared by the full track
    and the wave-32 catalog run so both fit candidates on the IDENTICAL panel
    context."""

    y_all: pd.DataFrame
    x_all: pd.DataFrame
    s_all: pd.DataFrame
    series_ids: list[str]
    n_series: int
    dates: np.ndarray
    n_dates: int
    agg: dict[str, dict[str, Any]]
    a_all: Any
    node_ids: list[str]
    level_names: list[str]
    level_slices: dict[str, slice]
    y_wide: np.ndarray
    x_wide: np.ndarray
    x_enc: pd.DataFrame
    s_meta: pd.DataFrame
    group_maps: dict[str, dict[str, list[str]]]
    lgbm_params: dict[str, Any]


def _prepare_panel(
    raw_dir: Path,
    *,
    series_cap: int | None,
    seed: int,
    params_path: Path | str,
    n_estimators: int | None,
) -> _FullPanel:
    """Load the pinned panel (checksum-gated, ladder cap applied) and build
    every static frame the origin fits share. Same inputs -> same context for
    the committed full track and the catalog run."""
    y_all, x_all, s_all = load_m5_full(Path(raw_dir))
    if series_cap is not None:
        y_all, x_all, s_all = apply_series_cap(y_all, x_all, s_all, series_cap)
    series_ids = sorted(y_all["unique_id"].unique().tolist())
    n_series = len(series_ids)
    dates = np.sort(y_all["ds"].unique())
    n_dates = len(dates)

    s_sorted = s_all.drop_duplicates("unique_id").sort_values("unique_id", ignore_index=True)
    if s_sorted["unique_id"].tolist() != series_ids:
        raise ValueError("S frame series set does not match Y")
    agg = build_aggregation(s_sorted)
    a_all, node_ids, level_names, level_slices = aggregation_stack(agg)
    y_wide = wide_panel(y_all, series_ids, dates)
    x_wide = wide_panel(
        x_all[["unique_id", "ds", "sell_price"]], series_ids, dates, value_col="sell_price"
    ).astype(np.float32)
    state_of = s_all.drop_duplicates("unique_id").set_index("unique_id")["state_id"]
    x_enc = encode_events(x_all, x_all["unique_id"].map(state_of))
    s_meta = s_all.drop_duplicates("unique_id").set_index("unique_id")
    lgbm_params = load_m5_lgbm_params(params_path)
    if n_estimators is not None:  # smoke-test override wins over params.yaml
        lgbm_params["n_estimators"] = n_estimators
    group_maps = {
        "lgbm_pool_store": _group_map(series_ids, s_meta, ("store_id",)),
        "lgbm_pool_storecat": _group_map(series_ids, s_meta, ("store_id", "cat_id")),
        "lgbm_pool_dept": _group_map(series_ids, s_meta, ("dept_id",)),
    }
    return _FullPanel(
        y_all=y_all,
        x_all=x_all,
        s_all=s_all,
        series_ids=series_ids,
        n_series=n_series,
        dates=dates,
        n_dates=n_dates,
        agg=agg,
        a_all=a_all,
        node_ids=node_ids,
        level_names=level_names,
        level_slices=level_slices,
        y_wide=y_wide,
        x_wide=x_wide,
        x_enc=x_enc,
        s_meta=s_meta,
        group_maps=group_maps,
        lgbm_params=lgbm_params,
    )


def _assert_min_history(y_all: pd.DataFrame, first_origin: pd.Timestamp) -> None:
    """The official-WRMSSE floor needs >= MIN_SERIES_HISTORY_DAYS of bottom
    history at the first origin — asserted loudly on drift."""
    first_origin_min_hist = first_origin - y_all.groupby("unique_id")["ds"].min().max()
    if int(first_origin_min_hist.days) < MIN_SERIES_HISTORY_DAYS:
        raise ValueError(
            f"shortest series history at the first origin is "
            f"{first_origin_min_hist.days}d < {MIN_SERIES_HISTORY_DAYS}d"
        )


def _origin_forecasts(
    panel: _FullPanel,
    o: int,
    *,
    seed: int,
    pooled_strategy: Literal["direct", "recursive"],
    n_estimators: int | None,
    n_jobs_ets: int,
    refinement: bool = False,
) -> tuple[dict[str, np.ndarray], dict[str, float]]:
    """Fit EVERY candidate at origin ``o`` and return the ((n_series, h)
    matrices keyed by candidate — seasonal_naive included) plus the
    per-candidate wall-clock seconds."""
    odate = pd.Timestamp(panel.dates[o])
    train = panel.y_all[panel.y_all["ds"] <= odate]
    train_wide_o = panel.y_wide[:, : o + 1]
    hist_exog, future_exog = split_exogenous(panel.x_enc, panel.series_ids, odate, HORIZON)
    _attach_panel_features(train, hist_exog, future_exog, panel.s_all)

    pool_direct_fn = getattr(
        _m5_full_mod(), "_lgbm_pool_direct_forecast", _lgbm_pool_direct_forecast
    )
    preds: dict[str, np.ndarray] = {NAIVE: _seasonal_naive_forecast(train_wide_o, HORIZON)}
    times: dict[str, float] = {}
    t = time.time()
    preds["auto_ets"] = _auto_ets_forecast(train, panel.series_ids, HORIZON, n_jobs_ets)
    times["auto_ets"] = time.time() - t
    t = time.time()
    preds["lgbm"] = _lgbm_forecast(
        train,
        hist_exog,
        future_exog,
        seed,
        series_ids=panel.series_ids,
        lgbm_params=panel.lgbm_params,
    )
    times["lgbm"] = time.time() - t
    t = time.time()
    preds["lgbm_tweedie"] = _lgbm_tweedie_forecast(
        train,
        hist_exog,
        future_exog,
        seed,
        series_ids=panel.series_ids,
        lgbm_params=panel.lgbm_params,
        n_estimators=n_estimators,
    )
    times["lgbm_tweedie"] = time.time() - t
    if pooled_strategy == "direct":
        t = time.time()
        prep = _direct_prep(train, hist_exog, seed)
        t_prep = time.time() - t
        for name in ("lgbm_pool_store", "lgbm_pool_storecat", "lgbm_pool_dept"):
            t = time.time()
            preds[name] = pool_direct_fn(
                prep,
                seed,
                series_ids=panel.series_ids,
                groups=panel.group_maps[name],
                lgbm_params=panel.lgbm_params,
                name=name,
                n_estimators=n_estimators,
            )
            times[name] = time.time() - t + t_prep
        if refinement:
            for w in PEAK_WEIGHTS:
                t = time.time()
                preds[f"{PEAK_CANDIDATE}@{w}"] = pool_direct_fn(
                    prep,
                    seed,
                    series_ids=panel.series_ids,
                    groups=panel.group_maps["lgbm_pool_storecat"],
                    lgbm_params=panel.lgbm_params,
                    name=f"{PEAK_CANDIDATE}@{w}",
                    n_estimators=n_estimators,
                    peak_weight=w,
                )
                times[f"{PEAK_CANDIDATE}@{w}"] = time.time() - t + t_prep
    else:
        for name in ("lgbm_pool_store", "lgbm_pool_storecat", "lgbm_pool_dept"):
            t = time.time()
            preds[name] = _lgbm_pool_forecast(
                train,
                hist_exog,
                future_exog,
                seed,
                series_ids=panel.series_ids,
                groups=panel.group_maps[name],
                lgbm_params=panel.lgbm_params,
                name=name,
            )
            times[name] = time.time() - t
        if refinement:
            train = train.copy()
            for w in PEAK_WEIGHTS:
                train[PEAK_WEIGHT_COL] = _peak_train_weights(
                    train["y"].to_numpy(dtype=float), train["unique_id"].to_numpy(), w
                )
                t = time.time()
                preds[f"{PEAK_CANDIDATE}@{w}"] = _lgbm_pool_forecast(
                    train,
                    hist_exog,
                    future_exog,
                    seed,
                    series_ids=panel.series_ids,
                    groups=panel.group_maps["lgbm_pool_storecat"],
                    lgbm_params=panel.lgbm_params,
                    name=f"{PEAK_CANDIDATE}@{w}",
                    weight_col=PEAK_WEIGHT_COL,
                )
                times[f"{PEAK_CANDIDATE}@{w}"] = time.time() - t
            train = train.drop(columns=[PEAK_WEIGHT_COL])
    for name, dt in times.items():
        logger.info("m5_full candidate %s @ %s: %.1fs", name, odate.date(), dt)
    return preds, times
