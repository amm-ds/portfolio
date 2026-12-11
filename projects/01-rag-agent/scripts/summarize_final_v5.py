"""Compute the pre-stated final_v5 summary, 95% CIs, and G1/G2/G3 verdicts.

Reads committed artifacts under ``reports/final_v5/`` (no LLM calls) and writes
``reports/final_v5/f1_summary.json`` with:

- answerable-positive F1, precision, recall (same-family Kimi judge) + 2,000-resample
  question bootstrap 95% CIs (seed 42);
- correct refusals out of 28 + Wilson 95% CI vs final_v3 (24/28) and final_v4_rerun (11/28);
- budget-terminated rows and unsupported answers + Wilson 95% CIs;
- retrieval recall@5 (article-level on 92 answerable, exact gold-chunk on 92 answerable,
  and operational on all 120) + Wilson 95% CIs;
- cross-family (qwen3.6:35b-a3b-q4_K_M) verdict agreement + Wilson 95% CI and Cohen's
  kappa overall (n=120) and on answered questions, plus cross-family F1 bootstrap CI;
- ledger spend by phase (cloud-equivalent estimates);
- fixed G1, G2, G3 gate verdicts locked in PREREG.md before the read.

    HF_HUB_OFFLINE=1 uv run python scripts/summarize_final_v5.py
"""

from __future__ import annotations

import json
import os
import random
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from run_e2e_eval import summarize_rows, wilson  # noqa: E402

BOOTSTRAP_SEED = 42
BOOTSTRAP_RESAMPLES = 2000
V3_F1 = 0.9091
V3_REFUSALS = 24
V4_REFUSALS = 11
N_UNANSWERABLE = 28


def _bootstrap_f1(
    rows: list[dict[str, Any]], *, seed: int = BOOTSTRAP_SEED, resamples: int = BOOTSTRAP_RESAMPLES
) -> dict[str, list[float]]:
    rng = random.Random(seed)  # noqa: S311 - deterministic statistical bootstrap
    n = len(rows)
    f1s: list[float] = []
    precs: list[float] = []
    recs: list[float] = []
    for _ in range(resamples):
        sample = [rows[rng.randrange(n)] for _ in range(n)]
        summary = summarize_rows(sample)
        f1s.append(summary["f1"])
        precs.append(summary["precision"])
        recs.append(summary["recall"])

    def pct(xs: list[float]) -> list[float]:
        xs.sort()
        return [round(xs[int(0.025 * len(xs))], 4), round(xs[int(0.975 * len(xs))], 4)]

    return {
        "f1_ci95": pct(f1s),
        "precision_ci95": pct(precs),
        "recall_ci95": pct(recs),
    }


def _wilson4(k: int, n: int) -> list[float]:
    return [round(x, 4) for x in wilson(k, n)]


def _compute_gold_chunk_recall5() -> dict[str, Any]:
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from rag_agent.cli import load_config
    from rag_agent.evaluate import EMBEDDING_ARMS, query_prefixed
    from rag_agent.index import CrossEncoderReranker, Retriever, SentenceTransformerEmbedder

    cfg = load_config()
    chosen = cfg.retrieval_best
    if chosen is None:
        raise RuntimeError("config.retrieval_best is required")
    embed_fn = SentenceTransformerEmbedder(chosen.embedding_model)
    rerank_fn = CrossEncoderReranker(cfg.reranker_model)
    arm = next(a for a in EMBEDDING_ARMS if a[0] == chosen.embedding_slug)
    retriever = Retriever.from_index_dir(
        cfg,
        cfg.index_path(chosen.chunk_size),
        embed_fn,
        rerank_fn,
        query_prefixed(embed_fn, arm[2]),
    )
    raw = json.loads((ROOT / "data" / "golden_final_v5.json").read_text("utf-8"))
    ans = [r for r in raw if r["expected_behavior"] == "answer"]
    chunk_hits = 0
    art_hits = 0
    all_art_hits = 0
    for item in ans:
        cits = retriever.search(item["question"], top_k=5)
        got_chunks = {c.chunk_id for c in cits}
        got_titles = {c.title.strip().lower() for c in cits}
        gold_chunks = set(item.get("gold_chunk_ids", []))
        gold_titles = {t.strip().lower() for t in item.get("relevant_titles", [])}
        if got_chunks & gold_chunks:
            chunk_hits += 1
        if got_titles & gold_titles:
            art_hits += 1
        if gold_titles <= got_titles:
            all_art_hits += 1
    n = len(ans)
    return {
        "n_answerable": n,
        "exact_gold_chunk_recall_at_5": round(chunk_hits / n, 4),
        "exact_gold_chunk_hits": chunk_hits,
        "exact_gold_chunk_recall_at_5_wilson95": _wilson4(chunk_hits, n),
        "article_recall_at_5": round(art_hits / n, 4),
        "article_hits": art_hits,
        "article_recall_at_5_wilson95": _wilson4(art_hits, n),
        "all_articles_at_5": round(all_art_hits / n, 4),
        "all_articles_hits": all_art_hits,
        "all_articles_at_5_wilson95": _wilson4(all_art_hits, n),
    }


