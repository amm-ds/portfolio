"""Build reports/nab_v2/headline.json and v2 Plotly figures from committed artifacts.

Reads committed JSON artifacts only (never imports ``nab_corpus`` loaders or reads
``data/``). Reuses :func:`anomaly_detection.nab_vus.paired_series_bootstrap`
read-only for post-hoc decomposition intervals. Every numeric copy string passes
through a single formatter using real U+2212 minus signs.
"""

import json
from pathlib import Path
from typing import Any

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from portfolio_core.io import sha256_of
from portfolio_core.plotting import apply_theme, save_json

from anomaly_detection.config import PROJECT_ROOT, V1_ARCHIVE_SUBDIR, AnomalyConfig
from anomaly_detection.nab_vus import paired_series_bootstrap

MINUS = "\u2212"
REPO_ROOT = PROJECT_ROOT.parent.parent

FAMILIES_ORDER: tuple[str, ...] = (
    "realAWSCloudwatch",
    "realTweets",
    "realAdExchange",
    "artificialWithAnomaly",
    "artificialNoAnomaly",
    "realKnownCause",
    "realTraffic",
)

FAMILY_SHORT_LABELS: dict[str, str] = {
    "realAWSCloudwatch": "AWS",
    "realTweets": "Tweets",
    "realAdExchange": "AdExchange",
    "artificialWithAnomaly": "ArtWithAnom",
    "artificialNoAnomaly": "ArtNoAnom",
    "realKnownCause": "KnownCause",
    "realTraffic": "Traffic",
}

PROFILES_ORDER: tuple[str, ...] = (
    "standard",
    "reward_low_FP_rate",
    "reward_low_FN_rate",
)

ARMS_ORDER: tuple[str, ...] = (
    "c0_v1port",
    "c0_with_champion_paging",
    "champion",
    "b_if",
    "b_sn",
)


def fmt_num(value: float, decimals: int = 3, *, signed: bool = False) -> str:
    """Format ``value`` to ``decimals`` places with real U+2212 minus signs."""
    rounded = round(float(value), decimals)
    if rounded == 0.0:
        rounded = 0.0
    mag = f"{abs(rounded):.{decimals}f}"
    if rounded < 0.0:
        return f"{MINUS}{mag}"
    if signed:
        return f"+{mag}"
    return mag


def fmt_int(value: int) -> str:
    """Format an integer with thousands separator and real U+2212 minus sign."""
    if value < 0:
        return f"{MINUS}{abs(int(value)):,}"
    return f"{int(value):,}"


