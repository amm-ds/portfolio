# Post-wave re-review: 12 Tabular ML lifecycle (2026-11-29, read-only, Opus)

Project: 12-tabular-ml-lifecycle (working tree, post-wave, uncommitted)
Prior grade (record): 8.8 (re-review-fixed: 8.8)
Sub-scores: C 9.0 · L 8.7 · R 9.0 · Q 8.7 · S 8.0 · T 9.0 · V 8.8
Axes: Contents 8.85 → 8.8 · Results 8.5 · Technologies 8.85 → 8.8 · Visualizations 8.8
Overall: (8.8 + 8.5 + 8.8 + 8.8) / 4 = 8.725 → **8.7** (midpoints rounded down; unrounded axes give 8.7375 → 8.7)
Verdict vs prior: down 0.1. The sign fix landed and reproduces exactly. Two problems hold the score down. First, the three new `metrics.json` keys come from no pipeline stage, so `dvc repro` would delete them. Second, the SOTA gap is still open: the copy says outright that there is no outside reference.

## Fix verification

- **feature_selection.json sign fix: correct.** sklearn's `permutation_importance` with `neg_mean_absolute_error` returns base score − permuted score, which equals MAE_perm − MAE_base. That is the MAE increase, so dropping the `-` (`features.py:234`) is right. The `data/feature_selection.json:66-83` values are now positive for the lags (168 h 80.70, 1 h 56.36, 24 h 24.20). I re-ran `select_features` in memory from `params.yaml` and `data/hour.parquet`. The permutation and MI values both match the committed file with a max diff of 0.0, the selected set matches (15 features), and the windows are 14,273 / 1,301 / 1,344 rows.
- **`analysis.permutation_val_mae_increase` (metrics.json): matches feature_selection.json key for key.** The order 168 h > 1 h > 24 h matches MI (1.0018 / 0.8783 / 0.7837). That supports the copy at `story.yaml:159-162`, `story.yaml:345-346` and `docs:42-43`. Two problems remain:
  1. The key is a hand-added duplicate. No code writes it: `grep` finds it only in `features.py:94`, which writes the contract.
  2. The test added at `tests/test_features.py:106` only checks that `cnt_lag_1h > 0` on synthetic data.
- **Not fixed: DESIGN.md:33.** It still says "train full length measures the damage". The ablation contradicts this: with dropout on, turning early stopping off improves validation MAE (35.13 → 32.81 and 35.21 → 33.36).
- **Not fixed: no SOTA framing.** The wave added an explicit disclaimer instead (`story.yaml:12-13`, `docs:66-67`, `DESIGN.md:62-64`).

## Why each sub-score is below 9.0

- **L 8.7:** The early-stopping sentence repeats about 7 times. The training section is 551 words against a 550 budget (lint warning). Raw MD5 hashes appear in reader copy (`story.yaml:249-251`, `docs:71-73`).
- **Q 8.7:**
  - `analysis.naive_baselines`, `analysis.permutation_val_mae_increase` and `serial_dependence_sensitivity.week.n_blocks` come from no DVC stage. `evaluate` rewrites `reports/metrics.json` and would drop all three, and the copy cites them.
  - `scripts/analyse_naive_baselines.py` is untracked, is not in `dvc.yaml`, and has no reproduce line.
  - `dvc.lock` hashes have drifted from the files on disk (details in gap 2).
- **S 8.0:** There is no outside placement. Gradient-boosted trees with lags, an Optuna budget and an MLP are a strong practical baseline. But no tabular foundation model (TabPFN-v2 / TabPFN-TS) and no cross-model ensemble is tried or discussed.
- **V 8.8:**
  - `model_comparison` draws only the lag-168 floor as its reference. The two stronger naive baselines (64.1, 65.5) are in the text but not on the figure.
  - No figure shows the permutation result, which is the second lens the copy relies on.
- **C 9.0, R 9.0, T 9.0:** at the bar.
  - R would rise if the gain were also reported against the best naive baseline: 64.07 − 23.76 = 40.30, with no interval.
  - T is held by the lock drift.

## Remaining gaps to 9.0 (ranked)

1. **SOTA placement.** Files: `story.yaml:12-13`, `docs/projects/12-tabular-ml-lifecycle.md:66-67`, `DESIGN.md:62-64`, plus a sentence in `story.yaml:350-353`. **Fix (copy-only):**
   - Replace the "no outside reference" sentence with verified placement:
     - GBDTs remain state of the art on medium-sized tabular data (Grinsztajn et al., NeurIPS 2022).
     - TabArena (arXiv 2506.16791) finds GBDTs still strong, foundation models leading on small data, and cross-model ensembles advancing the state of the art.
     - TabPFN-TS (arXiv 2501.02945) reports state-of-the-art covariate-informed forecasting on GIFT-Eval and fev-bench.
   - State the gap: no foundation-model or ensemble baseline was run, and a hand-written MLP losing to tuned LightGBM is the expected result. Do not quote benchmark numbers.
   - This lifts S to about 8.8. Reaching 9.0+ needs a TabPFN-TS or ensemble run on the frozen window (new run, owner funds).
