"""Evaluation on the bounded test split (1000 rows, stratified).

Six runs are scored with the platform's ``classification_metrics`` plus
weighted F1 on the same bounded test split: two naive floors
(``naive_majority``, ``random_uniform``), the TF-IDF + LogisticRegression
baseline, the wave-2 DistilBERT artifact, a second encoder (``encoder_b``),
and ``distilbert_tuned`` — the validation-selected candidate from the
HPO-retrained model and wave-2 artifact, with a paired bootstrap interval
(see ``reports/selection.json``).
When the full-data artifact exists, the 120k fine-tune
(``distilbert_full_120k``) is scored alongside them, and when controlled
scale-ladder artifacts exist (``train-nn --full-data --subset N``), each
persisted rung (``distilbert_scale_<N>``) is scored too.

Figures (EDA, HPO panels, confusion matrix and per-class comparison of the
selected model, training curve, and the controlled data-scale ladder when its
rungs exist) are written as HTML for the report and JSON for the showcase API.
"""

import json
import math
from pathlib import Path
from typing import Any, cast

import numpy as np
import plotly.graph_objects as go
import torch
from plotly.subplots import make_subplots
from portfolio_core.logging import get_logger
from portfolio_core.plotting import add_takeaway, apply_theme, save_json
from portfolio_eval.metrics import MetricResult, RunResult
from portfolio_eval.ml import classification_metrics
from portfolio_eval.report import ReportBuilder
from sklearn import metrics as skm

from nlp_classification.calibration import calibration_report
from nlp_classification.config import NLPConfig
from nlp_classification.data import LABEL_COLUMN, TEXT_COLUMN, tokenize_dataset
from nlp_classification.hpo import hpo_history_figure, hpo_importance_figure
from nlp_classification.model import (
    BASELINE_PATH,
    ENCODER_B_MODEL_PATH,
    FULLDATA_MODEL_PATH,
    NN_MODEL_PATH,
    TUNED_MODEL_PATH,
    TrainingHistory,
    build_nn_model,
    existing_scale_rungs,
    load_baseline,
    load_nn_state_dict,
    predict_baseline,
    predict_majority,
    predict_nn,
    predict_random_uniform,
    scaled_meta_name,
    scaled_model_name,
)
from nlp_classification.shims import Dataset

logger = get_logger(__name__)


def _weighted_f1(y_true: list[int], y_pred: list[int]) -> MetricResult:
    value = float(skm.f1_score(y_true, y_pred, average="weighted", zero_division=0))
    return MetricResult("f1_weighted", value)


def run_result(name: str, y_true: list[int], y_pred: list[int]) -> RunResult:
    """Platform metrics + weighted F1 for one approach."""
    results = classification_metrics(y_true, y_pred)
    results.append(_weighted_f1(y_true, y_pred))
    return RunResult(name=name, metrics=results)


def f1_macro_of(run: RunResult) -> float:
    """Macro-F1 of a run (the model-selection criterion)."""
    metric = run.get("f1_macro")
    if metric is None:
        raise ValueError(f"run {run.name} has no f1_macro")
    return metric.value


