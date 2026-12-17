"""Typer CLI for the anomaly-detection pipeline.

Commands mirror the DVC stages: prepare → validate → features → train →
tune → evaluate, plus the NAB analyses, ``dq-report``, and ``all``.
"""

import polars as pl
import typer
from portfolio_core.logging import get_logger

from anomaly_detection.config import PROJECT_ROOT, AnomalyConfig
from anomaly_detection.data import load_raw, prepare
from anomaly_detection.evaluate import run_evaluation
from anomaly_detection.features import build_features, load_features, save_features
from anomaly_detection.hpo import tune_all
from anomaly_detection.model import feature_matrix, fit_models, save_models, split_train_test
from anomaly_detection.nab import run_nab
from anomaly_detection.nsl import run_nsl_probe
from anomaly_detection.probes import run_residual_probe
from anomaly_detection.stream import run_detection
from anomaly_detection.validate import validate as run_validation

logger = get_logger(__name__)
app = typer.Typer(help="Anomaly Detection over Telemetry — pipeline CLI", add_completion=False)

PARAMS_PATH = PROJECT_ROOT / "params.yaml"


def get_config() -> AnomalyConfig:
    """Build the config from params.yaml when present, else defaults."""
    if PARAMS_PATH.exists():
        import yaml  # type: ignore[import-untyped]

        params = yaml.safe_load(PARAMS_PATH.read_text()) or {}
        return AnomalyConfig(**params)
    return AnomalyConfig()


def _require_raw(config: AnomalyConfig) -> pl.DataFrame:
    """Load the raw frame, preparing it first if the artifact is missing."""
    if not config.raw_path.exists():
        logger.info("raw data missing; running prepare first")
        prepare(config)
    return load_raw(config)


@app.command("prepare")
def prepare_data() -> None:
    """Generate seeded synthetic telemetry and register the dataset contract."""
    config = get_config()
    df = prepare(config)
    typer.echo(f"prepared {df.height} rows -> {config.raw_path}")


@app.command()
def validate() -> None:
    """Run DQ gates on the raw telemetry; fails loudly on any violation."""
    config = get_config()
    report = run_validation(_require_raw(config), config)
    typer.echo(f"DQ gates passed: {len(report.checks)} checks -> {config.dq_report_path}")


@app.command("dq-report")
def dq_report() -> None:
    """Re-run DQ gates and render the standalone HTML DQ report."""
    config = get_config()
    report = run_validation(_require_raw(config), config)
    typer.echo(f"DQ report -> {config.dq_report_path} (passed={report.passed})")


@app.command()
def features() -> None:
    """Build rolling-aggregate features from the raw telemetry."""
    config = get_config()
    df = build_features(_require_raw(config), config.windows)
    save_features(df, config)
    typer.echo(f"features: {df.height} rows -> {config.features_path}")


@app.command()
def train() -> None:
    """Fit the configured detectors on the train window only."""
    config = get_config()
    df = load_features(config)
    train_df, _ = split_train_test(df, config.train_frac)
    fitted = fit_models(feature_matrix(train_df, config), config)
    save_models(fitted, config)
    typer.echo(f"trained {len(fitted)} models -> {config.models_dir}")


@app.command()
def tune() -> None:
    """HPO (Optuna, seeded TPE) per family on a validation slice of the train window."""
    config = get_config()
    df = load_features(config)
    train_df, _ = split_train_test(df, config.train_frac)
    x_train = feature_matrix(train_df, config)
    y_train = train_df["is_anomaly"].to_numpy().astype(int)
    tuned = tune_all(config, x_train, y_train)
    typer.echo(f"tuned {len(tuned)} detectors -> {config.tuned_models_dir}")


@app.command()
def evaluate() -> None:
    """Score detectors on the test window; write metrics, report, and figures."""
    config = get_config()
    metrics, report_path = run_evaluation(config)
    for name, values in metrics.items():
        typer.echo(f"{name}: " + ", ".join(f"{k}={v:.4f}" for k, v in values.items()))
    typer.echo(f"report -> {report_path}")


@app.command()
def detect(
    adaptive: bool = typer.Option(True, "--adaptive/--fixed", help="Adaptive vs. fixed threshold."),
    chunk_rows: int = typer.Option(
        1440, "--chunk-rows", help="Stream chunk size in rows (1440 = 24h)."
    ),
    drift_z: float = typer.Option(
        1.0, "--drift-z", help="Drift z-score trigger (median shift in IQRs)."
    ),
) -> None:
    """Simulate streaming detection over the test window; compare thresholds."""
    config = get_config()
    result = run_detection(config, adaptive=adaptive, chunk_rows=chunk_rows, drift_z_max=drift_z)
    typer.echo(
        f"stream: {result['n_chunks']} chunks, {len(result.get('drift_events', []))} drift events; "
        f"fixed flags={result['fixed']['flags']} "
        + (
            f"adaptive flags={result['adaptive']['flags']}"
            if "adaptive" in result
            else "(fixed mode)"
        )
    )


