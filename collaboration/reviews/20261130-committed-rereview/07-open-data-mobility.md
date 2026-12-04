Project: 07 — Urban Mobility Demand Intelligence (open data mobility)
Reviewer: Opus, read-only, 2026-11-30, committed tree HEAD 2c23aa20 (no working-tree changes under projects/07 or docs/projects/07)
Prior grade (2026-11-29, uncommitted tree): 8.4
Sub-scores: C 9.0 · L 8.8 · R 9.0 · S 8.5 · Q 8.7 · T 8.9 · V 8.8
Axes: Contents 8.9 · Results 8.7 · Technologies 8.8 · Visualizations 8.8
Overall: 8.8. Contents (9.0+8.8)/2 = 8.90. Results (9.0+8.5)/2 = 8.75 → 8.7 (midpoint rounded down). Technologies (8.7+8.9)/2 = 8.80. Visualizations 8.8. Mean (8.9+8.7+8.8+8.8)/4 = 8.80.
Verdict vs prior: up 0.4. Most of the 2026-11-29 gaps are closed in the commit:
- 168 h keys are committed.
- Aligned paired intervals are committed.
- story.yaml states the gate miss (story.yaml:63-67).
- The TemporalNet sentence is fixed.
- The README MAPE figure is now −18.8%.
- The ladder now has no stray legend and marks the served bar in its own teal color.
- The borough_mae title uses the served GBM.
- Chronos-2, Forecaster and DMVST-VGNN are cited.

Excluded per owner decision and not counted: the missing `aligned_naive` lock entry, the Chronos-2 arm (Part B new run), and the missed 20% gate.

## Axis scores

- **Contents 8.9:**
  - C 9.0: the story is complete and leads with the stronger baseline. The gate miss is stated in the story, docs and README.
  - L 8.8: the 8.4% headline does not say its seven-day-block CI crosses zero. "Measured" peak RAM has no committed evidence.
- **Results 8.7:**
  - R 9.0: every headline number reproduces from the committed parquets with an independent script, to the third decimal.
  - S 8.5: intervals are reported honestly, but the 168 h gain is not robust under day blocks. Serving selection rests on validation margins of 0.008–0.017 MAE with unequal trial budgets and no validation-noise estimate.
- **Technologies 8.8:**
  - Q 8.7: ruff, mypy and 70 tests are clean. A hidden stage cycle remains: `evaluate` reads a key that the downstream `aligned_naive` writes.
  - T 8.9: Polars streaming, DVC, checksum-pinned inputs, conformal bands, a scheduled drift workflow, and a typed service registry. All fit the problem well.
- **Visualizations 8.8:** the ladder and borough figures are now truthful. Three small encoding and label problems remain: the `naive_lag24` tick, a mixed sign convention in the green transfer figure, and a "day over day" subtitle.

## Gaps to 9.0 (ranked)

1. **The headline 8.4% is stated without its uncertainty (L, S).** Copy-only fix.
   - Where: story.yaml:2-4, story.yaml:43-48, story.yaml:513, docs/projects/07-open-data-mobility.md:6-8 and :12-13, README.md:74-76.
   - The served-vs-aligned-168 h seven-day-block 95% CI is [−1.139, 0.192]. It includes zero (metrics.json `analysis.aligned_seasonal_naive.paired_intervals.comparisons.gbm_tuned_vs_168h.day_block.ci95`).
   - The body tables disclose this (README:85-86, docs:85-86). The short_version, TL;DR and "In plain terms" lines do not.
   - Fix: add "(within day-to-day noise under seven-day blocks; significant under zone clusters)" to the 168 h clause, or lead with the 15.0% vs aligned 24 h, which is robust under both protocols.
