"""Rebuild only the feature contract from project 12's committed split frames."""

import json
from pathlib import Path

import pandas as pd
from model_serving.config import load_config
from model_serving.data import frame_sha256
from model_serving.features import select_features

PROJECT_DIR = Path(__file__).resolve().parents[1]
SOURCE_DATA = PROJECT_DIR.parent / "12-tabular-ml-lifecycle" / "data"
CONTRACT_PATH = PROJECT_DIR / "data" / "models" / "feature_contract.json"


def main() -> None:
    """Recompute selection evidence without fitting or exporting a model."""
    cfg = load_config(PROJECT_DIR / "params.yaml")
    source_contract = json.loads((SOURCE_DATA / "feature_selection.json").read_text())
    source_split = source_contract["split"]
    split = {
        key: source_split[key]
        for key in ("scheme", "val_weeks", "test_weeks", "n_train", "n_val", "n_test")
    }
    train = pd.read_parquet(SOURCE_DATA / "features_train.parquet")
    val = pd.read_parquet(SOURCE_DATA / "features_val.parquet")
    frame = pd.read_parquet(SOURCE_DATA / "hour.parquet")
    selection = select_features(cfg, train, val)
    contract = selection.to_contract(cfg, split)
    contract["dataset"] = {
        "source": "uci_bike_sharing_hourly",
        "frame_sha256": frame_sha256(frame),
    }
    contract["nan_lag_policy"] = source_contract["nan_lag_policy"]
    CONTRACT_PATH.write_text(json.dumps(contract, indent=2) + "\n")


if __name__ == "__main__":
    main()
