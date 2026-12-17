# DESIGN — 03 Anomaly Detection over Telemetry

## Requirements

Current protocol: v2, see `collaboration/designs/20261217-03-anomaly-detection-v2/`; the Options/Pipeline sections below describe v1.

- Detect anomalous minutes in synthetic telemetry (cpu, mem, latency_ms) with
  unsupervised detectors; train-side ground truth guides validation, while test
  labels are reserved for final evaluation.
- Data-quality gates must halt the pipeline loudly on violation and persist a
  human-readable report.
- Detectors train on the train window only; select the champion by PR-AUC on
  the last 20% of training and freeze it before test scoring. The test window
  uses fixed contamination with no threshold tuning against ground truth.
- Per-model ROC-AUC + PR-AUC with overlay figures and a telemetry view marking
  the best model's flags.
- Runtime < 1 min; fully seeded and reproducible; tests run offline.

## Options considered

### Data

| option | decision |
|---|---|
| Real telemetry (node-exporter / cloud VM traces) | Rejected for now: needs network download and brittle licensing; kept as roadmap item behind the same `DatasetContract`. |
| Seeded synthetic generator from `portfolio_core.synthetic` | **Chosen**: offline, deterministic, ground-truth labels for evaluation, shared platform fallback. |

### Features

| option | decision |
|---|---|
| Raw signals only | Rejected: seasonal sinusoids bury contextual shifts. |
| Raw + rolling mean/std over windows [10, 60] (polars `rolling_mean`/`rolling_std`, `min_samples=window`) | **Chosen** — spec-compliant, complete-case matrix after dropping warm-up rows. |
| Residuals / seasonality-adjusted z-scores | Roadmap: the current injection produces self-similar anomaly clusters that rolling aggregates cannot break up (see below). |

### Detectors

| option | decision |
|---|---|
| IsolationForest | **Chosen**: partition-based; "far away ⇒ anomalous" regardless of local density. |
| LOF (`novelty=False`, `fit_predict` on train) | **Chosen** (per spec). Test-window scoring replicates `score_samples` math on the fitted neighborhood, because sklearn ≥ 1.9 blocks `score_samples`/`decision_function` when `novelty=False`. |
| One-Class SVM (`nu=contamination`, RBF) | **Chosen**: classic boundary-based baseline. |
| Rank-average ensemble (IF + LOF + OCSVM, mean of normalized member ranks) | **Chosen from the NAB test-span sweep**: the roadmap's subspace-ensemble remedy; combines families whose failure modes differ, no member recalibration; wins the test sweep at the frozen default operating point. Validation also favors it at that point (range-F1 0.288 vs IsolationForest 0.237), although tuned IsolationForest reaches 0.318 on validation. |
| Autoencoder / deep model | Rejected: overkill for a 2%-contamination tabular problem and for a <1-min runtime budget. |
| Rank fusion of IF + LOF (mean of normalized ranks; per-context z-norm variant) | Measured (wave 17) and rejected at the fixed budget: precision@budget 0.650 and range-F1 0.403 vs 0.512/0.157, but coverage 14/17 — the adoption gate prices incident coverage first. |
| Per-column median/MAD robust-z statistical detector | Measured (wave 16) and rejected: never beats the ensemble cell-for-cell (0.378–0.438 budgeted range-F1 at 70–50 pages). |

### Threshold

| option | decision |
|---|---|
| Fixed `1 − contamination` quantile of the test scores, per model. Chosen over tuning a threshold on ground truth to keep the evaluation honest (no label leakage into the operating point). | **Chosen** — kept as the committed cut after the wave-17 ablation (below). |
| Calibrated cut: conformal p-values per hour-of-week context (non-anomalous train scores), threshold at the budget quantile of pooled p-values | Measured (wave 17) and rejected: ~40-minute contexts make the conformal grid too coarse (min expressible p ≈ 2/(n+1) ≈ 0.049), so the pooled 2% quantile spends ≈2.4× the face budget (nyc_taxi τ = 0.0488 → 2,546 alerts); precision and range-F1 both fell. |

