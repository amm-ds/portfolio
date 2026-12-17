# 03 — Anomaly Detection over Telemetry

Causal streaming anomaly detection and on-call paging over all 58 labelled
Numenta Anomaly Benchmark (NAB) series (12 development, 46 sealed by name and
scored once), paired with a 327-file external check on `TSB-AD-U-Eva` and a
seeded synthetic telemetry stream for offline CI plumbing.

The primary question is operational: do causal paging rules and subsequence
detectors cut false pages and raise event-aware range-F1 without losing
incident recall or ranking quality?

## Reproduce

```bash
# NAB v2 causal protocol (from the repository root)
uv run python -m anomaly_detection.cli nab-v2-seal              # seal 58-series DEV/SEALED manifest
uv run python -m anomaly_detection.cli nab-v2-dev --n-jobs 4    # 291-config DEV grid + champion freeze
uv run python -m anomaly_detection.cli nab-v2-sealed --n-jobs 4 # single guarded read (refuses after the single read)
uv run python -m anomaly_detection.cli nab-v2-tsbad --prepare   # prepare 327-file TSB-AD-U-Eva manifest
uv run python -m anomaly_detection.cli nab-v2-tsbad --n-jobs 4  # single guarded Phase D external check
uv run python -m anomaly_detection.cli nab-v2-report            # build headline.json + v2 Plotly figures

# synthetic CI plumbing pipeline
uv run python -m anomaly_detection.cli prepare
uv run python -m anomaly_detection.cli validate
uv run python -m anomaly_detection.cli features
uv run python -m anomaly_detection.cli train
uv run python -m anomaly_detection.cli tune
uv run python -m anomaly_detection.cli evaluate

# offline tests (all 400+ tests run without network)
uv run pytest projects/03-anomaly-detection -q
```

### v1 (archived)

The superseded v1 protocol outputs are archived under
[`reports/archive/nab_v1/`](reports/archive/nab_v1/README.md). The `nab`,
`nab-sweep`, and `nab-vus` CLI commands are **retired** (exit code 2) because
their writer modules (`nab.py`, `nab_sweep.py`, `nab_vus.py`) are frozen
`SCORING_CORE` code hashed into `reports/nab_v2/champion_manifest.json`.
Non-core v1 helpers (`nab-tune`, `nab-refine`, `nab-official`,
`nab-page-analysis`) remain re-pointed at `reports/archive/nab_v1/` and frozen
in `dvc.yaml`.

## Design

The v2 protocol seals all 58 NAB series (`numenta/NAB@ea702d75`) by name into
12 development series (31 windows, consumed in v1) and 46 sealed series (40
with 85 windows; 6 anomaly-free), using NAB-native probation (`min(floor(0.15 *
n), 750)` rows) and expanding causal refits every 10%. Candidate detectors
(seasonal residual, subsequence PCA, matrix profile, subsequence
IsolationForest, CUSUM, and causal ensembles) and causal paging rules (P1
14-day rolling quantile, P2 2-of-3 persistence, P3 99.5% severity floor, P4
12-hour cooldown) are selected on DEV alone under gate-aligned admissibility
(`R-S3-1`). Prefix bit-identity tests (144 scorer + 75 paging cases, including
duplicate-timestamp blocks) guard against lookahead. See [DESIGN.md](DESIGN.md)
for the full design record and v1 history.

## Results

### NAB v2 sealed read

**Verdict: mixed (4 of 6 pre-registered gates pass; G4 and G5 fail; no overall
improvement is claimed).** On the single guarded read of 46 sealed NAB series
([`reports/nab_v2/sealed_verdict.json`](reports/nab_v2/sealed_verdict.json),
[`reports/nab_v2/headline.json`](reports/nab_v2/headline.json)), causal paging
cuts false pages from **3.80** to **1.02** per series-week and lifts budgeted
range-F1 from **0.207** to **0.465** over `C0` (causal port of the v1 rank
ensemble). Range recall falls from **0.807** to **0.645** (failing G4) and
threshold-free VUS-PR is unchanged (**0.340** vs **0.324**, failing G5, median
per-series Δ **−0.020**). About **82%** of the range-F1 gain comes from causal
P1–P4 paging applied to `C0`'s unchanged scores (`C0+P`: range-F1 **0.420**,
**0.76** false pages/week); the subsequence detector's extra **+0.045**
(post-hoc 95% CI **−0.037 to +0.125**) is not distinguishable from zero.

