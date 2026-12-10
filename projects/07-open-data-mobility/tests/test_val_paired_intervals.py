"""Smoke test for scripts/val_paired_intervals.py on a multi-zone fixture (WP1 / F7)."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import polars as pl
from mobility.config import MobilityConfig
from mobility.features import FEATURE_COLUMNS

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "val_paired_intervals.py"


def _multi_zone_fixture(n_zones: int = 5, n_days: int = 30, seed: int = 11) -> pl.DataFrame:
    rng = np.random.default_rng(seed)
    n_hours = n_days * 24
    start = datetime(2024, 1, 1, 0, 0)
    hours = pl.datetime_range(start, start + timedelta(hours=n_hours - 1), "1h", eager=True)
    frames: list[pl.DataFrame] = []
    for z in range(1, n_zones + 1):
        base = rng.integers(1, 20, size=n_hours).astype(np.float32) + float(z)
        frames.append(
            pl.DataFrame(
                {
                    "zone_id": np.full(n_hours, z, dtype=np.int64),
                    "borough": ["Manhattan"] * n_hours,
                    "ts": hours,
                    **{
                        f: rng.normal(size=n_hours).astype(np.float32)
                        for f in FEATURE_COLUMNS
                        if f not in ("hour", "day_of_week", "month")
                    },
                    "hour": (np.arange(n_hours) % 24).astype(np.int64),
                    "day_of_week": ((np.arange(n_hours) // 24) % 7 + 1).astype(np.int64),
                    "month": np.ones(n_hours, dtype=np.int64),
                    "target": base,
                }
            ).with_columns(lag_1=pl.col("lag_1") * 0 + pl.col("target"))
        )
    return pl.concat(frames).sort(["zone_id", "ts"])


def test_val_paired_intervals_smoke(cfg: MobilityConfig) -> None:
    """Script computes temporal paired CIs on a multi-zone (zone_id, ts) fixture.

    Runs in a torch-free subprocess to preserve the macOS OpenMP boundary
    between torch (loaded by test_model.py) and xgboost/lightgbm.
    """
    frame = _multi_zone_fixture(n_zones=5, n_days=30)
    cfg.features_dir.mkdir(parents=True, exist_ok=True)
    frame.write_parquet(cfg.features_dir / "train.parquet")
    cfg.models_dir.mkdir(parents=True, exist_ok=True)

    (cfg.models_dir / "hpo_gbm.json").write_text(
        json.dumps(
            {
                "best_params": {
                    "learning_rate": 0.1,
                    "max_iter": 20,
                    "max_leaf_nodes": 15,
                    "min_samples_leaf": 10,
                    "l2_regularization": 1.0,
                    "max_features": 1.0,
                }
            }
        )
    )
    (cfg.models_dir / "hpo_lgbm.json").write_text(
        json.dumps(
            {
                "best_params": {
                    "n_estimators": 20,
                    "learning_rate": 0.1,
                    "num_leaves": 15,
                    "min_child_samples": 10,
                    "subsample": 0.8,
                    "colsample_bytree": 0.8,
                    "reg_lambda": 1.0,
                }
            }
        )
    )
    (cfg.models_dir / "hpo_xgb.json").write_text(
        json.dumps(
            {
                "best_params": {
                    "n_estimators": 20,
                    "learning_rate": 0.1,
                    "max_depth": 4,
                    "subsample": 0.8,
                    "colsample_bytree": 0.8,
                    "reg_lambda": 1.0,
                }
            }
        )
    )

    runner = (
        "import importlib.util, json; from pathlib import Path; "
        "from mobility.config import MobilityConfig; "
        f"spec = importlib.util.spec_from_file_location('vpi', Path({str(SCRIPT_PATH)!r})); "
        "mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); "
        f"cfg = MobilityConfig(features_dir=Path({str(cfg.features_dir)!r}), "
        f"reports_dir=Path({str(cfg.reports_dir)!r}), hpo={{'max_fit_rows': 2500}}); "
        "doc = mod.compute_val_paired_intervals(cfg, models_dir=cfg.models_dir, n_resamples=30); "
        "print(json.dumps(doc))"
    )
    proc = subprocess.run(  # noqa: S603
        [sys.executable, "-c", runner], capture_output=True, text=True, check=True
    )
    doc = json.loads(proc.stdout.strip().splitlines()[-1])

    vw = doc["val_window"]
    assert vw["n_zones_fit"] == 5
    assert vw["n_zones_val"] == 5
    assert "n_zones_val" not in doc
    assert "n_zones" not in doc
    assert doc["block_days"] == 1
    assert doc["n_blocks"] >= 5
    assert vw["gap_hours"] == 24
    fit_until = datetime.fromisoformat(vw["fit_until"])
    val_from = datetime.fromisoformat(vw["val_from"])
    assert val_from >= fit_until + timedelta(hours=24)
    assert set(doc["refit_val_mae"].keys()) == {"gbm_tuned", "gbm_lgbm_tuned", "gbm_xgb_tuned"}
    assert set(doc["hpo_best_val_mae"].keys()) == {"gbm_tuned", "gbm_lgbm_tuned", "gbm_xgb_tuned"}
    assert "comparisons_negative_favors_gbm_tuned" not in doc
    comps = doc["comparisons_negative_favors_first"]
    assert set(comps.keys()) == {
        "gbm_tuned_minus_lgbm_tuned",
        "gbm_tuned_minus_xgb_tuned",
        "lgbm_tuned_minus_xgb_tuned",
    }
    assert "one_day_block_ci_95" in comps["gbm_tuned_minus_lgbm_tuned"]