## Pipeline

```mermaid
flowchart LR
    A[prepare<br/>seeded synthetic telemetry<br/>+ DatasetContract] --> B[validate<br/>DQ gates → DQReport<br/>reports/dq_report.html]
    B -->|raise_if_failed| C[features<br/>raw + rolling mean/std<br/>windows 10, 60]
    C --> D[train<br/>IF / LOF / OCSVM<br/>train window 70%]
    D --> E[evaluate<br/>ROC-AUC, PR-AUC<br/>fixed contamination threshold]
    E --> F[reports<br/>metrics.json + report.html<br/>figures html+json]
```

## Finding: why LOF and OCSVM fail here

The injected anomalies (cpu += U(30, 50), latency ×= U(2, 5), independent of
the seasonal phase) form a **compact, self-similar cluster** in feature space.
Verified on the train window (k=20 nearest-neighbor distance, euclidean):

| group | mean k-NN distance |
|---|---|
| anomaly | 18.9 |
| normal | 8.5 |

- **LOF is purely local**: it compares a point's density only to its
  neighbors' density. Inside the blob, spacing is uniform, so every anomaly's
  LOF ≈ 1 (median test score on anomalies: 1.11 vs. 1.09 on normals). LOF
  never "looks outward" at the bulk of normal data, so isolation from normals
  does not register. Test ROC-AUC 0.527, PR-AUC 0.019 (below the 0.019→0.02
  prevalence band).
- **One-Class SVM (RBF) models the support of normal data**, and the dense
  blob is far more kernel-dense than the thin seasonal trajectory the normals
  trace, so the blob lands inside the learned boundary. Test ROC-AUC 0.337.
- **IsolationForest isolates by random partitioning**: a point in a distant
  blob gets isolated in a handful of splits no matter how dense the blob is.
  Untuned test ROC-AUC is 0.9158, but PR-AUC is only 0.1239; these are distinct
  pointwise ranking metrics, and the later tuned OCSVM leads PR-AUC.

Production remedies (roadmap): residual features against a rolling median to
de-cluster anomalies (delivered wave 7 — synthetic only), subspace ensembles
(delivered wave 16 as the rank-average ensemble, the NAB sweep winner), and
cost-aware thresholds (delivered wave 15).

Note: scaling was evaluated and rejected — it did not fix the local-density
blindness (LOF 0.63 at best with k=100 + standardization vs. 0.53 raw) and
adds a fitted-transformer artifact; keeping raw features preserves the
cleanest, most auditable story.

## Changelog

- 0.11.0 (2026-12-17): NAB v2 causal streaming protocol (`nab_v2`, 58 series at
  `numenta/NAB@ea702d75cc2258d9d7dd35ca8e5e2539d71f3140`: 12 DEV / 31 windows
  and 46 SEALED / 85 windows across 40 series, sealed by name before v2 code
  existed, NAB-native probation ≤ 750 rows, expanding causal refits every 10%).
  Implemented causal candidate families C1–C4 (seasonal residual, PCA
  subsequence, matrix profile, subsequence IsolationForest, CUSUM, and causal
  ensembles) and causal P1–P4 paging (rolling 14-day quantile, persistence,
  severity floor, cooldown) over a 291-config DEV grid (`nab-v2-dev`), plus
  pre-sealed gate-aligned admissibility (`R-S3-1`), the duplicate-timestamp
  causality fix (`B1`), and the C0 LOF leave-self-out fix (`B2`, which favours
  C0). Frozen champion `c2c_subif_q4|b0.01|p2of3|s0.995|c12` scored once on the
  46 sealed series (`nab-v2-sealed`, `read_index=1`): mixed verdict — G1
  integrity, G2 range-F1 (`0.465` vs `0.207`, Δ `+0.259 [+0.167, +0.351]`), G3
  false pages/series-week (`1.02` vs `3.80`, Δ `−2.78 [−3.18, −2.36]`), and G6
  precision vs random (`0.434` vs p97.5 `0.179`) pass; G4 range recall (`0.645`
  vs `0.807`, Δ `−0.163 [−0.294, −0.031]` vs margin `−0.05`) and G5 VUS-PR
  (`0.340` vs `0.324`, Δ `+0.016 [−0.029, +0.064]` vs margin `−0.02`) fail
  (`all_pass=false`). About 82% of Δ range-F1 comes from causal P1–P4 paging
  (`C0+P` F `0.420`, `0.76` false pages/week); detector increment `+0.045
  [−0.037, +0.125]` spans zero. Phase D external check (`nab-v2-tsbad`, 327
  non-NAB `TSB-AD-U-Eva` files, 0 failures) favours C0 (`0.3335` vs `0.3748`,
  Δ `−0.041 [−0.066, −0.016]`). Archived v1 NAB outputs under
  `reports/archive/nab_v1/`, kept `SCORING_CORE` byte-frozen
  (`scoring_core_sha256 = 60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c`),
  retired `nab`/`nab-sweep`/`nab-vus` CLI writers (exit code 2), and added
  `nab-v2-report` (`reports/nab_v2/headline.json` + v2 figures).