| Gate | Metric (n) | Champion | C0 | Δ [95% CI] | Rule | Result |
|---|---|---:|---:|---|---|---|
| G1 | Integrity | — | — | order ok, 1 read | single read | Pass |
| G2 | Range-F1 (40) | 0.465 | 0.207 | +0.259 [+0.167, +0.351] | Δ > 0 ∧ lo > 0 | Pass |
| G3 | False pages / series-week (46) | 1.02 | 3.80 | −2.78 [−3.18, −2.36] | Δ ≤ 0 ∧ hi ≤ 0 | Pass |
| G4 | Range recall (40) | 0.645 | 0.807 | −0.163 [−0.294, −0.031] | lo ≥ −0.05 | Fail |
| G5 | VUS-PR (40) | 0.340 | 0.324 | +0.016 [−0.029, +0.064] | lo ≥ −0.02 | Fail |
| G6 | Range precision (40) | 0.434 | — | random p97.5 0.179 (mean 0.046) | > p97.5 | Pass |

| Sealed arm (46 series, 85 windows) | Range-F1 | Precision | Recall | False pages / wk | Pages (outside) | Windows | VUS-PR |
|---|---:|---:|---:|---:|---:|---:|---:|
| C0 (`c0_v1port`) | 0.207 | 0.124 | 0.807 | 3.80 | 678 (592) | 68/85 | 0.324 |
| C0+P (C0 scores, champion paging) | 0.420 | 0.381 | 0.596 | **0.76** | 184 (124) | 51/85 | 0.324 |
| **Champion** (`c2c_subif_q4`, P1–P4) | **0.465** | **0.434** | 0.645 | 1.02 | 196 (134) | 52/85 | **0.340** |
| B-IF (causal IsolationForest, v1 paging) | 0.311 | 0.220 | 0.808 | 2.94 | 499 (418) | 68/85 | 0.335 |
| B-SN (causal seasonal-naive, v1 paging) | 0.227 | 0.141 | **0.819** | 3.47 | 748 (645) | 71/85 | 0.219 |

- **Official NAB scorer v2 (variant a, 46 sealed series, frozen pages, not a
  scoreboard entry; `reports/nab_v2/nab_official_v2.json`):** Champion **48.46**
  standard / **40.13** reward low FP / **52.70** reward low FN (vs C0 38.98 /
  1.90 / 52.65; B-IF leads low-FN at 58.30; null 0.0, perfect 100.0).
- **Phase D external check (`reports/nab_v2/tsbad_external.json`, 327 non-NAB
  `TSB-AD-U-Eva` files, 0 failures):** Frozen champion mean VUS-PR **0.3335**
  vs `C0` **0.3748** (paired Δ **−0.041**, 95% CI **−0.066 to −0.016**;
  scored-span `n = 326`: Δ −0.040 [−0.066, −0.014]). Indicative check only, not
  a leaderboard entry.

### Development history (v1, archived)

Superseded 12-series protocol (70/30 split, 9 series with 17 scored test
windows; detector chosen on test spans with causality defects RC8–RC10; not
comparable to v2). Archived under [`reports/archive/nab_v1/`](reports/archive/nab_v1/README.md):

- **v1 IsolationForest headline (`reports/archive/nab_v1/nab_metrics.json`):**
  pointwise PR-AUC **0.527** (vs ≈0.23 prevalence floor), raw range-F1 0.157
  (16/17 windows, **1,609** raw alerts; 2%-budget range precision **0.527**, 95%
  CI **[0.230, 0.811]**, range-PR area 0.804 vs 16-seed random 0.228).
- **v1 alert-budget sweep (`reports/archive/nab_v1/nab_sweep.json`,
  `nab_page_analysis.json`, `nab_ensemble_bootstrap.json`):** IF rolling+residual
  1,609 → 258 deduped → 80 budgeted pages (range-F1 0.157 → 0.315); rank-average
  ensemble on rolling features cut 66 pages (47 outside) to 35 pages (19 outside)
  at recall 0.604 (range-F1 0.388 → 0.533, paired Δ +0.146 [+0.009, +0.291]).
- **v1 official NAB score (`reports/archive/nab_v1/nab_official_score.json`, 9
  partial series, test-span thresholds):** **51.45** standard / **49.81**
  reward low FP / **62.46** reward low FN.
- **v1 VUS-PR (`reports/archive/nab_v1/nab_vus_pr.json`):** Ensemble 0.575 vs
  IF 0.559 (+0.016 [−0.031, +0.054]) and seasonal-naive 0.363 (+0.212 [+0.162,
  +0.257]).
