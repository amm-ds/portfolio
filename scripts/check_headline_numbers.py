#!/usr/bin/env python3
"""Headline-number drift check (review finding 5, next-wave W4).

Each project card quotes one or two headline numbers in its README and
story. Those numbers drift from the committed metrics files. This check
re-derives every headline number from its committed source and asserts the
declared copy surfaces still contain it, formatted the way the copy prints
it.

Exit codes:
  0 — every claim verified (or only KNOWN_DRIFT entries failed).
  1 — drift outside the KNOWN_DRIFT list (new drift: stop and triage,
      do not mass-edit copy).

Coverage note: project 04 is covered via its committed fresh-holdout
cascade record (baseline and cascade macro-F1 plus the cloud-equivalent
cost); project 01 via its committed final_v3 F1 summary and the promoted S3
retrieval sweep.

Run: uv run python scripts/check_headline_numbers.py [--check]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

# Entries here are drift the check KNOWS about and must not fail on.
# "uncovered:<project>" marks projects without a clean scalar claim.
KNOWN_DRIFT: set[str] = set()


def _load(rel: str) -> Any:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _fmt(x: float, digits: int) -> str:
    return f"{x:.{digits}f}"


def _thousands(x: float) -> str:
    return f"{x:,.0f}"


# --- per-project value extractors (committed source -> formatted strings) ---


def _m01() -> list[str]:
    f1 = _load("projects/01-rag-agent/reports/final_v3_e2e/f1_summary.json")
    s3 = _load(
        "projects/01-rag-agent/reports/retrieval_sweeps/s3_structure_hybrid_diverse__final_v3.json"
    )
    return [_fmt(f1["f1"], 4), _fmt(s3["metrics"]["recall_at_5"], 3)]


def _m01_cross_family_judge() -> list[str]:
    """Cross-family judge calibration + claim-level agreement (E8)."""
    base = "projects/01-rag-agent/reports/cross_family_judge_2026-11-26"
    c = _load(f"{base}/calibration.json")
    a = _load(f"{base}/agreement.json")
    v = a["vs_committed_kimi_labels"]
    return [
        f"{c['matches_owner']}/{c['n_items']}",
        f"{v['agreement'] * 100:.1f}",
        f"{v['kappa']:.2f}",
    ]


def _m01_final_v5() -> list[str]:
    """Fresh sealed final_v5 headline F1, refusals, and cross-family check (R9)."""
    s = _load("projects/01-rag-agent/reports/final_v5/f1_summary.json")
    return [
        _fmt(s["f1"], 4),
        f"{s['refusals']['final_v5']['correct']}/{s['refusals']['final_v5']['total']}",
        f"{s['cross_family']['overall_agreement'] * 100:.1f}",
        _fmt(s["cross_family"]["overall_kappa"], 2),
    ]


def _m02() -> list[str]:
    m = _load("projects/02-demand-forecasting/reports_m5_full/metrics.json")
    v = m["test"]["convex_ensemble"]["official_wrmsse"]
    naive = m["test"]["seasonal_naive"]["official_wrmsse"]
    red = (naive - v) / naive * 100
    return [_fmt(v, 4), f"{red:.1f}"]


def _m02_pinned() -> list[str]:
    """Hand-written docs-index "Pinned:" line quotes the scored blend."""
    return [f"ensemble official WRMSSE {_m02()[0]}"]


def _m02_origins() -> list[str]:
    """Blend-vs-floor reduction range over the nine selection origins."""
    sel = _load("projects/02-demand-forecasting/reports_m5_full/metrics.json")["selection"]
    blend = sel["convex_ensemble"]["official_wrmsse_per_origin"]
    floor = sel["seasonal_naive"]["official_wrmsse_per_origin"]
    red = [(f - b) / f * 100 for b, f in zip(blend, floor, strict=True)]
    return [f"{min(red):.1f}% to {max(red):.1f}%"]


def _m02_headline_interval() -> list[str]:
    """Node-bootstrap level CI for the 02 headline (E9)."""
    iv = _load("projects/02-demand-forecasting/reports_m5_full/headline_interval.json")
    return [_fmt(iv["ci95"][0], 4), _fmt(iv["ci95"][1], 4)]


def _m03() -> list[str]:
    m = _load("projects/03-anomaly-detection/reports/archive/nab_v1/nab_metrics.json")
    return [
        _fmt(m["overall"]["pa_k_2"]["range_precision"], 3),
        _thousands(float(m["overall"]["alerts_fired"])),
        _fmt(m["pa_k_2_precision_interval"]["lo"], 3),
        _fmt(m["pa_k_2_precision_interval"]["hi"], 3),
    ]


def _m03_nab_official() -> list[str]:
    """Archived v1 official NAB score (vendored scorer), three profiles, 2 decimals."""
    m = _load("projects/03-anomaly-detection/reports/archive/nab_v1/nab_official_score.json")
    return [
        _fmt(m["profiles"]["standard"]["score"], 2),
        _fmt(m["profiles"]["reward_low_FP_rate"]["score"], 2),
        _fmt(m["profiles"]["reward_low_FN_rate"]["score"], 2),
    ]


def _m03_v2_g2_g3() -> list[str]:
    """NAB v2 sealed G2/G3 headline strings, verbatim from headline.json."""
    h = _load("projects/03-anomaly-detection/reports/nab_v2/headline.json")
    g2 = h["verdict"]["gates"]["G2"]
    g3 = h["verdict"]["gates"]["G3"]
    return [
        g2["champion"],
        g2["comparator"],
        g2["delta"],
        g2["ci95"][0],
        g2["ci95"][1],
        g3["champion"],
        g3["comparator"],
    ]


def _m03_v2_g4_g5() -> list[str]:
    """NAB v2 sealed G4/G5 failure strings, verbatim from headline.json."""
    h = _load("projects/03-anomaly-detection/reports/nab_v2/headline.json")
    g4 = h["verdict"]["gates"]["G4"]
    g5 = h["verdict"]["gates"]["G5"]
    return [g4["champion"], g4["comparator"], g4["ci95"][0], g5["ci95"][0]]


def _m03_v2_phase_d() -> list[str]:
    """NAB v2 Phase D TSB-AD-U-Eva strings, verbatim from headline.json."""
    pd = _load("projects/03-anomaly-detection/reports/nab_v2/headline.json")["phase_d"]
    return [pd["champion"], pd["c0"], pd["ci95"][0], pd["ci95"][1]]


def _m03_v2_nab_official_a() -> list[str]:
    """NAB v2 official scorer variant (a) champion scores, verbatim from headline.json."""
    return list(
        _load("projects/03-anomaly-detection/reports/nab_v2/headline.json")["nab_official_v2"]["a"][
            "champion"
        ]
    )


def _m04() -> list[str]:
    c = _load("projects/04-nlp-classification/reports/llm_cascade.json")
    fresh = c["fresh holdout"]
    return [
        _fmt(fresh["baseline_f1_macro"], 4),
        _fmt(fresh["cascade_f1_macro"], 4),
        _fmt(c["ops"]["est_cost_usd"], 6),
    ]


def _m04_paired() -> list[str]:
    """Paired cascade gain interval + McNemar p (E6 replication).

    Surfaces print the negative bound with U+2212, so claim the digits
    (same convention as _m05_repeated).
    """
    c = _load("projects/04-nlp-classification/reports/llm_cascade_paired_ci.json")
    paired = c["fresh_holdout_paired"]
    lo, hi = paired["f1_macro"]["ci_95"]
    return [_fmt(abs(lo), 4), _fmt(hi, 4), _fmt(paired["mcnemar"]["p_value"], 3)]


def _m05() -> list[str]:
    m = _load("projects/05-ml-pipeline-churn/reports/metrics.json")
    return [
        _thousands(float(m["selected_model_calibrated"]["business_cost"])),
        _thousands(float(m["naive_majority"]["business_cost"])),
    ]


def _m05_repeated() -> list[str]:
    """Repeated-splits cost-delta median + 2.5/97.5 magnitudes (E3)."""
    s = _load("projects/05-ml-pipeline-churn/reports/repeated_splits.json")["summary"]["cost_delta"]
    # Surfaces print magnitudes with their own minus conventions (story uses
    # U+2212, README ASCII), so claim the digits.
    return [_thousands(abs(s["median"])), _thousands(abs(s["p2_5"])), _thousands(abs(s["p97_5"]))]


def _m06() -> list[str]:
    m = _load("projects/06-routing-optimization/reports/metrics.json")
    iv = m["intervals"]["mean_gap_pct"]
    return [_fmt(iv["point"], 2), _fmt(iv["lo"], 2), _fmt(iv["hi"], 2)]


def _m07() -> list[str]:
    m = _load("projects/07-open-data-mobility/reports/metrics.json")
    aligned = m["analysis"]["aligned_seasonal_naive"]
    naive = aligned["test_seasonal_naive_24h"]["mae"]
    served = m["gbm_lgbm_tuned"]["mae"]
    red = aligned["gbm_lgbm_tuned_vs_24h"]["mae_reduction_pct"]
    return [_fmt(served, 3), _fmt(naive, 3), f"{red:.1f}"]


def _u(x: float, digits: int) -> str:
    """Signed fixed-point using the copy's U+2212 minus (escape keeps RUF001 quiet)."""
    return ("\u2212" if x < 0 else "") + f"{abs(x):.{digits}f}"


