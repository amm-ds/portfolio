# 03 · Anomaly Detection over Telemetry

**Domain:** anomaly detection / systems monitoring · **Data:** Numenta Anomaly
Benchmark (58 series: 12 development, 46 sealed; TSB-AD-U external check;
seeded synthetic telemetry and NSL-KDD as plumbing probes) · **Status:**
working showcase

> On 46 held-out NAB series scored once, causal paging cuts false pages from 3.80 to 1.02 per series-week and lifts range-F1 from 0.207 to 0.465 over a causal port of the old detector. Recall falls (0.807 to 0.645), so 2 of 6 pre-registered gates fail; no overall gain is claimed.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)

I built a causal anomaly-detection and on-call paging pipeline for monitoring
telemetry and tested it on all 58 series of the
[Numenta Anomaly Benchmark](https://github.com/numenta/NAB) (pinned at commit
`ea702d75`). Twelve series had already been consumed by an earlier prototype,
so I sealed the remaining 46 series by name before writing any v2 detector code
and scored them once under a hash-chained read log.

Forty of the 46 sealed series carry 85 labelled incident windows; six carry no
anomalies and remain in the denominator so noisy detectors cannot hide false
pages on clean signals. A seeded synthetic stream and NSL-KDD stay strictly as
plumbing probes.

## Key results: sealed NAB read (46 series, 85 windows)

The sealed read split: causal paging works, and the new detector does not earn
a claim. Against a causal port of the v1 rank ensemble (`C0`), operational
gates G2, G3, and G6 pass — range-F1 rises from **0.207** to **0.465** (paired
Δ **+0.259**, 95% CI **+0.167 to +0.351**), false pages fall from **3.80** to
**1.02** per series-week (Δ **−2.78**, 95% CI **−3.18 to −2.36**), and range
precision reaches **0.434** against the 16-seed random band's 97.5th percentile
of **0.179** (mean **0.046**).

Both non-inferiority gates fail, so the outcome is **mixed** and no overall
improvement is claimed. Range recall falls from **0.807** to **0.645** (Δ
**−0.163**, 95% CI **−0.294 to −0.031**, missing the −0.05 margin), driven
chiefly by `realTweets` (21 vs 32 of 33 windows). Threshold-free VUS-PR is
**0.340** vs **0.324** (Δ **+0.016**, 95% CI **−0.029 to +0.064**, missing the
−0.02 margin), with a negative median per-series difference (**−0.020**, 18 up,
22 down). Applying the champion's causal P1–P4 paging rules to `C0`'s unchanged
scores (`C0+P`) captures about **82%** of the range-F1 gain (**0.420**
range-F1, **0.76** false pages/week), while the subsequence detector's extra
increment (**+0.045**, post-hoc 95% CI **−0.037 to +0.125**) spans zero on
every metric. Outside NAB, on 327 non-NAB files from `TSB-AD-U-Eva`, the frozen
champion trails `C0` (**0.3335** vs **0.3748** VUS-PR, paired Δ **−0.041**, 95%
CI **−0.066 to −0.016**).

| Gate | Metric (n) | Champion | C0 | Δ [95% CI] | Rule | Result |
|---|---|---:|---:|---|---|---|
| G1 | Integrity | — | — | order ok, 1 read | single read | Pass |
| G2 | Range-F1 (40) | 0.465 | 0.207 | +0.259 [+0.167, +0.351] | Δ > 0 ∧ lo > 0 | Pass |
| G3 | False pages / series-week (46) | 1.02 | 3.80 | −2.78 [−3.18, −2.36] | Δ ≤ 0 ∧ hi ≤ 0 | Pass |
| G4 | Range recall (40) | 0.645 | 0.807 | −0.163 [−0.294, −0.031] | lo ≥ −0.05 | Fail |
| G5 | VUS-PR (40) | 0.340 | 0.324 | +0.016 [−0.029, +0.064] | lo ≥ −0.02 | Fail |
| G6 | Range precision (40) | 0.434 | — | random p97.5 0.179 | > p97.5 | Pass |