def _read_json(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _repo_rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _copy_label(verdict: dict[str, Any]) -> str:
    if bool(verdict["all_pass"]):
        return "improvement"
    gates = verdict["gates"]
    if bool(gates["G2"]["pass"]) and bool(gates["G3"]["pass"]) and bool(gates["G6"]["pass"]):
        return "mixed"
    return "negative_result"


def _post_hoc_contrast(
    scores_a: dict[str, dict[str, Any]],
    scores_b: dict[str, dict[str, Any]],
    *,
    n_boot: int,
    seed: int,
) -> dict[str, dict[str, Any]]:
    """Compute post-hoc paired series bootstrap contrasts for ``a - b``."""
    all_keys = sorted(scores_a.keys())
    win_keys = [k for k in all_keys if int(scores_a[k]["n_windows"]) > 0]

    def _boot(keys: list[str], field: str, decimals: int) -> dict[str, Any]:
        arr_a = np.array([float(scores_a[k][field]) for k in keys], dtype=float)
        arr_b = np.array([float(scores_b[k][field]) for k in keys], dtype=float)
        res = paired_series_bootstrap(arr_a, arr_b, agg="mean", n_boot=n_boot, seed=seed)
        return {
            "delta": fmt_num(float(res["point"]), decimals, signed=True),
            "ci95": [
                fmt_num(float(res["ci95"][0]), decimals, signed=True),
                fmt_num(float(res["ci95"][1]), decimals, signed=True),
            ],
        }

    return {
        "F": _boot(win_keys, "range_f1", 3),
        "recall": _boot(win_keys, "range_recall", 3),
        "precision": _boot(win_keys, "range_precision", 3),
        "fp_per_week": _boot(all_keys, "false_pages_per_week", 2),
    }


def _count_series_directions(
    champ_scores: dict[str, dict[str, Any]],
    c0_scores: dict[str, dict[str, Any]],
) -> tuple[list[int], list[int]]:
    """Count per-series VUS-PR (up, down) and recall (down, up, tie) on windowed series."""
    win_keys = sorted(k for k in champ_scores if int(champ_scores[k]["n_windows"]) > 0)
    vus_up = 0
    vus_down = 0
    rec_down = 0
    rec_up = 0
    rec_tie = 0
    for k in win_keys:
        v_diff = float(champ_scores[k]["vus_pr"]) - float(c0_scores[k]["vus_pr"])
        if v_diff > 0.0:
            vus_up += 1
        elif v_diff < 0.0:
            vus_down += 1
        r_diff = float(champ_scores[k]["range_recall"]) - float(c0_scores[k]["range_recall"])
        if r_diff < -1e-12:
            rec_down += 1
        elif r_diff > 1e-12:
            rec_up += 1
        else:
            rec_tie += 1
    return [vus_up, vus_down], [rec_down, rec_up, rec_tie]


def _format_arm_row(row: dict[str, Any]) -> dict[str, Any]:
    vus_raw = row.get("VUS")
    return {
        "F": fmt_num(float(row["F"]), 3),
        "precision": fmt_num(float(row["precision"]), 3),
        "recall": fmt_num(float(row["recall"]), 3),
        "fp_per_week": fmt_num(float(row["FP_per_week"]), 2),
        "vus_pr": None if vus_raw is None else fmt_num(float(vus_raw), 3),
        "pages": int(row["pages"]),
        "false_pages": int(row["false_pages"]),
        "detected": int(row["detected"]),
        "windows": int(row["windows"]),
        "outside_share_pct": fmt_num(100.0 * float(row["outside_share"]), 1),
    }


def _build_previous_v1(archive_dir: Path) -> tuple[dict[str, Any], list[Path]]:
    """Extract key archived v1 values and return their file paths for hashing."""
    files = [
        archive_dir / "nab_metrics.json",
        archive_dir / "nab_sweep.json",
        archive_dir / "nab_page_analysis.json",
        archive_dir / "nab_ensemble_bootstrap.json",
        archive_dir / "nab_official_score.json",
        archive_dir / "nab_vus_pr.json",
        archive_dir / "nab_tune.json",
        archive_dir / "nab_refinement.json",
    ]
    present = [p for p in files if p.exists()]
    values: dict[str, dict[str, str]] = {}

    metrics_path = archive_dir / "nab_metrics.json"
    if metrics_path.exists():
        m = _read_json(metrics_path)
        overall = m["overall"]
        ci = m["pa_k_2_precision_interval"]
        values["raw_alerts"] = {
            "value": fmt_int(int(overall["alerts_fired"])),
            "source": f"{_repo_rel(metrics_path)} -> overall.alerts_fired",
        }
        values["range_precision"] = {
            "value": fmt_num(float(overall["pa_k_2"]["range_precision"]), 3),
            "source": f"{_repo_rel(metrics_path)} -> overall.pa_k_2.range_precision",
        }
        values["range_precision_ci95_lo"] = {
            "value": fmt_num(float(ci["lo"]), 3),
            "source": f"{_repo_rel(metrics_path)} -> pa_k_2_precision_interval.lo",
        }
        values["range_precision_ci95_hi"] = {
            "value": fmt_num(float(ci["hi"]), 3),
            "source": f"{_repo_rel(metrics_path)} -> pa_k_2_precision_interval.hi",
        }

    official_path = archive_dir / "nab_official_score.json"
    if official_path.exists():
        o = _read_json(official_path)["profiles"]
        for prof in PROFILES_ORDER:
            values[f"official_{prof}"] = {
                "value": fmt_num(float(o[prof]["score"]), 2),
                "source": f"{_repo_rel(official_path)} -> profiles.{prof}.score",
            }

    boot_path = archive_dir / "nab_ensemble_bootstrap.json"
    if boot_path.exists():
        b = _read_json(boot_path)
        f1_12 = b["delta_range_f1_12_series"]
        values["ensemble_if_f1"] = {
            "value": fmt_num(float(f1_12["if_mean"]), 3),
            "source": f"{_repo_rel(boot_path)} -> delta_range_f1_12_series.if_mean",
        }
        values["ensemble_f1"] = {
            "value": fmt_num(float(f1_12["ensemble_mean"]), 3),
            "source": f"{_repo_rel(boot_path)} -> delta_range_f1_12_series.ensemble_mean",
        }

    return {"source_dir": f"reports/{V1_ARCHIVE_SUBDIR}", "values": values}, present


def build_headline(config: AnomalyConfig) -> dict[str, Any]:
    """Assemble the complete ``headline.json`` payload from committed artifacts."""
    v2_dir = config.nab_v2_reports_path
    manifests_dir = config.nab_v2_split_path.parent
    archive_dir = config.reports_path / V1_ARCHIVE_SUBDIR

    paths = {
        "sealed_verdict": v2_dir / "sealed_verdict.json",
        "sealed_scores": v2_dir / "sealed_scores.json",
        "nab_official_v2": v2_dir / "nab_official_v2.json",
        "tsbad_external": v2_dir / "tsbad_external.json",
        "champion_manifest": v2_dir / "champion_manifest.json",
        "dev_selection": v2_dir / "dev_selection.json",
        "dev_baselines": v2_dir / "dev_baselines.json",
        "dev_cv": v2_dir / "dev_cv.json",
        "dev_run_log": v2_dir / "dev_run_log.json",
        "sealed_read_log": v2_dir / "sealed_read_log.json",
        "tsbad_read_log": v2_dir / "tsbad_read_log.json",
        "split_manifest": config.nab_v2_split_path,
        "tsbad_manifest": manifests_dir / "tsbad_u_eva.json",
    }

    verdict = _read_json(paths["sealed_verdict"])
    scores = _read_json(paths["sealed_scores"])
    official = _read_json(paths["nab_official_v2"])
    tsbad = _read_json(paths["tsbad_external"])
    champ_manifest = _read_json(paths["champion_manifest"])
    dev_baselines = _read_json(paths["dev_baselines"])
    dev_cv = _read_json(paths["dev_cv"])
    dev_run_log = _read_json(paths["dev_run_log"])
    sealed_read_log = _read_json(paths["sealed_read_log"])
    tsbad_read_log = _read_json(paths["tsbad_read_log"])

    prev_v1, v1_files = _build_previous_v1(archive_dir)

    source_paths = [*paths.values(), *v1_files]
    sources = {_repo_rel(p): sha256_of(p) for p in source_paths if p.exists()}

    gates_in = verdict["gates"]
    g2, g3, g4, g5, g6 = (gates_in[k] for k in ("G2", "G3", "G4", "G5", "G6"))
    all_pass = bool(verdict["all_pass"])

    aggs = verdict["aggregates"]
    champ_agg = aggs["champion"]
    c0p_agg = aggs["c0_with_champion_paging"]
    c0_agg = aggs["c0_v1port"]

    delta_f_total = float(champ_agg["F"]) - float(c0_agg["F"])
    delta_f_paging = float(c0p_agg["F"]) - float(c0_agg["F"])
    paging_share_pct = 100.0 * delta_f_paging / delta_f_total if delta_f_total != 0.0 else 0.0

    n_boot = int(verdict["interval"]["n_boot"])
    boot_seed = int(verdict["interval"]["seed"])
    champ_minus_c0p = _post_hoc_contrast(
        scores["champion"], scores["c0_with_champion_paging"], n_boot=n_boot, seed=boot_seed
    )
    c0p_minus_c0 = _post_hoc_contrast(
        scores["c0_with_champion_paging"], scores["c0_v1port"], n_boot=n_boot, seed=boot_seed
    )

    vus_up_down, rec_down_up_tie = _count_series_directions(scores["champion"], scores["c0_v1port"])
    rng_reported = verdict["reported_not_gated"]
    win_boot = rng_reported["window_level_recall_bootstrap"]
    fam_boot = rng_reported["family_stratified_bootstrap"]

    per_family_out: dict[str, dict[str, Any]] = {}
    for fam in FAMILIES_ORDER:
        fam_in = rng_reported["per_family"][fam]
        per_family_out[fam] = {arm: _format_arm_row(fam_in[arm]) for arm in ARMS_ORDER}

    official_out: dict[str, dict[str, list[str]]] = {"a": {}, "b": {}}
    for variant in ("a", "b"):
        for arm in ("champion", "c0_v1port", "b_if", "b_sn"):
            arm_data = official[variant][arm]
            official_out[variant][arm] = [
                fmt_num(float(arm_data[p]["score"]), 2) for p in PROFILES_ORDER
            ]

    ts_full = tsbad["paired_bootstrap_full"]
    ts_span = tsbad["paired_bootstrap_scored_span"]
    per_ds_out = {
        ds: {
            "n": int(row["n_files"]),
            "champion": fmt_num(float(row["champion_mean_vus_pr"]), 3),
            "c0": fmt_num(float(row["c0_mean_vus_pr"]), 3),
            "delta": fmt_num(float(row["delta"]), 3, signed=True),
        }
        for ds, row in sorted(tsbad["per_dataset"].items())
    }

    dev_events = dev_run_log["events"]
    dev_started = sum(1 for e in dev_events if e.get("event") == "started")
    dev_completed = sum(1 for e in dev_events if e.get("event") == "completed")
    sealed_reads = sum(1 for e in sealed_read_log["events"] if e.get("event") == "started")
    tsbad_reads = sum(1 for e in tsbad_read_log["events"] if e.get("event") == "started")

    return {
        "schema_version": 1,
        "protocol_id": "nab_v2",
        "generated_by": "nab-v2-report",
        "sources": sources,
        "verdict": {
            "all_pass": all_pass,
            "headline_claim_machine": str(verdict["headline_claim"]),
            "copy_label": _copy_label(verdict),
            "improvement_claim": all_pass,
            "gates": {
                "G1": {"pass": bool(gates_in["G1"]["pass"])},
                "G2": {
                    "pass": bool(g2["pass"]),
                    "champion": fmt_num(float(g2["champion"]), 3),
                    "comparator": fmt_num(float(g2["comparator"]), 3),
                    "delta": fmt_num(float(g2["delta"]), 3, signed=True),
                    "ci95": [
                        fmt_num(float(g2["ci95"][0]), 3, signed=True),
                        fmt_num(float(g2["ci95"][1]), 3, signed=True),
                    ],
                },
                "G3": {
                    "pass": bool(g3["pass"]),
                    "champion": fmt_num(float(g3["champion"]), 2),
                    "comparator": fmt_num(float(g3["comparator"]), 2),
                    "delta": fmt_num(float(g3["delta"]), 2, signed=True),
                    "ci95": [
                        fmt_num(float(g3["ci95"][0]), 2, signed=True),
                        fmt_num(float(g3["ci95"][1]), 2, signed=True),
                    ],
                },
                "G4": {
                    "pass": bool(g4["pass"]),
                    "champion": fmt_num(float(g4["champion"]), 3),
                    "comparator": fmt_num(float(g4["comparator"]), 3),
                    "delta": fmt_num(float(g4["delta"]), 3, signed=True),
                    "ci95": [
                        fmt_num(float(g4["ci95"][0]), 3, signed=True),
                        fmt_num(float(g4["ci95"][1]), 3, signed=True),
                    ],
                    "margin": fmt_num(-0.05, 2, signed=True),
                },
                "G5": {
                    "pass": bool(g5["pass"]),
                    "champion": fmt_num(float(g5["champion"]), 3),
                    "comparator": fmt_num(float(g5["comparator"]), 3),
                    "delta": fmt_num(float(g5["delta"]), 3, signed=True),
                    "ci95": [
                        fmt_num(float(g5["ci95"][0]), 3, signed=True),
                        fmt_num(float(g5["ci95"][1]), 3, signed=True),
                    ],
                    "margin": fmt_num(-0.02, 2, signed=True),
                },
                "G6": {
                    "pass": bool(g6["pass"]),
                    "champion": fmt_num(float(g6["champion"]), 3),
                    "random_p97_5": fmt_num(float(g6["random_band"]["p97_5"]), 3),
                    "random_mean": fmt_num(float(g6["random_band"]["mean"]), 3),
                },
            },
        },
        "counts": {
            "series_sealed": int(verdict["n"]["series_sealed"]),
            "series_with_windows": int(verdict["n"]["series_with_windows"]),
            "windows": int(verdict["n"]["windows_kept"]),
            "pages": {arm: int(aggs[arm]["pages"]) for arm in ARMS_ORDER},
            "false_pages": {arm: int(aggs[arm]["false_pages"]) for arm in ARMS_ORDER},
            "windows_detected": {arm: int(aggs[arm]["detected"]) for arm in ARMS_ORDER},
            "outside_share_pct": {
                arm: fmt_num(100.0 * float(aggs[arm]["outside_share"]), 1) for arm in ARMS_ORDER
            },
        },
        "arms": {arm: _format_arm_row(aggs[arm]) for arm in ARMS_ORDER},
        "decomposition": {
            "c0_with_champion_paging": {
                "F": fmt_num(float(c0p_agg["F"]), 3),
                "precision": fmt_num(float(c0p_agg["precision"]), 3),
                "recall": fmt_num(float(c0p_agg["recall"]), 3),
                "fp_per_week": fmt_num(float(c0p_agg["FP_per_week"]), 2),
            },
            "paging_share_of_delta_F_pct": fmt_num(paging_share_pct, 0),
            "post_hoc_paired_bootstrap": {
                "note": (
                    f"post hoc, reported not gated; {n_boot:,} draws, seed {boot_seed}, "
                    "from sealed_scores.json"
                ),
                "champion_minus_c0p": champ_minus_c0p,
                "c0p_minus_c0": c0p_minus_c0,
            },
            "dev_contrast": {
                "champion_F": fmt_num(float(champ_manifest["selection"]["dev_aggregate"]["F"]), 3),
                "c0p_F": fmt_num(
                    float(dev_baselines["c0_with_champion_paging"]["aggregate"]["F"]), 3
                ),
                "c0_F": fmt_num(float(champ_manifest["selection"]["g0"]["c0_F"]), 3),
            },
        },
        "sensitivity": {
            "vus_median_delta": fmt_num(
                float(rng_reported["wilcoxon"]["vus_pr"]["median_delta"]), 3, signed=True
            ),
            "vus_series_up_down": vus_up_down,
            "recall_series_down_up_tie": rec_down_up_tie,
            "window_recall": {
                "delta": fmt_num(float(win_boot["delta"]), 3, signed=True),
                "ci95": [
                    fmt_num(float(win_boot["ci95"][0]), 3, signed=True),
                    fmt_num(float(win_boot["ci95"][1]), 3, signed=True),
                ],
            },
            "family_stratified_bootstrap": {
                "range_f1_ci95": [
                    fmt_num(float(fam_boot["range_f1"]["ci95"][0]), 3, signed=True),
                    fmt_num(float(fam_boot["range_f1"]["ci95"][1]), 3, signed=True),
                ],
                "false_pages_per_week_ci95": [
                    fmt_num(float(fam_boot["false_pages_per_week"]["ci95"][0]), 2, signed=True),
                    fmt_num(float(fam_boot["false_pages_per_week"]["ci95"][1]), 2, signed=True),
                ],
            },
        },
        "per_family": per_family_out,
        "nab_official_v2": official_out,
        "phase_d": {
            "n_files": int(tsbad["n_files"]),
            "failures": len(tsbad["failures"]),
            "champion": fmt_num(float(ts_full["champion"]), 4),
            "c0": fmt_num(float(ts_full["comparator"]), 4),
            "delta": fmt_num(float(ts_full["delta"]), 3, signed=True),
            "ci95": [
                fmt_num(float(ts_full["ci95"][0]), 3, signed=True),
                fmt_num(float(ts_full["ci95"][1]), 3, signed=True),
            ],
            "scored_span": {
                "n_files": int(ts_span["n_series"]),
                "champion": fmt_num(float(ts_span["champion"]), 4),
                "c0": fmt_num(float(ts_span["comparator"]), 4),
                "delta": fmt_num(float(ts_span["delta"]), 3, signed=True),
                "ci95": [
                    fmt_num(float(ts_span["ci95"][0]), 3, signed=True),
                    fmt_num(float(ts_span["ci95"][1]), 3, signed=True),
                ],
            },
            "per_dataset": per_ds_out,
        },
        "disclosures": {
            "configs_per_run": int(champ_manifest["selection"]["configs_evaluated"]),
            "dev_runs_started": dev_started,
            "dev_runs_completed": dev_completed,
            "rule_revision": "R-S3-1",
            "cv_optimism": fmt_num(float(dev_cv["optimism_mean"]), 3, signed=True),
            "sealed_reads": sealed_reads,
            "phase_d_reads": tsbad_reads,
            "scoring_core_sha256": str(champ_manifest["scoring_core_sha256"]),
        },
        "previous_runs": {"nab_v1": prev_v1},
    }


def build_gates_figure(verdict: dict[str, Any]) -> go.Figure:
    """Two-panel forest plot for G2, G4, G5 (left, unitless) and G3 (right, FP/week)."""
    gates = verdict["gates"]
    ok_color = "#34d399"
    fail_color = "#fb7185"

    fig = make_subplots(
        rows=1,
        cols=2,
        column_widths=[0.62, 0.38],
        horizontal_spacing=0.18,
        subplot_titles=(
            "Unitless gates (n = 40 series with windows)",
            "False pages / series-week (n = 46)",
        ),
    )

    left_rows = [
        ("G5", "G5: VUS-PR<br>(margin \u22120.02)", -0.02),
        ("G4", "G4: Range recall<br>(margin \u22120.05)", -0.05),
        ("G2", "G2: Range-F1<br>(primary > 0)", None),
    ]
    for idx, (key, label, margin) in enumerate(left_rows):
        g = gates[key]
        delta = float(g["delta"])
        lo, hi = float(g["ci95"][0]), float(g["ci95"][1])
        passed = bool(g["pass"])
        color = ok_color if passed else fail_color
        status = "PASS" if passed else "FAIL"
        fig.add_trace(
            go.Scatter(
                x=[delta],
                y=[label],
                mode="markers",
                name=f"{key} ({status})",
                marker={"color": color, "size": 11, "symbol": "circle"},
                error_x={
                    "type": "data",
                    "symmetric": False,
                    "array": [hi - delta],
                    "arrayminus": [delta - lo],
                    "color": color,
                    "thickness": 2.5,
                    "width": 6,
                },
                hovertemplate=(
                    f"{key} ({status})<br>"
                    f"\u0394 = {fmt_num(delta, 3, signed=True)} "
                    f"[{fmt_num(lo, 3, signed=True)}, {fmt_num(hi, 3, signed=True)}]"
                    "<extra></extra>"
                ),
                showlegend=False,
            ),
            row=1,
            col=1,
        )
        if margin is not None:
            fig.add_shape(
                type="line",
                x0=margin,
                x1=margin,
                y0=idx - 0.34,
                y1=idx + 0.34,
                xref="x",
                yref="y",
                line={"color": "#fbbf24", "width": 2, "dash": "dash"},
            )

    # Zero reference line on left panel
    fig.add_shape(
        type="line",
        x0=0.0,
        x1=0.0,
        y0=-0.5,
        y1=2.5,
        xref="x",
        yref="y",
        line={"color": "#94a3b8", "width": 1.5, "dash": "dot"},
    )

    g3 = gates["G3"]
    g3_delta = float(g3["delta"])
    g3_lo, g3_hi = float(g3["ci95"][0]), float(g3["ci95"][1])
    g3_passed = bool(g3["pass"])
    g3_color = ok_color if g3_passed else fail_color
    g3_status = "PASS" if g3_passed else "FAIL"

    fig.add_trace(
        go.Scatter(
            x=[g3_delta],
            y=["G3: False pages<br>/ series-week (\u2264 0)"],
            mode="markers",
            name=f"G3 ({g3_status})",
            marker={"color": g3_color, "size": 11, "symbol": "circle"},
            error_x={
                "type": "data",
                "symmetric": False,
                "array": [g3_hi - g3_delta],
                "arrayminus": [g3_delta - g3_lo],
                "color": g3_color,
                "thickness": 2.5,
                "width": 6,
            },
            hovertemplate=(
                f"G3 ({g3_status})<br>"
                f"\u0394 = {fmt_num(g3_delta, 2, signed=True)} "
                f"[{fmt_num(g3_lo, 2, signed=True)}, {fmt_num(g3_hi, 2, signed=True)}]"
                "<extra></extra>"
            ),
            showlegend=False,
        ),
        row=1,
        col=2,
    )
    # Zero reference line on right panel
    fig.add_shape(
        type="line",
        x0=0.0,
        x1=0.0,
        y0=-0.5,
        y1=0.5,
        xref="x2",
        yref="y2",
        line={"color": "#94a3b8", "width": 1.5, "dash": "dot"},
    )

    # Legend swatch entries (pass, fail, non-inferiority margin)
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            name="Gate PASS",
            marker={"color": ok_color, "size": 9},
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            name="Gate FAIL",
            marker={"color": fail_color, "size": 9},
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="lines",
            name="Non-inferiority margin",
            line={"color": "#fbbf24", "width": 2, "dash": "dash"},
        ),
        row=1,
        col=1,
    )

    fig.update_xaxes(title_text="Champion \u2212 C0 (95% CI)", row=1, col=1)
    fig.update_xaxes(title_text="Champion \u2212 C0, false pages per series-week", row=1, col=2)
    fig.update_yaxes(title_text="Pre-registered gate", row=1, col=1)
    fig.update_yaxes(title_text="", row=1, col=2)
    fig.update_layout(
        title="Sealed NAB v2 gate outcomes (paired bootstrap, 2,000 resamples)",
        height=380,
        legend={"orientation": "h", "y": -0.24, "x": 0.5, "xanchor": "center"},
        margin={"t": 72, "b": 92, "l": 150, "r": 30},
    )
    return apply_theme(fig)


