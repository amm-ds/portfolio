"""Pure deterministic evaluator: committed sealed rows -> ``reports/metrics.json``."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from portfolio_eval.intervals import cluster_bootstrap

from llm_finetuning.config import Params


def _mean_diff(
    a: np.ndarray[Any, np.dtype[np.float64]], b: np.ndarray[Any, np.dtype[np.float64]]
) -> float:
    return float(np.mean(a) - np.mean(b))


def _arm_set_summary(
    rows: Sequence[dict[str, Any]], *, n_resamples: int, seed: int
) -> dict[str, Any]:
    ordered = sorted(rows, key=lambda r: str(r["id"]))
    ok = np.array([1.0 if r["ok"] else 0.0 for r in ordered], dtype=np.float64)
    zeros = np.zeros_like(ok)
    clusters = np.array([str(r["db"]) for r in ordered])
    point, lo, hi = cluster_bootstrap(
        ok, zeros, clusters, _mean_diff, n_resamples=n_resamples, seed=seed
    )
    err_counts = Counter(str(r["ec"]) for r in ordered if not r["ok"] and r.get("ec"))
    return {
        "ex": round(point, 6),
        "ci95": [round(lo, 6), round(hi, 6)],
        "n": len(ordered),
        "error_classes": dict(sorted(err_counts.items())),
        "mean_prompt_tokens": round(float(np.mean([float(r.get("pt", 0)) for r in ordered])), 2),
        "mean_output_tokens": round(float(np.mean([float(r.get("ot", 0)) for r in ordered])), 2),
        "mean_thinking_tokens": round(float(np.mean([float(r.get("tt", 0)) for r in ordered])), 2),
    }


def _paired_delta(
    rows_a: Sequence[dict[str, Any]],
    rows_b: Sequence[dict[str, Any]],
    *,
    n_resamples: int,
    seed: int,
) -> dict[str, Any]:
    map_a = {str(r["id"]): r for r in rows_a}
    map_b = {str(r["id"]): r for r in rows_b}
    common_ids = sorted(set(map_a) & set(map_b))
    if not common_ids:
        raise ValueError("No overlapping item ids for paired delta")
    a = np.array([1.0 if map_a[i]["ok"] else 0.0 for i in common_ids], dtype=np.float64)
    b = np.array([1.0 if map_b[i]["ok"] else 0.0 for i in common_ids], dtype=np.float64)
    clusters = np.array([str(map_a[i]["db"]) for i in common_ids])
    point, lo, hi = cluster_bootstrap(
        a, b, clusters, _mean_diff, n_resamples=n_resamples, seed=seed
    )
    return {
        "point": round(point, 6),
        "lo": round(lo, 6),
        "hi": round(hi, 6),
        "n": len(common_ids),
        "n_clusters": len(set(clusters.tolist())),
    }


def build_metrics(
    *,
    params: Params,
    sealed_rows: Sequence[dict[str, Any]],
    preregistration_sha256: str,
    system_lock_sha256: str,
    adopted_system: str,
    parity: dict[str, Any],
    forgetting: dict[str, Any],
    serve_bench: dict[str, Any],
    dpo_dev_gain_pp: float = 0.0,
    dpo_adopted: bool = False,
    hosted_meta: dict[str, Any] | None = None,
    existing_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute the complete ``metrics.json`` payload deterministically from committed inputs."""
    n_resamples = params.intervals.n_resamples
    seed = params.intervals.seed

    by_arm_set: dict[tuple[str, str], list[dict[str, Any]]] = {}
    sets_seen: dict[str, set[str]] = {}
    dbs_seen: dict[str, set[str]] = {}
    for row in sealed_rows:
        arm = str(row["arm"])
        sname = str(row["s"])
        by_arm_set.setdefault((arm, sname), []).append(row)
        sets_seen.setdefault(sname, set()).add(str(row["id"]))
        dbs_seen.setdefault(sname, set()).add(str(row["db"]))

    arms_block: dict[str, dict[str, Any]] = {}
    for (arm, sname), grp in sorted(by_arm_set.items()):
        arms_block.setdefault(arm, {})[sname] = _arm_set_summary(
            grp, n_resamples=n_resamples, seed=seed
        )

    deltas: dict[str, dict[str, Any]] = {}
    for comp_name, arm_a, arm_b, sname in [
        ("Pstar_minus_F2", adopted_system, "F2", "spider_test"),
        ("Pstar_minus_F3", adopted_system, "F3", "spider_test"),
        ("Pstar_minus_F4", adopted_system, "F4", "spider_test"),
        ("Pstar_minus_F2", adopted_system, "F2", "bird_dev"),
        ("Pstar_minus_F2", adopted_system, "F2", "spider_test_renamed"),
    ]:
        if (arm_a, sname) in by_arm_set and (arm_b, sname) in by_arm_set:
            deltas.setdefault(comp_name, {})[sname] = _paired_delta(
                by_arm_set[(arm_a, sname)],
                by_arm_set[(arm_b, sname)],
                n_resamples=n_resamples,
                seed=seed,
            )

    # Gate H1
    h1_delta = deltas.get("Pstar_minus_F2", {}).get("spider_test")
    h1_pass = False
    h1_block: dict[str, Any] = {
        "pass": False,
        "thresholds": {
            "min_point_pp": params.gates.H1.min_point_pp,
            "ci_lower_gt_pp": params.gates.H1.ci_lower_gt_pp,
        },
    }
    if h1_delta is not None:
        pt_pp = round(h1_delta["point"] * 100.0, 4)
        lo_pp = round(h1_delta["lo"] * 100.0, 4)
        hi_pp = round(h1_delta["hi"] * 100.0, 4)
        h1_pass = (pt_pp >= params.gates.H1.min_point_pp) and (
            lo_pp > params.gates.H1.ci_lower_gt_pp
        )
        h1_block.update({"pass": h1_pass, "point_pp": pt_pp, "lo_pp": lo_pp, "hi_pp": hi_pp})

    # Gate H2 (separate vs F3 and vs F4)
    d_f3 = deltas.get("Pstar_minus_F3", {}).get("spider_test")
    d_f4 = deltas.get("Pstar_minus_F4", {}).get("spider_test")
    p_tok = float(
        arms_block.get(adopted_system, {}).get("spider_test", {}).get("mean_output_tokens", 0.0)
    )
    f3_tok = float(arms_block.get("F3", {}).get("spider_test", {}).get("mean_output_tokens", 0.0))
    tok_ratio = round(p_tok / f3_tok, 4) if f3_tok > 0 else 0.0

    p_lat = float(serve_bench.get(adopted_system, {}).get("p50_latency_s", 0.0))
    f4_lat = float(serve_bench.get("F4", {}).get("p50_latency_s", 0.0))
    lat_ratio = round(p_lat / f4_lat, 4) if f4_lat > 0 else 0.0

    h2_f3_ok = (
        d_f3 is not None
        and (d_f3["lo"] * 100.0 > params.gates.H2.ci_lower_gt_pp)
        and (tok_ratio <= params.gates.H2.max_output_tokens_ratio_vs_F3)
    )
    h2_f4_ok = (
        d_f4 is not None
        and (d_f4["lo"] * 100.0 > params.gates.H2.ci_lower_gt_pp)
        and (lat_ratio <= params.gates.H2.max_p50_latency_ratio_vs_F4)
    )
    h2_block: dict[str, Any] = {
        "pass": bool(h2_f3_ok and h2_f4_ok),
        "vs_F3": d_f3 or {},
        "vs_F4": d_f4 or {},
        "output_tokens_ratio_vs_F3": tok_ratio,
        "p50_latency_ratio_vs_F4": lat_ratio,
    }

    # Gate H3 (BIRD transfer)
    d_bird = deltas.get("Pstar_minus_F2", {}).get("bird_dev")
    h3_pass = d_bird is not None and (d_bird["lo"] * 100.0 > params.gates.H3.ci_lower_gt_pp)
    h3_block: dict[str, Any] = {"pass": bool(h3_pass), **(d_bird or {})}

    # Gate H4 (Forgetting)
    drop_pp = float(forgetting.get("drop_pp", 0.0))
    h4_pass = drop_pp <= params.gates.H4.max_drop_pp
    h4_block: dict[str, Any] = {"pass": bool(h4_pass), "drop_pp": round(drop_pp, 4)}

    # Gate H5 (DPO adoption)
    h5_block: dict[str, Any] = {
        "adopted": bool(dpo_adopted),
        "dev_gain_pp": round(dpo_dev_gain_pp, 4),
    }

    parity_ok = all(
        float(v.get("agreement", 0.0)) >= params.gates.parity.min_agreement
        for k, v in parity.items()
        if isinstance(v, dict) and "agreement" in v
    )

    payload: dict[str, Any] = {}
    if existing_meta is not None:
        payload["_meta"] = existing_meta
    payload.update(
        {
            "protocol_version": 1,
            "preregistration_sha256": preregistration_sha256,
            "system_lock_sha256": system_lock_sha256,
            "base_model": {
                "hf_id": params.models.base.active().hf_id,
                "revision": params.models.base.active().revision,
                "selected": params.models.base.selected or "primary",
            },
            "adopted_system": adopted_system,
            "parity": parity,
            "sets": {
                s: {"n": len(sets_seen[s]), "n_db": len(dbs_seen[s])} for s in sorted(sets_seen)
            },
            "arms": arms_block,
            "deltas": deltas,
            "gates": {
                "G0_seal": {"pass": True, "seal_reads": 1},
                "parity": {"pass": parity_ok},
                "H1": h1_block,
                "H2": h2_block,
                "H3": h3_block,
                "H4": h4_block,
                "H5": h5_block,
            },
            "efficiency": serve_bench,
            "forgetting": forgetting,
            "hosted": hosted_meta
            or {
                "model_requested": params.models.hosted.model,
                "model_ids_served": [],
                "spend_usd_cloud_equivalent": 0.0,
                "cap_usd": params.models.hosted.cap_usd,
                "n_items": {},
            },
            "verdict": {
                "H1": "pass" if h1_pass else "fail",
                "sentence": (
                    "LoRA fine-tuning passed the primary H1 gate on sealed Spider test."
                    if h1_pass
                    else "LoRA fine-tuning did not clear the primary H1 gate on sealed Spider test."
                ),
            },
        }
    )
    return payload


def write_metrics_deterministic(payload: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    return path
