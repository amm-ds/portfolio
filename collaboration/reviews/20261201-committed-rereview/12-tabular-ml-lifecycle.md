# Committed re-review: 12 Tabular ML lifecycle

Date: 2026-12-01 · Tree: HEAD `2c23aa20` plus uncommitted edits from the 2026-12-01 cover-issues round (working tree read directly) · Read-only, Opus
Prior grade: 8.9 (committed re-review, 2026-11-30)

| Axis | Sub-scores | Axis score | Reason |
|---|---|---|---|
| Contents | C 9.1 · L 9.0 | **9.05** | The tuning-budget asymmetry (50 Optuna trials or 240 s vs one hand-fixed MLP config) is now named in results, limits and docs, with the remedy stated. L held by one imprecise ablation number and copy density. |
| Results | R 9.1 · S 9.0 | **9.05** | The lag-24 h gain now carries an interval, hourly [35.99, 44.80], and I reproduced it exactly. S held because the number comes from a CLI printout, not a committed metrics key, and only the hourly interval is cited. |
| Technologies | Q 9.0 · T 9.0 | **9.0** | `evaluate_core` now computes hourly, day and week lag-24 h intervals. A read-only `naive-gain-interval` CLI and a `rebuild-mi-lollipop` figure-only CLI were added, and tests cover both. 44 tests pass. Committed `metrics.json` does not yet hold the new key the stage code writes. |
| Visualizations | V 9.1 | **9.1** | `mi_lollipop` is now two panels: MI stems beside validation permutation dots, with a zero reference. The regenerated JSON carries both traces (`x`, `x2`, 16 points each). The dead README link now points to committed files, but to a raw Plotly JSON rather than a rendered page. |

**Overall: (9.05 + 9.05 + 9.0 + 9.1) / 4 = 9.05 → 9.0** (up 0.1 from 8.9)

## Prior gaps: status

| # (2026-11-30) | Gap | Status |
|---|---|---|
| 1 | No interval for gain over lag 24 h | **Mostly closed.** `stages.py:466-495` computes hourly, day and week intervals into `analysis.naive_baselines.gain_vs_lag_24h_ci`. The copy (`story.yaml:252-255`, `README.md:89-91`, `docs:80-82`) cites hourly [35.99, 44.80], seed 46. The value is sourced from the `naive-gain-interval` printout, because committed `reports/metrics.json` does not contain the key yet (evaluate was not re-run). |
| 2 | Tuning budgets differ, undisclosed | **Closed.** `story.yaml:353-362`, `README.md:99-109` and `docs:89-98` name both budgets, say the win "partly reflects tuning effort", cite the 29.52 / 29.64 dropout-off rows, and give the remedy (equal-budget MLP HPO or a frozen-protocol run of the best variant). |
| 3 | No figure for the permutation lens | **Closed.** `features.py:286-357` adds the right-hand panel. The caption (`story.yaml:499-500`) and the takeaway say that permutation cannot arbitrate temp/atemp. `test_figures.py:110-122` pins the trace values and axis title. |
| 4 | Dead README figure link | **Closed (weakly).** `README.md:217` links the committed `reports/figures/sensitivity_pruning_lags.json` and `reports/sensitivity_pruning_lags.json`. The link resolves, but a reader gets a Plotly spec, not a figure. |
| 5 | Weak permutation tests | **Largely overstated last round.** `tests/test_features.py:106` already asserts `perm_val_mae_increase["cnt_lag_1h"] > 0`, which pins the sign for an informative feature. Still missing: a near-zero check on a known-noise column. Very minor. |
| 6 | Copy density | **Open.** The early-stopping-by-dropout sentence is still in 4 surfaces (`story.yaml:196`, `README.md:102`, `docs:93`, `DESIGN.md:33`). The new tuning-budget sentence adds 3 more repeats. |

## Gaps to the next half-point (ranked)