@app.command()
def residuals() -> None:
    """Probe: do rolling-median residual features de-cluster the anomalies?"""
    config = get_config()
    result = run_residual_probe(config)
    typer.echo(
        f"residual probe: base AUC={result['base']['roc_auc']:.4f} -> "
        f"with residuals AUC={result['with_residuals']['roc_auc']:.4f} ({result['verdict']})"
    )


@app.command()
def nab() -> None:
    """NAB real-data primary track: 12 series, event-based metrics + figures."""
    config = get_config()
    result = run_nab(config)
    overall = result["overall"]
    detected, missed = overall["events_detected"], overall["events_missed"]
    typer.echo(
        f"NAB overall: PR-AUC={overall['pr_auc']:.3f} range-F1={overall['range_f1']:.3f} "
        f"({detected}/{detected + missed} events, {overall['alerts_fired']} alerts)"
    )


@app.command("nab-sweep")
def nab_sweep() -> None:
    """NAB detector-family x feature-set sweep + dedup/per-series budget metrics."""
    config = get_config()
    from anomaly_detection.nab_sweep import run_nab_sweep

    result = run_nab_sweep(config)
    best = max(
        result["grid"].items(),
        key=lambda kv: kv[1]["overall"]["pr_auc"] or 0.0,
    )
    st = best[1]["overall"]["streams"]
    typer.echo(
        f"NAB sweep: best pointwise config {best[0]} "
        f"(PR-AUC={best[1]['overall']['pr_auc']:.3f}); alert load raw "
        f"{st['raw']['alerts_fired']} -> budgeted {st['budgeted']['alerts_fired']} "
        f"(recall {st['raw']['range_recall']:.3f} -> {st['budgeted']['range_recall']:.3f})"
    )


@app.command("nab-tune")
def nab_tune() -> None:
    """Select per-family (threshold budget, cooldown) on train-side validation;
    score the NAB test window once per adopted operating point."""
    config = get_config()
    from anomaly_detection.nab_tune import run_nab_tune

    result = run_nab_tune(config)
    for detector, sel in result["selection"]["families"].items():
        typer.echo(
            f"{detector}: budget={sel['budget']:.3f} cooldown={sel['cooldown_hours']:.0f}h "
            f"adopted={sel['adopted']} "
            f"(val range-F1 {sel['val_range_f1']:.3f} vs default {sel['val_range_f1_default']:.3f})"
        )
    vs = result["vs_default_sweep_budgeted"]
    if vs.get("available"):
        for cell, row in vs["cells"].items():
            typer.echo(
                f"{cell}: budgeted alerts {row['default_budgeted']['alerts_fired']} -> "
                f"{row['tuned_budgeted']['alerts_fired']} "
                f"(range-F1 {row['default_budgeted']['range_f1']:.3f} -> "
                f"{row['tuned_budgeted']['range_f1']:.3f})"
            )


@app.command("nab-refine")
def nab_refine() -> None:
    """Ablate detector-layer refinements (context calibration, rank fusion) at
    the fixed 2% budget; adopt only what clears the precision/F1/coverage gate."""
    config = get_config()
    from anomaly_detection.nab_refinement import BASELINE, CANDIDATES, run_nab_refinement

    result = run_nab_refinement(config)
    for candidate in CANDIDATES:
        overall = result["candidates"][candidate]["overall"]
        detected, missed = overall["events_detected"], overall["events_missed"]
        typer.echo(
            f"{candidate}: raw {overall['streams']['raw']['alerts_fired']} alerts, "
            f"precision@budget {overall['precision_at_budget']:.3f}, "
            f"range-F1 {overall['range_f1']:.3f} ({detected}/{detected + missed} events)"
        )
    typer.echo(f"adoption: {result['adoption']['verdict']} (baseline: {BASELINE})")


@app.command("nab-page-analysis")
def nab_page_analysis() -> None:
    """Derive pooled page shares and their figure from the committed NAB sweep."""
    from anomaly_detection.nab_page_analysis import (
        write_analysis,
        write_ensemble_bootstrap,
        write_figure,
    )

    shares = write_analysis()
    write_figure(shares)
    write_ensemble_bootstrap()
    typer.echo(
        "NAB page analysis: reports/nab_page_analysis.json + nab_page_shares figure "
        "+ nab_ensemble_bootstrap.json"
    )


