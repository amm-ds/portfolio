# Post-Phase-2 / Wave-3 re-review: grades for projects 01–13 and 15

Date: 2026-12-09
Reviewer: Claude Code (read-only on implementation). The only files written are in this folder, plus a status section appended to `../20261127-grade-review-all/CONSOLIDATED.md`.
Rubric: `../20261127-grade-review-all/RUBRIC.md`, unchanged.
Baseline: `../20261204-post-phase1-rereview/GRADES.md` (graded at `f741ea63`).

## Tree graded and git status

- Graded tree: `484c4aca` ("chore(metrics): restamp _meta provenance after payload commit 0803ddfd", 2026-12-08 16:47 +0100).
- `main`, `origin/main` and this worktree branch all point to `484c4aca`. Ahead/behind `origin/main`: 0/0. The working tree was clean when the review started. **Everything graded here is committed and pushed.**
- Commits since the 12/04 baseline:
  - `05ad899c` feat(phase2): close Track A and fast-track local closers (04, 05, 10, 13)
  - `e2eeb78d` metrics `_meta` restamp
  - `0803ddfd` feat(waves1-3): shared helpers/docs, apps, and Wave 3 (01 McNemar, 06 multi-seed, 07 validation intervals, 12 DVC outs)
  - `484c4aca` metrics `_meta` restamp
- No close-out reports for these commits exist under `collaboration/`. Every "closed" item below was checked against the committed artifacts, not against an executor report.

## Scoring convention

Same as 12/04: each axis is the plain mean of its two sub-scores, kept unrounded. Overall = mean of the four axes, rounded to one decimal, with exact midpoints rounded down. Contents = mean(C, L). Results = mean(R, S). Technologies = mean(Q, T). Visualizations = V.

## Grades

