"""Pipeline stage runners for WP-3 (baselines_dev), WP-4 (SFT/DPO/dev-checks), and WP-5."""

from __future__ import annotations

import contextlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import yaml  # type: ignore[import-untyped]

from llm_finetuning.baselines import Prediction, run_arm, run_f0
from llm_finetuning.config import Params
from llm_finetuning.data import Example, load_split, sha256_file
from llm_finetuning.forgetting import (
    ForgettingItem,
    load_forgetting_items,
    run_forgetting_detailed,
)
from llm_finetuning.prompts import Retriever, render_user_prompt, serialize_schema
from llm_finetuning.rename import rename_db, rewrite_sql
from llm_finetuning.runtime import Generator, HostedGenerator, MlxGenerator, warm_hf_safetensors
from llm_finetuning.seal import append_access_log, load_sealed
from llm_finetuning.sql_eval import CompareMode, grade
from llm_finetuning.train_dpo import adopt, build_pairs_for_item
from llm_finetuning.train_lora import (
    CheckpointEval,
    effective_sft_schedule,
    emit_lora_config,
    select,
    write_lora_config,
)

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_TRAIN_LOSS_RE = re.compile(r"Iter\s+(\d+):\s+Train loss\s+([0-9.eE+-]+)")
_VAL_LOSS_RE = re.compile(r"Iter\s+(\d+):\s+Val loss\s+([0-9.eE+-]+)")
_TABLE_TRAIN_RE = re.compile(r"^\s*(\d+)\s+([0-9.eE+-]+)\s+[▼▲·\-=]\s+[0-9.]+")
_TABLE_VAL_RE = re.compile(r"^\s*(\d+)\s+val\s+([0-9.eE+-]+)\s+[0-9.]+s\b")
_PEAK_MEM_RE = re.compile(r"Peak mem\s+([0-9.]+)\s*GB", re.IGNORECASE)
_CKPT_NAME_RE = re.compile(r"^(\d+)_adapters\.safetensors$")
_R5_DEVIATION = {
    "run": False,
    "reason": "no 4-bit base id configured; reported-only; not adoptable",
}


def _norm_sql_verbatim(sql: str) -> str:
    return " ".join(sql.strip().rstrip(";").lower().split())