def paired_macro_f1_delta(
    y_true: list[int],
    y_pred_candidate: list[int],
    y_pred_reference: list[int],
    *,
    n_bootstrap: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Paired row-bootstrap interval for candidate minus reference macro-F1."""
    if not y_true or not (len(y_true) == len(y_pred_candidate) == len(y_pred_reference)):
        raise ValueError("paired macro-F1 inputs must be non-empty and have equal lengths")
    if n_bootstrap < 1:
        raise ValueError("n_bootstrap must be positive")

    observed = float(
        skm.f1_score(y_true, y_pred_candidate, average="macro", zero_division=0)
        - skm.f1_score(y_true, y_pred_reference, average="macro", zero_division=0)
    )
    rng = np.random.default_rng(seed)
    deltas = []
    for indices in rng.integers(0, len(y_true), size=(n_bootstrap, len(y_true))):
        sampled_true = [y_true[int(i)] for i in indices]
        sampled_candidate = [y_pred_candidate[int(i)] for i in indices]
        sampled_reference = [y_pred_reference[int(i)] for i in indices]
        deltas.append(
            skm.f1_score(sampled_true, sampled_candidate, average="macro", zero_division=0)
            - skm.f1_score(sampled_true, sampled_reference, average="macro", zero_division=0)
        )
    lower, upper = np.percentile(deltas, [2.5, 97.5])
    return {
        "delta_f1_macro": observed,
        "ci_95": [float(lower), float(upper)],
        "method": "paired row bootstrap, percentile interval",
        "n_bootstrap": n_bootstrap,
        "seed": seed,
        "inconclusive": bool(lower <= 0.0 <= upper),
    }


def paired_accuracy_delta(
    y_true: list[int],
    y_pred_candidate: list[int],
    y_pred_reference: list[int],
    *,
    n_bootstrap: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Paired row-bootstrap interval for candidate minus reference accuracy."""
    if not y_true or not (len(y_true) == len(y_pred_candidate) == len(y_pred_reference)):
        raise ValueError("paired accuracy inputs must be non-empty and have equal lengths")
    if n_bootstrap < 1:
        raise ValueError("n_bootstrap must be positive")

    candidate = np.asarray(y_pred_candidate)
    reference = np.asarray(y_pred_reference)
    truth = np.asarray(y_true)
    observed = float((candidate == truth).mean() - (reference == truth).mean())
    rng = np.random.default_rng(seed)
    deltas = []
    for indices in rng.integers(0, len(y_true), size=(n_bootstrap, len(y_true))):
        deltas.append(
            float((candidate[indices] == truth[indices]).mean())
            - float((reference[indices] == truth[indices]).mean())
        )
    lower, upper = np.percentile(deltas, [2.5, 97.5])
    return {
        "delta_accuracy": observed,
        "ci_95": [float(lower), float(upper)],
        "method": "paired row bootstrap, percentile interval",
        "n_bootstrap": n_bootstrap,
        "seed": seed,
        "inconclusive": bool(lower <= 0.0 <= upper),
    }


def mcnemar_exact(
    y_true: list[int],
    y_pred_candidate: list[int],
    y_pred_reference: list[int],
) -> dict[str, Any]:
    """Two-sided exact McNemar test on the discordant pairs.

    ``b`` counts rows the candidate gets right and the reference wrong, ``c``
    the reverse; under the null both are Binomial(n_discordant, 0.5). The exact
    test stays valid at the tiny discordant counts a selective cascade produces,
    where the chi-square approximation is unreliable.
    """
    if not y_true or not (len(y_true) == len(y_pred_candidate) == len(y_pred_reference)):
        raise ValueError("McNemar inputs must be non-empty and have equal lengths")
    b = c = 0
    for t, candidate, reference in zip(y_true, y_pred_candidate, y_pred_reference, strict=True):
        candidate_ok = int(candidate) == int(t)
        reference_ok = int(reference) == int(t)
        if candidate_ok and not reference_ok:
            b += 1
        elif reference_ok and not candidate_ok:
            c += 1
    n_discordant = b + c
    if n_discordant == 0:
        p_value = 1.0
    else:
        tail = sum(math.comb(n_discordant, i) for i in range(min(b, c) + 1)) / 2**n_discordant
        p_value = float(min(1.0, 2.0 * tail))
    return {
        "b_candidate_correct_reference_wrong": b,
        "c_candidate_wrong_reference_correct": c,
        "n_discordant": n_discordant,
        "p_value": p_value,
        "method": "two-sided exact binomial McNemar",
    }


def select_tuned_run(
    y_val: list[int],
    y_pred_hpo_val: list[int],
    y_pred_wave2_val: list[int],
    selection_path: str | Path,
) -> tuple[RunResult, dict[str, Any]]:
    """Select on validation only and persist paired candidate uncertainty."""
    run_hpo = run_result("distilbert_tuned_candidate_hpo", y_val, y_pred_hpo_val)
    run_wave2 = run_result("distilbert_tuned_candidate_wave2", y_val, y_pred_wave2_val)
    candidates = {"hpo_retrained": run_hpo, "wave2_artifact": run_wave2}
    winner_name = max(candidates, key=lambda k: f1_macro_of(candidates[k]))
    winner = candidates[winner_name]
    winner_run = RunResult(name="distilbert_tuned", metrics=winner.metrics)
    paired_delta = paired_macro_f1_delta(y_val, y_pred_hpo_val, y_pred_wave2_val)
    record = {
        "criterion": "f1_macro on the validation split",
        "selection_split": "validation",
        "n_validation": len(y_val),
        "candidates": {
            name: {m.name: m.value for m in run.metrics} for name, run in candidates.items()
        },
        "winner": winner_name,
        "selection_status": "inconclusive" if paired_delta["inconclusive"] else "conclusive",
        "margin_f1_macro": f1_macro_of(winner)
        - f1_macro_of(
            candidates["wave2_artifact" if winner_name == "hpo_retrained" else "hpo_retrained"]
        ),
        "paired_delta_hpo_minus_wave2": paired_delta,
    }
    path = Path(selection_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n")
    logger.info(
        "validation selection: %s (margin %.4f f1_macro, %s)",
        winner_name,
        record["margin_f1_macro"],
        record["selection_status"],
    )
    return winner_run, record


def select_and_score_tuned_run(
    y_val: list[int],
    y_pred_hpo_val: list[int],
    y_pred_wave2_val: list[int],
    y_test: list[int],
    y_pred_hpo_test: list[int],
    y_pred_wave2_test: list[int],
    selection_path: str | Path,
) -> tuple[RunResult, dict[str, Any]]:
    """Freeze the validation choice before scoring that candidate on test."""
    _, selection = select_tuned_run(y_val, y_pred_hpo_val, y_pred_wave2_val, selection_path)
    selected_test = y_pred_hpo_test if selection["winner"] == "hpo_retrained" else y_pred_wave2_test
    return run_result("distilbert_tuned", y_test, selected_test), selection


def confusion_matrix_from_counts(
    cm: np.ndarray, labels: list[str], title: str, takeaway: str
) -> go.Figure:
    """Plotly heatmap of a confusion matrix with explicit true=rows, predicted=columns."""
    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            text=cm,
            texttemplate="%{text}",
            colorscale="Teal",
            colorbar={"title": "items"},
        )
    )
    orientation_note = "rows = true, columns = predicted"
    full_takeaway = takeaway if "rows = true" in takeaway else f"{takeaway}; {orientation_note}"
    fig.update_layout(
        title={"text": title, "pad": {"t": 20}},
        xaxis_title="Predicted label (columns)",
        yaxis_title="True label (rows)",
    )
    add_takeaway(fig, full_takeaway)
    fig = apply_theme(fig)
    fig.update_layout(
        margin={"l": 125},
        yaxis={"autorange": "reversed", "automargin": True, "title_standoff": 18},
    )
    return fig


