"""Catastrophic-forgetting suite: MMLU-Pro letter grader and IFEval prompt-strict checker."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from llm_finetuning.runtime import Generator

_ANSWER_LETTER_RE = re.compile(r"(?:answer\s*(?:is|:)\s*\(?([A-J])\)?|\b([A-J])\b)", re.IGNORECASE)


@dataclass(frozen=True)
class ForgettingItem:
    item_id: str
    suite: str  # "mmlu_pro" | "ifeval"
    prompt: str
    expected: str  # letter A-J for mmlu_pro, or JSON-encoded instruction list for ifeval


@dataclass(frozen=True)
class ForgettingReport:
    mmlu_pro_acc: float
    ifeval_strict_acc: float
    mean_score: float
    n_mmlu_pro: int
    n_ifeval: int


def parse_mmlu_letter(text: str) -> str | None:
    """Extract the final multiple-choice answer letter (A-J) from model output."""
    cleaned = text.strip()
    if "</think>" in cleaned:
        cleaned = cleaned.split("</think>", 1)[1].strip()
    if not cleaned:
        return None
    if len(cleaned) == 1 and cleaned.upper() in "ABCDEFGHIJ":
        return cleaned.upper()
    explicit = re.findall(r"(?:answer\s*(?:is|:)\s*)\(?([A-J])\)?", cleaned, re.IGNORECASE)
    if explicit:
        return str(explicit[-1]).upper()
    matches = _ANSWER_LETTER_RE.findall(cleaned)
    for g1, g2 in reversed(matches):
        tok = g1 or g2
        if tok:
            return str(tok).upper()
    return None


def check_ifeval_instruction(response: str, instruction_id: str, kwargs: dict[str, Any]) -> bool:
    """Deterministic checker for core IFEval constraints (no nltk downloads required)."""
    text = response.strip()
    if "</think>" in text:
        text = text.split("</think>", 1)[1].strip()

    if instruction_id == "punctuation:no_comma":
        return "," not in text

    if instruction_id == "keywords:existence":
        kws = kwargs.get("keywords") or []
        lower = text.lower()
        return all(str(k).lower() in lower for k in kws)

    if instruction_id == "keywords:forbidden_words":
        kws = kwargs.get("forbidden_words") or []
        lower = text.lower()
        return all(str(k).lower() not in lower for k in kws)

    if instruction_id == "detectable_format:json_format":
        candidate = text
        if candidate.startswith("```"):
            lines = candidate.splitlines()
            if len(lines) >= 2 and lines[-1].strip().startswith("```"):
                candidate = "\n".join(lines[1:-1]).strip()
        try:
            json.loads(candidate)
            return True
        except Exception:
            return False

    if instruction_id == "length_constraints:number_words":
        n_words = len(text.split())
        target = int(kwargs.get("num_words", 0))
        rel = str(kwargs.get("relation", "at least")).lower()
        if "less" in rel:
            return n_words < target
        return n_words >= target

    raise ValueError(f"Unsupported IFEval instruction_id: {instruction_id!r}")


def check_ifeval_prompt(response: str, spec_json: str) -> bool:
    """Return True iff every constraint in a prompt's JSON spec passes (prompt-level strict)."""
    specs = json.loads(spec_json)
    if not isinstance(specs, list) or not specs:
        return False
    return all(
        check_ifeval_instruction(response, str(s["instruction_id"]), dict(s.get("kwargs") or {}))
        for s in specs
    )


def run_forgetting(
    gen: Generator,
    items: Sequence[ForgettingItem],
    *,
    max_tokens: int = 1024,
    seed: int = 42,
) -> ForgettingReport:
    """Evaluate a generator on MMLU-Pro + IFEval and return the combined forgetting report."""
    prompts = [it.prompt for it in items]
    completions = gen.generate(
        prompts, n=1, temperature=0.0, max_tokens=max_tokens, seed=seed, enable_thinking=False
    )

    mmlu_hits = 0
    mmlu_n = 0
    if_hits = 0
    if_n = 0

    for item, comps in zip(items, completions, strict=True):
        text = comps[0].text
        if item.suite == "mmlu_pro":
            mmlu_n += 1
            if parse_mmlu_letter(text) == item.expected.upper():
                mmlu_hits += 1
        elif item.suite == "ifeval":
            if_n += 1
            if check_ifeval_prompt(text, item.expected):
                if_hits += 1

    mmlu_acc = mmlu_hits / mmlu_n if mmlu_n else 0.0
    if_acc = if_hits / if_n if if_n else 0.0
    mean_score = 0.5 * (mmlu_acc + if_acc) if (mmlu_n and if_n) else (mmlu_acc or if_acc)
    return ForgettingReport(
        mmlu_pro_acc=mmlu_acc,
        ifeval_strict_acc=if_acc,
        mean_score=mean_score,
        n_mmlu_pro=mmlu_n,
        n_ifeval=if_n,
    )
