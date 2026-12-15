"""Catastrophic-forgetting suite: MMLU-Pro letter grader and IFEval prompt-strict checker."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from llm_finetuning.config import Params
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


def _cmp_relation(val: int, target: int, relation: str) -> bool:
    rel = relation.lower().strip()
    if "less" in rel:
        return val < target
    return val >= target


def _check_json_format(text: str, _kw: dict[str, Any]) -> bool:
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


def _check_nth_para_first_word(text: str, kw: dict[str, Any]) -> bool:
    target_p = int(kw.get("num_paragraphs", 0))
    nth = int(kw.get("nth_paragraph", 1))
    first_word = str(kw.get("first_word", "")).lower()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if len(paras) != target_p or nth < 1 or nth > len(paras):
        return False
    words = re.findall(r"\b\w+\b", paras[nth - 1])
    return bool(words) and words[0].lower() == first_word


def _check_response_language(text: str, kw: dict[str, Any]) -> bool:
    target_lang = str(kw.get("language", "en")).lower()
    try:
        from langdetect import detect

        return str(detect(text)).lower() == target_lang
    except Exception:
        return target_lang == "en" and any(c.isascii() and c.isalpha() for c in text)


def _check_two_responses(text: str, _kw: dict[str, Any]) -> bool:
    parts = [p.strip() for p in text.split("******") if p.strip()]
    return len(parts) == 2 and parts[0].lower() != parts[1].lower()


_IFEVAL_HANDLERS: dict[str, Any] = {
    "punctuation:no_comma": lambda t, _k: "," not in t,
    "keywords:existence": lambda t, k: all(
        str(w).lower() in t.lower() for w in (k.get("keywords") or [])
    ),
    "keywords:forbidden_words": lambda t, k: all(
        str(w).lower() not in t.lower() for w in (k.get("forbidden_words") or [])
    ),
    "keywords:frequency": lambda t, k: _cmp_relation(
        len(re.findall(re.escape(str(k.get("keyword", "")).lower()), t.lower()))
        if k.get("keyword")
        else 0,
        int(k.get("frequency", 0)),
        str(k.get("relation", "at least")),
    ),
    "keywords:letter_frequency": lambda t, k: _cmp_relation(
        t.lower().count(str(k.get("letter", "")).lower()) if k.get("letter") else 0,
        int(k.get("let_frequency", 0)),
        str(k.get("let_relation", "at least")),
    ),
    "detectable_format:json_format": _check_json_format,
    "detectable_format:number_bullet_lists": lambda t, k: (
        len(re.findall(r"^\s*(?:\*|-)\s+\S+", t, flags=re.MULTILINE))
        == int(k.get("num_bullets", 0))
    ),
    "detectable_format:number_highlighted_sections": lambda t, k: (
        len(re.findall(r"\*[^\n*]+\*", t)) >= int(k.get("num_highlights", 0))
    ),
    "detectable_format:multiple_sections": lambda t, k: (
        len(re.findall(rf"\b{re.escape(str(k.get('section_spliter', 'SECTION')))}\s+\d+", t))
        >= int(k.get("num_sections", 0))
    ),
    "detectable_format:title": lambda t, _k: bool(re.search(r"<<[^\n<>]+>>", t)),
    "detectable_format:constrained_response": lambda t, _k: any(
        opt in t for opt in ("My answer is yes.", "My answer is no.", "My answer is maybe.")
    ),
    "detectable_content:number_placeholders": lambda t, k: (
        len(re.findall(r"\[[^\n\[\]]+\]", t)) >= int(k.get("num_placeholders", 0))
    ),
    "detectable_content:postscript": lambda t, k: (
        str(k.get("postscript_marker", "P.S.")).lower() in t.lower()
    ),
    "length_constraints:number_words": lambda t, k: _cmp_relation(
        len(re.findall(r"\b\w+\b", t)),
        int(k.get("num_words", 0)),
        str(k.get("relation", "at least")),
    ),
    "length_constraints:number_sentences": lambda t, k: _cmp_relation(
        len([s for s in re.split(r"[.!?]+(?:\s+|$)", t) if s.strip()]),
        int(k.get("num_sentences", 0)),
        str(k.get("relation", "at least")),
    ),
    "length_constraints:number_paragraphs": lambda t, k: (
        len([p.strip() for p in re.split(r"\s*\*\*\*\s*", t) if p.strip()])
        == int(k.get("num_paragraphs", 0))
    ),
    "length_constraints:nth_paragraph_first_word": _check_nth_para_first_word,
    "change_case:english_capital": lambda t, _k: t == t.upper() and any(c.isalpha() for c in t),
    "change_case:english_lowercase": lambda t, _k: t == t.lower() and any(c.isalpha() for c in t),
    "change_case:capital_word_frequency": lambda t, k: _cmp_relation(
        len([w for w in re.findall(r"\b[A-Za-z]+\b", t) if w.isupper()]),
        int(k.get("capital_frequency", 0)),
        str(k.get("capital_relation", "at least")),
    ),
    "startend:end_checker": lambda t, k: (
        t.lower()
        .rstrip(" .!\"'")
        .endswith(str(k.get("end_phrase", "")).strip().lower().rstrip(" .!\"'"))
    ),
    "startend:quotation": lambda t, _k: len(t) >= 2 and t.startswith('"') and t.endswith('"'),
    "combination:two_responses": _check_two_responses,
    "combination:repeat_prompt": lambda t, k: t.lower().startswith(
        str(k.get("prompt_to_repeat", "")).strip().lower()
    ),
    "language:response_language": _check_response_language,
}


def check_ifeval_instruction(response: str, instruction_id: str, kwargs: dict[str, Any]) -> bool:
    """Deterministic checker covering all 25 standard Google IFEval constraints."""
    text = response.strip()
    if "</think>" in text:
        text = text.split("</think>", 1)[1].strip()
    handler = _IFEVAL_HANDLERS.get(instruction_id)
    if handler is None:
        raise ValueError(f"Unsupported IFEval instruction_id: {instruction_id!r}")
    return bool(handler(text, kwargs))


def check_ifeval_prompt(response: str, spec_json: str) -> bool:
    """Return True iff every constraint in a prompt's JSON spec passes (prompt-level strict)."""
    specs = json.loads(spec_json)
    if not isinstance(specs, list) or not specs:
        return False
    return all(
        check_ifeval_instruction(response, str(s["instruction_id"]), dict(s.get("kwargs") or {}))
        for s in specs
    )


