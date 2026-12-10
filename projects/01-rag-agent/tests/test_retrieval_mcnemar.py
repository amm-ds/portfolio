"""Fast unit tests for scripts/retrieval_mcnemar.py (WP3 / F7)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pytest

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "retrieval_mcnemar.py"


def _load_script() -> Any:
    spec = importlib.util.spec_from_file_location("retrieval_mcnemar", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_mcnemar_pair_known_4_vs_1_case() -> None:
    """Hand-built 2x2 reproducing the committed 84/4/1/3 table -> exact p = 0.375."""
    mod = _load_script()
    # 84 both hit, 4 s3-only hit, 1 r0-only hit, 3 both miss (n = 92)
    r0 = [1] * 84 + [0] * 4 + [1] * 1 + [0] * 3
    s3 = [1] * 84 + [1] * 4 + [0] * 1 + [0] * 3

    res = mod._mcnemar_pair(r0, s3)
    assert res["contingency"] == {
        "both_hit": 84,
        "s3_only_hit": 4,
        "r0_only_hit": 1,
        "both_miss": 3,
        "discordant": 5,
    }
    assert res["mcnemar_exact_two_sided_p"] == pytest.approx(0.375, abs=1e-6)
    assert res["r0_rate"] == pytest.approx(85 / 92, abs=1e-6)
    assert res["s3_rate"] == pytest.approx(88 / 92, abs=1e-6)
    assert res["ci_crosses_zero"] is True


def test_mcnemar_pair_zero_discordant_returns_p_one() -> None:
    """Identical hit vectors have 0 discordant pairs and exact p = 1.0."""
    mod = _load_script()
    hits = [1, 1, 0, 1, 0, 1]
    res = mod._mcnemar_pair(hits, hits)
    assert res["contingency"]["discordant"] == 0
    assert res["mcnemar_exact_two_sided_p"] == 1.0
    assert res["delta_s3_minus_r0"] == 0.0
