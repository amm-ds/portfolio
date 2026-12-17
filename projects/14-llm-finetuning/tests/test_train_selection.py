"""Offline tests for WP-4 addendum G1-G7: DONE.json guard, 0.5-epoch eval, DPO cut 3, dev-checks."""

from __future__ import annotations

import json
import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
import yaml  # type: ignore[import-untyped]
from llm_finetuning.config import load_params
from llm_finetuning.data import Example, sha256_file
from llm_finetuning.forgetting import ForgettingItem
from llm_finetuning.runners import run_dev_checks, run_dpo_stage, run_train_sft
from llm_finetuning.runtime import Completion, Generator

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _setup_fake_project(
    tmp_path: Path, sample_db: Path, *, n_dev: int = 10, n_train: int = 10
) -> Path:
    """Create a minimal project tree with Spider train & dev JSONs and SQLite DBs."""
    proj = tmp_path / "proj"
    db_dir = proj / "data/raw/spider_data/database/school"
    db_dir.mkdir(parents=True)
    shutil.copy2(sample_db, db_dir / "school.sqlite")

    train_rows = [
        {
            "db_id": "school",
            "question": f"Train Q{i}: count students?",
            "query": "SELECT COUNT(*) FROM student",
        }
        for i in range(n_train)
    ]
    dev_rows = [
        {
            "db_id": "school",
            "question": f"Dev Q{i}: count students?",
            "query": "SELECT COUNT(*) FROM student",
        }
        for i in range(n_dev)
    ]
    (proj / "data/raw/spider_data/train_spider.json").write_text(
        json.dumps(train_rows), encoding="utf-8"
    )
    (proj / "data/raw/spider_data/train_others.json").write_text("[]", encoding="utf-8")
    (proj / "data/raw/spider_data/dev.json").write_text(json.dumps(dev_rows), encoding="utf-8")
    (proj / "data/splits.json").write_text(
        json.dumps(
            {
                "spider_train": [f"spider_train:{i}" for i in range(n_train)],
                "spider_dev": [f"spider_dev:{i}" for i in range(n_dev)],
            }
        ),
        encoding="utf-8",
    )
    (proj / "reports/dev").mkdir(parents=True)
    return proj


class _ScriptedExGenerator:
    """Generator returning exact SQL accuracy fraction on Spider dev by adapter tag."""

    def __init__(
        self, n_correct: int, total: int, *, n_samples_texts: list[str] | None = None
    ) -> None:
        self._n_correct = n_correct
        self._total = total
        self._n_samples_texts = n_samples_texts
        self._idx = 0

    def generate(
        self,
        prompts: Sequence[str],
        *,
        n: int = 1,
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: int = 42,
        enable_thinking: bool = False,
    ) -> list[list[Completion]]:
        _ = temperature, max_tokens, seed, enable_thinking
        out: list[list[Completion]] = []
        for _ in prompts:
            if self._n_samples_texts is not None:
                texts = self._n_samples_texts[:n]
            else:
                sql = (
                    "SELECT COUNT(*) FROM student"
                    if self._idx < self._n_correct
                    else "SELECT 999999"
                )
                texts = [sql] * n
                self._idx += 1
            out.append(
                [
                    Completion(
                        text=t,
                        prompt_tokens=20,
                        output_tokens=10,
                        thinking_tokens=0,
                        latency_s=0.01,
                        model_id_served="fake-4b",
                    )
                    for t in texts
                ]
            )
        return out


def _fake_ds_builder(
    train_ex: Sequence[Example],
    dev_ex: Sequence[Example],
    model_id: str,
    revision: str,
    out_dir: Path,
    curated: bool,
) -> int:
    _ = dev_ex, model_id, revision, curated
    out_dir.mkdir(parents=True, exist_ok=True)
    return len(train_ex)


