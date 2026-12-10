"""VUS-PR (Paparrizos et al. 2022 definition, reimplemented) and univariate baseline on NAB.

Evaluates the same 12 checksum-pinned NAB series (9 with scored test incident
windows, 70/30 time-ordered split, train-anchored 2% threshold, episode
deduplication, 24 h cooldown cap) across:

- ``ensemble+rolling`` (recommended detector),
- ``isolation_forest+rolling`` (like-for-like budgeted comparator),
- ``isolation_forest+rolling_residual`` (NAB headline cell),
- ``seasonal_naive_residual`` (causal daily-period lag residual standardized by
  train-only median/MAD — a strong, zero-leakage univariate baseline),
- 16-seed random no-skill band on VUS-PR.

Compares detectors with the project's paired series-level nonparametric
bootstrap (``n_boot=2000``, ``seed=42``). Run via:
``uv run python -m anomaly_detection.cli nab-vus``.
"""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import polars as pl
from portfolio_core.logging import get_logger
from sklearn.metrics import average_precision_score

from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig
from anomaly_detection.nab import (
    NAB_SERIES,
    build_series_features,
    fetch_labels,
    fetch_series,
    parse_series_csv,
    windows_to_mask,
)
from anomaly_detection.nab_sweep import (
    COOLDOWN_HOURS,
    _stream_metrics,
    cooldown_budget,
    episode_firing_times,
    evaluate_sweep_series,
)
from anomaly_detection.range_pr import vus_pr

logger = get_logger(__name__)

