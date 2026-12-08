"""Compute paired bootstrap CIs on the embargoed validation window (R6).

Refits only the three frozen HPO winners (``hpo_gbm.json``, ``hpo_lgbm.json``,
``hpo_xgb.json``) on the exact ``_hpo_window`` fit slice (ending 2024-04-21
12:00) and scores them on the 24h-embargoed validation slice (starting
2024-04-22 13:00), computing both 7-day-block and zone-cluster 95% paired
bootstrap CIs for ``gbm_tuned`` minus each challenger.

Artifact: ``reports/validation_paired_intervals.json``.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import lightgbm as lgb
import numpy as np
import xgboost as xgb
from mobility.config import get_config
from mobility.gbm import _make_gbm
from mobility.model import _xy
from mobility.tune import _hpo_window, _val_window_bounds
from portfolio_eval.intervals import cluster_bootstrap

ROOT = Path(__file__).resolve().parents[1]


def _mae_delta(err_a: np.ndarray, err_b: np.ndarray) -> float:
    return float(np.mean(err_a) - np.mean(err_b))


def main() -> None:
    started = time.perf_counter()
    cfg = get_config()
    train, fit_idx, val_idx = _hpo_window(cfg)
    X, y = _xy(train)
    X_fit, y_fit = X[fit_idx], y[fit_idx]
    X_val, y_val = X[val_idx], y[val_idx]

    val_df = train[val_idx]
    val_ts = val_df["ts"].to_numpy()
    day_index = ((val_ts - val_ts.min()) / np.timedelta64(1, "D")).astype(np.int64)
    seven_day_blocks = day_index // 7
    zones = val_df["zone_id"].to_numpy()

    models_dir = ROOT / "reports" / "models"
    gbm_meta = json.loads((models_dir / "hpo_gbm.json").read_text())
    lgbm_meta = json.loads((models_dir / "hpo_lgbm.json").read_text())
    xgb_meta = json.loads((models_dir / "hpo_xgb.json").read_text())

    gbm = _make_gbm(gbm_meta["best_params"], seed=cfg.seed)
    gbm.fit(X_fit, y_fit)
    p_gbm = np.clip(gbm.predict(X_val), 0.0, None)

    lgbm = lgb.LGBMRegressor(
        random_state=cfg.seed,
        n_jobs=-1,
        verbose=-1,
        **lgbm_meta["best_params"],
    )
    lgbm.fit(X_fit, y_fit)
    p_lgbm = np.clip(lgbm.predict(X_val), 0.0, None)

    xgbm = xgb.XGBRegressor(
        random_state=cfg.seed,
        n_jobs=-1,
        tree_method="hist",
        **xgb_meta["best_params"],
    )
    xgbm.fit(X_fit, y_fit)
    p_xgb = np.clip(xgbm.predict(X_val), 0.0, None)

    err_gbm = np.abs(y_val - p_gbm)
    err_lgbm = np.abs(y_val - p_lgbm)
    err_xgb = np.abs(y_val - p_xgb)

    def _pair(err_ref: np.ndarray, err_other: np.ndarray) -> dict[str, Any]:
        pt_b, lo_b, hi_b = cluster_bootstrap(
            err_ref, err_other, seven_day_blocks, _mae_delta, n_resamples=1000, seed=42
        )
        _pt_z, lo_z, hi_z = cluster_bootstrap(
            err_ref, err_other, zones, _mae_delta, n_resamples=1000, seed=42
        )
        return {
            "delta_mae": round(pt_b, 6),
            "seven_day_block_ci_95": [round(lo_b, 6), round(hi_b, 6)],
            "seven_day_block_crosses_zero": bool(lo_b <= 0.0 <= hi_b),
            "zone_cluster_ci_95": [round(lo_z, 6), round(hi_z, 6)],
            "zone_cluster_crosses_zero": bool(lo_z <= 0.0 <= hi_z),
        }

    doc: dict[str, Any] = {
        "generated_by": "scripts/val_paired_intervals.py",
        "val_window": _val_window_bounds(train, val_idx),
        "n_fit_rows": len(fit_idx),
        "n_val_rows": len(val_idx),
        "n_seven_day_blocks": len(np.unique(seven_day_blocks)),
        "n_zones": len(np.unique(zones)),
        "val_mae": {
            "gbm_tuned": round(float(np.mean(err_gbm)), 6),
            "gbm_lgbm_tuned": round(float(np.mean(err_lgbm)), 6),
            "gbm_xgb_tuned": round(float(np.mean(err_xgb)), 6),
        },
        "comparisons_negative_favors_gbm_tuned": {
            "gbm_tuned_minus_lgbm_tuned": _pair(err_gbm, err_lgbm),
            "gbm_tuned_minus_xgb_tuned": _pair(err_gbm, err_xgb),
        },
        "elapsed_s": round(time.perf_counter() - started, 2),
    }

    out = ROOT / "reports" / "validation_paired_intervals.json"
    out.write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps(doc, indent=2))


if __name__ == "__main__":
    main()
