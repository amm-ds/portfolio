"""Feature engineering + selection: cyclical calendar encodings, past-only lags,
mutual-information ranking, validation permutation importance, correlated-pair
pruning — all inside a time-based split contract.

Leakage rules enforced here and restated in the feature-selection contract:

- lag features at time t read only rental counts strictly before t; validation
  and test lags legitimately read their own past (information available at
  prediction time), never the future;
- the first ``max(lag_hours)`` training rows lose their NaN lag rows;
- standardization is a fitted sklearn step (train statistics only), never a
  whole-frame transform.
"""

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from portfolio_core.plotting import add_takeaway, apply_theme
from sklearn.feature_selection import mutual_info_regression
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from tabular_ml_lifecycle.config import LifecycleConfig
from tabular_ml_lifecycle.data import (
    BINARY_COLS,
    NUMERIC_COLS,
    TARGET_COL,
    TIMESTAMP_COL,
    SplitWindows,
)

#: Everything a model may see, in one explicit list (the selection contract).
CANDIDATE_FEATURES = [
    *NUMERIC_COLS,
    "weathersit",
    "hour_sin",
    "hour_cos",
    "weekday_sin",
    "weekday_cos",
    "month_sin",
    "month_cos",
    *BINARY_COLS,
    "cnt_lag_1h",
    "cnt_lag_24h",
    "cnt_lag_168h",
]
#: Columns the StandardScaler fits (counts dominate raw — scale them, not binaries).
SCALED_NUMERIC = [*NUMERIC_COLS, "weathersit", "cnt_lag_1h", "cnt_lag_24h", "cnt_lag_168h"]
PASSTHROUGH = [c for c in CANDIDATE_FEATURES if c not in SCALED_NUMERIC]

LEAKAGE_POLICY = (
    "Lag features at time t read only rental counts strictly before t; "
    "validation and test lags read their own past, which is available at "
    "prediction time — never the future. The first max(lag_hours) training "
    "rows lose their NaN lag rows. Standardization is fitted on the training "
    "window inside the sklearn Pipeline (train statistics only). Under the "
    "committed v2 recipe, lags join on timestamp minus h (date-aware): the lag "
    "reads the count at that exact wall-clock hour and is NaN when that hour "
    "is missing from the series (the UCI series has 165 missing hours, mostly "
    "early 2011 plus a 36-hour gap on 2012-10-29/30 inside validation). "
    "NaN-lag rows are dropped from train and validation (complete-case); the "
    "frozen test window keeps every row, its NaN lag cells median-imputed from "
    "the training window. The v1 run shifted lags positionally over the "
    "observed sequence; it is preserved under metrics.json previous_runs.v1."
)


@dataclass
class FeatureSelection:
    """Selection evidence + the selected set, serialized as the feature contract."""

    candidates: list[str]
    selected: list[str]
    mi_scores: dict[str, float]
    perm_val_mae_increase: dict[str, float]
    pruned_pairs: list[dict[str, Any]]
    windows: dict[str, Any]
    corr_threshold: float
    extra: dict[str, Any] = field(default_factory=dict)

    def to_contract(self, cfg: LifecycleConfig) -> dict[str, Any]:
        """The feature-selection contract every downstream stage validates against."""
        return {
            "dataset_contract": "data/dataset_contract.json",
            "leakage_policy": LEAKAGE_POLICY,
            "split": self.windows,
            "candidates": self.candidates,
            "selected": self.selected,
            "mi_scores": self.mi_scores,
            "permutation_val_mae_increase": self.perm_val_mae_increase,
            "pruned_pairs": self.pruned_pairs,
            "corr_threshold": self.corr_threshold,
            "scaled_numeric": SCALED_NUMERIC,
            "passthrough": PASSTHROUGH,
            "seed": cfg.seed,
            **self.extra,
        }


