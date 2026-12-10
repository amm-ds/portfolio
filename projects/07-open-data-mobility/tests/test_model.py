"""Model stage: TemporalNet trains and its loss actually decreases."""

import json
import subprocess
import sys
from datetime import datetime, timedelta

import numpy as np
import polars as pl
import pytest
import torch
from mobility.config import MobilityConfig
from mobility.features import FEATURE_COLUMNS
from mobility.model import TemporalNet, _bounded_train, _temporal_val_split_ts, train_nn


def _multi_zone_frame(n_zones: int = 5, n_days: int = 30, seed: int = 0) -> pl.DataFrame:
    """Multi-zone hourly panel stored in (zone_id, ts) order as features.py writes it."""
    rng = np.random.default_rng(seed)
    n_hours = n_days * 24
    start = datetime(2024, 1, 1, 0, 0)
    hours = pl.datetime_range(start, start + timedelta(hours=n_hours - 1), "1h", eager=True)
    frames: list[pl.DataFrame] = []
    for z in range(1, n_zones + 1):
        base = rng.integers(0, 20, size=n_hours).astype(np.float32) + float(z)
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


def _toy_frame(n: int = 200, seed: int = 0) -> pl.DataFrame:
    """Deterministic toy matrix: y driven by lag_1 plus small noise."""
    rng = np.random.default_rng(seed)
    base = rng.integers(0, 20, size=n).astype(np.float32)
    return pl.DataFrame(
        {
            "zone_id": np.ones(n, dtype=np.int64),
            "borough": ["Manhattan"] * n,
            "ts": pl.datetime_range(
                pl.datetime(2024, 1, 1),
                pl.datetime(2024, 1, 1) + timedelta(hours=n - 1),
                "1h",
                eager=True,
            ),
            **{
                f: rng.normal(size=n).astype(np.float32)
                for f in FEATURE_COLUMNS
                if f not in ("hour", "day_of_week", "month")
            },
            "hour": (np.arange(n) % 24).astype(np.int64),
            "day_of_week": (np.arange(n) % 7 + 1).astype(np.int64),
            "month": np.ones(n, dtype=np.int64),
            "target": base,
        }
    ).with_columns(lag_1=pl.col("lag_1") * 0 + pl.col("target"))


def test_temporal_net_forward_shape() -> None:
    net = TemporalNet(n_features=len(FEATURE_COLUMNS), hidden=64, second_hidden=32)
    out = net(torch.randn(7, len(FEATURE_COLUMNS)))
    assert out.shape == (7,)


def test_training_loop_reduces_loss() -> None:
    """One epoch over 200 rows: MSE on a held-out block must drop vs init."""
    torch.manual_seed(42)
    x = torch.randn(200, len(FEATURE_COLUMNS))
    y = x[:, 0] * 3.0 + 0.5
    net = TemporalNet(x.shape[1], 64, 32)
    opt = torch.optim.Adam(net.parameters(), lr=1e-2)
    loss_fn = torch.nn.MSELoss()
    x_fit, y_fit, x_val, y_val = x[:160], y[:160], x[160:], y[160:]
    with torch.no_grad():
        initial = float(loss_fn(net(x_val), y_val))
    for _ in range(200):
        opt.zero_grad()
        loss = loss_fn(net(x_fit), y_fit)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5.0)
        opt.step()
    with torch.no_grad():
        final = float(loss_fn(net(x_val), y_val))
    assert final < initial * 0.1


def test_temporal_val_split_ts_multi_zone() -> None:
    """Multi-zone panel in (zone_id, ts) order splits on time, not zone_id."""
    frame = _multi_zone_frame(n_zones=5, n_days=30, seed=0)
    fit_idx, val_idx = _temporal_val_split_ts(frame["ts"], val_frac=0.2, gap_hours=24)

    fit_frame = frame[fit_idx]
    val_frame = frame[val_idx]
    fit_max = fit_frame["ts"].max()
    val_min = val_frame["ts"].min()
    assert isinstance(fit_max, datetime) and isinstance(val_min, datetime)
    assert val_min >= fit_max + timedelta(hours=24)
    assert set(fit_frame["zone_id"].unique().to_list()) == {1, 2, 3, 4, 5}
    assert set(val_frame["zone_id"].unique().to_list()) == {1, 2, 3, 4, 5}

    # Identical split (as row sets of (zone_id, ts)) when the fixture is shuffled.
    shuffled = frame.sample(fraction=1.0, shuffle=True, seed=7)
    s_fit_idx, s_val_idx = _temporal_val_split_ts(shuffled["ts"], val_frac=0.2, gap_hours=24)
    orig_fit_keys = set(zip(fit_frame["zone_id"].to_list(), fit_frame["ts"].to_list(), strict=True))
    orig_val_keys = set(zip(val_frame["zone_id"].to_list(), val_frame["ts"].to_list(), strict=True))
    shuf_fit_keys = set(
        zip(
            shuffled[s_fit_idx]["zone_id"].to_list(),
            shuffled[s_fit_idx]["ts"].to_list(),
            strict=True,
        )
    )
    shuf_val_keys = set(
        zip(
            shuffled[s_val_idx]["zone_id"].to_list(),
            shuffled[s_val_idx]["ts"].to_list(),
            strict=True,
        )
    )
    assert shuf_fit_keys == orig_fit_keys
    assert shuf_val_keys == orig_val_keys


