"""Typer CLI: prepare / train-baseline / train-nn [--full-data] / hpo /
hpo-seeds / train-tuned / train-encoder-b / evaluate / fresh-holdout / all."""

import json
import time
from pathlib import Path

import numpy as np
import torch
import typer
from portfolio_core.logging import get_logger

from nlp_classification.config import HPOBest, NLPConfig
from nlp_classification.data import label_names, load_full_train, tokenize_dataset
from nlp_classification.data import prepare as run_prepare
from nlp_classification.evaluate import evaluate as run_evaluate
from nlp_classification.evaluate import load_tokenizer
from nlp_classification.fresh_holdout import run_fresh_holdout
from nlp_classification.hpo import (
    persist_hpo,
    persist_seed_report,
    run_hpo,
    run_multi_seed_hpo,
    tuned_config,
)
from nlp_classification.model import (
    BASELINE_PATH,
    ENCODER_B_MODEL_PATH,
    FULLDATA_MODEL_PATH,
    NN_MODEL_PATH,
    TUNED_MODEL_PATH,
    DeviceGateError,
    predict_baseline,
    resolve_device,
    save_baseline,
    save_nn_state_dict,
    scaled_history_name,
    scaled_meta_name,
    scaled_model_name,
    train_baseline,
    train_nn,
)
from nlp_classification.risk_coverage import run_risk_coverage
from nlp_classification.shims import Dataset

PARAMS_PATH = Path("params.yaml")

app = typer.Typer(help="NLP multi-class classification with Transformers (AG News).")
logger = get_logger(__name__)


def _cfg() -> NLPConfig:
    cfg = NLPConfig()
    best_file = Path(cfg.reports_dir) / "hpo_best.json"
    if best_file.exists() and cfg.hpo_best is None:
        cfg = cfg.model_copy(
            update={"hpo_best": HPOBest.model_validate_json(best_file.read_text())}
        )
    return cfg


def _load_split(cfg: NLPConfig, name: str) -> Dataset:
    return Dataset.load_from_disk(str(getattr(cfg, f"{name}_dir")))


def _tokenized_splits(cfg: NLPConfig, model_name: str) -> tuple[Dataset, Dataset, int]:
    train_ds = _load_split(cfg, "train")
    val_ds = _load_split(cfg, "val")
    tokenizer = load_tokenizer(model_name)
    train_tok = tokenize_dataset(train_ds, tokenizer, cfg.max_length)
    val_tok = tokenize_dataset(val_ds, tokenizer, cfg.max_length)
    return train_tok, val_tok, len(label_names(train_ds))


@app.command()
def prepare() -> None:
    """Download AG News and persist the bounded, stratified subsample."""
    started = time.perf_counter()
    contract = run_prepare(_cfg())
    typer.echo(f"prepared {contract.n_rows} rows in {time.perf_counter() - started:.1f}s")


@app.command(name="train-baseline")
def train_baseline_cmd() -> None:
    """Fit the TF-IDF + LogisticRegression baseline on the train subsample."""
    started = time.perf_counter()
    cfg = _cfg()
    train_ds = _load_split(cfg, "train")
    model = train_baseline(cfg, train_ds)
    path = save_baseline(model, cfg.models_dir / BASELINE_PATH)
    # Report val accuracy so each stage is self-describing.
    val_ds = _load_split(cfg, "val")
    preds = predict_baseline(model, list(val_ds["text"]))
    acc = float((preds == np.asarray(val_ds["label"])).mean())
    typer.echo(
        f"baseline saved to {path} (val acc={acc:.4f}) in {time.perf_counter() - started:.1f}s"
    )


