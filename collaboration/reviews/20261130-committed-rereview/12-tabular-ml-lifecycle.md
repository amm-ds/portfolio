# Committed re-review: 12 Tabular ML lifecycle

Date: 2026-11-30 · Tree: committed HEAD `2c23aa20` (read via `git archive HEAD`, not the dirty working tree) · Read-only, Opus
Prior grade: 8.7 (post-wave re-review, 2026-11-29)

| Axis | Sub-scores | Axis score | Reason |
|---|---|---|---|
| Contents | C 9.0 · L 8.9 | **8.95** | Story is complete and now places the result against Grinsztajn / TabArena / TabPFN-TS; L held by the undisclosed tuning-budget asymmetry between LightGBM and the MLP. |
| Results | R 9.1 · S 8.7 | **8.9** | Every headline reproduces exactly from committed metrics and local artifacts, and the formerly orphaned keys are now written by `evaluate`; S held because the gain against the strongest naive baseline has no committed interval. |
| Technologies | Q 9.0 · T 9.0 | **9.0** | `evaluate` now owns `naive_baselines`, `permutation_val_mae_increase` and `week.n_blocks`, adds `feature_selection.json` as a dependency, and asserts lag-168 = floor; 44 tests pass on the committed tree. The lock drift is excluded as an owner decision. |
| Visualizations | V 8.9 | **8.9** | `model_comparison` now draws the lag 1/24/168 references; no committed figure shows the permutation lens, and one README figure link is dead. |

**Overall: (8.95 + 8.9 + 9.0 + 8.9) / 4 = 8.9375 → 8.9** (up 0.2 from 8.7)

## Gaps to 9.0 (ranked)

1. **No interval for the gain over the strongest naive baseline (S).**
   - Where: `story.yaml:250-252`, `README.md:88-89` and `docs/projects/12-tabular-ml-lifecycle.md:79-81` all say "no paired interval is committed" for LightGBM vs lag 24 h (point 40.30).
   - Fix: compute it in `evaluate_core`. `src/tabular_ml_lifecycle/stages.py:455-462` already builds the lag predictions. Reuse the hourly, day and week bootstraps, write the result under `analysis.naive_baselines`, then cite it in the copy.
   - Reviewer check (not committed, my own seed): hourly gives roughly [36.1, 44.5] and day-block roughly [29.5, 51.7]. Both exclude zero, so the claim would strengthen.
2. **The tuning budgets differ and the copy never says so (S/L).**
   - LightGBM gets 50 Optuna trials or 240 s (`story.yaml:176-178`, `story.yaml:418`). The MLP gets one hand-fixed configuration (`params.yaml:27-38`).
   - The committed ablation (`metrics.json:analysis.ablation_post_freeze_diagnostics`) has two dropout-off rows at 29.52 and 29.64 validation MAE, both below LightGBM's 31.94.
   - So "LightGBM wins" partly reflects tuning effort. `story.yaml:353-365` frames the MLP's loss as "expected" from the literature without this caveat.
   - Fix: add one sentence in results and limits naming the budget difference, and add the remedy to the roadmap: an equal-budget MLP HPO or a frozen-protocol run of the best ablation variant.
3. **No committed figure shows the permutation lens (V).**
   - `features.py:286` (`mi_lollipop_figure`) plots MI only. The copy relies on permutation as the second lens, including the temp 2.75 vs atemp −0.08 disagreement (`story.yaml:163`, `DESIGN.md:30`).
   - Fix: add permutation dots or a second panel. This is figure code only, no retrain.
4. **Dead figure link (V/Q).**
   - `README.md:209` links `reports/figures/sensitivity_pruning_lags.html`, but that file is not committed. It is ignored by `reports/.gitignore:7`, and unlike the other HTML renderings it was never force-added.
   - Fix: commit the HTML, or point the link at the committed `reports/figures/sensitivity_pruning_lags.json` / `reports/sensitivity_pruning_lags.json`.
5. **Weak permutation tests (Q, minor).**
   - `tests/test_features.py:105` checks only key-set equality. `tests/test_stages.py:80` checks only the copy from the contract.
   - No test pins the sign convention (MAE increase > 0 for an informative feature) against a known-informative synthetic column.
6. **Copy density (L, minor).** The early-stopping-by-dropout sentence still appears in 4 reader surfaces (`story.yaml:195`, `README.md:97-98`, `docs:91-92`, `DESIGN.md:33`). It is acceptable but at the limit.

Excluded per instruction: the restamp-vs-lock and DVC lock commit for the new stages (`README.md:142-145` provenance note, `dvc.lock:72`), and the TabPFN-TS run (Part B).

## Fixes from the 2026-11-29 review: confirmed landed on HEAD

- Orphan metrics keys are now pipeline-generated (`stages.py:455-462, 487-492, 522-528`). `dvc.yaml:83` adds `feature_selection.json` to `evaluate`, and `scripts/analyse_naive_baselines.py` is gone.
- SOTA placement appears in `story.yaml:12-13, 358-365`, `DESIGN.md:62-70` and `docs:66-72`, with the gap stated ("No foundation-model or cross-model ensemble baseline was run").
- `DESIGN.md:33` now reads "early stopping helps with dropout off and hurts with dropout on (ablation)", which matches the ablation.
- `DESIGN.md:30` and `story.yaml:163` now say permutation cannot arbitrate the collinear temp/atemp pair.
- `model_comparison.json` carries the lag 168 / 1 / 24 h baseline traces.
- Story lint is clean (training-section budget warning gone).

## Verified claims

The 1,344-row frozen window was recomputed from local `data/features_test.parquet` (MD5 `33c945eb…`, the value the README names) and `data/models/lightgbm.pkl`, against committed `reports/metrics.json` and `data/feature_selection.json`.

| Claim | Recomputed | Committed artifact | Match |
|---|---|---|---|
| LightGBM test MAE 23.8 | 23.7636 | `lightgbm_hpo.mae` 23.7636 | yes (exact) |
| Floor (lag 168) 73.0 | 72.976 | `seasonal_naive.mae` 72.976 | yes |
| Lag 1 h 65.5 / lag 24 h 64.1 | 65.464 / 64.065 | `analysis.naive_baselines.mae_by_lag_hours` | yes |
| Gain 49.2; hourly CI [44.4, 54.0] | 49.213 | `mae_improvement_vs_floor_ci` [44.43, 53.99] | yes |
| Day [37.4, 61.2], week [33.0, 63.8], 8 blocks | n/a | `serial_dependence_sensitivity` [37.37, 61.16], [33.00, 63.84], `n_blocks` 8 | yes |
| Gain vs lag 24 h 40.30 | 40.302 | derivable from committed keys | yes |
| Val MAE 31.9 vs 35.1; tie interval +3.2 [+1.8, +4.5] | n/a | `validation_tie_interval` 3.19 [1.79, 4.54] | yes |
| Ablation 35.13→32.81, 35.21→33.36, argmin 29.5 (test 23.4) | n/a | `ablation_post_freeze_diagnostics` 35.131→32.814, 35.208→33.365, 29.520 / 23.441 | yes |
| Residual +13.7 for fitted 300–600; +4.3 overall | 13.709 (n=263); 4.302 | figure only, no metrics key | yes |
| Table rows (ridge 48.7/72.2/101.1, RF 26.1/42.4/62.5, MLP 27.2/40.4/47.7, val MAEs) | n/a | top-level runs + `analysis.val_mae` | yes |
| Permutation order 168 h > 1 h > 24 h; temp 2.75 vs atemp −0.08 | n/a | `feature_selection.json` = `analysis.permutation_val_mae_increase` | yes |

Contradicted claims: none found.

## Gate/tests run

| Command | Exit |
|---|---|
| `git archive HEAD <paths> \| tar -x -C <scratchpad>/head` (read-only export of the committed tree) | 0 |
| `PYTHONPATH=<export>/src uv run --frozen pytest -q -c <export>/pytest.ini --rootdir <export> <export>/tests` (committed source and tests; import path confirmed to the export) | 0 (44 passed) |
| `uv run --frozen python scripts/lint_story_language.py --projects-root <export>/projects --glossary <HEAD glossary.json>` | 0 (0 errors, 0 warnings) |
| `uv run --frozen python <scratchpad>/v12.py` (in-memory recompute of naive MAEs, LightGBM test MAE, gain vs lag 24 h with hourly/day bootstrap, residual slice; no file writes) | 0 |

Not run: `dvc repro`, `dvc status`, `seal_read`, hosted or paid calls, benchmarks, git mutations. I read figure JSON specs only and did not view them visually.