| Sealed arm (46 series, 85 windows) | Range-F1 | Precision | Recall | False pages / wk | Pages (outside) | Windows | VUS-PR |
|---|---:|---:|---:|---:|---:|---:|---:|
| C0 (`c0_v1port`) | 0.207 | 0.124 | 0.807 | 3.80 | 678 (592) | 68/85 | 0.324 |
| C0+P (C0 scores, champion paging) | 0.420 | 0.381 | 0.596 | **0.76** | 184 (124) | 51/85 | 0.324 |
| **Champion** (`c2c_subif_q4`, P1–P4) | **0.465** | **0.434** | 0.645 | 1.02 | 196 (134) | 52/85 | **0.340** |
| B-IF (causal IsolationForest, v1 paging) | 0.311 | 0.220 | 0.808 | 2.94 | 499 (418) | 68/85 | 0.335 |
| B-SN (causal seasonal-naive, v1 paging) | 0.227 | 0.141 | **0.819** | 3.47 | 748 (645) | 71/85 | 0.219 |

Under the vendored official NAB scorer on frozen pages over the 46 sealed
series (variant (a), explicitly not a scoreboard entry), the champion scores
**48.46** standard, **40.13** reward low FP, and **52.70** reward low FN (vs C0
38.98 / 1.90 / 52.65; B-IF leads low-FN at 58.30).

## Development history

The archived v1 protocol (`nab_v1`, 12 NAB series, 70/30 per-series split, 9
series with 17 scored test windows; artifacts archived under
`reports/archive/nab_v1/`) chose its detector on the test spans and had three
causality defects (RC8 batch-relative test ranks, RC9 argmax episode firing,
RC10 `>=` ties). Its numbers use different denominators and rules from v2 and
must not be combined with the sealed read above.

Archived v1 IsolationForest timelines on six representative series (897 alerts;
nyc_taxi misses one Thanksgiving window clipped to the test span):

![Six representative NAB series: 897 alerts, with nyc_taxi missing one labelled event](../assets/projects/03-anomaly-detection/nab_timelines.png){ width="100%" }

Archived v1 NAB headline (`reports/archive/nab_v1/nab_metrics.json`; 9 scored
series, 17 windows; range-PR area 0.804 vs 16-seed random 0.228 [0.081, 0.401];
2%-budget range precision 0.527 [0.230, 0.811] vs random 0.082 [0.063, 0.105];
official NAB v1 score 51.45 / 49.81 / 62.46 on 9 partial series with test-span
thresholds):

| NAB group | pointwise PR-AUC | range-F1 | windows touched (raw alerts) |
|---|---:|---:|---:|
| realAWSCloudwatch | 0.404 | 0.088 | 3/3 (132) |
| realKnownCause | 0.438 | 0.074 | 8/9 (1,289) |
| realTraffic | 0.728 | 0.310 | 5/5 (188) |
| **overall** | **0.527** | **0.157** | **16/17 (1,609)** |

Archived v1 alert-budget sweep (`reports/archive/nab_v1/nab_sweep.json`,
`nab_page_analysis.json`, `nab_ensemble_bootstrap.json`, `nab_vus_pr.json`;
v1 ensemble VUS-PR 0.575 vs IF 0.559 and seasonal-naive 0.363):

| detector and feature cell | raw → budgeted pages | range recall | range-F1 |
|---|---:|---:|---:|
| IsolationForest + rolling | 1,864 → 66 | 0.729 → 0.604 | 0.154 → 0.388 |
| IsolationForest + rolling+residual | 1,609 → 80 | 0.729 → 0.562 | 0.157 → 0.315 |
| **rank-average ensemble + rolling** | **1,157 → 35** | **0.729 → 0.604** | **0.485 → 0.533** |
| rank-average ensemble + rolling+residual | 1,003 → 45 | 0.729 → 0.562 | 0.316 → 0.365 |

Non-headline datasets and rejected v1 refinements (different data,
denominators, or operating points from both v1 and v2 NAB headlines):

- The synthetic test window has 5,983 rows at 1.89% prevalence. Validation
  PR-AUC selects tuned OCSVM before test scoring; its test AP is 0.136. Large
  residual-feature gains (0.9999 ROC-AUC / 0.9960 PR-AUC) do not transfer to NAB.
- On the synthetic stream the adaptive threshold shows no drift trigger on
  five chunks, while the same synthetic-calibrated rule fires on 31 of 120 real
  NAB chunks. Adaptive thresholds remain rejected, not drift-ready.
- NSL-KDD has 56.9% prevalence and different network-flow semantics. Its probe
  scores cannot establish transfer to rare telemetry.
- Context calibration and two IsolationForest+LOF fusion variants fail the joint
  precision, range-F1, and 16/17 coverage gate. The best fusion reaches
  range-F1 0.403 but touches only 14/17 windows.