OUTPUT_PATH = PROJECT_ROOT / "reports" / "nab_vus_pr.json"
DEFAULT_MAX_BUFFER = 100
DEFAULT_BUFFER_STEP = 2
DEFAULT_N_THRESHOLDS = 250
DEFAULT_N_BOOT = 2000
DEFAULT_NO_SKILL_SEEDS = range(16)
DAY_NS = 24.0 * 3_600_000_000_000.0


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seasonal_naive_residual_scores(
    values: np.ndarray,
    n_train: int,
    step_ns: float,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Causal daily-period seasonal-naive residual scored with train-only MAD.

    Computes ``r[t] = value[t] - value[t - P]`` where ``P = round(24h / step_ns)``
    (falling back to lag 1 if ``P < 1`` or ``P >= n_train // 2``). Standardizes
    with the training slice's median and MAD (no test leakage) so higher scores
    indicate larger unexpected deviations from the prior day's level.
    """
    arr = np.asarray(values, dtype=float)
    period = max(1, round(DAY_NS / max(step_ns, 1.0)))
    if period >= max(n_train // 2, 2):
        period = 1
    residuals = np.zeros(len(arr), dtype=float)
    residuals[period:] = arr[period:] - arr[:-period]

    train_res = residuals[period:n_train] if n_train > period else residuals[:n_train]
    med = float(np.median(train_res))
    mad = float(1.4826 * np.median(np.abs(train_res - med)))
    scale = mad if mad > 1e-9 else float(np.std(train_res))
    if scale <= 1e-9:
        scale = 1.0
    scores = np.abs(residuals - med) / scale
    return scores[:n_train], scores[n_train:], int(period)


def evaluate_seasonal_naive_series(
    df: pl.DataFrame,
    windows: list[list[str]],
    config: AnomalyConfig,
    *,
    cooldown_hours: float = COOLDOWN_HOURS,
) -> dict[str, Any]:
    """Score one NAB series with the causal seasonal-naive residual baseline.

    Aligns the row span identically to :func:`evaluate_sweep_series` (using
    ``build_series_features(..., feature_set="rolling")`` so the exact same
    post-warmup timestamps and 70/30 split are scored).
    """
    feat = build_series_features(df, config.windows, feature_set="rolling")
    n_train = int(feat.height * config.train_frac)
    times = feat["timestamp"].to_numpy()
    values = feat["value"].to_numpy()
    y = windows_to_mask(times, windows)
    step_ns = float(np.median(np.diff(times.astype("datetime64[ns]"))))

    ref_scores, scores, period = seasonal_naive_residual_scores(values, n_train, step_ns)
    y_test, ts_test = y[n_train:], times[n_train:]

    t0 = ts_test[0]
    test_windows = [w for w in windows if np.datetime64(datetime.fromisoformat(w[1])) >= t0]
    evaluable = len(test_windows) > 0
    has_positives = bool(y_test.any())

    budget = float(config.contamination)
    threshold = float(np.quantile(ref_scores, 1.0 - budget))
    alert_idx = np.flatnonzero(scores >= threshold)
    firings, n_runs = episode_firing_times(alert_idx, scores)
    budgeted = cooldown_budget(firings, step_ns, cooldown_hours=cooldown_hours)

    streams = {
        "raw": _stream_metrics(
            alert_idx, int(alert_idx.size), ts_test, test_windows, step_ns, evaluable
        ),
        "deduped": _stream_metrics(firings, n_runs, ts_test, test_windows, step_ns, evaluable),
        "budgeted": _stream_metrics(
            budgeted, int(budgeted.size), ts_test, test_windows, step_ns, evaluable
        ),
    }
    return {
        "detector": "seasonal_naive_residual",
        "period_steps": period,
        "n_points": int(feat.height),
        "n_test": len(y_test),
        "n_windows": len(test_windows),
        "evaluable": evaluable,
        "pr_auc": float(average_precision_score(y_test, scores)) if has_positives else None,
        "streams": streams,
        "scores": scores,
        "y_test": y_test,
    }


def paired_series_bootstrap(
    values_a: np.ndarray,
    values_b: np.ndarray,
    *,
    agg: str = "mean",
    n_boot: int = DEFAULT_N_BOOT,
    seed: int = 42,
) -> dict[str, Any]:
    """Paired series-level nonparametric bootstrap for ``a - b``."""
    a = np.asarray(values_a, dtype=float)
    b = np.asarray(values_b, dtype=float)
    if len(a) != len(b) or len(a) == 0:
        raise ValueError("paired_series_bootstrap requires non-empty arrays of equal length")
    diff = a - b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    if agg == "sum":
        draws = diff[idx].sum(axis=1)
        a_stat, b_stat, point = float(a.sum()), float(b.sum()), float(diff.sum())
    elif agg == "mean":
        draws = diff[idx].mean(axis=1)
        a_stat, b_stat, point = float(a.mean()), float(b.mean()), float(diff.mean())
    else:
        raise ValueError(f"unsupported agg: {agg}")
    lo, hi = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))
    return {
        "a": a_stat,
        "b": b_stat,
        "point": point,
        "ci95": [lo, hi],
        "spans_zero": bool(lo <= 0.0 <= hi),
        "n_series": len(diff),
        "n_boot": int(n_boot),
        "seed": int(seed),
    }


def run_nab_vus(
    config: AnomalyConfig,
    *,
    output_path: Path = OUTPUT_PATH,
    max_buffer: int = DEFAULT_MAX_BUFFER,
    buffer_step: int = DEFAULT_BUFFER_STEP,
    n_thresholds: int = DEFAULT_N_THRESHOLDS,
    n_boot: int = DEFAULT_N_BOOT,
) -> dict[str, Any]:
    """Compute VUS-PR and budgeted metrics across the 12 NAB series + bootstrap CIs."""
    labels = fetch_labels(config)
    detectors = (
        "ensemble+rolling",
        "isolation_forest+rolling",
        "isolation_forest+rolling_residual",
        "seasonal_naive_residual",
    )
    per_series: dict[str, dict[str, Any]] = {}
    scored_ids: list[str] = []
    all_ids: list[str] = []
    no_skill_draws_by_seed: dict[int, list[float]] = {s: [] for s in DEFAULT_NO_SKILL_SEEDS}

    for family, series_list in NAB_SERIES.items():
        for name, sha256 in series_list:
            key = f"{family}/{name}"
            all_ids.append(key)
            df = parse_series_csv(fetch_series(config, family, name, sha256))
            win = labels[f"{key}.csv"]
            runs: dict[str, dict[str, Any]] = {
                "ensemble+rolling": evaluate_sweep_series(df, win, config, "ensemble", "rolling"),
                "isolation_forest+rolling": evaluate_sweep_series(
                    df, win, config, "isolation_forest", "rolling"
                ),
                "isolation_forest+rolling_residual": evaluate_sweep_series(
                    df, win, config, "isolation_forest", "rolling_residual"
                ),
                "seasonal_naive_residual": evaluate_seasonal_naive_series(df, win, config),
            }
            y_test = runs["ensemble+rolling"]["y_test"]
            has_pos = bool(y_test.any())
            if has_pos:
                scored_ids.append(key)
                for seed in DEFAULT_NO_SKILL_SEEDS:
                    rng = np.random.default_rng(seed)
                    rand_scores = rng.random(len(y_test))
                    no_skill_draws_by_seed[seed].append(
                        vus_pr(
                            rand_scores,
                            y_test,
                            max_buffer=max_buffer,
                            step=buffer_step,
                            n_thresholds=n_thresholds,
                        )
                    )

            row_entry: dict[str, Any] = {
                "evaluable": bool(runs["ensemble+rolling"]["evaluable"]),
                "has_test_positives": has_pos,
                "n_test": int(runs["ensemble+rolling"]["n_test"]),
                "n_windows": int(runs["ensemble+rolling"]["n_windows"]),
                "period_steps_24h": int(runs["seasonal_naive_residual"]["period_steps"]),
                "detectors": {},
            }
            for det in detectors:
                r = runs[det]
                v_pr = (
                    vus_pr(
                        r["scores"],
                        r["y_test"],
                        max_buffer=max_buffer,
                        step=buffer_step,
                        n_thresholds=n_thresholds,
                    )
                    if has_pos
                    else None
                )
                bud = r["streams"]["budgeted"]
                row_entry["detectors"][det] = {
                    "vus_pr": v_pr,
                    "pr_auc": r["pr_auc"],
                    "budgeted_alerts_fired": int(bud["alerts_fired"]),
                    "budgeted_events_detected": int(bud["events_detected"]),
                    "budgeted_events_missed": int(bud["events_missed"]),
                    "budgeted_range_precision": float(bud["range_precision"]),
                    "budgeted_range_recall": float(bud["range_recall"]),
                    "budgeted_range_f1": float(bud["range_f1"]),
                }
            per_series[key] = row_entry
            logger.info(
                "%s: VUS-PR ens=%.3f if_roll=%.3f if_res=%.3f seas=%.3f",
                key,
                row_entry["detectors"]["ensemble+rolling"]["vus_pr"] or 0.0,
                row_entry["detectors"]["isolation_forest+rolling"]["vus_pr"] or 0.0,
                row_entry["detectors"]["isolation_forest+rolling_residual"]["vus_pr"] or 0.0,
                row_entry["detectors"]["seasonal_naive_residual"]["vus_pr"] or 0.0,
            )

    summary: dict[str, Any] = {}
    for det in detectors:
        vus_vals = np.array(
            [per_series[k]["detectors"][det]["vus_pr"] for k in scored_ids], dtype=float
        )
        pr_vals = np.array(
            [per_series[k]["detectors"][det]["pr_auc"] for k in scored_ids], dtype=float
        )
        pages_12 = np.array(
            [per_series[k]["detectors"][det]["budgeted_alerts_fired"] for k in all_ids],
            dtype=float,
        )
        rf1_12 = np.array(
            [per_series[k]["detectors"][det]["budgeted_range_f1"] for k in all_ids], dtype=float
        )
        rf1_9 = np.array(
            [per_series[k]["detectors"][det]["budgeted_range_f1"] for k in scored_ids],
            dtype=float,
        )
        det_events = sum(
            per_series[k]["detectors"][det]["budgeted_events_detected"] for k in all_ids
        )
        miss_events = sum(
            per_series[k]["detectors"][det]["budgeted_events_missed"] for k in all_ids
        )
        summary[det] = {
            "vus_pr_mean_9_scored": float(vus_vals.mean()),
            "pr_auc_mean_9_scored": float(pr_vals.mean()),
            "budgeted_pages_total_12": int(pages_12.sum()),
            "budgeted_events_detected": int(det_events),
            "budgeted_events_total": int(det_events + miss_events),
            "budgeted_range_f1_mean_12": float(rf1_12.mean()),
            "budgeted_range_f1_mean_9_scored": float(rf1_9.mean()),
        }

    no_skill_means = np.array(
        [float(np.mean(no_skill_draws_by_seed[s])) for s in DEFAULT_NO_SKILL_SEEDS], dtype=float
    )
    no_skill_band = {
        "n_seeds": len(DEFAULT_NO_SKILL_SEEDS),
        "vus_pr_mean": float(no_skill_means.mean()),
        "vus_pr_p2_5": float(np.percentile(no_skill_means, 2.5)),
        "vus_pr_p97_5": float(np.percentile(no_skill_means, 97.5)),
    }

    def _arr(det: str, ids: list[str], field: str) -> np.ndarray:
        return np.array([per_series[k]["detectors"][det][field] for k in ids], dtype=float)

    paired_bootstrap = {
        "ensemble_vs_seasonal_naive_vus_pr_9": paired_series_bootstrap(
            _arr("ensemble+rolling", scored_ids, "vus_pr"),
            _arr("seasonal_naive_residual", scored_ids, "vus_pr"),
            agg="mean",
            n_boot=n_boot,
            seed=config.seed,
        ),
        "ensemble_vs_if_rolling_vus_pr_9": paired_series_bootstrap(
            _arr("ensemble+rolling", scored_ids, "vus_pr"),
            _arr("isolation_forest+rolling", scored_ids, "vus_pr"),
            agg="mean",
            n_boot=n_boot,
            seed=config.seed,
        ),
        "if_residual_vs_seasonal_naive_vus_pr_9": paired_series_bootstrap(
            _arr("isolation_forest+rolling_residual", scored_ids, "vus_pr"),
            _arr("seasonal_naive_residual", scored_ids, "vus_pr"),
            agg="mean",
            n_boot=n_boot,
            seed=config.seed,
        ),
        "ensemble_vs_seasonal_naive_budgeted_pages_12": paired_series_bootstrap(
            _arr("ensemble+rolling", all_ids, "budgeted_alerts_fired"),
            _arr("seasonal_naive_residual", all_ids, "budgeted_alerts_fired"),
            agg="sum",
            n_boot=n_boot,
            seed=config.seed,
        ),
        "ensemble_vs_seasonal_naive_budgeted_range_f1_12": paired_series_bootstrap(
            _arr("ensemble+rolling", all_ids, "budgeted_range_f1"),
            _arr("seasonal_naive_residual", all_ids, "budgeted_range_f1"),
            agg="mean",
            n_boot=n_boot,
            seed=config.seed,
        ),
        "ensemble_vs_seasonal_naive_budgeted_range_f1_9": paired_series_bootstrap(
            _arr("ensemble+rolling", scored_ids, "budgeted_range_f1"),
            _arr("seasonal_naive_residual", scored_ids, "budgeted_range_f1"),
            agg="mean",
            n_boot=n_boot,
            seed=config.seed,
        ),
    }

    data_root = Path(config.data_dir)
    if not data_root.is_absolute():
        data_root = PROJECT_ROOT / data_root
    labels_path = data_root / "nab" / "combined_windows.json"
    params_path = PROJECT_ROOT / "params.yaml"
    payload: dict[str, Any] = {
        "generated_by": "uv run python -m anomaly_detection.cli nab-vus",
        "definition": {
            "metric": "VUS-PR (Paparrizos et al. 2022 definition, reimplemented)",
            "max_buffer": int(max_buffer),
            "buffer_step": int(buffer_step),
            "n_thresholds": int(n_thresholds),
            "univariate_baseline": (
                "seasonal_naive_residual: causal daily lag r[t] = x[t] - x[t - P] "
                "(P = round(24h / step_ns)), standardized by train-only median and MAD"
            ),
            "bootstrap": (
                f"paired series-level nonparametric bootstrap ({n_boot} resamples, "
                f"seed={config.seed}, percentile 2.5/97.5)"
            ),
        },
        "inputs_sha256": {
            "params.yaml": _sha256_file(params_path) if params_path.exists() else None,
            "combined_windows.json": _sha256_file(labels_path) if labels_path.exists() else None,
        },
        "n_series_all": len(all_ids),
        "n_series_scored": len(scored_ids),
        "scored_series": scored_ids,
        "no_skill_16_seed_band": no_skill_band,
        "summary": summary,
        "paired_bootstrap": paired_bootstrap,
        "per_series": per_series,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload
