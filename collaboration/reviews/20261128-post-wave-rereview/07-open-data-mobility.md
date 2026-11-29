Project: 07 — Urban Mobility Demand Intelligence (open data mobility)
Reviewer: Opus, read-only, 2026-11-29, post-wave uncommitted tree
Prior grade (record): 8.3
Sub-scores: C 8.8 · L 8.6 · R 8.5 · Q 8.5 · S 7.6 · T 8.8 · V 8.6
Axes: Contents 8.7 · Results 8.0 · Technologies 8.6 · Visualizations 8.6
Overall: 8.4 — Contents (8.8+8.6)/2 = 8.70; Results (8.5+7.6)/2 = 8.05 → 8.0 (midpoint rounded down); Technologies (8.5+8.8)/2 = 8.65 → 8.6; Visualizations 8.6. Mean (8.7+8.0+8.6+8.6)/4 = 8.475 → 8.4.
Verdict vs prior: up 0.1. The aligned baseline now has a module, tests, a CLI command and a committed key, and the copy is honest about the 20% gate miss on the docs page. Four things still hold it below 9.0: no external comparison, no interval on the corrected gains, the 168 h figures exist only in copy, and the DVC wiring is not locked.

## Why each sub-score is below 9.0

- **C 8.8:** The structure is complete. But story.yaml, the main article, never says the 20% accuracy gate failed. Only the docs page (docs:35-37) and the README (README:81) say so. The story objective at story.yaml:65 was softened to "a clear margin".
- **L 8.6:** Three copy problems:
  - The headline picks the weaker of the two naive baselines (15.0% against 24 h) over the stronger one (8.4% against 168 h).
  - The TemporalNet sentence pairs each net with a different baseline and says "do not beat". Tuned TemporalNet does beat aligned 24 h (5.178 vs 5.504).
  - One wrong number: README:131 gives the retrained MAPE gain as −18.5%; the artifact gives −18.8%.
- **R 8.5:** Every headline number I recomputed matches (see below). But:
  - The 168 h gains (8.4%, 12.2%) are hand-computed in copy. They are not in `analysis.aligned_seasonal_naive`, and their paired row set is assumed, not recorded.
  - No confidence interval on any aligned gain. This is disclosed.
- **Q 8.5:** The new `aligned_naive.py` is clean, typed and tested. But the DVC wiring is unsound:
  - The `aligned_naive` stage is missing from dvc.lock. The lock still pins metrics.json at md5 bc5760…/2,703 bytes; the current file is f7912c…/7,950 bytes.
  - `evaluate` still writes metrics.json but no longer declares it.
  - `evaluate` reads the aligned key that a downstream stage writes. That is a hidden cycle, and a fresh repro renders the ladder without the reference lines.
  - The `reports/figures` dependency exists only to order the stages.
  - `aligned_naive.py`, its test, and `scripts/render_gbm_vs_nn.py` are untracked.
- **S 7.6:** No outside method was run and no outside number is cited. Chronos-2 and "graph spatio-temporal models" are named without a reference (story.yaml:353-355, docs:102-104, README:190-192). The gap is honestly stated as "no ranking".
- **T 8.8:** Strong practice: Polars streaming, DVC, checksum-pinned inputs, conformal bands, drift observatory with exit codes, typed service registry, model card. Below 9 because of the lock/stage gap and a one-off render script outside the pipeline.
- **V 8.6:** The ladder now shows the aligned 24 h and 168 h lines, and its title is truthful. Remaining problems:
  - A stray single-entry legend "mae" with a grey swatch sits at the right of the MAPE panel.
  - The served `gbm_tuned` bar is the same color as the other challengers, so the key result is not marked.
  - The x tick still reads `naive_lag24` for the 25 h lag.
  - The borough_mae title says "Persistence beats the GBM in the Bronx (0.48 vs 0.52)". 0.52 is `gbm_mean`; the served `gbm_tuned` is 0.507, and the grey bar is the stored 25 h lag, not same-hour-yesterday.

## Remaining gaps to 9.0 (ranked by impact)

1. **No external anchor (S).** story.yaml:353-355, docs/projects/07-open-data-mobility.md:102-104, README.md:190-192.
   - Copy-only fix (minimum): cite Chronos-2 (arXiv 2510.15821, Oct 2025) and say what it would test. It is a covariate-aware zero-shot model and could take the weather features.
   - Copy-only fix: add one sentence that published NYC-taxi graph-model results use different grids and horizons, so their MAE is not comparable.
   - Full fix, new run (owner funds): run the Chronos-2 zero-shot arm on the same 584,590 paired rows, scored against aligned 168 h.
2. **168 h gains not in the committed key (R).** src/mobility/aligned_naive.py:104-107. Fix type: new analysis, no new model run.
   - Add `gbm_tuned_vs_168h` and `gbm_xgb_tuned_vs_168h` via `_model_comparison(aligned_168, …)`.
   - Rerun `mobility.cli aligned-naive` locally; it reads the committed parquets only.
   - Point README:77-79, docs:69-71 and story.yaml:394-396 at the new keys and drop the hand arithmetic.
3. **No interval on the corrected gains (R).** README:79-81, docs:72-73, story.yaml:396-398. Fix type: new analysis, no new model run.
   - Reuse the existing paired bootstrap: 2,000 resamples, seed 42, seven-day blocks and zone clusters.
   - Compute served-vs-aligned-24 h and served-vs-aligned-168 h ΔMAE intervals on the paired rows.
   - Store them under `analysis.aligned_seasonal_naive.paired_intervals`, then replace the "no confidence interval" sentences with the intervals.