| Project | C | L | R | S | Q | T | V | Contents | Results | Tech | Viz | Overall | 12/04 | Change | Reason for change |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.0 | 9.0 | 8.7 | 8.8 | 8.9 | 8.8 | 9.00 | 8.85 | 8.85 | 8.8 | **8.9** (8.875) | 8.8 | +0.1 | (1) R/S: R12 closed. `reports/retrieval_r0_vs_s3_mcnemar.json` gives a paired exact McNemar test (recall@5 p = 0.375; all-articles@5 p = 0.065). (2) Q: O7 closed. `failure_taxonomy.*` left `evaluate_retrieval`, and the lock lists figure files, not one directory. (3) L: both "lifts" lines are gone (`story.yaml:210,291`). **New defect, held L at 9.0:** the copy mixes two runs (finding F2). |
| 02 Demand | 9.1 | 9.0 | 9.0 | 8.5 | 9.0 | 8.5 | 8.8 | 9.05 | 8.75 | 8.75 | 8.8 | **8.8** (8.8375) | 8.8 | 0.0 (+0.03 raw) | (1) L: O1 and Q15 closed. `curve_provenance` no longer says "wave-32", and `groups.ensemble.rule` is untouched (`demo_payload.json:226,346`). `provenance_ref` now resolves (`evaluation_metadata.json:5`). (2) Open: R3. The 0.0009 edge still has no paired interval, and the copy says so (`story.yaml:160,188`). O2 is open too: `evaluate_m5_full` is `frozen: true` with no lock entry. |
| 03 Anomaly | 9.2 | 9.1 | 9.2 | 8.7 | 9.2 | 9.0 | 9.0 | 9.15 | 8.95 | 9.10 | 9.0 | **9.0** (9.05) | 9.0 | 0.0 (+0.01 raw) | Q: O3 closed. `nab_page_analysis` now declares `nab_ensemble_bootstrap.json` as an out (`dvc.yaml:126-135`). S is unchanged: R7 (VUS-PR and a univariate baseline) is still open. The overall is an exact midpoint and rounds down. |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.9 | 8.9 | 8.8 | 8.8 | 9.05 | 8.95 | 8.85 | 8.8 | **8.9** (8.9125) | 8.9 | 0.0 (+0.05 raw) | (1) S: R13 closed. `distilbert_full_test_7600.json` scores the local full-120k model and the public `textattack/distilbert-base-uncased-ag-news` on all 7,600 test rows. The paired ΔF1 is −0.0020 [−0.0051, +0.0011], inconclusive, and the copy says so. (2) T: the `parents[4]` path is gone from `cli.py`. Still open: `llm_cascade.json:5` "validation only" and the unpinned HF revision (F7). |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 8.8 | 8.6 | 8.2 | 9.10 | 8.95 | 8.70 | 8.2 | **8.7** (8.7375) | 8.5 | +0.2 | (1) R: R1 closed. `metrics.json` and `report.html` were regenerated, and the threshold now comes from training out-of-fold predictions (`analysis.threshold_selection`). (2) S: R4 closed (`cost_permutation_importance`) and R14 closed (`slices_calibrated`). There is a paired cost-delta CI against logistic. (3) Q: the NaN and the `naive_majority` key are fixed. The "or just below" garble is fixed (docs `:53`, `story.yaml:234`). (4) Still open: V. The figures are not rebuilt, and 6 README rows are still "spec only". |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.1 | 9.0 | 8.9 | 9.25 | 9.05 | 9.05 | 8.9 | **9.1** (9.0625) | 9.0 | +0.1 | S: R5 closed. `multiseed_alns.json` reports a mean gap of 4.34% ± 0.31% over seeds 42–46, max 19.48–20.37%. It is cited at `story.yaml:292-293`. The run has no DVC stage and no test (F7). |
| 07 Mobility | 9.1 | 8.6 | 8.5 | 8.4 | 8.6 | 8.7 | 9.1 | 8.85 | 8.45 | 8.65 | 9.1 | **8.8** (8.7625) | 9.0 | **−0.2** | **F1 (code defect, missed by every earlier round):** the "embargoed temporal validation" split is index-based on a table sorted by `(zone_id, ts)`. It holds out the last zones, not a later time window. This affects HPO, early stopping, the serving choice, and the new R6 intervals. Test-window headline numbers are **not** affected, because the train/test split is a date cutoff. |
| 08 Serving | 9.1 | 9.2 | 8.9 | 8.8 | 9.1 | 8.9 | 9.2 | 9.15 | 8.85 | 9.00 | 9.2 | **9.0** (9.05) | 9.0 | 0.0 (+0.04 raw) | (1) L: O5 closed. `remeasure_gate.json` now attributes "quiet machine" to the author and derives the 12.8% gap from the two runs (81.64 vs 71.80, mean 76.72). (2) V: the tracked `report.html` was rebuilt, with 0 "near-linearly". The gate is still STOP. The overall is an exact midpoint and rounds down. |
| 09 Agentic | 9.2 | 9.3 | 9.2 | 8.9 | 9.3 | 9.3 | 9.2 | 9.25 | 9.05 | 9.30 | 9.2 | **9.2** (9.20) | 9.2 | 0.0 | Only `report.py` changed (+20/−20, a refactor to shared helpers). The suite passes (see below). |
| 10 Uplift | 9.0 | 8.9 | 8.9 | 8.8 | 8.9 | 8.8 | 8.9 | 8.95 | 8.85 | 8.85 | 8.9 | **8.9** (8.8875) | 8.7 | +0.2 | (1) R/V/S: R8 closed. Decile CIs (`analysis.deciles.ci_lo/hi`), a population-scale cost sweep (`cost_sensitivity.population_scale`, ×2.0), observed DR/IPW policy values, and a persisted MDE. (2) T: X-learner propensity = known design 0.5 (`models.py`). The 116.36 now has a committed source (`analysis.cost_model.measured_revenue_per_conversion_three_arm`), which closes Q16. **New L defect (F3):** README MDE copy is stale. |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1 | 9.1 | 9.10 | 9.10 | 9.15 | 9.1 | **9.1** (9.1125) | 9.1 | 0.0 | No project change since 12/04. |
| 12 Tabular | 9.1 | 9.2 | 9.1 | 9.1 | 9.2 | 9.0 | 9.1 | 9.15 | 9.10 | 9.10 | 9.1 | **9.1** (9.1125) | 9.1 | 0.0 (+0.03 raw) | (1) L/Q: the day and week naive-gain CIs are now persisted (`analysis.naive_baselines.gain_vs_lag_24h_ci`), and the copy no longer says they are not in `metrics.json`. (2) Q: evaluate outs are `cache: false`. There is a new lag-pruning sensitivity figure. |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.2 | 9.0 | 9.0 | 8.8 | 9.05 | 8.65 | 9.00 | 8.8 | **8.9** (8.875) | 8.7 | +0.2 | (1) R/Q: R11 closed. `reproduction_tolerance: 0.0001`, `expected_frame_sha256` is pinned, `reproduction.abs_diff = 0.0`, `data_contract_sha256` is set, and the footprint is measured in decimal MB with a slim image. (2) V: Q7 and Q8 closed. Both PNGs wrap their subtitles (viewed), and the batch subtitle says native p50 "roughly triples". Still open: R10 (thread asymmetry, no CI on p50/p95). **New V nit (F5).** |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.45 | 9.30 | 9.15 | 9.3 | **9.3** (9.30) | 9.3 | 0.0 | Only the `_meta` restamp changed. |