- **v1 tuning & refinement (`nab_tune.json`, `nab_refinement.json`):** IF tuned
  (0.5%, 24 h) cut rolling pages 66 → 33 (recall 0.604 → 0.500); calibration
  (2,546 alerts) and IF+LOF fusion (14/17 windows) rejected.

### Synthetic CI track

Plumbing probe only (5,983 test rows, 1.89% prevalence;
[`reports/metrics.json`](reports/metrics.json)): tuned One-Class SVM reaches
0.1355 PR-AUC vs tuned IsolationForest 0.1208 and random 0.0194. Rolling-median
residuals lift synthetic IF to 0.9999 ROC-AUC / 0.9960 PR-AUC without transfer
to NAB.

## Limits

- **G4 recall non-inferiority failed:** 0.645 vs 0.807 (Δ −0.163 [−0.294,
  −0.031] vs −0.05 margin), concentrated in `realTweets` (21 vs 32 of 33
  windows).
- **G5 VUS-PR non-inferiority failed:** 0.340 vs 0.324 (Δ +0.016 [−0.029,
  +0.064] vs −0.02 margin), median per-series Δ −0.020 (18 up, 22 down).
- **Detector increment spans zero:** `C0+P` accounts for 82% of Δ range-F1;
  champion − `C0+P` is +0.045 [−0.037, +0.125] (post hoc) and adds +0.26 false
  pages/week.
- **External TSB-AD-U-Eva check favours C0:** 0.3335 vs 0.3748 across 327
  non-NAB files (Δ −0.041 [−0.066, −0.016]); indicative check only, not a
  leaderboard entry.
- **Residual false alarms and small DEV split:** 68.4% of champion pages
  (134/196) fall outside labelled windows (vs 33% aspirational target);
  `realKnownCause` (n = 3) regresses (F 0.044 vs 0.137); 27 false pages land on
  5 anomaly-free series; 12 DEV series lacked Tweets, AdExchange, and artificial
  series (+0.026 CV optimism; R-S3-1 rule revision disclosed).
- **Out of scope:** Official NAB (a) is not a scoreboard entry; (b) is
  test-tuned; cadence is known metadata; synthetic, NSL-KDD, and drift remain
  probes only.

## Common errors

| symptom | cause | fix |
|---|---|---|
| `cli nab`, `nab-sweep`, or `nab-vus` exits with code 2 | v1 protocol archived (R8, S6-A1); writer modules are frozen `SCORING_CORE` code | read archived outputs under `reports/archive/nab_v1/` or use `nab-v2-report` for v2 artifacts |
| `nab-v2-sealed` refuses to run | single sealed read already recorded in `reports/nab_v2/sealed_read_log.json` (R3) | do not re-run; inspect `reports/nab_v2/sealed_verdict.json` and `headline.json` |

## Figures (committed Plotly JSON specs)

| figure | file |
|---|---|
| NAB v2 sealed gate outcomes | [reports/figures/nab_v2_gates.json](reports/figures/nab_v2_gates.json) |
| NAB v2 sealed pages by family | [reports/figures/nab_v2_pages_by_family.json](reports/figures/nab_v2_pages_by_family.json) |
| eda signals overview (synthetic probe) | [reports/figures/eda_signals_overview.json](reports/figures/eda_signals_overview.json) |
| hpo importance (v1 synthetic) | [reports/figures/hpo_importance.json](reports/figures/hpo_importance.json) |
| pr curves (v1 synthetic) | [reports/figures/pr_curves.json](reports/figures/pr_curves.json) |
| NAB range-PR and no-skill controls (v1) | [reports/figures/range_pr.json](reports/figures/range_pr.json) |
| fixed versus adaptive stream (v1 synthetic) | [reports/figures/adaptive_stream.json](reports/figures/adaptive_stream.json) |
| representative NAB timelines (v1) | [reports/figures/nab_timelines.json](reports/figures/nab_timelines.json) |
| NAB score distribution (v1) | [reports/figures/nab_score_distribution.json](reports/figures/nab_score_distribution.json) |
| NAB alert budget (v1) | [reports/figures/nab_alert_budget.json](reports/figures/nab_alert_budget.json) |
| NAB ensemble vs IF page shares (v1) | [reports/figures/nab_page_shares.json](reports/figures/nab_page_shares.json) |
| NAB tuning surface (v1) | [reports/figures/nab_tune_surface.json](reports/figures/nab_tune_surface.json) |
| telemetry flags (v1 synthetic) | [reports/figures/telemetry_flags.json](reports/figures/telemetry_flags.json) |
| threshold sweep (v1 synthetic) | [reports/figures/threshold_sweep.json](reports/figures/threshold_sweep.json) |
