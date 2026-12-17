# NAB v1 Protocol Archive (`nab_v1`)

- **Protocol ID:** `nab_v1` (superseded on 2026-12-17)
- **Superseded by:** `reports/nab_v2/sealed_verdict.json` (and `reports/nab_v2/headline.json`) under protocol `nab_v2` (58 NAB series: 12 development, 46 sealed by name and scored once).

## Archived v1 headline numbers and source files

These numbers describe the superseded v1 protocol (12 NAB series, 70/30 per-series train/test split, 9 series with labelled windows in the scored test span, 17 windows) and are not comparable to `nab_v2` (different series count, split, probation, and causality rules):

| Claim | Value | Archived file |
|---|---|---|
| Raw IsolationForest alerts / range precision / pointwise PR-AUC | `1,609` alerts, `0.527` range precision (`95% CI [0.230, 0.811]`), `0.527` pointwise PR-AUC, `0.804` range-PR area, random `0.082` (recall `0.885`) | `reports/archive/nab_v1/nab_metrics.json` |
| Alert-load reduction (IsolationForest + rolling_residual) | `1,609` raw → `258` deduped → `80` budgeted pages (`66` pages on the rolling cell → `35` pages with rank-average ensemble at equal recall `0.604`) | `reports/archive/nab_v1/nab_sweep.json` |
| Budgeted page shares (rolling cell, 12 series pooled) | IF: `66` pages (`19` inside, `47` outside); Ensemble: `35` pages (`16` inside, `19` outside) | `reports/archive/nab_v1/nab_page_analysis.json` |
| Paired bootstrap (Ensemble − IF, rolling cell) | Δ pages `−31`, Δ range-F1 `0.388 → 0.533` (`+0.146`, `95% CI [+0.009, +0.291]`) | `reports/archive/nab_v1/nab_ensemble_bootstrap.json` |
| Official NAB score (v1, 9 partial series, test-span thresholds) | `51.45` standard / `49.81` reward low FP / `62.46` reward low FN | `reports/archive/nab_v1/nab_official_score.json` (`nab_official_scores.json` inputs) |
| Threshold-free VUS-PR (9 scored series) | Ensemble `0.575`, IF `0.559`, seasonal naive `0.363` (Δ vs naive `+0.212 [+0.162, +0.257]`; Ensemble − IF `+0.016 [−0.031, +0.054]`) | `reports/archive/nab_v1/nab_vus_pr.json` |
| Operating-point tuning (train-side validation) | `66 → 33` budgeted pages (IF), Δ range-F1 `+0.081` | `reports/archive/nab_v1/nab_tune.json` |
| Detector-layer refinement (conformal calibration, rank fusion) | Rejected: calibration `2,546` raw alerts; fusion `14/17` windows vs `16/17` baseline | `reports/archive/nab_v1/nab_refinement.json` |

## Causality and protocol defects (RC8–RC10)

The v1 protocol was superseded because its detector was selected on the same 12 series it was scored on and because three causality defects affected v1 scoring and alert generation:

- **RC8 (batch-relative ranks):** The v1 rank-average ensemble ranked each test timestamp against the entire test span, leaking future test-window scores into earlier timestamps. Under `nab_v2`, the causal comparator (`C0`) ranks each score against the past fit window only.
- **RC9 (argmax episode firing):** v1 deduplication fired an episode alert at the contiguous run's maximum-score timestamp, which is only known after the run ends. Under `nab_v2`, causal paging fires immediately when the persistence and severity rules are met.
- **RC10 (`>=` tie handling / flat plateaus):** Under `>=` comparisons, constant or tied scores can fire spurious bursts; `nab_v2` enforces strict `>` comparisons on rolling quantiles and validates bit-identity under prefix truncation (R10, including duplicate-timestamp blocks).

## CLI writer retirement (R8, S6-A1)

The `nab`, `nab-sweep`, and `nab-vus` CLI writers are retired (each exits with code `2`) because their modules (`nab.py`, `nab_sweep.py`, `nab_vus.py`) are frozen `SCORING_CORE` code hashed into `reports/nab_v2/champion_manifest.json` (`scoring_core_sha256 = 60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c`). The archived files in this directory are the immutable v1 record.

## Deferred v1/v2 frozen-code caveats

Per `04-review-results.md` §5.5, four minor non-blocking items in frozen code (`nab_stream.py:21` stale comment, `nab_v2_sealed.py:184` `g0.pass` truthiness check, `nab_sweep.py` omission from frozen `nab_v2_dev` deps in `dvc.yaml`, and `grouped_cv` 0/0 guard in `nab_v2_select.py`) were deliberately left untouched to preserve byte-identical frozen scoring code through S7.