@app.command("nab-official")
def nab_official() -> None:
    """Official NAB score (vendored scorer) on the 9 evaluable series, 3 profiles."""
    config = get_config()
    from anomaly_detection.nab_official import run_nab_official

    result = run_nab_official(config)
    for name, profile in result["profiles"].items():
        typer.echo(
            f"NAB official {name}: score {profile['score']:.2f} "
            f"(null {result['sanity']['null'][name]:.1f}, "
            f"perfect {result['sanity']['perfect'][name]:.1f})"
        )


@app.command("nab-vus")
def nab_vus() -> None:
    """VUS-PR (Paparrizos et al. 2022, reimplemented) + seasonal-naive baseline on NAB."""
    config = get_config()
    from anomaly_detection.nab_vus import run_nab_vus

    result = run_nab_vus(config)
    for det, row in result["summary"].items():
        typer.echo(
            f"{det}: VUS-PR={row['vus_pr_mean_9_scored']:.3f} | "
            f"budgeted pages={row['budgeted_pages_total_12']} | "
            f"range-F1(12/9)={row['budgeted_range_f1_mean_12']:.3f}/"
            f"{row['budgeted_range_f1_mean_9_scored']:.3f}"
        )


@app.command("nab-v2-seal")
def nab_v2_seal() -> None:
    """Seal the 58-series NAB v2 DEV/SEALED split manifest and checksum sidecar."""
    from datetime import UTC, datetime

    from portfolio_core.io import sha256_of

    from anomaly_detection.nab_corpus import seal_split

    config = get_config()
    manifest = seal_split(config, datetime.now(UTC))
    digest = sha256_of(config.nab_v2_split_path)
    dev = manifest["counts"]["dev"]
    sealed = manifest["counts"]["sealed"]
    typer.echo(
        f"sealed nab_v2 split -> {config.nab_v2_split_path} (sha256={digest})\n"
        f"DEV:    series={dev['series']} with_windows={dev['series_with_windows']} "
        f"windows={dev['windows_total']} kept={dev['windows_kept']} "
        f"clipped={dev['windows_clipped']} dropped={dev['windows_dropped']}\n"
        f"SEALED: series={sealed['series']} with_windows={sealed['series_with_windows']} "
        f"windows={sealed['windows_total']} kept={sealed['windows_kept']} "
        f"clipped={sealed['windows_clipped']} dropped={sealed['windows_dropped']}"
    )


def _validate_n_jobs(value: int | None, default: int) -> int:
    resolved = default if value is None else int(value)
    if not 1 <= resolved <= 8:
        raise typer.BadParameter(f"--n-jobs must be between 1 and 8 (P14 guard), got {resolved}")
    return resolved


@app.command("nab-v2-dev")
def nab_v2_dev(
    n_jobs: int | None = typer.Option(
        None,
        "--n-jobs",
        help="Parallel worker count (1..8; defaults to config.nab_v2.n_jobs).",
    ),
) -> None:
    """Run NAB v2 DEV grid selection (291 configs, 12 DEV series) and freeze champion manifest."""
    from anomaly_detection.nab_v2_select import GitProbe, run_nab_v2_dev

    config = get_config()
    jobs = _validate_n_jobs(n_jobs, config.nab_v2.n_jobs)
    result = run_nab_v2_dev(config, n_jobs=jobs, git=GitProbe())
    champ = result["champion_aggregate"]
    c0 = result["c0_aggregate"]
    champ_f = "None" if champ is None else f"{champ['F']:.4f}"
    champ_fp = "None" if champ is None else f"{champ['FP_per_week']:.3f}"
    typer.echo(
        f"nab-v2-dev complete ({result['runtime_s']:.1f}s): "
        f"champion={result['champion_config_id']} "
        f"F={champ_f} (C0={c0['F']:.4f}) FP/wk={champ_fp} "
        f"(C0={c0['FP_per_week']:.3f}) G0={result['g0']['pass']} r12={result['r12_flags']}"
    )


@app.command("nab-v2-sealed")
def nab_v2_sealed(
    disclosed_reread: str | None = typer.Option(
        None,
        "--disclosed-reread",
        help="Disclosed reason required if a prior sealed read already exists (R3).",
    ),
    n_jobs: int | None = typer.Option(
        None,
        "--n-jobs",
        help="Parallel worker count (1..8; defaults to config.nab_v2.n_jobs).",
    ),
) -> None:
    """Execute the single guarded NAB v2 sealed read on all 46 SEALED series (G1-G6)."""
    from anomaly_detection.nab_v2_sealed import GitProbe, run_nab_v2_sealed

    config = get_config()
    jobs = _validate_n_jobs(n_jobs, config.nab_v2.n_jobs)
    verdict = run_nab_v2_sealed(config, reread_reason=disclosed_reread, n_jobs=jobs, git=GitProbe())
    gate_str = " ".join(
        f"{g}={'PASS' if verdict['gates'][g]['pass'] else 'FAIL'}"
        for g in ("G1", "G2", "G3", "G4", "G5", "G6")
    )
    typer.echo(
        f"nab-v2-sealed read #{verdict['read_index']}: {gate_str} | "
        f"all_pass={verdict['all_pass']} headline_claim={verdict['headline_claim']}"
    )