1. **The lag-24 h interval is not in a committed artifact (S/Q).**
   - `stages.py:557` writes `naive_baselines.gain_vs_lag_24h_ci`, but `reports/metrics.json` has no such key. Every surface cites a stdout printout instead.
   - The `evaluate` stage code now differs from the lockfile. Refreshing it is the owner's lock decision (excluded), but until then the copy should say the value is reproducible via the CLI rather than imply a committed key. It does say this today.
   - After the owner re-runs `evaluate`, point the copy at `analysis.naive_baselines.gain_vs_lag_24h_ci`.
2. **Only the hourly lag-24 h interval is cited (S).**
   - For the floor comparison, the copy gives hourly, day and week intervals because serial dependence widens them. The lag-24 h comparison gets only hourly.
   - Reviewer recompute (seeds 47 and 48, matching the code): day-block [29.70, 52.29], week-block [33.04, 47.09] (8 blocks). Both exclude zero, so adding them strengthens the claim at no cost.
3. **Imprecise ablation number (L, truth in copy).**
   - `story.yaml:361-362` says the two dropout-off rows have "their `23.4` test score". The committed test MAEs are 23.44 (wd off) and 23.57 (wd on), which round to 23.4 and 23.6.
   - Fix: "23.4 and 23.6 test scores", or name only the argmin row.
4. **Sensitivity figure has no rendered page (V, minor).** `README.md:217` now links raw JSON. Force-add `reports/figures/sensitivity_pruning_lags.html` like the other figures so the link opens a chart.
5. **Copy density and wrapping (L, minor).**
   - The early-stopping sentence appears 4 times and the tuning-budget caveat 3 times. Keep the full form in one surface and shorten the others to a pointer.
   - `story.yaml:255` and `docs:89` exceed the wrap width of the surrounding paragraphs.

Excluded per instruction: lock/restamp drift for `evaluate` (owner decision) and the TabPFN-TS run (Part B).

## Verified claims

The 1,344-row test window was recomputed in memory from local `data/features_test.parquet` (MD5 `33c945eb1ffc6a9a9bdf76332cbf506b`, the value the README names) and `data/models/lightgbm.pkl`, using the project's own `paired_bootstrap_deltas` / `paired_block_bootstrap_deltas`.

| Claim | Recomputed | Committed artifact | Match |
|---|---|---|---|
| LightGBM test MAE 23.8 | 23.7636 | `lightgbm_hpo.mae` | yes |
| Lag 24 h MAE 64.1; gain 40.30 | 64.0655; 40.3019 | `naive_baselines.mae_by_lag_hours["24"]` | yes |
| Lag-24 h hourly CI [35.99, 44.80], 2,000 resamples, seed 46 | [35.994, 44.799] | none (CLI printout only) | yes (exact) |
| Two dropout-off rows 29.52 / 29.64 val vs LightGBM 31.94 | n/a | `ablation_post_freeze_diagnostics` 29.520 / 29.636; `learning_curves` 31.939 | yes |
| "their 23.4 test score" | n/a | 23.441 / 23.571 | partly (second row is 23.6) |
| 50 Optuna trials or 240 s; MLP hand-fixed | n/a | `params.yaml`, `story.yaml:423` | yes |
| Permutation panel values | n/a | `mi_lollipop.json` trace `permutation importance` on `x2`, 16 points; test pins equality with `perm_val_mae_increase` | yes |
| Floor rows (49.2, [44.4, 54.0], [37.4, 61.2], [33.0, 63.8], 8 blocks) | unchanged from 2026-11-30 | `metrics.json` | yes |

Contradicted claims: none. One imprecise claim (gap 3).

## Gate/tests run

| Command | Exit |
|---|---|
| `uv run --frozen pytest -q -o addopts="" projects/12-tabular-ml-lifecycle` | 0 (44 passed) |
| `uv run --frozen python scripts/lint_story_language.py` | 0 (14 stories, 0 errors, 0 warnings) |
| `uv run --frozen python <scratchpad>/v12b.py` (in-memory lag-24 h hourly/day/week bootstrap; no file writes) | 0 |

Not run: the project's `naive-gain-interval` CLI (the sandbox denied it; I recomputed the same thing in memory), `dvc repro`, `dvc status`, `seal_read`, hosted or paid calls, benchmarks, git mutations. I read figure JSON specs only and did not view them visually.