def main() -> int:
    reports = ROOT / "reports" / "final_v5"
    rows: list[dict[str, Any]] = json.loads(
        (reports / "question_traces_heldout.json").read_text("utf-8")
    )
    metrics = json.loads((reports / "metrics.json").read_text("utf-8"))["detail"]["final_v5"]
    cf = json.loads((reports / "judge_cross_family.json").read_text("utf-8"))
    ag = json.loads((reports / "agreement.json").read_text("utf-8"))
    cal = json.loads(
        (ROOT / "reports" / "cross_family_judge_qwen36_20261211" / "summary.json").read_text(
            "utf-8"
        )
    )
    v3_rows = json.loads(
        (ROOT / "reports" / "final_v3_e2e" / "question_traces_heldout.json").read_text("utf-8")
    )
    v4_rows = json.loads(
        (ROOT / "reports" / "final_v4_rerun" / "question_traces_heldout.json").read_text("utf-8")
    )

    summary = summarize_rows(rows)
    boot = _bootstrap_f1(rows)
    v3_boot = _bootstrap_f1(v3_rows)
    v4_boot = _bootstrap_f1(v4_rows)
    cf_rows = [
        {**r, "verdict": q["verdict"]} for r, q in zip(rows, cf["per_question"], strict=True)
    ]
    cf_boot = _bootstrap_f1(cf_rows)

    retrieval = _compute_gold_chunk_recall5()
    retrieval["operational_all_120_recall_at_5"] = round(metrics["retrieval"]["recall@5"], 4)

    refusals_v5 = int(summary["tn"])
    ref_v5_ci = _wilson4(refusals_v5, N_UNANSWERABLE)
    ref_v3_ci = _wilson4(V3_REFUSALS, N_UNANSWERABLE)
    ref_v4_ci = _wilson4(V4_REFUSALS, N_UNANSWERABLE)

    n_total = summary["n_questions"]
    n_budget = int(summary["errors"]["budget_terminated"])
    n_unsupported = int(summary["errors"]["unsupported_claim"])

    # Per-slice strict accuracy (TP / TN criteria)
    slices: dict[str, dict[str, Any]] = {}
    for slice_name in ("single_hop", "multi_hop", "unanswerable"):
        sub = [
            r
            for r in rows
            if (r["category"] if r["expected_behavior"] == "answer" else "unanswerable")
            == slice_name
        ]
        if slice_name == "unanswerable":
            hits = sum(1 for r in sub if r["abstained"] and r["verdict"] == "correct")
        else:
            hits = sum(
                1
                for r in sub
                if (not r["abstained"]) and r["verdict"] == "correct" and r["cited_relevant"]
            )
        slices[slice_name] = {
            "correct": hits,
            "total": len(sub),
            "rate": round(hits / len(sub), 4),
            "wilson95": _wilson4(hits, len(sub)),
        }

    # Cross-family disagreement breakdown
    disagree_mh = 0
    disagree_sh = 0
    disagree_with_parse_fail = 0
    for r, q in zip(rows, cf["per_question"], strict=True):
        if (r["verdict"] == "correct") != (q["verdict"] == "correct"):
            if r["category"] == "multi_hop":
                disagree_mh += 1
            else:
                disagree_sh += 1
            if any(c.get("qwen_label") is None for c in q.get("judged_claims", [])):
                disagree_with_parse_fail += 1

    # Fixed gates G1, G2, G3
    f1_delta = round(summary["f1"] - V3_F1, 4)
    g1_pass = abs(f1_delta) <= 0.03
    pw = ag["pairwise"]
    g2_pass = bool(pw["verdict_agreement"] >= 0.80 and pw["cohens_kappa"] >= 0.60)
    g3_separates_v3 = ref_v5_ci[0] > ref_v3_ci[1] or ref_v5_ci[1] < ref_v3_ci[0]
    g3_separates_v4 = ref_v5_ci[0] > ref_v4_ci[1] or ref_v5_ci[1] < ref_v4_ci[0]

    payload: dict[str, Any] = {
        **summary,
        "f1_bootstrap95": boot["f1_ci95"],
        "precision_bootstrap95": boot["precision_ci95"],
        "recall_bootstrap95": boot["recall_ci95"],
        "bootstrap_config": {"seed": BOOTSTRAP_SEED, "resamples": BOOTSTRAP_RESAMPLES},
        "comparison_f1_bootstrap95": {
            "final_v3": v3_boot["f1_ci95"],
            "final_v4_rerun": v4_boot["f1_ci95"],
            "final_v5": boot["f1_ci95"],
            "final_v5_cross_family": cf_boot["f1_ci95"],
        },
        "refusals": {
            "final_v5": {
                "correct": refusals_v5,
                "total": N_UNANSWERABLE,
                "rate": round(refusals_v5 / N_UNANSWERABLE, 4),
                "wilson95": ref_v5_ci,
            },
            "final_v3": {
                "correct": V3_REFUSALS,
                "total": N_UNANSWERABLE,
                "rate": round(V3_REFUSALS / N_UNANSWERABLE, 4),
                "wilson95": ref_v3_ci,
            },
            "final_v4_rerun": {
                "correct": V4_REFUSALS,
                "total": N_UNANSWERABLE,
                "rate": round(V4_REFUSALS / N_UNANSWERABLE, 4),
                "wilson95": ref_v4_ci,
            },
        },
        "budget_terminated_wilson95": _wilson4(n_budget, n_total),
        "unsupported_claim_wilson95": _wilson4(n_unsupported, n_total),
        "slices": slices,
        "retrieval": retrieval,
        "cross_family": {
            "model": cf["judge"]["model"],
            "calibration_owner_agreement": (
                f"{cal['calibration']['matches_owner']}/{cal['calibration']['n_items']}"
            ),
            "calibration_kappa": cal["calibration"]["kappa_owner"],
            "calibration_wilson95": [
                round(x, 4) for x in cal["calibration"]["agreement_owner_wilson95"]
            ],
            "f1": cf["f1"]["f1"],
            "f1_bootstrap95": cf_boot["f1_ci95"],
            "overall_agreement": pw["verdict_agreement"],
            "overall_agreement_wilson95": [round(x, 4) for x in pw["verdict_agreement_wilson95"]],
            "overall_kappa": pw["cohens_kappa"],
            "answered_n": pw["answered_subset"]["n"],
            "answered_agreement": pw["answered_subset"]["verdict_agreement"],
            "answered_agreement_wilson95": [
                round(x, 4) for x in pw["answered_subset"]["verdict_agreement_wilson95"]
            ],
            "answered_kappa": pw["answered_subset"]["cohens_kappa"],
            "n_parse_failures": cf["n_parse_failures"],
            "disagreements": {
                "total": disagree_mh + disagree_sh,
                "multi_hop": disagree_mh,
                "single_hop": disagree_sh,
                "rows_with_parse_failure": disagree_with_parse_fail,
            },
        },
        "meter": metrics["meter"],
        "gates": {
            "G1": {
                "rule": "|F1(final_v5) - 0.9091| <= 0.03",
                "delta": f1_delta,
                "passed": g1_pass,
                "copy_rule": (
                    "replicates on a fresh sealed set"
                    if g1_pass
                    else "primary unbiased estimate; 0.9091 was read four times"
                ),
            },
            "G2": {
                "rule": "verdict_agreement >= 0.80 and cohens_kappa >= 0.60",
                "agreement": pw["verdict_agreement"],
                "kappa": pw["cohens_kappa"],
                "passed": g2_pass,
                "copy_rule": (
                    "cross-family check agrees"
                    if g2_pass
                    else "report disagreement and keep single-family caveat"
                ),
            },
            "G3": {
                "rule": (
                    "report refusals vs 24/28 (v3) and 11/28 (v4); "
                    "claim only if Wilson CIs separate"
                ),
                "separates_from_v3": g3_separates_v3,
                "separates_from_v4_rerun": g3_separates_v4,
            },
        },
        "generated_at": datetime.now(UTC).isoformat(),
        "source_traces": "reports/final_v5",
    }

    out = reports / "f1_summary.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    print(json.dumps(payload["gates"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