### Summary

| Project | 12/01 (working tree) | 12/04 (`f741ea63`) | 12/09 (`484c4aca`) | At or above 9.0 |
|---|---|---|---|---|
| 01 | 8.7 | 8.8 | 8.9 | no |
| 02 | 8.6 | 8.8 | 8.8 | no |
| 03 | 9.0 | 9.0 | 9.0 | yes (thin, 9.05) |
| 04 | 8.7 | 8.9 | 8.9 | no (8.91) |
| 05 | 8.4 | 8.5 | 8.7 | no |
| 06 | 9.0 | 9.0 | 9.1 | yes |
| 07 | 8.9 | 9.0 | **8.8** | **no (F1)** |
| 08 | 8.9 | 9.0 | 9.0 | yes (thin, 9.05) |
| 09 | 9.1 | 9.2 | 9.2 | yes |
| 10 | 8.6 | 8.7 | 8.9 | no (8.89) |
| 11 | 9.0 | 9.1 | 9.1 | yes |
| 12 | 9.0 | 9.1 | 9.1 | yes |
| 13 | 8.6 | 8.7 | 8.9 | no (8.88) |
| 15 | 9.2 | 9.3 | 9.3 | yes |

7 of 14 are at or above 9.0, down from 8 at 12/04. The only cause is F1 in 07. Six of the seven non-07 projects that changed went up. Mean overall: 8.97 at 12/04, 9.01 now.

## Findings this round (new; none fixed)

**F1 — 07, important (code + copy).** The validation split is not temporal.
- `features.py:40` sorts the feature table by `["zone_id", "ts"]`. `build_features` filters train and test by date but keeps that order (`features.py:68-79`).
- `tune._hpo_window` (`tune.py:46-57`) and `arms._hpo_window` (`arms.py:99-102`) then:
  - take `train.tail(500_000)`, which is the last zone ids, not the "most-recent slice" the log line claims;
  - call `TimeSeriesCV(n_splits=4, gap=24).split(train.height)` on **row indices**.
- `model._temporal_val_split` (`model.py:118-127`, used for early stopping at `:257`) applies the same index split.
- `TimeSeriesCV`'s guarantee, "validation strictly after training (+ gap)", holds only for time-ordered rows. Here the "validation" block is the tail zones across their whole Jan–Sep history. The fit block holds other zones up to September. The 24-step "embargo" is 24 rows of one zone.
- The committed artifact shows it directly:
  - `validation_paired_intervals.json` has `fit_until` 2024-04-21 12:00 and `val_from` 2024-04-22 13:00. These are 25 rows apart but 25 *hours* apart, which happens only when consecutive rows belong to one zone.
  - It also has `n_zones = 16` and 39 seven-day blocks, about nine months of "validation".
- Effect:
  - Every "embargoed temporal validation" claim is false: `README.md:47,78`, `story.yaml:78,176`, docs `:21,31,50`.
  - The serving choice (3.165 vs 3.173 vs 3.182) was made on a zone holdout with contemporaneous leakage across zones.
  - The R6 intervals inherit the same split, and the zone-cluster CI rests on 16 clusters.
  - The Q4 test-window numbers (4.68 MAE, −8.4% / −15.0%) are unaffected, because the test split is a date cutoff (`features.py:68-75`).
- Fix (needs a handoff and a rerun): sort by `ts` (then `zone_id`) before the split, or split on a timestamp. Re-run HPO and selection. Rewrite or retract the embargo copy. Add a test that `val.ts.min() > fit.ts.max() + 24h`.