def _m07_paired() -> list[str]:
    """Served gbm_lgbm_tuned vs aligned same-hour-yesterday paired CIs + p90 coverage."""
    m = _load("projects/07-open-data-mobility/reports/metrics.json")
    served = m["analysis"]["aligned_seasonal_naive"]["paired_intervals"]["comparisons"][
        "gbm_lgbm_tuned_vs_24h"
    ]
    values = [
        _u(served["day_block"]["point_mae_delta"], 3),
        _u(served["day_block"]["ci95"][0], 3),
        _u(served["day_block"]["ci95"][1], 3),
        _u(served["zone_cluster"]["ci95"][0], 3),
        _u(served["zone_cluster"]["ci95"][1], 3),
        _fmt(m["analysis"]["p90_coverage"] * 100, 1),
    ]
    return values


def _m08() -> list[str]:
    m = _load("projects/08-inference-serving/reports/metrics.json")
    for cell in m["cells"]:
        if cell.get("model") == "qwen3.6:35b-a3b-q4_K_M" and cell.get("concurrency") == 1:
            return [_fmt(cell["agg_tok_per_s"], 1)]
    raise KeyError("q4_K_M c1 cell not found")


def _m09() -> list[str]:
    m = _load("projects/09-agentic-workflows/reports/metrics.json")
    t = m["detail"]["pass_rate_intervals"]["answer_success"]
    h = m["detail"]["heldout"]["pass_rate_intervals"]["answer_success"]
    return [f"{t['passed']}/{t['n']}", f"{h['passed']}/{h['n']}"]


