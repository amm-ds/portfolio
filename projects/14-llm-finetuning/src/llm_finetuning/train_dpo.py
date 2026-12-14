"""Execution-feedback DPO pair construction and H5 adoption rule."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from llm_finetuning.sql_eval import CompareMode, execute, extract_sql, results_match


@dataclass(frozen=True)
class DpoPair:
    item_id: str
    prompt: str
    chosen: str
    rejected: str


def build_pairs_for_item(
    item_id: str,
    prompt: str,
    candidates: Sequence[str],
    gold_sql: str,
    db_path: Path,
    *,
    max_pairs: int = 2,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
) -> list[DpoPair]:
    """Build up to ``max_pairs`` (correct, incorrect) DPO pairs with distinct incorrect SQL."""
    gold_res = execute(db_path, gold_sql, timeout_s=timeout_s)
    if gold_res.status != "ok" or gold_res.rows is None:
        return []

    chosen_sqls: list[str] = []
    rejected_sqls: list[str] = []
    seen_rejected: set[str] = set()

    for raw in candidates:
        sql, err = extract_sql(raw)
        if err is not None or sql is None:
            norm = raw.strip()
            if norm and norm not in seen_rejected:
                seen_rejected.add(norm)
                rejected_sqls.append(norm)
            continue
        res = execute(db_path, sql, timeout_s=timeout_s)
        if (
            res.status == "ok"
            and res.rows is not None
            and results_match(gold_res.rows, res.rows, gold_sql=gold_sql, mode=mode)
        ):
            chosen_sqls.append(sql)
        else:
            norm = " ".join(sql.split()).lower()
            if norm not in seen_rejected:
                seen_rejected.add(norm)
                rejected_sqls.append(sql)

    if not chosen_sqls or not rejected_sqls:
        return []

    pairs: list[DpoPair] = []
    chosen = chosen_sqls[0]
    for rej in rejected_sqls[:max_pairs]:
        pairs.append(DpoPair(item_id=item_id, prompt=prompt, chosen=chosen, rejected=rej))
    return pairs


def adopt(dev_ex_p1: float, dev_ex_p2: float, *, min_gain_pp: float = 1.0) -> bool:
    """Gate H5: adopt DPO (P2) iff ``dev_ex_p2 - dev_ex_p1 >= min_gain_pp`` (fractions in 0-1)."""
    gain_pp = (dev_ex_p2 - dev_ex_p1) * 100.0
    return gain_pp >= min_gain_pp - 1e-12
