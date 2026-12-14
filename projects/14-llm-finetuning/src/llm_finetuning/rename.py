"""Deterministic schema renaming for contamination probing, plus SQL AST rewrite."""

from __future__ import annotations

import shutil
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import sqlglot
from sqlglot import exp

from llm_finetuning.sql_eval import CompareMode, execute, results_match


@dataclass(frozen=True)
class RenameMap:
    tables: dict[str, str]
    columns: dict[str, str]


def rename_db(src: Path, dst: Path, *, seed: int = 42) -> RenameMap:
    """Copy ``src`` SQLite DB to ``dst`` and rename all user tables/columns deterministically."""
    _ = seed
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

    conn = sqlite3.connect(dst)
    try:
        conn.execute("PRAGMA foreign_keys=OFF")
        raw_tables = [
            str(r[0])
            for r in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        ]
        table_map: dict[str, str] = {}
        col_map: dict[str, str] = {}

        # Rename columns first while original table names still exist
        for tbl in raw_tables:
            cols = [str(r[1]) for r in conn.execute(f'PRAGMA table_info("{tbl}")').fetchall()]
            for col in cols:
                new_col = f"{col.lower()}_col"
                if col != new_col:
                    conn.execute(f'ALTER TABLE "{tbl}" RENAME COLUMN "{col}" TO "{new_col}"')
                col_map[col.lower()] = new_col

        for tbl in raw_tables:
            new_tbl = f"tbl_{tbl.lower()}"
            if tbl != new_tbl:
                conn.execute(f'ALTER TABLE "{tbl}" RENAME TO "{new_tbl}"')
            table_map[tbl.lower()] = new_tbl

        conn.commit()
    finally:
        conn.close()

    return RenameMap(tables=table_map, columns=col_map)


def rewrite_sql(sql: str, rename_map: RenameMap) -> str:
    """Rewrite table and column identifiers in ``sql`` using ``sqlglot`` SQLite AST."""
    tree = sqlglot.parse_one(sql, read="sqlite")

    for tbl in tree.find_all(exp.Table):
        if tbl.name and tbl.name.lower() in rename_map.tables:
            new_name = rename_map.tables[tbl.name.lower()]
            tbl.set("this", exp.to_identifier(new_name))

    for col in tree.find_all(exp.Column):
        if col.name and col.name.lower() in rename_map.columns:
            col.set("this", exp.to_identifier(rename_map.columns[col.name.lower()]))
        if col.table and col.table.lower() in rename_map.tables:
            col.set("table", exp.to_identifier(rename_map.tables[col.table.lower()]))

    return str(tree.sql(dialect="sqlite"))


def verify_rename_roundtrip(
    orig_db: Path,
    renamed_db: Path,
    gold_sql: str,
    rename_map: RenameMap,
    *,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
) -> tuple[bool, str | None]:
    """Verify that rewritten gold SQL on ``renamed_db`` returns identical results to original."""
    try:
        rewritten = rewrite_sql(gold_sql, rename_map)
    except Exception:
        return False, None

    orig_res = execute(orig_db, gold_sql, timeout_s=timeout_s)
    new_res = execute(renamed_db, rewritten, timeout_s=timeout_s)
    if orig_res.status != "ok" or new_res.status != "ok":
        return False, rewritten
    if orig_res.rows is None or new_res.rows is None:
        return False, rewritten
    ok = results_match(orig_res.rows, new_res.rows, gold_sql=gold_sql, mode=mode)
    return ok, rewritten