def confusion_matrix_figure(
    y_true: list[int], y_pred: list[int], labels: list[str], title: str, takeaway: str
) -> go.Figure:
    """Plotly heatmap of the selected model's confusion matrix (counts)."""
    cm = skm.confusion_matrix(y_true, y_pred)
    return confusion_matrix_from_counts(cm, labels, title, takeaway)


def per_class_f1_comparison_figure(
    y_true: list[int],
    y_pred_selected: list[int],
    y_pred_baseline: list[int],
    labels: list[str],
) -> go.Figure:
    """Grouped bars: per-class F1 of the selected model vs the TF-IDF baseline."""
    f1_sel = skm.f1_score(y_true, y_pred_selected, average=None, zero_division=0)
    f1_base = skm.f1_score(y_true, y_pred_baseline, average=None, zero_division=0)
    fig = make_subplots(
        rows=1, cols=2, subplot_titles=("Selected model (per-class F1)", "TF-IDF baseline")
    )
    fig.add_bar(x=labels, y=list(f1_sel), name="selected", row=1, col=1)
    fig.add_bar(x=labels, y=list(f1_base), name="tf-idf baseline", row=1, col=2)
    low = np.argsort(f1_sel)[:2]
    if bool(np.all(f1_sel > f1_base)) and set(low) == set(np.argsort(f1_base)[:2]):
        title = (
            f"The transformer beats TF-IDF on every topic; "
            f"{labels[low[0]]} and {labels[low[1]]} stay lowest"
        )
    else:
        title = "Per-class F1 — selected model vs TF-IDF baseline"
    fig.update_layout(
        title=title,
        yaxis_title="F1",
        yaxis_range=[0, 1],
        showlegend=False,
    )
    add_takeaway(
        fig, "per-class F1 on the 1,000-row test split — selected model (left), TF-IDF (right)"
    )
    return apply_theme(fig)