## Pipeline

NAB v2 causal protocol: `nab-v2-seal → nab-v2-dev → nab-v2-sealed →
nab-v2-tsbad → nab-v2-report` (Typer CLI under `anomaly_detection.cli`;
`nab_v2_dev` and `nab_v2_sealed` frozen in `dvc.yaml`). Synthetic CI plumbing
stages: `prepare → validate → features → train → tune → evaluate → detect →
residuals → nsl`. Archived v1 writers (`nab`, `nab-sweep`, `nab-vus`) are
retired to keep frozen `SCORING_CORE` modules byte-identical.

## Limits

- **Recall non-inferiority failed (G4):** Range recall fell 0.807 → 0.645
  (Δ −0.163 [−0.294, −0.031] vs −0.05 margin), concentrated in `realTweets`
  (21 vs 32 of 33 windows). Causal paging trades recall for quiet.
- **Ranking unchanged (G5 failed):** VUS-PR is 0.340 vs 0.324 (Δ +0.016
  [−0.029, +0.064] vs −0.02 margin), with negative median per-series Δ −0.020
  (18 up, 22 down).
- **Detector contribution not established:** `C0+P` captures 82% of Δ range-F1;
  the champion's extra +0.045 [−0.037, +0.125] (post hoc) spans zero on every
  metric, and `C0+P` has fewer false pages (0.76 vs 1.02/week).
- **External check favours C0:** On 327 non-NAB `TSB-AD-U-Eva` files (0
  failures), the frozen champion scores 0.3335 vs 0.3748 for `C0` (Δ −0.041
  [−0.066, −0.016]). The published TSB-AD-U leaderboard ranks methods by
  average VUS-PR over the benchmark's evaluation set, which includes 23 NAB
  files that this check excludes, and its methods are configured for that
  benchmark. This check runs two NAB-selected streaming detectors, frozen and
  unchanged, on the 327 non-NAB files. The comparison is indicative only, not a
  leaderboard entry.
- **Family and precision ceilings:** `realKnownCause` (n = 3) is worse than C0
  (F 0.044 vs 0.137, 1/5 vs 3/5 windows); 27 false pages fall on 5 anomaly-free
  series; 68.4% of champion pages (134/196) still fall outside labelled windows
  against an aspirational 33%.
- **Selection set and protocol bounds:** Only 12 DEV series (31 windows) with
  no Tweets, AdExchange, or artificial series; 4-fold CV optimism is +0.026 and
  selection is unstable across folds (3 vs 1); selection rule revised pre-sealed
  (R-S3-1). Official NAB variant (a) is not a scoreboard entry, variant (b) is
  test-tuned, cadence is treated as known metadata, and synthetic/NSL-KDD/drift
  remain probes only.

## Artifacts

- NAB v2 manifests: `manifests/nab_v2_split.json` (58 series, sha256-pinned) · `manifests/tsbad_u_eva.json` (327 non-NAB files)
- NAB v2 reports: `reports/nab_v2/headline.json` (single-formatter copy source) · `reports/nab_v2/sealed_verdict.json` · `reports/nab_v2/sealed_scores.json` · `reports/nab_v2/nab_official_v2.json` · `reports/nab_v2/tsbad_external.json` · `reports/nab_v2/champion_manifest.json` · `reports/nab_v2/dev_selection.json` · `reports/nab_v2/dev_baselines.json` · `reports/nab_v2/dev_cv.json` · `reports/nab_v2/sealed_read_log.json` · `reports/nab_v2/tsbad_read_log.json`
- NAB v2 figures: `reports/figures/nab_v2_gates.json` · `reports/figures/nab_v2_pages_by_family.json`
- Archived v1 NAB artifacts (`reports/archive/nab_v1/`): `nab_metrics.json`, `nab_sweep.json`, `nab_ensemble_bootstrap.json`, `nab_vus_pr.json`, `nab_page_analysis.json`, `nab_refinement.json`, `nab_tune.json`, `nab_official_score.json`, `nab_official_scores.json` (see `reports/archive/nab_v1/README.md`)
- Synthetic & probe artifacts: `reports/metrics.json`, `reports/detect.json`, `reports/residual_probe.json`, `reports/nsl_probe.json`, `reports/report.html`, `reports/dq_report.html` — 8/8 gates passing
- Figures: committed Plotly JSON specs live in `reports/figures/` in the [case study on GitHub](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)
