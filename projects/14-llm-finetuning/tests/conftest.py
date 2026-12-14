"""Shared offline test fixtures: autouse socket blocker, tiny SQLite DB, and FakeGenerator."""

from __future__ import annotations

import socket
import sqlite3
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest
from llm_finetuning.data import Example
from llm_finetuning.runtime import Completion


@pytest.fixture(autouse=True)
def _block_network(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    def _deny(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("Network access is blocked in offline unit tests")

    monkeypatch.setattr(socket.socket, "connect", _deny)
    yield


@pytest.fixture()
def sample_db(tmp_path: Path) -> Path:
    db = tmp_path / "school.sqlite"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE student (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER,
            city TEXT
        );
        CREATE TABLE enrollment (
            id INTEGER PRIMARY KEY,
            student_id INTEGER REFERENCES student(id),
            course TEXT NOT NULL,
            score REAL
        );
        INSERT INTO student VALUES (1, 'Alice', 22, 'Madrid');
        INSERT INTO student VALUES (2, 'Bob', 25, 'Madrid');
        INSERT INTO student VALUES (3, 'Cara', NULL, 'Berlin');
        INSERT INTO enrollment VALUES (10, 1, 'Math', 9.0);
        INSERT INTO enrollment VALUES (11, 1, 'CS', 8.5);
        INSERT INTO enrollment VALUES (12, 2, 'Math', 7.0);
        """
    )
    conn.commit()
    conn.close()
    return db


@pytest.fixture()
def sample_examples(sample_db: Path) -> list[Example]:
    return [
        Example(
            item_id="spider_train:0",
            db_id="school",
            question="How many students are there?",
            gold_sql="SELECT COUNT(*) FROM student",
            db_path=sample_db,
        ),
        Example(
            item_id="spider_train:1",
            db_id="school",
            question="List distinct cities of students.",
            gold_sql="SELECT DISTINCT city FROM student",
            db_path=sample_db,
        ),
        Example(
            item_id="spider_train:2",
            db_id="school",
            question="What is the average score per course?",
            gold_sql="SELECT course, AVG(score) FROM enrollment GROUP BY course",
            db_path=sample_db,
        ),
    ]


@pytest.fixture()
def fake_generator_cls() -> type[FakeGenerator]:
    return FakeGenerator


class FakeGenerator:
    """Deterministic scripted Generator for offline tests."""

    def __init__(self, responses: list[list[str]]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, object]] = []

    def generate(
        self,
        prompts: Sequence[str],
        *,
        n: int = 1,
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: int = 42,
        enable_thinking: bool = False,
    ) -> list[list[Completion]]:
        self.calls.append(
            {
                "n_prompts": len(prompts),
                "n": n,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "seed": seed,
                "enable_thinking": enable_thinking,
            }
        )
        out: list[list[Completion]] = []
        for idx, _ in enumerate(prompts):
            texts = self._responses.pop(0) if self._responses else ["SELECT 1"]
            out.append(
                [
                    Completion(
                        text=t,
                        prompt_tokens=20,
                        output_tokens=10,
                        thinking_tokens=5 if enable_thinking else 0,
                        latency_s=0.05,
                        model_id_served="fake-model",
                    )
                    for t in texts[:n]
                ]
            )
            _ = idx
        return out