def training_curve_figure(
    history: TrainingHistory,
    probe_history: TrainingHistory | None = None,
) -> go.Figure:
    """Headline training history, optionally beside the separate 4-epoch probe.

    Loss and macro-F1 always use independent axes. The probe never extends the
    headline traces: its learning-rate schedule covers four epochs, so even its
    first two epochs are a different run. A star marks the headline endpoint in
    the probe panel without connecting it to the probe history.
    """
    if probe_history is None:
        epochs = [e.epoch for e in history.epochs]
        best = max((e.val_f1_macro for e in history.epochs), default=0.0)
        fig = make_subplots(
            rows=1,
            cols=2,
            subplot_titles=("train / val loss", "val macro-F1"),
        )
        fig.add_scatter(
            x=epochs, y=[e.train_loss for e in history.epochs], name="train loss", row=1, col=1
        )
        fig.add_scatter(
            x=epochs, y=[e.val_loss for e in history.epochs], name="val loss", row=1, col=1
        )
        fig.add_scatter(
            x=epochs,
            y=[e.val_f1_macro for e in history.epochs],
            name="val macro-F1",
            row=1,
            col=2,
            showlegend=False,
        )
        fig.update_layout(
            title="Train/val loss and validation macro-F1",
            xaxis_title="epoch",
            xaxis2_title="epoch",
            yaxis_title="loss",
            yaxis2_title="val macro-F1",
        )
        add_takeaway(
            fig,
            f"per epoch — loss (left), val macro-F1 (right); full-120k headline run, "
            f"best val {best:.4f}",
        )
        return apply_theme(fig)

    if len(probe_history.epochs) < 4:
        raise ValueError("probe history has fewer than four epochs")
    fig = make_subplots(
        rows=1,
        cols=2,
        specs=[[{"secondary_y": True}, {"secondary_y": True}]],
        subplot_titles=("headline run — 2-epoch schedule", "probe — separate 4-epoch schedule"),
        horizontal_spacing=0.14,
    )
    for col, run, dash, showlegend in (
        (1, history, "solid", True),
        (2, probe_history, "dot", False),
    ):
        epochs = [e.epoch for e in run.epochs]
        fig.add_scatter(
            x=epochs,
            y=[e.train_loss for e in run.epochs],
            name="train loss",
            line={"color": "#38bdf8", "dash": dash},
            showlegend=showlegend,
            row=1,
            col=col,
            secondary_y=False,
        )
        fig.add_scatter(
            x=epochs,
            y=[e.val_loss for e in run.epochs],
            name="val loss",
            line={"color": "#f472b6", "dash": dash},
            showlegend=showlegend,
            row=1,
            col=col,
            secondary_y=False,
        )
        fig.add_scatter(
            x=epochs,
            y=[e.val_f1_macro for e in run.epochs],
            name="val macro-F1",
            mode="lines+markers",
            line={"color": "#2dd4bf", "dash": dash},
            showlegend=showlegend,
            row=1,
            col=col,
            secondary_y=True,
        )
    headline_end = history.epochs[-1]
    fig.add_scatter(
        x=[headline_end.epoch],
        y=[headline_end.val_f1_macro],
        name="headline endpoint (separate run)",
        mode="markers",
        marker={"symbol": "star", "size": 15, "color": "#fbbf24"},
        row=1,
        col=2,
        secondary_y=True,
    )
    fig.update_xaxes(title="epoch", dtick=1)
    fig.update_yaxes(title="loss")
    fig.update_yaxes(title="val macro-F1", secondary_y=True)
    headline_best = max(e.val_f1_macro for e in history.epochs)
    probe_best = max(e.val_f1_macro for e in probe_history.epochs)
    fig.update_layout(
        title=(
            f"Extra epochs add {probe_best - headline_best:+.4f} val macro-F1: "
            f"{probe_best:.4f} probe peak vs {headline_best:.4f} headline"
        )
    )
    add_takeaway(
        fig,
        f"solid = headline; dotted = probe; star = headline endpoint at val "
        f"{headline_end.val_f1_macro:.4f}; probe schedules are not continuations",
    )
    return apply_theme(fig)


# Documented training-path property of the legacy full-data rung (DESIGN.md):
# the full 120k split less the 10% stratified carve-out, trained on Apple MPS.
FULLDATA_TRAIN_ROWS = 108_000