@app.command(name="train-nn")
def train_nn_cmd(
    full_data: bool = typer.Option(
        False, "--full-data", help="Train on the full AG News train split (GPU-gated)."
    ),
    subset: int | None = typer.Option(
        None,
        "--subset",
        help="Bounded per-class stratified subset of the full split — a controlled "
        "data-scale ladder rung, saved to distilbert_scale_<N>.pt (+ sidecar) so "
        "the headline full-data artifact is never overwritten.",
    ),
    force_cpu: bool = typer.Option(
        False, "--force-cpu", help="Run the full-data path on CPU despite the wall-clock estimate."
    ),
    device: str = typer.Option(
        "auto",
        "--device",
        help="Training device: auto (accelerator for --full-data, else CPU), mps, or cpu.",
    ),
    epochs: int | None = typer.Option(
        None, "--epochs", help="Override the epoch budget for this run (default: params.yaml)."
    ),
) -> None:
    """Fine-tune DistilBERT: bounded split by default; --full-data for the GPU track."""
    started = time.perf_counter()
    cfg = _cfg()
    if epochs is not None:
        if epochs < 1:
            raise typer.BadParameter("--epochs must be >= 1")
        cfg = cfg.model_copy(update={"epochs": epochs})
    if subset is not None and not full_data:
        raise typer.BadParameter("--subset only makes sense with --full-data")

    requested = "cpu" if force_cpu else device
    if full_data:
        train_part, val_part = load_full_train(cfg, subset)
        try:
            device_obj = resolve_device(requested, full_data=True, train_rows=len(train_part))
        except DeviceGateError as exc:
            typer.echo(str(exc))
            raise typer.Exit(code=2) from exc
        if device_obj.type == "cpu":
            typer.echo(
                f"WARNING: running the full-data path on CPU "
                f"({len(train_part):,} rows) — this is a bounded evidence run, "
                "not the full 120k GPU job."
            )
        if subset is not None:
            # Ladder rung: per-subset artifact paths (never clobber the
            # headline full-data model) + a provenance sidecar for the story.
            model_path = cfg.models_dir / scaled_model_name(subset)
            history_path = Path(cfg.reports_dir) / scaled_history_name(subset)
        else:
            model_path = cfg.models_dir / FULLDATA_MODEL_PATH
            history_path = Path(cfg.reports_dir) / "history_fulldata.json"
    else:
        train_part = _load_split(cfg, "train")
        val_part = _load_split(cfg, "val")
        device_obj = resolve_device(requested, full_data=False, train_rows=len(train_part))
        model_path = cfg.models_dir / NN_MODEL_PATH
        history_path = cfg.history_path

    tokenizer = load_tokenizer(cfg.model_name)
    train_tok = tokenize_dataset(train_part, tokenizer, cfg.max_length)
    val_tok = tokenize_dataset(val_part, tokenizer, cfg.max_length)
    n_labels = len(label_names(train_part))

    typer.echo(f"training on device={device_obj} (batch={cfg.batch_size}, epochs={cfg.epochs})")
    model, history = train_nn(cfg, train_tok, val_tok, n_labels, device_obj)
    save_nn_state_dict(model, model_path)
    history.to_json(history_path)
    if full_data and subset is not None:
        # Provenance sidecar: the controlled ladder compares rungs, so each
        # carries its device, row counts, hypers and measured wall-clock.
        meta = {
            "generated_by": f"train-nn --full-data --subset {subset} --device {device_obj.type}",
            "subset": subset,
            "train_rows": len(train_part),
            "val_rows": len(val_part),
            "device": device_obj.type,
            "batch_size": cfg.batch_size,
            "epochs_requested": cfg.epochs,
            "learning_rate": cfg.learning_rate,
            "weight_decay": cfg.weight_decay,
            "warmup_ratio": cfg.warmup_ratio,
            "early_stop_patience": cfg.early_stop_patience,
            "seed": cfg.seed,
            "wall_clock_s": round(time.perf_counter() - started, 1),
            "model": str(model_path),
            "history": str(history_path),
        }
        meta_path = Path(cfg.reports_dir) / scaled_meta_name(subset)
        meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    best = history.best_epoch()
    typer.echo(
        f"model saved to {model_path} "
        f"(best epoch={best.epoch}, val_f1={best.val_f1_macro:.4f}) "
        f"in {time.perf_counter() - started:.1f}s"
    )


