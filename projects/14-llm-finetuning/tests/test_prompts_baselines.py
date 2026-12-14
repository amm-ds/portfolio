"""Offline tests for prompts, TF-IDF retriever, F0 substitution, voting, and repair."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from llm_finetuning.baselines import f0_substitute, run_arm, run_f0, self_consistency_vote
from llm_finetuning.data import Example
from llm_finetuning.prompts import Retriever, render_user_prompt, serialize_schema
from llm_finetuning.runtime import Completion


def test_schema_serialization_and_prompt_fallback(
    sample_db: Path, sample_examples: list[Example]
) -> None:
    s_val = serialize_schema(sample_db, include_values=True)
    s_noval = serialize_schema(sample_db, include_values=False)
    assert "Sample values:" in s_val
    assert "Sample values:" not in s_noval

    ret = Retriever().fit(sample_examples)
    shots = ret.top_k("How many students?", k=2)
    assert len(shots) == 2
    assert all(s.item_id.startswith("spider_train:") for s in shots)

    bird_ex = Example(
        item_id="bird_dev:1",
        db_id="school",
        question="Count Madrid students",
        gold_sql="SELECT COUNT(*) FROM student WHERE city = 'Madrid'",
        db_path=sample_db,
        evidence="Madrid is a city in Spain",
    )
    p_bird, meta = render_user_prompt(bird_ex, s_val, shots, schema_without_values=s_noval)
    assert "External knowledge: Madrid is a city in Spain" in p_bird
    assert meta["dropped_values"] is False and meta["shots_used"] == 2

    # Tiny token budget forces dropping values and shots
    _, meta_small = render_user_prompt(
        sample_examples[0], s_val, shots, schema_without_values=s_noval, max_prompt_tokens=20
    )
    assert meta_small["dropped_values"] is True and meta_small["shots_used"] == 0


def test_f0_and_self_consistency_vote_and_repair(
    sample_db: Path, sample_examples: list[Example], fake_generator_cls: Any
) -> None:
    ret = Retriever().fit(sample_examples)
    f0_preds = run_f0([sample_examples[0]], ret)
    assert len(f0_preds) == 1 and f0_preds[0].arm == "F0"
    assert "student" in f0_substitute("SELECT COUNT(*) FROM students", sample_db).lower()

    # Voting: 2 candidates return 3, 1 candidate returns 1, 1 candidate errors -> majority (3) wins
    comps = [
        Completion("SELECT * FROM bad_table", 10, 5, 0, 0.1, "fake"),
        Completion("SELECT 1", 10, 5, 0, 0.1, "fake"),
        Completion("SELECT COUNT(*) FROM student", 10, 5, 0, 0.1, "fake"),
        Completion("SELECT COUNT(id) FROM student", 10, 5, 0, 0.1, "fake"),
    ]
    idx, sql, res = self_consistency_vote(comps, sample_db)
    assert idx == 2 and res.status == "ok" and "COUNT" in sql.upper()

    # All-error -> triggers single repair round
    gen = fake_generator_cls([["SELECT * FROM nonexistent"], ["SELECT COUNT(*) FROM student"]])
    preds = run_arm("F2", [sample_examples[0]], gen, retriever=ret, shots=1, n=1, repair=True)
    assert preds[0].repaired is True
    assert "student" in preds[0].sql.lower()
    assert len(gen.calls) == 2
