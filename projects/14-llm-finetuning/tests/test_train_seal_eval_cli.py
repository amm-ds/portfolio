"""Offline tests for LoRA selection, DPO H5, forgetting, seal guards, evaluate, figures, and CLI."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from llm_finetuning.cli import app
from llm_finetuning.config import load_params
from llm_finetuning.data import ids_sha256, sha256_file
from llm_finetuning.evaluate import build_metrics, write_metrics_deterministic
from llm_finetuning.figures import build_figures, write_figures
from llm_finetuning.forgetting import (
    ForgettingItem,
    check_ifeval_prompt,
    parse_mmlu_letter,
    run_forgetting,
)
from llm_finetuning.report import build_report
from llm_finetuning.seal import SealError, append_access_log, verify_seal_read_preconditions
from llm_finetuning.train_dpo import adopt, build_pairs_for_item
from llm_finetuning.train_lora import CheckpointEval, emit_lora_config, select
from typer.testing import CliRunner

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_params_and_lora_selection_and_dpo(sample_db: Path, tmp_path: Path) -> None:
    params = load_params(PROJECT_ROOT / "params.yaml")
    assert params.models.base.selected == "fallback"

    cfg = emit_lora_config(
        params,
        run_id="R1",
        rank=16,
        lr=1e-4,
        data_dir=tmp_path / "d",
        adapter_dir=tmp_path / "a",
        n_train=100,
    )
    assert cfg["iters"] == 25 and cfg["max_seq_length"] == 1536
    assert cfg["lora_parameters"]["rank"] == 16

    cands = [
        CheckpointEval("R1", 200, 16, 0.80, tmp_path / "r1_200"),
        CheckpointEval("R2", 100, 32, 0.80, tmp_path / "r2_100"),
        CheckpointEval("R3", 100, 16, 0.80, tmp_path / "r3_100"),
        CheckpointEval("R5", 50, 16, 0.99, tmp_path / "r5_50", adoptable=False),
    ]
    win = select(cands)
    assert win.run_id == "R3"

    assert adopt(0.70, 0.71, min_gain_pp=1.0) is True
    assert adopt(0.70, 0.709, min_gain_pp=1.0) is False

    pairs = build_pairs_for_item(
        "t1",
        "prompt",
        ["SELECT COUNT(*) FROM student", "SELECT 999", "SELECT * FROM bad_tbl"],
        "SELECT COUNT(*) FROM student",
        sample_db,
        max_pairs=2,
    )
    assert len(pairs) == 2


def test_forgetting_suite(fake_generator_cls: Any) -> None:
    assert parse_mmlu_letter("The answer is (C).") == "C"
    assert parse_mmlu_letter("<think>hmm</think>\nB") == "B"
    assert parse_mmlu_letter("") is None

    spec = json.dumps(
        [
            {"instruction_id": "punctuation:no_comma", "kwargs": {}},
            {"instruction_id": "keywords:existence", "kwargs": {"keywords": ["alpha"]}},
        ]
    )
    assert check_ifeval_prompt("alpha beta", spec) is True
    assert check_ifeval_prompt("alpha, beta", spec) is False
    assert (
        check_ifeval_prompt(
            '{"a": 1}',
            json.dumps([{"instruction_id": "detectable_format:json_format", "kwargs": {}}]),
        )
        is True
    )

    items = [
        ForgettingItem("m1", "mmlu_pro", "Q?", "B"),
        ForgettingItem(
            "i1",
            "ifeval",
            "Write json",
            json.dumps([{"instruction_id": "detectable_format:json_format", "kwargs": {}}]),
        ),
    ]
    rep = run_forgetting(fake_generator_cls([["Answer: B"], ['{"ok": true}']]), items)
    assert rep.mmlu_pro_acc == 1.0 and rep.ifeval_strict_acc == 1.0 and rep.mean_score == 1.0


def test_seal_preconditions_and_second_read_refusal(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    proj = repo / "projects/14-llm-finetuning"
    (proj / "reports").mkdir(parents=True)
    git_bin = shutil.which("git") or "git"
    subprocess.run([git_bin, "init", "-q"], cwd=repo, check=True)  # noqa: S603
    subprocess.run([git_bin, "config", "user.email", "t@example.com"], cwd=repo, check=True)  # noqa: S603
    subprocess.run([git_bin, "config", "user.name", "Test"], cwd=repo, check=True)  # noqa: S603

    seal_p = proj / "reports/seal.json"
    seal_p.write_text(
        json.dumps({"spider_test": {"ids_sha256": ids_sha256(["a"])}}), encoding="utf-8"
    )
    prereg_p = proj / "reports/preregistration.json"
    prereg_p.write_text(json.dumps({"seal_sha256": sha256_file(seal_p)}), encoding="utf-8")
    lock_p = proj / "reports/system_lock.json"
    lock_p.write_text(
        json.dumps({"preregistration_sha256": sha256_file(prereg_p), "adapter_hashes": {}}),
        encoding="utf-8",
    )

    # Untracked lock files must fail
    with pytest.raises(SealError, match="not git-tracked"):
        verify_seal_read_preconditions(proj, repo)

    subprocess.run([git_bin, "add", "."], cwd=repo, check=True)  # noqa: S603
    subprocess.run([git_bin, "commit", "-qm", "lock"], cwd=repo, check=True)  # noqa: S603
    verify_seal_read_preconditions(proj, repo)

    # After seal_read_complete, second read must fail
    append_access_log(
        proj, repo, purpose="seal_read_complete", set_name="spider_test", n=1, paths=[seal_p]
    )
    with pytest.raises(SealError, match="Refusing second seal_read"):
        verify_seal_read_preconditions(proj, repo)


def test_load_sealed_spider_and_bird(sample_db: Path, tmp_path: Path) -> None:
    from llm_finetuning.seal import load_sealed

    repo = tmp_path / "repo2"
    proj = repo / "projects/14-llm-finetuning"
    (proj / "data/raw/spider_data/test_database/tdb").mkdir(parents=True)
    (proj / "data/raw/bird_dev/dev_20240627/dev_databases/bdb").mkdir(parents=True)
    (proj / "reports").mkdir(parents=True)
    shutil.copy2(sample_db, proj / "data/raw/spider_data/test_database/tdb/tdb.sqlite")
    shutil.copy2(sample_db, proj / "data/raw/bird_dev/dev_20240627/dev_databases/bdb/bdb.sqlite")
    (proj / "data/raw/spider_data/test.json").write_text(
        json.dumps([{"db_id": "tdb", "question": "Q?", "query": "SELECT 1"}]), encoding="utf-8"
    )
    (proj / "data/raw/bird_dev/dev_20240627/dev.json").write_text(
        json.dumps(
            [
                {
                    "question_id": 7,
                    "db_id": "bdb",
                    "question": "B?",
                    "SQL": "SELECT 1",
                    "evidence": "e",
                }
            ]
        ),
        encoding="utf-8",
    )
    (proj / "data/splits.json").write_text(
        json.dumps({"spider_test": ["spider_test:0"], "bird_dev": ["bird_dev:7"]}), encoding="utf-8"
    )
    (proj / "reports/seal.json").write_text(
        json.dumps(
            {
                "spider_test": {"ids_sha256": ids_sha256(["spider_test:0"])},
                "bird_dev": {"ids_sha256": ids_sha256(["bird_dev:7"])},
            }
        ),
        encoding="utf-8",
    )
    git_bin = shutil.which("git") or "git"
    subprocess.run([git_bin, "init", "-q"], cwd=repo, check=True)  # noqa: S603
    sp = load_sealed("spider_test", purpose="prepare_gold_check", project_root=proj, repo_root=repo)
    bd = load_sealed("bird_dev", purpose="parity_gold", project_root=proj, repo_root=repo)
    assert len(sp) == 1 and sp[0].item_id == "spider_test:0"
    assert len(bd) == 1 and bd[0].evidence == "e"


def test_evaluate_figures_report_and_cli(tmp_path: Path) -> None:
    params = load_params(PROJECT_ROOT / "params.yaml")
    rows = []
    for db_idx in range(4):
        for q in range(5):
            iid = f"spider_test:{db_idx}_{q}"
            db = f"db_{db_idx}"
            rows.append(
                {
                    "s": "spider_test",
                    "id": iid,
                    "db": db,
                    "arm": "F1",
                    "ok": q < 2,
                    "st": "ok",
                    "ec": None if q < 2 else "wrong:joins",
                    "pt": 100,
                    "ot": 30,
                    "tt": 0,
                }
            )
            rows.append(
                {
                    "s": "spider_test",
                    "id": iid,
                    "db": db,
                    "arm": "F2",
                    "ok": q < 3,
                    "st": "ok",
                    "ec": None if q < 3 else "wrong:joins",
                    "pt": 200,
                    "ot": 150,
                    "tt": 0,
                }
            )
            rows.append(
                {
                    "s": "spider_test",
                    "id": iid,
                    "db": db,
                    "arm": "F3",
                    "ok": q < 4,
                    "st": "ok",
                    "ec": None if q < 4 else "wrong:where",
                    "pt": 150,
                    "ot": 600,
                    "tt": 550,
                }
            )
            rows.append(
                {
                    "s": "spider_test",
                    "id": iid,
                    "db": db,
                    "arm": "F4",
                    "ok": q < 4,
                    "st": "ok",
                    "ec": None if q < 4 else "wrong:where",
                    "pt": 200,
                    "ot": 150,
                    "tt": 0,
                }
            )
            rows.append(
                {
                    "s": "spider_test",
                    "id": iid,
                    "db": db,
                    "arm": "P1",
                    "ok": True,
                    "st": "ok",
                    "ec": None,
                    "pt": 100,
                    "ot": 30,
                    "tt": 0,
                }
            )
            rows.append(
                {
                    "s": "bird_dev",
                    "id": f"bird:{db_idx}_{q}",
                    "db": db,
                    "arm": "F2",
                    "ok": q < 2,
                    "st": "ok",
                    "ec": None,
                    "pt": 200,
                    "ot": 150,
                    "tt": 0,
                }
            )
            rows.append(
                {
                    "s": "bird_dev",
                    "id": f"bird:{db_idx}_{q}",
                    "db": db,
                    "arm": "P1",
                    "ok": q < 4,
                    "st": "ok",
                    "ec": None,
                    "pt": 100,
                    "ot": 30,
                    "tt": 0,
                }
            )

    m1 = build_metrics(
        params=params,
        sealed_rows=rows,
        preregistration_sha256="aaa",
        system_lock_sha256="bbb",
        adopted_system="P1",
        parity={"spider_dev": {"n": 20, "agreement": 1.0}},
        forgetting={
            "base": {"mmlu_pro_acc": 0.6, "ifeval_strict_acc": 0.7},
            "Pstar": {"mmlu_pro_acc": 0.6, "ifeval_strict_acc": 0.69},
            "drop_pp": 0.5,
        },
        serve_bench={"P1": {"p50_latency_s": 0.2}, "F4": {"p50_latency_s": 0.6}},
    )
    m2 = build_metrics(
        params=params,
        sealed_rows=rows,
        preregistration_sha256="aaa",
        system_lock_sha256="bbb",
        adopted_system="P1",
        parity={"spider_dev": {"n": 20, "agreement": 1.0}},
        forgetting={
            "base": {"mmlu_pro_acc": 0.6, "ifeval_strict_acc": 0.7},
            "Pstar": {"mmlu_pro_acc": 0.6, "ifeval_strict_acc": 0.69},
            "drop_pp": 0.5,
        },
        serve_bench={"P1": {"p50_latency_s": 0.2}, "F4": {"p50_latency_s": 0.6}},
    )
    assert json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True)
    assert m1["gates"]["H1"]["pass"] is True
    assert m1["gates"]["H2"]["pass"] is True
    assert m1["gates"]["H3"]["pass"] is True
    assert m1["gates"]["H4"]["pass"] is True

    write_metrics_deterministic(m1, tmp_path / "metrics.json")
    figs = build_figures(
        m1, sft_runs={"runs": [{"id": "R1", "checkpoints": [{"step": 100, "dev_ex": 0.75}]}]}
    )
    written = write_figures(figs, tmp_path / "figures")
    assert len(written) == 10
    rep_path = build_report(m1, tmp_path / "report.html")
    assert rep_path.exists()

    runner = CliRunner()
    for cmd in (
        "prepare",
        "rename",
        "preregister",
        "baselines-dev",
        "train-sft",
        "dpo",
        "dev-checks",
        "lock",
        "seal-read",
        "evaluate",
        "figures",
        "report",
    ):
        res = runner.invoke(app, [cmd, "--help"])
        assert res.exit_code == 0, f"--help failed for {cmd}: {res.output}"