def build_features(
    df: pd.DataFrame, lag_hours: list[int], lag_mode: str = "positional"
) -> pd.DataFrame:
    """Cyclical hour/weekday/month encodings, calendar binaries, past-only lags.

    ``lag_mode="positional"`` (v1) shifts over the observed sequence, so a lag
    can drift across missing hours. ``lag_mode="timestamp"`` (committed v2)
    joins on ``timestamp - h``: the lag reads the count at that exact
    wall-clock hour and is NaN when that hour is missing.
    """
    out = df.copy()
    for col, period in (("hour", 24), ("weekday", 7), ("month", 12)):
        angle = 2 * np.pi * out[col].astype(float) / period
        out[f"{col}_sin"] = np.sin(angle)
        out[f"{col}_cos"] = np.cos(angle)
    if lag_mode == "timestamp":
        by_ts = out.set_index(TIMESTAMP_COL)[TARGET_COL]  # unique per the DQ gate
        for lag in lag_hours:
            wanted = out[TIMESTAMP_COL] - pd.to_timedelta(lag, unit="h")
            out[f"cnt_lag_{lag}h"] = wanted.map(by_ts)  # NaN for missing hours
    else:
        for lag in lag_hours:
            # shift(k) aligns the count from k steps EARLIER with row t — past only.
            out[f"cnt_lag_{lag}h"] = out[TARGET_COL].shift(lag)
    return out


