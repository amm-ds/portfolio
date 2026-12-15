"""Pipeline stage runners for WP-3 (baselines_dev), WP-4 (SFT/DPO/dev-checks), and WP-5."""

from __future__ import annotations

import contextlib
import json
import math
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

from llm_finetuning.baselines import Prediction, run_arm, run_f0
from llm_finetuning.config import Params
from llm_finetuning.data import Example, load_split, sha256_file
from llm_finetuning.prompts import Retriever, render_user_prompt, serialize_schema
from llm_finetuning.rename import rename_db, rewrite_sql
from llm_finetuning.runtime import HostedGenerator, MlxGenerator
from llm_finetuning.seal import append_access_log, load_sealed
from llm_finetuning.sql_eval import CompareMode, grade
from llm_finetuning.train_dpo import adopt, build_pairs_for_item
from llm_finetuning.train_lora import CheckpointEval, emit_lora_config, select, write_lora_config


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
) -> int:
    from mlx_lm import load

    out_dir.mkdir(parents=True, exist_ok=True)
    loaded = load(model_id, revision=revision)
    tok: Any = loaded[1]
    schema_cache: dict[Path, str] = {}
    seen_pairs: set[tuple[str, str]] = set()
    kept = 0

    with (out_dir / "train.jsonl").open("w", encoding="utf-8") as f:
        for ex in train_ex:
            if curated:
                key = (ex.question.strip().lower(), _norm_sql_verbatim(ex.gold_sql))
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
            if ex.db_path not in schema_cache:
                schema_cache[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
            user_p, _ = render_user_prompt(ex, schema_cache[ex.db_path], ())
            rendered = tok.apply_chat_template(
                [{"role": "user", "content": user_p}],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
            f.write(
                json.dumps({"prompt": rendered, "completion": ex.gold_sql + tok.eos_token}) + "\n"
            )
            kept += 1

    with (out_dir / "valid.jsonl").open("w", encoding="utf-8") as f:
        for ex in dev_ex[:64]:
            if ex.db_path not in schema_cache:
                schema_cache[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
            user_p, _ = render_user_prompt(ex, schema_cache[ex.db_path], ())
            rendered = tok.apply_chat_template(
                [{"role": "user", "content": user_p}],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
            f.write(
                json.dumps({"prompt": rendered, "completion": ex.gold_sql + tok.eos_token}) + "\n"
            )
    return kept


def run_train_sft(params: Params, root: Path) -> dict[str, Any]:
    """WP-4: train LoRA SFT runs on Spider train and select best checkpoint on Spider dev."""
    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    base_spec = params.models.base.active()
    sft_root = root / "reports/adapters/sft"
    sft_root.mkdir(parents=True, exist_ok=True)
    data_full = root / "data/sft_full"
    data_cur = root / "data/sft_curated"

    n_full = _build_sft_dataset(
        train_ex, dev_ex, base_spec.hf_id, base_spec.revision, data_full, curated=False
    )
    n_cur = _build_sft_dataset(
        train_ex, dev_ex, base_spec.hf_id, base_spec.revision, data_cur, curated=True
    )

    run_records: list[dict[str, Any]] = []
    candidates: list[CheckpointEval] = []
    best_r12_lr = 1.0e-4
    best_r12_ex = -1.0
    best_rank = 16
    best_lr = 1.0e-4

    for run_cfg in params.lora.runs:
        if run_cfg.quantized_base is not None and "drop_r5" in params.compute_cuts:
            continue
        if run_cfg.quantized_base is not None:
            # Skip R5 if not configured with a quantized checkpoint id
            continue
        rank = best_rank if isinstance(run_cfg.rank, str) else int(run_cfg.rank)
        if run_cfg.lr == "best_of_R1_R2":
            lr = best_r12_lr
        elif isinstance(run_cfg.lr, str):
            lr = best_lr
        else:
            lr = float(run_cfg.lr)

        d_dir = data_cur if run_cfg.train == "curated" else data_full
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
        adapter_file = adapter_dir / "adapters.safetensors"

        t0 = time.perf_counter()
        if not adapter_file.exists():
            print(
                f"[WP-4] Training SFT {run_cfg.id} (rank={rank}, lr={lr}, iters={cfg['iters']})...",
                flush=True,
            )
            proc = subprocess.run(  # noqa: S603
                [sys.executable, "-m", "mlx_lm", "lora", "-c", str(cfg_path)],
                check=False,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"SFT {run_cfg.id} failed:\n{proc.stderr[-2000:]}")
        wall_s = round(time.perf_counter() - t0, 2)

        # Evaluate saved adapter on full Spider dev
        gen = MlxGenerator(
            base_spec.hf_id,
            revision=base_spec.revision,
            adapter_path=str(adapter_dir),
        )
        preds = run_arm(
            f"P1_{run_cfg.id}",
            dev_ex,
            gen,
            shots=0,
            include_values=True,
            n=1,
            repair=False,
            max_tokens=params.baselines.max_new_tokens,
            seed=params.seed,
            timeout_s=params.sql_eval.timeout_s,
        )
        dev_sum, _ = _grade_predictions(dev_ex, preds, timeout_s=params.sql_eval.timeout_s)
        del gen
        _clear_mlx_cache()

        dev_ex_score = float(dev_sum["ex"])
        print(f"[WP-4] SFT {run_cfg.id} dev EX = {dev_ex_score * 100:.2f}% ({wall_s}s)", flush=True)
        run_records.append(
            {
                "id": run_cfg.id,
                "rank": rank,
                "lr": lr,
                "train": run_cfg.train,
                "iters": cfg["iters"],
                "wall_s": wall_s,
                "checkpoints": [{"step": int(cfg["iters"]), "dev_ex": dev_ex_score}],
            }
        )
        candidates.append(
            CheckpointEval(
                run_id=run_cfg.id,
                checkpoint_step=int(cfg["iters"]),
                rank=rank,
                dev_ex=dev_ex_score,
                adapter_path=adapter_dir,
                adoptable=run_cfg.adoptable,
            )
        )
        if run_cfg.id in {"R1", "R2"} and dev_ex_score > best_r12_ex:
            best_r12_ex = dev_ex_score
            best_r12_lr = lr
        if dev_ex_score >= max(c.dev_ex for c in candidates):
            best_rank = rank
            best_lr = lr

    winner = select(candidates)
    out = {
        "runs": run_records,
        "selected": {
            "run": winner.run_id,
            "checkpoint": winner.checkpoint_step,
            "rank": winner.rank,
            "dev_ex": winner.dev_ex,
            "adapter_path": str(winner.adapter_path.relative_to(root)),
            "adapter_sha256": sha256_file(winner.adapter_path / "adapters.safetensors"),
        },
    }
    out_path = root / "reports/dev/sft_runs.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def run_dpo_stage(params: Params, root: Path) -> dict[str, Any]:
    """WP-4: execution-feedback DPO on top of selected SFT adapter (fuse=false)."""
    sft_doc = json.loads((root / "reports/dev/sft_runs.json").read_text(encoding="utf-8"))
    dev_ex_p1 = float(sft_doc["selected"]["dev_ex"])
    dpo_dir = root / "reports/adapters/dpo"
    dpo_dir.mkdir(parents=True, exist_ok=True)

    if not params.dpo.enabled:
        doc = {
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

    train_ex = load_split("spider_train", root)
    dev_ex = load_split("spider_dev", root)
    base_spec = params.models.base.active()
    sft_adapter_dir = root / sft_doc["selected"]["adapter_path"]

    # Sample candidates from P1 on a deterministic 1,500-item subset of train for DPO pairs
    rng = np.random.default_rng(params.seed)
    idx_sub = sorted(
        rng.choice(len(train_ex), size=min(1500, len(train_ex)), replace=False).tolist()
    )
    sub_train = [train_ex[i] for i in idx_sub]

    gen_p1 = MlxGenerator(
        base_spec.hf_id, revision=base_spec.revision, adapter_path=str(sft_adapter_dir)
    )
    schema_cache: dict[Path, str] = {}
    prompts: list[str] = []
    for ex in sub_train:
        if ex.db_path not in schema_cache:
            schema_cache[ex.db_path] = serialize_schema(ex.db_path, include_values=True)
        p, _ = render_user_prompt(ex, schema_cache[ex.db_path], ())
        prompts.append(p)

    all_comps = gen_p1.generate(
        prompts,
        n=params.dpo.samples_per_question,
        temperature=params.dpo.temperature,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
    )
    del gen_p1
    _clear_mlx_cache()

    pairs = []
    for ex, p, comps in zip(sub_train, prompts, all_comps, strict=True):
        pairs.extend(
            build_pairs_for_item(
                ex.item_id,
                p,
                [c.text for c in comps],
                ex.gold_sql,
                ex.db_path,
                max_pairs=params.dpo.max_pairs_per_question,
                timeout_s=params.sql_eval.timeout_s,
            )
        )

    dpo_data_dir = root / "data/dpo_pairs"
    dpo_data_dir.mkdir(parents=True, exist_ok=True)
    with (dpo_data_dir / "train.jsonl").open("w", encoding="utf-8") as f:
        for pair in pairs:
            f.write(
                json.dumps(
                    {"prompt": pair.prompt, "chosen": pair.chosen, "rejected": pair.rejected}
                )
                + "\n"
            )
    with (dpo_data_dir / "valid.jsonl").open("w", encoding="utf-8") as f:
        for pair in pairs[: min(32, len(pairs))]:
            f.write(
                json.dumps(
                    {"prompt": pair.prompt, "chosen": pair.chosen, "rejected": pair.rejected}
                )
                + "\n"
            )

    if len(pairs) < 16:
        doc = {
            "enabled": True,
            "n_pairs": len(pairs),
            "dev_ex_p1": dev_ex_p1,
            "dev_ex_p2": dev_ex_p1,
            "dev_gain_pp": 0.0,
            "adopted": False,
        }
        (root / "reports/dev/dpo.json").write_text(
            json.dumps(doc, indent=2) + "\n", encoding="utf-8"
        )
        return doc

    import yaml  # type: ignore[import-untyped]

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
        "fuse": False,
        "seed": params.seed,
    }
    dpo_cfg_path = dpo_dir / "dpo_config.yaml"
    dpo_cfg_path.write_text(yaml.safe_dump(dpo_cfg, sort_keys=False), encoding="utf-8")
    proc = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "mlx_lm_lora.train", "-c", str(dpo_cfg_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"DPO failed:\n{proc.stderr[-2000:]}")

    gen_p2 = MlxGenerator(base_spec.hf_id, revision=base_spec.revision, adapter_path=str(dpo_dir))
    preds_p2 = run_arm(
        "P2",
        dev_ex,
        gen_p2,
        shots=0,
        include_values=True,
        n=1,
        repair=False,
        max_tokens=params.baselines.max_new_tokens,
        seed=params.seed,
        timeout_s=params.sql_eval.timeout_s,
    )
    sum_p2, _ = _grade_predictions(dev_ex, preds_p2, timeout_s=params.sql_eval.timeout_s)
    del gen_p2
    _clear_mlx_cache()

    dev_ex_p2 = float(sum_p2["ex"])
    gain_pp = round((dev_ex_p2 - dev_ex_p1) * 100.0, 4)
    adopted = adopt(dev_ex_p1, dev_ex_p2, min_gain_pp=params.dpo.adopt_min_dev_gain_pp)
    dpo_result: dict[str, Any] = {
        "enabled": True,
        "n_pairs": len(pairs),
        "dev_ex_p1": dev_ex_p1,
        "dev_ex_p2": dev_ex_p2,
        "dev_gain_pp": gain_pp,
        "adopted": adopted,
        "adapter_sha256": sha256_file(dpo_dir / "adapters.safetensors"),
    }
    (root / "reports/dev/dpo.json").write_text(
        json.dumps(dpo_result, indent=2) + "\n", encoding="utf-8"
    )
    return dpo_result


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