@app.command("nab-v2-tsbad")
def nab_v2_tsbad(
    prepare: bool = typer.Option(
        False,
        "--prepare",
        help="Download TSB-AD-U.zip and build manifests/tsbad_u_eva.json (327 non-NAB files).",
    ),
    n_jobs: int | None = typer.Option(
        None,
        "--n-jobs",
        help="Parallel worker count (1..8; defaults to config.nab_v2.n_jobs).",
    ),
) -> None:
    """Phase D external check on TSB-AD-U-Eva (327 non-NAB files, single guarded read)."""
    config = get_config()
    jobs = _validate_n_jobs(n_jobs, config.nab_v2.n_jobs)
    from anomaly_detection.nab_v2_tsbad import (  # type: ignore[import-not-found]
        prepare_tsbad_manifest,
        run_nab_v2_tsbad,
    )

    if prepare:
        manifest = prepare_tsbad_manifest(config)
        typer.echo(f"prepared TSB-AD manifest: {len(manifest['files'])} non-NAB files")
        return
    result = run_nab_v2_tsbad(config, n_jobs=jobs)
    typer.echo(
        f"nab-v2-tsbad complete: n={result['n_files']} "
        f"champion VUS-PR={result['champion_mean_vus_pr']:.4f} "
        f"C0 VUS-PR={result['c0_mean_vus_pr']:.4f}"
    )


@app.command("nab-v2-report")
def nab_v2_report() -> None:
    """Build reports/nab_v2/headline.json and v2 figures from committed artifacts only."""
    config = get_config()
    from anomaly_detection.nab_v2_report import (  # type: ignore[import-not-found]
        run_nab_v2_report,
    )

    result = run_nab_v2_report(config)
    typer.echo(
        f"nab-v2-report complete: headline_claim={result['headline_claim']} -> "
        f"{config.nab_v2_reports_path / 'headline.json'}"
    )


@app.command()
def nsl() -> None:
    """NSL-KDD production track: fetch, map, and run the transfer probe."""
    config = get_config()
    result = run_nsl_probe(config)
    typer.echo(
        f"NSL-KDD transfer probe: ROC-AUC={result['roc_auc']:.4f} "
        f"PR-AUC={result['pr_auc']:.4f} (test prevalence {result['test_anomaly_rate']:.1%})"
    )


@app.command()
def all() -> None:
    """Run the full pipeline incl. probes: prepare → validate → features →
    train → tune → evaluate → detect → residuals → nsl."""
    config = get_config()
    df = prepare(config)
    report = run_validation(df, config)
    typer.echo(f"DQ gates passed: {len(report.checks)} checks")
    feat = build_features(df, config.windows)
    save_features(feat, config)
    train_df, _ = split_train_test(feat, config.train_frac)
    x_train = feature_matrix(train_df, config)
    save_models(fit_models(x_train, config), config)
    tune_all(config, x_train, train_df["is_anomaly"].to_numpy().astype(int))
    metrics, report_path = run_evaluation(config)
    for name, values in metrics.items():
        typer.echo(f"{name}: " + ", ".join(f"{k}={v:.4f}" for k, v in values.items()))
    typer.echo(f"report -> {report_path}")
    detection = run_detection(config)
    typer.echo(
        f"stream: {len(detection['drift_events'])} drift events; "
        f"fixed flags={detection['fixed']['flags']} adaptive flags={detection['adaptive']['flags']}"
    )
    probe = run_residual_probe(config)
    typer.echo(
        f"residual probe: base AUC={probe['base']['roc_auc']:.4f} -> "
        f"with residuals AUC={probe['with_residuals']['roc_auc']:.4f} ({probe['verdict']})"
    )
    nsl_result = run_nsl_probe(config)
    typer.echo(
        f"NSL-KDD transfer probe: ROC-AUC={nsl_result['roc_auc']:.4f} "
        f"PR-AUC={nsl_result['pr_auc']:.4f}"
    )
    nab_result = run_nab(config)
    overall = nab_result["overall"]
    detected, missed = overall["events_detected"], overall["events_missed"]
    typer.echo(
        f"NAB overall: PR-AUC={overall['pr_auc']:.3f} range-F1={overall['range_f1']:.3f} "
        f"({detected}/{detected + missed} events, {overall['alerts_fired']} alerts)"
    )


if __name__ == "__main__":
    app()