def scale_ladder_figure(rows: list[dict[str, Any]]) -> go.Figure:
    """Controlled data-scale ladder: test macro-F1 vs training rows, by device.

    Each entry of ``rows`` is one rung: run label, ``train_rows``, ``device``
    and ``f1_macro`` on the bounded test split. Rungs sharing a device were
    trained with identical hypers, so their slope isolates the data-scale
    effect; the lone CPU rung is the legacy bounded model, twin to the 3.6k
    rung of the accelerator series.
    """
    fig = go.Figure()
    for device in sorted({str(r["device"]) for r in rows}):
        pts = sorted((r for r in rows if r["device"] == device), key=lambda r: int(r["train_rows"]))
        fig.add_scatter(
            x=[int(p["train_rows"]) for p in pts],
            y=[float(p["f1_macro"]) for p in pts],
            mode="lines+markers" if len(pts) > 1 else "markers",
            name=device,
            text=[str(p["run"]) for p in pts],
        )
    f1s = [float(r["f1_macro"]) for r in rows]
    fig.update_layout(
        title="Data-scale ladder — test macro-F1 vs train rows",
        xaxis_title="training rows (log scale)",
        yaxis_title="macro-F1 (bounded test split)",
        xaxis_type="log",
        yaxis_range=[max(0.0, min(f1s) - 0.01), min(1.0, max(f1s) + 0.01)],
    )
    cpu = next((r for r in rows if r["device"] == "cpu"), None)
    twin = next(
        (
            r
            for r in rows
            if cpu is not None
            and r["device"] != "cpu"
            and int(r["train_rows"]) == int(cpu["train_rows"])
        ),
        None,
    )
    if cpu is not None and twin is not None:
        gap = abs(float(twin["f1_macro"]) - float(cpu["f1_macro"]))
        note = (
            f"same-rows twins on both devices at {int(cpu['train_rows']):,} rows "
            f"bracket the device effect (Δ {gap:.4f} F1); the {twin['device']} slope "
            "is the controlled data-scale effect"
        )
    else:
        note = "rungs sharing a device differ in data size only"
    add_takeaway(fig, note)
    return apply_theme(fig)


def error_analysis(
    y_true: list[int],
    y_pred: list[int],
    texts: list[str],
    labels: list[str],
    n_examples: int = 2,
) -> dict[str, Any]:
    """Most-confused class pair + example misclassified headlines (quoted)."""
    cm = skm.confusion_matrix(y_true, y_pred)
    off_diag = [(cm[i, j], i, j) for i in range(len(labels)) for j in range(len(labels)) if i != j]
    count, true_i, pred_i = max(off_diag)
    examples = [texts[k] for k in range(len(texts)) if y_true[k] == true_i and y_pred[k] == pred_i][
        :n_examples
    ]
    return {
        "true_class": labels[true_i],
        "predicted_class": labels[pred_i],
        "n_confusions": int(count),
        "examples": examples,
    }


def error_analysis_markdown(analysis: dict[str, Any]) -> str:
    """Short markdown table for the story/report."""
    lines = [
        "| true class | predicted as | confusions | example test headline |",
        "|---|---|---|---|",
    ]
    examples = analysis["examples"] or ["-"]
    for ex in examples:
        lines.append(
            f"| {analysis['true_class']} | {analysis['predicted_class']} "
            f"| {analysis['n_confusions']} | {ex!r} |"
        )
    return "\n".join(lines)


def eda_class_balance_figure(
    train_ds: Dataset, val_ds: Dataset, test_ds: Dataset, labels: list[str]
) -> go.Figure:
    """Class distribution across the bounded splits + train text-length histogram.

    Computed from the persisted prepared data — no re-download. Text length is
    measured in words (standard for short-news headlines + descriptions).
    """
    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Class distribution (bounded subsample)", "Train text length (words)"),
    )
    counts = []
    for split_name, ds in (("train", train_ds), ("val", val_ds), ("test", test_ds)):
        y = [int(ds[LABEL_COLUMN].count(i)) for i in range(len(labels))]
        counts.append(y)
        fig.add_bar(x=labels, y=y, name=split_name, row=1, col=1)
    word_counts = [len(t.split()) for t in train_ds[TEXT_COLUMN]]
    fig.add_histogram(x=word_counts, name="train", row=1, col=2)
    n_topics = {2: "Two", 3: "Three", 4: "Four"}.get(len(labels), str(len(labels)))
    under = int(np.ceil(np.percentile(word_counts, 90) / 10.0) * 10)
    if all(len(set(c)) == 1 for c in counts):
        title = f"{n_topics} topics, equal class sizes; most items under {under} words"
    else:
        title = "Class balance and text length"
    fig.update_layout(
        title=title,
        barmode="group",
        xaxis_title="class",
        yaxis_title="rows",
        xaxis2_title="words per text",
        yaxis2_title="rows",
    )
    add_takeaway(
        fig, "rows per class across train/val/test (left) + train text length in words (right)"
    )
    return apply_theme(fig)


