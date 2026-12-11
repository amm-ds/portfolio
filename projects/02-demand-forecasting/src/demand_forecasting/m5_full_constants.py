"""Constants and result container for the M5 full-panel track (protocol ``m5_full_v1``)."""

from dataclasses import dataclass
from typing import Any

from demand_forecasting.m5_track_constants import NAIVE

PROTOCOL = "m5_full_v1"
N_ORIGINS = 10
ORIGIN_SPACING_DAYS = 7
DENSE_CLASSES = ("smooth", "erratic")
STATISTICAL_CANDIDATES = (NAIVE,)
POOL_CANDIDATES = (
    "lgbm",
    "lgbm_tweedie",
    "lgbm_pool_store",
    "lgbm_pool_storecat",
    "lgbm_pool_dept",
    "auto_ets",
)
CANDIDATES = (*STATISTICAL_CANDIDATES, *POOL_CANDIDATES, "convex_ensemble")
ENSEMBLE_POOL = POOL_CANDIDATES
ENSEMBLE_TOP_K = 3
#: Wave-33 erratic-quadrant refinement (ported from the synthetic multistep
#: track's proven spike machinery, ``multistep_models.peak_sample_weights``):
#: the peak-weighted store-x-category pooled arm — every series' top-decile
#: demand days up-weighted by ``w`` at fit time — plus per-series routing that
#: lets erratic-class series swap the screened blend for the peak arm. Both
#: choices are made on the SELECTION origins only; the test origin is scored.
PEAK_WEIGHTS = (2.0, 3.0)
PEAK_CANDIDATE = "lgbm_pool_storecat_peak"
PEAK_WEIGHT_COL = "_peak_w"
ROUTED_CANDIDATE = "erratic_routed"
ERRATIC_CHALLENGER = "lgbm_erratic_huber"
ROUTED_HUBER = "erratic_huber_routed"
HUBER_ALPHA = 0.9
CHALLENGER_CACHE_VERSION = 1
#: paired-bootstrap replications for the gate's WRMSSE noise band (seeded).
ERRATIC_BOOT_REPS = 2000
#: official WRMSSE needs >= 29 days of history per bottom series at the first
#: origin (lag-28 features + the first-difference denominator); the panel's
#: latest first-sale date leaves ~31 days at origin 1877, so this is a real
#: but thin floor — asserted loudly on drift.
MIN_SERIES_HISTORY_DAYS = 29

#: The 12 official M5 aggregation levels: (name, static columns of S_df).
#: Node SETS are always derived from S_df at runtime (never the counts below —
#: toy fixtures have their own cardinalities); the counts are the audit
#: expectation for the real 30,490-series panel, checked by the test suite.
M5_LEVELS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("total", ()),
    ("state", ("state_id",)),
    ("store", ("store_id",)),
    ("cat", ("cat_id",)),
    ("dept", ("dept_id",)),
    ("state_cat", ("state_id", "cat_id")),
    ("state_dept", ("state_id", "dept_id")),
    ("store_cat", ("store_id", "cat_id")),
    ("store_dept", ("store_id", "dept_id")),
    ("item", ("item_id",)),
    ("state_item", ("state_id", "item_id")),
    ("item_store", ("item_id", "store_id")),
)
FULL_PANEL_LEVEL_COUNTS = {
    "total": 1,
    "state": 3,
    "store": 10,
    "cat": 3,
    "dept": 7,
    "state_cat": 9,
    "state_dept": 21,
    "store_cat": 30,
    "store_dept": 70,
    "item": 3049,
    "state_item": 9147,
    "item_store": 30490,
}

#: sha256 pins of the full panel (Phase 0, 2026-11-02): the downloaded zip
#: and the datasetsforecast parquet cache under data_m5/raw/.
FULL_CHECKSUMS = {
    "m5/datasets/m5.zip": "cc704ba15d6802f8262e6ec7d4c6041e4ad6366a94365e8c84f721e450eed774",
    ".cache/m5/m5/Y_df.parquet": "bdd4c6fd4c6544188212e805fb5708b1431049a6dae72d11e51842de8310d875",
    ".cache/m5/m5/X_df.parquet": "b2a4400de3dc8e267edaa3936224a0a51b544cef654bd2e535f199b2913ab0af",
    ".cache/m5/m5/S_df.parquet": "856d9780b1ec0f1bab129d7aa8390a86f9c14ad177665074deb3368427c7df97",
}

METRIC_DEFINITIONS = {
    "official_wrmsse": "official M5 hierarchical WRMSSE: bottom forecasts aggregate "
    "bottom-up through all 12 levels (42,840 nodes on the real panel); per-node "
    "RMSSE = sqrt(mean squared error over the 28 scored days / mean squared first "
    "difference of the node's TRAIN window); node weight = revenue (units x "
    "sell_price) over the 28 days preceding the scored window, aggregated "
    "bottom-up and normalized across all nodes (equal total per level — the "
    "official scheme); zero-denominator nodes excluded with renormalization "
    "(counted)",
    "bottom_wape": "pooled WAPE over the 30,490 bottom series' scored cells: "
    "sum |err| / sum actual",
    "bias": "mean(forecast - actual) / mean(actual) over the bottom scored "
    "cells (positive = over-forecast); NaN when the scored volume is 0",
    "stability": "population std (ddof=0) of the per-origin official WRMSSE "
    "across the selection origins",
    "zero_day_accuracy": "share of bottom scored points with actual == 0 whose "
    "forecast is < 0.5 — pooled and for the intermittent ADI/CV² class; NaN "
    "when the block has no zero-actual points",
    "ensemble_screen": "mean + 1.0 x population std of the per-origin official "
    "WRMSSE across the selection origins, computed exactly from the "
    "forecast-level convex blend re-aggregated through the hierarchy",
}


@dataclass
class M5FullResult:
    """In-memory result: the JSON-ready blocks of the full-panel run."""

    metrics: dict[str, Any]
    metadata: dict[str, Any]
