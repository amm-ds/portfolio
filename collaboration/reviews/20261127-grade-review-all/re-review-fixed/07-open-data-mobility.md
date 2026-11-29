# Re-review of the fixed copy: 07 open data mobility (2026-11-28, read-only)

Prior record: 8.2. Pre-correction review: 8.2. Re-review overall: **8.3** (8.3125, rounded). Sub-scores C 8.8 · L 8.6 · R 8.4 · Q 8.6 · S 7.5 · T 8.6 · V 8.0. Axes: Contents 8.70, Results 7.95, Technologies 8.60, Visualizations 8.00. Arithmetic: 33.25 / 4 = 8.3125.

## Fix verification
1. Aligned 168 h comparison (`story.yaml:393–395`, `docs:67–70`): landed, with a wrong number. The GBM 8.4% is correct. "xGB 12.1%" mixes row sets: the paired value is (5.10679 − 4.48622) / 5.10679 = 12.15%, which rounds to **12.2%** (the original fix-list value). The 12.1426% figure in the re-review result combines full-row xGB MAE (584,855 rows) with naive MAE on 584,590 rows.
2. TemporalNet rows do not beat the aligned baselines (5.510 vs 5.504; 5.178 vs 5.107), with the row-set caveat: landed (`story.yaml:376–380`, `docs:61–65`).
3. "−34.6%" now reads "vs stored 25 h lag": landed (`docs:114`, `README:161–162`, `story.yaml` ~435). DESIGN.md sign corrected.
4. Issue-time wording: landed in `docs:22–24`, `README:45–47`, `story.yaml:79–80`, Protocol section. But `MODEL_CARD.md:54–55` now says the opposite.
5. Ladder caption says it shows only the stored 25 h naive: landed (`docs:72`, `story.yaml:17`).

## Remaining defects (ranked)
1. xGB 168 h gain should read 12.2%, not 12.1% (`story.yaml:395`, `docs:70`). Copy fix.
2. No uncertainty on the corrected headline: bootstrap intervals are against the stored 25 h lag (`docs:77`, `README:94`, `MODEL_CARD:65`). The 15.0% and 8.4% gains have no CI. New analysis, no new run.
3. `mobility.aligned_naive` has no pipeline stage or CLI command. `dvc.yaml:110–120` covers only `evaluate`, so `dvc repro` and `cli all` do not regenerate the headline key. The module and test are untracked and must be committed. `evaluate.py:953–956` keeps the prior `analysis` block. Small code fix.
4. `MODEL_CARD.md:54–55` contradicts the issue-time wording in `features.py:3–5` and every other page. Copy fix.
5. `docs:89–91` says weekly and daily lags dominate permutation importance; committed values put lag_1 first (3.31), then lag-168 (2.58) and lag-24 (2.48). Copy fix.
6. Ladder figure (`docs/assets/projects/07-open-data-mobility/gbm_vs_nn.png`): hides the corrected headline (no aligned 24 h or 168 h lines); legacy-MASE twin axis has odd ticks (0.7089…1.0387); dotted MASE 1.0 line reads as an MAE level; "temporal_net_tuned" x-labels clipped. Re-render, no new run.

Minor: `README:73–77` and `MODEL_CARD:49–53` omit the 168 h comparison. Flesch lint warnings on background (43.1) and training (44.3) against a floor of 45.

## Verified
- 15.0%: (5.50382 − 4.67602) / 5.50382 = 15.04%. Corrected MASE 4.67602 / 5.24347 = 0.892.
- xGB vs aligned 24 h: 18.49%. GBM vs aligned 168 h: 8.44% paired (8.43% unpaired).
- Legacy GBM vs stored lag: 28.25%.
- TemporalNet MAEs and aligned baselines match.
- Weather figure "3.5–8.1% lower" matches.
- Stored lag_24 equals target minus 25 h: 578,230 of 578,230 rows match.

## SOTA (2026-11-28)
- Chronos-2 (arXiv 2510.15821): zero-shot covariate handling and leads fev-bench on covariate tasks (authors' report). The project runs no foundation-model arm; `docs:99–101` says so and claims no ranking.
- No graph spatio-temporal model was run; disclosed at `docs:99–101`. Against its strongest simple baseline the served model is 8.4% better, a modest margin. S stays at 7.5.

## Gates run by reviewer
`pytest -o addopts=""` in project 07: 69 passed. `lint_story_language.py`: exit 0 (two 07 readability warnings). `check_headline_numbers.py`: OK. `mypy` on src: clean. `ruff check`: passed.

## Not run
No `dvc repro`, `seal_read`, hosted or paid calls, or benchmarks. Aligned analysis checked from committed values, not recomputed from parquet. `stamp_metrics_meta` not checked (expected to fail until restamp). No files edited; nothing committed.