def build_pages_by_family_figure(verdict: dict[str, Any]) -> go.Figure:
    """Grouped stacked bars of inside-window vs outside-window pages across 7 families."""
    per_family = verdict["reported_not_gated"]["per_family"]
    x_labels = [FAMILY_SHORT_LABELS[f] for f in FAMILIES_ORDER]

    arm_specs = [
        ("c0_v1port", "C0 (v1-port)", "#38bdf8", "#f43f5e"),
        ("c0_with_champion_paging", "C0+P (causal paging)", "#22d3ee", "#fb923c"),
        ("champion", "Champion (SubIF + paging)", "#34d399", "#fbbf24"),
    ]

    fig = go.Figure()
    for arm_key, arm_label, inside_color, outside_color in arm_specs:
        inside = [
            int(per_family[fam][arm_key]["pages"]) - int(per_family[fam][arm_key]["false_pages"])
            for fam in FAMILIES_ORDER
        ]
        outside = [int(per_family[fam][arm_key]["false_pages"]) for fam in FAMILIES_ORDER]
        totals = [int(per_family[fam][arm_key]["pages"]) for fam in FAMILIES_ORDER]
        detected = [int(per_family[fam][arm_key]["detected"]) for fam in FAMILIES_ORDER]
        windows = [int(per_family[fam][arm_key]["windows"]) for fam in FAMILIES_ORDER]
        custom = list(zip(totals, detected, windows, strict=True))

        fig.add_trace(
            go.Bar(
                name=f"{arm_label}: inside windows",
                x=x_labels,
                y=inside,
                offsetgroup=arm_key,
                marker={"color": inside_color},
                customdata=custom,
                hovertemplate=(
                    f"{arm_label}<br>%{{x}}<br>"
                    "Inside windows: %{y} of %{customdata[0]} pages<br>"
                    "Windows detected: %{customdata[1]}/%{customdata[2]}"
                    "<extra></extra>"
                ),
            )
        )
        fig.add_trace(
            go.Bar(
                name=f"{arm_label}: outside windows",
                x=x_labels,
                y=outside,
                base=inside,
                offsetgroup=arm_key,
                marker={"color": outside_color, "pattern": {"shape": "/"}},
                customdata=custom,
                hovertemplate=(
                    f"{arm_label}<br>%{{x}}<br>"
                    "Outside windows (false pages): %{y} of %{customdata[0]} pages<br>"
                    "Windows detected: %{customdata[1]}/%{customdata[2]}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title="Sealed NAB v2 pages by family (inside vs outside labelled windows)",
        barmode="group",
        xaxis_title="NAB series family (46 sealed series)",
        yaxis_title="Pages on sealed series",
        height=440,
        legend={"orientation": "h", "y": -0.25, "x": 0.5, "xanchor": "center"},
        margin={"t": 68, "b": 120, "l": 70, "r": 24},
    )
    return apply_theme(fig)


def run_nab_v2_report(config: AnomalyConfig) -> dict[str, Any]:
    """Generate ``reports/nab_v2/headline.json`` and the two v2 Plotly figures."""
    headline = build_headline(config)
    headline_path = config.nab_v2_reports_path / "headline.json"
    headline_path.parent.mkdir(parents=True, exist_ok=True)
    headline_path.write_text(
        json.dumps(headline, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )

    verdict = _read_json(config.nab_v2_reports_path / "sealed_verdict.json")
    config.figures_dir.mkdir(parents=True, exist_ok=True)
    save_json(build_gates_figure(verdict), config.figures_dir / "nab_v2_gates.json")
    save_json(
        build_pages_by_family_figure(verdict),
        config.figures_dir / "nab_v2_pages_by_family.json",
    )
    return headline