def apply_split(
    featured: pd.DataFrame, windows: SplitWindows, max_lag: int
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Cut train/val/test by time; drop only the NaN-lag head of training."""
    train = featured.iloc[windows.train].iloc[max_lag:].reset_index(drop=True)
    val = featured.iloc[windows.val].reset_index(drop=True)
    test = featured.iloc[windows.test].reset_index(drop=True)
    return train, val, test


def apply_nan_lag_policy(
    train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame, lag_hours: list[int], lag_mode: str
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """Complete-case train/validation + frozen-test median imputation (v2).

    Timestamp lags are NaN where the reference hour is missing from the
    series. Those rows leave the fitting windows (a row whose lag is genuinely
    unknown carries no honest lag value); the frozen test window keeps every
    row, its NaN lag cells median-imputed from the training window so every
    model — and any paired delta — sees identical test hours. Positional mode
    (v1) is a no-op: its only NaNs are the warm-up head ``apply_split`` cut.
    """
    counts = {"train_rows_dropped": 0, "val_rows_dropped": 0, "test_lag_cells_median_imputed": 0}
    if lag_mode != "timestamp":
        return train, val, test, counts
    lag_cols = [f"cnt_lag_{k}h" for k in lag_hours]
    counts["train_rows_dropped"] = int(train[lag_cols].isna().any(axis=1).sum())
    train = train.dropna(subset=lag_cols).reset_index(drop=True)
    counts["val_rows_dropped"] = int(val[lag_cols].isna().any(axis=1).sum())
    val = val.dropna(subset=lag_cols).reset_index(drop=True)
    medians = train[lag_cols].median()
    counts["test_lag_cells_median_imputed"] = int(test[lag_cols].isna().sum().sum())
    test = test.copy()
    test[lag_cols] = test[lag_cols].fillna(medians)
    return train, val, test, counts


def seasonal_naive_predict_mode(
    df: pd.DataFrame, train: pd.DataFrame, index: pd.Series, lag: int, lag_mode: str
) -> tuple[np.ndarray, int]:
    """Seasonal-naive floor under the run's lag semantics; returns (preds, n_imputed).

    Positional (v1): ``shift(lag)`` over the observed sequence — the committed
    v1 computation. Timestamp (v2): join on ``timestamp - lag hours``; rows
    whose reference hour is missing get the training-window median of the same
    join, mirroring the test-window imputation rule.
    """
    if lag_mode == "positional":
        cnt = pd.Series(df[TARGET_COL].to_numpy(), index=df[TIMESTAMP_COL])
        return seasonal_naive_predict(cnt, index, lag), 0
    by_ts = df.set_index(TIMESTAMP_COL)[TARGET_COL]  # unique per the DQ gate
    train_joined = (train[TIMESTAMP_COL] - pd.to_timedelta(lag, unit="h")).map(by_ts)
    median = float(train_joined.median())
    joined = (index - pd.to_timedelta(lag, unit="h")).map(by_ts)
    n_imputed = int(joined.isna().sum())
    return joined.fillna(median).to_numpy(dtype=float), n_imputed


def _xy(split_df: pd.DataFrame, features: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    return split_df[features], split_df[TARGET_COL].astype(float)


def make_pipeline(cfg: LifecycleConfig, model: Any, features: list[str] | None = None) -> Pipeline:
    """Standardized numeric + passthrough cyclical/binary features → estimator.

    The scaler is a fitted step (train statistics only), so this Pipeline is
    the whole preprocessing contract — the same one the MLP mirrors with its
    own train-fitted scaler. ``features`` defaults to the full candidate set;
    after correlation pruning it is the selected subset actually present.
    """
    from sklearn.compose import ColumnTransformer

    cols = list(features) if features is not None else list(CANDIDATE_FEATURES)
    scaled = [c for c in SCALED_NUMERIC if c in cols]
    passthrough = [c for c in cols if c not in scaled]
    ct = ColumnTransformer(
        [
            ("num", StandardScaler(), scaled),
            ("pass", "passthrough", passthrough),
        ]
    )
    return Pipeline([("prep", ct), ("model", model)])


def select_features(
    cfg: LifecycleConfig, train: pd.DataFrame, val: pd.DataFrame, windows: SplitWindows
) -> FeatureSelection:
    """MI ranking (train) + permutation importance (ridge on validation) +
    correlated-pair pruning. The committed v2 recipe keeps the higher-MI member
    of each pair (``pruning_rule="keep_higher_mi"``, so atemp stays); the v1
    code default drops it, which is how the disclosed pruning defect arose."""
    X_train, y_train = _xy(train, CANDIDATE_FEATURES)
    X_val, y_val = _xy(val, CANDIDATE_FEATURES)

    mi = mutual_info_regression(X_train, y_train, random_state=cfg.seed)
    mi_scores = {name: float(score) for name, score in zip(CANDIDATE_FEATURES, mi, strict=True)}

    probe = make_pipeline(cfg, Ridge(alpha=cfg.ridge_alpha), list(CANDIDATE_FEATURES))
    probe.fit(X_train, y_train)
    perm = permutation_importance(
        probe, X_val, y_val, scoring="neg_mean_absolute_error", n_repeats=5, random_state=cfg.seed
    )
    perm_scores = {
        name: float(m) for name, m in zip(CANDIDATE_FEATURES, perm.importances_mean, strict=True)
    }

    corr = X_train.corr().abs()
    pairs = [
        (float(corr.loc[a, b]), a, b)
        for i, a in enumerate(CANDIDATE_FEATURES)
        for b in CANDIDATE_FEATURES[i + 1 :]
    ]
    # The v1 run dropped the higher-MI member of each pair (the disclosed
    # pruning defect); the committed v2 recipe keeps it via ``pruning_rule``.
    # The code default stays ``drop_higher_mi`` so the E4 sensitivity arm's
    # v1 baseline (params_v1.yaml) reproduces the v1 record.
    pruned_pairs: list[dict[str, Any]] = []
    pruned: set[str] = set()
    for r, a, b in sorted(pairs, key=lambda p: p[0], reverse=True):
        if r <= cfg.corr_threshold or a in pruned or b in pruned:
            continue
        if cfg.pruning_rule == "keep_higher_mi":
            drop, keep = (b, a) if mi_scores[a] >= mi_scores[b] else (a, b)
        else:
            drop, keep = (a, b) if mi_scores[a] >= mi_scores[b] else (b, a)
        pruned.add(drop)
        pruned_pairs.append({"dropped": drop, "kept": keep, "r": round(r, 4)})
    selected = [c for c in CANDIDATE_FEATURES if c not in pruned]

    win = {
        "scheme": "time-based",
        "val_weeks": cfg.val_weeks,
        "test_weeks": cfg.test_weeks,
        "n_train": windows.n_train - cfg.max_lag,
        "n_val": windows.n_val,
        "n_test": windows.n_test,
        "note": (
            "test = the final test_weeks of the series (24x7 rows per week), "
            "scored once; val = the val_weeks immediately before it; everything "
            "earlier is training. Windows are contiguous row blocks, strictly "
            "time-ordered, non-overlapping — whole calendar weeks on the "
            "complete synthetic grid, approximately on the real series."
        ),
    }
    return FeatureSelection(
        candidates=list(CANDIDATE_FEATURES),
        selected=selected,
        mi_scores=mi_scores,
        perm_val_mae_increase=perm_scores,
        pruned_pairs=pruned_pairs,
        windows=win,
        corr_threshold=cfg.corr_threshold,
    )


def mi_lollipop_figure(selection: FeatureSelection) -> Any:
    """Training-window MI stems beside validation permutation-importance dots."""
    from plotly.subplots import make_subplots

    ranked = sorted(selection.mi_scores.items(), key=lambda kv: kv[1])
    names = [k for k, _ in ranked]
    values = [v for _, v in ranked]
    pruned = {p["dropped"] for p in selection.pruned_pairs}
    colors = ["#64748b" if n in pruned else "#2dd4bf" for n in names]
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        subplot_titles=("mutual information (train)", "permutation MAE increase (validation)"),
        horizontal_spacing=0.12,
    )
    for i, (_name, value) in enumerate(ranked):
        fig.add_scatter(
            x=[0, value, None] if i < len(ranked) - 1 else [0, value],
            y=[i, i, None] if i < len(ranked) - 1 else [i, i],
            mode="lines",
            line={"color": colors[i], "width": 2},
            showlegend=False,
            hoverinfo="skip",
            row=1,
            col=1,
        )
    fig.add_scatter(
        x=values,
        y=list(range(len(names))),
        mode="markers",
        marker={"color": colors, "size": 11},
        name="mutual information",
        row=1,
        col=1,
    )
    fig.add_scatter(
        x=[selection.perm_val_mae_increase[name] for name in names],
        y=list(range(len(names))),
        mode="markers",
        marker={"color": ["#64748b" if n in pruned else "#38bdf8" for n in names], "size": 10},
        name="permutation importance",
        row=1,
        col=2,
    )
    fig.add_vline(x=0.0, line={"color": "#64748b", "dash": "dot"}, row=1, col=2)
    apply_theme(fig, height=680)
    fig.update_layout(
        title="Feature selection — mutual information and validation permutation",
        margin={"l": 140, "r": 140, "t": 110, "b": 70},
    )
    fig.update_xaxes(title_text="mutual information (nats)", row=1, col=1)
    fig.update_xaxes(title_text="validation MAE increase (rentals)", row=1, col=2)
    fig.update_yaxes(
        tickvals=list(range(len(names))),
        ticktext=names,
        autorange="reversed",
        row=1,
        col=1,
    )
    if "atemp" in pruned:
        pruning_note = "This run drops atemp despite its slightly higher MI"
    elif "temp" in pruned:
        pruning_note = "This run keeps atemp, the higher-MI member of the pair, and drops temp"
    else:
        pruning_note = "No temperature field was pruned"
    add_takeaway(
        fig,
        f"Grey marks pruned fields (|r| > {selection.corr_threshold}). {pruning_note}; "
        "permutation cannot arbitrate the collinear temperature pair, so higher MI decides it.",
    )
    return fig


def seasonal_naive_predict(cnt: pd.Series, index: pd.Index, lag: int = 168) -> np.ndarray:
    """Seasonal-naive floor: same hour last week — cnt[t - 168].

    ``cnt`` is the full series in time order; ``index`` picks the rows to
    score (validation or test). Values needed are always strictly in the past.
    """
    values: np.ndarray = cnt.shift(lag).loc[index].to_numpy(dtype=float)
    return values