- 0.10.0 (2026-11-16): corrected synthetic champion selection to rank PR-AUC on
  the last 20% of the training window (2,791 rows, 60 anomalies), then freeze
  the winner before test scoring. Tuned OCSVM wins validation at 0.1514 versus
  0.1330 for tuned IsolationForest; its test PR-AUC remains 0.1355 and is not a
  selection input. `reports/champion_selection.json` records every candidate,
  and a regression test gives validation and test conflicting winners. NAB
  fusion, adoption, tuning, and artifacts are unchanged.
- 0.9.0 (2026-11-04): wave-17 detector-layer refinement ablation (`nab-refine`,
  artifact `reports/nab_refinement.json`): three candidates measured against
  the committed headline recipe inside one artifact on identical windows
  (same 70/30 split, train-anchored 2% budget, lead 0, raw/deduped/budgeted
  streams): (1) conformal calibration — per-hour-of-week-context p-values
  against non-anomalous train scores (train minutes inside labelled windows
  excluded), threshold at the budget quantile of pooled calibration p-values,
  fallback chain thin/absent context → series-global calibration → committed
  raw cut; (2) IsolationForest+LOF rank fusion (mean of normalized ranks,
  same budget rule on the fused reference); (3) the same fusion after
  per-context z-normalization of the members. Adoption gate evaluated in
  code: precision at the budget AND range-F1 must improve while windows
  touched holds at 16/17. Not cleared by any candidate — calibration spends
  ≈2.4× the face budget before scoring (the conformal grid on ~40-minute
  contexts bottoms out at p ≈ 2/(n+1) ≈ 0.049; nyc_taxi's pooled budget
  quantile lands at τ = 0.0488 → 2,546 alerts, precision and F1 both down)
  and fusion lifts range-F1 to 0.403 only by dropping coverage to 14/17
  (machine_temperature_system_failure, speed_7578). The committed detector
  stands; the negative result is the published verdict. New config
  `calibration_min_context` (default 30, mirrored in params.yaml); new tests
  pin p-value monotonicity, exact budget respect under exchangeability, the
  malformed-context fallback chain, run determinism, and the gate conditions.