def test_bounded_train_keeps_most_recent(cfg: MobilityConfig) -> None:
    """Cap on a multi-zone (zone_id, ts)-sorted panel retains all zones and advances min(ts)."""
    frame = _multi_zone_frame(n_zones=5, n_days=30, seed=1)
    cfg = cfg.model_copy(update={"max_train_rows": 2000})
    bounded = _bounded_train(frame, cfg)
    assert bounded.height == 2000
    assert set(bounded["zone_id"].unique().to_list()) == {1, 2, 3, 4, 5}
    min_bounded = bounded["ts"].min()
    min_orig = frame["ts"].min()
    assert isinstance(min_bounded, datetime) and isinstance(min_orig, datetime)
    assert min_bounded > min_orig


def test_hpo_windows_match_and_are_temporal(
    cfg: MobilityConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """tune._hpo_window and arms._hpo_window produce the identical temporal fit/val window."""
    from mobility import tune

    frame = _multi_zone_frame(n_zones=5, n_days=30, seed=2)
    feat_dir = cfg.features_dir
    feat_dir.mkdir(parents=True, exist_ok=True)
    frame.write_parquet(feat_dir / "train.parquet")
    monkeypatch.setattr(cfg, "features_dir", feat_dir)
    cfg = cfg.model_copy(update={"hpo": cfg.hpo.model_copy(update={"max_fit_rows": 2000})})

    train_t, fit_idx, val_idx = tune._hpo_window(cfg)
    fit_ts_max = train_t[fit_idx]["ts"].max()
    val_ts_min = train_t[val_idx]["ts"].min()
    assert isinstance(fit_ts_max, datetime) and isinstance(val_ts_min, datetime)
    assert val_ts_min >= fit_ts_max + timedelta(hours=24)
    assert set(train_t[fit_idx]["zone_id"].unique().to_list()) == {1, 2, 3, 4, 5}
    assert set(train_t[val_idx]["zone_id"].unique().to_list()) == {1, 2, 3, 4, 5}

    # Invoke arms._hpo_window in a torch-free subprocess (macOS OpenMP boundary).
    probe = (
        "import json; from pathlib import Path; "
        "from mobility.config import MobilityConfig; from mobility import arms; "
        f"cfg = MobilityConfig(features_dir=Path({str(feat_dir)!r}), "
        "hpo={'max_fit_rows': 2000}); "
        "X_f, y_f, X_v, y_v, bounds = arms._hpo_window(cfg); "
        "print(json.dumps({"
        "'n_fit': len(y_f), 'n_val': len(y_v), "
        "'y_fit_sum': float(y_f.sum()), 'y_val_sum': float(y_v.sum()), "
        "'x_fit_sum': float(X_f.sum()), 'x_val_sum': float(X_v.sum()), "
        "'bounds': bounds}))"
    )
    proc = subprocess.run(  # noqa: S603
        [sys.executable, "-c", probe], capture_output=True, text=True, check=True
    )
    arms_out = json.loads(proc.stdout.strip().splitlines()[-1])

    X_t = train_t.select(FEATURE_COLUMNS).to_numpy().astype(np.float32)
    y_t = train_t["target"].to_numpy().astype(np.float32)
    assert arms_out["n_fit"] == len(fit_idx)
    assert arms_out["n_val"] == len(val_idx)
    assert arms_out["y_fit_sum"] == pytest.approx(float(y_t[fit_idx].sum()))
    assert arms_out["y_val_sum"] == pytest.approx(float(y_t[val_idx].sum()))
    assert arms_out["x_fit_sum"] == pytest.approx(float(X_t[fit_idx].sum()), rel=1e-5)
    assert arms_out["x_val_sum"] == pytest.approx(float(X_t[val_idx].sum()), rel=1e-5)
    assert arms_out["bounds"] == tune._val_window_bounds(train_t, fit_idx, val_idx)
    assert arms_out["bounds"]["n_zones_fit"] == 5
    assert arms_out["bounds"]["n_zones_val"] == 5
    assert arms_out["bounds"]["gap_hours"] == 24


def test_train_nn_end_to_end(cfg: MobilityConfig) -> None:
    """Full hand-written loop on 400 rows: artifacts exist, predictions sane."""
    toy = _toy_frame(n=400)
    toy.write_parquet(cfg.features_dir / "train.parquet")
    toy.tail(80).write_parquet(cfg.features_dir / "test.parquet")
    cfg = cfg.model_copy(update={"nn": cfg.nn.model_copy(update={"epochs": 2, "batch_size": 64})})
    preds = train_nn(cfg)
    assert preds.height == 80
    assert "y_nn" in preds.columns
    assert (preds["y_nn"] >= 0).all()
    assert (cfg.models_dir / "temporal_net.pt").exists()
    assert (cfg.models_dir / "temporal_net_norm.json").exists()