def test_g1_partial_adapter_without_done_retrains_from_scratch(
    sample_db: Path, tmp_path: Path
) -> None:
    """Test 1: DONE.json absent + partial adapters.safetensors -> dir deleted & retrained."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=10, n_train=8)
    params = load_params(PROJECT_ROOT / "params.yaml")

    # Seed stale partial adapter dir for R1 with NO DONE.json and a sentinel stale file
    r1_dir = proj / "reports/adapters/sft/R1"
    r1_dir.mkdir(parents=True)
    (r1_dir / "adapters.safetensors").write_bytes(b"corrupt-partial-weights")
    (r1_dir / "stale_marker.txt").write_text("must be deleted", encoding="utf-8")

    trained_runs: list[str] = []

    def fake_trainer(
        cfg: dict[str, Any], cfg_path: Path, adapter_dir: Path, log_path: Path
    ) -> tuple[float, float, list[dict[str, float | int]], list[dict[str, float | int]]]:
        _ = cfg_path
        run_id = adapter_dir.name
        trained_runs.append(run_id)
        # G1: stale_marker.txt must have been wiped before training started
        assert not (adapter_dir / "stale_marker.txt").exists()
        step = int(cfg["iters"])
        (adapter_dir / f"{step:07d}_adapters.safetensors").write_bytes(f"clean-{run_id}".encode())
        (adapter_dir / "adapters.safetensors").write_bytes(f"clean-{run_id}".encode())
        (adapter_dir / "adapter_config.json").write_text(
            json.dumps({"rank": cfg["lora_parameters"]["rank"]}), encoding="utf-8"
        )
        log_path.write_text("Iter 1: Train loss 0.5\n", encoding="utf-8")
        return 12.0, 8.5, [{"step": 1, "loss": 0.5}], []

    def fake_gen_factory(mid: str, rev: str | None, adapter_path: str | None) -> Generator:
        _ = mid, rev, adapter_path
        return _ScriptedExGenerator(8, 10)

    out = run_train_sft(
        params,
        proj,
        trainer_fn=fake_trainer,
        generator_factory=fake_gen_factory,
        build_dataset_fn=_fake_ds_builder,
    )
    assert trained_runs == ["R1", "R2", "R3", "R4"]
    assert (r1_dir / "DONE.json").exists()
    assert out["R5"]["run"] is False


def test_g1_done_json_present_skips_run_and_reuses_numbers(sample_db: Path, tmp_path: Path) -> None:
    """Test 2: DONE.json present -> run is skipped and its recorded numbers are reused."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=10, n_train=8)
    params = load_params(PROJECT_ROOT / "params.yaml")

    for rid, ex_val in (("R1", 0.80), ("R2", 0.70), ("R3", 0.82), ("R4", 0.75)):
        rdir = proj / "reports/adapters/sft" / rid
        rdir.mkdir(parents=True)
        (rdir / "0000004_adapters.safetensors").write_bytes(f"weights-{rid}".encode())
        (rdir / "adapters.safetensors").write_bytes(f"weights-{rid}".encode())
        (rdir / "adapter_config.json").write_text('{"rank": 16}', encoding="utf-8")
        (rdir / "DONE.json").write_text(
            json.dumps(
                {
                    "run_id": rid,
                    "iters": 4,
                    "wall_s": 99.5,
                    "peak_mem_gb": 11.2,
                    "config_sha256": "abc",
                    "train_loss_curve": [{"step": 2, "loss": 0.4}],
                    "val_loss_curve": [{"step": 4, "loss": 0.3}],
                    "checkpoints": [
                        {
                            "step": 4,
                            "epoch": 2.0,
                            "dev_ex": ex_val,
                            "file": "0000004_adapters.safetensors",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

    def fail_trainer(*_args: object) -> Any:
        raise AssertionError("Trainer must not be called when DONE.json is present")

    def fail_gen(*_args: object) -> Any:
        raise AssertionError(
            "Generator must not be called when checkpoints are cached in DONE.json"
        )

    out = run_train_sft(
        params,
        proj,
        trainer_fn=fail_trainer,
        generator_factory=fail_gen,
        build_dataset_fn=_fake_ds_builder,
    )
    assert out["selected"]["run"] == "R3"
    assert out["selected"]["dev_ex"] == 0.82
    assert out["runs"][0]["wall_s"] == 99.5


def test_g2_g3_four_checkpoints_tie_break_and_selected_copy_sha(
    sample_db: Path, tmp_path: Path
) -> None:
    """Test 3: 4 checkpoints [.70, .74, .74, .73] -> picks 2nd and copies to selected/."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=100, n_train=8)
    params = load_params(PROJECT_ROOT / "params.yaml")
    # Keep only R1 to isolate 4-checkpoint selection cleanly
    params.lora.runs = [params.lora.runs[0]]

    # 4 checkpoints with exact payloads; step 2 and step 3 tie at 0.74
    ckpt_steps = [1, 2, 3, 4]
    ckpt_hits = {1: 70, 2: 74, 3: 74, 4: 73}

    def fake_trainer(
        cfg: dict[str, Any], cfg_path: Path, adapter_dir: Path, log_path: Path
    ) -> tuple[float, float, list[dict[str, float | int]], list[dict[str, float | int]]]:
        _ = cfg, cfg_path
        for s in ckpt_steps:
            (adapter_dir / f"{s:07d}_adapters.safetensors").write_bytes(f"ckpt-step-{s}".encode())
        (adapter_dir / "adapters.safetensors").write_bytes(b"ckpt-step-4")
        (adapter_dir / "adapter_config.json").write_text('{"rank": 16}', encoding="utf-8")
        log_path.write_text("", encoding="utf-8")
        return 10.0, 9.0, [], []

    def fake_gen_factory(mid: str, rev: str | None, adapter_path: str | None) -> Generator:
        _ = mid, rev
        assert adapter_path is not None
        payload = (Path(adapter_path) / "adapters.safetensors").read_bytes().decode()
        step = int(payload.rsplit("-", 1)[1])
        return _ScriptedExGenerator(ckpt_hits[step], 100)

    out = run_train_sft(
        params,
        proj,
        trainer_fn=fake_trainer,
        generator_factory=fake_gen_factory,
        build_dataset_fn=_fake_ds_builder,
    )
    sel = out["selected"]
    assert sel["run"] == "R1"
    assert sel["checkpoint_step"] == 2
    assert sel["dev_ex"] == 0.74
    assert sel["adapter_path"] == "reports/adapters/sft/selected"

    copied_weights = proj / sel["adapter_path"] / "adapters.safetensors"
    assert copied_weights.exists()
    assert copied_weights.read_bytes() == b"ckpt-step-2"
    assert sha256_file(copied_weights) == sel["adapter_sha256"]
    assert (proj / sel["adapter_path"] / "adapter_config.json").exists()
    assert [c["dev_ex"] for c in out["runs"][0]["checkpoints"]] == [0.7, 0.74, 0.74, 0.73]


def test_r3_and_r4_lr_and_rank_selection_with_tie_break(sample_db: Path, tmp_path: Path) -> None:
    """Test 4: R3 picks best of R1/R2 lr; R4 picks best rank & lr with lora.selection tie-break."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=10, n_train=8)
    params = load_params(PROJECT_ROOT / "params.yaml")

    # R1 (rank 16, lr 1e-4) hits 0.80 at step 2; R2 (rank 16, lr 2e-4) hits 0.80 at step 1
    # -> R2 wins earlier step. R3 (rank 32, lr 2e-4) ties R2 on ex & step -> R2 wins smaller rank.
    # Therefore R4 must inherit rank=16, lr=2e-4.
    seen_configs: dict[str, tuple[int, float]] = {}

    def fake_trainer(
        cfg: dict[str, Any], cfg_path: Path, adapter_dir: Path, log_path: Path
    ) -> tuple[float, float, list[dict[str, float | int]], list[dict[str, float | int]]]:
        _ = cfg_path
        rid = adapter_dir.name
        seen_configs[rid] = (int(cfg["lora_parameters"]["rank"]), float(cfg["learning_rate"]))
        for s in (1, 2):
            (adapter_dir / f"{s:07d}_adapters.safetensors").write_bytes(f"{rid}:{s}".encode())
        (adapter_dir / "adapters.safetensors").write_bytes(f"{rid}:2".encode())
        log_path.write_text("", encoding="utf-8")
        return 5.0, 8.0, [], []

    hits_map = {
        "R1:1": 6,
        "R1:2": 8,
        "R2:1": 8,
        "R2:2": 7,
        "R3:1": 8,
        "R3:2": 7,
        "R4:1": 9,
        "R4:2": 8,
    }

    def fake_gen_factory(mid: str, rev: str | None, adapter_path: str | None) -> Generator:
        _ = mid, rev
        assert adapter_path is not None
        tag = (Path(adapter_path) / "adapters.safetensors").read_bytes().decode()
        return _ScriptedExGenerator(hits_map[tag], 10)

    out = run_train_sft(
        params,
        proj,
        trainer_fn=fake_trainer,
        generator_factory=fake_gen_factory,
        build_dataset_fn=_fake_ds_builder,
    )
    assert seen_configs["R3"] == (32, 2.0e-4)
    assert seen_configs["R4"] == (16, 2.0e-4)
    assert out["selected"]["run"] == "R4"
    assert out["selected"]["checkpoint_step"] == 1


@pytest.mark.parametrize(("probe_elapsed_s", "expect_cut"), [(25000.0, True), (10.0, False)])
def test_g6_dpo_cut3_threshold_behavior(
    sample_db: Path, tmp_path: Path, probe_elapsed_s: float, expect_cut: bool
) -> None:
    """Test 5: DPO projected > 10h records cut 3 in dpo.json; <= 10h uses all questions & no cut."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=4, n_train=100)
    params = load_params(PROJECT_ROOT / "params.yaml")
    # Make probe_elapsed_s clearly above 10h when expect_cut=True: 25000s / 64 * 100 / 3600 = 10.85h
    elapsed = 25000.0 if expect_cut else probe_elapsed_s

    sel_dir = proj / "reports/adapters/sft/selected"
    sel_dir.mkdir(parents=True)
    (sel_dir / "adapters.safetensors").write_bytes(b"sft-weights")
    (proj / "reports/dev/sft_runs.json").write_text(
        json.dumps(
            {
                "selected": {
                    "run": "R1",
                    "checkpoint_step": 100,
                    "dev_ex": 0.50,
                    "adapter_path": "reports/adapters/sft/selected",
                    "adapter_sha256": sha256_file(sel_dir / "adapters.safetensors"),
                }
            }
        ),
        encoding="utf-8",
    )

    ticks = iter([0.0, elapsed])

    def fake_clock() -> float:
        return next(ticks, elapsed)

    def fake_gen_factory(mid: str, rev: str | None, adapter_path: str | None) -> Generator:
        _ = mid, rev
        if adapter_path and adapter_path.endswith("dpo"):
            return _ScriptedExGenerator(4, 4)
        return _ScriptedExGenerator(
            0,
            1,
            n_samples_texts=[
                "SELECT COUNT(*) FROM student",
                "SELECT 999",
                "SELECT 888",
                "SELECT 777",
                "SELECT 666",
                "SELECT 555",
                "SELECT 444",
                "SELECT 333",
            ],
        )

    def fake_dpo_trainer(cfg_path: Path, log_path: Path) -> float:
        cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
        assert cfg["fuse"] is False
        dpo_dir = Path(cfg["adapter_path"])
        (dpo_dir / "adapters.safetensors").write_bytes(b"dpo-weights")
        log_path.write_text("dpo ok\n", encoding="utf-8")
        return 3.0

    doc = run_dpo_stage(
        params,
        proj,
        generator_factory=fake_gen_factory,
        dpo_trainer_fn=fake_dpo_trainer,
        clock_fn=fake_clock,
    )
    saved = json.loads((proj / "reports/dev/dpo.json").read_text(encoding="utf-8"))
    if expect_cut:
        assert saved["cut"] == 3
        assert saved["n_questions"] < 100
        assert saved["projected_h"] > 10.0
    else:
        assert "cut" not in saved
        assert saved["n_questions_sampled"] == 100
    assert doc["adopted"] is True


def test_g7_dev_checks_writes_forgetting_rename_and_serve_bench(
    sample_db: Path, tmp_path: Path
) -> None:
    """Offline end-to-end check for WP-4 dev-checks outputs."""
    proj = _setup_fake_project(tmp_path, sample_db, n_dev=6, n_train=6)
    params = load_params(PROJECT_ROOT / "params.yaml")
    params.serve_bench.n_items = 4

    sel_dir = proj / "reports/adapters/sft/selected"
    sel_dir.mkdir(parents=True)
    (sel_dir / "adapters.safetensors").write_bytes(b"sft-w")
    (proj / "reports/dev/baselines_dev.json").write_text(
        json.dumps({"f2_selected": "c1", "arms": {"F2": {"ex": 0.5}}}), encoding="utf-8"
    )
    (proj / "reports/dev/sft_runs.json").write_text(
        json.dumps(
            {
                "selected": {
                    "run": "R1",
                    "checkpoint_step": 100,
                    "dev_ex": 0.8,
                    "adapter_path": "reports/adapters/sft/selected",
                }
            }
        ),
        encoding="utf-8",
    )
    (proj / "reports/dev/dpo.json").write_text(
        json.dumps({"adopted": False, "dev_ex_p1": 0.8, "dev_ex_p2": 0.8, "dev_gain_pp": 0.0}),
        encoding="utf-8",
    )

    fgt_items = [
        ForgettingItem("m1", "mmlu_pro", "Q?", "B"),
        ForgettingItem(
            "i1",
            "ifeval",
            "Write json",
            json.dumps([{"instruction_id": "detectable_format:json_format", "kwargs": {}}]),
        ),
    ]

    class _MixedGen:
        def generate(
            self,
            prompts: Sequence[str],
            *,
            n: int = 1,
            temperature: float = 0.0,
            max_tokens: int = 512,
            seed: int = 42,
            enable_thinking: bool = False,
        ) -> list[list[Completion]]:
            _ = temperature, max_tokens, seed, enable_thinking
            res: list[list[Completion]] = []
            for p in prompts:
                if "Write json" in p:
                    txt = '{"ok": true}'
                elif p == "Q?":
                    txt = "Answer: B"
                else:
                    txt = "SELECT COUNT(*) FROM student"
                res.append([Completion(txt, 10, 5, 0, 0.01, "fake")] * n)
            return res

    out = run_dev_checks(
        params,
        proj,
        generator_factory=lambda _m, _r, _a: _MixedGen(),
        forgetting_items=fgt_items,
    )
    assert (proj / "reports/forgetting.json").exists()
    assert (proj / "reports/dev/rename_dev.json").exists()
    assert (proj / "reports/serve_bench.json").exists()
    assert out["forgetting"]["drop_pp"] == 0.0
    assert out["forgetting"]["pass_h4"] is True
    assert "P1" in out["serve_bench"] and "F4" in out["serve_bench"]


def test_dvc_yaml_train_sft_cmd_unchanged() -> None:
    """Test 6: cmd for train_sft in dvc.yaml is unchanged."""
    dvc = yaml.safe_load((PROJECT_ROOT / "dvc.yaml").read_text(encoding="utf-8"))
    assert dvc["stages"]["train_sft"]["cmd"] == "uv run python -m llm_finetuning.cli train-sft"


def test_cut4_and_mlx_lm_032_ansi_log_parser(tmp_path: Path) -> None:
    """Cut 4 caps SFT to 1 epoch & max_seq_length=1536; ANSI table logs parse loss curves."""
    from llm_finetuning.runners import _parse_train_log
    from llm_finetuning.train_lora import emit_lora_config

    params = load_params(PROJECT_ROOT / "params.yaml")
    params.compute_cuts = []
    cfg_full = emit_lora_config(
        params, run_id="R1", rank=16, lr=1e-4, data_dir=tmp_path, adapter_dir=tmp_path, n_train=100
    )
    assert cfg_full["iters"] == 50 and cfg_full["max_seq_length"] == 2048

    params.compute_cuts = ["4"]
    cfg_cut4 = emit_lora_config(
        params, run_id="R2", rank=16, lr=2e-4, data_dir=tmp_path, adapter_dir=tmp_path, n_train=100
    )
    assert cfg_cut4["iters"] == 25 and cfg_cut4["max_seq_length"] == 1536

    log_p = tmp_path / "train.log"
    log_p.write_text(
        "\x1b[38;5;244m     1\x1b[0m    \x1b[1;35mval\x1b[0m \x1b[1m4.467\x1b[0m    "
        "\x1b[38;5;244m30.92s\x1b[0m\n"
        "  \x1b[38;5;244m  25\x1b[0m    \x1b[1;32m0.730 ▼\x1b[0m    \x1b[1m   19\x1b[0m    "
        "\x1b[38;5;244m  5.2k\x1b[0m\n"
        "  \x1b[38;5;244m4247\x1b[0m    \x1b[1;35mval\x1b[0m \x1b[1m0.154\x1b[0m    "
        "\x1b[38;5;244m38.97s\x1b[0m\n"
        "  \x1b[38;5;244m4247\x1b[0m    \x1b[1;33m0.065 ▲\x1b[0m    \x1b[1m   14\x1b[0m    "
        "\x1b[38;5;244m744.7k\x1b[0m\n",
        encoding="utf-8",
    )
    tr, va, _ = _parse_train_log(log_p)
    assert tr == [{"step": 25, "loss": 0.73}, {"step": 4247, "loss": 0.065}]
    assert va == [{"step": 1, "loss": 4.467}, {"step": 4247, "loss": 0.154}]
