"""Fast unit tests for nlp_classification.sota_reference (WP3 / F7, offline)."""

from __future__ import annotations

import numpy as np
import pytest
from nlp_classification.sota_reference import (
    DEFAULT_PUBLIC_CHECKPOINT,
    DEFAULT_PUBLIC_REVISION,
    score_from_logits,
)


def test_public_checkpoint_revision_is_pinned_commit_sha() -> None:
    """HF reference checkpoint must pin an immutable 40-hex commit revision."""
    assert DEFAULT_PUBLIC_CHECKPOINT == "textattack/distilbert-base-uncased-ag-news"
    assert len(DEFAULT_PUBLIC_REVISION) == 40
    assert all(ch in "0123456789abcdef" for ch in DEFAULT_PUBLIC_REVISION)


def test_score_from_logits_metrics_and_paired_delta() -> None:
    """Pure scoring and paired macro-F1 delta on fake logits with zero network calls."""
    y_true = [0, 1, 2, 3, 0, 1, 2, 3]
    # Local predicts 100% accurately; public misses two items (indices 0 and 1).
    local_logits = np.eye(4, dtype=np.float32)[[0, 1, 2, 3, 0, 1, 2, 3]] * 5.0
    ref_logits = np.eye(4, dtype=np.float32)[[1, 0, 2, 3, 0, 1, 2, 3]] * 5.0

    scored = score_from_logits(y_true, local_logits, ref_logits, n_bootstrap=200, seed=42)
    assert scored["local_metrics"]["accuracy"] == pytest.approx(1.0)
    assert scored["local_metrics"]["f1_macro"] == pytest.approx(1.0)
    assert scored["local_metrics"]["f1_weighted"] == pytest.approx(1.0)
    assert scored["public_metrics"]["accuracy"] == pytest.approx(0.75)

    paired = scored["paired_delta_local_minus_public"]
    expected_delta = scored["local_metrics"]["f1_macro"] - scored["public_metrics"]["f1_macro"]
    assert paired["delta_f1_macro"] == pytest.approx(expected_delta, abs=1e-9)
    assert paired["ci_95"][0] <= paired["delta_f1_macro"] <= paired["ci_95"][1]
    assert paired["n_bootstrap"] == 200
    assert paired["seed"] == 42
