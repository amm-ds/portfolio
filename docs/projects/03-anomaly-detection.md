# 03 · Anomaly Detection over Telemetry

**Domain:** anomaly detection / systems monitoring · **Data:** Numenta Anomaly
Benchmark (12 series; seeded synthetic telemetry as the labelled CI fast path;
NSL-KDD transfer probe) · **Status:** working showcase

> On 12 NAB monitoring series, IsolationForest touches 16 of 17 incidents but fires 1,609 alerts. Merging bursts and a daily cap cut that to 80 pages; averaging three detectors' ranks cuts 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)

My first detector found 16 of the 17 incidents in the benchmark, and it sent
1,609 alerts to do it. The fix was not in the model. It sat after the
detector, in the rules that decide when an alert becomes a page: merge each
burst of alerts into one, and let a series page at most once a day. With no
refit, those two rules cut the alerts to 80 pages. Averaging three detectors'
rankings cut a single detector's 66 pages to 35 at the same recall, and 19 of
those 35 pages still land outside labelled incidents.

I tested this on 12
[Numenta Anomaly Benchmark](https://github.com/numenta/NAB) series, with a
seeded synthetic stream for pipeline checks and NSL-KDD only as a
non-transferable contract probe. Nine NAB series have incidents in the scored
span; three have labels only in training and leave the incident aggregates.
Range recall instead averages over all 12 series, counting those three as zero.
Windows touched and range recall therefore have different denominators.

## Key results — NAB headline (9 evaluable series, 17 incident windows)

Paging rules did most of the work, and averaging the detectors did the rest.
On the headline IsolationForest, merging bursts alone took 1,609 raw alerts to
258 and still touched 16 of 17 windows; the 24-hour cap then took them to 80
pages, touching 12. Across all eight detector and feature cells, the two rules
cut load 20–33× and raised range-F1 in every cell, at a cost of 0.13–0.25 in
range recall. The recommended rank-average ensemble sends 35 pages and touches
13 of 17 windows. On an AWS request-latency series it sends two pages, one
inside each labelled failure, and nothing else. About half its pages are still
false: 19 of 35 fall outside labelled windows, and 9 of those land on the three
series with no incident in the scored span.

The chart below shows where raw IsolationForest alerts fall against labelled
incidents on six representative series: amber bands are incidents and pink
crosses are alerts. Crosses inside the bands are detections; crosses outside
are on-call load. The 897 alerts in these panels do not prove production
readiness. The NYC taxi panel is the one displayed miss: three of four windows
touched with 179 alerts. The missed window opens in Thanksgiving week inside
the training span, so less than a day of it is scored.

![Six representative NAB series: 897 alerts, with nyc_taxi missing one labelled event](../assets/projects/03-anomaly-detection/nab_timelines.png){ width="100%" }

| NAB group | pointwise PR-AUC | range-F1 | windows touched (raw alerts) |
|---|---:|---:|---:|
| realAWSCloudwatch | 0.404 | 0.088 | 3/3 (132) |
| realKnownCause | 0.438 | 0.074 | 8/9 (1,289) |
| realTraffic | 0.728 | 0.310 | 5/5 (188) |
| **overall** | **0.527** | **0.157** | **16/17 (1,609)** |

The overall pointwise PR-AUC 0.527 stands against a ≈0.23 test-span prevalence
floor: a random ranking scores the share of readings inside labelled windows,
which averages 0.231 across the nine evaluable series. Range-F1 is 0.157 over
all 12 series and 0.210 over the nine, and 1,545 of the 1,609 raw alerts fall
on the nine scored series.

Pointwise PR-AUC and range precision at the 2% budget are different metrics
that both round to 0.527 (0.5271 and 0.5274). The range-PR sweep gives area
0.804 against a 16-seed no-skill band of 0.228 [0.081, 0.401]. At a 2% stream
budget it reports range precision 0.527 [0.230, 0.811] (series bootstrap,
2,000 resamples, seed 42) and recall 0.944 over evaluable windows, against
no-skill precision 0.082 [0.063, 0.105] and no-skill recall 0.885. These
threshold-sweep values are not the raw headline's range precision 0.107 or
twelve-series range recall 0.729.

The official NAB score (vendored scorer, pinned upstream commit) is **51.45 on
the standard profile** (null 0, perfect 100), 49.81 on `reward_low_FP_rate`,
and 62.46 on `reward_low_FN_rate`, scored on the same nine post-training spans
(`reports/nab_official_score.json`). Unlike the frozen sweep operating point,
the official scorer chooses each profile's threshold on the scored test spans.
This 51.45 is not comparable to the NAB scoreboard because it covers nine
series and 30% test spans; Wu and Keogh also document NAB label-quality
problems ([arXiv:2009.13807](https://arxiv.org/abs/2009.13807)). No comparison
with current published detectors exists: the results cover only the in-project
detector families and refinements, not an external detector on a shared
full-benchmark protocol.

## Alert budgeting and the recommended detector

Deduplication emits one page per contiguous burst; the budgeted stream adds at
most one page per series per 24 hours. Compare raw and budgeted values within
each row, not across different feature sets:

| detector and feature cell | raw → budgeted pages | range recall | range-F1 |
|---|---:|---:|---:|
| IsolationForest + rolling | 1,864 → 66 | 0.729 → 0.604 | 0.154 → 0.388 |
| IsolationForest + rolling+residual | 1,609 → 80 | 0.729 → 0.562 | 0.157 → 0.315 |
| **rank-average ensemble + rolling** | **1,157 → 35** | **0.729 → 0.604** | **0.485 → 0.533** |
| rank-average ensemble + rolling+residual | 1,003 → 45 | 0.729 → 0.562 | 0.316 → 0.365 |

I average each detector's normalized ranks rather than its raw scores, because
IsolationForest, LOF and One-Class SVM score on unrelated scales and a raw
average follows whichever has the widest range. The recommended detector is
the ensemble on rolling features at the frozen (2%, 24 h) default, **chosen
from the test-span sweep**. Against IsolationForest on that same budgeted
rolling stream, it cuts 66 pages to 35 (paired series bootstrap Δ −31, 95% CI
[−72, −5]), raises range-F1 0.388 → 0.533 (Δ +0.146 [+0.009, +0.291] over 12
series; +0.194 [+0.002, +0.377] over the nine scored series) and range
precision 0.347 → 0.553, and holds range recall at 0.604. These are
macro-averaged range metrics, not page shares. Pooled counts put 47 of 66
IsolationForest pages and 19 of 35 ensemble pages outside labelled windows
(`reports/nab_page_analysis.json → budgeted_page_shares`). The 1,609 → 80
headline is a different feature cell and compares raw with budgeted load; it is
not a 1,609 → 35 ensemble claim.

On threshold-free VUS-PR, the ensemble (0.575) and single IsolationForest
(0.559) are a tie: the paired difference is +0.016 [−0.031, +0.054]. The
ensemble's established edge is budgeted paging load. Against a causal 24 h
seasonal-naive residual baseline (0.363), it leads by +0.212 [+0.162, +0.257].

Validation also favors the ensemble at the default point: range-F1 0.288 versus
IsolationForest 0.237, LOF 0.196, and OCSVM 0.150. Tuned IsolationForest scores
higher on validation (0.318). Train-side tuning adopts (0.5%, 24 h) for
IsolationForest, reducing its rolling and rolling+residual cells to 33 and 46
pages, and (0.5%, 72 h) for OCSVM with validation gain +0.056, above the +0.05
margin. Only IsolationForest improves test range-F1 in both feature sets. The
ensemble's best validation gain is only +0.010, so it keeps its default.
Tuning buys quiet with incidents: IsolationForest's rolling recall falls from
0.604 to 0.500 at 33 pages.

## Development history

These are the non-headline datasets and the refinements I tried and rejected.
Their numbers use different data, denominators or operating points from the
NAB headline, so do not combine them with the results above.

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

`prepare → validate → features → train → tune → evaluate → detect →
residuals → nsl → nab`, each a Typer command (`uv run python -m
anomaly_detection.cli all` runs everything) and a DVC stage
(`dvc repro projects/03-anomaly-detection`).

## Limits

- The rank-average ensemble was chosen from the test-span sweep; only the
  frozen (2%, 24 h) operating point is test-blind. Tuned IsolationForest scores
  higher on validation (0.318), and the paired 9-series budgeted range-F1
  bootstrap lower bound (`+0.002`) sits close to zero.
- Only 9 of 12 NAB series have labeled incident windows (17 windows total). On
  VUS-PR (Paparrizos et al. 2022 definition, reimplemented;
  `reports/nab_vus_pr.json`) the ensemble (`0.575`) beats the causal 24 h
  seasonal-naive residual baseline (`0.363`, paired `Δ +0.212 [+0.162, +0.257]`)
  and the 16-seed random band (`0.285 [0.274, 0.297]`), while its
  `+0.016 [−0.031, +0.054]` VUS-PR edge over single IsolationForest (`0.559`)
  spans zero. External deep or foundation TSAD benchmarks on the full NAB corpus
  were not run, and the official score cannot provide a NAB-scoreboard placement.
- Range precision limits the claim: 0.107 on the raw stream, 0.306 budgeted for
  headline IsolationForest, and 0.553 for the ensemble, which still puts 19 of
  35 pages outside labelled windows. The 2%-budget range precision
  0.527 [0.230, 0.811] is wide. This supports alert-budget design, not
  unattended paging.
- The 24-hour cap is an operating assumption that costs 0.13–0.25 range recall,
  and operating-point tuning sees only six validation windows across five
  series.
- Synthetic anomalies are easy to separate and their residual-feature gain does
  not transfer to NAB. NSL-KDD is a probe, not transfer evidence. The adaptive
  drift trigger fires on 31 of 120 NAB chunks, so no result supports drifted
  telemetry or multivariate detectors.
- Operating-point sweep metrics are diagnostic on the test spans; train-side tuning (`reports/nab_tune.json`) is reported separately.

## Artifacts

- NAB metrics: `reports/nab_metrics.json` (PR-AUC 0.527 against a ≈0.23 test-span prevalence floor) · NAB sweep + alert budgets: `reports/nab_sweep.json` · paired ensemble-vs-IF series bootstrap: `reports/nab_ensemble_bootstrap.json` (Δpages −31 [−72, −5], Δrange-F1 +0.146 [+0.009, +0.291] over 12 series; +0.194 [+0.002, +0.377] over nine scored series, with the lower bound nearly touching zero) · VUS-PR (Paparrizos et al. 2022 definition, reimplemented) + seasonal-naive residual baseline: `reports/nab_vus_pr.json` (ensemble 0.575 vs IF rolling 0.559, IF residual 0.527, seasonal-naive 0.363, 16-seed random 0.285 [0.274, 0.297]) · page shares: `reports/nab_page_analysis.json` · refinement ablations: `reports/nab_refinement.json` · train-side operating-point tuning: `reports/nab_tune.json` · official NAB score (vendored scorer): `reports/nab_official_score.json` · synthetic ladder: `reports/metrics.json` (7 runs)
- Probes: `reports/detect.json` (adaptive stream), `reports/residual_probe.json`,
  `reports/nsl_probe.json`
- Evaluation report: `reports/report.html`
- Figures: committed Plotly JSON specs live in `reports/figures/` in the [case study on GitHub](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)
- DQ report: `reports/dq_report.html` — 8/8 gates passing
