"""Offline tests for seal.py preconditions, second-read refusal, and audited sealed loading."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from llm_finetuning.data import ids_sha256, sha256_file
from llm_finetuning.seal import (
    SealError,
    append_access_log,
    load_sealed,
    verify_seal_read_preconditions,
)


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

    with pytest.raises(SealError, match="not git-tracked"):
        verify_seal_read_preconditions(proj, repo)

    subprocess.run([git_bin, "add", "."], cwd=repo, check=True)  # noqa: S603
    subprocess.run([git_bin, "commit", "-qm", "lock"], cwd=repo, check=True)  # noqa: S603
    verify_seal_read_preconditions(proj, repo)

    append_access_log(
        proj, repo, purpose="seal_read_complete", set_name="spider_test", n=1, paths=[seal_p]
    )
    with pytest.raises(SealError, match="Refusing second seal_read"):
        verify_seal_read_preconditions(proj, repo)


def test_load_sealed_spider_and_bird(sample_db: Path, tmp_path: Path) -> None:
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
