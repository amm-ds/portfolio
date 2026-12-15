"""CLI entrypoint for 14-llm-finetuning (one command per DVC stage + preregister/lock)."""

from __future__ import annotations

import json
import platform
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import typer

from llm_finetuning.config import load_params
from llm_finetuning.data import ids_sha256, sha256_file
from llm_finetuning.data import prepare as run_prepare
from llm_finetuning.evaluate import build_metrics, write_metrics_deterministic
from llm_finetuning.figures import build_figures, write_figures
from llm_finetuning.report import build_report

app = typer.Typer(help="14-llm-finetuning: LoRA fine-tuning for Text-to-SQL.")

_DEFAULT_ROOT = Path(__file__).resolve().parents[2]


@app.command()
def prepare(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Verify archives, extract datasets, check DB disjointness & gold queries, write seal.json."""
    params = load_params(root / "params.yaml")
    rep = run_prepare(params, root)
    typer.echo(f"Prepared splits: {rep.counts} -> {rep.splits_path}")


@app.command()
def rename(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Build deterministic schema-renamed copies of dev and test DBs and verify gold round-trip."""
    from llm_finetuning.data import load_split
    from llm_finetuning.rename import rename_db, verify_rename_roundtrip
    from llm_finetuning.seal import load_sealed

    params = load_params(root / "params.yaml")
    repo_root = root.resolve().parents[1]
    summary: dict[str, dict[str, object]] = {}

    dev_examples = load_split("spider_dev", root)
    test_examples = load_sealed(
        "spider_test", purpose="rename_build", project_root=root, repo_root=repo_root
    )

    for split_name, examples in (("spider_dev", dev_examples), ("spider_test", test_examples)):
        db_maps = {}
        passed = 0
        excluded: list[str] = []
        for ex in examples:
            if ex.db_id not in db_maps:
                dst = root / "data/renamed" / split_name / ex.db_id / f"{ex.db_id}.sqlite"
                db_maps[ex.db_id] = rename_db(ex.db_path, dst, seed=params.seed)
            dst_db = root / "data/renamed" / split_name / ex.db_id / f"{ex.db_id}.sqlite"
            ok, _ = verify_rename_roundtrip(
                ex.db_path,
                dst_db,
                ex.gold_sql,
                db_maps[ex.db_id],
                mode="spider_test_suite",
                timeout_s=params.sql_eval.timeout_s,
            )
            if ok:
                passed += 1
            else:
                excluded.append(ex.item_id)
        summary[split_name] = {
            "total": len(examples),
            "passed": passed,
            "excluded_count": len(excluded),
            "excluded_ids": excluded,
        }

    out_path = root / "reports/rename_roundtrip.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    typer.echo(f"Wrote {out_path}: { {k: (v['passed'], v['total']) for k, v in summary.items()} }")


@app.command()
def preregister(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Write ``reports/preregistration.json``; refuses to overwrite an existing file."""
    out_path = root / "reports/preregistration.json"
    if out_path.exists():
        typer.echo(f"Refusing to overwrite existing {out_path}", err=True)
        raise typer.Exit(code=1)

    params_path = root / "params.yaml"
    seal_path = root / "reports/seal.json"
    splits_path = root / "data/splits.json"
    for req in (params_path, seal_path, splits_path):
        if not req.exists():
            typer.echo(f"Missing prerequisite {req}", err=True)
            raise typer.Exit(code=1)

    params = load_params(params_path)
    payload = {
        "protocol_version": 1,
        "created_at": datetime.now(UTC).isoformat(),
        "params_sha256": sha256_file(params_path),
        "seal_sha256": sha256_file(seal_path),
        "splits_sha256": sha256_file(splits_path),
        "base_model": {
            "selected": params.models.base.selected,
            "hf_id": params.models.base.active().hf_id,
            "revision": params.models.base.active().revision,
        },
        "gates": params.gates.model_dump(),
        "intervals": params.intervals.model_dump(),
        "comparison": params.sql_eval.comparison.model_dump(),
        "compute_cuts": params.compute_cuts,
        "dpo_enabled": params.dpo.enabled,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    typer.echo(f"Wrote {out_path}")


@app.command("baselines-dev")
def baselines_dev(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Run baselines F0-F5 on Spider dev and verify 100% parity gate."""
    from llm_finetuning.runners import run_baselines_dev

    params = load_params(root / "params.yaml")
    res = run_baselines_dev(params, root)
    typer.echo(f"Completed baselines-dev; f2_selected={res['f2_selected']}")


@app.command("train-sft")
def train_sft(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Run LoRA SFT sweeps R1-R5 on Spider train and select best checkpoint on dev."""
    from llm_finetuning.runners import run_train_sft

    params = load_params(root / "params.yaml")
    res = run_train_sft(params, root)
    typer.echo(f"Completed train-sft; selected={res['selected']}")


@app.command()
def dpo(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Run execution-feedback DPO on top of selected SFT adapter and test gate H5 on dev."""
    from llm_finetuning.runners import run_dpo_stage

    params = load_params(root / "params.yaml")
    res = run_dpo_stage(params, root)
    typer.echo(f"Completed dpo; adopted={res['adopted']} gain_pp={res['dev_gain_pp']}")


@app.command("dev-checks")
def dev_checks(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Run forgetting suite, dev rename check, and serve-bench latency measurement."""
    from llm_finetuning.runners import run_dev_checks

    params = load_params(root / "params.yaml")
    res = run_dev_checks(params, root)
    typer.echo(f"Completed dev-checks; forgetting drop_pp={res['forgetting']['drop_pp']}")


def _hash_dir_files(
    root: Path, directory: Path, *, suffixes: set[str] | None = None
) -> dict[str, str]:
    if not directory.is_dir():
        return {}
    out: dict[str, str] = {}
    for f in sorted(directory.rglob("*")):
        if f.is_file() and (suffixes is None or f.suffix in suffixes):
            out[str(f.relative_to(root))] = sha256_file(f)
    return out


def _build_hosted_f5_lock(root: Path) -> dict[str, Any]:
    hosted_path = root / "reports/dev/hosted_projection.json"
    if not hosted_path.exists():
        return {}
    h_doc = json.loads(hosted_path.read_text(encoding="utf-8"))
    n_items = dict(h_doc.get("projected_n_items") or {})
    subset_hashes: dict[str, str] = {}
    splits_path = root / "data/splits.json"
    if splits_path.exists():
        splits = json.loads(splits_path.read_text(encoding="utf-8"))
        for split_key, count in n_items.items():
            if split_key in splits and isinstance(count, int) and count > 0:
                subset_hashes[split_key] = ids_sha256(splits[split_key][:count])
    return {
        "n_items": n_items,
        "subset_ids_sha256": subset_hashes,
        "smoke_usd_cloud_equivalent": h_doc.get("smoke_usd_cloud_equivalent", 0.0),
    }


@app.command()
def lock(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Write ``reports/system_lock.json``; refuses to overwrite an existing file."""
    out_path = root / "reports/system_lock.json"
    if out_path.exists():
        typer.echo(f"Refusing to overwrite existing {out_path}", err=True)
        raise typer.Exit(code=1)
    prereg_path = root / "reports/preregistration.json"
    if not prereg_path.exists():
        typer.echo(f"Missing {prereg_path}", err=True)
        raise typer.Exit(code=1)

    params = load_params(root / "params.yaml")
    base_dev_path = root / "reports/dev/baselines_dev.json"
    f2_selected = params.baselines.f2_selected
    if base_dev_path.exists():
        base_dev = json.loads(base_dev_path.read_text(encoding="utf-8"))
        f2_selected = str(base_dev.get("f2_selected") or f2_selected or "")

    adapter_hashes: dict[str, str] = {}
    sft_selected: dict[str, Any] = {}
    sft_path = root / "reports/dev/sft_runs.json"
    if sft_path.exists():
        sft_selected = dict(json.loads(sft_path.read_text(encoding="utf-8")).get("selected") or {})
        sel_rel = sft_selected.get("adapter_path")
        if isinstance(sel_rel, str):
            adapter_hashes.update(_hash_dir_files(root, root / sel_rel))

    dpo_lock: dict[str, Any] = {}
    dpo_path = root / "reports/dev/dpo.json"
    if dpo_path.exists():
        dpo_doc = json.loads(dpo_path.read_text(encoding="utf-8"))
        dpo_lock = {
            "enabled": bool(dpo_doc.get("enabled", False)),
            "adopted": bool(dpo_doc.get("adopted", False)),
            "dev_gain_pp": float(dpo_doc.get("dev_gain_pp", 0.0)),
            "adapter_sha256": dpo_doc.get("adapter_sha256"),
        }
        if dpo_lock["adopted"]:
            adapter_hashes.update(
                _hash_dir_files(
                    root, root / "reports/adapters/dpo", suffixes={".safetensors", ".json"}
                )
            )

    payload = {
        "created_at": datetime.now(UTC).isoformat(),
        "preregistration_sha256": sha256_file(prereg_path),
        "base_model": params.models.base.active().model_dump(),
        "f2_selected": f2_selected,
        "sft_selected": sft_selected,
        "dpo": dpo_lock,
        "adapter_hashes": adapter_hashes,
        "hosted_f5": _build_hosted_f5_lock(root),
        "generation_settings": {
            "max_new_tokens": params.baselines.max_new_tokens,
            "sampling": params.baselines.sampling.model_dump(),
            "thinking": params.baselines.thinking.model_dump(),
        },
        "runtime": {**params.runtime.model_dump(), "macos": platform.mac_ver()[0]},
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    typer.echo(f"Wrote {out_path}")


@app.command("seal-read")
def seal_read(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Run the single audited evaluation across Spider test, BIRD dev, and renamed Spider test."""
    from llm_finetuning.runners import run_seal_read_stage

    params = load_params(root / "params.yaml")
    run_seal_read_stage(params, root)
    typer.echo("Completed seal-read.")


@app.command()
def evaluate(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Recompute ``reports/metrics.json`` deterministically from committed sealed rows."""
    params = load_params(root / "params.yaml")
    rows_path = root / "reports/sealed_rows.jsonl"
    sealed_rows = [
        json.loads(line)
        for line in rows_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    prereg_sha = sha256_file(root / "reports/preregistration.json")
    lock_sha = sha256_file(root / "reports/system_lock.json")
    parity = json.loads((root / "reports/dev/parity.json").read_text(encoding="utf-8"))
    forgetting = json.loads((root / "reports/forgetting.json").read_text(encoding="utf-8"))
    serve_bench = json.loads((root / "reports/serve_bench.json").read_text(encoding="utf-8"))
    dpo_doc = json.loads((root / "reports/dev/dpo.json").read_text(encoding="utf-8"))
    adopted = "P2" if dpo_doc.get("adopted") else "P1"

    metrics_path = root / "reports/metrics.json"
    existing_meta = None
    if metrics_path.exists():
        existing_meta = json.loads(metrics_path.read_text(encoding="utf-8")).get("_meta")

    payload = build_metrics(
        params=params,
        sealed_rows=sealed_rows,
        preregistration_sha256=prereg_sha,
        system_lock_sha256=lock_sha,
        adopted_system=adopted,
        parity=parity,
        forgetting=forgetting,
        serve_bench=serve_bench,
        dpo_dev_gain_pp=float(dpo_doc.get("dev_gain_pp", 0.0)),
        dpo_adopted=bool(dpo_doc.get("adopted", False)),
        existing_meta=existing_meta,
    )
    write_metrics_deterministic(payload, metrics_path)
    typer.echo(f"Wrote {metrics_path}")


@app.command()
def figures(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Generate Plotly JSON and HTML figures from ``reports/metrics.json``."""
    metrics = json.loads((root / "reports/metrics.json").read_text(encoding="utf-8"))
    sft_path = root / "reports/dev/sft_runs.json"
    sft_runs = json.loads(sft_path.read_text(encoding="utf-8")) if sft_path.exists() else None
    figs = build_figures(metrics, sft_runs=sft_runs)
    written = write_figures(figs, root / "reports/figures")
    typer.echo(f"Wrote {len(written)} figure artifacts")


@app.command()
def report(
    root: Annotated[Path, typer.Option(help="Project root directory")] = _DEFAULT_ROOT,
) -> None:
    """Build ``reports/report.html`` from ``reports/metrics.json``."""
    metrics = json.loads((root / "reports/metrics.json").read_text(encoding="utf-8"))
    out = build_report(metrics, root / "reports/report.html")
    typer.echo(f"Wrote {out}")


if __name__ == "__main__":
    app()
