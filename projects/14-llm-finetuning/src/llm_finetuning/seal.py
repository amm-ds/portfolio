"""Sealed-evaluation guard: single loader, git-clean lock checks, and access audit log."""

from __future__ import annotations

import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from llm_finetuning.data import Example, ids_sha256, sha256_file

SealPurpose = Literal["prepare_gold_check", "parity_gold", "rename_build", "seal_read"]
SealedSetName = Literal["spider_test", "bird_dev", "spider_test_renamed"]


class SealError(RuntimeError):
    """Raised when a sealed split is accessed out of protocol."""


def _git_output(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    git_bin = shutil.which("git") or "git"
    return subprocess.run(  # noqa: S603
        [git_bin, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def _assert_tracked_and_clean(path: Path, repo_root: Path) -> None:
    rel = str(path.resolve().relative_to(repo_root.resolve()))
    tracked = _git_output(["ls-files", "--error-unmatch", rel], cwd=repo_root)
    if tracked.returncode != 0:
        raise SealError(f"Required lock file is not git-tracked: {rel}")
    clean = _git_output(["diff", "--quiet", "HEAD", "--", rel], cwd=repo_root)
    if clean.returncode != 0:
        raise SealError(f"Required lock file has uncommitted modifications: {rel}")


def _read_access_log(log_path: Path) -> list[dict[str, Any]]:
    if not log_path.exists():
        return []
    raw = json.loads(log_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise SealError(f"Corrupt sealed_access.json at {log_path}")
    return raw


def append_access_log(
    project_root: Path,
    repo_root: Path,
    *,
    purpose: str,
    set_name: str,
    n: int,
    paths: list[Path],
) -> None:
    log_path = project_root / "reports/sealed_access.json"
    entries = _read_access_log(log_path)
    sha_proc = _git_output(["rev-parse", "--short", "HEAD"], cwd=repo_root)
    git_sha = sha_proc.stdout.strip() if sha_proc.returncode == 0 else "unknown"
    rel_paths = [str(p.resolve().relative_to(repo_root.resolve())) for p in paths]
    entries.append(
        {
            "ts": datetime.now(UTC).isoformat(),
            "purpose": purpose,
            "set": set_name,
            "n": n,
            "git_sha": git_sha,
            "paths": rel_paths,
        }
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def verify_seal_read_preconditions(project_root: Path, repo_root: Path) -> None:
    """Enforce every precondition before ``seal_read`` may touch sealed data."""
    prereg_path = project_root / "reports/preregistration.json"
    lock_path = project_root / "reports/system_lock.json"
    seal_path = project_root / "reports/seal.json"

    for p in (prereg_path, lock_path, seal_path):
        if not p.exists():
            raise SealError(f"Missing required lock artifact: {p.name}")

    _assert_tracked_and_clean(prereg_path, repo_root)
    _assert_tracked_and_clean(lock_path, repo_root)

    prereg = json.loads(prereg_path.read_text(encoding="utf-8"))
    lock = json.loads(lock_path.read_text(encoding="utf-8"))

    if lock.get("preregistration_sha256") != sha256_file(prereg_path):
        raise SealError(
            "system_lock.json preregistration_sha256 does not match preregistration.json"
        )
    if prereg.get("seal_sha256") != sha256_file(seal_path):
        raise SealError("preregistration.json seal_sha256 does not match seal.json")

    for rel_adapter, expected_hash in dict(lock.get("adapter_hashes") or {}).items():
        adapter_file = project_root / rel_adapter
        if not adapter_file.exists():
            raise SealError(f"Locked adapter file missing: {rel_adapter}")
        if sha256_file(adapter_file) != expected_hash:
            raise SealError(f"Adapter hash mismatch for {rel_adapter}")

    entries = _read_access_log(project_root / "reports/sealed_access.json")
    completed = [e for e in entries if e.get("purpose") == "seal_read_complete"]
    if completed:
        raise SealError("Refusing second seal_read after seal_read_complete")


def load_sealed(
    set_name: SealedSetName,
    *,
    purpose: SealPurpose,
    project_root: Path,
    repo_root: Path,
) -> list[Example]:
    """The single audited loader for sealed questions and gold SQL."""
    if purpose == "seal_read":
        verify_seal_read_preconditions(project_root, repo_root)

    seal_path = project_root / "reports/seal.json"
    if not seal_path.exists():
        raise SealError(f"Missing {seal_path}")
    seal = json.loads(seal_path.read_text(encoding="utf-8"))
    if set_name not in seal:
        raise SealError(f"Unknown sealed set in seal.json: {set_name}")

    splits = json.loads((project_root / "data/splits.json").read_text(encoding="utf-8"))
    base_split = "spider_test" if set_name == "spider_test_renamed" else set_name
    allowed = set(splits[base_split])

    examples: list[Example] = []
    loaded_paths: list[Path] = [seal_path]

    if set_name in {"spider_test", "spider_test_renamed"}:
        src_json = project_root / "data/raw/spider_data/test.json"
        loaded_paths.append(src_json)
        raw = json.loads(src_json.read_text(encoding="utf-8"))
        db_root = (
            project_root / "data/renamed/spider_test"
            if set_name == "spider_test_renamed"
            else project_root / "data/raw/spider_data/test_database"
        )
        for idx, row in enumerate(raw):
            item_id = f"spider_test:{idx}"
            if item_id not in allowed:
                continue
            db_id = str(row["db_id"])
            examples.append(
                Example(
                    item_id=item_id,
                    db_id=db_id,
                    question=str(row["question"]),
                    gold_sql=str(row["query"]),
                    db_path=db_root / db_id / f"{db_id}.sqlite",
                    evidence=None,
                )
            )
    else:
        bird_jsons = sorted((project_root / "data/raw/bird_dev").rglob("dev.json"))
        if not bird_jsons:
            raise SealError("BIRD dev.json not found under data/raw/bird_dev")
        src_json = bird_jsons[0]
        loaded_paths.append(src_json)
        raw = json.loads(src_json.read_text(encoding="utf-8"))
        db_root = src_json.parent / "dev_databases"
        for idx, row in enumerate(raw):
            item_id = f"bird_dev:{row.get('question_id', idx)}"
            if item_id not in allowed:
                continue
            db_id = str(row["db_id"])
            examples.append(
                Example(
                    item_id=item_id,
                    db_id=db_id,
                    question=str(row["question"]),
                    gold_sql=str(row["SQL"]),
                    db_path=db_root / db_id / f"{db_id}.sqlite",
                    evidence=str(row["evidence"]) if row.get("evidence") else None,
                )
            )

    actual_ids_sha = ids_sha256([e.item_id for e in examples])
    if actual_ids_sha != seal[set_name]["ids_sha256"]:
        expected = seal[set_name]["ids_sha256"]
        raise SealError(
            f"ids_sha256 mismatch for {set_name}: expected {expected}, got {actual_ids_sha}"
        )

    append_access_log(
        project_root,
        repo_root,
        purpose=purpose,
        set_name=set_name,
        n=len(examples),
        paths=loaded_paths,
    )
    return examples