def load_forgetting_items(params: Params, root: Path) -> list[ForgettingItem]:
    """Load (and cache) the deterministic 300 MMLU-Pro + 200 IFEval forgetting suite."""
    cache_path = root / "data/forgetting_items.jsonl"
    if cache_path.exists():
        items: list[ForgettingItem] = []
        for line in cache_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            items.append(
                ForgettingItem(
                    item_id=str(r["item_id"]),
                    suite=str(r["suite"]),
                    prompt=str(r["prompt"]),
                    expected=str(r["expected"]),
                )
            )
        return items

    from datasets import load_dataset  # type: ignore[import-untyped]

    rng = np.random.default_rng(params.seed)
    items = []

    # 1. MMLU-Pro stratified sample (n=300)
    mmlu_cfg = params.data.forgetting.mmlu_pro
    mmlu_ds = load_dataset(mmlu_cfg.hf_id, split="test", revision=mmlu_cfg.revision)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in mmlu_ds:
        by_cat[str(row.get(mmlu_cfg.stratify or "category", "other"))].append(dict(row))
    cats = sorted(by_cat.keys())
    per_cat = max(1, mmlu_cfg.n // max(1, len(cats)))
    selected_mmlu: list[dict[str, Any]] = []
    leftovers: list[dict[str, Any]] = []
    for cat in cats:
        pool = by_cat[cat]
        order = rng.permutation(len(pool)).tolist()
        take = min(per_cat, len(pool))
        for i in order[:take]:
            selected_mmlu.append(pool[i])
        for i in order[take:]:
            leftovers.append(pool[i])
    need = mmlu_cfg.n - len(selected_mmlu)
    if need > 0 and leftovers:
        extra_idx = rng.choice(len(leftovers), size=min(need, len(leftovers)), replace=False)
        selected_mmlu.extend(leftovers[int(i)] for i in sorted(extra_idx.tolist()))
    selected_mmlu = selected_mmlu[: mmlu_cfg.n]

    letters = "ABCDEFGHIJ"
    for row in selected_mmlu:
        opts = list(row.get("options") or [])
        opts_txt = "\n".join(f"({letters[i]}) {opt}" for i, opt in enumerate(opts[:10]))
        prompt = (
            "Answer the following multiple-choice question. Respond with 'Answer: X' where X is "
            f"the correct option letter.\n\nQuestion: {row['question']}\n\n{opts_txt}\n\nAnswer:"
        )
        items.append(
            ForgettingItem(
                item_id=f"mmlu_pro:{row.get('question_id', len(items))}",
                suite="mmlu_pro",
                prompt=prompt,
                expected=str(row["answer"]).strip().upper(),
            )
        )

    # 2. IFEval seeded sample (n=200)
    if_cfg = params.data.forgetting.ifeval
    if_ds = load_dataset(if_cfg.hf_id, split="train", revision=if_cfg.revision)
    if_rows = [dict(r) for r in if_ds]
    if_idx = sorted(
        rng.choice(len(if_rows), size=min(if_cfg.n, len(if_rows)), replace=False).tolist()
    )
    for i in if_idx:
        row = if_rows[int(i)]
        inst_ids = list(row.get("instruction_id_list") or [])
        kw_list = list(row.get("kwargs") or [])
        specs = [
            {
                "instruction_id": str(iid),
                "kwargs": {k: v for k, v in dict(kw or {}).items() if v is not None},
            }
            for iid, kw in zip(inst_ids, kw_list, strict=True)
        ]
        items.append(
            ForgettingItem(
                item_id=f"ifeval:{row.get('key', i)}",
                suite="ifeval",
                prompt=str(row["prompt"]),
                expected=json.dumps(specs),
            )
        )

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with cache_path.open("w", encoding="utf-8") as f:
        for it in items:
            f.write(
                json.dumps(
                    {
                        "item_id": it.item_id,
                        "suite": it.suite,
                        "prompt": it.prompt,
                        "expected": it.expected,
                    }
                )
                + "\n"
            )
    return items


def run_forgetting_detailed(
    gen: Generator,
    items: Sequence[ForgettingItem],
    *,
    max_tokens: int = 1024,
    seed: int = 42,
) -> tuple[ForgettingReport, list[dict[str, Any]]]:
    """Evaluate a generator on MMLU-Pro + IFEval and return summary + per-item outcomes."""
    prompts = [it.prompt for it in items]
    completions = gen.generate(
        prompts, n=1, temperature=0.0, max_tokens=max_tokens, seed=seed, enable_thinking=False
    )

    mmlu_hits = 0
    mmlu_n = 0
    if_hits = 0
    if_n = 0
    rows: list[dict[str, Any]] = []

    for item, comps in zip(items, completions, strict=True):
        text = comps[0].text
        ok = False
        if item.suite == "mmlu_pro":
            mmlu_n += 1
            ok = parse_mmlu_letter(text) == item.expected.upper()
            if ok:
                mmlu_hits += 1
        elif item.suite == "ifeval":
            if_n += 1
            ok = check_ifeval_prompt(text, item.expected)
            if ok:
                if_hits += 1
        rows.append({"item_id": item.item_id, "suite": item.suite, "ok": ok})

    mmlu_acc = mmlu_hits / mmlu_n if mmlu_n else 0.0
    if_acc = if_hits / if_n if if_n else 0.0
    mean_score = 0.5 * (mmlu_acc + if_acc) if (mmlu_n and if_n) else (mmlu_acc or if_acc)
    rep = ForgettingReport(
        mmlu_pro_acc=mmlu_acc,
        ifeval_strict_acc=if_acc,
        mean_score=mean_score,
        n_mmlu_pro=mmlu_n,
        n_ifeval=if_n,
    )
    return rep, rows


def run_forgetting(
    gen: Generator,
    items: Sequence[ForgettingItem],
    *,
    max_tokens: int = 1024,
    seed: int = 42,
) -> ForgettingReport:
    """Evaluate a generator on MMLU-Pro + IFEval and return the combined forgetting report."""
    rep, _ = run_forgetting_detailed(gen, items, max_tokens=max_tokens, seed=seed)
    return rep
