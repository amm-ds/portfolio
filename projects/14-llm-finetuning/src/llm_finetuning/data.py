"""Dataset archive verification, split assembly, DB-disjointness, and non-sealed loaders."""

from __future__ import annotations

import hashlib
import json
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from llm_finetuning.config import Params
from llm_finetuning.sql_eval import TextMode, execute

SEALED_SPLITS = frozenset({"spider_test", "bird_dev", "spider_test_renamed"})


@dataclass(frozen=True)
class Example:
    item_id: str
    db_id: str
    question: str
    gold_sql: str
    db_path: Path
    evidence: str | None = None


@dataclass(frozen=True)
class PrepareReport:
    splits_path: Path
    manifest_path: Path
    seal_path: Path
    counts: dict[str, int]
    dropped_overlap_train_ids: list[str]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ids_sha256(ids: Sequence[str]) -> str:
    payload = "\n".join(sorted(ids)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def check_db_disjointness(
    train_rows: list[dict[str, Any]],
    dev_rows: list[dict[str, Any]],
    test_rows: list[dict[str, Any]],
    bird_rows: list[dict[str, Any]],
    *,
    drop_train_on_overlap: bool = True,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Enforce DB disjointness across Spider train/dev/test and BIRD dev."""
    dev_dbs = {str(r["db_id"]) for r in dev_rows}
    test_dbs = {str(r["db_id"]) for r in test_rows}
    bird_dbs = {str(r["db_id"]) for r in bird_rows}

    if dev_dbs & test_dbs:
        raise ValueError(f"Spider dev and test share DBs: {sorted(dev_dbs & test_dbs)}")
    if (dev_dbs | test_dbs) & bird_dbs:
        raise ValueError(f"Spider and BIRD share DBs: {sorted((dev_dbs | test_dbs) & bird_dbs)}")

    overlap_train_dbs = ({str(r["db_id"]) for r in train_rows}) & (dev_dbs | test_dbs | bird_dbs)
    if not overlap_train_dbs:
        return train_rows, []
    if not drop_train_on_overlap:
        raise ValueError(f"Train DBs overlap eval DBs: {sorted(overlap_train_dbs)}")

    kept: list[dict[str, Any]] = []
    dropped_ids: list[str] = []
    for idx, row in enumerate(train_rows):
        if str(row["db_id"]) in overlap_train_dbs:
            dropped_ids.append(f"spider_train:{idx}")
        else:
            kept.append(row)
    return kept, dropped_ids


def _extract_archive(archive: Path, dest: Path, expected_sha256: str | None) -> str:
    actual = sha256_file(archive)
    if expected_sha256 is not None and actual != expected_sha256:
        raise ValueError(
            f"SHA-256 mismatch for {archive}: expected {expected_sha256}, got {actual}"
        )
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(dest)
    return actual


def _check_gold_exclusions(
    rows: list[dict[str, Any]],
    *,
    id_prefix: str,
    db_root: Path,
    sql_key: str,
    text_mode: TextMode,
    timeout_s: float,
    max_rows: int,
    progress_handler_ops: int,
) -> tuple[list[str], dict[str, list[str]]]:
    valid_ids: list[str] = []
    exclusions: dict[str, list[str]] = {}
    for idx, row in enumerate(rows):
        item_id = (
            f"{id_prefix}:{row['question_id']}"
            if id_prefix == "bird_dev" and "question_id" in row
            else f"{id_prefix}:{idx}"
        )
        db_id = str(row["db_id"])
        db_path = db_root / db_id / f"{db_id}.sqlite"
        res = execute(
            db_path,
            str(row[sql_key]),
            timeout_s=timeout_s,
            max_rows=max_rows,
            progress_handler_ops=progress_handler_ops,
            text_mode=text_mode,
        )
        if res.status == "ok":
            valid_ids.append(item_id)
        else:
            exclusions.setdefault(f"gold_{res.status}", []).append(item_id)
    return valid_ids, exclusions


def prepare(params: Params, root: Path) -> PrepareReport:
    """Verify archives, extract raw data, check disjointness & gold, and write manifests."""
    raw_dir = root / "data/raw"
    spider_zip = root / params.data.spider.archive
    bird_zip = root / params.data.bird_dev.archive

    spider_sha = _extract_archive(spider_zip, raw_dir, params.data.spider.sha256)
    bird_dir = raw_dir / "bird_dev"
    bird_sha = _extract_archive(bird_zip, bird_dir, params.data.bird_dev.sha256)

    # Extract nested BIRD dev_databases.zip and remove it to save disk
    for inner_zip in list(bird_dir.rglob("dev_databases.zip")):
        with zipfile.ZipFile(inner_zip) as zf:
            zf.extractall(inner_zip.parent)
        inner_zip.unlink()

    spider_dir = raw_dir / "spider_data"
    tr_spider = json.loads((spider_dir / "train_spider.json").read_text(encoding="utf-8"))
    tr_others = json.loads((spider_dir / "train_others.json").read_text(encoding="utf-8"))
    train_raw = list(tr_spider) + list(tr_others)
    dev_raw = list(json.loads((spider_dir / "dev.json").read_text(encoding="utf-8")))
    test_raw = list(json.loads((spider_dir / "test.json").read_text(encoding="utf-8")))

    bird_jsons = sorted(bird_dir.rglob("dev.json"))
    if not bird_jsons:
        raise FileNotFoundError(f"BIRD dev.json not found under {bird_dir}")
    bird_json_path = bird_jsons[0]
    bird_raw = list(json.loads(bird_json_path.read_text(encoding="utf-8")))
    bird_db_root = bird_json_path.parent / "dev_databases"

    train_kept, dropped_overlap = check_db_disjointness(
        train_raw,
        dev_raw,
        test_raw,
        bird_raw,
        drop_train_on_overlap=params.data.drop_train_rows_on_db_overlap,
    )

    tr_ids, tr_excl = _check_gold_exclusions(
        train_kept,
        id_prefix="spider_train",
        db_root=spider_dir / "database",
        sql_key="query",
        text_mode="spider",
        timeout_s=params.sql_eval.timeout_s,
        max_rows=params.sql_eval.max_result_rows,
        progress_handler_ops=params.sql_eval.progress_handler_ops,
    )
    dev_ids, dev_excl = _check_gold_exclusions(
        dev_raw,
        id_prefix="spider_dev",
        db_root=spider_dir / "database",
        sql_key="query",
        text_mode="spider",
        timeout_s=params.sql_eval.timeout_s,
        max_rows=params.sql_eval.max_result_rows,
        progress_handler_ops=params.sql_eval.progress_handler_ops,
    )
    test_ids, test_excl = _check_gold_exclusions(
        test_raw,
        id_prefix="spider_test",
        db_root=spider_dir / "test_database",
        sql_key="query",
        text_mode="spider",
        timeout_s=params.sql_eval.timeout_s,
        max_rows=params.sql_eval.max_result_rows,
        progress_handler_ops=params.sql_eval.progress_handler_ops,
    )
    bird_ids, bird_excl = _check_gold_exclusions(
        bird_raw,
        id_prefix="bird_dev",
        db_root=bird_db_root,
        sql_key="SQL",
        text_mode="bird",
        timeout_s=params.sql_eval.timeout_s,
        max_rows=params.sql_eval.max_result_rows,
        progress_handler_ops=params.sql_eval.progress_handler_ops,
    )

    splits = {
        "spider_train": tr_ids,
        "spider_dev": dev_ids,
        "spider_test": test_ids,
        "bird_dev": bird_ids,
    }
    splits_path = root / "data/splits.json"
    splits_path.parent.mkdir(parents=True, exist_ok=True)
    splits_path.write_text(json.dumps(splits, indent=2) + "\n", encoding="utf-8")

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "archives": {
            "spider": {"sha256": spider_sha, "bytes": spider_zip.stat().st_size},
            "bird_dev": {"sha256": bird_sha, "bytes": bird_zip.stat().st_size},
        },
        "splits": {
            "spider_train": {
                "n": len(tr_ids),
                "n_db": len({str(r["db_id"]) for r in train_kept}),
                "dropped_overlap": dropped_overlap,
                "exclusions": tr_excl,
            },
            "spider_dev": {
                "n": len(dev_ids),
                "n_db": len({str(r["db_id"]) for r in dev_raw}),
                "exclusions": dev_excl,
            },
            "spider_test": {
                "n": len(test_ids),
                "n_db": len({str(r["db_id"]) for r in test_raw}),
                "exclusions": test_excl,
            },
            "bird_dev": {
                "n": len(bird_ids),
                "n_db": len({str(r["db_id"]) for r in bird_raw}),
                "exclusions": bird_excl,
            },
        },
    }
    manifest_path = reports_dir / "data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    seal = {
        "spider_test": {
            "n": len(test_ids),
            "n_db": len({str(r["db_id"]) for r in test_raw}),
            "ids_sha256": ids_sha256(test_ids),
            "source_sha256": spider_sha,
        },
        "bird_dev": {
            "n": len(bird_ids),
            "n_db": len({str(r["db_id"]) for r in bird_raw}),
            "ids_sha256": ids_sha256(bird_ids),
            "source_sha256": bird_sha,
        },
        "spider_test_renamed": {
            "n": len(test_ids),
            "n_db": len({str(r["db_id"]) for r in test_raw}),
            "ids_sha256": ids_sha256(test_ids),
            "source_sha256": spider_sha,
        },
    }
    seal_path = reports_dir / "seal.json"
    seal_path.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")

    return PrepareReport(
        splits_path=splits_path,
        manifest_path=manifest_path,
        seal_path=seal_path,
        counts={k: len(v) for k, v in splits.items()},
        dropped_overlap_train_ids=dropped_overlap,
    )


def load_split(name: str, root: Path) -> list[Example]:
    """Load a non-sealed split (``spider_train`` or ``spider_dev``); refuses sealed sets."""
    if name in SEALED_SPLITS:
        raise PermissionError(
            f"Refusing to load sealed split {name!r} via load_split; use seal.load_sealed()"
        )
    if name not in {"spider_train", "spider_dev"}:
        raise ValueError(f"Unknown split: {name!r}")

    splits = json.loads((root / "data/splits.json").read_text(encoding="utf-8"))
    allowed = set(splits[name])
    spider_dir = root / "data/raw/spider_data"
    if name == "spider_train":
        raw = list(
            json.loads((spider_dir / "train_spider.json").read_text(encoding="utf-8"))
        ) + list(json.loads((spider_dir / "train_others.json").read_text(encoding="utf-8")))
    else:
        raw = list(json.loads((spider_dir / "dev.json").read_text(encoding="utf-8")))

    examples: list[Example] = []
    for idx, row in enumerate(raw):
        item_id = f"{name}:{idx}"
        if item_id not in allowed:
            continue
        db_id = str(row["db_id"])
        examples.append(
            Example(
                item_id=item_id,
                db_id=db_id,
                question=str(row["question"]),
                gold_sql=str(row["query"]),
                db_path=spider_dir / "database" / db_id / f"{db_id}.sqlite",
                evidence=None,
            )
        )
    return examples