2. **Serving selection rests on unquantified validation margins with unequal search budgets (S).** New analysis on committed validation predictions, or a copy-only caveat.
   - Validation MAEs: gbm 3.1652 (30 trials), lgbm 3.1735 (15 trials), xgb 3.1817 (15 trials). Sources: reports/models/hpo_gbm.json, hpo_lgbm.json, hpo_xgb.json.
   - The incumbent got twice the trials. On test, xGB beats it with a CI that excludes zero ([−0.265, −0.115]).
   - The copy presents "validation selects gbm_tuned" as decisive (README:89-93, docs:44-46, story.yaml:524-525). It gives no validation interval and does not mention the unequal budget.
   - Fix (minimum): one sentence stating the 0.008/0.017 validation gaps and the 30-vs-15 budget. Fix (full): a validation-window paired bootstrap using the existing protocol.
3. **"Measured peak RAM near 2 GB" has no committed evidence (L, R).**
   - Where: docs/projects/07-open-data-mobility.md:22 ("measured"), story.yaml:312-313 and story.yaml:510.
   - A grep of README, DESIGN, MODEL_CARD, SERVING, reports/*.json and src found no RSS or peak-memory record. DESIGN.md:7 states only the < 8 GB budget.
   - Fix: commit a measurement (for example `/usr/bin/time -l` max RSS for the `features` and `train` stages) to a reports JSON and cite it, or drop "measured" and the 2 GB figure.
4. **Hidden stage cycle in the DVC wiring (Q).** The lock entry itself is excluded; this gap is about the wiring.
   - Where: dvc.yaml:109-129, src/mobility/evaluate.py:954-960.
   - `evaluate` reads `analysis.aligned_seasonal_naive` from reports/metrics.json to draw the ladder reference lines. That key is written only by the downstream `aligned_naive` stage, so a clean `dvc repro` draws gbm_vs_nn without the lines.
   - `evaluate` still writes metrics.json without declaring it.
   - `aligned_naive` depends on `reports/figures` only to force stage order.
   - This also weakens the "one command" claims (docs:32, story.yaml:73, story.yaml:521-522).
   - Fix: write `reports/aligned_naive.json` from `aligned_naive`, depending only on `data/features` and `predictions.parquet`. Then make `evaluate` depend on that file and declare metrics.json under `metrics:`.
5. **Figure labels (V).** Re-render from committed artifacts; no model fit.
   - src/mobility/evaluate.py:832-841: the ladder's x tick still reads `naive_lag24`, although that bar is the 25 h lag. The committed reports/figures/gbm_vs_nn.json x[0] is "naive_lag24". Relabel it "stored 25 h lag".
   - src/mobility/transfer.py:174-182: the green_transfer subtitle mixes sign conventions. It reads "MAE 0.30 vs naive 0.21 (-40%)", where −40% means worse, then "wins on RMSE (+17%)" and "MAE 0.18 (+15% vs naive)", where + means better. Use one convention and say what it means.
   - src/mobility/evaluate.py:483: the actual_vs_pred_top5 subtitle says "day over day … vs naive 6.52". That naive is the stored 25 h lag, not day-over-day. The legend also says "gbm", not served `gbm_tuned`.
6. **Weather wording (L).** Copy-only fix.
   - README.md:183 and the docstring at src/mobility/evaluate.py:541-544 say "rainy hours" and "hourly demand". Precipitation is daily GHCN PRCP broadcast to every hour (DESIGN.md:49 "weather joined on date"; story.yaml:47). So "rainy hour" means "hour on a day with ≥ 1 mm".
   - The EWR (1.08×) and Staten Island ratios come from tiny volumes, and no sample counts are shown.
   - Fix: say "hours on rain days" and add the n per group.
7. **Minor (L):** README.md:153 quotes per-borough MAE for `gbm_mean`, not the served `gbm_tuned` (Manhattan 14.2 vs 14.3). Switch to the served model or label why.

## Verified claims

Recomputed from committed files: data/features/test.parquet and reports/models/predictions.parquet via an independent polars script, plus reports/metrics.json, green_transfer.json, drift/*.json and hpo_*.json.

- **Aligned baselines:** aligned 24 h MAE 5.50382 and aligned 168 h MAE 5.10679 on 584,590 paired rows. Served gbm_tuned 4.67602 and xGB 4.48622 on the same rows. Reductions: 15.040% / 18.489% vs 24 h and 8.435% / 12.152% vs 168 h. All match the committed `gbm_*_vs_24h` and `gbm_*_vs_168h` keys and the copy (15.0 / 18.5 / 8.4 / 12.2).
- **Robustness:** a stricter within-test-only pairing gives 5.515 (24 h) and 5.156 (168 h), so the direction holds.
- **Corrected MASE:** 0.8918 = 4.67602 / 5.24347. Matches 0.892.
- **Aligned paired intervals:** all eight CIs in README:80-83 and docs:80-83 match `paired_intervals.comparisons` to three decimals. Settings: 2,000 resamples, seed 42, 92 days, 265 zones.
- **Stored lag_24 offset:** target − 25 h for 578,230 / 578,230 rows.
- **Run table:** all seven rows (MAE, RMSE, MAPE, legacy MASE) match metrics.json. ΔMAE vs the stored lag matches `deltas` (28.39 / 28.25 / 31.16 / 29.69 / 15.46 / 20.55).
- **Stored-lag paired intervals:** the four rows match `paired_intervals`.
- **p90 coverage:** 90.795% overall, recomputed from `y_p90_tuned`. Per borough: Manhattan 91.4, Queens 89.6, Brooklyn 88.6, Bronx 91.4, N/A 84.7, Staten Island 98.5. All match.
- **Conformal:** 90.69 → 91.49% coverage; mean band height 7.032 → 7.124 (+0.091). Matches.
- **Bronx:** stored 25 h lag 0.483 vs served gbm_tuned 0.507, recomputed. Matches the borough_mae title "0.48 vs 0.51". The lag beats every GBM arm in the Bronx, EWR and Staten Island.
- **Permutation importance:** lag_1 3.311, lag_168 2.576, lag_24 2.477, hour 1.120 (decoded from the committed figure JSON). Matches.
- **Weather ratios:** N/A 0.895, Unknown 0.900, Queens 0.919, Staten Island 0.928, Manhattan 0.965, Brooklyn 1.009, Bronx 1.030, EWR 1.080. Match the copy.
- **Validation MAEs:** 3.165 / 3.182 / 3.173. Match hpo_*.json.
- **Green transfer:**
  - Yellow-trained tuned model: RMSE −17.4%, MAPE −18.5%.
  - Retrained model: MAE −14.9%, RMSE −37.4%, MAPE −18.8%.
  - Rows: 197,160 test, 337,080 train. All match green_transfer.json.
- **Drift:**
  - 2024-11: +8.19%.
  - 2024-12: +7.90%.
  - 2025-01: MAE 4.442 (−5.0%), MAPE 59.6%, −34.6% vs stored lag, p90 coverage 87.4%.
  - All match reports/drift/*.json.
- `.github/workflows/drift-observatory.yml` exists.

Unverified: "measured peak RAM ≈ 2 GB" (see gap 3). The live API example (JFK 223.827 / 251.811) was not re-executed.

## SOTA note

Chronos-2 (arXiv 2510.15821), Forecaster (arXiv 1909.04019) and DMVST-VGNN (arXiv 2007.15189) are now cited with correct non-comparability framing (README:198-211, docs:115-126, story.yaml:356-366). The Chronos-2 arm is an owner-excluded Part B run and is not counted.

## Gate/tests run

- `uv run pytest . -q -p no:cacheprovider` (projects/07-open-data-mobility): 70 passed, 0 failed, exit 0. There were coverage-plugin "no data" warnings only.
- `uv run ruff check src tests scripts`: all checks passed, exit 0.
- `uv run mypy src`: no issues in 19 source files, exit 0.
- `uv run python scripts/lint_story_language.py` (repo root): 14 stories, 0 errors, 0 warnings, exit 0.
- `uv run python <scratchpad>/recheck07.py` and `recheck07b.py`: independent read-only recompute of the aligned baselines, Bronx MAE and p90 coverage, exit 0.
- Not run, per constraints: `dvc repro`, `dvc status`, `seal_read`, CLI stages, hosted or paid calls, benchmarks, git mutations.
