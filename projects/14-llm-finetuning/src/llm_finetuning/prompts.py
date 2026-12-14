"""Schema serialisation, train-only TF-IDF few-shot retrieval, and prompt rendering."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from llm_finetuning.data import Example


def serialize_schema(
    db_path: Path,
    *,
    include_values: bool = True,
    sample_values_per_column: int = 3,
    max_value_chars: int = 40,
) -> str:
    """Serialize a SQLite database's CREATE TABLE statements plus deterministic sample values."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro&immutable=1", uri=True)
    try:
        conn.text_factory = lambda b: b.decode("utf-8", errors="ignore")
        tables = conn.execute(
            "SELECT name, sql FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        blocks: list[str] = []
        for tbl_name, ddl in tables:
            if not ddl:
                continue
            lines = [str(ddl).strip() + ";"]
            if include_values and sample_values_per_column > 0:
                cols = [r[1] for r in conn.execute(f'PRAGMA table_info("{tbl_name}")').fetchall()]
                samples: list[str] = []
                for col in cols:
                    vals = conn.execute(
                        f'SELECT DISTINCT "{col}" FROM "{tbl_name}" '  # noqa: S608
                        f'WHERE "{col}" IS NOT NULL ORDER BY "{col}" LIMIT ?',
                        (sample_values_per_column,),
                    ).fetchall()
                    if vals:
                        rendered = [str(v[0])[:max_value_chars] for v in vals]
                        samples.append(f"{col}: {', '.join(rendered)}")
                if samples:
                    lines.append("-- Sample values: " + " | ".join(samples))
            blocks.append("\n".join(lines))
        return "\n\n".join(blocks)
    finally:
        conn.close()


class Retriever:
    """Train-only TF-IDF (word 1-2 gram) retriever for few-shot examples and F0."""

    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        self._examples: list[Example] = []
        self._matrix: object | None = None

    def fit(self, train_examples: Sequence[Example]) -> Retriever:
        self._examples = list(train_examples)
        if not self._examples:
            raise ValueError("Cannot fit Retriever on empty train set")
        self._matrix = self._vectorizer.fit_transform([e.question for e in self._examples])
        return self

    def top_k(self, question: str, k: int) -> list[Example]:
        if self._matrix is None or not self._examples:
            raise RuntimeError("Retriever must be fit before calling top_k")
        if k <= 0:
            return []
        q_vec = self._vectorizer.transform([question])
        scores = np.asarray((self._matrix @ q_vec.T).toarray()).ravel()
        order = np.argsort(-scores, kind="stable")[:k]
        return [self._examples[int(i)] for i in order]


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def render_user_prompt(
    example: Example,
    schema_with_values: str,
    shots: Sequence[Example] = (),
    *,
    schema_without_values: str | None = None,
    bird_evidence_line: str = "External knowledge: {evidence}",
    max_prompt_tokens: int = 6144,
) -> tuple[str, dict[str, int | bool]]:
    """Build the deterministic user prompt with token-budget fallback (drop values, then shots)."""
    dropped_values = False
    kept_shots = list(shots)

    def _assemble(schema: str, active_shots: Sequence[Example]) -> str:
        parts: list[str] = [
            "You are a SQLite expert. Given the database schema and a question, "
            "write one valid SQLite SELECT query. Return only SQL.",
            f"Database: {example.db_id}\nSchema:\n{schema}",
        ]
        if active_shots:
            shot_lines = [
                f"Example {i + 1}:\nQuestion: {s.question}\nSQL: {s.gold_sql}"
                for i, s in enumerate(active_shots)
            ]
            parts.append("Few-shot examples:\n" + "\n\n".join(shot_lines))
        if example.evidence:
            parts.append(bird_evidence_line.format(evidence=example.evidence))
        parts.append(f"Question: {example.question}\nSQL:")
        return "\n\n".join(parts)

    schema_cur = schema_with_values
    prompt = _assemble(schema_cur, kept_shots)
    if _estimate_tokens(prompt) > max_prompt_tokens and schema_without_values is not None:
        schema_cur = schema_without_values
        dropped_values = True
        prompt = _assemble(schema_cur, kept_shots)

    while _estimate_tokens(prompt) > max_prompt_tokens and kept_shots:
        kept_shots.pop()
        prompt = _assemble(schema_cur, kept_shots)

    meta: dict[str, int | bool] = {
        "dropped_values": dropped_values,
        "shots_used": len(kept_shots),
        "est_tokens": _estimate_tokens(prompt),
    }
    return prompt, meta