def _load_label_names(data_dir: Path) -> list[str]:
    return cast(list[str], json.loads((data_dir / "label_names.json").read_text()))


def _read_scale_meta(cfg: NLPConfig, subset: int) -> dict[str, Any] | None:
    """Provenance sidecar written by ``train-nn --full-data --subset N``."""
    path = Path(cfg.reports_dir) / scaled_meta_name(subset)
    if not path.exists():
        return None
    return cast(dict[str, Any], json.loads(path.read_text()))


def _predict_with(
    cfg: NLPConfig, model_name: str, state_path: Path, test_ds: Dataset, n_labels: int
) -> list[int]:
    """Tokenize with the model's own tokenizer, load its artifact, predict.

    Each encoder has its own vocabulary (WordPiece vs BPE), so tokenization is
    per-model, never shared across encoders.
    """
    device = torch.device("cpu")
    tokenizer = load_tokenizer(model_name)
    tokenized = tokenize_dataset(test_ds, tokenizer, cfg.max_length)
    model = build_nn_model(cfg.model_copy(update={"model_name": model_name}), n_labels)
    model = load_nn_state_dict(model, state_path, device)
    return [int(v) for v in predict_nn(model, tokenized, device, cfg.batch_size)]


def _write_analysis_block(
    metrics_path: Path, previous_analysis: dict[str, Any], cal: dict[str, Any]
) -> dict[str, Any]:
    """Refresh the metrics.json ``analysis`` block, preserving prior keys.

    Calibration and HPO seed-variance are refreshed here; analysis keys this
    stage does not own carry over from ``previous_analysis``. ``_meta`` is
    never touched — it is the provenance stamper's key
    (scripts/stamp_metrics_meta.py replaces it wholesale).
    """
    analysis: dict[str, Any] = {**previous_analysis, "calibration": cal}
    seeds_file = metrics_path.parent / "hpo_seeds.json"
    if seeds_file.exists():
        analysis["hpo_seeds"] = json.loads(seeds_file.read_text())
    metrics_data = json.loads(metrics_path.read_text())
    metrics_data["analysis"] = analysis
    metrics_path.write_text(json.dumps(metrics_data, indent=2))
    return analysis


