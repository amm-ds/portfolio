Project: 07 — Urban Mobility Demand Intelligence (open data mobility)
Reviewer: Opus, read-only, 2026-12-01, working tree = HEAD 2c23aa20 + uncommitted 2026-12-01 cover-issues edits (src/mobility/transfer.py, src/mobility/evaluate.py, README.md, story.yaml, docs/projects/07-open-data-mobility.md, four figure JSONs, docs gbm_vs_nn.png and borough_mae.png)
Prior grade (2026-11-30, committed tree): 8.8
Sub-scores: C 9.1 · L 8.9 · R 9.0 · S 8.7 · Q 8.9 · T 8.9 · V 8.9
Axes: Contents 9.0 · Results 8.8 · Technologies 8.9 · Visualizations 8.9
Overall: 8.9. Contents (9.1+8.9)/2 = 9.00. Results (9.0+8.7)/2 = 8.85 → 8.8 (midpoint rounded down). Technologies (8.9+8.9)/2 = 8.90. Visualizations 8.9. Mean (9.0+8.8+8.9+8.9)/4 = 8.90.
Verdict vs prior: up 0.1.

Excluded per owner decision and not counted: the `aligned_naive` lock entry and the `evaluate` ↔ `aligned_naive` DVC cycle (prior gap 4, now fully excluded), the Chronos-2 arm (Part B), and the missed 20% gate.

## Prior gaps: status

1. Headline 8.4% without uncertainty: **closed.** short_version and docs blockquote now lead with the 15.0% (robust under both protocols) and state the 168 h seven-day-block CI [−1.139, 0.192]; TL;DR, background, outcome bullet, "In plain terms" and README:75-77 add "within seven-day-block noise; significant under zone clusters". CI values match `paired_intervals.comparisons.gbm_tuned_vs_168h` (day_block [−1.1387, 0.1919], zone_cluster [−0.636, −0.244]).
2. Unquantified validation margins with unequal budgets: **closed at the minimum (copy) level.** README:78-81, docs:43-47 and roadmap (story.yaml:527) state the margins, the 30-vs-15 trial budget and "no validation CI". The full fix (validation-window paired bootstrap) is not done, so S rises only partly. A new copy error was introduced (see gap 1 below).
3. "Measured peak RAM near 2 GB": **closed.** docs:20-21, story.yaml:313-314 and :511-512 now say "within an 8 GB budget (peak RSS is not committed)".
4. DVC cycle: excluded by owner decision this round.
5. Figure labels: **mostly closed.**
   - Ladder tick now reads "stored 25 h lag" (evaluate.py:818; gbm_vs_nn.json x[0]; docs PNG re-rendered and checked visually) and the grey colour rule still applies.
   - green_transfer subtitle now uses one convention; see the transfer.py check below.
   - actual_vs_pred legend now says `gbm_tuned`. The subtitle rewrite is still wrong (gap 2 below).
6. Weather wording: **partly closed.** README:188-189 now says "hours on rain days (daily GHCN PRCP ≥ 1 mm broadcast to all 24 hours)". docs:110 still says "rainy-hour/dry-hour", and no per-group n is shown for EWR or Staten Island.
7. README borough MAE for `gbm_mean`: **closed.** README:157-158 labels it pre-HPO and gives the served 14.3 / 0.51.

## transfer.py sign-convention check

- Change (src/mobility/transfer.py:171-185): deltas are now `(model − naive) / naive × 100`, so negative means lower error, and the subtitle says "(negative = lower error)". One convention for MAE, RMSE and the retrained control. Correct.
- Recomputed from reports/green_transfer.json: tuned MAE (0.2962 − 0.212)/0.212 = +39.7% → "+40%"; RMSE (0.9082 − 1.1001)/1.1001 = −17.4% → "−17%"; retrained MAE (0.1805 − 0.212)/0.212 = −14.86% → "−14.9%". The committed figure JSON title matches these values exactly.
- Tests do **not** pin the claim. tests/test_transfer.py asserts only the substrings "Mixed transfer", "wins on RMSE" and "green-trained control" plus bar order. Flipping the sign back, or dropping "negative = lower error", passes all 70 tests. See gap 3.
- Minor: the rewrite dropped "and MAPE" from the wins clause (the yellow-trained model also wins on MAPE, 66.7% vs 81.8%), and precision is mixed (+40%, −17%, −14.9%).

## Axis scores

- **Contents 9.0:**
  - C 9.1: the story now leads with the robust comparison and states the 168 h result's uncertainty everywhere it is quoted.
  - L 8.9: the uncertainty and RAM fixes are done. One new misattribution (docs:44) and one rounding inconsistency (3.174 vs 3.173). One weather line in docs is still unchanged.
- **Results 8.8:**
  - R 9.0: headline numbers, CIs, validation MAEs and the green transfer deltas reproduce from committed artifacts.
  - S 8.7: the selection caveat is now disclosed, but there is still no validation-noise estimate behind "validation picks gbm_tuned".
- **Technologies 8.9:**
  - Q 8.9: ruff, mypy and 70 tests are clean. The DVC cycle is excluded. The new sign convention and the "stored 25 h lag" relabel have no test pinning them.
  - T 8.9: unchanged; the stack fits the problem.
