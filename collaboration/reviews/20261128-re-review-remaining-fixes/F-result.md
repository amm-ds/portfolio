# Group F result — 07-open-data-mobility post-wave re-review

## Per-item results

- **Chronos-2 citation and external comparability — done:** `projects/07-open-data-mobility/story.yaml:358-371`, `docs/projects/07-open-data-mobility.md:115-128`, and `projects/07-open-data-mobility/README.md:202-215`: uncited comparator names → linked Chronos-2 (arXiv 2510.15821, Ansari et al., 2025), its covariate-informed zero-shot scope, and an explicit no-ranking caveat; added Forecaster/DMVST-VGNN links and why different grids/protocols prevent comparison with this 265-zone, one-hour, Q4-2024 paired-row MAE.
- **168 h model-comparison keys — done:** `projects/07-open-data-mobility/src/mobility/aligned_naive.py:140-144` and generated `reports/metrics.json:66-79`: hand-computed copy only → `gbm_tuned_vs_168h` (8.435330% reduction, ΔMAE −0.430775) and `gbm_xgb_tuned_vs_168h` (12.151863%, ΔMAE −0.620570), each on 584,590 paired rows; regenerated with `uv run python -m mobility.cli aligned-naive` (exit 0), reading saved parquets only.
- **Paired day-block and zone-cluster intervals — done:** `src/mobility/evaluate.py:157-273` now exposes the existing frozen-prediction bootstrap for explicit column pairs without changing the legacy wrapper's schema or draws; `src/mobility/aligned_naive.py:96-120` applies it to served/xGB versus aligned 24 h/168 h. Generated `analysis.aligned_seasonal_naive.paired_intervals` (`reports/metrics.json:80-184`) replaces “no confidence interval” copy in story `:412-426`, docs `:75-86`, README `:81-96`, and MODEL_CARD `:49-58`. Both 168 h seven-day intervals include zero (served [−1.139, 0.192], xGB [−1.349, 0.022]); both zone intervals exclude zero (served [−0.636, −0.244], xGB [−0.849, −0.409]).
- **Headline leads with the stronger naive baseline — done:** `story.yaml:2-4, 41-51, 167-171, 309-313, 518`, `docs/projects/07-open-data-mobility.md:6-14, 42-47`, and `README.md:73-80`: 15.0% versus aligned 24 h alone → lead with 8.4% versus aligned 168 h while also stating 15.0% versus aligned 24 h and the corresponding 4.68/5.11/5.50 MAE values.
- **Story states the missed accuracy gate — done:** `story.yaml:65-69`: “beat … by a clear margin” → the original at-least-20% gate plus “Not met” (15.0% versus aligned 24 h and 8.4% versus aligned 168 h).
- **TemporalNet comparison — done:** `story.yaml:393-397` and `docs/projects/07-open-data-mobility.md:63-67`: “neither neural net beats the aligned baselines” → TemporalNet is slightly worse than aligned 24 h (5.510 vs 5.504), while tuned TemporalNet beats aligned 24 h (5.178 vs 5.504) but not aligned 168 h (5.107); the differing row sets remain disclosed.
- **Green-retrained MAPE gain — done:** `README.md:141-144`: −18.5% → −18.8%, matching `reports/green_transfer.json` (66.4264% vs 81.8471%); the separate yellow-trained −18.5% statement is unchanged.
- **Run-ladder figure — done:** `src/mobility/evaluate.py:831-841`: stray visible `mae` legend → `showlegend=False`; served `gbm_tuned` now teal (`#2dd4bf`) instead of sharing the challenger blue. Regenerated JSON/HTML/PNG through `scripts/render_gbm_vs_nn.py` (exit 0); visual inspection confirms no stray legend and a distinct served bar.
- **Borough-error figure — done:** `src/mobility/evaluate.py:494-538`: “Persistence beats the GBM” using `gbm_mean` → “Stored 25 h lag beats served GBM in the Bronx (0.48 vs 0.51 MAE)” using `y_gbm_tuned` (with default-GBM fallback for fixtures). Regenerated JSON/HTML and new docs PNG through the project script; visual inspection confirms the title and values.
- **Aligned-analysis regression coverage — done:** `tests/test_aligned_naive.py:86-103` now checks both new 168 h keys, exact paired-row counts, protocol settings, point deltas, and both CI shapes; `tests/test_evaluate.py:154-158, 259-269, 298-309` checks legacy-schema preservation and both corrected figure payloads. Focused run: 12 passed, exit 0.

## Gates and exit codes

- `cd projects/07-open-data-mobility && uv run pytest -q -o addopts=""` — **exit 0; 70 passed in 572.84 s (0:09:32)**. No coverage-floor failure.
- `uv run ruff check src tests` — **exit 0**, all checks passed.
- `uv run ruff format --check src tests` — **exit 0**, 34 files already formatted.
- `uv run mypy src` — **exit 0**, no issues in 19 source files.
- `uv run python scripts/check_figure_axes.py` from repo root — **exit 0; 161 figures OK**; one unrelated project 04 `llm_cascade_comparison.json` over-wide-window warning.
- `uv run python scripts/check_figure_budget.py` from repo root — **exit 0; 0 over 500 KiB**.
- `uv run python scripts/lint_story_language.py` from repo root — **exit 0; 0 errors**; unrelated warnings remain in projects 03 and 09, none in 07.
- Scoped `git diff --check` — **exit 0**.

## Files touched in this phase

- `projects/07-open-data-mobility/src/mobility/aligned_naive.py`
- `projects/07-open-data-mobility/src/mobility/evaluate.py`
- `projects/07-open-data-mobility/tests/test_aligned_naive.py`
- `projects/07-open-data-mobility/tests/test_evaluate.py`
- `projects/07-open-data-mobility/scripts/render_gbm_vs_nn.py`
- `projects/07-open-data-mobility/reports/metrics.json`
- `projects/07-open-data-mobility/reports/figures/gbm_vs_nn.json`
- `projects/07-open-data-mobility/reports/figures/gbm_vs_nn.html`
- `projects/07-open-data-mobility/reports/figures/borough_mae.json`
- `projects/07-open-data-mobility/reports/figures/borough_mae.html`
- `projects/07-open-data-mobility/story.yaml`
- `projects/07-open-data-mobility/README.md`
- `projects/07-open-data-mobility/MODEL_CARD.md`
- `docs/projects/07-open-data-mobility.md`
- `docs/assets/projects/07-open-data-mobility/gbm_vs_nn.png`
- `docs/assets/projects/07-open-data-mobility/borough_mae.png` (new)
- `collaboration/reviews/20261128-re-review-remaining-fixes/F-result.md`

Other modified project 07 files visible in the shared working tree predate this phase and were not edited here.

## Invariants and follow-up

- New metric keys only: `analysis.aligned_seasonal_naive.gbm_tuned_vs_168h`, `.gbm_xgb_tuned_vs_168h`, and `.paired_intervals`. No existing committed model/sealed/RL metric value was intentionally changed; the aligned writer preserves `_meta` and unrelated JSON keys.
- No `dvc.lock`, `sealed_access.json`, or `test_episodes.json` changes; no `_meta` restamp, `dvc repro`, central generator, hosted/paid call, benchmark, or git mutation. Project 08's `bench_run_repeat.json` was not touched.
- No `OPEN_QUESTIONS.md` was needed. The Chronos-2 arm and DVC lock/provenance repairs remain owner decisions and were not started. `reports/metrics.json` is expected to need the owner's normal provenance/lock close-out after the new analysis keys are committed.