@app.command()
def hpo() -> None:
    """Optuna HPO over the fine-tuning loop (median pruning between epochs)."""
    started = time.perf_counter()
    cfg = _cfg()
    train_tok, val_tok, n_labels = _tokenized_splits(cfg, cfg.model_name)

    device = torch.device("cpu")
    best, study = run_hpo(cfg, train_tok, val_tok, n_labels, device)
    persist_hpo(cfg, best, study, PARAMS_PATH)
    typer.echo(
        f"best params: {json.dumps(best.model_dump())} in {time.perf_counter() - started:.1f}s"
    )


@app.command(name="hpo-seeds")
def hpo_seeds_cmd() -> None:
    """Seed-variance study: small independent HPO studies per fixed seed."""
    started = time.perf_counter()
    cfg = _cfg()
    train_tok, val_tok, n_labels = _tokenized_splits(cfg, cfg.model_name)

    device = torch.device("cpu")
    report = run_multi_seed_hpo(cfg, train_tok, val_tok, n_labels, device)
    path = persist_seed_report(cfg, report)
    typer.echo(
        f"seed variance: mean={report['mean']:.4f} std={report['std']:.4f} "
        f"over seeds {cfg.hpo_seeds.seeds} -> {path} "
        f"in {time.perf_counter() - started:.1f}s"
    )


@app.command(name="train-tuned")
def train_tuned_cmd() -> None:
    """Retrain DistilBERT with the HPO best params; saves distilbert_tuned.pt."""
    started = time.perf_counter()
    cfg = _cfg()
    if cfg.hpo_best is None:
        raise typer.BadParameter("hpo_best not found — run the hpo stage first")
    tuned = tuned_config(cfg)
    train_tok, val_tok, n_labels = _tokenized_splits(cfg, cfg.model_name)

    device = torch.device("cpu")
    model, history = train_nn(tuned, train_tok, val_tok, n_labels, device)
    model_path = save_nn_state_dict(model, cfg.models_dir / TUNED_MODEL_PATH)
    history.to_json(cfg.reports_dir / "history_tuned.json")
    best = history.best_epoch()
    typer.echo(
        f"tuned model saved to {model_path} "
        f"(best epoch={best.epoch}, val_f1={best.val_f1_macro:.4f}) "
        f"in {time.perf_counter() - started:.1f}s"
    )


@app.command(name="train-encoder-b")
def train_encoder_b_cmd() -> None:
    """Train the second candidate encoder (default hyperparams, ≤2 epochs)."""
    started = time.perf_counter()
    cfg = _cfg()
    cfg_b = cfg.model_copy(update={"model_name": cfg.encoder_b_name, "epochs": 2})
    train_tok, val_tok, n_labels = _tokenized_splits(cfg_b, cfg_b.model_name)

    device = torch.device("cpu")
    model, history = train_nn(cfg_b, train_tok, val_tok, n_labels, device)
    model_path = save_nn_state_dict(model, cfg.models_dir / ENCODER_B_MODEL_PATH)
    history.to_json(cfg.reports_dir / "history_encoder_b.json")
    best = history.best_epoch()
    typer.echo(
        f"encoder_b saved to {model_path} "
        f"(best epoch={best.epoch}, val_f1={best.val_f1_macro:.4f}) "
        f"in {time.perf_counter() - started:.1f}s"
    )


@app.command()
def evaluate() -> None:
    """Score all six runs on the bounded test split; write report + figures."""
    started = time.perf_counter()
    metrics = run_evaluate(_cfg())
    for run, values in metrics.items():
        if run == "analysis":
            continue  # nested dict (calibration, hpo_seeds) — not a scalar ladder row
        typer.echo(f"{run}: " + ", ".join(f"{k}={v:.4f}" for k, v in values.items()))
    typer.echo(f"report written to reports/report.html in {time.perf_counter() - started:.1f}s")


