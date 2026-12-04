# Group A result — Projects 02 + 12 (committed-tree re-review)

Date: 2026-12-01 · Scope: `cover-issues-plan.md` Group A (Items 1, 4, 5, 14) · Base: working tree on `main` (`2c23aa20`, including prior `A-keep-result.md` edits).
Hard constraints honored: no commits, no pushes, no `dvc.lock` edits, no `_meta` restamps, no `dvc repro`, no `seal_read`, no hosted/paid calls, no model refits, no edits to committed `metrics.json`, `demo_payload.json`, `headline_interval.json`, `sealed_access.json`, `test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, or `CONSOLIDATED.md`. Owner-decision exclusion (02 selection-rule disagreement) untouched.

---

## Per-item outcomes

### Item 1 (Project 02 — BLOCKING): `catalog_forecasts.parquet` listing & clean-checkout test
- **Status:** **done**
- **Old → New:**
  - `projects/02-demand-forecasting/tests/test_m5_full_refit.py:242-260`: unconditionally called `pd.read_parquet(REPORTS / "catalog_forecasts.parquet")` (which fails with `FileNotFoundError` on a clean checkout because `*.parquet` is gitignored at root `.gitignore:29`) → verifies committed `m5_full_sample_series.json` title/weights unconditionally, then skips only the parquet-rebuild portion via `if not parquet_path.exists(): pytest.skip(...)` when the local gitignored parquet is absent. Parquet is **not** committed.
  - `projects/02-demand-forecasting/README.md:195-204` & `docs/projects/02-demand-forecasting.md:96-100`: listed `catalog_forecasts.parquet` as a committed artifact and claimed `"every candidate re-fit at the test origin"` → explicitly states `catalog_meta.json` and `demo_payload.json` are committed while `catalog_forecasts.parquet` is local-only and gitignored (`*.parquet`), and notes that non-refit demo columns carry over from earlier recursive pooled fits per `catalog_meta.json`.
  - Small truth-in-copy fixes (`02-demand-forecasting.md` Gap 6): `README.md:28-32` clarifies `data_m5/` commits sha256 pins and the 600-series subset while the full raw panel lives in gitignored `data_m5/raw/`; `docs/projects/02-demand-forecasting.md:19-21` softens `"Everything is reproducible from sha-pinned data and deterministic"` to `"Reproducible under pinned packages from sha-pinned data (cross-platform bit identity is not tested)"`.
- **Evidence:** `test_m5_full_refit.py` passes (`25 passed` in targeted sequential run), `check_docs.py` exit `0`.

### Item 4 (Project 02): Stale `report.html` and hardcoded copy in `m5_full_report.py`
- **Status:** **done**
- **Old → New:**
  - `projects/02-demand-forecasting/src/demand_forecasting/m5_full_report.py:170-228`:
    - Hardcoded `"in the winning ballpark on the competition's own metric"` → honest non-leaderboard-equivalence wording matching README/docs (`−30.4%` vs seasonal-naive floor is not like-for-like with the winner's `−22.4%` vs best benchmark; `0.6211` is ~19% worse than the ~0.520 public competition-winner benchmark).
    - Hardcoded `"only <b>2 selection origins</b>"` → dynamic `f"<b>{len(metrics['origins']['selection'])} selection origins</b>"` (`9 selection origins`).
    - Stale `"data_m5/raw/PROVENANCE.md"` display path → normalized to `"data_m5/PROVENANCE.md"`.
  - `projects/02-demand-forecasting/reports_m5_full/report.html`: regenerated via `uv run python -m demand_forecasting.cli build-report-m5-full` — now carries `"9 selection origins"`, no `"winning ballpark"`, `"data_m5/PROVENANCE.md"`, and the E9 `0.6211` catalog curves (`FOODS_3_090_CA_1` starts `53.05...`, not superseded `50.17...`).
  - `projects/02-demand-forecasting/tests/test_readme_numbers.py:264-289`: added `test_served_report_html_has_current_protocol_and_e9_curves` (decodes Plotly `bdata` curves and asserts protocol copy + E9 curve match); updated `tests/test_m5_full_payload.py:248-253` to assert dynamic `n_sel` and absence of `"winning ballpark"`.
- **Evidence:** `build-report-m5-full` exit `0`; `test_readme_numbers.py` and `test_m5_full_payload.py` pass.

### Item 5 (Project 02): Figure axis titles & paired node-bootstrap intervals
- **Status:** **done (figures + blend-vs-floor paired interval)** / **skipped-to-OPEN_QUESTIONS (`blend vs lgbm_pool_store`)**
- **Old → New:**
  - **Figure axis titles & champion CI bar** (`m5_full_figures.py`, `m5_full_report.py`, regenerated via `build-figures-m5-full`):
    - `m5_full_candidate_ranking.{json,html}`: added `xaxis_title="candidate"`, `yaxis_title="official WRMSSE (lower is better)"`, and asymmetric 95% node-bootstrap error bar `[0.5588, 0.6974]` on `convex_ensemble` from committed `headline_interval.json`.
    - `m5_full_per_level_wrmsse.{json,html}` (`m5_full_report.py:271`): added `xaxis_title="hierarchy level"`, `yaxis_title="official WRMSSE (lower is better)"`.
    - `m5_full_sample_series.{json,html}`: added `yaxis_title="units / day"` on all three subplots, `xaxis_title="date (history d-55..d0 + 28-day test window)"` on bottom subplot, and propagated theme tick styling to `xaxis3`/`yaxis3`.
    - `m5_full_pooling_panel.{json,html}`: fixed `col=1` y-axis title from `"mean(forecast - actual) / mean(actual)"` to `"signed bias (% of actual mean)"` (matching `×100` values) and added `xaxis_title="candidate"`.
  - **Paired node-bootstrap interval (`blend vs floor`):** Added read-only `compute_paired_vs_floor_interval` in `m5_full_refit.py` (reads cached `lgbm_pool_storecat@1940.parquet` + `lgbm_pool_dept@1940.parquet` + deterministic lag-7 `seasonal_naive`, zero fitting, asserts reproduction within `1e-6`, observed `abs_delta = 0.0` for both). Wrote new standalone `reports_m5_full/paired_intervals.json`:
    - `convex_ensemble − seasonal_naive`: point **`-0.2718`** (`-0.271847`), 95% CI **`[-0.3000, -0.2461]`** (relative **`-30.4%`**, 95% CI **`[-33.6%, -27.6%]`**), `41,957` valid nodes, `2,000` draws, seed `3643`.
    - Cited in `projects/02-demand-forecasting/README.md:107-114`, `story.yaml:188`, `docs/projects/02-demand-forecasting.md:89-90`; verified by new `test_committed_paired_vs_floor_interval_matches_metrics` in `tests/test_m5_full_refit.py`.
  - **Skipped (`blend vs lgbm_pool_store`):** `lgbm_pool_store@1940.parquet` is absent from `data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/`. Computing it requires refitting `lgbm_pool_store` (~4–5 CPU-h), which violates the no-refit rule; recorded in `collaboration/reviews/20261130-committed-rereview/OPEN_QUESTIONS.md`.
- **Evidence:** `build-figures-m5-full` exit `0`; `paired_intervals.json` reproduction `abs_delta = 0.0`; `check_figure_axes.py` exit `0`, `check_figure_budget.py` exit `0`.

### Item 14 (Project 12): Lag-24h paired interval, unequal tuning budget, permutation figure, dead README link
- **Status:** **done** (two sub-items already closed in working tree from `A-keep-result.md`; two open sub-items + `evaluate_core` wiring closed here)
- **Old → New:**
  - **Lag-24h paired interval:** Already computed and cited in working tree (`naive-gain-interval`, `40.30`, hourly 95% CI `[35.99, 44.80]`, `A-keep-result.md` 12.3). Additionally wired `gain_vs_lag_24h_ci` (hourly + 24 h day-block + 168 h week-block paired bootstraps) directly into `evaluate_core` (`stages.py:455-496, 556`) with unit-test coverage in `tests/test_stages.py:78-84` (code-only, no rerun, `metrics.json` untouched).
  - **Unequal tuning budget disclosure (was open):** Updated `projects/12-tabular-ml-lifecycle/README.md:99-109`, `story.yaml:351-362`, and `docs/projects/12-tabular-ml-lifecycle.md:89-98` to disclose that LightGBM received `50` Optuna trials (`240 s` cap) while the MLP used one hand-fixed configuration (`params.yaml:27-38`), note that two post-freeze dropout-off ablation rows reach `29.52` and `29.64` validation MAE (below LightGBM's `31.94`), and state an equal-budget MLP HPO or frozen-protocol ablation rerun as the next-round remedy.
  - **Permutation figure (`features.py:286`):** Already closed in working tree (`A-keep-result.md` 12.7: shared-y two-panel MI + validation-permutation `mi_lollipop.{html,json}`; `tests/test_features.py:106` already asserts `perm_val_mae_increase["cnt_lag_1h"] > 0.0`).
  - **Dead link (`README.md:213`, was open):** `[reports/figures/sensitivity_pruning_lags.html](reports/figures/sensitivity_pruning_lags.html)` (gitignored) → `[reports/figures/sensitivity_pruning_lags.json](reports/figures/sensitivity_pruning_lags.json) ([metrics](reports/sensitivity_pruning_lags.json))`.
- **Evidence:** Project 12 pytest `44 passed in 12.22s`, `ruff check` 0, `ruff format --check` 0, `mypy` 0.

---

## Gate exit codes

| Gate | Exit | Result |
|---|---|---|
| Project 02 `uv run ruff check src tests` | `0` | All checks passed |
| Project 02 `uv run ruff format --check src tests` | `0` | 64 files formatted |
| Project 02 `uv run mypy src` | `0` | 0 issues in 34 source files |
| Project 02 `uv run pytest -q -o addopts="" -n auto` (full) | `1` → `0` | 214 passed; 3 failures fixed (xdist ordering on `test_m5_full_refit.py`, `curves` key in new test, dynamic `n_sel` in `test_m5_full_payload.py`) |
| Project 02 `uv run pytest -q -o addopts="" tests/test_m5_full_refit.py tests/test_readme_numbers.py tests/test_m5_full_payload.py` | `0` | 25 passed in 16.57 s |
| Project 12 `uv run pytest -q -o addopts=""` | `0` | 44 passed in 12.22 s |
| Project 12 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (19 files formatted, 12 source files clean) |
| `uv run python scripts/check_headline_numbers.py` | `0` | 24 claims checked, 0 findings |
| `uv run python scripts/check_docs.py` | `0` | OK |
| `uv run python scripts/check_figure_axes.py` | `0` | OK (164 figures; 1 existing project-04 warning) |
| `uv run python scripts/check_figure_budget.py` | `0` | OK (0 over 500 KiB) |
| `uv run python scripts/lint_story_language.py` | `0` | 14 stories — 0 errors, 0 warnings |
| `git diff --check` | `0` | clean |
| Protected files (`dvc.lock`, `02/12 metrics.json`, `demo_payload.json`, `headline_interval.json`, `sealed_access.json`, `test_episodes.json`, `08/bench_run_repeat.json`) | `0` | 0 modified files (byte-identical) |

## Files touched by Group A

### Edited in this pass (2026-12-01)
- **Project 02:** `README.md`, `story.yaml`, `src/demand_forecasting/{m5_full_figures.py,m5_full_report.py,m5_full_refit.py}`, `tests/{test_m5_full_payload.py,test_m5_full_refit.py,test_readme_numbers.py}`, `reports_m5_full/report.html`, `reports_m5_full/figures/m5_full_*.{json,html}`, new `reports_m5_full/paired_intervals.json`.
- **Project 12:** `README.md`, `story.yaml`, `src/tabular_ml_lifecycle/stages.py`, `tests/test_stages.py`.
- **Docs & review:** `docs/projects/02-demand-forecasting.md`, `docs/projects/12-tabular-ml-lifecycle.md`, `collaboration/reviews/20261130-committed-rereview/{A-result.md,OPEN_QUESTIONS.md}`.

### Pre-existing uncommitted working-tree changes in Group A scope (from 2026-11-28 `A-keep-result.md`, predating this pass)
- **Project 02:**
  - `projects/02-demand-forecasting/dvc.yaml` (`evaluate_m5_full` stage added in `A-keep-result.md` item `02.14`; no `dvc.lock` entry — owner decision recorded in `OPEN_QUESTIONS.md`).
  - `projects/02-demand-forecasting/DESIGN.md` (historical `0.6161` / old-weight provenance moved from README in `A-keep-result.md` item `02.9`).
  - `projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.{html,json}` (untracked nine-origin figure added in `A-keep-result.md` item `02.13`; refreshed when `build-figures-m5-full` ran in this pass).
  - `projects/02-demand-forecasting/src/demand_forecasting/cli.py`, `projects/02-demand-forecasting/tests/test_figure_diet.py`.
- **Project 12:**
  - `projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/{cli.py,features.py}`, `projects/12-tabular-ml-lifecycle/tests/test_figures.py`, `projects/12-tabular-ml-lifecycle/reports/figures/mi_lollipop.{html,json}` (from `A-keep-result.md` items `12.3` and `12.7`).
