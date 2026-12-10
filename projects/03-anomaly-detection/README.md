# 03 — Anomaly Detection over Telemetry

Unsupervised anomaly detection on 12 labelled Numenta Anomaly Benchmark (NAB)
series, with a seeded synthetic telemetry stream for offline CI. The current
comparison covers IsolationForest, Local Outlier Factor (LOF), One-Class SVM,
and a rank-average ensemble under time-ordered splits and explicit alert budgets.

The primary question is operational: how many incidents are detected, and how
many pages does the team receive? Pointwise PR-AUC stays separate from
event-aware range-F1.

## Reproduce

```bash
# from the repository root
uv run python -m anomaly_detection.cli all          # synthetic pipeline
uv run python -m anomaly_detection.cli nab          # NAB headline track
uv run python -m anomaly_detection.cli nab-sweep    # detector × feature sweep + alert budgets
uv run python -m anomaly_detection.cli nab-page-analysis # page shares + ensemble-vs-IF figure
uv run python -m anomaly_detection.cli nab-tune     # train-side operating-point selection
uv run python -m anomaly_detection.cli nab-refine   # detector-layer refinement ablation
uv run python -m anomaly_detection.cli nab-official # official NAB score (vendored scorer, 3 profiles)
uv run python -m anomaly_detection.cli nab-vus      # VUS-PR (Paparrizos et al. 2022) + seasonal-naive baseline

# synthetic pipeline, stage by stage
uv run python -m anomaly_detection.cli prepare
uv run python -m anomaly_detection.cli validate
uv run python -m anomaly_detection.cli features
uv run python -m anomaly_detection.cli train
uv run python -m anomaly_detection.cli tune
uv run python -m anomaly_detection.cli evaluate

# or via DVC
dvc repro projects/03-anomaly-detection

# offline tests
uv run pytest projects/03-anomaly-detection -q
```

## Design

The synthetic pipeline prepares 20,000 seeded telemetry rows at a 2% injection
rate, enforces data-quality gates, builds rolling features, and trains on the
first 70% of the timeline. Optuna tuning and champion selection use only the
last 20% of that train window. The champion is frozen by validation PR-AUC
before the final 30% is scored with a fixed alert threshold.

The NAB track uses checksum-pinned series from `realAWSCloudwatch`,
`realKnownCause`, and `realTraffic`. Three series have no labelled window in
the test split and count as zero in twelve-series range recall. The remaining nine series use
the same 70/30 time split and a train-anchored 2% alert budget.

Alert streams have three forms: raw pages for every flagged minute, one page
per contiguous episode, and deduplicated pages capped at one per series per
24 hours. See [DESIGN.md](DESIGN.md) for alternatives, failure analysis, and
the experiment history.

## Results

### NAB primary track

The IsolationForest headline run scores **PR-AUC 0.527** against a **≈0.23
test-span prevalence floor** and **range-F1
0.157 averaged over all 12 series** (**0.210 over the nine with scored
incidents**). It touches **16 of 17 incident windows** but emits **1,609 raw
alerts across all 12 series** (1,545 on the nine scored series). Episode
deduplication and the 24-hour cap cut that load to **80 pages** and raise
range-F1 to **0.315**, with range recall moving from 0.729 to 0.562.