2. **Orphan metrics keys.** Files: `src/tabular_ml_lifecycle/stages.py` (the `evaluate_core` path), `dvc.yaml:84-104`, `README.md:125-137`. **Fix (code, no retrain):**
   - Compute `naive_baselines` and `week.n_blocks` inside `evaluate`.
   - Either drop the duplicate `analysis.permutation_val_mae_increase` or copy it from `data/feature_selection.json` in `evaluate`, and add that file as an evaluate dependency.
   - Then delete or commit `scripts/analyse_naive_baselines.py`.
   - Owner restamps the lock with `dvc commit`. `dvc.lock:66-69` still holds `03d433b2…` while the file is now `163aecb2…`. The lock gives `f09ea244…` for `metrics.json` (`dvc.lock:245-248`, `dvc.lock:257-260`), but the file is now `a525ff50…`.
3. **Gain vs the best naive baseline.** File: `story.yaml:246-254`, `docs:66-79`. **Fix (new analysis, no retrain):** add a paired bootstrap of lag-24h MAE minus LightGBM MAE on the frozen window, using the committed `lightgbm.pkl` predictions (point 40.30), and report it beside the 49.2 floor gap.
4. **False DESIGN line.** File: `DESIGN.md:33`. **Fix (copy):** replace "measures the damage" with "early stopping helps with dropout off and hurts with dropout on (ablation)".
5. **Permutation copy.** File: `DESIGN.md:30` ("the three lenses agree on what matters"), `story.yaml:159-163`. **Fix (copy):**
   - The ridge permutation probe credits `temp` (2.75) over `atemp` (−0.08), the opposite of MI on that pair. Say that permutation cannot arbitrate a collinear pair and that MI decides the pruning.
   - Cite `analysis.permutation_val_mae_increase` as the source.
6. **Repetition and budget.** Files: `story.yaml:192-198, 227, 305-308, 354-356, 417-420, 504-505`; `docs:83-86`; `README.md:96-99`. **Fix (copy):** keep the early-stopping-by-dropout sentence once in training, once in results, and once in the caption, and cut elsewhere so the training section is ≤ 550 words. Move the MD5 hashes from reader copy into the README provenance note.
7. **Visualizations.** File: `reports/figures/model_comparison.json` (generated by the evaluate figure code). **Fix (figure code, no retrain):** add dashed reference lines for lag 24 h (64.1) and lag 1 h (65.5), and add a permutation panel or dots beside `mi_lollipop`.
8. **Cross-project (scored under 13, noted here).** `projects/13-model-serving/src/model_serving/features.py:198` still has `float(-m)`, and `projects/13-model-serving/data/models/feature_contract.json:64` keeps the negated values (`cnt_lag_1h` −56.36). **Fix:** the same one-character fix plus a contract regeneration in 13.

## Verified claims (recomputed from committed files)

| Claim | Recomputed | Match |
|---|---|---|
| Test MAE, LightGBM vs floor | 23.764 vs 72.976 | yes |
| Gain | 49.213 | yes |
| Hourly CI | [44.43, 53.99] | yes |
| Day-block CI | [37.37, 61.16] | yes |
| Week-block CI, 8 blocks | [33.00, 63.84]; 1,344 / 168 = 8.0 | yes |
| Validation MAE, LightGBM vs MLP | 31.94 vs 35.13 | yes |
| Validation tie interval | +3.19 [+1.79, +4.54] | yes |
| Naive lag 1 / 24 / 168 (from `features_test.parquet`) | 65.464 / 64.065 / 72.976 | yes |
| Ablation | 35.13 → 32.81; 35.21 → 33.36; argmin 29.52 (test 23.44); epochs 26 / 150 / 47 | yes |
| Table rows | every value | yes |
| MI 1.00 / 0.88 / 0.78; `atemp` 0.161 > `temp` 0.153; pruned r = 0.987 | as stated | yes |
| Permutation order 168 > 1 > 24 | probe re-run exactly | yes |

Contradicted:

- `DESIGN.md:33` (see gap 4).
- `DESIGN.md:30` "three lenses agree" fails for the temp/atemp pair (see gap 5).

## SOTA check (searched 2026-11-29)

- Grinsztajn, Oyallon, Varoquaux, NeurIPS 2022 (https://arxiv.org/abs/2207.08815): tree models remain state of the art at about 10K samples. Consistent with LightGBM beating the MLP. The article does not cite it.
- TabArena (https://arxiv.org/html/2506.16791v4): GBDTs are still strong, deep learning catches up with larger budgets and ensembling, foundation models excel on small data, and cross-model ensembles lead. The benchmark scope is i.i.d. tasks. Gap: there is no ensemble or foundation baseline, and the article does not say so.
- TabPFN-TS (https://arxiv.org/abs/2501.02945, v4 revised 2026-01-26): reports state-of-the-art covariate-informed forecasting on GIFT-Eval and fev-bench. It is the most direct untested challenger for this lag-plus-calendar setup.

## Gates run

- `uv run --frozen pytest -q` in project 12: 44 passed, exit 0.
- `uv run --frozen python scripts/lint_story_language.py`: exit 0, 0 errors. One project-12 warning: training section 551 / 550 words.
- In-memory re-run of `select_features` (no file writes): exact match.

## Stop conditions

No `dvc repro`, `dvc status`, `seal_read`, hosted or paid calls, benchmarks, or git mutations. I did not regenerate the figure PNGs and did not view figures visually; I read the JSON specs only. No file was edited except this report.
