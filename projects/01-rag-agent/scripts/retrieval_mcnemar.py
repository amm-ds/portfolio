"""Exact McNemar and paired bootstrap test for R0 vs S3 retrieval on final_v3 (R12).

Retrieval-only, offline (``HF_HUB_OFFLINE=1``), zero LLM calls. Reuses
``measure_retrieval.py``'s exact ``SweepConfig``, ``build_retriever``, and
``load_items`` for ``R0`` (pinned baseline) and ``S3``
(``s3_structure_hybrid_diverse``) on the 92 answerable ``final_v3`` questions.

Artifact: ``reports/retrieval_r0_vs_s3_mcnemar.json``.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from portfolio_eval.intervals import paired_bootstrap
from scipy.stats import binomtest  # type: ignore[import-untyped]

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from measure_retrieval import (  # noqa: E402
    Item,
    SweepConfig,
    build_or_load_sweep_index,
    load_items,
)
from rag_agent.cli import load_config  # noqa: E402
from rag_agent.corpus import load_corpus  # noqa: E402


def _per_item_hits(
    retriever: Any, answerable: list[Item], cfg: SweepConfig
) -> tuple[list[int], list[int], list[float]]:
    run_chunk_ids = {c.chunk_id for c in retriever.chunks}
    hits5: list[int] = []
    all5s: list[int] = []
    rrs: list[float] = []
    for item in answerable:
        citations = retriever.search(item.question, top_k=cfg.measure_k)
        ranked = [c.chunk_id for c in citations]
        if item.gold_chunk_ids:
            exact = item.gold_chunk_ids & run_chunk_ids
            if len(exact) >= max(1, len(item.gold_chunk_ids) // 2):
                gold = exact
            else:
                gold = {
                    c.chunk_id for c in retriever.chunks if c.article_id in item.gold_article_ids
                }
        else:
            gold = {c.chunk_id for c in retriever.chunks if c.article_id in item.gold_article_ids}

        rank = next((r + 1 for r, cid in enumerate(ranked) if cid in gold), None)
        hits5.append(1 if rank is not None and rank <= 5 else 0)
        rrs.append(1.0 / rank if rank is not None else 0.0)

        articles_top5 = {
            c.article_id for cid in ranked[:5] if (c := retriever.get_chunk(cid)) is not None
        }
        all5 = 1 if item.gold_article_ids and item.gold_article_ids <= articles_top5 else 0
        all5s.append(all5)
    return hits5, all5s, rrs


def _mean_diff(x: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean(x) - np.mean(y))


def _mcnemar_pair(a: list[int], b: list[int]) -> dict[str, Any]:
    """Exact two-sided binomial McNemar test comparing b (candidate) vs a (baseline)."""
    arr_a = np.asarray(a, dtype=float)
    arr_b = np.asarray(b, dtype=float)
    both_hit = int(np.sum((arr_a == 1) & (arr_b == 1)))
    both_miss = int(np.sum((arr_a == 0) & (arr_b == 0)))
    r0_only = int(np.sum((arr_a == 1) & (arr_b == 0)))  # c: R0 hits, S3 misses
    s3_only = int(np.sum((arr_a == 0) & (arr_b == 1)))  # b: S3 hits, R0 misses
    discordant = r0_only + s3_only
    p_value = (
        float(binomtest(s3_only, discordant, 0.5, alternative="two-sided").pvalue)
        if discordant > 0
        else 1.0
    )
    pt, lo, hi = paired_bootstrap(arr_b, arr_a, _mean_diff, n_resamples=10_000, seed=42)
    return {
        "r0_rate": round(float(arr_a.mean()), 6),
        "s3_rate": round(float(arr_b.mean()), 6),
        "delta_s3_minus_r0": round(float(pt), 6),
        "paired_bootstrap_ci_95": [round(float(lo), 6), round(float(hi), 6)],
        "ci_crosses_zero": bool(lo <= 0.0 <= hi),
        "contingency": {
            "both_hit": both_hit,
            "s3_only_hit": s3_only,
            "r0_only_hit": r0_only,
            "both_miss": both_miss,
            "discordant": discordant,
        },
        "mcnemar_exact_two_sided_p": round(p_value, 6),
    }


def main() -> None:
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    started = time.perf_counter()
    rag_config = load_config()
    articles = load_corpus(rag_config)
    items, set_sha, set_note = load_items("final_v3", articles)
    answerable = [i for i in items if i.behavior == "answer"]

    cfg_r0 = SweepConfig(
        chunk_size=200,
        chunk_overlap=40,
        chunk_mode="size",
        embedding_model="sentence-transformers/all-MiniLM-L6-v2",
        embedding_kind="local",
        reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2",
        top_k=3,
        measure_k=5,
        rerank_multiplier=5,
        fusion_rrf=False,
        rrf_pool_size=50,
        max_per_article=None,
        name="r0_dense_size",
    )
    cfg_s3 = SweepConfig(
        chunk_size=200,
        chunk_overlap=40,
        chunk_mode="structure",
        embedding_model="sentence-transformers/all-MiniLM-L6-v2",
        embedding_kind="local",
        reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2",
        top_k=3,
        measure_k=5,
        rerank_multiplier=6,
        fusion_rrf=True,
        rrf_pool_size=50,
        max_per_article=2,
        name="s3_structure_hybrid_diverse",
    )

    ret_r0 = build_or_load_sweep_index(cfg_r0, articles)
    ret_r0.config = ret_r0.config.model_copy(update={"rerank_multiplier": cfg_r0.rerank_multiplier})
    note_r0 = (
        "sweep index under data/index/sweeps/ (r0_dense_size: size chunks, dense-only, rerank 5x)"
    )
    hits_r0, all5_r0, rr_r0 = _per_item_hits(ret_r0, answerable, cfg_r0)

    ret_s3 = build_or_load_sweep_index(cfg_s3, articles)
    ret_s3.config = ret_s3.config.model_copy(update={"rerank_multiplier": cfg_s3.rerank_multiplier})
    note_s3 = (
        "sweep index under data/index/sweeps/ "
        "(s3_structure_hybrid_diverse: title chunks, RRF, cap 2, rerank 6x)"
    )
    hits_s3, all5_s3, rr_s3 = _per_item_hits(ret_s3, answerable, cfg_s3)

    pt_mrr, lo_mrr, hi_mrr = paired_bootstrap(
        np.asarray(rr_s3, dtype=float),
        np.asarray(rr_r0, dtype=float),
        _mean_diff,
        n_resamples=10_000,
        seed=42,
    )

    slices: dict[str, Any] = {}
    for cat in sorted({i.category for i in answerable}):
        idx = [k for k, item in enumerate(answerable) if item.category == cat]
        slices[cat] = {
            "n": len(idx),
            "recall_at_5": _mcnemar_pair([hits_r0[k] for k in idx], [hits_s3[k] for k in idx]),
            "all_articles_at_5": _mcnemar_pair(
                [all5_r0[k] for k in idx], [all5_s3[k] for k in idx]
            ),
        }

    doc: dict[str, Any] = {
        "generated_by": "scripts/retrieval_mcnemar.py",
        "split": "final_v3",
        "set_sha256": set_sha,
        "set_note": set_note,
        "n_answerable": len(answerable),
        "r0_index_note": note_r0,
        "s3_index_note": note_s3,
        "recall_at_5": _mcnemar_pair(hits_r0, hits_s3),
        "all_articles_at_5": _mcnemar_pair(all5_r0, all5_s3),
        "mrr_at_5": {
            "r0": round(float(np.mean(rr_r0)), 6),
            "s3": round(float(np.mean(rr_s3)), 6),
            "delta_s3_minus_r0": round(float(pt_mrr), 6),
            "paired_bootstrap_ci_95": [round(float(lo_mrr), 6), round(float(hi_mrr), 6)],
            "ci_crosses_zero": bool(lo_mrr <= 0.0 <= hi_mrr),
        },
        "slices": slices,
        "elapsed_s": round(time.perf_counter() - started, 2),
    }

    out = ROOT / "reports" / "retrieval_r0_vs_s3_mcnemar.json"
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(doc, indent=2))


if __name__ == "__main__":
    main()
