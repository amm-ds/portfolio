"""Compute paired bootstrap CIs on the time-ordered validation window (R6).

Refits the three frozen HPO winners (``hpo_gbm.json``, ``hpo_lgbm.json``,
``hpo_xgb.json``) on the exact time-ordered HPO fit slice and scores them on
the 24h-gapped validation slice across all zones, computing both 7-day-block
and zone-cluster 95% paired bootstrap CIs.

Artifact: ``reports/validation_paired_intervals.json``.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import polars as pl
from mobility.arms import _make_lgbm, _make_xgb
from mobility.config import MobilityConfig, get_config
from mobility.features import FEATURE_COLUMNS
from mobility.gbm import _make_gbm, _temporal_val_split_ts, _time_ordered, _val_window_bounds
from portfolio_eval.intervals import cluster_bootstrap

ROOT = Path(__file__).resolve().parents[1]


def _mae_delta(err_a: np.ndarray, err_b: np.ndarray) -> float:
    return float(np.mean(err_a) - np.mean(err_b))


def compute_val_paired_intervals(
    cfg: MobilityConfig,
    *,
    models_dir: Path | None = None,
    n_resamples: int = 1000,
) -> dict[str, Any]:
    """Refit HPO winners on the time-ordered HPO fit window and compute paired CIs."""
    started = time.perf_counter()
    train = _time_ordered(pl.read_parquet(cfg.features_dir / "train.parquet"))
    if cfg.hpo.max_fit_rows is not None and train.height > cfg.hpo.max_fit_rows:
        train = train.tail(cfg.hpo.max_fit_rows)
    fit_idx, val_idx = _temporal_val_split_ts(train["ts"], val_frac=0.2, gap_hours=24)

    X = train.select(FEATURE_COLUMNS).to_numpy().astype(np.float32)
    y = train["target"].to_numpy().astype(np.float32)
    X_fit, y_fit = X[fit_idx], y[fit_idx]
    X_val, y_val = X[val_idx], y[val_idx]

    val_df = train[val_idx]
    val_ts = val_df["ts"].to_numpy()
    day_index = ((val_ts - val_ts.min()) / np.timedelta64(1, "D")).astype(np.int64)
    block_days = 1
    day_blocks = day_index // block_days
    zones = val_df["zone_id"].to_numpy()

    resolved_models_dir = models_dir or (ROOT / "reports" / "models")
    gbm_meta = json.loads((resolved_models_dir / "hpo_gbm.json").read_text())
    lgbm_meta = json.loads((resolved_models_dir / "hpo_lgbm.json").read_text())
    xgb_meta = json.loads((resolved_models_dir / "hpo_xgb.json").read_text())

    gbm = _make_gbm(gbm_meta["best_params"], seed=cfg.seed)
    gbm.fit(X_fit, y_fit)
    p_gbm = gbm.predict(X_val)

    lgbm = _make_lgbm(lgbm_meta["best_params"], seed=cfg.seed)
    lgbm.fit(X_fit, y_fit)
    p_lgbm = lgbm.predict(X_val)

    xgbm = _make_xgb(xgb_meta["best_params"], seed=cfg.seed)
    xgbm.fit(X_fit, y_fit)
    p_xgb = xgbm.predict(X_val)

    err_gbm = np.abs(y_val - p_gbm)
    err_lgbm = np.abs(y_val - p_lgbm)
    err_xgb = np.abs(y_val - p_xgb)

    def _pair(err_ref: np.ndarray, err_other: np.ndarray) -> dict[str, Any]:
        pt_b, lo_b, hi_b = cluster_bootstrap(
            err_ref, err_other, day_blocks, _mae_delta, n_resamples=n_resamples, seed=42
        )
        _pt_z, lo_z, hi_z = cluster_bootstrap(
            err_ref, err_other, zones, _mae_delta, n_resamples=n_resamples, seed=42
        )
        return {
            "delta_mae": round(pt_b, 6),
            "one_day_block_ci_95": [round(lo_b, 6), round(hi_b, 6)],
            "one_day_block_crosses_zero": bool(lo_b <= 0.0 <= hi_b),
            "zone_cluster_ci_95": [round(lo_z, 6), round(hi_z, 6)],
            "zone_cluster_crosses_zero": bool(lo_z <= 0.0 <= hi_z),
        }

    val_window = _val_window_bounds(train, fit_idx, val_idx, gap_hours=24)
    return {
        "generated_by": "scripts/val_paired_intervals.py",
        "val_window": val_window,
        "n_fit_rows": len(fit_idx),
        "n_val_rows": len(val_idx),
        "block_days": block_days,
        "n_blocks": len(np.unique(day_blocks)),
        "n_zones_val": val_window["n_zones_val"],
        "hpo_best_val_mae": {
            "gbm_tuned": gbm_meta.get("best_val_mae"),
            "gbm_lgbm_tuned": lgbm_meta.get("best_val_mae"),
            "gbm_xgb_tuned": xgb_meta.get("best_val_mae"),
        },
        "refit_val_mae": {
            "gbm_tuned": round(float(np.mean(err_gbm)), 6),
            "gbm_lgbm_tuned": round(float(np.mean(err_lgbm)), 6),
            "gbm_xgb_tuned": round(float(np.mean(err_xgb)), 6),
        },
        "refit_note": (
            "refit_val_mae refits each arm's frozen best_params on the shared HPO fit slice "
            "(seed=cfg.seed) to obtain paired per-row residuals; hpo_best_val_mae is the "
            "Optuna trial score recorded in hpo_*.json used by select_serving_arm."
        ),
        "comparisons_negative_favors_first": {
            "gbm_tuned_minus_lgbm_tuned": _pair(err_gbm, err_lgbm),
            "gbm_tuned_minus_xgb_tuned": _pair(err_gbm, err_xgb),
            "lgbm_tuned_minus_xgb_tuned": _pair(err_lgbm, err_xgb),
        },
        "elapsed_s": round(time.perf_counter() - started, 2),
    }


def main() -> None:
    cfg = get_config()
    doc = compute_val_paired_intervals(cfg)
    out = ROOT / "reports" / "validation_paired_intervals.json"
    out.write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps(doc, indent=2))


if __name__ == "__main__":
    main()