def evaluate(cfg: NLPConfig) -> dict[str, dict[str, float]]:
    """Score all runs on the bounded test split and build the report.

    The six core runs are always scored; the full-data model and any
    persisted controlled-scale rungs are scored when their artifacts exist.
    Returns the metrics dict exactly as written to ``reports/metrics.json``.
    """
    metrics_path = Path(cfg.reports_dir) / "metrics.json"
    previous_analysis: dict[str, Any] = {}
    if metrics_path.exists():
        prior = json.loads(metrics_path.read_text()).get("analysis")
        if isinstance(prior, dict):
            previous_analysis = prior
    train_ds = Dataset.load_from_disk(str(cfg.train_dir))
    val_ds = Dataset.load_from_disk(str(cfg.val_dir))
    test_ds = Dataset.load_from_disk(str(cfg.test_dir))
    labels = _load_label_names(cfg.data_dir)
    y_val = [int(v) for v in val_ds[LABEL_COLUMN]]
    y_true = [int(v) for v in test_ds[LABEL_COLUMN]]
    texts = list(test_ds[TEXT_COLUMN])
    n_test = len(y_true)

    # naive floors: no training, just the chance/majority reference points
    y_pred_majority = predict_majority([int(v) for v in train_ds[LABEL_COLUMN]], n_test)
    y_pred_random = predict_random_uniform(n_test, len(labels), cfg.seed)

    # TF-IDF baseline (wave-2 artifact)
    baseline = load_baseline(cfg.models_dir / BASELINE_PATH)
    y_pred_base = predict_baseline(baseline, texts)

    # Validation predictions choose the tuned run; test predictions are scored
    # only after that choice has been frozen.
    y_pred_wave2_val = _predict_with(
        cfg, cfg.model_name, cfg.models_dir / NN_MODEL_PATH, val_ds, len(labels)
    )
    y_pred_hpo_val = _predict_with(
        cfg, cfg.model_name, cfg.models_dir / TUNED_MODEL_PATH, val_ds, len(labels)
    )

    # encoder predictions (each model tokenized with its own tokenizer)
    y_pred_wave2 = _predict_with(
        cfg, cfg.model_name, cfg.models_dir / NN_MODEL_PATH, test_ds, len(labels)
    )
    y_pred_encoder_b = _predict_with(
        cfg, cfg.encoder_b_name, cfg.models_dir / ENCODER_B_MODEL_PATH, test_ds, len(labels)
    )
    y_pred_hpo = _predict_with(
        cfg, cfg.model_name, cfg.models_dir / TUNED_MODEL_PATH, test_ds, len(labels)
    )

    run_majority = run_result("naive_majority", y_true, y_pred_majority.tolist())
    run_random = run_result("random_uniform", y_true, y_pred_random.tolist())
    run_base = run_result("baseline_tfidf_logreg", y_true, y_pred_base.tolist())
    run_wave2 = run_result("distilbert", y_true, y_pred_wave2)
    run_encoder_b = run_result("encoder_b", y_true, y_pred_encoder_b)
    run_tuned, selection = select_and_score_tuned_run(
        y_val,
        y_pred_hpo_val,
        y_pred_wave2_val,
        y_true,
        y_pred_hpo,
        y_pred_wave2,
        cfg.selection_path,
    )
    runs = [run_majority, run_random, run_base, run_wave2, run_encoder_b, run_tuned]

    # controlled data-scale ladder rungs (``train-nn --full-data --subset N``):
    # the full-split protocol at bounded scales, scored on this same test split.
    # Device/row annotations come from each rung's provenance sidecar; rungs
    # without one are still scored into metrics.json, only the figure point
    # is skipped (the metrics are never fabricated from defaults).
    ladder_rows: list[dict[str, Any]] = [
        {
            "run": "distilbert (bounded CPU rung)",
            "train_rows": len(train_ds),
            "device": "cpu",
            "f1_macro": f1_macro_of(run_wave2),
        }
    ]
    for n in existing_scale_rungs(cfg):
        y_pred_scale = _predict_with(
            cfg, cfg.model_name, cfg.models_dir / scaled_model_name(n), test_ds, len(labels)
        )
        run_scale = run_result(f"distilbert_scale_{n}", y_true, y_pred_scale)
        runs.append(run_scale)
        scale_meta = _read_scale_meta(cfg, n)
        if scale_meta is not None and "train_rows" in scale_meta and "device" in scale_meta:
            ladder_rows.append(
                {
                    "run": run_scale.name,
                    "train_rows": int(scale_meta["train_rows"]),
                    "device": str(scale_meta["device"]),
                    "f1_macro": f1_macro_of(run_scale),
                }
            )
        else:
            logger.warning(
                "scale rung %d has no provenance sidecar — metrics kept, figure point skipped",
                n,
            )

    # full-data run (only when the --full-data artifact exists; the artifact is
    # the current full-data model — the 120k fine-tune by default)
    fulldata_path = cfg.models_dir / FULLDATA_MODEL_PATH
    if fulldata_path.exists():
        y_pred_full = _predict_with(cfg, cfg.model_name, fulldata_path, test_ds, len(labels))
        run_full = run_result("distilbert_full_120k", y_true, y_pred_full)
        runs.append(run_full)
        ladder_rows.append(
            {
                "run": run_full.name,
                "train_rows": FULLDATA_TRAIN_ROWS,
                "device": "mps",  # documented training path (DESIGN.md)
                "f1_macro": f1_macro_of(run_full),
            }
        )

    # the selected model drives the diagnostic figures and the calibration note
    y_pred_selected = y_pred_hpo if selection["winner"] == "hpo_retrained" else y_pred_wave2
    selected_path = (
        cfg.models_dir / TUNED_MODEL_PATH
        if selection["winner"] == "hpo_retrained"
        else cfg.models_dir / NN_MODEL_PATH
    )

    full_history_path = cfg.reports_dir / "history_fulldata.json"
    history = TrainingHistory.from_json(
        full_history_path if full_history_path.exists() else cfg.history_path
    )
    probe_history_path = cfg.reports_dir / "history_probe4.json"
    probe_history = (
        TrainingHistory.from_json(probe_history_path) if probe_history_path.exists() else None
    )
    analysis = error_analysis(y_true, y_pred_selected, texts, labels)
    support = y_true.count(labels.index(analysis["true_class"]))
    cm_title = (
        f"{analysis['true_class']} read as {analysis['predicted_class']} is the largest "
        f"error ({analysis['n_confusions']} of {support})"
    )
    figures = {
        "eda_class_balance": eda_class_balance_figure(train_ds, val_ds, test_ds, labels),
        "confusion_matrix_selected": confusion_matrix_figure(
            y_true,
            y_pred_selected,
            labels,
            cm_title,
            "counts on the bounded 1,000-row test split; true on y, predicted on x",
        ),
        "per_class_f1_comparison": per_class_f1_comparison_figure(
            y_true, y_pred_selected, y_pred_base.tolist(), labels
        ),
        "training_curve": training_curve_figure(history, probe_history),
    }
    if cfg.study_path.exists():
        study = _load_study_from_json(cfg.study_path)
        if study is not None:
            figures["hpo_history"] = hpo_history_figure(study)
            figures["hpo_importance"] = hpo_importance_figure(study)
    if len(ladder_rows) > 1:  # the lone CPU row alone is not a ladder
        figures["scale_ladder"] = scale_ladder_figure(ladder_rows)

    (Path(cfg.reports_dir) / "error_analysis.md").write_text(error_analysis_markdown(analysis))

    # calibration of the selected model: temperature fitted on val, ECE on test
    device = torch.device("cpu")
    tokenizer = load_tokenizer(cfg.model_name)
    selected_model = build_nn_model(cfg, len(labels))
    selected_model = load_nn_state_dict(selected_model, selected_path, device)
    val_tok = tokenize_dataset(val_ds, tokenizer, cfg.max_length)
    test_tok = tokenize_dataset(test_ds, tokenizer, cfg.max_length)
    cal = calibration_report(selected_model, val_tok, test_tok, device, cfg.batch_size)

    builder = ReportBuilder(title="04 · NLP multi-class classification (AG News)")
    for run in runs:
        builder.add_run(run)
    builder.build(cfg.reports_dir, figures=figures)
    for name, fig in figures.items():
        save_json(fig, Path(cfg.reports_dir) / "figures" / f"{name}.json")

    # Preserve prior analysis across derived-artifact regeneration, then
    # refresh seed-variance and calibration blocks (not model runs).
    analysis_block = _write_analysis_block(metrics_path, previous_analysis, cal)

    result = {run.name: {m.name: m.value for m in run.metrics} for run in runs}
    result["analysis"] = analysis_block
    return result