**F1 addendum (deepened 2026-12-09, reproduced read-only on local `data/features/train.parquet`).**
- `train.parquet`: 1,698,120 rows, 265 zones. `tail(500_000)` keeps **zones 187–265 only (79/265)**, all of Jan–Sep. HPO for every arm was tuned on 30% of the zones, picked by id.
- HPO validation: 16 zones; **99,995 of 99,995 rows are at or before the last fit timestamp**; one zone straddles fit and val. NN early stopping (`model.py:257`): 53 zones, same months.
- `tests/test_model.py:68` checks only index order on `n=1000` integers, which gives false confidence. `_bounded_train` and `fit_arm_pair` share the latent bug, which does not fire today (1.70M < 2M cap).
- Correction to the line above: the Q4 test *split* is clean, but the served model's hyperparameters, early stopping and selection all come from this split. A fix means refitting, and **the headline numbers may move**.
- Additional copy sites: `story.yaml:30` ("a time gap separates model tuning from the test months": there is no gap), docs `:180` (stale "no validation bootstrap CI"), and the generated diagram `apps/showcase-web/src/diagrams/auto/07-open-data-mobility-1.ts:19`.
- Design and handoff: `collaboration/designs/20261209-post-wave3-fixes/`.

**F2 — 01, copy (L).** The McNemar replay does not reproduce the committed S3 counts, and the copy splices the two runs.
- The replay has S3 recall@5 = 88/92 (0.9565; contingency 84/4/1/3) and S3 all-articles@5 = 0.891.
- The committed promotion numbers are 87/92 (0.9457) and 0.8804.
- `story.yaml:210`, `README.md:269-273` and docs `:233-237` quote "85 → 87 of 92" and then "4 vs 1 discordant". 4 vs 1 implies 85 → 88. `all-articles@5` "0.815 → 0.891" sits next to `story.yaml:253`'s "reached 0.8804".
- One sentence would fix it: say the paired replay re-ran both retrievers and measured S3 at 88/92 and 0.891 (one question more than the promotion run on each metric).

**F3 — 10, copy (L).** `README.md:54-56` says the MDE is "about 0.26 pp (derived from `ate_se_naive × 2.80`; not stored as a separate key)".
- `metrics.json` now stores `analysis.power.mde = 0.00205` (0.20 pp). It uses the control-rate variance in both arms (`evaluate.py:1656`).
- `ate_se_naive × 2.80` = 0.00258.
- Both formulas are defensible, but the README is now wrong on "not stored" and gives a different number. Cite the stored key, or state both forms.

**F4 — all projects, process (not scored).** No committed `metrics.json` matches its `dvc.lock` md5 (14/14 differ). The cause is that `scripts/stamp_metrics_meta.py` rewrites `_meta` after `dvc repro`, by design (its lineage check passes: "17 artifacts carry a valid _meta").
- So `dvc status` reports every evaluate stage as modified.
- The 12/04 evidence "05 md5 ≠ lock" was therefore not a valid staleness test on its own. 05's R1 is judged closed on regenerated content, not on hash equality.
- Options: exclude `_meta` from DVC tracking (write it to a sidecar), or re-commit the lock after the restamp. Owner decision (Q4 in OWNER-QUESTIONS).

**F5 — 13, visual nit (V).** The `backend_comparison_slope` title reads "ONNX and native p50 differ by at most 84% at every concurrency level".
- The figure shows ONNX **slower** at every level (×1.20–×1.84).
- The subtitle says "x-labels show ONNX/native p50 ratio", but the ratios are point annotations, not x-labels.
- Suggested title: "Native p50 is lower at every concurrency (ONNX ×1.20–×1.84)".

**F6 — 05, hygiene nit (Q).** `metrics.json` grew by 4,201 lines because `cost_delta_ci` and `cost_delta_ci_logreg` store every raw bootstrap delta. Persist the summary, and move the vectors to a sidecar if they are needed.

**F7 — 01/04/06/07, reproducibility nit (Q/T).** Four new Phase 2 artifacts have no DVC stage and no test:
- `retrieval_mcnemar.py`
- `sota_reference.py`
- `multiseed`
- `val_paired_intervals.py`

`sota_reference.py:54-55` loads the HF checkpoint without a pinned `revision`, and the artifact does not record the resolved commit.

## Plan items: status at `484c4aca`

