"""Read-only SQLite execution, Spider/BIRD comparison, error taxonomy, and parity checks."""

from __future__ import annotations

import itertools
import re
import sqlite3
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import sqlglot
from sqlglot import exp

ExecStatus = Literal[
    "ok",
    "no_sql",
    "multi_statement",
    "forbidden",
    "syntax_error",
    "schema_error",
    "runtime_error",
    "timeout",
    "too_large",
]
CompareMode = Literal["spider_test_suite", "bird_set"]
TextMode = Literal["spider", "bird"]

_ALLOWED_AUTHORIZER_ACTIONS = frozenset(
    {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
        getattr(sqlite3, "SQLITE_RECURSIVE", 33),
    }
)
_FENCE_RE = re.compile(r"```(?:sql|sqlite)?\s*\n(.*?)```", re.IGNORECASE | re.DOTALL)
_STMT_START_RE = re.compile(r"\b(?:SELECT|WITH)\b", re.IGNORECASE)
_FORBIDDEN_HEAD_RE = re.compile(
    r"^\s*(?:INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ExecResult:
    status: ExecStatus
    rows: tuple[tuple[object, ...], ...] | None
    error: str | None
    elapsed_s: float


@dataclass(frozen=True)
class Grade:
    correct: bool
    status: ExecStatus
    error_class: str | None


def _split_sql_statements(text: str) -> list[str]:
    """Split semicolon-delimited statements outside single/double quotes."""
    stmts: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote is not None:
            buf.append(ch)
            if ch == quote:
                if i + 1 < len(text) and text[i + 1] == quote:
                    buf.append(text[i + 1])
                    i += 1
                else:
                    quote = None
        elif ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == ";":
            piece = "".join(buf).strip()
            if piece:
                stmts.append(piece)
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


def extract_sql(text: str) -> tuple[str | None, ExecStatus | None]:
    """Extract a single SQL statement from model output.

    Returns ``(sql, None)`` on success, or ``(None, 'no_sql' | 'multi_statement' | 'forbidden')``.
    """
    cleaned = text.strip()
    if "</think>" in cleaned:
        cleaned = cleaned.split("</think>", 1)[1].strip()
    if not cleaned:
        return None, "no_sql"

    fence_matches = _FENCE_RE.findall(cleaned)
    candidate = fence_matches[-1].strip() if fence_matches else cleaned

    if _FORBIDDEN_HEAD_RE.match(candidate):
        return None, "forbidden"

    if not fence_matches:
        m = _STMT_START_RE.search(candidate)
        if m is None:
            return None, "no_sql"
        candidate = candidate[m.start() :].strip()
        # Strip trailing prose after the first semicolon when there is no second SQL statement
        if ";" in candidate:
            first, rest = candidate.split(";", 1)
            rest_s = rest.strip()
            if rest_s and (_STMT_START_RE.match(rest_s) or _FORBIDDEN_HEAD_RE.match(rest_s)):
                return None, "multi_statement"
            candidate = first.strip()

    stmts = _split_sql_statements(candidate)
    if not stmts:
        return None, "no_sql"
    if len(stmts) > 1:
        return None, "multi_statement"
    stmt = stmts[0]
    if _FORBIDDEN_HEAD_RE.match(stmt):
        return None, "forbidden"
    return stmt, None


def _authorizer(
    action: int,
    _arg1: str | None,
    _arg2: str | None,
    _dbname: str | None,
    _source: str | None,
) -> int:
    if action in _ALLOWED_AUTHORIZER_ACTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def _map_sqlite_error(err: sqlite3.Error) -> ExecStatus:
    msg = str(err).lower()
    if "not authorized" in msg or "readonly" in msg or "attempt to write" in msg:
        return "forbidden"
    if "interrupted" in msg:
        return "timeout"
    if "no such table" in msg or "no such column" in msg or "ambiguous column" in msg:
        return "schema_error"
    if "syntax error" in msg or "incomplete input" in msg:
        return "syntax_error"
    return "runtime_error"


def execute(
    db_path: Path,
    sql: str,
    *,
    timeout_s: float = 30.0,
    max_rows: int = 100000,
    progress_handler_ops: int = 10000,
    text_mode: TextMode = "spider",
) -> ExecResult:
    """Execute ``sql`` against ``db_path`` in strict read-only mode with timeout and row cap."""
    t0 = time.perf_counter()
    if _FORBIDDEN_HEAD_RE.match(sql):
        return ExecResult("forbidden", None, "forbidden statement", time.perf_counter() - t0)

    uri = f"file:{db_path}?mode=ro&immutable=1"
    conn = sqlite3.connect(uri, uri=True)
    try:
        if text_mode == "spider":
            conn.text_factory = lambda b: b.decode("utf-8", errors="ignore")
        conn.execute("PRAGMA query_only=ON")
        conn.set_authorizer(_authorizer)
        deadline = time.perf_counter() + timeout_s

        def _check_deadline() -> int:
            return 1 if time.perf_counter() > deadline else 0

        conn.set_progress_handler(_check_deadline, progress_handler_ops)
        cur = conn.execute(sql)
        rows = cur.fetchmany(max_rows + 1)
        if len(rows) > max_rows:
            return ExecResult(
                "too_large",
                None,
                f"exceeded max_rows={max_rows}",
                time.perf_counter() - t0,
            )
        return ExecResult(
            "ok",
            tuple(tuple(r) for r in rows),
            None,
            time.perf_counter() - t0,
        )
    except sqlite3.Error as err:
        return ExecResult(
            _map_sqlite_error(err),
            None,
            str(err),
            time.perf_counter() - t0,
        )
    finally:
        conn.close()


def _quick_rejected(
    gold_rows: Sequence[tuple[object, ...]],
    pred_rows: Sequence[tuple[object, ...]],
    order_matters: bool,
) -> bool:
    if len(gold_rows) != len(pred_rows):
        return True
    if not gold_rows:
        return False
    if len(gold_rows[0]) != len(pred_rows[0]):
        return True
    if order_matters:
        return any(Counter(g) != Counter(p) for g, p in zip(gold_rows, pred_rows, strict=True))
    return Counter(frozenset(Counter(r).items()) for r in gold_rows) != Counter(
        frozenset(Counter(r).items()) for r in pred_rows
    )


def _permute_rows(
    rows: Sequence[tuple[object, ...]], perm: tuple[int, ...]
) -> list[tuple[object, ...]]:
    return [tuple(row[i] for i in perm) for row in rows]


def result_eq_spider(
    gold_rows: Sequence[tuple[object, ...]],
    pred_rows: Sequence[tuple[object, ...]],
    *,
    order_matters: bool,
) -> bool:
    """Official Spider test-suite execution equivalence (multiset + column permutation)."""
    if len(gold_rows) != len(pred_rows):
        return False
    if not gold_rows:
        return True
    ncols = len(gold_rows[0])
    if len(pred_rows[0]) != ncols:
        return False

    # Fast exact check before trying column permutations
    if order_matters:
        if list(gold_rows) == list(pred_rows):
            return True
    elif Counter(gold_rows) == Counter(pred_rows):
        return True

    if _quick_rejected(gold_rows, pred_rows, order_matters):
        return False

    # Column-set pruning: only permute columns whose value multisets match
    gold_cols = [Counter(row[c] for row in gold_rows) for c in range(ncols)]
    pred_cols = [Counter(row[c] for row in pred_rows) for c in range(ncols)]
    candidates: list[list[int]] = []
    for gc in gold_cols:
        opts = [idx for idx, pc in enumerate(pred_cols) if pc == gc]
        if not opts:
            return False
        candidates.append(opts)

    gold_counter = Counter(gold_rows)
    gold_list = list(gold_rows)
    for perm in itertools.product(*candidates):
        if len(set(perm)) != ncols:
            continue
        permuted = _permute_rows(pred_rows, perm)
        if order_matters:
            if permuted == gold_list:
                return True
        elif Counter(permuted) == gold_counter:
            return True
    return False


def results_match(
    gold_rows: Sequence[tuple[object, ...]],
    pred_rows: Sequence[tuple[object, ...]],
    *,
    gold_sql: str,
    mode: CompareMode,
) -> bool:
    """Compare result tables using Spider or BIRD official semantics."""
    if mode == "bird_set":
        return set(pred_rows) == set(gold_rows)
    order_matters = "order by" in gold_sql.lower()
    return result_eq_spider(gold_rows, pred_rows, order_matters=order_matters)


def _norm_sql_list(nodes: Sequence[exp.Expr]) -> list[str]:
    return sorted(n.sql(dialect="sqlite").lower() for n in nodes)


def classify_wrong_result(pred_sql: str, gold_sql: str) -> str:
    """Assign the first differing SQL component in deterministic priority order."""
    try:
        pred_ast = sqlglot.parse_one(pred_sql, read="sqlite")
        gold_ast = sqlglot.parse_one(gold_sql, read="sqlite")
    except Exception:
        return "unparsed"

    pred_tables = sorted(t.name.lower() for t in pred_ast.find_all(exp.Table) if t.name)
    gold_tables = sorted(t.name.lower() for t in gold_ast.find_all(exp.Table) if t.name)
    if pred_tables != gold_tables:
        return "wrong:tables"

    pred_joins = _norm_sql_list(list(pred_ast.find_all(exp.Join)))
    gold_joins = _norm_sql_list(list(gold_ast.find_all(exp.Join)))
    if pred_joins != gold_joins:
        return "wrong:joins"

    pred_where = _norm_sql_list(list(pred_ast.find_all(exp.Where)))
    gold_where = _norm_sql_list(list(gold_ast.find_all(exp.Where)))
    if pred_where != gold_where:
        return "wrong:where"

    pred_group = _norm_sql_list(list(pred_ast.find_all(exp.Group)))
    gold_group = _norm_sql_list(list(gold_ast.find_all(exp.Group)))
    if pred_group != gold_group:
        return "wrong:group_by"

    pred_aggs = _norm_sql_list([n for n in pred_ast.walk() if isinstance(n, exp.AggFunc)])
    gold_aggs = _norm_sql_list([n for n in gold_ast.walk() if isinstance(n, exp.AggFunc)])
    if pred_aggs != gold_aggs:
        return "wrong:aggregates"

    pred_select = _norm_sql_list(
        list(pred_ast.expressions) if isinstance(pred_ast, exp.Select) else []
    )
    gold_select = _norm_sql_list(
        list(gold_ast.expressions) if isinstance(gold_ast, exp.Select) else []
    )
    if pred_select != gold_select:
        return "wrong:select"

    pred_ord = _norm_sql_list(list(pred_ast.find_all(exp.Order))) + _norm_sql_list(
        list(pred_ast.find_all(exp.Limit))
    )
    gold_ord = _norm_sql_list(list(gold_ast.find_all(exp.Order))) + _norm_sql_list(
        list(gold_ast.find_all(exp.Limit))
    )
    if pred_ord != gold_ord:
        return "wrong:order_limit"

    pred_dist = bool(pred_ast.find(exp.Distinct))
    gold_dist = bool(gold_ast.find(exp.Distinct))
    if pred_dist != gold_dist:
        return "wrong:distinct"

    pred_lits = _norm_sql_list(list(pred_ast.find_all(exp.Literal)))
    gold_lits = _norm_sql_list(list(gold_ast.find_all(exp.Literal)))
    if pred_lits != gold_lits:
        return "wrong:literals"

    return "wrong:other"


def grade(
    db_path: Path,
    pred_text: str,
    gold_sql: str,
    *,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
    max_rows: int = 100000,
    progress_handler_ops: int = 10000,
    gold_rows: tuple[tuple[object, ...], ...] | None = None,
) -> Grade:
    """Grade one predicted completion or SQL string against ``gold_sql``."""
    pred_sql, extract_err = extract_sql(pred_text)
    if extract_err is not None or pred_sql is None:
        st: ExecStatus = extract_err or "no_sql"
        return Grade(correct=False, status=st, error_class=st)

    text_mode: TextMode = "spider" if mode == "spider_test_suite" else "bird"
    if gold_rows is None:
        g_res = execute(
            db_path,
            gold_sql,
            timeout_s=timeout_s,
            max_rows=max_rows,
            progress_handler_ops=progress_handler_ops,
            text_mode=text_mode,
        )
        if g_res.status != "ok" or g_res.rows is None:
            return Grade(correct=False, status=g_res.status, error_class=f"gold_{g_res.status}")
        gold_rows = g_res.rows

    p_res = execute(
        db_path,
        pred_sql,
        timeout_s=timeout_s,
        max_rows=max_rows,
        progress_handler_ops=progress_handler_ops,
        text_mode=text_mode,
    )
    if p_res.status != "ok" or p_res.rows is None:
        return Grade(correct=False, status=p_res.status, error_class=p_res.status)

    if results_match(gold_rows, p_res.rows, gold_sql=gold_sql, mode=mode):
        return Grade(correct=True, status="ok", error_class=None)

    return Grade(
        correct=False,
        status="ok",
        error_class=classify_wrong_result(pred_sql, gold_sql),
    )


def check_parity(
    items: Sequence[tuple[str, Path, str, str]],
    *,
    reference_grader: Callable[[Path, str, str], bool],
    mode: CompareMode = "spider_test_suite",
) -> tuple[float, list[str]]:
    """Compare our ``grade`` against a reference grader; return ``(agreement, disagree_ids)``."""
    if not items:
        return 1.0, []
    disagree: list[str] = []
    for item_id, db_path, pred_sql, gold_sql in items:
        ours = grade(db_path, pred_sql, gold_sql, mode=mode).correct
        ref = bool(reference_grader(db_path, pred_sql, gold_sql))
        if ours != ref:
            disagree.append(item_id)
    agreement = (len(items) - len(disagree)) / len(items)
    return agreement, disagree