@app.command(name="llm-cascade")
def llm_cascade_cmd(
    split: str = typer.Option("default", "--split", help="default or full-test"),
    threshold: float | None = typer.Option(
        None, "--threshold", help="Frozen confidence threshold (required for --split full-test)"
    ),
) -> None:
    """Fit validation-only selective review, or score full test at frozen tau.

    The committed reports/llm_cascade.json reference is never overwritten.
    """
    from nlp_classification.llm_cascade import run_cascade, run_full_test_cascade

    if split == "full-test":
        if threshold is None:
            raise typer.BadParameter("--threshold is required when --split full-test")
        result = run_full_test_cascade(_cfg(), threshold=threshold)
        disjoint = result["disjoint_6600"]
        all_rows = result["all_7600"]
        d_ci = disjoint["f1_macro"]["ci_95"]
        a_ci = all_rows["f1_macro"]["ci_95"]
        typer.echo(
            f"full-test (frozen tau={result['threshold_frozen']}) | "
            f"disjoint n={disjoint['n_rows']} reviews={disjoint['n_reviews']} "
            f"ΔF1={disjoint['f1_macro']['delta_f1_macro']:+.4f} [{d_ci[0]:+.4f}, {d_ci[1]:+.4f}] "
            f"McNemar p={disjoint['mcnemar']['p_value']:.4f} | "
            f"all n={all_rows['n_rows']} reviews={all_rows['n_reviews']} "
            f"ΔF1={all_rows['f1_macro']['delta_f1_macro']:+.4f} [{a_ci[0]:+.4f}, {a_ci[1]:+.4f}] | "
            f"gate={result['gate']['status']} | metered ${result['ops']['meter_spend_usd']:.6f}"
        )
        return
    if split != "default":
        raise typer.BadParameter(
            f"unsupported --split '{split}'; expected 'default' or 'full-test'"
        )

    result = run_cascade(_cfg())
    test = result["bounded test"]
    paired = result["paired_fresh_holdout"]
    f1_ci = paired["f1_macro"]["ci_95"]
    typer.echo(
        f"selected={result['selected']} (tau={result['threshold']}) | "
        f"test macro-F1 {test['baseline_f1_macro']:.4f} → {test['cascade_f1_macro']:.4f} | "
        f"fresh paired ΔF1 {paired['f1_macro']['delta_f1_macro']:+.4f} "
        f"95% CI [{f1_ci[0]:+.4f}, {f1_ci[1]:+.4f}] "
        f"McNemar p={paired['mcnemar']['p_value']:.3f} | "
        f"metered ${result['ops']['meter_spend_usd']:.6f}"
    )


@app.command(name="cascade-figures")
def cascade_figures_cmd() -> None:
    """Rebuild headline figures and docs PNGs from committed JSON/JSONL only."""
    import kaleido  # type: ignore[import-untyped]
    import numpy as np
    import plotly.io as pio
    from portfolio_core.plotting import save_json

    from nlp_classification.evaluate import confusion_matrix_from_counts
    from nlp_classification.llm_cascade import _comparison_figure, full_data_confusion_figure

    cfg = _cfg()
    figures_dir = cfg.reports_dir / "figures"
    save_path = figures_dir / "confusion_matrix_full_data.json"
    save_json(
        full_data_confusion_figure(cfg.reports_dir / "llm_cascade_rows_20261126.jsonl"), save_path
    )

    committed_cascade = json.loads((cfg.reports_dir / "llm_cascade.json").read_text())
    paired_ci_path = cfg.reports_dir / "llm_cascade_paired_ci.json"
    paired_ci = (
        json.loads(paired_ci_path.read_text()).get("fresh_holdout_paired")
        if paired_ci_path.exists()
        else None
    )
    save_json(
        _comparison_figure(committed_cascade, paired_ci=paired_ci),
        figures_dir / "llm_cascade_comparison.json",
    )

    sel_path = figures_dir / "confusion_matrix_selected.json"
    if sel_path.exists():
        import base64

        sel_fig = pio.read_json(str(sel_path))
        hm = sel_fig.data[0]
        raw_z = hm.z
        if isinstance(raw_z, dict) and "bdata" in raw_z:
            shape = tuple(int(d.strip()) for d in str(raw_z["shape"]).split(","))
            cm_arr = np.frombuffer(
                base64.b64decode(raw_z["bdata"]), dtype=np.dtype(raw_z["dtype"])
            ).reshape(shape)
        else:
            cm_arr = np.asarray(raw_z, dtype=int)
        raw_title = str(sel_fig.layout.title.text or "")
        main_title = raw_title.split("<br>")[0]
        save_json(
            confusion_matrix_from_counts(
                cm_arr.astype(int),
                list(hm.x),
                main_title,
                "counts on the bounded 1,000-row test split",
            ),
            sel_path,
        )

    from portfolio_core.io import find_repo_root

    docs_dir = (
        find_repo_root(Path(__file__)) / "docs" / "assets" / "projects" / "04-nlp-classification"
    )
    docs_dir.mkdir(parents=True, exist_ok=True)
    for stem in (
        "confusion_matrix_full_data",
        "confusion_matrix_selected",
        "scale_ladder",
        "llm_cascade_comparison",
    ):
        figure = pio.read_json(str(figures_dir / f"{stem}.json"))
        png = kaleido.calc_fig_sync(
            figure,
            opts={"format": "png", "width": 1200, "height": 700, "scale": 2},
            kopts={"timeout": 300},
        )
        (docs_dir / f"{stem}.png").write_bytes(png)
        typer.echo(f"wrote {docs_dir / f'{stem}.png'}")