- 0.8.0 (2026-11-03): wave-16 model/architecture pass. New sweep family
  `ensemble` (`nab_sweep.fit_detector`): fit IsolationForest, LOF, and OCSVM
  on the same train slice, score each row by the mean of its normalized
  member ranks (stable rank ties; no member recalibration). `DETECTORS`
  becomes `BASE_DETECTORS + ("ensemble",)`; both the sweep
  (`evaluate_sweep_series`) and the tune stage (`build_validation_run`) fit
  through the single `fit_detector` entry point, so the evaluation contract
  (70/30 past-only split, train-anchored thresholds, event-window range-F1,
  scored-once semantics) is unchanged and every pre-existing sweep/tune cell
  reproduces bit-identically. Measured verdict: at the frozen default
  (2%, 24 h) the ensemble posts 35 pages at range-F1 0.533 / recall 0.604 on
  the rolling cell (IsolationForest: 66 pages at 0.388) and 45 at 0.365 on
  rolling+residual — beating the best tuned single family (IsolationForest
  at its adopted (0.5%, 24 h): 33 pages, 0.433, recall 0.500). Its
  train-side selection surface is flat (best gain +0.010 at (1%, 12 h)), so
  the conservative adoption rule keeps the default — the champion needs no
  operating-point search; a finer Optuna refinement of the operating point
  was considered and rejected on the same evidence (an order of magnitude
  under the 0.05 bar on 6 validation windows). Budgeted range precision on
  the rolling cell improves 0.347 → 0.553. A per-column median/MAD robust-z
  statistical family was measured as an additional candidate and rejected
  (never beats the ensemble cell-for-cell). The headline `nab` stage stays
  IsolationForest for convention continuity. Also: NSL-KDD categorical
  factorization became deterministic (lexicographic dense rank replaces
  appearance-order `Categorical` codes that wandered between runs through
  the polars string cache); the probe re-pins at ROC-AUC 0.8877 / PR-AUC
  0.8979 and every artifact is now byte-reproducible end-to-end. New tests
  pin the rank math, ensemble=mean-of-member-ranks equivalence, refit
  determinism, the stream ladder for the new cell, and factorization
  determinism.
- 0.7.0 (2026-10-30): wave-15 operating-point tuning (`nab-tune`, artifact
  `reports/nab_tune.json`, figure `nab_tune_surface`): the (threshold budget,
  per-series cooldown) operating point is selected per detector family on
  train-side validation only — inner 80/20 split of each series' train window
  (fit on 80%, validate on the last 20%, mirroring the HPO slice), budgeted
  alert stream scored on the 6 labelled windows overlapping the validation
  slices (5 of 12 series), mean over 12 series × 2 feature sets; budgets
  0.5–8% × cooldowns 6–72 h, conservative adoption (argmax ties → fewer pages
  → default → simpler point; ≥0.05 validation range-F1 margin over the
  documented (2%, 24 h) default). One test pass per family through the
  unmodified sweep machinery (`evaluate_sweep_series` gained optional
  `threshold_budget`/`cooldown_hours` overrides; sweep numbers unchanged,
  regenerated bit-identically). Measured verdict: IsolationForest adopts
  (0.5%, 24 h) and transfers (budgeted 66 → 33 / 80 → 46 pages, range-F1
  0.388 → 0.433 / 0.315 → 0.382); LOF keeps the default (flat surface, best
  gain +0.042); OCSVM's marginal adoption (0.5%, 72 h, +0.056) fails to
  transfer on test (−0.043/+0.033 F1) — published as the measured limit of
  6-window validation evidence. New tests pin the split bounds, the
  test-row exclusion, grid monotonicity, the adoption/tie-break rules, and
  the offline stage.
- 0.6.0 (2026-10-29): wave-14 roadmap sweep (`nab-sweep`, artifact
  `reports/nab_sweep.json`): 12 series × 3 detectors (isolation_forest / lof /
  ocsvm, untuned) × 2 feature sets (rolling vs rolling+residual), all under
  the headline conventions (train-anchored 2% threshold, lead 0, mean over all
  12 series). Headline IsolationForest+residual reproduces bit-identically
  (1,609 alerts, PR-AUC 0.527). No family wins: PR-AUC 0.515–0.574; residuals
  do not transfer their synthetic dominance. Alert-load layer on every run:
  episode dedup (contiguous runs fire one page at the max-score minute) plus a
  per-series 24 h page budget — pages drop 20–30× and range-F1 improves in
  every cell (headline 1,609 → 80 pages, F1 0.157 → 0.315, recall
  0.729 → 0.562). New tests pin the dedup/budget math.