def _load_study_from_json(study_path: Path) -> Any | None:
    """Rebuild an in-memory Optuna study from the persisted summary.

    Re-creating a study and enqueueing the recorded trials lets the Optuna
    plotting helpers work without keeping the original study object around.
    """
    try:
        import optuna
        from optuna.distributions import FloatDistribution, IntDistribution

        raw = json.loads(study_path.read_text())
        study = optuna.create_study(direction="maximize")
        for t in raw["trials"]:
            params = dict(t["params"])
            distributions = {
                "learning_rate": FloatDistribution(1e-5, 5e-5, log=True),
                "warmup_ratio": FloatDistribution(0.0, 0.2),
                "weight_decay": FloatDistribution(0.0, 0.1),
                "epochs": IntDistribution(2, 4),
            }
            state = (
                optuna.trial.TrialState.COMPLETE
                if t["state"] == "COMPLETE"
                else optuna.trial.TrialState.PRUNED
            )
            study.add_trial(
                optuna.trial.create_trial(
                    params=params,
                    distributions=distributions,
                    values=[t["value"]] if t["value"] is not None else None,
                    state=state,
                )
            )
        return study
    except Exception as exc:  # broad: study rebuild is best-effort; figure optional (logged)
        logger.warning("could not rebuild HPO study for figures: %s", exc)
        return None


def load_tokenizer(model_name: str) -> Any:
    """Load a HF tokenizer lazily so importing this module stays fast/offline.

    transformers' tokenizer classes are only partially typed; the training loop
    treats the tokenizer as a callable, so ``Any`` is honest here.
    """
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(model_name)