@app.command(name="full-test-sota")
def full_test_sota_cmd(
    checkpoint: str = "textattack/distilbert-base-uncased-ag-news",
    batch_size: int = 64,
) -> None:
    """Score local full-120k and public DistilBERT on all 7,600 AG News test rows."""
    from nlp_classification.sota_reference import run_full_test_sota

    doc = run_full_test_sota(_cfg(), checkpoint=checkpoint, batch_size=batch_size)
    typer.echo(
        f"full-test-sota n={doc['n_rows']} "
        f"local_f1={doc['local_full_120k']['metrics']['f1_macro']:.4f} "
        f"public_f1={doc['public_reference']['metrics']['f1_macro']:.4f}"
    )


@app.command(name="fresh-holdout")
def fresh_holdout_cmd() -> None:
    """Score persisted artifacts on a fresh holdout; run the routing sweep.

    Roadmap experiment (no retraining/reselection): fresh candidate diagnostics
    + confidence-routed TF-IDF -> transformer serving, written to
    reports/fresh_holdout.json.
    """
    started = time.perf_counter()
    doc = run_fresh_holdout(_cfg())
    comparison = doc["candidate_comparison_fresh"]
    delta = comparison["paired_delta_hpo_minus_wave2"]
    typer.echo(
        f"fresh holdout: n={doc['fresh_holdout']['n_fresh']} | "
        f"validation selected={comparison['validation_selected']} | "
        f"fresh HPO-minus-wave2 delta={delta['delta_f1_macro']:+.4f} macro-F1 "
        f"(95% CI {delta['ci_95'][0]:+.4f} to {delta['ci_95'][1]:+.4f}) | "
        f"cascade rows={len(doc['cascade']['rows'])} "
        f"in {time.perf_counter() - started:.1f}s"
    )


@app.command(name="risk-coverage")
def risk_coverage_cmd() -> None:
    """Q4b: risk-coverage curve and AURC for the headline transformer on the
    committed fresh holdout; writes reports/risk_coverage/ (new files only)."""
    report = run_risk_coverage(_cfg())
    typer.echo(
        f"risk-coverage: n={report['n_fresh']} | AURC={report['aurc']:.4f} "
        f"(95% CI {report['aurc_ci95'][0]:.4f} to {report['aurc_ci95'][1]:.4f})"
    )


@app.command(name="all")
def run_all() -> None:
    """Full pipeline: prepare → baseline → train-nn → hpo → seeds → tuned → encoder-b → evaluate."""
    started = time.perf_counter()
    prepare()
    train_baseline_cmd()
    train_nn_cmd()
    hpo()
    hpo_seeds_cmd()
    train_tuned_cmd()
    train_encoder_b_cmd()
    evaluate()
    typer.echo(f"pipeline finished in {time.perf_counter() - started:.1f}s")


def main() -> None:
    """Module entrypoint for ``python -m nlp_classification.cli``."""
    app()


if __name__ == "__main__":
    main()