def _m09_repeats() -> list[str]:
    """Held-out live repeats: pass^5 + pooled p50/p95 latency (E7)."""
    s = _load("projects/09-agentic-workflows/reports/live_repeats_20261126/repeats_summary.json")
    return [
        f"{s['pass5']['k']}/{s['pass5']['n']}",
        _fmt(s["latency"]["p50_s"], 1),
        _fmt(s["latency"]["p95_s"], 1),
    ]


_M10_PAIRED_CI = re.compile(
    r"<li>vs <b>(?P<arm>random|mail-everyone)</b>[^<]*?paired profit difference CI "
    r"\[(?P<lo>\u2212?\$[\d,]+), (?P<hi>\u2212?\$[\d,]+)\]"
)


def _signed_money(text: str) -> str:
    """Report form ``$718`` / minus-sign ``$5,808`` -> copy form ``+$718`` / unchanged."""
    return text if text.startswith("\u2212") else f"+{text}"


def _m10() -> list[str]:
    m = _load("projects/10-uplift-experimentation/reports/metrics.json")
    delta = m["t_learner"]["profit_delta_vs_random"]
    n_rows = int(m["multi_arm"]["per_arm"]["mens"]["n_rows"])
    # The paired T-learner-minus-baseline intervals are persisted in
    # metrics.json `analysis.ci` and rendered in report.html; this claim reads
    # the report source, `_m10_metrics_ci` gates the metrics.json source.
    report = (ROOT / "projects/10-uplift-experimentation/reports/report.html").read_text(
        encoding="utf-8"
    )
    intervals = {match["arm"]: match for match in _M10_PAIRED_CI.finditer(report)}
    if set(intervals) != {"random", "mail-everyone"}:
        raise ValueError("report.html is missing a paired T-learner baseline interval")
    values = [_thousands(delta), f"{n_rows:,}"]
    for arm in ("random", "mail-everyone"):
        values += [_signed_money(intervals[arm]["lo"]), _signed_money(intervals[arm]["hi"])]
    return values


