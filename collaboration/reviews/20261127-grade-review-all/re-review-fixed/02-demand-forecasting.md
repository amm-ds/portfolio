# Re-review of the fixed copy: 02 demand forecasting, Walmart M5 full panel (2026-11-28, read-only)

Prior record: 8.9. Prior Opus re-review: 9.0. Re-review overall: **9.0** (8.9625, rounded). Sub-scores C 9.2 · L 9.0 · R 9.1 · Q 9.0 · S 8.6 · T 9.0 · V 8.9. Axes: Contents 9.10, Results 8.85, Technologies 9.00, Visualizations 8.90. Arithmetic: 35.85 / 4 = 8.9625.

## Fix verification
1. "dvc repro covers the synthetic track only": landed (`README.md:214`). Matches `dvc.yaml`, whose stages are the synthetic prepare/features/hpo/train/evaluate.
2. 42,840 → 41,957 valid nodes for the interval: landed (`story.yaml:186`, `docs/projects/02-demand-forecasting.md:70`). `headline_interval.json` gives `n_valid_nodes` 41957. Other 42,840 mentions refer to hierarchy size and are correct.
3. "one command" → "multi-day extended run": landed (docs `:19–20`). Wording has a problem; see gap 2.
4. Outside the list, all checked: duplicated "nine earlier origins" sentence removed (`story.yaml:186`); PROVENANCE path corrected to `data_m5/PROVENANCE.md` (README `:32`, `:173`; file exists); "wave-30" → "stability screen" in `m5_full.py` and the `metrics.json` `ensemble.rule` string (code and payload match; hand edit of a committed payload, so `_meta` needs the expected restamp); M5-winner sentence added (`story.yaml:144`, README `:115–118`, docs `:54–57`).

## Remaining gaps
1. `docs/llms.txt:21` says "official hierarchical WRMSSE 0.6161", the superseded blend; the committed champion is 0.6211. This is the machine-readable discovery surface. Copy fix.
2. Docs `:19–20` says the evaluation "was a multi-day extended run, logging about 1.35M seconds". `story.yaml:127` and `:214` say this is summed compute and no single-machine wall-clock figure is supported. 1.35M s is about 15.6 days of summed compute, not a duration. Copy fix.
3. Docs `:63–64` attributes "1.04–1.15 learned vs 1.38–1.39 floor" to the item×store level. At item×store the learned range is 1.041–1.074 and the floor 1.383; 1.15 is AutoETS at item level. `story.yaml:146` says "three item-grain levels" correctly. Copy fix.
4. `README.md:109` (repo root) gives `cd projects/02-demand-forecasting && uv run dvc repro` as the generic reproduce command; for 02 this rebuilds only the synthetic track. Copy fix.
5. No neural or foundation-model arm (N-HiTS, TFT, Chronos); the 19% gap to the winner has no interval. Disclosed. New run.
6. The 30.4% gap over the floor has no paired interval. Disclosed. New analysis, no new run.

## Verified (from `reports_m5_full/`)
- Ensemble 0.62105 vs floor 0.89290: −30.445%.
- Interval [0.5588, 0.6974], 2,000 resamples, 41,957 nodes.
- Total level 0.3143 vs 0.5600 (43.9% cut, 0.246 gap); item×store absolute gap 0.341; store level 0.461 vs 0.718.
- Pooled fits 0.6219 / 0.6225 / 0.6459 vs global 0.6601; Tweedie 0.6473.
- Zero-day accuracy 66.6% vs 57.2%; selection-origin range 23.58%–41.65%.
- Spike-capture challenger interval [0.00178, 0.00307].
- 27,736 of 30,490 series intermittent; runtime 1,348,530.6 s.
- 0.6211 / 0.520 = 1.194 (about 19% worse).

## Unverified or contradicted
- `docs/llms.txt:21` (0.6161): contradicted.
- Docs `:19–20` "multi-day extended run": implies a wall-clock duration nothing committed supports.
- Docs `:63`: range attributed to the wrong level.

## SOTA (2026-11-28)
- Nixtla datasetsforecast M5 page: winner YJ_STU at 0.520 total WRMSSE, second place 0.528. Confirms the cited 0.520; the project's 0.621 is about 19% worse, which the article states.
- No published WRMSSE for Chronos or TimesFM on M5 found; a 2025 foundation-model M5 paper (arXiv 2507.22053) gives no comparable headline. The article already says those models are not benchmarked.

## Gates run by reviewer
`lint_story_language.py`: exit 0, none for 02. `pytest` in project 02: exit 0 (pass count not captured; one pandas FutureWarning at `tests/test_m5_full.py:1015`).

## Not run
No `dvc repro`, `seal_read`, hosted calls, or benchmarks. Figures and `report.html` not regenerated; V scored from committed payloads and captions. `stamp_metrics_meta --check` not re-run (expected to fail until restamp). No files edited; nothing committed.
