"""Offline tests for read-only SQLite execution, Spider/BIRD comparison, and parity harness."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from llm_finetuning.sql_eval import (
    check_parity,
    classify_wrong_result,
    execute,
    extract_sql,
    grade,
    results_match,
)


def test_readonly_rejects_writes_and_ddl(sample_db: Path) -> None:
    bad_stmts = [
        "INSERT INTO student VALUES (99, 'X', 20, 'Rome')",
        "UPDATE student SET age = 30 WHERE id = 1",
        "DROP TABLE student",
        "ATTACH DATABASE ':memory:' AS x",
        "PRAGMA writable_schema = ON",
        "CREATE TEMP TABLE tmp(a INT)",
    ]
    for stmt in bad_stmts:
        res = execute(sample_db, stmt)
        assert res.status == "forbidden", f"Expected forbidden for {stmt}, got {res.status}"


def test_timeout_and_row_cap(sample_db: Path) -> None:
    cte = (
        "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt) SELECT COUNT(*) FROM cnt"
    )
    res = execute(sample_db, cte, timeout_s=0.15, progress_handler_ops=1000)
    assert res.status == "timeout"

    res_large = execute(sample_db, "SELECT * FROM student", max_rows=2)
    assert res_large.status == "too_large"


def test_schema_and_syntax_errors(sample_db: Path) -> None:
    assert execute(sample_db, "SELECT * FROM no_such_table").status == "schema_error"
    assert execute(sample_db, "SELECT FROM WHERE").status == "syntax_error"


def test_extract_sql_variants() -> None:
    sql, err = extract_sql("```sql\nSELECT 1;\n```")
    assert sql == "SELECT 1" and err is None

    sql2, err2 = extract_sql("Here is the query: SELECT name FROM student; hope this helps!")
    assert sql2 == "SELECT name FROM student" and err2 is None

    sql3, err3 = extract_sql("SELECT 1; SELECT 2;")
    assert sql3 is None and err3 == "multi_statement"

    sql4, err4 = extract_sql("No SQL here at all.")
    assert sql4 is None and err4 == "no_sql"

    sql5, err5 = extract_sql("<think>reasoning</think>\nSELECT COUNT(*) FROM student")
    assert sql5 == "SELECT COUNT(*) FROM student" and err5 is None


def test_spider_and_bird_comparison_semantics(sample_db: Path) -> None:
    # Spider: ignores row order without ORDER BY; respects multiset & column permutation
    assert results_match(
        [(1, "a"), (2, "b")],
        [("b", 2), ("a", 1)],
        gold_sql="SELECT id, name FROM t",
        mode="spider_test_suite",
    )
    assert not results_match(
        [(1,), (1,)], [(1,)], gold_sql="SELECT x FROM t", mode="spider_test_suite"
    )
    assert not results_match(
        [(1,), (2,)], [(2,), (1,)], gold_sql="SELECT x FROM t ORDER BY x", mode="spider_test_suite"
    )
    assert results_match(
        [(None,)], [(None,)], gold_sql="SELECT age FROM student", mode="spider_test_suite"
    )
    assert results_match(
        [], [], gold_sql="SELECT * FROM student WHERE 1=0", mode="spider_test_suite"
    )

    # BIRD: set semantics (ignores duplicates, does NOT permute columns)
    assert results_match([(1,), (1,)], [(1,)], gold_sql="SELECT x FROM t", mode="bird_set")
    assert not results_match([(1, "a")], [("a", 1)], gold_sql="SELECT x, y FROM t", mode="bird_set")

    # Non-UTF-8 TEXT bytes decode with errors='ignore' in spider mode
    bad_db = sample_db.parent / "nonutf8.sqlite"
    conn = sqlite3.connect(bad_db)
    conn.execute("CREATE TABLE raw(v TEXT)")
    conn.execute("INSERT INTO raw VALUES (CAST(X'616263FF646566' AS TEXT))")
    conn.commit()
    conn.close()
    res = execute(bad_db, "SELECT v FROM raw", text_mode="spider")
    assert res.status == "ok" and res.rows == (("abcdef",),)


def test_error_taxonomy_and_parity(sample_db: Path) -> None:
    assert (
        classify_wrong_result("SELECT * FROM enrollment", "SELECT * FROM student") == "wrong:tables"
    )
    assert (
        classify_wrong_result(
            "SELECT s.name FROM student s JOIN enrollment e ON s.id = e.id",
            "SELECT s.name FROM student s JOIN enrollment e ON s.id = e.student_id",
        )
        == "wrong:joins"
    )
    assert (
        classify_wrong_result(
            "SELECT name FROM student WHERE age > 20", "SELECT name FROM student WHERE age > 25"
        )
        == "wrong:where"
    )
    assert (
        classify_wrong_result(
            "SELECT city FROM student GROUP BY age", "SELECT city FROM student GROUP BY city"
        )
        == "wrong:group_by"
    )
    assert (
        classify_wrong_result("SELECT MAX(age) FROM student", "SELECT MIN(age) FROM student")
        == "wrong:aggregates"
    )
    assert (
        classify_wrong_result("SELECT id FROM student", "SELECT name FROM student")
        == "wrong:select"
    )
    assert (
        classify_wrong_result(
            "SELECT name FROM student LIMIT 1", "SELECT name FROM student LIMIT 2"
        )
        == "wrong:order_limit"
    )
    assert (
        classify_wrong_result("SELECT city FROM student", "SELECT DISTINCT city FROM student")
        == "wrong:distinct"
    )
    assert (
        classify_wrong_result("SELECT * FROM (SELECT 1)", "SELECT * FROM (SELECT 2)")
        == "wrong:literals"
    )
    assert classify_wrong_result("NOT VALID SQL (((", "SELECT 1") == "unparsed"

    g_ok = grade(sample_db, "SELECT COUNT(*) FROM student", "SELECT COUNT(*) FROM student")
    assert g_ok.correct and g_ok.status == "ok" and g_ok.error_class is None

    items = [
        ("id1", sample_db, "SELECT COUNT(*) FROM student", "SELECT COUNT(*) FROM student"),
        ("id2", sample_db, "SELECT 999", "SELECT COUNT(*) FROM student"),
    ]
    agree, bad = check_parity(
        items,
        reference_grader=lambda db, p, g: grade(db, p, g).correct,
    )
    assert agree == 1.0 and bad == []

    agree2, bad2 = check_parity(items, reference_grader=lambda _db, _p, _g: True)
    assert agree2 == 0.5 and bad2 == ["id2"]