def _copy_money(v: float) -> str:
    """Copy form of a signed dollar value: ``+$718`` / ``-$13,125`` with U+2212."""
    sign = "+" if v >= 0 else "\u2212"
    return f"{sign}${abs(v):,.0f}"


def _m10_metrics_ci() -> list[str]:
    """Paired baseline intervals from metrics.json ``analysis.ci`` (post-D0 home)."""
    ci = _load("projects/10-uplift-experimentation/reports/metrics.json")["analysis"]["ci"]
    values: list[str] = []
    for block in ("t_learner_vs_random", "t_learner_vs_mail_everyone"):
        lo, hi = ci[block]["profit_at_budget_diff_ci"]
        values += [_copy_money(lo), _copy_money(hi)]
    return values


def _m11() -> list[str]:
    m = _load("projects/11-data-engineering/reports/metrics.json")
    be = m["summary"]["by_engine"]
    # README prints the multiplication sign U+00D7; build it via escape so
    # RUF001 (ambiguous character) stays quiet — the copy really uses U+00D7.
    times = "\u00d7"
    return [
        f"{times}{be['polars']['geomean_speedup_vs_pandas']:.1f}",
        f"{times}{be['duckdb']['geomean_speedup_vs_pandas']:.1f}",
    ]


def _m12() -> list[str]:
    m = _load("projects/12-tabular-ml-lifecycle/reports/metrics.json")
    return [
        _fmt(m["lightgbm_hpo"]["mae"], 1),
        _fmt(m["analysis"]["mae_improvement_vs_floor_ci"]["point"], 1),
        _fmt(m["previous_runs"]["v1"]["mlp"]["mae"], 2),
    ]


def _m13() -> list[str]:
    m = _load("projects/13-model-serving/reports/metrics.json")
    p50_ms = m["serving"]["native"]["concurrency"]["c1"]["p50_s"] * 1000
    return [f"{p50_ms:.1f}"]


def _m15() -> list[str]:
    m = _load("projects/15-dynamic-pricing-rl/reports/metrics.json")
    return [
        _fmt(m["test"]["policies"]["RL"]["mean_normalised_profit"], 4),
        _fmt(m["primary"]["relative_lift_pct"], 2),
    ]