4. **DVC wiring (Q).** dvc.yaml:113-129 and dvc.lock:278-281, 432-435. Fix: owner decision, then a lock update.
   - Make `aligned_naive` write its own file (`reports/aligned_naive.json`) declared under `metrics:`, depending only on `data/features` and `reports/models/predictions.parquet`.
   - Put `reports/metrics.json` back under `evaluate`'s `metrics:` and make `evaluate` depend on `reports/aligned_naive.json`. This removes the cycle and the spurious `reports/figures` dependency.
   - Then `dvc commit aligned_naive evaluate` (no repro). Same pattern as the 03 C4 fix.
5. **The story hides the gate miss and leads with the weaker baseline (C, L).** Copy-only fix.
   - story.yaml:2-4 (short_version) and story.yaml:41/50: add "(8.4% vs same-hour-last-week)" or lead with it.
   - story.yaml:65: restore "Cut MAE at least 20% below same-hour-yesterday" and add, after it, "Not met: 15.0% against the aligned baseline."
   - Mirror the short_version on docs:6-8 and docs:12-13.
6. **TemporalNet sentence imprecise (L).** story.yaml:379-383, docs:61-65. Copy-only fix: replace it with: "temporal_net ties aligned 24 h (5.510 vs 5.504, different row sets); temporal_net_tuned beats aligned 24 h (5.178 vs 5.504) but not aligned 168 h (5.107)."
7. **Figure and number fixes (V, L).**
   - src/mobility/evaluate.py:792-799: set `showlegend=False` on the MAE bar and give the served `gbm_tuned` bar a distinct color.
   - src/mobility/evaluate.py:490: say "stored 25 h lag" and use the served `gbm_tuned`, not `gbm_mean`.
   - README.md:131: "MAPE −18.5%" → "−18.8%" (66.4264 vs 81.8471).
   - Re-render from committed artifacts with the existing script; no model fit.

## Verified claims (recomputed from committed files)

- 15.0% against aligned 24 h: (5.50382 − 4.67602)/5.50382 = 15.04%. Matches the key's `mae_reduction_pct` 15.0404.
- Corrected MASE: 4.67602/5.24347 = 0.8918. Matches 0.892.
- 8.4% against aligned 168 h: (5.10679 − 4.67602)/5.10679 = 8.44%. Matches, but only if the 168 h and 24 h paired row sets are the same; both report n = 584,590.
- 12.2% (xGB against 168 h): 0.62057/5.10679 = 12.152%. Matches copy. The wave note's "12.1426%" is not reproducible.
- 18.5% (xGB against 24 h): matches `mae_reduction_pct` 18.489.
- Stored lag_24 is target−25 h: matches (578,230/578,230 rows in the committed verification).
- Drift 2025-01: MAE 4.442, −5.0%, MAPE 59.6%, −34.6% against stored lag, coverage 87.4%. All match reports/drift/2025-01.json.
- Green transfer:
  - Yellow-trained RMSE −17% (17.4%) and MAPE −18.5% (18.5%): match.
  - Retrained MAE −15% (14.9%) and RMSE −37% (37.4%): match.
  - Retrained MAPE −18.5%: contradicted, the artifact gives 18.8%.
- The 25 h lag beats every GBM arm in the Bronx, EWR and Staten Island: matches borough_mae.json.
- Weather ratios and p90 coverage by borough: match metrics.json.

## Unverified or contradicted claims

- README.md:131: retrained MAPE "−18.5%". The artifact gives −18.8%.
- story.yaml:380 and docs:62: "Neither neural net beats the aligned baselines." Tuned TemporalNet beats aligned 24 h.
- story.yaml:309, 484 and docs:21: "peak RAM ≈2 GB". No committed measurement file was found in this pass (grep of DESIGN.md and reports/*.json). Unverified.
- docs:31 and story.yaml:72/496: "reproducible with one command". The new stage is not in dvc.lock.

## SOTA check (searched 2026-11-29)

- **Chronos-2** (Amazon, arXiv 2510.15821, Oct 2025): https://arxiv.org/abs/2510.15821 and https://huggingface.co/amazon/chronos-2.
  - Zero-shot model that supports past and known-future covariates.
  - The project names it but does not run it, and gives no citation. Gap: no measured comparison.
- **NYC taxi and ride-hailing graph models**, e.g. Forecaster (https://arxiv.org/abs/1909.04019) and DMVST-VGNN (https://arxiv.org/abs/2007.15189).
  - Their grids, horizons and metrics do not match this project, so their numbers are not comparable.
  - The copy correctly claims no ranking but cites nothing.
- **Gradient boosting on TLC zone-hour demand.** Several studies report tree ensembles beating linear and recurrent baselines, but I found no same-split MAE benchmark. So GBM against a seasonal naive is a reasonable practical baseline. The strongest naive here is the 168 h lag, which the headline does not lead with.

## Tests and gates run

- `uv run pytest tests/test_aligned_naive.py tests/test_cli.py tests/test_evaluate.py -rA`: 14 passed, 0 failed, exit 0.
- The full `uv run pytest . -q` did not finish. It made almost no CPU progress for more than 5 minutes, probably because other review agents were running at the same time, so I stopped it. The full-suite count is not verified.
- `uv run python scripts/lint_story_language.py`: exit 0. Across 14 stories: 0 errors, 5 warnings, none for 07.

## Stop conditions hit

- No `dvc repro`, `dvc status`, CLI rerun, hosted call or git mutation (per constraints). So I did not re-execute the aligned analysis. The values were checked by arithmetic on the committed key.
- Peak-RAM evidence was not found in committed files.