| Item | Status | Evidence |
|---|---|---|
| R1 (05 evaluate rerun) | closed | regenerated `metrics.json`/`report.html`; OOF threshold |
| R3 (02 blend-edge interval) | open | `story.yaml:188` discloses it |
| R4, R14 (05 importance, fairness) | closed | `analysis.cost_permutation_importance`, `slices_calibrated` |
| R5 (06 multi-seed) | closed | `multiseed_alns.json` |
| R6 (07 validation noise) | **closed but invalid** | F1 |
| R7 (03 VUS-PR / baseline) | open | — |
| R8 (10 uncertainty, MDE, propensity) | closed | see 10 row; F3 copy |
| R9 (01 sealed set, cross-family judge) | open | S ceiling |
| R10 (13 thread-matched rerun) | open | `lgbm.py:25` `num_threads: 1` vs ONNX default |
| R11 (13 tolerance, sha, footprint) | closed | `params.yaml`, `metrics.json` `reproduction` |
| R12 (01 McNemar) | closed | F2 copy |
| R13 (04 DistilBERT) | closed | `distilbert_full_test_7600.json` |
| O1, Q15 (02 provenance) | closed | `evaluation_metadata.json:5`, `demo_payload.json:346` |
| O2 (02 `evaluate_m5_full`) | open | `frozen: true`, no lock entry |
| O3 (03 outs) | closed | `dvc.yaml:131-135` |
| O5 (08 gate wording) | closed | `remeasure_gate.json` |
| O7 (01 lock / taxonomy) | closed | `dvc.yaml`, `dvc.lock:127+` |
| Q5–Q8 (copy fixes 01/05/13) | closed | see rows |

## What blocks 9.0, per project below it

- **01 (8.875):** S 8.7 is capped by R9. With F2 fixed (L 9.1), the overall reaches 8.9. Getting to 9.0 needs R9, or Q and V at 9.0 as well.
- **02 (8.84):** R3 (S 8.5) and O2 plus the oversized modules (T 8.5).
- **04 (8.91):** the V 8.8 items (cascade 0–1 panel, confusion-matrix orientation) and `llm_cascade.json:5`. Fixing V alone to 9.0 gives 8.96 → 9.0.
- **05 (8.74):** V 8.2. Rebuild the figures and resolve the 6 "spec only" README rows.
- **07 (8.76):** F1.
- **10 (8.89):** F3 (L back to 9.1 gives 8.91). After that, V and T at 9.0.
- **13 (8.88):** R10 (S 8.2). F5 alone would bring V to 9.0 and the overall to 8.93.

## Verified this round

- Git: `git fetch`; `rev-parse main origin/main HEAD` are all `484c4aca`; ahead/behind 0/0; clean.
- `stamp_metrics_meta.py --check`: OK (17 artifacts).
- Repo gates and suites: all green (see `GATES.md`); ruff, mypy (286 files), 10 project suites + portfolio-core pass with unchanged counts.
- Recomputed or read from committed files:
  - 01: McNemar JSON contingencies.
  - 02: `curve_provenance`, `provenance_ref`, `rule`.
  - 04: DistilBERT JSON.
  - 05: `analysis` keys, NaN grep, copy sites.
  - 06: multi-seed summary.
  - 07: `validation_paired_intervals.json` window and zone counts, plus the `features.py`/`tune.py`/`arms.py`/`model.py`/`timecv.py` code path.
  - 08: `remeasure_gate.json` diff, and 0 "near-linearly" in `report.html`.
  - 10: `analysis.power`, cost model, deciles, DR/IPW, `models.py` diff. `ate_se_naive` × 2.80 = 0.00258.
  - 12: persisted CI keys.
  - 13: `params.yaml`, `reproduction`, figure titles.
- PNGs viewed: 13 `batch_throughput_curve`, `backend_comparison_slope`.

## Not verified

- 02 suite (about 350 s), 08, 11 and 15 suites were not re-run. Their code did not change since 12/04, except 09's `report.py`, which was re-run.
- `npm` test/lint/build and `mkdocs build --strict` were not run. They write build output, and the web app did not change in these commits (except one `plotlyToECharts` test).
- No reruns of R-items (Docker, HPO, McNemar replay, HF download). F1 is proven from code and the committed artifact's window bounds, not from re-running the split.
- Online: the HF checkpoint `textattack/distilbert-base-uncased-ag-news` is cited as public. Its local accuracy (0.9479) is consistent with the model card's reported AG News accuracy. I did not re-fetch the card this round.