- **Visualizations 8.9:** the ladder, transfer and top-5 legend fixes are good. The actual_vs_pred subtitle is garbled and claims a 14-day window for full-holdout MAEs.

## Gaps to 9.0 (ranked)

1. **docs:43-45 attributes LightGBM's validation MAE to the default GBM (L).** Copy-only fix.
   - Text: "Tuning moves the default GBM only within noise (`3.165` vs `3.174` val MAE across 30 vs 15 trials, no val CI)".
   - 3.174 is `lgbm_tuned` (hpo_lgbm.json best_val_mae 3.173486, 15 trials). It is not the default `gbm_mean`. The 30-vs-15 budget is gbm vs lgbm, not tuned vs default.
   - 3.173486 rounds to 3.173 at three decimals. story.yaml:178, :426, DESIGN.md:242 and README:105 say 3.173. README:80 and docs:44 say 3.174.
   - Fix: split the sentence. Tuning-vs-default stays a test-side "within noise" claim, and the validation margins are named per challenger (lgbm 3.173, xgb 3.182 vs 3.165). Use 3.173 throughout.
2. **actual_vs_pred_top5 subtitle is garbled and its window is wrong (V, L).** Re-render from committed predictions; no fit.
   - src/mobility/evaluate.py:482-487 produces "stored 25 h lag on the 14-day holdout — MAE 4.68 vs naive 6.52". The reference got moved to the head of the sentence, where it reads as the subject.
   - `_mae` (evaluate.py:474-477) averages over the full `preds` frame, not the 14-day `window`. 4.68 / 6.52 equal the full-holdout MAEs in metrics.json (gbm_tuned 4.6763, naive_lag24 6.5175). So "on the 14-day holdout" is false.
   - Fix: "Full Q4 holdout: served GBM MAE 4.68 vs stored 25 h lag 6.52; panels show the first 14 days". Or compute `_mae` on `window` and say so.
3. **The transfer sign convention and the ladder relabel are not pinned by tests (Q).** Test-only fix.
   - tests/test_transfer.py:26-27 checks substrings that survive a sign flip.
   - Add asserts: "negative = lower error" is in the title, "(+40%)" for the losing MAE, and "(-17%)" for RMSE, using the fixture values (0.296 vs 0.212 → +40%; 0.908 vs 1.10 → −17%).
   - Add one test that `fig_gbm_vs_nn` renders x[0] == "stored 25 h lag" with the grey colour.
4. **Serving selection still has no validation-noise estimate (S).** New analysis on committed validation predictions. The copy caveat is in place, so this is the remaining half of the prior gap: run a paired bootstrap of gbm_tuned vs xgb/lgbm on the embargoed validation window, or a seed/trial-budget-matched re-tune of lgbm and xgb at 30 trials.
5. **Weather wording in docs and per-group n (L).** Copy-only fix.
   - docs:110 still says "rainy-hour/dry-hour". Match README:188 ("hours on rain days").
   - The evaluate.py:545 docstring "rain (PRCP ≥ 1 mm) hourly demand" is acceptable, but EWR 1.08× and Staten Island 0.93× still lack sample counts.
6. **Minor (V, L).**
   - green_transfer subtitle dropped the MAPE win and mixes precision (+40% / −17% / −14.9%).
   - green_transfer x tick and borough_mae legend still show the raw key `naive_lag24`. Their subtitles explain it, so this is cosmetic.

## Verified claims

- 168 h CIs: day_block [−1.1387, 0.1919] and zone_cluster [−0.6361, −0.2437], point −0.4308. These match the copy in story.yaml, README and docs.
- Validation MAEs: gbm 3.165204 (30 trials), lgbm 3.173486 (15), xgb 3.18172 (15) from hpo_*.json. The margins 0.008 and 0.017 match the roadmap line.
- Green transfer deltas: +39.7% / −17.4% / −14.86%. They match the re-rendered green_transfer.json title.
- Full-holdout MAEs: gbm_tuned 4.6763 and naive_lag24 6.5175. These equal the actual_vs_pred subtitle values, which confirms gap 2.
- gbm_vs_nn.json x[0] = "stored 25 h lag" in both panels. The PNG was inspected: the grey bar, the teal served bar and the aligned reference lines are present.
- actual_vs_pred_top5.json trace names: actual, gbm_tuned, temporal_net.
- All other numbers verified on 2026-11-30 are unchanged by this round (no payload or predictions changed).

## Gate/tests run

- `uv run pytest -o addopts="" -q -p no:cacheprovider` (projects/07-open-data-mobility): 70 passed, exit 0.
- `uv run ruff check src tests scripts`: all checks passed.
- `uv run mypy src`: no issues in 19 source files.
- `uv run python scripts/lint_story_language.py` (repo root): 14 stories, 0 errors, 0 warnings.
- Read-only python3 one-liners against reports/metrics.json, reports/green_transfer.json, reports/models/hpo_*.json and reports/figures/*.json.
- Not run, per constraints: `dvc repro`, `dvc status`, `seal_read`, CLI stages, training, benchmarks, hosted or paid calls, git mutations.
