"""Candidate model builders and per-origin forecasters for the M5 subset track."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.logging import get_logger

from demand_forecasting.m5_data import split_exogenous
from demand_forecasting.m5_track_constants import (
    HORIZON,
    LGBM_KWARGS,
    LGBM_L2_ES_CAP,
    LGBM_L2_ES_DAYS,
    LGBM_L2_ES_ROUNDS,
    LGBM_PARAM_KEYS,
    LGBM_TWEEDIE_POWER,
    NAIVE,
    TSB_ALPHA_D,
    TSB_ALPHA_P,
)

logger = get_logger("demand_forecasting.m5_track")


def _weekofyear(dates: pd.Series) -> np.ndarray:
    """ISO week as an int32 array — pandas 2 removed .dt.weekofyear, so the
    mlforecast date_features entry is this callable (deterministic)."""
    out: np.ndarray = dates.isocalendar().week.to_numpy().astype("int32")
    return out


def statsforecast_candidates() -> list[Any]:
    """The per-series statistical/automatic candidate models (statsforecast).

    Every model carries an explicit ``alias`` so the forecast frame columns
    are the protocol's snake_case candidate names in every call path.
    """
    from statsforecast.models import ADIDA, TSB, AutoCES, AutoETS, SeasonalNaive, WindowAverage

    return [
        SeasonalNaive(season_length=7, alias="seasonal_naive"),
        WindowAverage(window_size=28, alias="window_avg_28"),
        ADIDA(alias="adida"),
        TSB(alpha_d=TSB_ALPHA_D, alpha_p=TSB_ALPHA_P, alias="tsb"),
        AutoETS(season_length=7, alias="auto_ets"),
        AutoCES(season_length=7, alias="auto_ces"),
    ]


def _sf_fit_predict(
    train: pd.DataFrame, series_ids: list[str], horizon: int
) -> dict[str, np.ndarray]:
    """Batch statsforecast fit_predict re-indexed to (n_series, h)."""
    from statsforecast import StatsForecast

    aliases = ["seasonal_naive", "window_avg_28", "adida", "tsb", "auto_ets", "auto_ces"]
    sf = StatsForecast(models=statsforecast_candidates(), freq="D", n_jobs=1)
    fc: Any = sf.fit_predict(h=horizon, df=train, id_col="unique_id", time_col="ds", target_col="y")
    idx = {sid: i for i, sid in enumerate(series_ids)}
    order = fc["unique_id"].map(idx).to_numpy()
    n_series = len(series_ids)
    if len(fc) != n_series * horizon or not np.array_equal(
        np.sort(order), np.repeat(np.arange(n_series), horizon)
    ):
        raise ValueError("statsforecast did not return exactly the (series x horizon) grid")
    # fc rows are one contiguous h-block per series (statsforecast groups by
    # series); block j belongs to target row order[j * horizon]
    block_target = order.reshape(-1, horizon)[:, 0]
    if set(block_target.tolist()) != set(range(n_series)):
        raise ValueError("statsforecast did not return exactly the (series x horizon) grid")
    out: dict[str, np.ndarray] = {}
    for alias in aliases:
        col: np.ndarray = fc[alias].to_numpy(dtype=float)
        mat = col.reshape(-1, horizon)  # block j -> series_ids[block_target[j]]
        if np.isnan(mat).any():
            raise ValueError(f"candidate {alias} produced NaNs at this origin")
        out[alias] = mat[np.argsort(block_target, kind="stable")]
    return out


def _statistical_forecasts(
    train: pd.DataFrame, series_ids: list[str], horizon: int
) -> dict[str, np.ndarray]:
    """Per-series candidate forecasts at one origin: {name -> (n_series, h)}.

    First the batch statsforecast pass (C-fast). Automatic model selection
    (auto_ets/auto_ces) can fail on degenerate series ("no model able to be
    fitted"); a batch failure then isolates per series: the failing
    (series, candidate) cell falls back to that series' seasonal_naive — a
    documented, deterministic degradation (fixed loop order, no RNG), and the
    seasonal_naive floor itself must always fit.
    """
    try:
        return _sf_fit_predict(train, series_ids, horizon)
    except Exception as exc:
        logger.warning("batch statsforecast failed (%s); per-series fallback", exc)
    from statsforecast import StatsForecast

    aliases = ["seasonal_naive", "window_avg_28", "adida", "tsb", "auto_ets", "auto_ces"]
    n_series = len(series_ids)
    out: dict[str, np.ndarray] = {a: np.zeros((n_series, horizon)) for a in aliases}
    models = statsforecast_candidates()
    for i, sid in enumerate(series_ids):
        s_train = train[train["unique_id"] == sid]
        # the floor is fit first: it is also the fallback for failing cells
        for alias, model in zip(aliases, models, strict=True):
            try:
                sf = StatsForecast(models=[model], freq="D", n_jobs=1)
                fc: Any = sf.fit_predict(
                    h=horizon, df=s_train, id_col="unique_id", time_col="ds", target_col="y"
                )
                row: np.ndarray = fc[alias].to_numpy(dtype=float)
                out[alias][i] = row
            except Exception as exc:
                if alias == NAIVE:
                    raise ValueError(f"seasonal_naive must always fit ({sid}): {exc}") from exc
                logger.warning("candidate %s failed on %s; naive fallback", alias, sid)
                out[alias][i] = out[NAIVE][i]
    return out


def load_m5_lgbm_params(params_path: Path | str = "params.yaml") -> dict[str, Any]:
    """The ``m5_lgbm`` block of params.yaml (defaults when absent/incomplete).

    ``cli tune-m5`` writes the tuned block; ``evaluate-m5`` reads it here.
    Missing keys fall back to :data:`LGBM_KWARGS`, so a params.yaml without
    the block reproduces the wave-24 fixed config. Unknown keys are ignored.
    """
    import yaml  # type: ignore[import-untyped]

    params = dict(LGBM_KWARGS)
    path = Path(params_path)
    if path.exists():
        data = yaml.safe_load(path.read_text()) or {}
        block = data.get("m5_lgbm") or {}
        for key in LGBM_PARAM_KEYS:
            if key in block:
                params[key] = block[key]
    return params


def _mlforecast_for(model: Any) -> Any:
    """The mlforecast recursive wrapper for the global-ML candidates (wave-25
    set; wave 27 extended per M5-practice research).

    Lags 1/7/14/21/28; lag transforms: at lag 1 rolling means 7/28/56/84
    (56/84 are the wave-27 additions — the strong public M5 solutions carry
    multi-month price/demand levels, and 56/84-day means capture them),
    rolling stds 7/28, and an expanding mean; at lag 7 rolling means 7/28 and
    a rolling std 7 (the lag-7 RollingMean(28) is the "previous-week view"
    the M5 weekly-forecast practice highlights). Calendar
    dayofweek/day-of-month/month/ISO-week. The exog price/SNAP/event columns
    (incl. any_snap, snap_weekend, event distances, price momentum/relative/
    missing) ride on the train / X_df frames; the panel-level statics
    (item age, history mean/max, dept/cat pooled means) are attached per
    origin by :func:`_attach_panel_features`. Shared by the track and the
    tuner so both fit the exact same feature space.
    """
    from mlforecast import MLForecast
    from mlforecast.lag_transforms import ExpandingMean, RollingMean, RollingStd

    return MLForecast(
        models=[model],
        freq="D",
        lags=[1, 7, 14, 21, 28],
        lag_transforms={
            1: [
                RollingMean(7),
                RollingMean(28, min_samples=1),
                RollingMean(56, min_samples=1),
                RollingMean(84, min_samples=1),
                RollingStd(7, min_samples=2),
                RollingStd(28, min_samples=2),
                ExpandingMean(),
            ],
            7: [RollingMean(7), RollingMean(28, min_samples=1), RollingStd(7, min_samples=2)],
        },
        date_features=["dayofweek", "day", "month", _weekofyear],
    )


#: Panel-level statics attached per origin (wave 27) — constant per series
#: within an origin, carried identically into the future window. All are
#: computed from the training window ONLY (``ds <= origin``), so the future
#: values are leakage-free by construction.
PANEL_STATIC_FEATURES = (
    "item_age_days",  # days since the series' first observed sale
    "hist_mean",  # mean daily demand over the training window
    "hist_max",  # max daily demand over the training window
    "dept_mean",  # pooled: mean of hist_mean over the series' department
    "cat_mean",  # pooled: mean of hist_mean over the series' category
)


def _attach_panel_features(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    series_meta: pd.DataFrame,
) -> None:
    """Attach the per-origin panel statics to the (history, future) exog frames.

    ``series_meta`` carries ``unique_id, dept_id, cat_id`` (one row per
    series). ``item_age_days`` / ``hist_mean`` / ``hist_max`` are per-series
    aggregates of the training window; ``dept_mean`` / ``cat_mean`` are
    cross-series pooled levels (mean of ``hist_mean`` within the department /
    category) — the leakage-safe version of the target-encoded aggregates
    the strong public M5 solutions use: the encoding pool is the origin's
    training window, never the scored window. The same constant is written
    on the history and the future rows (the values are known at the origin),
    in place on both frames.
    """
    origin = train["ds"].max()
    stats = train.groupby("unique_id")["y"].agg(["mean", "max", "count"])
    first_sale = train.groupby("unique_id")["ds"].min()
    stats["item_age_days"] = (origin - first_sale).dt.days.astype(float)
    stats = stats.rename(columns={"mean": "hist_mean", "max": "hist_max"})[
        ["hist_mean", "hist_max", "item_age_days"]
    ]
    meta = series_meta.drop_duplicates("unique_id").set_index("unique_id")
    for level, col in (("dept_mean", "dept_id"), ("cat_mean", "cat_id")):
        pooled = stats["hist_mean"].groupby(meta[col], observed=True).transform("mean")
        stats[level] = pooled
    cols = list(PANEL_STATIC_FEATURES)
    for frame in (hist_exog, future_exog):
        uids = frame["unique_id"]
        if not uids.isin(stats.index).all():
            raise ValueError("panel statics: series missing from the training window")
        # .loc preserves the frame's row order (duplicated labels repeat)
        frame[cols] = stats.loc[uids, cols].to_numpy()


def _lgbm_forecast(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    n_estimators: int | None = None,
    series_ids: list[str] | None = None,
    lgbm_params: dict[str, Any] | None = None,
    weight_col: str | None = None,
) -> np.ndarray:
    """Global LightGBM point forecast at one origin: (n_series, h).

    mlforecast recursive strategy: lags 1/7/14/21/28, rolling means 7/28/56/84
    and stds 7/28 (lag 1), rolling mean 7/28 and std 7 (lag 7), expanding
    mean, calendar dayofweek/day/month/ISO-week, exog price/SNAP/event codes
    + any_snap + snap_weekend + event distances + price momentum/relative/
    missing + panel statics (attached by :func:`_attach_panel_features`
    before this call; history joined on the training frame, future values
    from the calendar / forward-filled price). Determinism: fixed seed,
    n_jobs=1, force_row_wise (the repo's byte-identity contract for
    LightGBM).

    ``lgbm_params`` overrides the booster config (the tune-m5 path passes
    per-trial params; the track passes the params.yaml ``m5_lgbm`` block);
    ``None`` uses :data:`LGBM_KWARGS`. ``n_estimators`` (the early-stopping /
    smoke-test override) wins over either.

    mlforecast returns rows sorted by ``unique_id`` (alphabetical) — NOT in
    the caller's series order; pass ``series_ids`` to get the result
    re-indexed to it (the demo-payload refit bug was exactly this mismatch).
    ``weight_col`` (an existing column of ``train``) is passed to mlforecast
    as fit-time ``sample_weight`` — the peak-weighted arms use it; ``None``
    is the classic unweighted fit.
    """
    from lightgbm import LGBMRegressor

    kwargs = dict(lgbm_params or LGBM_KWARGS)
    if n_estimators is not None:
        kwargs["n_estimators"] = n_estimators
    model = LGBMRegressor(
        random_state=seed,
        verbosity=-1,
        n_jobs=1,
        force_row_wise=True,
        **kwargs,
    )
    return _boost_forecast(
        model, train, hist_exog, future_exog, series_ids, name="lgbm", weight_col=weight_col
    )


#: XGB candidate (wave 27) — a second global booster with a different bias
#: profile, added to the ensemble pool. Modest a-priori config (NOT tuned —
#: the selection-origins study is the lgbm tuner's; xgb enters the pool only
#: if it earns its place on selection WAPE, which it did: 0.4694 vs lgbm
#: 0.4718 on the wave-27 feature space). Deterministic: hist tree method,
#: n_jobs=1, fixed seed.
XGB_KWARGS: dict[str, Any] = {
    "n_estimators": 400,
    "learning_rate": 0.05,
    "max_depth": 7,
    "min_child_weight": 10.0,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
}


def _xgb_forecast(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    series_ids: list[str] | None = None,
) -> np.ndarray:
    """Global XGBoost point forecast at one origin: (n_series, h).

    Identical feature space and mlforecast recursive strategy as
    :func:`_lgbm_forecast` (shared :func:`_mlforecast_for` wrapper), a
    different booster family for ensemble diversity. Determinism: hist
    tree method, n_jobs=1, fixed seed.
    """
    from xgboost import XGBRegressor

    model = XGBRegressor(
        tree_method="hist",
        random_state=seed,
        n_jobs=1,
        verbosity=0,
        **XGB_KWARGS,
    )
    return _boost_forecast(model, train, hist_exog, future_exog, series_ids, name="xgb")


def _early_stop_l2_n_estimators(
    prep: pd.DataFrame,
    cutoff: pd.Timestamp,
    params: dict[str, Any],
    seed: int,
) -> int:
    """The pure-L2 arm's tree count: one deterministic L2 early-stopping pass.

    Mirrors :func:`demand_forecasting.m5_tune._early_stop_fit` on the tuner's
    nested split — the fit rows end at ``cutoff`` (``LGBM_L2_ES_DAYS`` before
    the last SELECTION origin), the eval block is the trailing window of the
    same training history (teacher-forced features, all SELECTION data —
    leakage-free) — but the early-stopping metric is ``l2``, not the tuner's
    ``l1``: the committed ``m5_lgbm`` tree count was chosen by an L1 rule, and
    the wave-28 comparison isolates exactly that choice. Returns
    ``best_iteration_`` (>= 1; the cap when stopping never triggers).
    Determinism: n_jobs=1 + force_row_wise + fixed seed, no RNG in the path.
    """
    import lightgbm as lgb
    from lightgbm import LGBMRegressor

    fit_params = {k: v for k, v in params.items() if k != "n_estimators"}
    model = LGBMRegressor(
        random_state=seed,
        verbosity=-1,
        n_jobs=1,
        force_row_wise=True,
        objective="regression",
        n_estimators=LGBM_L2_ES_CAP,
        **fit_params,
    )
    feature_cols = [c for c in prep.columns if c not in ("unique_id", "ds", "y")]
    fit_mask = prep["ds"] <= cutoff
    es_mask = ~fit_mask
    if fit_mask.sum() == 0 or es_mask.sum() == 0:
        raise ValueError("nested early-stopping split is empty")
    model.fit(
        prep.loc[fit_mask, feature_cols],
        prep.loc[fit_mask, "y"],
        eval_set=[(prep.loc[es_mask, feature_cols], prep.loc[es_mask, "y"])],
        eval_metric="l2",
        callbacks=[lgb.early_stopping(LGBM_L2_ES_ROUNDS, verbose=False)],
    )
    best = getattr(model, "best_iteration_", None) or LGBM_L2_ES_CAP
    return int(max(best, 1))


def _lgbm_l2_arm_params(
    y_all: pd.DataFrame,
    x_enc: pd.DataFrame,
    s_all: pd.DataFrame,
    series_ids: list[str],
    dates: np.ndarray,
    selection: list[int],
    lgbm_params: dict[str, Any],
    seed: int,
    n_estimators: int | None,
) -> dict[str, Any]:
    """The pure-L2 arm's config: committed ``m5_lgbm`` params + the explicit
    ``regression`` objective + the L2-early-stopped tree count (wave 28).

    The tree count comes from one deterministic L2 early-stopping pass on
    the tuner's nested selection-only split (the fit rows end at ``cutoff``
    before the last SELECTION origin — selection data only, leakage-free).
    In smoke runs the ``n_estimators`` override wins for BOTH arms, so
    ``lgbm_l2`` then coincides with ``lgbm`` by construction (documented).
    """
    if n_estimators is not None:
        return {**lgbm_params, "objective": "regression"}
    last_sel_date = pd.Timestamp(dates[selection[-1]])
    cutoff = last_sel_date - pd.to_timedelta(LGBM_L2_ES_DAYS - 1, unit="D")
    train_last = y_all[y_all["ds"] <= last_sel_date]
    hist_last, _ = split_exogenous(x_enc, series_ids, last_sel_date, HORIZON)
    _attach_panel_features(train_last, hist_last, hist_last, s_all)  # idempotent
    train_m_last = train_last.merge(hist_last, on=["unique_id", "ds"], how="left", validate="1:1")
    from lightgbm import LGBMRegressor

    prep = _mlforecast_for(
        LGBMRegressor(
            random_state=seed,
            verbosity=-1,
            n_jobs=1,
            force_row_wise=True,
            n_estimators=10,
        )
    ).preprocess(
        train_m_last,
        id_col="unique_id",
        time_col="ds",
        target_col="y",
        static_features=[],
    )
    n_l2 = _early_stop_l2_n_estimators(prep, cutoff, lgbm_params, seed)
    return {**lgbm_params, "n_estimators": n_l2, "objective": "regression"}


def _lgbm_l2_forecast(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    n_estimators: int | None = None,
    series_ids: list[str] | None = None,
    lgbm_params: dict[str, Any] | None = None,
) -> np.ndarray:
    """Global LightGBM L2 forecast at one origin: (n_series, h) — wave 28.

    The pure-L2 arm: :func:`_lgbm_forecast`'s mlforecast pipeline and feature
    space with the objective pinned to ``regression`` (squared error) and the
    tree count from :func:`_early_stop_l2_n_estimators` (selection data only).
    Verification finding (wave 28): ``LGBMRegressor``'s DEFAULT objective is
    already squared error — verified bitwise on this LightGBM build — so a
    literal same-params copy of ``lgbm`` would be a duplicate and measure
    nothing; the track's L1 character lived in the ``eval_metric="l1"``
    early stopping and the WAPE selection layers. Holding every other
    committed ``m5_lgbm`` param fixed isolates the stopping-metric variable.
    Determinism: n_jobs=1 + fixed seed + force_row_wise.

    ``n_estimators`` (the smoke-test override) wins over the params block,
    exactly like :func:`_lgbm_forecast` — in smoke runs the L2 arm then
    coincides with ``lgbm`` by construction (documented, asserted nowhere).
    """
    params = {**(lgbm_params or LGBM_KWARGS), "objective": "regression"}
    if n_estimators is not None:
        params["n_estimators"] = n_estimators
    return _lgbm_forecast(
        train, hist_exog, future_exog, seed, series_ids=series_ids, lgbm_params=params
    )


def _lgbm_tweedie_forecast(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    n_estimators: int | None = None,
    series_ids: list[str] | None = None,
    lgbm_params: dict[str, Any] | None = None,
) -> np.ndarray:
    """Global LightGBM tweedie forecast at one origin: (n_series, h) — wave 29.

    :func:`_lgbm_forecast`'s mlforecast pipeline and feature space with the
    objective pinned to ``tweedie`` at :data:`LGBM_TWEEDIE_POWER` (1.1 —
    the compound-Poisson regime of the panel's zero-inflated counts); every
    other booster param is held at the committed ``m5_lgbm`` values (no
    re-tuning). The tweedie objective models the conditional mean directly
    (like L2) while tolerating the zero mass — a distributional-arm counterpoint
    to the L1/L2 pair. Determinism: n_jobs=1 + fixed seed + force_row_wise.

    ``n_estimators`` (the smoke-test override) wins over the params block,
    exactly like :func:`_lgbm_forecast`.
    """
    params = {
        **(lgbm_params or LGBM_KWARGS),
        "objective": "tweedie",
        "tweedie_variance_power": LGBM_TWEEDIE_POWER,
    }
    if n_estimators is not None:
        params["n_estimators"] = n_estimators
    return _lgbm_forecast(
        train, hist_exog, future_exog, seed, series_ids=series_ids, lgbm_params=params
    )


def _group_map(
    series_ids: list[str], meta: pd.DataFrame, levels: tuple[str, ...]
) -> dict[str, list[str]]:
    """Group series ids by ``levels`` (e.g. store_id or (store_id, cat_id)).

    Keys are the "_"-joined level values, sorted; each group's member list
    follows ``series_ids`` order (the caller passes the sorted panel order),
    so iteration and concatenation are deterministic. Used by the wave-29
    pooled-global candidates.
    """
    groups: dict[str, list[str]] = {}
    for sid in series_ids:
        key = "_".join(str(meta[level].loc[sid]) for level in levels)
        groups.setdefault(key, []).append(sid)
    return {k: groups[k] for k in sorted(groups)}


def _lgbm_pool_forecast(
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    seed: int,
    *,
    series_ids: list[str],
    groups: dict[str, list[str]],
    lgbm_params: dict[str, Any] | None = None,
    name: str,
    weight_col: str | None = None,
) -> np.ndarray:
    """Pooled-global LightGBM forecast: one fit per sorted group — wave 29.

    Each group (a store for ``lgbm_pool_store``, a (store, category) cell for
    ``lgbm_pool_storecat``) gets its own LightGBM fit on that group's rows via
    the SAME mlforecast feature pipeline and booster config as the global
    ``lgbm`` (panel statics included — they are attached on the full frames
    before this call, so every group model sees the identical feature space);
    the per-group (n_group_series, h) forecasts are then scattered back into
    the caller's ``series_ids`` row order. Determinism: groups iterate in
    sorted-key order, every fit is n_jobs=1 + fixed seed + force_row_wise, and
    the group members follow the sorted panel order — no set-order dependence.
    ``weight_col`` names a column of ``train`` every group fit receives as
    fit-time ``sample_weight`` (the wave-33 peak-weighted arm); ``None`` is
    the classic unweighted fit.
    """
    out = np.empty((len(series_ids), HORIZON), dtype=float)
    pos = {sid: i for i, sid in enumerate(series_ids)}
    for gkey in sorted(groups):
        members = sorted(groups[gkey])
        train_g = train[train["unique_id"].isin(members)]
        hist_g = hist_exog[hist_exog["unique_id"].isin(members)]
        fut_g = future_exog[future_exog["unique_id"].isin(members)]
        mat = _lgbm_forecast(
            train_g,
            hist_g,
            fut_g,
            seed,
            series_ids=members,
            lgbm_params=lgbm_params,
            weight_col=weight_col,
        )
        for j, sid in enumerate(members):
            out[pos[sid]] = mat[j]
    if not np.isfinite(out).all():
        raise ValueError(f"{name} forecast contains non-finite values")
    return out


def _boost_forecast(
    model: Any,
    train: pd.DataFrame,
    hist_exog: pd.DataFrame,
    future_exog: pd.DataFrame,
    series_ids: list[str] | None,
    *,
    name: str,
    weight_col: str | None = None,
) -> np.ndarray:
    """Shared mlforecast recursive fit/predict for the global boosters.

    ``name`` is only for error messages. See :func:`_lgbm_forecast` for the
    series-order contract (mlforecast returns alphabetical unique_id order;
    ``series_ids`` re-indexes to the caller's order). ``weight_col`` names an
    existing column of ``train`` that mlforecast passes as ``sample_weight``
    at fit time only (excluded from features — the wave-33 peak-weighted
    arm); ``None`` reproduces the unweighted path exactly.
    """
    train_m = train.merge(hist_exog, on=["unique_id", "ds"], how="left", validate="1:1")
    if train_m.drop(columns=["unique_id", "ds", "y"]).isna().any().any():
        raise ValueError(f"exogenous merge produced NaNs in the {name} training frame")
    fc = _mlforecast_for(model)
    fc.fit(
        train_m,
        id_col="unique_id",
        time_col="ds",
        target_col="y",
        static_features=[],
        weight_col=weight_col,
    )
    pred: Any = fc.predict(HORIZON, X_df=future_exog)
    col_name = pred.columns[-1]
    alpha_ids = sorted(train_m["unique_id"].unique().tolist())
    n_series = len(alpha_ids)
    if len(pred) != n_series * HORIZON:
        raise ValueError("mlforecast did not return the (series x horizon) grid")
    # rows come back one h-block per series, sorted by (unique_id, ds)
    col: np.ndarray = pred.sort_values(["unique_id", "ds"])[col_name].to_numpy(dtype=float)
    mat = col.reshape(n_series, HORIZON)  # alphabetical unique_id order
    if series_ids is not None:
        if set(series_ids) != set(alpha_ids) or len(series_ids) != n_series:
            raise ValueError("series_ids does not match the training frame's series set")
        alpha_pos = {sid: i for i, sid in enumerate(alpha_ids)}
        mat = mat[[alpha_pos[sid] for sid in series_ids]]
    if not np.isfinite(mat).all():
        raise ValueError(f"{name} forecast contains non-finite values (NaN/inf)")
    clipped: np.ndarray = np.clip(mat, 0.0, None)
    return clipped
