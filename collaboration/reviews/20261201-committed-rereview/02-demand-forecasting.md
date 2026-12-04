# 02 · Demand Forecasting — grade re-review (cover-issues round)

- **Date:** 2026-12-01
- **Tree:** working tree = HEAD `2c23aa20` plus the uncommitted 2026-12-01 cover-issues edits (README, DESIGN, docs page, story, `dvc.yaml`, `m5_full_figures.py`, `m5_full_refit.py`, `m5_full_report.py`, `cli.py`, regenerated figures and `report.html`, four test files; new untracked `paired_intervals.json` and `m5_full_selection_origins.{html,json}`).
- **Scope:** `projects/02-demand-forecasting/`, `docs/projects/02-demand-forecasting.md`, served `reports_m5_full/report.html`.
- **Exclusion applied:** the selection-rule label disagreement between `metrics.json` and `demo_payload.json` is an owner decision and is not counted.
- **Prior review:** `collaboration/reviews/20261130-committed-rereview/02-demand-forecasting.md` (8.1).

## Scores

| axis | sub-scores | axis score | one-line reason |
|---|---|---|---|
| Contents | C 9.0 · L 8.5 | **8.7** | The served report now matches the story: 9 selection origins, an explicit "not like-for-like, roughly 19% worse than the winner" box, and the correct provenance path. README/docs/story disclose the gitignored parquet, the recursive carry-over columns, and the missing MinT arm. But two limit lines (README:152, docs:79) still say the vs-floor gap has no paired interval, which contradicts the new footnote and Artifacts entry. The report's figure is still titled "wave-32 catalog curves". |
| Results | R 9.0 · S 8.5 | **8.7** | The report's embedded curves are now the E9 0.6211 blend, guarded by a decode test. The new paired node bootstrap (blend − floor −0.2718 [−0.3000, −0.2461], −30.4% [−33.6%, −27.6%], reproduction Δ 0.0) gives the headline gap a real interval. The 0.0009 edge over `lgbm_pool_store` is still uncomputed (its cached forecast is missing), and that is disclosed honestly. |
| Technologies | Q 9.0 · T 8.5 | **8.7** | 217/217 project tests pass, ruff and format are clean, and mypy (root config) is clean. The parquet-dependent test is now skip-guarded with a committed-metadata check, and there is a new drift test on `report.html` copy and curves. A frozen `evaluate_m5_full` DVC stage now exists but has no lock entry and covers only metrics/metadata. `m5_full.py` and `m5_track.py` are still over 2k lines. |
| Visualizations | V 8.5 | **8.5** | Every figure now has axis titles. The champion bar has the `headline_interval` CI whisker, row-3 theme ticks are fixed, the bias axis is relabelled to %, and a new nine-selection-origin figure carries an honest "selection data, not independent tests" subtitle. Residuals: the whisker is not explained in the title or caption, and the pooling-panel `xaxis2` (plus sample-series row-3 title fonts) still miss theme colours. |
| **Overall** | mean(8.7, 8.7, 8.7, 8.5) = 8.65 | **8.6** | |

## Prior gaps: status

| # | prior gap | status |
|---|---|---|
| 1 | Served report contradicts the story and shows superseded curves | **Closed.** `m5_full_report.py` comparison box rewritten (n_sel from `metrics.json`, "not like-for-like", "roughly 19% worse"). `report.html` has "9 selection origins", no "winning ballpark", and `data_m5/PROVENANCE.md`. `test_served_report_html_has_current_protocol_and_e9_curves` decodes the embedded bdata and asserts the E9 first value (≈53.05), not 50.17. Residual label only: "Figure: wave-32 catalog curves" (see gap 3). |
| 2 | Catalog parquet called committed but gitignored; test depends on it | **Closed.** README/docs now call it local-only and gitignored. The test skips when it is absent and still checks the committed figure title. (Locally the parquet exists, so the skip branch was not exercised here.) |
| 3 | No paired uncertainty | **Mostly closed.** `paired_intervals.json` exists with blend − floor computed read-only from cached forecasts (seed 42+3601 = 3643, 41,957 nodes, 2,000 resamples). Recomputed relative CI: −0.29995/0.89290 = −33.6% and −0.24611/0.89290 = −27.6%, which match. Blend vs `lgbm_pool_store` is `not_computed` and disclosed. Per-origin dispersion is now shown as a figure. |
| 4 | Demo curves mix strategies without saying so | **Mostly closed** on README/docs (recursive carry-over is stated). `demo_payload.json:346` `curve_provenance` still says "the wave-32 catalog run: every candidate fit at the test origin". The story caption for the sample series has no strategy caveat, although the blend members shown are both direct refits, so that one is acceptable. |
| 5 | Figure hygiene | **Mostly closed.** See Visualizations residuals. |
| 6 | Smaller truth-in-copy | **Partly closed.** Closed: README full-panel wording, docs "deterministic", the README:112 run-on (moved to DESIGN), "an extended", and the report provenance path. Open: `evaluation_metadata.json:5` `provenance_ref` still points to `data_m5/raw/PROVENANCE.md`. The report masks this with a string `.replace()` in `m5_full_report.py:224` instead of fixing the source (`m5_full.py`). `portfolio.yaml` techniques still list PyTorch / Optuna / conformal bands / MinT, while the M5 surface now explicitly says there is no MinT arm and no calibrated band. |
| 7 | Tooling | **Partly closed.** A frozen `evaluate_m5_full` stage was added. See gap 4 below. Module size is unchanged. |

## Gaps to 9.0 (ranked)

