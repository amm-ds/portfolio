# Group F keep-closing result — 07-open-data-mobility

Scope: the six ranked gaps in `collaboration/reviews/20261128-post-wave-rereview/keep-closing-gaps-plan.md`, checked against the current tree on 2026-11-29. No project source, copy, figure, report, or lockfile changes were made in this pass; the remaining DVC repair is owner-only.

## Per-item results

1. **No external anchor — skipped (closed in wave) for the copy-only gap; Chronos-2 arm not started (owner / Part B).**
   - `projects/07-open-data-mobility/story.yaml:356-367`, `docs/projects/07-open-data-mobility.md:115-126`, and `projects/07-open-data-mobility/README.md:202-213` link Chronos-2 to arXiv 2510.15821, describe its covariate-informed zero-shot relevance, and explicitly state that no arm was run. They also link Forecaster and DMVST-VGNN and explain why different grids, protocols, horizons, splits, and paired-row metrics prevent a published-number ranking.
   - The same-holdout Chronos-2 zero-shot arm remains a new-run owner decision and was not started. Recorded in `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`.

2. **168 h gains absent from the committed key — skipped (closed in wave).**
   - `src/mobility/aligned_naive.py:140-144` computes both comparisons through `_model_comparison`; `reports/metrics.json:13-18,27-32` contains `analysis.aligned_seasonal_naive.gbm_tuned_vs_168h` (8.435330% reduction, ΔMAE −0.430775) and `.gbm_xgb_tuned_vs_168h` (12.151863%, ΔMAE −0.620570), each on 584,590 paired rows.
   - The copy points to those keys rather than presenting unsupported hand arithmetic: `README.md:73-79`, `docs/projects/07-open-data-mobility.md:69-73`, and `story.yaml:397-408`. Regression coverage is in `tests/test_aligned_naive.py:92-103`.

3. **No interval on the corrected gains — skipped (closed in wave).**
   - `src/mobility/aligned_naive.py:96-112,125-126,144` applies the frozen-prediction paired bootstrap to served/xGB versus aligned 24 h/168 h. `reports/metrics.json:42-146` stores `analysis.aligned_seasonal_naive.paired_intervals`, with 2,000 resamples, seed 42, seven-day blocks, and zone clusters.
   - The former no-interval disclosures are replaced by interval tables and interpretation in `README.md:81-94`, `docs/projects/07-open-data-mobility.md:75-86`, and `story.yaml:410-422`. In particular, both served 168 h intervals are present: seven-day block [−1.139, 0.192] and zone cluster [−0.636, −0.244]. Tests assert both models, both horizons, both protocols, matching paired-row counts, and CI shapes at `tests/test_aligned_naive.py:88-103`.

4. **DVC wiring — blocked (owner decision); unchanged.**
   - The current wiring is still open: `dvc.yaml:109-129` leaves `reports/metrics.json` under `aligned_naive`, keeps `reports/figures` as an ordering dependency, and does not make `evaluate` depend on a separate aligned-analysis output. `src/mobility/aligned_naive.py:148-160` still updates `reports/metrics.json` directly.
   - `dvc.lock:256-281` has the stale `evaluate` output record and no `aligned_naive` stage. Repair requires the owner's DVC/provenance lock decision. Recorded in `OPEN_QUESTIONS.md`; no `dvc.yaml`, `dvc.lock`, `_meta`, or metric was touched.

5. **Story hides the gate miss and leads with the weaker baseline — skipped (closed in wave).**
   - `story.yaml:2-4` leads with 8.4% against aligned 168 h and also gives 15.0% against aligned 24 h; the docs hero mirrors this at `docs/projects/07-open-data-mobility.md:6-14`.
   - `story.yaml:64-67` restores the at-least-20% same-hour-yesterday gate and explicitly says **Not met**, with both corrected comparisons. The docs gate and disclosure appear at `docs/projects/07-open-data-mobility.md:29-38`.

6. **TemporalNet sentence imprecise — skipped (closed in wave).**
   - `story.yaml:391-395` and `docs/projects/07-open-data-mobility.md:63-67` now state that `temporal_net` is slightly worse than aligned 24 h (5.510 vs 5.504), while `temporal_net_tuned` beats aligned 24 h (5.178 vs 5.504) but not aligned 168 h (5.107). Both surfaces disclose the different model/baseline row sets.

**Fixed now:** none. Items 1–3, 5, and 6 were already closed; item 4 and the item-1 new arm are owner-only follow-ups.

## Gates and exit codes

Run from `projects/07-open-data-mobility` unless noted:

- `uv run pytest -q -o addopts=""` — **exit 0; 70 passed in 151.97 s (0:02:31)**; no coverage-floor failure.
- `uv run ruff check src tests` — **exit 0**; all checks passed.
- `uv run ruff format --check src tests` — **exit 0**; 34 files already formatted.
- `uv run mypy src` — **exit 0**; no issues found in 19 source files.
- `uv run python scripts/check_figure_axes.py` from repo root — **exit 0**; 164 figures OK, with one unrelated project-04 `llm_cascade_comparison.json` over-wide-window warning.
- `uv run python scripts/check_figure_budget.py` from repo root — **exit 0**; 0 figures over the 500 KiB warning line.
- Scoped `git diff --check -- collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md` — **exit 0**.

## Files changed in this pass

- `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md` — appended the group-F Chronos-2 new-arm and DVC/provenance owner decisions; pre-existing entries from other groups were preserved.
- `collaboration/reviews/20261128-re-review-remaining-fixes/F-keep-result.md` — this report.

No git mutation, `dvc repro`, `seal_read`, hosted/paid call, benchmark, central generator, lock edit, `_meta` restamp, or committed metric/sealed/RL value change was performed. Project 08's `bench_run_repeat.json` was not touched.