A threshold sweep under the project's window matching puts the headline on a
no-skill footing: the champion's **range-PR area is 0.804** against a 16-seed
random band at **0.228 [0.081, 0.401]**, and **precision at a 2% alert budget
is 0.527 [0.230, 0.811]** (recall 0.944) against a no-skill **0.082 [0.063, 0.105]** — six
times the no-skill precision while still touching nearly every window. The
champion is one deterministic fit per series (no repeats); the no-skill band is
16 seeded random baselines — the number of runs is stated per
[Lyu 2026](https://arxiv.org/abs/2607.11969)
(preprint recommending run counts; a single unreplicated source). The
precision interval is a series-level bootstrap (resample the nine evaluable
series with replacement; 2,000 resamples, seed 42) committed at
`reports/nab_metrics.json → pa_k_2_precision_interval`. At 0.5%
of the stream precision reads 0.680; at 5%, 0.234 (see `reports/nab_metrics.json
→ no_skill` and the `range_pr` figure).

**Metric definitions** (window matching per `lead_steps` in `nab_metrics.json`;
"raw" = per-point anomaly scores over the test window, "budgeted" = top-2%
scores deduplicated with a 24-hour cap):

| metric | definition | configuration used for the headline row |
|---|---|---|
| range recall | fraction of labelled incident windows with ≥1 alert inside (lead-tolerant) | IsolationForest + rolling residual, raw stream |
| precision | detected windows ÷ (detected windows + alerts outside windows); not the share of alerts inside windows | headline: macro mean over series at 2% budget |
| range-F1 | harmonic mean of range precision and range recall, macro-averaged over series | raw (0.157) and budgeted (0.315) IF cells |
| range-PR area | area under the range precision–recall sweep vs the 16-seed random band | champion mean curve, `range_pr` figure |

Pooled page shares differ from macro range precision: the budgeted rolling
streams put 47 of 66 IsolationForest pages and 19 of 35 ensemble pages outside
labelled windows (`reports/nab_page_analysis.json → budgeted_page_shares`).

The **official NAB score is 51.45 on the standard profile** (null 0,
perfect 100), with 49.81 on `reward_low_FP_rate` and 62.46 on
`reward_low_FN_rate`. It is computed with the official scorer vendored at a
pinned upstream commit (MIT, [`src/anomaly_detection/vendor/`](src/anomaly_detection/vendor/))
over the same nine post-training spans, with per-profile thresholds optimized
by the scorer itself on those scored test spans. This 51.45 is not comparable
to the NAB scoreboard because it covers nine series and 30% test spans; Wu and
Keogh also document NAB label-quality problems
([arXiv:2009.13807](https://arxiv.org/abs/2009.13807)). Thresholds, per-series
counts, and the sanity baselines are committed at
[`reports/nab_official_score.json`](reports/nab_official_score.json); the score
inputs are re-verifiable from
[`reports/nab_official_scores.json`](reports/nab_official_scores.json).

The current rank-average ensemble, **chosen from the test-span sweep**, uses
rolling features and the frozen 2% budget with a 24-hour cap. Its like-for-like
comparison is IsolationForest with rolling features on the same budgeted
stream: pages fall 66 → 35 (paired series bootstrap Δ −31, 95% CI [−72, −5]),
range-F1 rises 0.388 → 0.533 (Δ +0.146, 95% CI [+0.009, +0.291] over 12 series;
2,000 resamples, seed 42, [`reports/nab_ensemble_bootstrap.json`](reports/nab_ensemble_bootstrap.json)).
Over the nine scored series, Δrange-F1 is +0.194 [+0.002, +0.377]; its lower
bound nearly touches zero. Range recall stays 0.604. The separate 80-page cell uses rolling+residual features, and
1,609 is its raw—not budgeted—alert count across all 12 series. Only the frozen
(2%, 24 h) operating point, not the detector choice, is test-blind.

| detector and stream | alerts | range recall | range-F1 |
|---|---:|---:|---:|
| IsolationForest + rolling residual, raw | 1,609 | 0.729 | 0.157 |
| IsolationForest + rolling residual, budgeted | 80 | 0.562 | 0.315 |
| IsolationForest + rolling, budgeted and train-tuned | 33 | 0.500 | 0.433 |
| **rank-average ensemble + rolling, budgeted** | **35** | **0.604** | **0.533** |

Validation also favors the ensemble at the default point: range-F1 0.288 versus
IsolationForest 0.237, LOF 0.196, and OCSVM 0.150. Tuned IsolationForest scores
higher on validation (0.318). The ensemble's train-side validation surface does
not clear the adoption margin for changing its default operating point, which
therefore remains (2%, 24 h). Full per-family and per-feature results are in
[`reports/nab_sweep.json`](reports/nab_sweep.json); tuning evidence is in
[`reports/nab_tune.json`](reports/nab_tune.json).

A separate refinement ablation rejects conformal context calibration and two
IF+LOF fusion variants. They fail the joint precision, range-F1, and 16/17
coverage gate. The negative result and exact cells are committed in
[`reports/nab_refinement.json`](reports/nab_refinement.json).

**VUS-PR (Paparrizos et al. 2022 definition, reimplemented) and univariate baseline (`reports/nab_vus_pr.json`).** On the
same 12 NAB series (9 scored with test positives, 70/30 split, `max_buffer=100`,
`step=2`, `n_thresholds=250`, Paparrizos et al. PVLDB 2022), a causal daily-period
seasonal-naive residual baseline (`r[t] = x[t] - x[t - P]`, train-only median/MAD)
provides an external univariate reference alongside the 16-seed random no-skill
band (**0.285 [0.274, 0.297]**):

| detector | VUS-PR (9 scored) | budgeted pages (12) | budgeted range-F1 (12 / 9) | windows touched |
|---|---:|---:|---:|---:|
| **ensemble + rolling** | **0.575** | **35** | **0.533 / 0.711** | **13/17** |
| IsolationForest + rolling | 0.559 | 66 | 0.388 / 0.517 | 13/17 |
| IsolationForest + rolling residual | 0.527 | 80 | 0.315 / 0.420 | 12/17 |
| seasonal-naive residual (24 h lag) | 0.363 | 66 | 0.312 / 0.416 | 11/17 |
| random no-skill (16 seeds) | 0.285 [0.274, 0.297] | — | — | — |

Paired series-level bootstraps (`2,000` resamples, `seed=42`): on 9-series VUS-PR,
`ensemble+rolling` beats `seasonal_naive_residual` by **+0.212 [+0.162, +0.257]**
(and `IsolationForest+rolling_residual` beats it by **+0.164 [+0.104, +0.222]**),
while `ensemble+rolling` versus `IsolationForest+rolling` is **+0.016 [−0.031, +0.054]**,
spanning zero — on threshold-free VUS-PR ranking quality, the ensemble and single
IsolationForest are statistically indistinguishable; the ensemble's established edge
is on budgeted paging load (`Δpages −31 [−63, −8]` and `Δrange-F1 +0.221 [+0.067, +0.381]`
over 12 series / `+0.295 [+0.102, +0.468]` over 9 scored series vs seasonal-naive).

### Synthetic CI track

The 2,791-row validation slice has 2.15% prevalence. Tuned One-Class SVM wins
selection PR-AUC at 0.1514, ahead of tuned IsolationForest at 0.1330. The
seeded test window then contains 5,983 rows at 1.89% prevalence. These
measurements validate pipeline behavior; they do not estimate real
incident-page load, and test PR-AUC does not select the champion.

| run | ROC-AUC | PR-AUC |
|---|---:|---:|
| random baseline | 0.5091 | 0.0194 |
| IsolationForest, untuned | 0.9158 | 0.1239 |
| IsolationForest, tuned | **0.9171** | 0.1208 |
| One-Class SVM, tuned | 0.9056 | **0.1355** |

Rolling-median residuals lift synthetic IsolationForest to 0.9999 ROC-AUC and
0.9960 PR-AUC, but that gain does not transfer to NAB. This non-transfer is a
central limit of the synthetic evidence.

Artifacts: [`reports/metrics.json`](reports/metrics.json),
[`reports/champion_selection.json`](reports/champion_selection.json),
[`reports/nab_metrics.json`](reports/nab_metrics.json),
[`reports/report.html`](reports/report.html), and `reports/figures/`. The NAB
figures cover representative timelines, score distributions, alert budgets,
and the tuning surface.

## Limits

The comparison covers in-project detectors plus a causal daily seasonal-naive
residual univariate baseline (`reports/nab_vus_pr.json`), not external deep or
foundation TSAD benchmarks on the full NAB corpus; the scoped official score
cannot provide a NAB-scoreboard placement. On threshold-free VUS-PR, the ensemble's
+0.016 [−0.031, +0.054] edge over single IsolationForest spans zero.

Raw range precision remains too low for unattended paging. The 24-hour cap is
an operating assumption, and operating-point tuning sees only six validation
windows. The synthetic track cannot rank detectors by real-world precision.

The adaptive drift trigger fires on 31 of 120 NAB chunks, so its synthetic
median/IQR calibration needs real-data recalibration. NSL-KDD remains a
labelled transfer probe with 56.9% prevalence, not evidence for the 2% telemetry
operating regime.

## Common errors

| symptom | cause | fix |
|---|---|---|
| `cli nab`, `nab-sweep`, `nab-tune`, or `nab-refine` fails fetching | the NAB real track downloads its checksum-pinned subset on first run (`data/nab/` is a stage out, not committed data) | run once with network: `uv run python -m anomaly_detection.cli nab`; alternatively restore via `uv run dvc repro projects/03-anomaly-detection`; offline work stays on the synthetic track and tests |

## Figures (committed Plotly JSON specs)

| figure | file |
|---|---|
| eda signals overview | [reports/figures/eda_signals_overview.json](reports/figures/eda_signals_overview.json) |
| hpo importance | [reports/figures/hpo_importance.json](reports/figures/hpo_importance.json) |
| pr curves | [reports/figures/pr_curves.json](reports/figures/pr_curves.json) |
| NAB range-PR and no-skill controls | [reports/figures/range_pr.json](reports/figures/range_pr.json) |
| fixed versus adaptive stream | [reports/figures/adaptive_stream.json](reports/figures/adaptive_stream.json) |
| representative NAB timelines | [reports/figures/nab_timelines.json](reports/figures/nab_timelines.json) |
| NAB score distribution | [reports/figures/nab_score_distribution.json](reports/figures/nab_score_distribution.json) |
| NAB alert budget | [reports/figures/nab_alert_budget.json](reports/figures/nab_alert_budget.json) |
| NAB ensemble vs IF page shares | [reports/figures/nab_page_shares.json](reports/figures/nab_page_shares.json) |
| NAB tuning surface | [reports/figures/nab_tune_surface.json](reports/figures/nab_tune_surface.json) |
| telemetry flags | [reports/figures/telemetry_flags.json](reports/figures/telemetry_flags.json) |
| threshold sweep | [reports/figures/threshold_sweep.json](reports/figures/threshold_sweep.json) |