1. **Two limit lines still deny the paired interval that now exists (Contents L, Results S).**
   - `docs/projects/02-demand-forecasting.md:79` says "(2,000 resamples; the vs-floor gap has no paired interval)". The same page's Artifacts list (line 91) gives the paired CI.
   - `README.md:152` says "the headline gap has no paired bootstrap CI", contradicting the README:110-114 footnote.
   - Fix: reword both to "the vs-floor gap's paired interval is in `paired_intervals.json`; the edge over `lgbm_pool_store` has none". Add both strings to `test_readme_numbers.py` as banned stale phrases.
2. **Edge over the best single is still unbounded (Results S).**
   - `paired_intervals.json` `convex_ensemble_vs_lgbm_pool_store.status = not_computed`, because the `lgbm_pool_store@1940` forecast is not cached (about 4-5 CPU-h refit).
   - The story's "blend leads" framing relies on this 0.0009 gap. The disclosure is honest, but S stays below 9 until the interval exists or the story states plainly that the blend and best single are tied within noise.
   - Note: the refit is a compute run and is outside this read-only review.
3. **Stale provenance labels on demo and report surfaces (Contents L, Results R).**
   - `report.html` figure heading "Figure: wave-32 catalog curves" labels curves that are now the E9 0.6211 blend.
   - `demo_payload.json:346` `curve_provenance` says "the wave-32 catalog run: every candidate fit at the test origin". This conflicts with `catalog_meta.json`'s carried-over note and the new README wording.
   - `evaluation_metadata.json:5` `provenance_ref` still has the broken `data_m5/raw/PROVENANCE.md`. It is patched by `.replace()` at render time (`m5_full_report.py:224`) instead of at the source (`m5_full.py` writer).
4. **The DVC stage is a placeholder, not drift detection (Technologies T).**
   - `dvc.yaml` `evaluate_m5_full` is `frozen: true`, has no `dvc.lock` entry, and lists only `metrics.json` (metrics) and `evaluation_metadata.json` (outs). `report.html`, `figures/`, `demo_payload.json`, `headline_interval.json`, and `paired_intervals.json` have no stage.
   - Both outputs are git-tracked, so a cached `outs` will clash with SCM ("already tracked by SCM") on any `dvc commit`. They need `cache: false`.
   - `m5_full.py` and `m5_track.py` are still over 2k lines.
5. **Viz residuals.**
   - The ensemble's CI whisker on `m5_full_candidate_ranking` is not explained in the title, subtitle, or story caption (story:244). A lone ±0.07 whisker beside eight bars that are 0.0009 apart invites misreading. Say "whisker: node-bootstrap 95% CI of the blend level; other bars have none".
   - `m5_full_pooling_panel` `xaxis2` and `m5_full_sample_series` `xaxis2` have no theme tick, grid, or line colours, and the sample-series `xaxis3`/`yaxis3` title fonts are unthemed.
   - `m5_full_selection_origins` labels `lgbm_pool_store` as "best single fit". On the selection origins, `lgbm_pool_storecat` had the better screen (0.6939 vs 0.7073), so the subtitle should say "best single on test".
6. **Manifest techniques overclaim (Contents C).** `portfolio.yaml:4-10` lists PyTorch, Optuna, conformal bands, and MinT. The presented M5 track has none of them, and the README/story now explicitly say there is no MinT arm and no calibrated band. Scope the list to the presented track or tag the items as synthetic/UCI-track.

## Verified claims

- **Paired interval** (`paired_intervals.json`): delta −0.271847 equals 0.62105 − 0.89290. The CI and relative CI match the README/story/docs text. Seed 3643 = 42 + 3601. Reproduction deltas are 0.0.
- **Selection-origins figure:** the per-origin y values for floor, `lgbm_pool_store`, and blend equal `metrics.json` `selection.*.official_wrmsse_per_origin` exactly, and the x values are the nine committed origins (2016-03-20 … 2016-05-15). The blend beats the floor at every origin.
- **Candidate-ranking whisker:** error_y +0.07631 / −0.06227 on the ensemble, which reconstructs [0.5588, 0.6974] = `headline_interval.json` ci95. All other bars are 0.
- **Report box:** it uses `len(metrics["origins"]["selection"])` = 9. The "~0.520 … roughly 19% worse" text is consistent with 0.6211/0.520 = 1.194.
- **Prior headline numbers** (test WRMSSE table, per-level, zero-day, classes, panel) are unchanged in `metrics.json`. The presented copy still quotes them correctly, and the `test_readme_numbers.py` tests pass.

## Gate/tests run

All commands were run in-repo on the working tree.

| command | exit | result |
|---|---|---|
| `uv run --frozen pytest projects/02-demand-forecasting -q -o addopts=""` | 0 | 217 passed, 4 warnings (pandas FutureWarning), 354 s |
| `uv run --frozen ruff check projects/02-demand-forecasting` | 0 | All checks passed |
| `uv run --frozen ruff format --check projects/02-demand-forecasting` | 0 | 69 files already formatted |
| `uv run --frozen mypy projects/02-demand-forecasting/src` (root config, as in the AGENTS.md gate) | 0 | Success: no issues in 34 source files. (Running with the project-local `--config-file pyproject.toml` reports 62 import-untyped errors, which come from that config, not the code.) |
| read-only Python/JSON recomputation of the figure and interval values | 0 | all matched |

Not run, per the rules: `dvc repro`/`dvc commit`, `evaluate-m5-full`, `seal_read`, refits, benchmarks, and hosted calls. The untracked `paired_intervals.json` and `m5_full_selection_origins.*` must be committed with this round, or the new tests and docs references break on a clean checkout.