CLAIMS: list[dict[str, Any]] = [
    {
        "project": "15-dynamic-pricing-rl",
        "label": "sealed RL mean + relative lift versus B1",
        "values": _m15,
        "surfaces": ["README.md", "story.yaml", "//docs/projects/15-dynamic-pricing-rl.md"],
    },
    {
        "project": "01-rag-agent",
        "label": "final_v3 F1 + promoted S3 recall@5",
        "values": _m01,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "01-rag-agent",
        "label": "cross-family judge calibration + claim agreement",
        "values": _m01_cross_family_judge,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "01-rag-agent",
        "label": "final_v5 fresh sealed F1 + refusals + cross-family check",
        "values": _m01_final_v5,
        "surfaces": ["README.md", "story.yaml", "//docs/projects/01-rag-agent.md"],
    },
    {
        "project": "02-demand-forecasting",
        "label": "headline WRMSSE + reduction",
        "values": _m02,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "02-demand-forecasting",
        "label": "docs index Pinned WRMSSE",
        "values": _m02_pinned,
        "surfaces": ["//docs/projects/index.md"],
    },
    {
        "project": "02-demand-forecasting",
        "label": "nine-origin blend-vs-floor range",
        "values": _m02_origins,
        "surfaces": ["story.yaml"],
    },
    {
        "project": "02-demand-forecasting",
        "label": "headline node-bootstrap CI",
        "values": _m02_headline_interval,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "v1 archived 2%-budget precision + CI + raw alerts",
        "values": _m03,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "v1 archived official NAB score (standard + low-FP + low-FN profiles)",
        "values": _m03_nab_official,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "v2 sealed G2/G3 headline",
        "values": _m03_v2_g2_g3,
        "surfaces": ["README.md", "story.yaml", "//docs/projects/03-anomaly-detection.md"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "v2 sealed G4/G5 failures",
        "values": _m03_v2_g4_g5,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "Phase D external check",
        "values": _m03_v2_phase_d,
        "surfaces": ["story.yaml"],
    },
    {
        "project": "03-anomaly-detection",
        "label": "NAB official v2 (a)",
        "values": _m03_v2_nab_official_a,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "04-nlp-classification",
        "label": "fresh macro-F1 baseline -> cascade + cascade cost",
        "values": _m04,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "04-nlp-classification",
        "label": "paired cascade gain interval + McNemar p (E6 replication)",
        "values": _m04_paired,
        "surfaces": ["README.md", "story.yaml", "//docs/projects/04-nlp-classification.md"],
    },
    {
        "project": "05-ml-pipeline-churn",
        "label": "served cost + contact-everyone cost",
        "values": _m05,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "05-ml-pipeline-churn",
        "label": "repeated-splits cost-delta median + 2.5/97.5 magnitudes",
        "values": _m05_repeated,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "06-routing-optimization",
        "label": "mean gap + bootstrap CI",
        "values": _m06,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "07-open-data-mobility",
        "label": "served/naive MAE + reduction",
        "values": _m07,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "07-open-data-mobility",
        "label": "served + xGB-vs-served paired CIs + p90 coverage",
        "values": _m07_paired,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "08-inference-serving",
        "label": "q4_K_M aggregate tok/s (cost basis)",
        "values": _m08,
        "surfaces": ["README.md"],
    },
    {
        "project": "09-agentic-workflows",
        "label": "tuning + held-out answer counts",
        "values": _m09,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "09-agentic-workflows",
        "label": "held-out live repeats pass^5 + pooled p50/p95",
        "values": _m09_repeats,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "10-uplift-experimentation",
        "label": "delta vs random + two-arm size + paired baseline CIs (report.html)",
        "values": _m10,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "10-uplift-experimentation",
        "label": "paired baseline CIs (metrics.json analysis.ci)",
        "values": _m10_metrics_ci,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "11-data-engineering",
        "label": "geomean speedups",
        "values": _m11,
        "surfaces": ["README.md"],
    },
    {
        "project": "12-tabular-ml-lifecycle",
        "label": "served LightGBM MAE + floor gain + v1 reference",
        "values": _m12,
        "surfaces": ["README.md", "story.yaml"],
    },
    {
        "project": "13-model-serving",
        "label": "single-request p50 (ms)",
        "values": _m13,
        "surfaces": ["README.md", "story.yaml"],
    },
]


def check_claim(claim: dict[str, Any]) -> list[str]:
    """Return failure descriptions (empty = verified)."""
    project = claim["project"]
    failures: list[str] = []
    try:
        expected = claim["values"]()
    except Exception as exc:
        return [f"{project}: could not derive headline from metrics: {exc}"]
    for surface in claim["surfaces"]:
        # "//path" is repo-root relative; anything else is project relative.
        if surface.startswith("//"):
            path = ROOT / surface[2:]
        else:
            path = ROOT / "projects" / project / surface
        if not path.exists():
            failures.append(f"{project}/{surface}: surface missing")
            continue
        text = path.read_text(encoding="utf-8")
        for value in expected:
            if value not in text:
                failures.append(f"{project}/{surface}: headline {value!r} not found")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 on drift outside KNOWN_DRIFT (CI mode); default prints a report",
    )
    parser.parse_args()

    all_failures: list[str] = []
    for claim in CLAIMS:
        all_failures.extend(check_claim(claim))

    new_drift = [f for f in all_failures if not _is_known(f)]
    known = [f for f in all_failures if _is_known(f)]

    print(f"headline-numbers: {len(CLAIMS)} claims checked, {len(all_failures)} finding(s)")
    for failure in all_failures:
        tag = "known" if _is_known(failure) else "NEW"
        print(f"  [{tag}] {failure}")
    if known:
        print(f"known drift entries: {len(known)} (see KNOWN_DRIFT in the script)")
    if new_drift:
        print(f"headline-numbers: {len(new_drift)} NEW drift finding(s)")
        return 1
    print("headline-numbers: OK (no unknown drift)")
    return 0


def _is_known(failure: str) -> bool:
    for entry in KNOWN_DRIFT:
        if entry.startswith("uncovered:") and failure.startswith(f"{entry.split(':', 1)[1]}:"):
            return True
    return False


if __name__ == "__main__":
    sys.exit(main())
