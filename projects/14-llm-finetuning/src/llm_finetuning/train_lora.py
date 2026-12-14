"""LoRA SFT configuration emission and deterministic checkpoint selection."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

from llm_finetuning.config import Params


@dataclass(frozen=True)
class CheckpointEval:
    run_id: str
    checkpoint_step: int
    rank: int
    dev_ex: float
    adapter_path: Path
    adoptable: bool = True


@dataclass(frozen=True)
class Selection:
    run_id: str
    checkpoint_step: int
    rank: int
    dev_ex: float
    adapter_path: Path


def emit_lora_config(
    params: Params,
    *,
    run_id: str,
    rank: int,
    lr: float,
    data_dir: Path,
    adapter_dir: Path,
    n_train: int,
) -> dict[str, Any]:
    """Build an ``mlx_lm lora`` config mapping for one SFT run."""
    c = params.lora.common
    iters = math.ceil(c.epochs * n_train / c.batch_size)
    eval_every = max(1, math.ceil(c.eval_every_epochs * n_train / c.batch_size))
    cfg: dict[str, Any] = {
        "model": params.models.base.active().hf_id,
        "train": True,
        "data": str(data_dir),
        "fine_tune_type": "lora",
        "num_layers": c.num_layers,
        "batch_size": c.batch_size,
        "iters": iters,
        "learning_rate": lr,
        "steps_per_report": 25,
        "steps_per_eval": eval_every,
        "save_every": eval_every,
        "adapter_path": str(adapter_dir / run_id),
        "max_seq_length": c.max_seq_length,
        "grad_checkpoint": c.grad_checkpoint,
        "mask_prompt": c.mask_prompt,
        "seed": params.seed,
        "lora_parameters": {
            "rank": rank,
            "dropout": c.dropout,
            "scale": c.scale,
        },
    }
    if c.keys is not None:
        cfg["lora_parameters"]["keys"] = c.keys
    return cfg


def write_lora_config(cfg: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return path


def select(candidates: Sequence[CheckpointEval]) -> Selection:
    """Pick adoptable checkpoint with max dev EX; tie-break by earlier checkpoint, smaller rank."""
    adoptable = [c for c in candidates if c.adoptable]
    if not adoptable:
        raise ValueError("No adoptable checkpoints to select from")
    winner = max(
        adoptable,
        key=lambda c: (round(c.dev_ex, 12), -c.checkpoint_step, -c.rank),
    )
    return Selection(
        run_id=winner.run_id,
        checkpoint_step=winner.checkpoint_step,
        rank=winner.rank,
        dev_ex=winner.dev_ex,
        adapter_path=winner.adapter_path,
    )
