"""Baselines F0-F5: retrieval floor, self-consistency voting, and 1-round execution repair."""

from __future__ import annotations

import difflib
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import sqlglot
from sqlglot import exp

from llm_finetuning.data import Example
from llm_finetuning.prompts import Retriever, render_user_prompt, serialize_schema
from llm_finetuning.runtime import Completion, Generator
from llm_finetuning.sql_eval import CompareMode, ExecResult, execute, extract_sql, results_match


@dataclass(frozen=True)
class Prediction:
    item_id: str
    db_id: str
    arm: str
    sql: str
    prompt_tokens: int
    output_tokens: int
    thinking_tokens: int
    latency_s: float
    model_id_served: str
    repaired: bool = False


def _db_identifiers(db_path: Path) -> tuple[list[str], list[str]]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro&immutable=1", uri=True)
    try:
        tables = [
            str(r[0])
            for r in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        ]
        cols: list[str] = []
        for tbl in tables:
            cols.extend(str(r[1]) for r in conn.execute(f'PRAGMA table_info("{tbl}")').fetchall())
        return tables, sorted(set(cols))
    finally:
        conn.close()


def _best_match(name: str, pool: Sequence[str]) -> str:
    if not pool:
        return name
    scored = sorted(
        pool,
        key=lambda cand: (-difflib.SequenceMatcher(None, name.lower(), cand.lower()).ratio(), cand),
    )
    return scored[0]


def f0_substitute(template_sql: str, target_db: Path) -> str:
    """Substitute table/column identifiers in a retrieved SQL template to match ``target_db``."""
    tables, cols = _db_identifiers(target_db)
    try:
        tree = sqlglot.parse_one(template_sql, read="sqlite")
    except Exception:
        return template_sql
    for tbl in tree.find_all(exp.Table):
        if tbl.name:
            tbl.set("this", exp.to_identifier(_best_match(tbl.name, tables)))
    for col in tree.find_all(exp.Column):
        if col.name:
            col.set("this", exp.to_identifier(_best_match(col.name, cols)))
        if col.table:
            col.set("table", exp.to_identifier(_best_match(col.table, tables)))
    return str(tree.sql(dialect="sqlite"))


def run_f0(examples: Sequence[Example], retriever: Retriever) -> list[Prediction]:
    """Run no-LLM retrieval + schema-token substitution baseline (F0)."""
    preds: list[Prediction] = []
    for ex in examples:
        nearest = retriever.top_k(ex.question, k=1)[0]
        sql = f0_substitute(nearest.gold_sql, ex.db_path)
        preds.append(
            Prediction(
                item_id=ex.item_id,
                db_id=ex.db_id,
                arm="F0",
                sql=sql,
                prompt_tokens=0,
                output_tokens=0,
                thinking_tokens=0,
                latency_s=0.0,
                model_id_served="none",
            )
        )
    return preds


def self_consistency_vote(
    completions: Sequence[Completion],
    db_path: Path,
    *,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
    max_rows: int = 100000,
) -> tuple[int, str, ExecResult]:
    """Select the SQL from the largest result-equivalence group; ties go to earliest sample.

    Errored candidates are excluded from voting; if all candidates fail execution,
    candidate 0 is returned so an optional single repair round can inspect its error.
    """
    parsed: list[tuple[int, str, ExecResult]] = []
    for idx, comp in enumerate(completions):
        sql, err = extract_sql(comp.text)
        if err is not None or sql is None:
            parsed.append((idx, comp.text.strip(), ExecResult(err or "no_sql", None, err, 0.0)))
            continue
        res = execute(db_path, sql, timeout_s=timeout_s, max_rows=max_rows)
        parsed.append((idx, sql, res))

    ok_items = [
        (idx, sql, res) for idx, sql, res in parsed if res.status == "ok" and res.rows is not None
    ]
    if not ok_items:
        return parsed[0]

    groups: list[list[tuple[int, str, ExecResult]]] = []
    for item in ok_items:
        _, sql, res = item
        placed = False
        for grp in groups:
            rep_sql, rep_res = grp[0][1], grp[0][2]
            if (
                rep_res.rows is not None
                and res.rows is not None
                and results_match(rep_res.rows, res.rows, gold_sql=rep_sql, mode=mode)
            ):
                grp.append(item)
                placed = True
                break
        if not placed:
            groups.append([item])

    best_group = max(groups, key=lambda g: (len(g), -g[0][0]))
    return best_group[0]


def run_arm(
    arm: str,
    examples: Sequence[Example],
    gen: Generator,
    *,
    retriever: Retriever | None = None,
    shots: int = 0,
    include_values: bool = True,
    n: int = 1,
    repair: bool = False,
    temperature: float = 0.0,
    max_tokens: int = 512,
    seed: int = 42,
    enable_thinking: bool = False,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
) -> list[Prediction]:
    """Run one LLM arm (F1-F5, P1, P2) with optional self-consistency vote and 1-round repair."""
    schema_cache_val: dict[Path, str] = {}
    schema_cache_noval: dict[Path, str] = {}
    prompts: list[str] = []

    for ex in examples:
        if ex.db_path not in schema_cache_val:
            schema_cache_val[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
            schema_cache_noval[ex.db_path] = serialize_schema(ex.db_path, include_values=False)
        shot_list = retriever.top_k(ex.question, k=shots) if (retriever and shots > 0) else []
        schema_primary = (
            schema_cache_val[ex.db_path] if include_values else schema_cache_noval[ex.db_path]
        )
        prompt, _ = render_user_prompt(
            ex,
            schema_primary,
            shot_list,
            schema_without_values=schema_cache_noval[ex.db_path],
        )
        prompts.append(prompt)

    all_completions = gen.generate(
        prompts,
        n=n,
        temperature=temperature if n > 1 else 0.0,
        max_tokens=max_tokens,
        seed=seed,
        enable_thinking=enable_thinking,
    )

    preds: list[Prediction] = []
    for ex, prompt, comps in zip(examples, prompts, all_completions, strict=True):
        _, chosen_sql, exec_res = self_consistency_vote(
            comps, ex.db_path, mode=mode, timeout_s=timeout_s
        )
        pt = sum(c.prompt_tokens for c in comps)
        ot = sum(c.output_tokens for c in comps)
        tt = sum(c.thinking_tokens for c in comps)
        lat = sum(c.latency_s for c in comps)
        served = comps[0].model_id_served
        repaired = False

        if repair and exec_res.status != "ok":
            err_msg = exec_res.error or exec_res.status
            repair_prompt = (
                f"{prompt}\n\nPrevious SQL attempt:\n{chosen_sql}\n\n"
                f"SQLite error: {err_msg}\nFix the query and return only valid SQLite SQL:"
            )
            rep_comp = gen.generate(
                [repair_prompt],
                n=1,
                temperature=0.0,
                max_tokens=max_tokens,
                seed=seed + 1000,
                enable_thinking=enable_thinking,
            )[0][0]
            rep_sql, _ = extract_sql(rep_comp.text)
            chosen_sql = rep_sql if rep_sql is not None else rep_comp.text.strip()
            pt += rep_comp.prompt_tokens
            ot += rep_comp.output_tokens
            tt += rep_comp.thinking_tokens
            lat += rep_comp.latency_s
            repaired = True

        preds.append(
            Prediction(
                item_id=ex.item_id,
                db_id=ex.db_id,
                arm=arm,
                sql=chosen_sql,
                prompt_tokens=pt,
                output_tokens=ot,
                thinking_tokens=tt,
                latency_s=lat,
                model_id_served=served,
                repaired=repaired,
            )
        )
    return preds