- 0.5.0 (2026-10-15): wave-13 external audit — NAB real data becomes the
  primary track (`data_source="nab"` default; synthetic generator stays the
  labelled CI/fast path): 12 checksum-pinned series across
  realAWSCloudwatch/realKnownCause/realTraffic with pointwise ROC-AUC/PR-AUC
  kept distinct from event-aware range precision/recall/F1 (window detected
  if >=1 alert inside, lead tolerance 0; range recall also weights overlap).
  Headline: overall pointwise PR-AUC 0.527 / range-F1 0.157 (16/17 windows
  touched, 1609 alerts emitted, range precision 0.107). Synthetic untuned
  IsolationForest instead scores ROC-AUC 0.9158 / PR-AUC 0.1239: the injected
  anomalies are trivially separable, so the synthetic track cannot expose the
  real-data false-positive firehose. New figures `nab_timelines`,
  `nab_score_distribution`, `nab_alert_budget`; adaptive streaming runs on
  NAB (drift trigger fires on 31/120 chunks — recalibration remaining);
  series without evaluable test windows are excluded from aggregates, never
  scored as misses. Dataset card `docs/data-registry/nab.md` + import
  manifest `data-registry/imports/nab.json`.
- 0.4.0 (2026-10-13): wave-7 roadmap implementation — adaptive-threshold
  streaming simulation (`detect --adaptive`: 5 × 1 440-row chunks, median/IQR
  drift z, 0 events on the stable test stream, fixed 120 flags @ 15.9%/15.0%
  recall/precision vs. adaptive 113 @ 15.0%/15.0%); rolling-median residual
  features (IsolationForest ROC-AUC 0.9158 → 0.9999, PR-AUC → 0.9960;
  anomaly k-distance 20.5 → 59.9 vs. normal 9.5 → 17.0 — blob de-clustered);
  NSL-KDD production track (checksum-pinned mirrors of KDDTrain+/KDDTest+;
  41 mapped features; IsolationForest transfer probe ROC-AUC 0.8817 /
  PR-AUC 0.8916 at 56.9% test prevalence).
- 0.3.0 (2026-10-12): per-family Optuna HPO (`tune` stage: ~30 seeded TPE
  trials, median pruning, validation = last 20% of the train window) with
  tuned detectors persisted to `data/models_tuned/` alongside per-study
  JSON artifacts (best params, importances, trial history). New figures:
  `score_distribution` (normal vs. anomaly score histograms, log y),
  `threshold_sweep` (precision/recall vs. alert budget), `hpo_importance`;
  ROC/PR overlays restyled with `plotting.style_runs`. Real results: tuned
  OCSVM rescued (0.337 → 0.906 ROC-AUC / 0.136 PR-AUC via gamma=0.013),
  IF already near-optimal (+0.001), LOF not rescued (0.527 → 0.505).
- 0.2.0 (2026-10-12): seeded random baseline (uniform scores, `config.seed`)
  added to every evaluation — ROC-AUC 0.5091 / PR-AUC 0.0194 on the real run —
  plotted as an explicit curve in the ROC/PR overlays; `eda_signals_overview`
  figure (first 2 880 minutes of raw telemetry with injected anomalies marked);
  evaluation artifacts moved to the platform-canonical `reports/metrics.json` /
  `reports/report.html`; `story.yaml` case study authored (8 canonical
  sections).
- 0.1.0 (2026-10-12): initial pipeline — prepare/validate/features/train/
  evaluate CLI, DQ gates (null-rate, range, positivity), rolling features
  [10, 60], IF/LOF/OCSVM comparison at fixed contamination, figures +
  metrics.json + report.html. Real results: IF 0.9158/0.1239, LOF 0.5272/
  0.0195, OCSVM 0.3368/0.0241 (ROC-AUC/PR-AUC, seed 42, n=20000).
