"""Full 7,600-row AG News test-set reference evaluation (R13).

Scores both the project's persisted full-120k fine-tune
(``reports/models/distilbert_fulldata.pt``) and a public HuggingFace
DistilBERT AG News checkpoint over the entire 7,600-row AG News test split
so external SOTA placement rests on a locally executed, paired comparison
rather than a self-reported literature number.

Artifact: ``reports/distilbert_full_test_7600.json``.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from portfolio_core.logging import get_logger
from portfolio_eval.ml import classification_metrics
from sklearn import metrics as skm
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from nlp_classification.config import NLPConfig
from nlp_classification.data import LABEL_COLUMN, TEXT_COLUMN, load_ag_news, tokenize_dataset
from nlp_classification.evaluate import load_tokenizer, paired_macro_f1_delta
from nlp_classification.model import (
    FULLDATA_MODEL_PATH,
    build_nn_model,
    load_nn_state_dict,
    predict_proba_nn,
)

logger = get_logger(__name__)

DEFAULT_PUBLIC_CHECKPOINT = "textattack/distilbert-base-uncased-ag-news"
DEFAULT_PUBLIC_REVISION = "52ee64de95f38323f136c6f6b05e1af7c433417e"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _metrics_dict(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    out = {m.name: m.value for m in classification_metrics(y_true, y_pred)}
    out["f1_weighted"] = float(skm.f1_score(y_true, y_pred, average="weighted", zero_division=0))
    return out


def score_from_logits(
    y_true: list[int],
    local_logits: np.ndarray,
    ref_logits: np.ndarray,
    *,
    n_bootstrap: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Argmax logits and compute per-arm metrics plus paired macro-F1 delta."""
    local_pred = [int(i) for i in np.argmax(np.asarray(local_logits), axis=1).tolist()]
    ref_pred = [int(i) for i in np.argmax(np.asarray(ref_logits), axis=1).tolist()]
    return {
        "local_metrics": _metrics_dict(y_true, local_pred),
        "public_metrics": _metrics_dict(y_true, ref_pred),
        "paired_delta_local_minus_public": paired_macro_f1_delta(
            y_true,
            local_pred,
            ref_pred,
            n_bootstrap=n_bootstrap,
            seed=seed,
        ),
    }


def _predict_public_checkpoint(
    checkpoint: str,
    texts: list[str],
    max_length: int,
    batch_size: int,
    device: torch.device,
    *,
    revision: str = DEFAULT_PUBLIC_REVISION,
) -> np.ndarray:
    tokenizer = AutoTokenizer.from_pretrained(checkpoint, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(checkpoint, revision=revision)
    model.to(device)
    model.eval()
    logit_batches: list[np.ndarray] = []
    with torch.no_grad():
        for start in range(0, len(texts), batch_size):
            batch_texts = texts[start : start + batch_size]
            enc = tokenizer(
                batch_texts,
                truncation=True,
                padding=True,
                max_length=max_length,
                return_tensors="pt",
            )
            enc = {k: v.to(device) for k, v in enc.items()}
            logits = model(**enc).logits
            logit_batches.append(logits.cpu().numpy())
    return np.concatenate(logit_batches, axis=0)


def run_full_test_sota(
    cfg: NLPConfig,
    checkpoint: str = DEFAULT_PUBLIC_CHECKPOINT,
    revision: str = DEFAULT_PUBLIC_REVISION,
    batch_size: int = 64,
    loader: Any = load_ag_news,
) -> dict[str, Any]:
    """Score local full-120k and public DistilBERT on all 7,600 AG News test rows."""
    started = time.perf_counter()
    raw_test = loader()["test"]
    texts = [str(t) for t in raw_test[TEXT_COLUMN]]
    y_true = [int(v) for v in raw_test[LABEL_COLUMN]]
    n_labels = 4
    device = torch.device("cpu")

    # 1. Local full-120k DistilBERT artifact
    local_path = cfg.models_dir / FULLDATA_MODEL_PATH
    local_tok = load_tokenizer(cfg.model_name)
    tokenized = tokenize_dataset(raw_test, local_tok, cfg.max_length)
    local_model = build_nn_model(cfg, n_labels)
    local_model = load_nn_state_dict(local_model, local_path, device)
    local_proba = predict_proba_nn(local_model, tokenized, device, batch_size)

    # 2. Public HuggingFace DistilBERT AG News reference checkpoint (pinned revision)
    ref_logits = _predict_public_checkpoint(
        checkpoint=checkpoint,
        texts=texts,
        max_length=cfg.max_length,
        batch_size=batch_size,
        device=device,
        revision=revision,
    )

    scored = score_from_logits(
        y_true,
        local_proba,
        ref_logits,
        n_bootstrap=2000,
        seed=cfg.seed,
    )

    doc: dict[str, Any] = {
        "generated_by": "nlp_classification.cli full-test-sota",
        "dataset": "ag_news/test",
        "n_rows": len(y_true),
        "max_length": cfg.max_length,
        "device": str(device),
        "inputs_sha256": {
            str(FULLDATA_MODEL_PATH): _sha256_file(local_path),
        },
        "local_full_120k": {
            "artifact": str(FULLDATA_MODEL_PATH),
            "metrics": scored["local_metrics"],
        },
        "public_reference": {
            "checkpoint": checkpoint,
            "checkpoint_revision": revision,
            "metrics": scored["public_metrics"],
        },
        "paired_delta_local_minus_public": scored["paired_delta_local_minus_public"],
        "elapsed_s": round(time.perf_counter() - started, 2),
    }

    out_path = Path(cfg.reports_dir) / "distilbert_full_test_7600.json"
    out_path.write_text(json.dumps(doc, indent=2) + "\n")
    logger.info("full-test-sota wrote %s in %.1fs", out_path, doc["elapsed_s"])
    return doc