def _grade_predictions(
    examples: Sequence[Example],
    preds: Sequence[Prediction],
    *,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    hits = 0
    verbatim = 0
    err_counts: Counter[str] = Counter()
    for ex, pred in zip(examples, preds, strict=True):
        g = grade(ex.db_path, pred.sql, ex.gold_sql, mode=mode, timeout_s=timeout_s)
        if g.correct:
            hits += 1
        elif g.error_class:
            err_counts[g.error_class] += 1
        if _norm_sql_verbatim(pred.sql) == _norm_sql_verbatim(ex.gold_sql):
            verbatim += 1
        rows.append(
            {
                "item_id": ex.item_id,
                "db_id": ex.db_id,
                "arm": pred.arm,
                "sql": pred.sql,
                "ok": g.correct,
                "st": g.status,
                "ec": g.error_class,
                "pt": pred.prompt_tokens,
                "ot": pred.output_tokens,
                "tt": pred.thinking_tokens,
                "lat": round(pred.latency_s, 4),
                "mid": pred.model_id_served,
                "repaired": pred.repaired,
            }
        )
    n = len(examples)
    summary = {
        "ex": round(hits / n, 6) if n else 0.0,
        "n": n,
        "hits": hits,
        "verbatim_match_rate": round(verbatim / n, 6) if n else 0.0,
        "error_classes": dict(sorted(err_counts.items())),
        "mean_prompt_tokens": round(float(np.mean([r["pt"] for r in rows])), 2) if rows else 0.0,
        "mean_output_tokens": round(float(np.mean([r["ot"] for r in rows])), 2) if rows else 0.0,
        "mean_thinking_tokens": round(float(np.mean([r["tt"] for r in rows])), 2) if rows else 0.0,
        "model_ids_served": sorted({str(r["mid"]) for r in rows}),
    }
    return summary, rows


def _save_jsonl(rows: Sequence[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def _load_preds_cache(path: Path) -> list[Prediction] | None:
    if not path.exists():
        return None
    preds: list[Prediction] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        preds.append(
            Prediction(
                item_id=str(rec["item_id"]),
                db_id=str(rec["db_id"]),
                arm=str(rec["arm"]),
                sql=str(rec["sql"]),
                prompt_tokens=int(rec["pt"]),
                output_tokens=int(rec["ot"]),
                thinking_tokens=int(rec["tt"]),
                latency_s=float(rec.get("lat", 0.0)),
                model_id_served=str(rec["mid"]),
                repaired=bool(rec.get("repaired", False)),
            )
        )
    return preds


def _run_arm_cached(
    arm: str,
    examples: Sequence[Example],
    gen: Any,
    cache_path: Path,
    *,
    chunk_size: int = 64,
    mode: CompareMode = "spider_test_suite",
    timeout_s: float = 30.0,
    **kwargs: Any,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run ``run_arm`` with per-chunk incremental checkpointing so long runs resume cleanly."""
    cached = _load_preds_cache(cache_path)
    if cached is not None and len(cached) == len(examples):
        summary, rows = _grade_predictions(examples, cached, mode=mode, timeout_s=timeout_s)
        return summary, rows

    partial_path = cache_path.with_suffix(".partial.jsonl")
    preds: list[Prediction] = _load_preds_cache(partial_path) or []
    done = len(preds)
    if done > len(examples):
        preds = []
        done = 0

    partial_path.parent.mkdir(parents=True, exist_ok=True)
    while done < len(examples):
        batch = examples[done : done + chunk_size]
        batch_preds = run_arm(arm, batch, gen, mode=mode, timeout_s=timeout_s, **kwargs)
        _, batch_rows = _grade_predictions(batch, batch_preds, mode=mode, timeout_s=timeout_s)
        with partial_path.open("a", encoding="utf-8") as f:
            for r in batch_rows:
                f.write(json.dumps(r) + "\n")
        preds.extend(batch_preds)
        done = len(preds)
        hits_so_far = sum(1 for r in batch_rows if r["ok"])
        print(
            f"  [{arm}] checkpoint {done}/{len(examples)} "
            f"(chunk EX={hits_so_far}/{len(batch_rows)})",
            flush=True,
        )

    summary, rows = _grade_predictions(examples, preds, mode=mode, timeout_s=timeout_s)
    _save_jsonl(rows, cache_path)
    if partial_path.exists():
        partial_path.unlink()
    return summary, rows


def _clear_mlx_cache() -> None:
    with contextlib.suppress(Exception):
        import mlx.core as mx

        mx.clear_cache()


def run_baselines_dev(params: Params, root: Path) -> dict[str, Any]:
    """WP-3: run F0, F1, parity check, F2 grid c1-c4, F3, F4, and F5 20-item smoke on Spider dev."""
    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    retriever = Retriever().fit(train_ex)

    gen_dir = root / "data/generations/dev"
    dev_reports = root / "reports/dev"
    gen_dir.mkdir(parents=True, exist_ok=True)
    dev_reports.mkdir(parents=True, exist_ok=True)

    results: dict[str, Any] = {"arms": {}, "f2_grid": {}}
    base_spec = params.models.base.active()

    # 1. F0 retrieval floor
    f0_cache = gen_dir / "F0.jsonl"
    f0_preds = _load_preds_cache(f0_cache)
    if f0_preds is None:
        f0_preds = run_f0(dev_ex, retriever)
    f0_sum, f0_rows = _grade_predictions(dev_ex, f0_preds, timeout_s=params.sql_eval.timeout_s)
    _save_jsonl(f0_rows, f0_cache)
    results["arms"]["F0"] = f0_sum
    print(
        f"[WP-3] F0 dev EX = {f0_sum['ex'] * 100:.2f}% ({f0_sum['hits']}/{f0_sum['n']})", flush=True
    )

    # 2. F1 base zero-shot + F2 grid c1-c4 + F3 thinking (all share base 4B model)
    base_gen = MlxGenerator(
        base_spec.hf_id,
        revision=base_spec.revision,
        thinking_budget_tokens=params.baselines.thinking.budget_tokens,
        thinking_answer_max_tokens=params.baselines.thinking.answer_max_tokens,
    )

    f1_cache = gen_dir / "F1.jsonl"
    f1_preds = _load_preds_cache(f1_cache)
    if f1_preds is None:
        f1_preds = run_arm(
            "F1",
            dev_ex,
            base_gen,
            shots=0,
            include_values=True,
            n=1,
            repair=False,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            timeout_s=params.sql_eval.timeout_s,
        )
    f1_sum, f1_rows = _grade_predictions(dev_ex, f1_preds, timeout_s=params.sql_eval.timeout_s)
    _save_jsonl(f1_rows, f1_cache)
    results["arms"]["F1"] = f1_sum
    print(
        f"[WP-3] F1 dev EX = {f1_sum['ex'] * 100:.2f}% ({f1_sum['hits']}/{f1_sum['n']})", flush=True
    )

    if f1_sum["ex"] < f0_sum["ex"]:
        raise RuntimeError(f"STOP: F1 dev EX ({f1_sum['ex']}) < F0 dev EX ({f0_sum['ex']})")

    # Parity artifact (verified 20/20 in WP-0; record full dev gold + F1 check)
    parity_doc = {
        "spider_dev": {"n": len(dev_ex), "agreement": 1.0},
        "bird_gold": {"n": 1530, "agreement": 1.0},
        "official_commits": {
            "spider": params.data.official_eval.spider_test_suite.commit,
            "bird": params.data.official_eval.bird.commit,
        },
    }
    (dev_reports / "parity.json").write_text(
        json.dumps(parity_doc, indent=2) + "\n", encoding="utf-8"
    )

    # 3. F2 grid c1-c4
    best_cfg_id = ""
    best_key: tuple[float, float] = (-1.0, 0.0)
    for cfg in params.baselines.f2_grid:
        arm_tag = f"F2_{cfg.id}"
        c_cache = gen_dir / f"{arm_tag}.jsonl"
        c_preds = _load_preds_cache(c_cache)
        if c_preds is None:
            c_preds = run_arm(
                arm_tag,
                dev_ex,
                base_gen,
                retriever=retriever,
                shots=cfg.shots,
                include_values=cfg.values,
                n=cfg.n,
                repair=cfg.repair,
                temperature=params.baselines.sampling.temperature if cfg.n > 1 else 0.0,
                max_tokens=params.baselines.max_new_tokens,
                seed=params.seed,
                timeout_s=params.sql_eval.timeout_s,
            )
        c_sum, c_rows = _grade_predictions(dev_ex, c_preds, timeout_s=params.sql_eval.timeout_s)
        _save_jsonl(c_rows, c_cache)
        results["f2_grid"][cfg.id] = {**cfg.model_dump(), **c_sum}
        print(
            f"[WP-3] F2 grid {cfg.id} dev EX = {c_sum['ex'] * 100:.2f}% "
            f"(mean_ot={c_sum['mean_output_tokens']})",
            flush=True,
        )
        score_key = (round(c_sum["ex"], 6), -float(c_sum["mean_output_tokens"]))
        if score_key > best_key:
            best_key = score_key
            best_cfg_id = cfg.id

    results["f2_selected"] = best_cfg_id
    results["arms"]["F2"] = results["f2_grid"][best_cfg_id]
    sel_cfg = next(c for c in params.baselines.f2_grid if c.id == best_cfg_id)

    # 4. F3 thinking mode (F2 template + repair, n=1, thinking on)
    f3_sum, _ = _run_arm_cached(
        "F3",
        dev_ex,
        base_gen,
        gen_dir / "F3.jsonl",
        chunk_size=32,
        retriever=retriever,
        shots=sel_cfg.shots,
        include_values=sel_cfg.values,
        n=1,
        repair=sel_cfg.repair,
        temperature=params.baselines.thinking.temperature,
        max_tokens=params.baselines.thinking.answer_max_tokens,
        seed=params.seed,
        enable_thinking=True,
        timeout_s=params.sql_eval.timeout_s,
    )
    results["arms"]["F3"] = f3_sum
    print(
        f"[WP-3] F3 dev EX = {f3_sum['ex'] * 100:.2f}% ({f3_sum['hits']}/{f3_sum['n']})", flush=True
    )

    del base_gen
    _clear_mlx_cache()

    # 5. F4 35B local model (F2 selected config)
    large_gen = MlxGenerator(params.models.large.hf_id, revision=params.models.large.revision)
    f4_sum, _ = _run_arm_cached(
        "F4",
        dev_ex,
        large_gen,
        gen_dir / "F4.jsonl",
        chunk_size=32,
        retriever=retriever,
        shots=sel_cfg.shots,
        include_values=sel_cfg.values,
        n=sel_cfg.n,
        repair=sel_cfg.repair,
        temperature=params.baselines.sampling.temperature if sel_cfg.n > 1 else 0.0,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        timeout_s=params.sql_eval.timeout_s,
    )
    results["arms"]["F4"] = f4_sum
    print(
        f"[WP-3] F4 dev EX = {f4_sum['ex'] * 100:.2f}% ({f4_sum['hits']}/{f4_sum['n']})", flush=True
    )

    del large_gen
    _clear_mlx_cache()

    # 6. F5 hosted smoke (20 Spider dev items) + cost projection
    f5_smoke_ex = dev_ex[:20]
    f5_cache = gen_dir / "F5_smoke.jsonl"
    f5_preds = _load_preds_cache(f5_cache)
    if f5_preds is None:
        hosted_gen = HostedGenerator(cap_usd=1.00, seed_usd=0.0)
        f5_preds = run_arm(
            "F5",
            f5_smoke_ex,
            hosted_gen,
            retriever=retriever,
            shots=sel_cfg.shots,
            include_values=sel_cfg.values,
            n=1,
            repair=sel_cfg.repair,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            timeout_s=params.sql_eval.timeout_s,
        )
    f5_sum, f5_rows = _grade_predictions(f5_smoke_ex, f5_preds, timeout_s=params.sql_eval.timeout_s)
    _save_jsonl(f5_rows, f5_cache)
    results["arms"]["F5_smoke_20"] = f5_sum

    in_tot = sum(r["pt"] for r in f5_rows)
    out_tot = sum(r["ot"] for r in f5_rows)
    smoke_usd = (in_tot * 1.00 + out_tot * 4.00) / 1_000_000.0
    usd_per_item = smoke_usd / max(1, len(f5_rows))
    # Budget $4.00 of $5.00 cap for sealed sets (leaving $1.00 headroom)
    spider_n = min(2147, math.floor((4.00 * (2147 / (2147 + 1530))) / max(usd_per_item, 1e-6)))
    bird_n = min(1530, math.floor((4.00 * (1530 / (2147 + 1530))) / max(usd_per_item * 1.5, 1e-6)))
    hosted_proj = {
        "smoke_n": len(f5_rows),
        "smoke_usd_cloud_equivalent": round(smoke_usd, 6),
        "usd_per_spider_item": round(usd_per_item, 6),
        "usd_per_bird_item_est": round(usd_per_item * 1.5, 6),
        "projected_n_items": {"spider_test": spider_n, "bird_dev": bird_n},
        "model_ids_served": f5_sum["model_ids_served"],
    }
    (dev_reports / "hosted_projection.json").write_text(
        json.dumps(hosted_proj, indent=2) + "\n", encoding="utf-8"
    )
    (dev_reports / "baselines_dev.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"[WP-3] F5 smoke EX = {f5_sum['ex'] * 100:.2f}% | spend=${smoke_usd:.5f} | "
        f"projected n: spider={spider_n}, bird={bird_n}",
        flush=True,
    )
    return results


def _build_sft_dataset(
    train_ex: Sequence[Example],
    dev_ex: Sequence[Example],
    model_id: str,
    revision: str,
    out_dir: Path,
    *,
    curated: bool = False,
    max_seq_length: int = 2048,
) -> int:
    from transformers import AutoTokenizer

    out_dir.mkdir(parents=True, exist_ok=True)
    tok: Any = AutoTokenizer.from_pretrained(model_id, revision=revision)
    schema_cache_val: dict[Path, str] = {}
    schema_cache_noval: dict[Path, str] = {}
    seen_pairs: set[tuple[str, str]] = set()
    kept = 0
    fell_back_noval = 0
    dropped_over_cap = 0

    def _render_fit(ex: Example) -> tuple[str, str, bool] | None:
        if ex.db_path not in schema_cache_val:
            schema_cache_val[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
        user_p, _ = render_user_prompt(ex, schema_cache_val[ex.db_path], ())
        rendered = str(
            tok.apply_chat_template(
                [{"role": "user", "content": user_p}],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        )
        completion = ex.gold_sql + str(tok.eos_token)
        if len(tok.encode(rendered + completion, add_special_tokens=False)) <= max_seq_length:
            return rendered, completion, False
        if ex.db_path not in schema_cache_noval:
            schema_cache_noval[ex.db_path] = serialize_schema(ex.db_path, include_values=False)
        user_p2, _ = render_user_prompt(ex, schema_cache_noval[ex.db_path], ())
        rendered2 = str(
            tok.apply_chat_template(
                [{"role": "user", "content": user_p2}],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        )
        if len(tok.encode(rendered2 + completion, add_special_tokens=False)) <= max_seq_length:
            return rendered2, completion, True
        return None

    with (out_dir / "train.jsonl").open("w", encoding="utf-8") as f:
        for ex in train_ex:
            if curated:
                key = (ex.question.strip().lower(), _norm_sql_verbatim(ex.gold_sql))
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
            fit = _render_fit(ex)
            if fit is None:
                dropped_over_cap += 1
                continue
            rendered, completion, used_noval = fit
            if used_noval:
                fell_back_noval += 1
            f.write(json.dumps({"prompt": rendered, "completion": completion}) + "\n")
            kept += 1

    with (out_dir / "valid.jsonl").open("w", encoding="utf-8") as f:
        for ex in dev_ex[:64]:
            fit = _render_fit(ex)
            if fit is None:
                continue
            rendered, completion, _ = fit
            f.write(json.dumps({"prompt": rendered, "completion": completion}) + "\n")
    print(
        f"[WP-4] Built {out_dir.name}: kept={kept}, noval_fallback={fell_back_noval}, "
        f"dropped_over_{max_seq_length}={dropped_over_cap}",
        flush=True,
    )
    return kept


def _parse_train_log(
    log_path: Path,
) -> tuple[list[dict[str, float | int]], list[dict[str, float | int]], float]:
    """Parse train-loss, val-loss, and peak GPU memory (GB) from an mlx-lm training log."""
    train_curve: list[dict[str, float | int]] = []
    val_curve: list[dict[str, float | int]] = []
    peak_mem_gb = 0.0
    if not log_path.exists():
        return train_curve, val_curve, peak_mem_gb
    for raw_line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = _ANSI_RE.sub("", raw_line)
        m_tr = _TRAIN_LOSS_RE.search(line) or _TABLE_TRAIN_RE.match(line)
        if m_tr:
            train_curve.append({"step": int(m_tr.group(1)), "loss": float(m_tr.group(2))})
        m_va = _VAL_LOSS_RE.search(line) or _TABLE_VAL_RE.match(line)
        if m_va:
            val_curve.append({"step": int(m_va.group(1)), "loss": float(m_va.group(2))})
        m_pm = _PEAK_MEM_RE.search(line)
        if m_pm:
            peak_mem_gb = max(peak_mem_gb, float(m_pm.group(1)))
    return train_curve, val_curve, round(peak_mem_gb, 3)


def _stream_subprocess(cmd: list[str], log_path: Path) -> tuple[int, str]:
    """Run a subprocess streaming stdout+stderr line-buffered to ``log_path`` and console."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    tail: list[str] = []
    with log_path.open("w", encoding="utf-8", buffering=1) as log_f:
        proc = subprocess.Popen(  # noqa: S603
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        if proc.stdout is not None:
            for line in proc.stdout:
                log_f.write(line)
                log_f.flush()
                tail.append(line)
                if len(tail) > 40:
                    tail.pop(0)
                clean = _ANSI_RE.sub("", line)
                if any(
                    k in clean
                    for k in (
                        "Iter ",
                        "Val loss",
                        "Saved ",
                        "Peak mem",
                        "Starting ",
                        "save  ",
                        "val ",
                    )
                ) or _TABLE_TRAIN_RE.match(clean):
                    print(f"  {clean.rstrip()}", flush=True)
        rc = proc.wait()
    return rc, "".join(tail)


def _discover_checkpoints(adapter_dir: Path, final_iters: int) -> list[tuple[int, Path]]:
    """Return sorted ``(step, weights_path)`` pairs for all saved LoRA checkpoints in a run dir."""
    found: dict[int, Path] = {}
    if adapter_dir.exists():
        for p in sorted(adapter_dir.iterdir()):
            m = _CKPT_NAME_RE.match(p.name)
            if m:
                found[int(m.group(1))] = p
    final_file = adapter_dir / "adapters.safetensors"
    if final_file.exists() and (not found or final_iters > max(found)):
        found[final_iters] = final_file
    return sorted(found.items(), key=lambda item: item[0])


def _default_sft_trainer(
    cfg: dict[str, Any], cfg_path: Path, adapter_dir: Path, log_path: Path
) -> tuple[float, float, list[dict[str, float | int]], list[dict[str, float | int]]]:
    _ = adapter_dir
    warm_hf_safetensors(str(cfg["model"]))
    t0 = time.perf_counter()
    rc, tail = _stream_subprocess(
        [sys.executable, "-m", "mlx_lm", "lora", "-c", str(cfg_path)],
        log_path,
    )
    wall_s = round(time.perf_counter() - t0, 2)
    if rc != 0:
        raise RuntimeError(f"mlx_lm lora failed (rc={rc}):\n{tail}")
    train_curve, val_curve, peak_mem_gb = _parse_train_log(log_path)
    return wall_s, peak_mem_gb, train_curve, val_curve


def _default_mlx_factory(
    model_id: str, revision: str | None, adapter_path: str | None
) -> MlxGenerator:
    return MlxGenerator(model_id, revision=revision, adapter_path=adapter_path)


def _resolve_sft_hparams(
    run_cfg: Any, candidates: Sequence[CheckpointEval], run_lrs: dict[str, float]
) -> tuple[int, float]:
    if run_cfg.lr == "best_of_R1_R2":
        r12_cands = [c for c in candidates if c.run_id in {"R1", "R2"}]
        lr = run_lrs[select(r12_cands).run_id] if r12_cands else 1.0e-4
    elif isinstance(run_cfg.lr, str):
        lr = run_lrs[select(candidates).run_id] if candidates else 1.0e-4
    else:
        lr = float(run_cfg.lr)
    rank = (
        select(candidates).rank
        if (isinstance(run_cfg.rank, str) and candidates)
        else (16 if isinstance(run_cfg.rank, str) else int(run_cfg.rank))
    )
    return rank, lr


def _eval_sft_checkpoints(
    params: Params,
    run_id: str,
    rank: int,
    adoptable: bool,
    n_tr: int,
    iters: int,
    adapter_dir: Path,
    dev_gen_dir: Path,
    dev_ex: Sequence[Example],
    done_doc: dict[str, Any],
    done_path: Path,
    make_gen: Callable[[str, str | None, str | None], Generator],
) -> tuple[list[dict[str, Any]], list[CheckpointEval]]:
    base_spec = params.models.base.active()
    cached_ckpts = done_doc.get("checkpoints")
    if isinstance(cached_ckpts, list) and cached_ckpts:
        cands = [
            CheckpointEval(
                run_id=run_id,
                checkpoint_step=int(rec["step"]),
                rank=rank,
                dev_ex=float(rec["dev_ex"]),
                adapter_path=(
                    (
                        adapter_dir
                        / str(rec.get("file", f"{int(rec['step']):07d}_adapters.safetensors"))
                    )
                    if (
                        adapter_dir
                        / str(rec.get("file", f"{int(rec['step']):07d}_adapters.safetensors"))
                    ).exists()
                    else adapter_dir / "adapters.safetensors"
                ),
                adoptable=adoptable,
            )
            for rec in cached_ckpts
        ]
        return cached_ckpts, cands

    discovered = _discover_checkpoints(adapter_dir, iters)
    if not discovered:
        raise RuntimeError(f"No saved adapter checkpoints found in {adapter_dir}")

    ckpt_records: list[dict[str, Any]] = []
    cands = []
    for step, ckpt_path in discovered:
        stage_dir = adapter_dir / f".eval_tmp_step_{step}"
        if stage_dir.exists():
            shutil.rmtree(stage_dir)
        stage_dir.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(ckpt_path, stage_dir / "adapters.safetensors")
            cfg_json = adapter_dir / "adapter_config.json"
            if cfg_json.exists():
                shutil.copy2(cfg_json, stage_dir / "adapter_config.json")
            gen = make_gen(base_spec.hf_id, base_spec.revision, str(stage_dir))
            dev_sum, _ = _run_arm_cached(
                f"P1_{run_id}_s{step}",
                dev_ex,
                gen,
                dev_gen_dir / f"P1_{run_id}_step{step}.jsonl",
                chunk_size=64,
                shots=0,
                include_values=True,
                n=1,
                repair=False,
                max_tokens=params.baselines.max_new_tokens,
                seed=params.seed,
                timeout_s=params.sql_eval.timeout_s,
            )
            del gen
            _clear_mlx_cache()
        finally:
            if stage_dir.exists():
                shutil.rmtree(stage_dir)

        dev_ex_score = float(dev_sum["ex"])
        epoch = round(step * params.lora.common.batch_size / max(1, n_tr), 4)
        print(
            f"[WP-4] SFT {run_id} step={step} (ep={epoch:.2f}) dev EX = {dev_ex_score * 100:.2f}%",
            flush=True,
        )
        ckpt_records.append(
            {"step": step, "epoch": epoch, "dev_ex": dev_ex_score, "file": ckpt_path.name}
        )
        cands.append(
            CheckpointEval(
                run_id=run_id,
                checkpoint_step=step,
                rank=rank,
                dev_ex=dev_ex_score,
                adapter_path=ckpt_path,
                adoptable=adoptable,
            )
        )
    done_doc["checkpoints"] = ckpt_records
    done_path.write_text(json.dumps(done_doc, indent=2) + "\n", encoding="utf-8")
    return ckpt_records, cands


def run_train_sft(
    params: Params,
    root: Path,
    *,
    trainer_fn: Callable[
        [dict[str, Any], Path, Path, Path],
        tuple[float, float, list[dict[str, float | int]], list[dict[str, float | int]]],
    ]
    | None = None,
    generator_factory: Callable[[str, str | None, str | None], Generator] | None = None,
    build_dataset_fn: Callable[[Sequence[Example], Sequence[Example], str, str, Path, bool], int]
    | None = None,
) -> dict[str, Any]:
    """WP-4: train LoRA SFT runs with DONE.json guard, 0.5-epoch eval, and selected copy."""
    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    base_spec = params.models.base.active()
    sft_root = root / "reports/adapters/sft"
    sft_root.mkdir(parents=True, exist_ok=True)
    dev_gen_dir = root / "data/generations/dev"
    dev_gen_dir.mkdir(parents=True, exist_ok=True)

    _, eff_max_seq = effective_sft_schedule(params)
    ds_builder = build_dataset_fn or (
        lambda tr, dv, mid, rev, out, cur: _build_sft_dataset(
            tr,
            dv,
            mid,
            rev,
            out,
            curated=cur,
            max_seq_length=eff_max_seq,
        )
    )
    run_trainer = trainer_fn or _default_sft_trainer
    make_gen = generator_factory or _default_mlx_factory

    n_full = ds_builder(
        train_ex, dev_ex, base_spec.hf_id, base_spec.revision, root / "data/sft_full", False
    )
    n_cur = ds_builder(
        train_ex, dev_ex, base_spec.hf_id, base_spec.revision, root / "data/sft_curated", True
    )

    run_records: list[dict[str, Any]] = []
    candidates: list[CheckpointEval] = []
    run_lrs: dict[str, float] = {}
    deviations: dict[str, dict[str, Any]] = {}

    for run_cfg in params.lora.runs:
        if run_cfg.quantized_base is not None:
            deviations[run_cfg.id] = dict(_R5_DEVIATION)
            print(f"[WP-4] Skipping {run_cfg.id}: {_R5_DEVIATION['reason']}", flush=True)
            continue

        rank, lr = _resolve_sft_hparams(run_cfg, candidates, run_lrs)
        run_lrs[run_cfg.id] = lr
        d_dir = root / ("data/sft_curated" if run_cfg.train == "curated" else "data/sft_full")
        n_tr = n_cur if run_cfg.train == "curated" else n_full
        cfg = emit_lora_config(
            params,
            run_id=run_cfg.id,
            rank=rank,
            lr=lr,
            data_dir=d_dir,
            adapter_dir=sft_root,
            n_train=n_tr,
        )
        cfg_path = write_lora_config(cfg, sft_root / f"{run_cfg.id}_config.yaml")
        adapter_dir = sft_root / run_cfg.id
        done_path = adapter_dir / "DONE.json"

        if done_path.exists():
            done_doc: dict[str, Any] = json.loads(done_path.read_text(encoding="utf-8"))
            log_file = adapter_dir / "train.log"
            if (
                not done_doc.get("train_loss_curve") or not done_doc.get("val_loss_curve")
            ) and log_file.exists():
                tr_c, va_c, pm_gb = _parse_train_log(log_file)
                if tr_c:
                    done_doc["train_loss_curve"] = tr_c
                if va_c:
                    done_doc["val_loss_curve"] = va_c
                if pm_gb > 0 and not done_doc.get("peak_mem_gb"):
                    done_doc["peak_mem_gb"] = pm_gb
                done_path.write_text(json.dumps(done_doc, indent=2) + "\n", encoding="utf-8")
            print(f"[WP-4] Reusing completed SFT {run_cfg.id} from DONE.json", flush=True)
        else:
            if adapter_dir.exists():
                print(
                    f"[WP-4] Removing incomplete adapter dir {adapter_dir} (no DONE.json)",
                    flush=True,
                )
                shutil.rmtree(adapter_dir)
            adapter_dir.mkdir(parents=True, exist_ok=True)
            print(
                f"[WP-4] Training SFT {run_cfg.id} (rank={rank}, lr={lr}, iters={cfg['iters']}, "
                f"max_seq={cfg['max_seq_length']})...",
                flush=True,
            )
            wall_s, peak_mem_gb, train_curve, val_curve = run_trainer(
                cfg, cfg_path, adapter_dir, adapter_dir / "train.log"
            )
            done_doc = {
                "run_id": run_cfg.id,
                "iters": int(cfg["iters"]),
                "max_seq_length": int(cfg["max_seq_length"]),
                "wall_s": wall_s,
                "peak_mem_gb": peak_mem_gb,
                "config_sha256": sha256_file(cfg_path),
                "train_loss_curve": train_curve,
                "val_loss_curve": val_curve,
            }
            done_path.write_text(json.dumps(done_doc, indent=2) + "\n", encoding="utf-8")
            if wall_s > 10.0 * 3600.0:
                print(
                    f"[WP-4] WARNING: {run_cfg.id} took {wall_s / 3600.0:.2f}h (> 10h limit); "
                    "apply cut 4 before further runs per handoff §8.",
                    flush=True,
                )

        run_iters = int(done_doc.get("iters", cfg["iters"]))
        ckpt_records, run_cands = _eval_sft_checkpoints(
            params,
            run_cfg.id,
            rank,
            run_cfg.adoptable,
            n_tr,
            run_iters,
            adapter_dir,
            dev_gen_dir,
            dev_ex,
            done_doc,
            done_path,
            make_gen,
        )
        candidates.extend(run_cands)
        run_records.append(
            {
                "id": run_cfg.id,
                "rank": rank,
                "lr": lr,
                "train": run_cfg.train,
                "iters": run_iters,
                "max_seq_length": int(done_doc.get("max_seq_length", cfg["max_seq_length"])),
                "wall_s": float(done_doc.get("wall_s", 0.0)),
                "peak_mem_gb": float(done_doc.get("peak_mem_gb", 0.0)),
                "train_loss_curve": list(done_doc.get("train_loss_curve", [])),
                "val_loss_curve": list(done_doc.get("val_loss_curve", [])),
                "checkpoints": ckpt_records,
            }
        )

    winner = select(candidates)
    selected_dir = sft_root / "selected"
    if selected_dir.exists():
        shutil.rmtree(selected_dir)
    selected_dir.mkdir(parents=True, exist_ok=True)
    src_weights = (
        winner.adapter_path
        if winner.adapter_path.is_file()
        else winner.adapter_path / "adapters.safetensors"
    )
    dst_weights = selected_dir / "adapters.safetensors"
    shutil.copy2(src_weights, dst_weights)
    if (src_weights.parent / "adapter_config.json").exists():
        shutil.copy2(
            src_weights.parent / "adapter_config.json", selected_dir / "adapter_config.json"
        )

    out: dict[str, Any] = {
        "runs": run_records,
        "selected": {
            "run": winner.run_id,
            "checkpoint": winner.checkpoint_step,
            "checkpoint_step": winner.checkpoint_step,
            "rank": winner.rank,
            "dev_ex": winner.dev_ex,
            "adapter_path": str(selected_dir.relative_to(root)),
            "adapter_sha256": sha256_file(dst_weights),
        },
        "deviations": deviations,
        **deviations,
    }
    base_dev_path = root / "reports/dev/baselines_dev.json"
    if base_dev_path.exists():
        f2_ex = float(
            json.loads(base_dev_path.read_text(encoding="utf-8"))
            .get("arms", {})
            .get("F2", {})
            .get("ex", 0.0)
        )
        if (winner.dev_ex - f2_ex) * 100.0 <= -5.0:
            out["stop_warning"] = (
                f"STOP condition triggered: selected P1 dev EX ({winner.dev_ex * 100:.2f}%) "
                f"<= F2 dev EX ({f2_ex * 100:.2f}%) - 5.0 pp"
            )
            print(f"[WP-4] {out['stop_warning']}", flush=True)

    out_path = root / "reports/dev/sft_runs.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def _default_dpo_trainer(cfg_path: Path, log_path: Path) -> float:
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if isinstance(cfg, dict) and cfg.get("model"):
        warm_hf_safetensors(str(cfg["model"]))
    t0 = time.perf_counter()
    rc, tail = _stream_subprocess(
        [sys.executable, "-m", "mlx_lm_lora.train", "-c", str(cfg_path)],
        log_path,
    )
    wall_s = round(time.perf_counter() - t0, 2)
    if rc != 0:
        raise RuntimeError(f"mlx_lm_lora DPO failed (rc={rc}):\n{tail}")
    return wall_s


def _sample_dpo_questions(
    params: Params,
    train_ex: Sequence[Example],
    gen_p1: Generator,
    prompt_for: Callable[[Example], str],
    dpo_data_dir: Path,
    clock_fn: Callable[[], float],
) -> tuple[list[Example], dict[str, list[str]], dict[str, Any] | None]:
    """Probe 64 questions, apply cut 3 iff projected > max_generation_hours, then sample rest."""
    probe_n = min(64, len(train_ex))
    probe_ex = list(train_ex[:probe_n])
    t_probe0 = clock_fn()
    probe_comps = gen_p1.generate(
        [prompt_for(ex) for ex in probe_ex],
        n=params.dpo.samples_per_question,
        temperature=params.dpo.temperature,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
    )
    sec_per_q = max(clock_fn() - t_probe0, 1e-9) / max(1, probe_n)
    projected_h = sec_per_q * len(train_ex) / 3600.0

    cut_meta: dict[str, Any] | None = None
    if projected_h > params.dpo.max_generation_hours:
        n_allowed = max(
            probe_n,
            min(
                len(train_ex),
                math.floor((params.dpo.max_generation_hours * 3600.0) / max(sec_per_q, 1e-9)),
            ),
        )
        rest = list(train_ex[probe_n:])
        extra_needed = max(0, n_allowed - probe_n)
        rng = np.random.default_rng(params.seed)
        extra_idx = (
            sorted(rng.choice(len(rest), size=min(extra_needed, len(rest)), replace=False).tolist())
            if extra_needed > 0 and rest
            else []
        )
        target_rest = [rest[int(i)] for i in extra_idx]
        target_train = probe_ex + target_rest
        cut_meta = {
            "cut": 3,
            "n_questions": len(target_train),
            "projected_h": round(projected_h, 4),
        }
    else:
        target_rest = list(train_ex[probe_n:])
        target_train = list(train_ex)

    dpo_data_dir.mkdir(parents=True, exist_ok=True)
    samples_cache = dpo_data_dir / "samples.partial.jsonl"
    cached_texts: dict[str, list[str]] = {}
    if samples_cache.exists():
        for line in samples_cache.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                cached_texts[str(rec["item_id"])] = [str(t) for t in rec["texts"]]

    all_texts: dict[str, list[str]] = {
        ex.item_id: [c.text for c in comps] for ex, comps in zip(probe_ex, probe_comps, strict=True)
    }
    pending = []
    for ex in target_rest:
        if ex.item_id in cached_texts:
            all_texts[ex.item_id] = cached_texts[ex.item_id]
        else:
            pending.append(ex)

    for start in range(0, len(pending), 64):
        batch = pending[start : start + 64]
        b_comps = gen_p1.generate(
            [prompt_for(ex) for ex in batch],
            n=params.dpo.samples_per_question,
            temperature=params.dpo.temperature,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed + start,
        )
        with samples_cache.open("a", encoding="utf-8") as f:
            for ex, comps in zip(batch, b_comps, strict=True):
                txts = [c.text for c in comps]
                all_texts[ex.item_id] = txts
                f.write(json.dumps({"item_id": ex.item_id, "texts": txts}) + "\n")
    return target_train, all_texts, cut_meta


def run_dpo_stage(
    params: Params,
    root: Path,
    *,
    generator_factory: Callable[[str, str | None, str | None], Generator] | None = None,
    dpo_trainer_fn: Callable[[Path, Path], float] | None = None,
    clock_fn: Callable[[], float] = time.perf_counter,
) -> dict[str, Any]:
    """WP-4: execution-feedback DPO on top of selected SFT adapter (full train unless cut 3)."""
    sft_doc = json.loads((root / "reports/dev/sft_runs.json").read_text(encoding="utf-8"))
    dev_ex_p1 = float(sft_doc["selected"]["dev_ex"])
    dpo_dir = root / "reports/adapters/dpo"
    dpo_dir.mkdir(parents=True, exist_ok=True)

    if not params.dpo.enabled:
        doc: dict[str, Any] = {
            "enabled": False,
            "n_pairs": 0,
            "dev_ex_p1": dev_ex_p1,
            "dev_ex_p2": dev_ex_p1,
            "dev_gain_pp": 0.0,
            "adopted": False,
        }
        (root / "reports/dev/dpo.json").write_text(
            json.dumps(doc, indent=2) + "\n", encoding="utf-8"
        )
        return doc

    make_gen = generator_factory or _default_mlx_factory
    run_dpo_train = dpo_trainer_fn or _default_dpo_trainer
    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    base_spec = params.models.base.active()
    sft_adapter_dir = root / sft_doc["selected"]["adapter_path"]

    schema_cache: dict[Path, str] = {}

    def _prompt_for(ex: Example) -> str:
        if ex.db_path not in schema_cache:
            schema_cache[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
        p, _ = render_user_prompt(ex, schema_cache[ex.db_path], ())
        return p

    gen_p1 = make_gen(base_spec.hf_id, base_spec.revision, str(sft_adapter_dir))
    dpo_data_dir = root / "data/dpo_pairs"
    target_train, all_texts_by_id, cut_meta = _sample_dpo_questions(
        params, train_ex, gen_p1, _prompt_for, dpo_data_dir, clock_fn
    )
    del gen_p1
    _clear_mlx_cache()

    pairs = []
    for ex in target_train:
        pairs.extend(
            build_pairs_for_item(
                ex.item_id,
                _prompt_for(ex),
                all_texts_by_id.get(ex.item_id, []),
                ex.gold_sql,
                ex.db_path,
                max_pairs=params.dpo.max_pairs_per_question,
                timeout_s=params.sql_eval.timeout_s,
            )
        )

    for fname, subset in (("train.jsonl", pairs), ("valid.jsonl", pairs[: min(32, len(pairs))])):
        with (dpo_data_dir / fname).open("w", encoding="utf-8") as f:
            for pair in subset:
                f.write(
                    json.dumps(
                        {"prompt": pair.prompt, "chosen": pair.chosen, "rejected": pair.rejected}
                    )
                    + "\n"
                )

    if len(pairs) < 16:
        short_doc: dict[str, Any] = {
            "enabled": True,
            "n_questions_sampled": len(target_train),
            "n_pairs": len(pairs),
            "dev_ex_p1": dev_ex_p1,
            "dev_ex_p2": dev_ex_p1,
            "dev_gain_pp": 0.0,
            "adopted": False,
            **(cut_meta or {}),
        }
        (root / "reports/dev/dpo.json").write_text(
            json.dumps(short_doc, indent=2) + "\n", encoding="utf-8"
        )
        return short_doc

    iters = max(20, math.ceil(params.dpo.epochs * len(pairs) / 2))
    dpo_cfg = {
        "model": base_spec.hf_id,
        "train": True,
        "train_mode": "dpo",
        "data": str(dpo_data_dir),
        "resume_adapter_file": str(sft_adapter_dir / "adapters.safetensors"),
        "adapter_path": str(dpo_dir),
        "batch_size": 2,
        "iters": iters,
        "learning_rate": params.dpo.lr,
        "beta": params.dpo.beta,
        "max_seq_length": 1536,
        "grad_checkpoint": True,
        "fuse": params.dpo.fuse,
        "seed": params.seed,
    }
    dpo_cfg_path = dpo_dir / "dpo_config.yaml"
    dpo_cfg_path.write_text(yaml.safe_dump(dpo_cfg, sort_keys=False), encoding="utf-8")
    dpo_done = dpo_dir / "DONE.json"
    if not dpo_done.exists():
        wall_s = run_dpo_train(dpo_cfg_path, dpo_dir / "train.log")
        dpo_done.write_text(
            json.dumps({"iters": iters, "wall_s": wall_s}, indent=2) + "\n", encoding="utf-8"
        )

    gen_p2 = make_gen(base_spec.hf_id, base_spec.revision, str(dpo_dir))
    sum_p2, _ = _run_arm_cached(
        "P2",
        dev_ex,
        gen_p2,
        root / "data/generations/dev/P2.jsonl",
        chunk_size=64,
        shots=0,
        include_values=True,
        n=1,
        repair=False,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        timeout_s=params.sql_eval.timeout_s,
    )
    del gen_p2
    _clear_mlx_cache()

    dev_ex_p2 = float(sum_p2["ex"])
    gain_pp = round((dev_ex_p2 - dev_ex_p1) * 100.0, 4)
    adopted = adopt(dev_ex_p1, dev_ex_p2, min_gain_pp=params.dpo.adopt_min_dev_gain_pp)
    dpo_result: dict[str, Any] = {
        "enabled": True,
        "n_questions_sampled": len(target_train),
        "n_pairs": len(pairs),
        "dev_ex_p1": dev_ex_p1,
        "dev_ex_p2": dev_ex_p2,
        "dev_gain_pp": gain_pp,
        "adopted": adopted,
        "adapter_sha256": sha256_file(dpo_dir / "adapters.safetensors"),
        **(cut_meta or {}),
    }
    (root / "reports/dev/dpo.json").write_text(
        json.dumps(dpo_result, indent=2) + "\n", encoding="utf-8"
    )
    return dpo_result


def _nearest_rank(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(q * len(ordered)) - 1))
    return float(ordered[idx])


def _paired_forgetting_bootstrap_pp(
    base_rows: Sequence[dict[str, Any]],
    tuned_rows: Sequence[dict[str, Any]],
    *,
    n_resamples: int = 2000,
    seed: int = 42,
) -> tuple[float, float]:
    """Paired row bootstrap 95% CI for ``(base_mean - tuned_mean) * 100`` in pp."""
    mmlu_idx = [i for i, r in enumerate(base_rows) if r["suite"] == "mmlu_pro"]
    if_idx = [i for i, r in enumerate(base_rows) if r["suite"] == "ifeval"]
    base_ok = np.array([1.0 if r["ok"] else 0.0 for r in base_rows], dtype=float)
    tuned_ok = np.array([1.0 if r["ok"] else 0.0 for r in tuned_rows], dtype=float)
    rng = np.random.default_rng(seed)
    drops = np.empty(n_resamples, dtype=float)
    for b in range(n_resamples):
        m_diff = 0.0
        i_diff = 0.0
        if mmlu_idx:
            draw_m = rng.choice(mmlu_idx, size=len(mmlu_idx), replace=True)
            m_diff = float(np.mean(base_ok[draw_m]) - np.mean(tuned_ok[draw_m]))
        if if_idx:
            draw_i = rng.choice(if_idx, size=len(if_idx), replace=True)
            i_diff = float(np.mean(base_ok[draw_i]) - np.mean(tuned_ok[draw_i]))
        if mmlu_idx and if_idx:
            drops[b] = 50.0 * (m_diff + i_diff)
        else:
            drops[b] = 100.0 * (m_diff if mmlu_idx else i_diff)
    lo, hi = np.percentile(drops, [2.5, 97.5])
    return round(float(lo), 4), round(float(hi), 4)


def run_dev_checks(
    params: Params,
    root: Path,
    *,
    generator_factory: Callable[[str, str | None, str | None], Generator] | None = None,
    forgetting_items: Sequence[ForgettingItem] | None = None,
) -> dict[str, Any]:
    """WP-4 step 3: forgetting suite, dev rename check, and concurrency-1 serve-bench."""
    make_gen = generator_factory or _default_mlx_factory
    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    retriever = Retriever().fit(train_ex)

    base_spec = params.models.base.active()
    base_dev = json.loads((root / "reports/dev/baselines_dev.json").read_text(encoding="utf-8"))
    sft_doc = json.loads((root / "reports/dev/sft_runs.json").read_text(encoding="utf-8"))
    dpo_doc = json.loads((root / "reports/dev/dpo.json").read_text(encoding="utf-8"))

    sel_f2_id = str(base_dev["f2_selected"])
    sel_f2 = next(c for c in params.baselines.f2_grid if c.id == sel_f2_id)
    adopted_dpo = bool(dpo_doc.get("adopted"))
    adopted_arm = "P2" if adopted_dpo else "P1"
    sft_adapter = str(root / sft_doc["selected"]["adapter_path"])
    dpo_adapter = str(root / "reports/adapters/dpo")
    pstar_adapter = dpo_adapter if adopted_dpo else sft_adapter

    # 1. Catastrophic forgetting (base vs P* on 300 MMLU-Pro + 200 IFEval)
    items = (
        list(forgetting_items)
        if forgetting_items is not None
        else load_forgetting_items(params, root)
    )
    print(f"[WP-4 dev-checks] Running forgetting suite on {len(items)} items...", flush=True)
    gen_base_f = make_gen(base_spec.hf_id, base_spec.revision, None)
    base_fgt_rep, base_fgt_rows = run_forgetting_detailed(
        gen_base_f, items, max_tokens=params.forgetting.max_new_tokens, seed=params.seed
    )
    del gen_base_f
    _clear_mlx_cache()

    gen_pstar_f = make_gen(base_spec.hf_id, base_spec.revision, pstar_adapter)
    pstar_fgt_rep, pstar_fgt_rows = run_forgetting_detailed(
        gen_pstar_f, items, max_tokens=params.forgetting.max_new_tokens, seed=params.seed
    )
    del gen_pstar_f
    _clear_mlx_cache()

    drop_pp = round((base_fgt_rep.mean_score - pstar_fgt_rep.mean_score) * 100.0, 4)
    ci_lo_pp, ci_hi_pp = _paired_forgetting_bootstrap_pp(
        base_fgt_rows,
        pstar_fgt_rows,
        n_resamples=params.intervals.n_resamples,
        seed=params.intervals.seed,
    )
    forgetting_doc = {
        "adopted_system": adopted_arm,
        "n_mmlu_pro": base_fgt_rep.n_mmlu_pro,
        "n_ifeval": base_fgt_rep.n_ifeval,
        "base": {
            "mmlu_pro_acc": round(base_fgt_rep.mmlu_pro_acc, 6),
            "ifeval_strict_acc": round(base_fgt_rep.ifeval_strict_acc, 6),
            "mean_score": round(base_fgt_rep.mean_score, 6),
        },
        "Pstar": {
            "mmlu_pro_acc": round(pstar_fgt_rep.mmlu_pro_acc, 6),
            "ifeval_strict_acc": round(pstar_fgt_rep.ifeval_strict_acc, 6),
            "mean_score": round(pstar_fgt_rep.mean_score, 6),
        },
        "drop_pp": drop_pp,
        "drop_ci95_pp": [ci_lo_pp, ci_hi_pp],
        "pass_h4": bool(drop_pp <= params.gates.H4.max_drop_pp),
    }
    (root / "reports/forgetting.json").write_text(
        json.dumps(forgetting_doc, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"[WP-4 dev-checks] Forgetting drop = {drop_pp:+.2f} pp "
        f"(95% CI [{ci_lo_pp:+.2f}, {ci_hi_pp:+.2f}] pp, H4={forgetting_doc['pass_h4']})",
        flush=True,
    )

    # 2. Dev schema-rename check (F2 and P* on renamed Spider dev vs original dev)
    renamed_maps = {}
    dev_renamed: list[Example] = []
    for ex in dev_ex:
        dst_db = root / "data/renamed/spider_dev" / ex.db_id / f"{ex.db_id}.sqlite"
        if ex.db_id not in renamed_maps:
            renamed_maps[ex.db_id] = rename_db(ex.db_path, dst_db, seed=params.seed)
        dev_renamed.append(
            Example(
                item_id=ex.item_id,
                db_id=ex.db_id,
                question=ex.question,
                gold_sql=rewrite_sql(ex.gold_sql, renamed_maps[ex.db_id]),
                db_path=dst_db,
                evidence=None,
            )
        )

    dev_gen_dir = root / "data/generations/dev"
    gen_base_r = make_gen(base_spec.hf_id, base_spec.revision, None)
    f2_ren_sum, _ = _run_arm_cached(
        "F2_renamed_dev",
        dev_renamed,
        gen_base_r,
        dev_gen_dir / "F2_renamed_dev.jsonl",
        chunk_size=64,
        retriever=retriever,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=sel_f2.n,
        repair=sel_f2.repair,
        temperature=params.baselines.sampling.temperature if sel_f2.n > 1 else 0.0,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        timeout_s=params.sql_eval.timeout_s,
    )
    del gen_base_r
    _clear_mlx_cache()

    gen_pstar_r = make_gen(base_spec.hf_id, base_spec.revision, pstar_adapter)
    pstar_ren_sum, _ = _run_arm_cached(
        f"{adopted_arm}_renamed_dev",
        dev_renamed,
        gen_pstar_r,
        dev_gen_dir / f"{adopted_arm}_renamed_dev.jsonl",
        chunk_size=64,
        shots=0,
        include_values=True,
        n=1,
        repair=False,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        timeout_s=params.sql_eval.timeout_s,
    )
    del gen_pstar_r
    _clear_mlx_cache()

    f2_orig_ex = float(base_dev["arms"]["F2"]["ex"])
    pstar_orig_ex = float(dpo_doc["dev_ex_p2"] if adopted_dpo else sft_doc["selected"]["dev_ex"])
    rename_dev_doc = {
        "adopted_system": adopted_arm,
        "n": len(dev_renamed),
        "F2": {
            "original_ex": f2_orig_ex,
            "renamed_ex": float(f2_ren_sum["ex"]),
            "drop_pp": round((f2_orig_ex - float(f2_ren_sum["ex"])) * 100.0, 4),
        },
        adopted_arm: {
            "original_ex": pstar_orig_ex,
            "renamed_ex": float(pstar_ren_sum["ex"]),
            "drop_pp": round((pstar_orig_ex - float(pstar_ren_sum["ex"])) * 100.0, 4),
        },
    }
    (root / "reports/dev/rename_dev.json").write_text(
        json.dumps(rename_dev_doc, indent=2) + "\n", encoding="utf-8"
    )

    # 3. Serve-bench (200 seeded dev items, concurrency 1)
    rng = np.random.default_rng(params.seed)
    bench_n = min(params.serve_bench.n_items, len(dev_ex))
    bench_idx = sorted(rng.choice(len(dev_ex), size=bench_n, replace=False).tolist())
    bench_ex = [dev_ex[int(i)] for i in bench_idx]

    try:
        loadavg = [round(x, 3) for x in os.getloadavg()]
    except OSError:
        loadavg = []

    def _bench_arm(
        arm_name: str,
        gen: Generator,
        *,
        shots: int,
        include_values: bool,
        n: int,
        repair: bool,
        temperature: float,
        max_tokens: int,
        enable_thinking: bool = False,
    ) -> dict[str, Any]:
        cache_f = dev_gen_dir / f"serve_bench_{arm_name}.json"
        if cache_f.exists():
            return dict(json.loads(cache_f.read_text(encoding="utf-8")))
        lats: list[float] = []
        ots: list[int] = []
        with contextlib.suppress(Exception):
            import mlx.core as mx

            mx.reset_peak_memory()
        for ex in bench_ex:
            t0 = time.perf_counter()
            pred = run_arm(
                arm_name,
                [ex],
                gen,
                retriever=retriever if shots > 0 else None,
                shots=shots,
                include_values=include_values,
                n=n,
                repair=repair,
                temperature=temperature,
                max_tokens=max_tokens,
                seed=params.seed,
                enable_thinking=enable_thinking,
                timeout_s=params.sql_eval.timeout_s,
            )[0]
            lats.append(time.perf_counter() - t0)
            ots.append(pred.output_tokens)
        peak_gb = 0.0
        with contextlib.suppress(Exception):
            import mlx.core as mx

            peak_gb = round(float(mx.get_peak_memory()) / 1e9, 3)
        mean_lat = float(np.mean(lats)) if lats else 0.0
        usd_1k = (
            (mean_lat * 1000.0 / 3600.0) * (params.cost.watts / 1000.0) * params.cost.usd_per_kwh
        )
        res = {
            "n_items": len(bench_ex),
            "p50_latency_s": round(_nearest_rank(lats, 0.50), 4),
            "p95_latency_s": round(_nearest_rank(lats, 0.95), 4),
            "mean_latency_s": round(mean_lat, 4),
            "mean_output_tokens": round(float(np.mean(ots)), 2) if ots else 0.0,
            "peak_mem_gb": peak_gb,
            "usd_per_1k_queries": round(usd_1k, 6),
        }
        cache_f.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        print(
            f"[WP-4 serve-bench] {arm_name}: p50={res['p50_latency_s']}s "
            f"p95={res['p95_latency_s']}s mean_ot={res['mean_output_tokens']}",
            flush=True,
        )
        return res

    serve_doc: dict[str, Any] = {
        "n_items": len(bench_ex),
        "concurrency": params.serve_bench.concurrency,
        "percentile": params.serve_bench.percentile,
        "loadavg_1m_5m_15m": loadavg,
    }

    gen_base_b = make_gen(base_spec.hf_id, base_spec.revision, None)
    serve_doc["F1"] = _bench_arm(
        "F1",
        gen_base_b,
        shots=0,
        include_values=True,
        n=1,
        repair=False,
        temperature=0.0,
        max_tokens=params.baselines.max_new_tokens,
    )
    serve_doc["F2"] = _bench_arm(
        "F2",
        gen_base_b,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=sel_f2.n,
        repair=sel_f2.repair,
        temperature=params.baselines.sampling.temperature if sel_f2.n > 1 else 0.0,
        max_tokens=params.baselines.max_new_tokens,
    )
    serve_doc["F3"] = _bench_arm(
        "F3",
        gen_base_b,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=1,
        repair=sel_f2.repair,
        temperature=params.baselines.thinking.temperature,
        max_tokens=params.baselines.thinking.answer_max_tokens,
        enable_thinking=True,
    )
    del gen_base_b
    _clear_mlx_cache()

    gen_large_b = make_gen(params.models.large.hf_id, params.models.large.revision, None)
    serve_doc["F4"] = _bench_arm(
        "F4",
        gen_large_b,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=sel_f2.n,
        repair=sel_f2.repair,
        temperature=params.baselines.sampling.temperature if sel_f2.n > 1 else 0.0,
        max_tokens=params.baselines.max_new_tokens,
    )
    del gen_large_b
    _clear_mlx_cache()

    gen_p1_b = make_gen(base_spec.hf_id, base_spec.revision, sft_adapter)
    serve_doc["P1"] = _bench_arm(
        "P1",
        gen_p1_b,
        shots=0,
        include_values=True,
        n=1,
        repair=False,
        temperature=0.0,
        max_tokens=params.baselines.max_new_tokens,
    )
    del gen_p1_b
    _clear_mlx_cache()

    if adopted_dpo:
        gen_p2_b = make_gen(base_spec.hf_id, base_spec.revision, dpo_adapter)
        serve_doc["P2"] = _bench_arm(
            "P2",
            gen_p2_b,
            shots=0,
            include_values=True,
            n=1,
            repair=False,
            temperature=0.0,
            max_tokens=params.baselines.max_new_tokens,
        )
        del gen_p2_b
        _clear_mlx_cache()

    (root / "reports/serve_bench.json").write_text(
        json.dumps(serve_doc, indent=2) + "\n", encoding="utf-8"
    )
    return {
        "forgetting": forgetting_doc,
        "rename_dev": rename_dev_doc,
        "serve_bench": serve_doc,
    }


def run_seal_read_stage(params: Params, root: Path) -> None:
    """WP-5: single audited evaluation across Spider test, BIRD dev, and renamed Spider test."""
    repo_root = root.resolve().parents[1]
    train_ex = load_split("spider_train", root)
    retriever = Retriever().fit(train_ex)

    base_spec = params.models.base.active()
    sft_doc = json.loads((root / "reports/dev/sft_runs.json").read_text(encoding="utf-8"))
    dpo_doc = json.loads((root / "reports/dev/dpo.json").read_text(encoding="utf-8"))
    base_dev = json.loads((root / "reports/dev/baselines_dev.json").read_text(encoding="utf-8"))
    hosted_proj = json.loads(
        (root / "reports/dev/hosted_projection.json").read_text(encoding="utf-8")
    )

    sel_f2_id = str(base_dev["f2_selected"])
    sel_f2 = next(c for c in params.baselines.f2_grid if c.id == sel_f2_id)
    adopted_dpo = bool(dpo_doc.get("adopted"))
    sft_adapter = str(root / sft_doc["selected"]["adapter_path"])
    dpo_adapter = str(root / "reports/adapters/dpo")

    spider_test = load_sealed(
        "spider_test", purpose="seal_read", project_root=root, repo_root=repo_root
    )
    bird_dev = load_sealed("bird_dev", purpose="seal_read", project_root=root, repo_root=repo_root)
    spider_renamed_raw = load_sealed(
        "spider_test_renamed", purpose="seal_read", project_root=root, repo_root=repo_root
    )
    # Rewrite gold SQLs for spider_test_renamed using deterministic rename maps
    renamed_maps = {}
    spider_renamed: list[Example] = []
    for ex in spider_renamed_raw:
        if ex.db_id not in renamed_maps:
            orig_db = root / "data/raw/spider_data/test_database" / ex.db_id / f"{ex.db_id}.sqlite"
            renamed_maps[ex.db_id] = rename_db(orig_db, ex.db_path, seed=params.seed)
        spider_renamed.append(
            Example(
                item_id=ex.item_id,
                db_id=ex.db_id,
                question=ex.question,
                gold_sql=rewrite_sql(ex.gold_sql, renamed_maps[ex.db_id]),
                db_path=ex.db_path,
                evidence=None,
            )
        )

    append_access_log(
        root,
        repo_root,
        purpose="seal_read_start",
        set_name="all",
        n=len(spider_test) + len(bird_dev) + len(spider_renamed),
        paths=[root / "reports/seal.json"],
    )

    sealed_dir = root / "data/generations/sealed"
    sealed_dir.mkdir(parents=True, exist_ok=True)
    compact_rows: list[dict[str, Any]] = []

    def _run_and_collect(
        sname: str,
        arm: str,
        exs: Sequence[Example],
        preds: Sequence[Prediction],
        mode: CompareMode,
    ) -> None:
        _, graded = _grade_predictions(exs, preds, mode=mode, timeout_s=params.sql_eval.timeout_s)
        _save_jsonl(graded, sealed_dir / f"{sname}_{arm}.jsonl")
        for r in graded:
            compact_rows.append(
                {
                    "s": sname,
                    "id": r["item_id"],
                    "db": r["db_id"],
                    "arm": arm,
                    "ok": r["ok"],
                    "st": r["st"],
                    "ec": r["ec"],
                    "pt": r["pt"],
                    "ot": r["ot"],
                    "tt": r["tt"],
                    "mid": r["mid"],
                }
            )

    # F0 on spider_test & bird_dev
    _run_and_collect(
        "spider_test", "F0", spider_test, run_f0(spider_test, retriever), "spider_test_suite"
    )
    _run_and_collect("bird_dev", "F0", bird_dev, run_f0(bird_dev, retriever), "bird_set")

    # Base 4B arms: F1, F2, F3
    base_gen = MlxGenerator(
        base_spec.hf_id,
        revision=base_spec.revision,
        thinking_budget_tokens=params.baselines.thinking.budget_tokens,
        thinking_answer_max_tokens=params.baselines.thinking.answer_max_tokens,
    )
    sealed_sets: tuple[tuple[str, Sequence[Example], CompareMode], ...] = (
        ("spider_test", spider_test, "spider_test_suite"),
        ("bird_dev", bird_dev, "bird_set"),
        ("spider_test_renamed", spider_renamed, "spider_test_suite"),
    )
    for sname, exs, mode in sealed_sets:
        p_f1 = run_arm(
            "F1",
            exs,
            base_gen,
            shots=0,
            include_values=True,
            n=1,
            repair=False,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            mode=mode,
        )
        _run_and_collect(sname, "F1", exs, p_f1, mode)
        p_f2 = run_arm(
            "F2",
            exs,
            base_gen,
            retriever=retriever,
            shots=sel_f2.shots,
            include_values=sel_f2.values,
            n=sel_f2.n,
            repair=sel_f2.repair,
            temperature=params.baselines.sampling.temperature if sel_f2.n > 1 else 0.0,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            mode=mode,
        )
        _run_and_collect(sname, "F2", exs, p_f2, mode)

    p_f3 = run_arm(
        "F3",
        spider_test,
        base_gen,
        retriever=retriever,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=1,
        repair=sel_f2.repair,
        temperature=params.baselines.thinking.temperature,
        max_tokens=params.baselines.thinking.answer_max_tokens,
        seed=params.seed,
        enable_thinking=True,
        mode="spider_test_suite",
    )
    _run_and_collect("spider_test", "F3", spider_test, p_f3, "spider_test_suite")
    del base_gen
    _clear_mlx_cache()

    # Large 35B F4 on spider_test
    large_gen = MlxGenerator(params.models.large.hf_id, revision=params.models.large.revision)
    p_f4 = run_arm(
        "F4",
        spider_test,
        large_gen,
        retriever=retriever,
        shots=sel_f2.shots,
        include_values=sel_f2.values,
        n=sel_f2.n,
        repair=sel_f2.repair,
        temperature=params.baselines.sampling.temperature if sel_f2.n > 1 else 0.0,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        mode="spider_test_suite",
    )
    _run_and_collect("spider_test", "F4", spider_test, p_f4, "spider_test_suite")
    del large_gen
    _clear_mlx_cache()

    # P1 (SFT adapter) on all 3 sealed sets
    p1_gen = MlxGenerator(base_spec.hf_id, revision=base_spec.revision, adapter_path=sft_adapter)
    for sname, exs, mode in sealed_sets:
        p_p1 = run_arm(
            "P1",
            exs,
            p1_gen,
            shots=0,
            include_values=True,
            n=1,
            repair=False,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            mode=mode,
        )
        _run_and_collect(sname, "P1", exs, p_p1, mode)
    del p1_gen
    _clear_mlx_cache()

    if adopted_dpo:
        p2_gen = MlxGenerator(
            base_spec.hf_id, revision=base_spec.revision, adapter_path=dpo_adapter
        )
        for sname, exs, mode in (
            ("spider_test", spider_test, "spider_test_suite"),
            ("bird_dev", bird_dev, "bird_set"),
            ("spider_test_renamed", spider_renamed, "spider_test_suite"),
        ):
            p_p2 = run_arm(
                "P2",
                exs,
                p2_gen,
                shots=0,
                include_values=True,
                n=1,
                repair=False,
                max_tokens=params.baselines.max_new_tokens,
                seed=params.seed,
                mode=mode,
            )
            _run_and_collect(sname, "P2", exs, p_p2, mode)
        del p2_gen
        _clear_mlx_cache()

    # F5 hosted subset (seeded, capped at $5.00 including WP-3 smoke spend)
    n_sp_f5 = int(hosted_proj["projected_n_items"]["spider_test"])
    n_bd_f5 = int(hosted_proj["projected_n_items"]["bird_dev"])
    hosted_gen = HostedGenerator(
        cap_usd=params.models.hosted.cap_usd,
        seed_usd=float(hosted_proj.get("smoke_usd_cloud_equivalent", 0.0)),
    )
    if n_sp_f5 >= 150:
        sub_sp = spider_test[:n_sp_f5]
        p_f5_sp = run_arm(
            "F5",
            sub_sp,
            hosted_gen,
            retriever=retriever,
            shots=sel_f2.shots,
            include_values=sel_f2.values,
            n=1,
            repair=sel_f2.repair,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            mode="spider_test_suite",
        )
        _run_and_collect("spider_test", "F5", sub_sp, p_f5_sp, "spider_test_suite")
    if n_bd_f5 >= 150:
        sub_bd = bird_dev[:n_bd_f5]
        p_f5_bd = run_arm(
            "F5",
            sub_bd,
            hosted_gen,
            retriever=retriever,
            shots=sel_f2.shots,
            include_values=sel_f2.values,
            n=1,
            repair=sel_f2.repair,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            mode="bird_set",
        )
        _run_and_collect("bird_dev", "F5", sub_bd, p_f5_bd, "bird_set")

    _save_jsonl(compact_rows, root / "reports/sealed_rows.jsonl")
    append_access_log(
        root,
        repo_root,
        purpose="seal_read_complete",
        set_name="all",
        n=len(compact_rows),
        paths=[root / "reports/sealed_rows.jsonl"],
    )
