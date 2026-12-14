"""Offline tests for data disjointness, sealed refusal, and schema renaming."""

from __future__ import annotations

from pathlib import Path

import pytest
from llm_finetuning.data import check_db_disjointness, ids_sha256, load_split
from llm_finetuning.rename import rename_db, rewrite_sql, verify_rename_roundtrip


def test_db_disjointness_and_drop_train() -> None:
    tr = [{"db_id": "a"}, {"db_id": "b"}, {"db_id": "overlap"}]
    dev = [{"db_id": "overlap"}]
    test = [{"db_id": "t1"}]
    bird = [{"db_id": "b1"}]

    with pytest.raises(ValueError, match="Train DBs overlap"):
        check_db_disjointness(tr, dev, test, bird, drop_train_on_overlap=False)

    kept, dropped = check_db_disjointness(tr, dev, test, bird, drop_train_on_overlap=True)
    assert len(kept) == 2
    assert dropped == ["spider_train:2"]

    with pytest.raises(ValueError, match="dev and test share"):
        check_db_disjointness([], [{"db_id": "x"}], [{"db_id": "x"}], [])


def test_load_split_refuses_sealed(tmp_path: Path) -> None:
    for sealed in ("spider_test", "bird_dev", "spider_test_renamed"):
        with pytest.raises(PermissionError, match="Refusing to load sealed split"):
            load_split(sealed, tmp_path)
    assert ids_sha256(["b", "a"]) == ids_sha256(["a", "b"])


def test_rename_db_and_roundtrip(sample_db: Path, tmp_path: Path) -> None:
    dst1 = tmp_path / "r1/school.sqlite"
    dst2 = tmp_path / "r2/school.sqlite"
    rmap1 = rename_db(sample_db, dst1, seed=42)
    rmap2 = rename_db(sample_db, dst2, seed=42)
    assert rmap1 == rmap2
    assert rmap1.tables["student"] == "tbl_student"
    assert rmap1.columns["city"] == "city_col"

    gold = (
        "SELECT s.name, e.course FROM student s "
        "JOIN enrollment e ON s.id = e.student_id WHERE s.city = 'Madrid'"
    )
    ok, rewritten = verify_rename_roundtrip(sample_db, dst1, gold, rmap1)
    assert ok and rewritten is not None
    assert "tbl_student" in rewritten and "city_col" in rewritten
    assert rewrite_sql("SELECT COUNT(*) FROM student", rmap1).lower().endswith("tbl_student")


def test_prepare_load_split_and_preregister_roundtrip(sample_db: Path, tmp_path: Path) -> None:
    import json
    import shutil
    import zipfile

    from llm_finetuning.cli import app
    from llm_finetuning.config import load_params
    from llm_finetuning.data import prepare, sha256_file
    from typer.testing import CliRunner

    proj = tmp_path / "proj"
    (proj / "data/archives").mkdir(parents=True)
    shutil.copy2(Path(__file__).resolve().parents[1] / "params.yaml", proj / "params.yaml")

    # Build tiny synthetic spider_data.zip & bird_dev.zip
    sp_zip = proj / "data/archives/spider_data.zip"
    with zipfile.ZipFile(sp_zip, "w") as zf:
        zf.writestr(
            "spider_data/train_spider.json",
            json.dumps(
                [{"db_id": "tr_db", "question": "Q1", "query": "SELECT COUNT(*) FROM student"}]
            ),
        )
        zf.writestr("spider_data/train_others.json", json.dumps([]))
        zf.writestr(
            "spider_data/dev.json",
            json.dumps(
                [{"db_id": "dev_db", "question": "Q2", "query": "SELECT COUNT(*) FROM student"}]
            ),
        )
        zf.writestr(
            "spider_data/test.json",
            json.dumps(
                [{"db_id": "test_db", "question": "Q3", "query": "SELECT COUNT(*) FROM student"}]
            ),
        )
        zf.write(sample_db, "spider_data/database/tr_db/tr_db.sqlite")
        zf.write(sample_db, "spider_data/database/dev_db/dev_db.sqlite")
        zf.write(sample_db, "spider_data/test_database/test_db/test_db.sqlite")

    bd_zip = proj / "data/archives/bird_dev.zip"
    with zipfile.ZipFile(bd_zip, "w") as zf:
        zf.writestr(
            "dev_20240627/dev.json",
            json.dumps(
                [
                    {
                        "question_id": 0,
                        "db_id": "bird_db",
                        "question": "Q4",
                        "SQL": "SELECT COUNT(*) FROM student",
                        "evidence": "hint",
                    }
                ]
            ),
        )
        zf.write(sample_db, "dev_20240627/dev_databases/bird_db/bird_db.sqlite")

    params = load_params(proj / "params.yaml")
    params.data.spider.sha256 = sha256_file(sp_zip)
    params.data.bird_dev.sha256 = sha256_file(bd_zip)

    rep = prepare(params, proj)
    assert rep.counts == {"spider_train": 1, "spider_dev": 1, "spider_test": 1, "bird_dev": 1}
    assert len(load_split("spider_train", proj)) == 1
    assert len(load_split("spider_dev", proj)) == 1

    runner = CliRunner()
    res1 = runner.invoke(app, ["preregister", "--root", str(proj)])
    assert res1.exit_code == 0, res1.output
    # Refuses to overwrite existing preregistration.json
    res2 = runner.invoke(app, ["preregister", "--root", str(proj)])
    assert res2.exit_code == 1
    res_lock = runner.invoke(app, ["lock", "--root", str(proj)])
    assert res_lock.exit_code == 0, res_lock.output
    res_lock2 = runner.invoke(app, ["lock", "--root", str(proj)])
    assert res_lock2.exit_code == 1
