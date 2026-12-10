# Execution Report: Post-Wave-3 Fixes (F1–F7) and Grade-Lift Items (WP5)

Date: 2026-12-09
Base commit: `484c4aca` (working tree edits only; no git mutations)
Source handoff: `collaboration/designs/20261209-post-wave3-fixes/03-implementation-handoff.md`

> **Status:** Complete for WP1, WP2, WP3, and WP5 (5.1–5.5 complete; 5.6 O2 complete + cached-member paired intervals computed; 5.6 R3 `lgbm_pool_store` refit paused in `OPEN_QUESTIONS.md`). WP4 untouched (owner action). Zero git mutations; zero protected files modified.

---

## WP1 — Project 07: Make Validation Temporal (F1, Option A)

### Code and Tests (Steps 1.1–1.6)

Files changed:
- `projects/07-open-data-mobility/src/mobility/gbm.py`: added torch-free `_time_ordered`, `_temporal_val_split_ts`, and `_val_window_bounds` (reporting `fit_until`, `val_from`, `n_zones_fit`, `n_zones_val`, `gap_hours`).
- `projects/07-open-data-mobility/src/mobility/model.py`: re-exported `_time_ordered`, `_temporal_val_split_ts`, `_val_window_bounds`; deleted `_temporal_val_split(n, gap)`; updated `_bounded_train`, `_NNData`/`_nn_data`, and `_train_one_net` to time-order before any `.tail()` and split on timestamps with a 24h gap.
- `projects/07-open-data-mobility/src/mobility/tune.py`: updated `_hpo_window`, `tune_gbm`, and `tune_nn` to time-order before `.tail()`, split via `_temporal_val_split_ts`, and log actual timestamp range and zone count.
- `projects/07-open-data-mobility/src/mobility/arms.py`: dropped `TimeSeriesCV`; imported torch-free helpers from `mobility.gbm`; updated `_hpo_window` and `fit_arm_pair` to time-order before `.tail()` and split via `_temporal_val_split_ts`; made `predictions_arms.parquet` column updates idempotent.
- `libs/portfolio-core/src/portfolio_core/timecv.py`: docstring-only update noting index-position semantics for panel data.
- `projects/07-open-data-mobility/scripts/val_paired_intervals.py`: extracted torch-free `compute_val_paired_intervals`, updated to use `_time_ordered`, `_temporal_val_split_ts`, `_val_window_bounds`, and record `n_zones_val` and all three pairwise comparisons.
- `projects/07-open-data-mobility/dvc.yaml`: added `val_paired_intervals` stage (`cache: false`).
- `projects/07-open-data-mobility/tests/test_model.py`: replaced index-only test with multi-zone (5 zones × 30 days hourly, `(zone_id, ts)` order) tests for `_temporal_val_split_ts` (including shuffle invariance), `_bounded_train`, and `tune._hpo_window` vs `arms._hpo_window` parity.
- `projects/07-open-data-mobility/tests/test_val_paired_intervals.py`: added smoke test for `scripts/val_paired_intervals.py` on the multi-zone fixture (running in a torch-free subprocess to preserve the macOS OpenMP boundary).

#### New multi-zone tests on `484c4aca` (BEFORE fix — expected failures)

Command: `OMP_NUM_THREADS=1 uv run pytest projects/07-open-data-mobility/tests/test_model.py -v --tb=short` (exit 1):
- `FAILED test_temporal_val_split_ts_multi_zone`: `ImportError: cannot import name '_temporal_val_split_ts' from 'mobility.model'`
- `FAILED test_bounded_train_keeps_most_recent`: `AssertionError: assert {3, 4, 5} == {1, 2, 3, 4, 5}` (tail on zone-sorted data dropped zones 1 and 2)
- `FAILED test_hpo_windows_match_and_are_temporal`: `AssertionError: assert datetime.datetime(2024, 1, 14, 13, 0) >= (datetime.datetime(2024, 1, 30, 23, 0) + datetime.timedelta(days=1))` (`val_ts_min` was 16 days before `fit_ts_max`)

#### After fix (all passing)

- `OMP_NUM_THREADS=1 uv run pytest projects/07-open-data-mobility -q --no-cov`: exit 0, **73 passed** (up from 71 in `GATES.md`).
- `uv run pytest libs/portfolio-core -q --no-cov`: exit 0, **132 passed**.
- `grep -rn "tail(\|_temporal_val_split(" projects/07-open-data-mobility/src/mobility`: 0 matches for `_temporal_val_split(`; only 5 `.tail(` call sites (`arms.py:102,163`, `model.py:50,212`, `tune.py:54`), all immediately preceded by `_time_ordered`.

### Re-run Results (Steps 1.7–1.9)

Note on DVC: `uv run dvc dag` / `dvc repro` in `projects/07-open-data-mobility` is blocked by the monorepo-wide DVC overlapping-output error in `projects/04-nlp-classification/dvc.yaml` (`reports/figures` vs `reports/figures/llm_cascade_comparison.json`). Per step 1.7, all stages were executed via `mobility.cli` in exact stage order (and `build-serving-artifact` via `mobility.serving.build_serving_artifact` in a torch-free Python process to respect the macOS OpenMP boundary when unpickling LightGBM).

#### Wall times per stage
- `tune_gbm` (30 trials, 8 pruned): **434 s** (7m 14s)
- `tune_nn` (10 trials): **52 s**
- `train-baselines`: **69 s**
- `train-arms` (`xgb` 15 trials + refit, `lgbm` 15 trials + refit): **275 s** (4m 35s)
- `train-nn`: **47 s**
- `evaluate` + `aligned-naive` + `transfer` + `build-serving-artifact` + `dashboard`: **~40 s**
- `scripts/val_paired_intervals.py`: **26 s** (script `elapsed_s = 25.17`)

#### Validation window (new)
- `fit_until`: `2024-09-14 05:00:00`
- `val_from`: `2024-09-15 06:00:00` (gap = 25 h ≥ 24 h; September 2024)
- `n_fit_rows`: `393,470`, `n_val_rows`: `100,170`
- `n_zones_fit`: `265`, `n_zones_val`: `265`, `n_seven_day_blocks`: `3`
- `_nn_data` normalisation note: on uncapped train (1,698,120 rows < 2M cap), `y_mu = 1.001150` and `y_sigma = 1.567381` (unchanged up to float32 summation order); on the 500k HPO slice, `train` now spans `2024-07-14 09:00`..`2024-09-30 23:00` across all 265 zones instead of zones 187–265 over Jan–Sep.

#### Old → New `best_val_mae` per arm and served arm
| Arm | Old `best_val_mae` (16-zone split) | New `best_val_mae` (265-zone temporal split) | Served before | Served after |
|---|---:|---:|---|---|
| `gbm_tuned` (30 trials) | `3.165204` | `4.595185` | **yes** | no |
| `gbm_xgb_tuned` (15 trials) | `3.181720` | `4.571879` | no | no |
| `gbm_lgbm_tuned` (15 trials) | `3.173486` | **`4.556505`** | no | **yes** |
| `temporal_net_tuned` (10 trials, log1p) | `0.330230` | `0.334803` | no | no |

- **Served arm changed:** `gbm_tuned` → **`gbm_lgbm_tuned`** under the pre-registered unchanged `select_serving_arm` rule.
- Validation paired intervals (`reports/validation_paired_intervals.json`): `gbm_tuned` loses to both `gbm_lgbm_tuned` (`+0.088`, block CI `[0.069, 0.166]`, zone CI `[0.010, 0.176]`) and `gbm_xgb_tuned` (`+0.065`, block CI `[0.023, 0.377]`, zone CI `[0.001, 0.127]`); `gbm_lgbm_tuned` vs `gbm_xgb_tuned` (`−0.022`, block CI `[−0.056, 0.211]`, zone CI `[−0.077, 0.025]`) crosses zero under both.

#### Old → New Q4 Test MAE and aligned naive gains
| Metric | Old served (`gbm_tuned`) | New served (`gbm_lgbm_tuned`) | New `gbm_tuned` | New `gbm_xgb_tuned` |
|---|---:|---:|---:|---:|
| Q4 test MAE (584,855 rows) | `4.676` | **`4.507`** | `4.674` | `4.515` |
| Q4 test RMSE | `15.189` | **`14.507`** | `15.190` | `14.932` |
| Aligned 24 h gain (584,590 rows, base `5.504`) | `−15.0%` (`−0.828`) | **`−18.1%` (`−0.997`)** | `−15.1%` (`−0.830`) | `−18.0%` (`−0.989`) |
| Aligned 168 h gain (584,590 rows, base `5.107`) | `−8.4%` (`−0.431`) | **`−11.8%` (`−0.600`)** | `−8.5%` (`−0.433`) | `−11.6%` (`−0.592`) |
| Corrected MASE (24 h scale `5.243`) | `0.892` | **`0.859`** | `0.891` | `0.861` |
| Served p90 coverage (overall / N/A) | `90.8%` / `84.7%` | **`90.9%`** / `84.7%` | — | — |

- Also added `gbm_lgbm_tuned` aligned 24 h / 168 h metrics & paired intervals in `src/mobility/aligned_naive.py`, dynamic served-arm selection & title in `src/mobility/evaluate.py`, and `auto-07-open-data-mobility-1` label override in `apps/showcase-web/scripts/mermaid-to-flow.mjs`.
- Rebuilt `docs/assets/projects/07-open-data-mobility/gbm_vs_nn.png` (viewed), regenerated `07-open-data-mobility-1.ts`, `storyShort.ts`, `staticRegistry.ts`, `route_manifest.json`, and updated `projects/07-open-data-mobility/{README.md,story.yaml}`, `docs/projects/07-open-data-mobility.md`, `README.md`, `docs/projects/index.md`.
- All WP1 step 1.9 gates green (`lint_story_language.py`, `check_headline_numbers.py --check`, `check_short_copy.py --check`, `check_docs.py`, `check_diagram_fences.py`, and `apps/showcase-api` 103/103 passed against the new `gbm_lgbm_tuned` serving bundle).

---

## WP2 — Copy and Figure Fixes (F2, F3, F5)

### Files changed
- `projects/01-rag-agent/story.yaml` (line 210)
- `projects/01-rag-agent/README.md` (lines 269–277)
- `docs/projects/01-rag-agent.md` (lines 232–240)
- `projects/10-uplift-experimentation/README.md` (lines 53–56)
- `projects/13-model-serving/src/model_serving/figures.py` (`backend_comparison_slope`)
- `projects/13-model-serving/tests/test_figures.py` (updated slope title assertion)
- Regenerated by `model_serving.cli report` + `export_readme_figures.render_png`:
  - `projects/13-model-serving/reports/metrics.json`, `report.html`, `results.md`, `evaluation_metadata.json`, `reports/figures/*`
  - `docs/assets/projects/13-model-serving/backend_comparison_slope.png` (viewed; title reads `"Native p50 is lower at every concurrency level (ONNX ×1.20–×1.84)"`, subtitle says `"point labels"`, nothing clipped)

### Before → After copy summary
- **01 (F2):**
  - Before: spliced promotion counts (`85 → 87 of 92`, `0.8804`) directly into the replay's `4 vs 1 discordant` / `all-articles@5 0.815 → 0.891`.
  - After: keeps promotion-run counts (`85 → 87 of 92`, `0.8804`) separate and introduces the paired retrieval-only replay (`reports/retrieval_r0_vs_s3_mcnemar.json`) measuring S3 at `88/92` recall@5 and `0.891` all-articles@5 (one question more than the promotion run on each; recall@5 `p = 0.375`, `4` vs `1`, 95% CI `[−0.011, 0.087]`; all-articles@5 `0.815 → 0.891`, `9` vs `2`, `p = 0.065`, CI `[0.011, 0.152]`).
- **10 (F3):**
  - Before (`README.md:54-56`): `"gives a minimum detectable effect at 80% power, α = 0.05 of about 0.26 pp (derived from ate_se_naive × 2.80; not stored as a separate key in reports/metrics.json)."`
  - After: `"minimum detectable effect at 80% power, α = 0.05: 0.20 pp (analysis.power.mde, control-rate variance in both arms). The unpooled form (ate_se_naive × 2.80) gives about 0.26 pp."`
- **13 (F5):**
  - Viewed `docs/assets/projects/13-model-serving/backend_comparison_slope.png`: title states direction (`Native p50 is lower at every concurrency level (ONNX ×1.20–×1.84)`), subtitle says `point labels`, unclipped.

### WP2 gates
- `uv run --python 3.12.9 python -m model_serving.cli report --params-file params.yaml` (reads committed `data/bench_run.json`, no benchmark re-run): exit 0.
- `OMP_NUM_THREADS=1 uv run pytest projects/13-model-serving -q --no-cov`: exit 0 (44 passed).
- `uv run python scripts/lint_story_language.py`: exit 0 (`14 stories — 0 errors, 0 warnings`).
- `uv run python scripts/check_headline_numbers.py --check`: exit 0 (`24 claims checked, 0 finding(s)`).
- `uv run python scripts/check_short_copy.py --check`: exit 0 (`42 surfaces across 14 stories`).

---

## WP3 — Hygiene (F6, F7)

### Files changed
- **05 (F6):**
  - `projects/05-ml-pipeline-churn/src/churn_pipeline/cli.py`: stripped raw `"deltas"` vectors from `analysis.cost_delta_ci` and `analysis.cost_delta_ci_logreg` before writing `reports/metrics.json` (in-memory deltas remain for `bootstrap_ci_figure`; no code path rebuilds the figure from `metrics.json`).
  - `projects/05-ml-pipeline-churn/tests/test_evaluate.py`: added `test_metrics_json_strips_raw_bootstrap_deltas`.
  - Regenerated `projects/05-ml-pipeline-churn/reports/metrics.json` and `report.html` via `uv run --python 3.12.9 python -m churn_pipeline.cli evaluate --params-file params.yaml` (exit 0).
  - Line count: **4,250 → 237 lines** (−4,013 lines). Max list length in `metrics.json`: **0** (≤ 100).
  - Diff check: every non-`deltas`, non-`_meta` key is **numerically identical** (`other_keys_identical: True`), and `reports/figures/bootstrap_ci.json` is byte-for-byte identical (`bootstrap_ci_json_identical: True`). Viewed `docs/assets/projects/05-ml-pipeline-churn/bootstrap_ci.png` (unchanged).
- **04 (F7 HF pin + test):**
  - Resolved commit SHA via `huggingface_hub.model_info("textattack/distilbert-base-uncased-ag-news").sha`: **`52ee64de95f38323f136c6f6b05e1af7c433417e`**.
  - `projects/04-nlp-classification/src/nlp_classification/sota_reference.py`: added `DEFAULT_PUBLIC_REVISION`, passed `revision=revision` to both `AutoTokenizer.from_pretrained` and `AutoModelForSequenceClassification.from_pretrained`, extracted pure `score_from_logits`, recorded `checkpoint_revision` and `inputs_sha256`.
  - `projects/04-nlp-classification/reports/distilbert_full_test_7600.json`: added `checkpoint_revision` and `inputs_sha256` (no metric numbers changed; not re-run).
  - `projects/04-nlp-classification/tests/test_sota_reference.py`: added 2 fast offline tests (pinned 40-hex revision check + `score_from_logits` on fake logits).
- **01 (F7 test):**
  - `projects/01-rag-agent/tests/test_retrieval_mcnemar.py`: added 2 fast offline tests for `_mcnemar_pair` including the 84/4/1/3 → exact `p = 0.375` case and 0-discordant edge case. (`reports/retrieval_r0_vs_s3_mcnemar.json` already records `generated_by` and `set_sha256`.)
- **06 (F7 test + provenance):**
  - `projects/06-routing-optimization/src/routing_optimization/multiseed.py`: extracted pure `summarize_multiseed` and added `inputs_sha256`.
  - `projects/06-routing-optimization/reports/multiseed_alns.json`: added `inputs_sha256` (`best_known`, `best_known_supplement`, `params.yaml`; no metric numbers changed).
  - `projects/06-routing-optimization/tests/test_multiseed.py`: added 2 fast tests for mean ± sd, max, single-seed, and empty-input error.
- **07 (F7 test + DVC stage):** covered in WP1 (`tests/test_val_paired_intervals.py` + `dvc.yaml` stage `val_paired_intervals`).

---

## WP5 — Grade-Lift Items (5.1 → 5.6)

### 5.1 Project 13 — R10 Thread-Matched Benchmark Rerun

- **Pre-stated metric & comparison (written before run):** Compare native LightGBM (`num_threads=1`) vs ONNX Runtime (`intra_op_num_threads=1`, `inter_op_num_threads=1`) over `repeats=5` across concurrency levels `c ∈ {1, 4, 16, 64}` and batch sizes `b ∈ {1, 8, 32, 128}` on identical seeded probe payloads (`seed=42`, `300` requests/concurrency cell, `60` requests/batch cell). Report median `p50_s`, `p95_s`, and `throughput_rps` with 5-repeat spread `[min, max]` and seeded 2,000-resample 95% bootstrap CI per cell, plus the ONNX/native `p50` ratio per concurrency level and whether throughput is monotone or shows a knee.
- **Result (31.2 s benchmark):**
  - Thread-matching (`intra_op_num_threads=1`, `inter_op_num_threads=1` on ONNX Runtime to match LightGBM `num_threads=1`) eliminated ONNX's earlier default-thread-pool penalty:
    - `c=1`: native p50 `1.69 ms` (`[1.63, 2.03]`, p95 `2.19 ms`, `562.3 req/s`) vs ONNX p50 **`1.41 ms`** (`[1.40, 1.59]`, p95 `1.93 ms`, `661.9 req/s`) — ONNX faster (`×0.83`), non-overlapping spreads.
    - `c=4`: native p50 `3.47 ms` (`[3.42, 3.77]`, p95 `4.41 ms`, `1,086.6 req/s`) vs ONNX p50 `3.47 ms` (`[3.28, 3.50]`, p95 `4.47 ms`, `1,082.9 req/s`) — dead tie (`×1.00`).
    - `c=16`: native p50 `15.68 ms` (`[12.48, 23.05]`, p95 `40.85 ms`, `808.6 req/s`) vs ONNX p50 `11.21 ms` (`[9.45, 25.39]`, p95 `36.62 ms`, `1,040.7 req/s`) — ONNX median lower (`×0.71`), overlapping spreads.
    - `c=64`: native p50 `47.80 ms` (`[43.71, 50.61]`, p95 `173.08 ms`, `884.2 req/s`) vs ONNX p50 `80.79 ms` (`[30.59, 90.34]`, p95 `294.51 ms`, `538.3 req/s`) — native median lower (`ONNX ×1.69`), overlapping wide ONNX spread.
  - Throughput is **non-monotone** across concurrency (`562 → 1,087 → 809 → 884 req/s`, peak median at `c=4`, no clean single knee — caveated in `cost.throughput_basis` and all copy).
  - Batch size 128: native `30,524 rows/s` (`39×` vs b1) vs ONNX `46,858 rows/s` (`92×` vs b1). RSS: `213` vs `112 MB`. Electricity at c=16 basis: `~$6.70e-06` native vs `~$5.20e-06` ONNX per 1k predictions.
  - Files changed: `projects/13-model-serving/{params.yaml,src/model_serving/service/model.py,src/model_serving/bench.py,src/model_serving/report.py,src/model_serving/figures.py,README.md,story.yaml}`, `docs/projects/13-model-serving.md`, `README.md`, `docs/projects/index.md`, regenerated `reports/*` and 4 PNGs under `docs/assets/projects/13-model-serving/` (viewed `backend_comparison_slope.png` and `latency_concurrency_lines.png`).

### 5.2 Project 04 — Visual Fixes (Cascade Panel + Confusion-Matrix Orientation)

- **Pre-stated metric & comparison (written before run):** Visual clarity only — zero model retraining, zero edits to `reports/llm_cascade.json` or `metrics.json`. On `llm_cascade_comparison` (`src/nlp_classification/llm_cascade.py`), keep the committed macro-F1 bars readable by zooming the top panel y-axis (or annotating exact bar values + ΔF1 deltas directly on each split: validation, bounded test, fresh holdout) alongside the existing bottom delta panel. On `confusion_matrix_figure` (`src/nlp_classification/evaluate.py`, used by both `confusion_matrix_selected` and `confusion_matrix_full_data`), label axes explicitly as `"Predicted label (columns)"` and `"True label (rows)"` and include `"rows = true, columns = predicted"` in the subtitle/takeaway, with `yaxis.autorange="reversed"` so the main diagonal runs top-left to bottom-right. Re-render through the project's figure rebuild command (`nlp_classification.cli rebuild-figures`) and re-export PNGs to `docs/assets/projects/04-nlp-classification/`, then view both PNGs.
- **Result:**
  - Updated `projects/04-nlp-classification/src/nlp_classification/evaluate.py`: extracted `confusion_matrix_from_counts` with explicit `xaxis_title="Predicted label (columns)"`, `yaxis_title="True label (rows)"`, `yaxis={"autorange": "reversed", "automargin": True, "title_standoff": 18}`, `margin={"l": 125}`, and `"rows = true, columns = predicted"` in the takeaway subtitle.
  - Updated `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py`: annotated bar values (`0.9602`, `0.9460`, `0.9529`) and per-split cascade values + deltas (`0.9602 / Δ +0.0001`, `0.9490 / Δ +0.0030`, `0.9539 / Δ +0.0010`) directly inside the bars on the `[0, 1]` top panel while keeping the paired delta panel below.
  - Updated `projects/04-nlp-classification/src/nlp_classification/cli.py`: `cascade-figures` rebuilds `confusion_matrix_full_data`, `confusion_matrix_selected`, and `llm_cascade_comparison` from committed artifacts (`llm_cascade_rows_20261126.jsonl`, `llm_cascade.json`, `llm_cascade_paired_ci.json`, and the committed counts in `confusion_matrix_selected.json`) without modifying `reports/llm_cascade.json` or `reports/metrics.json` (verified `git diff --name-only` empty on both).
  - Re-exported PNGs under `docs/assets/projects/04-nlp-classification/` (`confusion_matrix_full_data.png`, `confusion_matrix_selected.png`, `llm_cascade_comparison.png`); viewed all 3 PNGs and confirmed clear labels, top-left→bottom-right diagonal, and zero text overlap.
  - Verified: `OMP_NUM_THREADS=1 uv run pytest projects/04-nlp-classification -q --no-cov --disable-warnings` → **96 passed** (exit 0).

### 5.3 Project 10 — Visual / Technical Checks (R8 CIs + Three-Arm Measured Converter Revenue)

- **Pre-stated metric & comparison (written before run):**
  1. **Figures (R8 CIs):** Verify whether `uplift_by_decile.png` and `cost_sensitivity.png` already draw 95% CIs (already verified visually: both draw 95% CIs); update any stale README/docs/story notes that still claim they are point-estimates only.
  2. **Three-arm `revenue_per_conversion`:** Keep two-arm evaluation unchanged at `cfg.revenue_per_conversion = $114.00` (`params.yaml:13`). Switch three-arm evaluation (`multi_arm_read`, `profit_frontier_multi_arm_figure`, and three-arm `demo_payload.py`) from hard-coded `$114.00` to `analysis.cost_model.measured_revenue_per_conversion_three_arm = $116.36` (mean spend among three-arm converters, computed from `scores_multi.parquet`). Re-run `evaluate` and `demo-payload` (no model retraining), verify two-arm metrics are numerically unchanged, and report before (`$114.00`) → after (`$116.36`) three-arm DR/IPW policy values, paired DR/IPW diffs, model-estimated planning profits, and multi-arm break-even cost per email.
- **Result:**
  - **R8 CIs verified already drawn:** Viewed `docs/assets/projects/10-uplift-experimentation/uplift_by_decile.png` (renders per-decile 95% binomial error bars) and `cost_sensitivity.png` (renders per-cost 95% paired-bootstrap CI bands). Updated stale README/docs/story notes (`projects/10-uplift-experimentation/{README.md,story.yaml}`, `docs/projects/10-uplift-experimentation.md`) that still stated those intervals were omitted.
  - **Three-arm measured converter spend (`$114.00 → $116.36`):**
    - Updated `projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py` (`multi_arm_read`, `profit_frontier_multi_arm_figure`, `evaluate_core`) to pass `revenue_three = round(measured_three, 2) = 116.36` to three-arm DR/IPW, planning curves, break-even, and figure y-axis, while keeping two-arm at `cfg.revenue_per_conversion = 114.0`. Recorded `multi_arm.revenue_per_conversion = 116.36`.
    - Updated `projects/10-uplift-experimentation/src/uplift_experimentation/demo_payload.py` to prefer `analysis.cost_model.measured_revenue_per_conversion_three_arm` (`116.36`), and added a unit test in `tests/test_demo_payload.py`.
    - Re-ran `uplift_experimentation.cli evaluate` + `demo-payload` (44s, no retraining):
      - All two-arm policy blocks (`random`, `response`, `t_learner`, `treat-everyone`, `x_learner`) and `analysis` block are **bit-for-bit identical**.
      - Three-arm observed DR (`$114.00 → $116.36`): `best_arm` `$17,967 → $18,342` `[$11,110, $25,990]`; `single_arm` `$20,869 → $21,304` `[$14,143, $28,835]`; `random` `$10,977 → $11,207` `[$8,259, $14,499]`; `mail_everyone_mens` `$48,684 → $49,705`; `mail_everyone_womens` `$21,953 → $22,421`.
      - Three-arm paired DR diffs: `best_arm - random` `+$6,990 → +$7,135` `[+$1,131, +$13,557]` (excludes zero); `best_arm - single_arm` `−$2,902 → −$2,962` `[−$7,861, +$2,006]` (spans zero); `best_arm - mail_everyone_mens` `−$30,718 → −$31,363` `[−$43,192, −$20,206]` (excludes zero).
      - Three-arm observed IPW: `best_arm` `$18,650 → $19,039` `[$11,709, $26,719]`; `best_arm - random` `+$8,287 → +$8,459` `[+$2,438, +$14,834]`; `best_arm - single_arm` `−$2,052 → −$2,094` `[−$6,982, +$2,793]`.
      - Three-arm model-estimated planning @25%: `best_arm` `$35,514 → $36,253` `[$35,790, $36,721]` (full `$66,253 → $67,638`); `single_arm` `$29,487 → $30,101` (full `$49,819 → $50,863`); `random` `$16,563 → $16,910`; `mail_everyone_womens` full `$21,287 → $21,741`.
      - Multi-arm best-arm break-even: `$0.3080 → $0.3144` per email.
    - Updated `projects/10-uplift-experimentation/{README.md,story.yaml}` and `docs/projects/10-uplift-experimentation.md`. Verified `projects/10-uplift-experimentation` pytest (**73 passed**, up from 72), `check_demo_contract.py`, and all copy/headline gates green.
    - *Note:* `projects/10-uplift-experimentation/reports/metrics.json` regenerated → added to the owner restamp + `dvc commit` list.

### 5.4 Project 05 — Rebuild Figures + Fix Source Defects

- **Pre-stated metric & comparison (written before run):** Fix the two figure source defects currently explained away in captions, without changing any model score or holdout metric in `reports/metrics.json`:
  1. `business_cost_curve` (`src/churn_pipeline/evaluate.py`, `naive_majority_run`): replace the base-rate threshold sweep (which jumped from contact-everyone cost `1,035` to contact-nobody `1,870` above `t = 0.265`) with a constant fixed contact-everyone cost array (`1,035` across all thresholds), matching the `"contact everyone"` trace name and its frozen operating point at `t = 0.0`.
  2. `precision_recall_curve` (`src/churn_pipeline/evaluate.py`, `precision_recall_figure`): rename the dashed base-rate floor trace from `"naive majority (base rate)"` to `"no-skill baseline (base rate)"` so the legend matches the constant-prevalence floor rather than a majority-class classifier.
  3. Re-run `churn_pipeline.cli evaluate --params-file params.yaml`, assert all non-`_meta` metrics in `reports/metrics.json` remain bit-for-bit identical (and no list > 100 elements), render PNGs for all 6 previously `"spec only"` figures (`calibration_curve`, `decision_curve`, `eda_churn_profile`, `fairness_slices`, `permutation_importance`, `precision_recall_curve`) plus the 2 existing figures (`business_cost_curve`, `bootstrap_ci`) into `docs/assets/projects/05-ml-pipeline-churn/` via `scripts/export_readme_figures.py`, link/embed them in `projects/05-ml-pipeline-churn/README.md` and `docs/projects/05-ml-pipeline-churn.md`, remove the now-fixed defect caveats from captions, and visually inspect the rebuilt PNGs.
- **Result:**
  - Fixed both figure source defects in `projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py`:
    - `naive_majority_run`: replaced base-rate threshold sweep with a constant fixed contact-everyone cost array (`1,035` across all thresholds `[0, 1]`), eliminating the jump to contact-nobody above `t = 0.275`. Added `assert np.all(costs == cost.value)` in `tests/test_evaluate.py`.
    - `precision_recall_figure`: renamed the dashed prevalence reference trace from `"naive majority (base rate)"` to `"no-skill baseline (base rate)"`. Added assertions in `tests/test_evaluate.py`.
    - Also polished `fairness_slices_figure` (`margin.b = 135`, `automargin=True` on x-axes so angled labels never clip) and `importance_figure` (`showlegend=False` so no stray `"trace 0"` appears).
  - Re-ran `churn_pipeline.cli evaluate --params-file params.yaml`: `reports/metrics.json` remains `237` lines with every non-delta, non-`_meta` value **bit-for-bit identical** to `HEAD`.
  - Added all 6 previously `"spec only"` stems (`eda_churn_profile`, `calibration_curve`, `precision_recall_curve`, `decision_curve`, `permutation_importance`, `fairness_slices`) to `DOCS_FIGURES["05-ml-pipeline-churn"]` in `scripts/export_readme_figures.py` and rendered all 8 PNGs into `docs/assets/projects/05-ml-pipeline-churn/`. Viewed all 6 newly rendered PNGs plus rebuilt `business_cost_curve.png` and `bootstrap_ci.png` (flat 1,035 line, clean `"no-skill baseline (base rate)"` legend, zero clipped labels).
  - Linked all 8 PNGs in `projects/05-ml-pipeline-churn/README.md`, embedded the 6 new PNGs in `docs/projects/05-ml-pipeline-churn.md`, and removed the now-fixed defect disclaimers from `story.yaml` and `docs/projects/05-ml-pipeline-churn.md`.
  - Verified: `OMP_NUM_THREADS=1 uv run pytest projects/05-ml-pipeline-churn -q --no-cov` → **70 passed**, `lint_story_language.py`, `check_docs.py`, and `check_headline_numbers.py --check` green.

### 5.5 Project 03 — R7 VUS-PR (Paparrizos et al. 2022) + Seasonal-Naive Residual Baseline on NAB

- **Pre-stated metric & comparison (written before run):**
  - **Metric:** Published **VUS-PR** (Paparrizos et al., PVLDB 2022 / TSB-UAD: continuous sloped buffer extension $\tilde{y}^{(\ell)}$ with half-buffer $h = \lfloor \ell/2 \rfloor$ and slope $\sqrt{1 - (d/(h+1))^2}$, existence-weighted range recall $\text{Recall}_T(\ell, \tau) = \text{TPR}_T(\tilde{y}^{(\ell)}, P_\tau) \cdot \text{Existence}(y, P_\tau)$, continuous range precision $\text{Precision}_T(\ell, \tau) = (\tilde{y}^{(\ell)} \cdot P_\tau) / \sum P_\tau$, integrated over buffer lengths $\ell \in \{0, 2, \dots, 100\}$ across `n_thresholds=250`), plus the existing budgeted operational stream (`2%` train-anchored threshold, episode dedup, `24 h` per-series cooldown: total `alerts_fired` over all 12 series and macro `range_f1` over 12 series and 9 scored series).
  - **Baselines & comparisons on the exact same 12 NAB series (9 scored with test positives, 70/30 time split, `seed=42`, `n_boot=2000` paired series-level nonparametric bootstrap):**
    1. `ensemble+rolling` (recommended detector) vs `seasonal_naive_residual` (causal daily-period lag residual $r_t = x_t - x_{t-P}$ where $P = \text{round}(24\text{h}/\Delta t)$, standardized by train-only median/MAD) on 9-series mean VUS-PR, 12-series budgeted `Δpages`, and 12-series / 9-series budgeted `Δrange_f1`.
    2. `ensemble+rolling` vs `isolation_forest+rolling` on 9-series mean VUS-PR.
    3. `isolation_forest+rolling_residual` (headline NAB cell) vs `seasonal_naive_residual` on 9-series mean VUS-PR.
    4. All detectors vs the 16-seed random no-skill band (`seeds 0..15`) on 9-series VUS-PR.
- **Result (21 s runtime):**
  - Implemented published VUS-PR (`extend_positive_range`, `range_auc_pr`, `vus_pr`) in `projects/03-anomaly-detection/src/anomaly_detection/range_pr.py`, causal daily-period `seasonal_naive_residual` baseline + paired bootstrap runner in `src/anomaly_detection/nab_vus.py`, CLI command `nab-vus` in `cli.py`, DVC stage `nab_vus` (`cache: false`) in `dvc.yaml`, and 5 fast unit tests in `tests/test_vus_pr.py`.
  - Committed artifact: `projects/03-anomaly-detection/reports/nab_vus_pr.json` (with `generated_by` and `inputs_sha256`).
  - **9-series VUS-PR (`max_buffer=100, step=2, n_thresholds=250`):**
    - `ensemble+rolling`: **`0.575`** (budgeted pages `35`, range-F1 `0.533` / `0.711`, `13/17` windows)
    - `isolation_forest+rolling`: **`0.559`** (budgeted pages `66`, range-F1 `0.388` / `0.517`, `13/17` windows)
    - `isolation_forest+rolling_residual`: **`0.527`** (budgeted pages `80`, range-F1 `0.315` / `0.420`, `12/17` windows)
    - `seasonal_naive_residual` (24 h lag, train-only MAD): **`0.363`** (budgeted pages `66`, range-F1 `0.312` / `0.416`, `11/17` windows)
    - 16-seed random no-skill band: **`0.285 [0.274, 0.297]`**
  - **Paired series-level bootstraps (`n_boot=2000, seed=42`):**
    - `ensemble+rolling − seasonal_naive_residual` VUS-PR (9): **`+0.212 [+0.162, +0.257]`** (excludes zero).
    - `isolation_forest+rolling_residual − seasonal_naive_residual` VUS-PR (9): **`+0.164 [+0.104, +0.222]`** (excludes zero).
    - `ensemble+rolling − isolation_forest+rolling` VUS-PR (9): **`+0.016 [−0.031, +0.054]`** (**spans zero** — reported plainly in copy: threshold-free ranking is tied; the ensemble's established edge is budgeted page load and range-F1).
    - `ensemble+rolling − seasonal_naive_residual` budgeted: `Δpages −31 [−63, −8]` (12 series), `Δrange_f1 +0.221 [+0.067, +0.381]` (12 series) / `+0.295 [+0.102, +0.468]` (9 scored series), all excluding zero.
  - Updated `projects/03-anomaly-detection/{README.md,story.yaml}` and `docs/projects/03-anomaly-detection.md`. Verified `projects/03-anomaly-detection` pytest → **131 passed** (up from 126).

### 5.6 Project 02 — R3 Blend-Over-Store Interval + O2 `evaluate_m5_full` Cache Setting

- **Pre-stated metric & comparison (written before run):**
  1. **R3 (0.0009 `convex_ensemble` vs `lgbm_pool_store` edge):** Check local cache `projects/02-demand-forecasting/data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/` and `reports_m5_full/` for `lgbm_pool_store@1940.parquet` or any saved per-series errors / fitted model artifact that permits a zero-refit paired node-level bootstrap (`seed = 42 + 3601`, `n_boot = 2000`) of official hierarchical WRMSSE difference `convex_ensemble − lgbm_pool_store` (`0.6211 − 0.6220 = −0.0009`).
     - If `lgbm_pool_store@1940.parquet` and fitted model artifacts are absent (confirming refit is required, ~4–5 CPU-h, disallowed by the handoff's `"with no refit"` rule), pause the `lgbm_pool_store` refit and log it in `collaboration/designs/20261209-post-wave3-fixes/OPEN_QUESTIONS.md`.
     - Separately, check whether we can run a zero-refit paired node-level bootstrap on the **two cached `@1940` member forecasts** (`lgbm_pool_dept@1940.parquet` and `lgbm_pool_storecat@1940.parquet`) to report `convex_ensemble − lgbm_pool_dept` and `convex_ensemble − lgbm_pool_storecat` in `reports_m5_full/paired_intervals.json` without touching `metrics.json` or `demo_payload.json` (`groups.ensemble.rule` protected).
  2. **O2 (`evaluate_m5_full` in `dvc.yaml`):** Mark `evaluate_m5_full`'s `outs` (`reports_m5_full/evaluation_metadata.json`) and `metrics` (`reports_m5_full/metrics.json`) with `cache: false` in `projects/02-demand-forecasting/dvc.yaml` (without hand-editing `dvc.lock`).
- **Result:**
  - **R3 (`convex_ensemble − lgbm_pool_store`, 0.0009 edge) — PAUSED (`OPEN_QUESTIONS.md` OQ-1):** Verified on disk that `projects/02-demand-forecasting/data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/` contains only `lgbm_pool_dept@{1877,1940}.parquet`, `lgbm_pool_storecat@{1877,1940}.parquet`, `lgbm_erratic_huber@1877.parquet`, and `seasonal_naive@{1877..1926}.parquet`. Neither `lgbm_pool_store@1940.parquet`, per-series errors, nor saved model artifacts exist locally; computing it requires a ~4–5 CPU-h refit (disallowed by the handoff's `"with no refit"` rule). Logged as OQ-1 in `collaboration/designs/20261209-post-wave3-fixes/OPEN_QUESTIONS.md`.
  - **Zero-refit cached-member paired intervals computed:** Extended `compute_paired_vs_floor_interval` in `projects/02-demand-forecasting/src/demand_forecasting/m5_full_refit.py` to also bootstrap `convex_ensemble` against both cached `@1940` active members (41,957 valid nodes, 2,000 resamples, zero refit) and updated `reports_m5_full/paired_intervals.json`:
    - `convex_ensemble − seasonal_naive` (seed 3643): `−0.27185 [−0.29995, −0.24611]` (unchanged, 0.0 reproduction delta).
    - `convex_ensemble − lgbm_pool_storecat` (seed 3644): **`−0.00147 [−0.00208, −0.00084]`** (excludes zero).
    - `convex_ensemble − lgbm_pool_dept` (seed 3645): **`−0.02481 [−0.04428, −0.00938]`** (excludes zero).
    - `convex_ensemble − lgbm_pool_store`: kept `"status": "not_computed"` pointing to `OPEN_QUESTIONS.md`.
  - **O2 (`evaluate_m5_full`):** Set `cache: false` on `reports_m5_full/evaluation_metadata.json` (`outs`) and `reports_m5_full/metrics.json` (`metrics`) in `projects/02-demand-forecasting/dvc.yaml` (without hand-editing `dvc.lock`).
  - Verified `reports_m5_full/metrics.json` and `reports_m5_full/demo_payload.json` (`groups.ensemble.rule` protected) are untouched (`git diff --name-only` empty). Updated `projects/02-demand-forecasting/{README.md,story.yaml}` and `docs/projects/02-demand-forecasting.md`.
  - Verified `projects/02-demand-forecasting` pytest → **218 passed** (exit 0).

---

## Acceptance Checklist (from `03-implementation-handoff.md`)

### WP1 acceptance
- [x] No index-based split or `tail` on zone-sorted data remains (`grep -rn "tail(\|_temporal_val_split(" projects/07-open-data-mobility/src/mobility` shows 0 `_temporal_val_split(` matches and only 5 `.tail(` sites, all immediately preceded by `_time_ordered`).
- [x] The new multi-zone tests failed on `484c4aca` code (`ImportError`, `{3,4,5} == {1,2,3,4,5}`, `2024-01-14 >= 2024-01-31`) and pass after the change (73 passed in `projects/07-open-data-mobility`).
- [x] `projects/07-open-data-mobility/reports/validation_paired_intervals.json` has `n_zones_val == 265`, `fit_until = "2024-09-14 05:00:00"`, `val_from = "2024-09-15 06:00:00"` (`gap = 25 h >= 24 h`, September 2024).
- [x] The headline and selection copy matches the new artifacts. `check_headline_numbers.py --check` reports 0 findings (24 claims checked).
- [x] This report states the old and new `best_val_mae` per arm, the served arm before (`gbm_tuned`) and after (`gbm_lgbm_tuned`), and the old and new Q4 test MAE (`4.676 → 4.507`) and aligned naive gains (`−15.0% → −18.1%` 24 h; `−8.4% → −11.8%` 168 h).

### WP2 acceptance
- [x] `lint_story_language.py` (14 stories, 0 errors, 0 warnings), `check_short_copy.py --check` (42 surfaces), and `check_headline_numbers.py --check` (24 claims, 0 findings) are all clean.
- [x] `docs/assets/projects/13-model-serving/backend_comparison_slope.png` viewed (both after WP2 F5 showing `"Native p50 is lower at every concurrency level (ONNX ×1.20–×1.84)"` and after WP5 5.1 thread-matched rerun showing `"Native vs ONNX p50 across concurrency levels (ONNX ×0.71–×1.69)"` with `"point labels"` and zero clipping).

### WP3 acceptance
- [x] `projects/05-ml-pipeline-churn/reports/metrics.json` shrank `4,250 → 237` lines with max list length `0` (≤ 100); every non-`deltas`, non-`_meta` key is numerically identical to `HEAD` (`other_keys_identical: True`). `bootstrap_ci.png` viewed and unchanged.
- [x] The project suites for 01, 04, 05, 06, and 07 all pass with counts strictly **up** from `GATES.md` (`01: 189 → 191`, `04: 94 → 96`, `05: 69 → 70`, `06: 176 → 178`, `07: 71 → 73`).

### WP5 acceptance (5.1 → 5.6)
- [x] 5.1 (Project 13 — R10 thread-matched 5-repeat rerun): pre-stated before run; `intra/inter_op_num_threads=1` pinned; 5 repeats + bootstrap CIs + non-monotone throughput caveat reported plainly in artifacts and copy; PNGs viewed.
- [x] 5.2 (Project 04 — V fixes): pre-stated before run; `llm_cascade_comparison` annotated with exact values + deltas; `confusion_matrix_selected` and `confusion_matrix_full_data` labeled `True label (rows)` / `Predicted label (columns)` with top-left→bottom-right diagonal; all 3 PNGs viewed with zero overlap; `reports/llm_cascade.json` untouched.
- [x] 5.3 (Project 10 — V/T items): pre-stated before run; R8 CIs verified already rendered on `uplift_by_decile.png` and `cost_sensitivity.png` (stale copy updated); three-arm evaluation switched to `measured_revenue_per_conversion_three_arm = $116.36` while keeping two-arm bit-for-bit identical at `$114.00`.
- [x] 5.4 (Project 05 — Rebuild figures + source fixes): pre-stated before run; fixed flat `1,035` contact-everyone line in `business_cost_curve` and `"no-skill baseline (base rate)"` legend in `precision_recall_curve`; rendered and viewed all 8 PNGs (6 formerly `"spec only"` + 2 existing); linked/embedded in README & docs; `metrics.json` numerically unchanged.
- [x] 5.5 (Project 03 — R7 VUS-PR + univariate baseline): pre-stated before run; implemented Paparrizos et al. 2022 VUS-PR + causal 24 h `seasonal_naive_residual` baseline + paired series-level bootstrap (`reports/nab_vus_pr.json`, DVC stage `nab_vus`, 5 new unit tests); reported both the win over seasonal-naive (`+0.212 [+0.162, +0.257]`) and the null VUS-PR diff vs IsolationForest (`+0.016 [−0.031, +0.054]`).
- [x] 5.6 (Project 02 — R3 + O2): pre-stated before run; **O2** closed (`cache: false` on `evaluate_m5_full` in `dvc.yaml`); zero-refit paired node bootstraps added for both cached `@1940` active members (`lgbm_pool_storecat` `−0.00147 [−0.00208, −0.00084]`, `lgbm_pool_dept` `−0.02481 [−0.04428, −0.00938]`); `convex_ensemble − lgbm_pool_store` (`−0.0009`) paused per `"no refit"` rule and logged in `OPEN_QUESTIONS.md`.

---

## Final Gate Results

| Gate / Suite | Command | Result |
|---|---|---|
| Ruff lint | `uv run ruff check .` | **PASS** (`All checks passed!`) |
| Ruff format | `uv run ruff format --check libs projects apps scripts` | **PASS** (`745 files already formatted`; note `ruff format --check .` flags only pre-existing untouched `03-implementation-handoff.md:58`) |
| Mypy | `uv run mypy libs projects apps` | **PASS** (`Success: no issues found in 287 source files`) |
| Story language lint | `uv run python scripts/lint_story_language.py` | **PASS** (`14 stories — 0 errors, 0 warnings`) |
| Headline numbers | `uv run python scripts/check_headline_numbers.py --check` | **PASS** (`24 claims checked, 0 finding(s)`) |
| Docs gate | `uv run python scripts/check_docs.py` | **PASS** (`check-docs: OK`) |
| Short copy | `uv run python scripts/check_short_copy.py --check` | **PASS** (`42 surfaces across 14 stories`) |
| Demo contract | `uv run python scripts/check_demo_contract.py` | **PASS** (`demo-contract: OK`) |
| Static registry | `uv run python scripts/gen_static_registry.py --check` | **PASS** (current) |
| Story short TS | `uv run python scripts/gen_story_short.py --check` | **PASS** (current) |
| Route manifest | `uv run python scripts/gen_route_manifest.py --check` | **PASS** (28 routes, current) |
| Diagram fences | `uv run python scripts/check_diagram_fences.py` | **PASS** (`71 fences, 77 registered specs, 0 unresolved`) |
| MkDocs build | `uv run mkdocs build --strict` | **PASS** (built in 0.51 s) |
| Showcase Web | `cd apps/showcase-web && npm test && npm run lint && npm run build` | **PASS** (56 files / 675 tests, eslint clean, tsc + vite build clean) |
| `projects/02-demand-forecasting` | `OMP_NUM_THREADS=1 uv run pytest projects/02-demand-forecasting -q --no-cov` | **PASS** (`218 passed`) |
| `projects/01-rag-agent` | `OMP_NUM_THREADS=1 uv run pytest projects/01-rag-agent -q -o addopts="" --import-mode=importlib` | **PASS** (`191 passed, 1 skipped` — up from `189` in `GATES.md`) |
| `projects/03-anomaly-detection` | `OMP_NUM_THREADS=1 uv run pytest projects/03-anomaly-detection -q -o addopts="" --import-mode=importlib` | **PASS** (`131 passed` — up from `126` in `GATES.md`) |
| `projects/04-nlp-classification` | `OMP_NUM_THREADS=1 uv run pytest projects/04-nlp-classification -q -o addopts="" --import-mode=importlib` | **PASS** (`96 passed` — up from `94` in `GATES.md`) |
| `projects/05-ml-pipeline-churn` | `OMP_NUM_THREADS=1 uv run pytest projects/05-ml-pipeline-churn -q -o addopts="" --import-mode=importlib` | **PASS** (`70 passed` — up from `69` in `GATES.md`) |
| `projects/06-routing-optimization` | `OMP_NUM_THREADS=1 uv run pytest projects/06-routing-optimization -q -o addopts="" --import-mode=importlib` | **PASS** (`178 passed` — up from `176` in `GATES.md`) |
| `projects/07-open-data-mobility` | `OMP_NUM_THREADS=1 uv run pytest projects/07-open-data-mobility -q -o addopts="" --import-mode=importlib` | **PASS** (`73 passed` — up from `71` in `GATES.md`) |
| `projects/10-uplift-experimentation` | `OMP_NUM_THREADS=1 uv run pytest projects/10-uplift-experimentation -q -o addopts="" --import-mode=importlib` | **PASS** (`73 passed` — up from `72` in `GATES.md`) |
| `projects/13-model-serving` | `OMP_NUM_THREADS=1 uv run pytest projects/13-model-serving -q -o addopts="" --import-mode=importlib` | **PASS** (`44 passed`) |
| `libs/portfolio-core` | `OMP_NUM_THREADS=1 uv run pytest libs/portfolio-core -q -o addopts="" --import-mode=importlib` | **PASS** (`132 passed`) |
| `apps/showcase-api` | `OMP_NUM_THREADS=1 uv run pytest apps/showcase-api -q -o addopts="" --import-mode=importlib` | **PASS** (`103 passed`) |

---

## Owner Actions Required (WP4 — Do Not Run by Agent)

Verified via read-only `uv run python scripts/stamp_metrics_meta.py --check` (exit 1: `4 stale, 4 invalid across 17 artifacts`; all 13 other `metrics.json` files remain valid and untouched):

| `metrics.json` needing owner restamp | Reason | DVC stages to `uv run dvc commit -f <stage>` after restamp |
|---|---|---|
| `projects/05-ml-pipeline-churn/reports/metrics.json` | WP3 F6 (stripped raw bootstrap `deltas`, `4,250 → 237` lines) + WP5 5.4 (`evaluate` figure rebuild) | `evaluate` |
| `projects/07-open-data-mobility/reports/metrics.json` | WP1 full re-run with temporal validation split (`gbm_lgbm_tuned` now served) | `tune`, `train_baselines`, `train_arms`, `train_nn`, `evaluate`, `aligned_naive`, `transfer`, `serving`, `dashboard` |
| `projects/10-uplift-experimentation/reports/metrics.json` | WP5 5.3 (three-arm measured converter spend `$114.00 → $116.36`; two-arm unchanged) | `evaluate`, `demo_payload` |
| `projects/13-model-serving/reports/metrics.json` | WP2 F5 + WP5 5.1 (R10 thread-matched 5-repeat rerun) | `benchmark`, `report` |

*Pre-requisite for `dvc commit` (logged in `OPEN_QUESTIONS.md` OQ-2):* `projects/04-nlp-classification/dvc.yaml` has an existing overlapping output declaration (`reports/figures` vs `reports/figures/llm_cascade_comparison.json`) that causes DVC to fail monorepo-wide before executing `dvc commit` or `dvc status`.

---

## Protected Files & Non-Negotiables Verification

Verified via `git diff --name-only` (empty output for all protected paths):
- `projects/01-rag-agent/data/*` (sealed sets): **untouched**
- `projects/04-nlp-classification/reports/llm_cascade.json` (and `reports/metrics.json`): **untouched**
- `projects/15-dynamic-pricing-rl/*` (sealed files): **untouched**
- `projects/02-demand-forecasting/reports_m5_full/demo_payload.json` (`groups.ensemble.rule`) and `reports_m5_full/metrics.json`: **untouched**
- `**/dvc.lock`: **untouched** (zero hand edits)
- `_meta` blocks: **not restamped** (left for owner WP4)
- Git mutations: **none**

---

## Skipped / Paused Items (with Reasons)

1. **WP4 (F4 — `stamp_metrics_meta.py` + `dvc commit`):** Skipped by contract — owner-only step.
2. **WP5 5.6 R3 (`convex_ensemble − lgbm_pool_store` 0.0009 paired interval):** Paused and logged in `collaboration/designs/20261209-post-wave3-fixes/OPEN_QUESTIONS.md` (OQ-1). `lgbm_pool_store@1940.parquet` and fitted model artifacts are absent from local cache; computing the interval requires a ~4–5 CPU-h refit, which violates the handoff's `"with no refit"` rule. Zero-refit paired node-level bootstrap intervals against both cached active members (`lgbm_pool_storecat` and `lgbm_pool_dept`) were computed instead, and **O2** (`cache: false` on `evaluate_m5_full`) was closed.
3. **WP1 `dvc repro` command:** Replaced with equivalent stage-ordered `mobility.cli` invocations (as explicitly permitted by handoff step 1.7) because the pre-existing monorepo DVC output overlap in `projects/04-nlp-classification/dvc.yaml` blocks DVC execution (logged in `OPEN_QUESTIONS.md` OQ-2).
4. **Ruff format on `collaboration/designs/20261209-post-wave3-fixes/03-implementation-handoff.md`:** Left untouched because the handoff file is the owner-approved contract; all 745 Python files under `libs/`, `projects/`, `apps/`, and `scripts/` pass `ruff format --check`.


---

# Follow-up round (2026-12-09)

Owner-approved follow-up round addressing `POST-EXEC-REVIEW.md` ("Required changes") and `OPEN_QUESTIONS.md` ("Owner decisions": OQ-1 Option A, OQ-2, F8–F11, and nits). No 07 HPO re-run, no `_meta` restamp, no `dvc commit`, no git mutations, and no edits to protected files.

## Per-Item Execution Summary

### 0. OQ-1 (Project 02) — `lgbm_pool_store@1940` Refit & Paired Interval (`seed 3646`)

- **Refit run:** Ran the existing member-fit path (`m5_full_refit._fit_member_parallel` + `m5_full._cached_forecast`, `n_workers=10`, same config/features/seed `42`/origin `1940` = `2016-05-22`, panel cache key `9c1457f75895`) writing `projects/02-demand-forecasting/data_m5/raw/.cache/full_forecasts/v1-9c1457f75895/lgbm_pool_store@1940.parquet` (`8.2 MB`).
  - **Reproduction gate (`±0.0005` vs committed `0.621917`):** **PASSED (exact)**. `refit_wrmsse = 0.621917276827625`, `committed = 0.621917276827625`, **`abs_delta = 0.0` (`0.000000e+00`)**.
  - **Timing:** Wall time **`3,523.3 s` (`58m 43s`)**; total CPU time **`32,023.3 s` (`8.90 CPU-h` across 10 parallel store workers)** *(logged transparently: CPU time finished slightly above the 8 CPU-h watch mark right as the final store groups completed simultaneously in the single `ThreadPoolExecutor` batch at 57–58 min wall time)*.
- **Paired interval (`seed 3646`, `41,957` valid nodes, `2,000` resamples):**
  - Extended `compute_paired_vs_floor_interval` in `projects/02-demand-forecasting/src/demand_forecasting/m5_full_refit.py` to load `lgbm_pool_store@1940.parquet` read-only from cache, verify `|delta| <= 0.0005`, record `lgbm_pool_store_abs_delta` and `lgbm_pool_store_tolerance` in `reproduction`, and replace the `not_computed` block in `projects/02-demand-forecasting/reports_m5_full/paired_intervals.json`.
  - **Result (`convex_ensemble − lgbm_pool_store`, `seed = 3646 = 42 + 3604`):**
    - `delta_point = -0.0008654506486955556` (`−0.00087`)
    - `ci95 = [-0.006154193606818451, +0.003611454759871208]` (**`[−0.00615, +0.00361]`**)
    - `noise_tol = 0.00488282418334483`
    - `reproduction_abs_delta = 0.0`
    - **Interpretation (reported plainly in copy):** The 95% CI **spans zero** — the `−0.00087` WRMSSE difference against `lgbm_pool_store` is **a near-tie**.
- **Protected files untouched:** `projects/02-demand-forecasting/reports_m5_full/metrics.json` and `reports_m5_full/demo_payload.json` (`groups.ensemble.rule`) have zero diff.
- **Files changed:**
  - `projects/02-demand-forecasting/src/demand_forecasting/m5_full_refit.py`
  - `projects/02-demand-forecasting/reports_m5_full/paired_intervals.json`
  - `projects/02-demand-forecasting/tests/test_m5_full_refit.py`
  - `projects/02-demand-forecasting/tests/test_readme_numbers.py`
  - `projects/02-demand-forecasting/README.md`
  - `projects/02-demand-forecasting/story.yaml`
  - `docs/projects/02-demand-forecasting.md`
- **Verification:** `OMP_NUM_THREADS=1 uv run pytest projects/02-demand-forecasting -q -o addopts="" --import-mode=importlib --disable-warnings` → **`218 passed`**.

### 1. F8 (Project 07) — Drift Monitor Pinned to Served Run & Months Re-Scored

- **Code changes:**
  - `projects/07-open-data-mobility/src/mobility/drift.py`: removed hardcoded `PINNED_RUN = "gbm_tuned"`; added `pinned_run_name(cfg)` deriving the pinned run from `reports/models/serving/meta.json` (`meta["train_runs"][0]`); `load_pinned_metrics(cfg, *, run_name=None)` fails loudly (`KeyError`) if `metrics.json` lacks that run; updated `score_month`, `fig_drift_bars`, `write_report`, `run_drift_check`; added `rescore_cleaned_month(month, cfg)` for offline re-scoring from `data/drift/cleaned/`.
  - `projects/07-open-data-mobility/tests/test_drift.py`: added `test_pinned_run_derived_from_serving_bundle` (including loud failure when `metrics.json` lacks the served run) and `test_committed_pinned_run_equals_served_run`.
- **Re-scored months (`data/drift/cleaned/` → `reports/drift/{2024-11,2024-12,2025-01}.{json,_mae.html,_mae.json}` + `reports/drift/DRIFT.md`):**

| Month (rows) | Old served (`gbm_tuned`, pin `4.6763`) | New served (`gbm_lgbm_tuned`, pin `4.5069`) | Old → New vs pinned | Old → New Δ vs naive-24h | Old → New p90 cov | Status |
|---|---:|---:|---:|---:|---:|---|
| `2024-11` (`152,110`) | `5.0592` | **`4.9077`** | `+8.19% → +8.89%` | `30.05% → 32.14%` | `90.65% → 90.97%` | within tolerance |
| `2024-12` (`152,375`) | `5.0458` | **`4.7760`** | `+7.90% → +5.97%` | `19.39% → 23.70%` | `91.19% → 91.46%` | within tolerance |
| `2025-01` (`152,640`) | `4.4420` | **`4.4407`** | `−5.01% → −1.47%` | `34.64% → 34.66%` | `87.38% → 87.72%` | within tolerance |

- **Copy updated:** `projects/07-open-data-mobility/{README.md,story.yaml}`, `docs/projects/07-open-data-mobility.md`.

### 2. F10 (Project 07) — Validation Paired CIs (1-Day Blocks, Deduped JSON, Refit vs HPO Labels)

- **Code changes & re-run (`scripts/val_paired_intervals.py`, `175.84 s`):**
  - Switched validation block bootstrap from 7-day blocks (`3` blocks) to **1-day blocks** (`block_days: 1`, **`n_blocks: 16`**), retaining the 265-zone cluster bootstrap alongside it.
  - Removed duplicate keys (`comparisons` duplicating `comparisons_negative_favors_first`; `n_zones` duplicating `n_zones_val`).
  - Separated `hpo_best_val_mae` (`gbm_tuned: 4.595185`, `gbm_lgbm_tuned: 4.556505`, `gbm_xgb_tuned: 4.571879`) from `refit_val_mae` (`gbm_tuned: 4.643974`, `gbm_lgbm_tuned: 4.556436`, `gbm_xgb_tuned: 4.578670`) with an explicit `refit_note`.
- **New validation paired CIs (`reports/validation_paired_intervals.json`, `n_blocks = 16` 1-day blocks, `n_zones_val = 265`):**

| Comparison (refit `ΔMAE`, negative favors first) | `ΔMAE` | 1-day-block 95% CI (`n=16`) | Zone-cluster 95% CI (`n=265`) |
|---|---:|---:|---:|
| `gbm_tuned − gbm_lgbm_tuned` | `+0.087538` | **`[+0.027063, +0.144038]`** (excludes 0) | **`[+0.010254, +0.176358]`** (excludes 0) |
| `gbm_tuned − gbm_xgb_tuned` | `+0.065304` | **`[−0.007811, +0.147957]`** (**crosses 0**) | **`[+0.001438, +0.127041]`** (excludes 0) |
| `gbm_lgbm_tuned − gbm_xgb_tuned` | `−0.022233` | **`[−0.061933, +0.027779]`** (**crosses 0**) | **`[−0.076695, +0.024767]`** (**crosses 0**) |

- **Files changed:** `projects/07-open-data-mobility/scripts/val_paired_intervals.py`, `reports/validation_paired_intervals.json`, `tests/test_val_paired_intervals.py`, `README.md`, `story.yaml`, `docs/projects/07-open-data-mobility.md`.

### 3. F9 (Project 07) — Roadmap Copy & `params.yaml` Re-Quoting

- Rewrote `projects/07-open-data-mobility/story.yaml` roadmap entries (`"Serve the temporal-validation winner"` / `"LightGBM leads both validation (4.557 MAE) and Q4 test (4.507 MAE)."` and `"Raw p90 covers 90.9% city-wide and 84.7% in no-borough zones."`).
- Re-quoted `drift.month: '2025-01'` in `projects/07-open-data-mobility/params.yaml`.
- **Verification:** `OMP_NUM_THREADS=1 uv run pytest projects/07-open-data-mobility -q -o addopts="" --import-mode=importlib --disable-warnings` → **`75 passed`** (up from `73`).

### 4. F11 (Project 05) — Fairness Slices Figure Plots Served Isotonic Policy + Zero-Bar Labels

- **Code changes:**
  - `projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py` (`fairness_slices_figure`): now plots served isotonic slices (`analysis.slices_calibrated`, `t=0.175`, cost `601`) as primary bars alongside raw XGBoost (`analysis.slices`, `t=0.225`, cost `644`) comparison bars; dynamic title `"Served isotonic policy (t=0.175) catches 2/9 two-year churners (raw missed all 9)"`; labels zero-height bars with `f"0 / n={n_pos}"` (`0 / n=9` on raw `contract=two-year`) using `constraintext="none"`, `textangle=0`, `textfont={"size": 11}`, `cliponaxis=False`, and right x-axis padding so the label renders crisp and full-size.
  - Updated `projects/05-ml-pipeline-churn/tests/test_evaluate.py` and `apps/showcase-web/src/__tests__/plotlyToECharts.test.ts` (for the updated served-vs-raw legend), plus copy in `projects/05-ml-pipeline-churn/{README.md,story.yaml}` and `docs/projects/05-ml-pipeline-churn.md`.
- **Rebuild & visual inspection:** Re-ran `churn_pipeline.cli evaluate --params-file params.yaml` (`reports/metrics.json` numerically unchanged), re-rendered `docs/assets/projects/05-ml-pipeline-churn/fairness_slices.png` (`317,174 bytes`), and inspected the PNG directly: served isotonic vs raw bars, title, subtitle, and `"0 / n=9"` zero-bar label are all legible with zero clipping or overlap.
- **Verification:** `OMP_NUM_THREADS=1 uv run pytest projects/05-ml-pipeline-churn -q -o addopts="" --import-mode=importlib --disable-warnings` → **`70 passed`**.

### 5. Nits (Projects 07, 13, 03)

- **07 permutation importance:** Added explicit explanation in `projects/07-open-data-mobility/{README.md,story.yaml}` and `docs/projects/07-open-data-mobility.md` that `gbm_feature_importance.json` is computed on `gbm_tuned` inside the torch-enabled `evaluate` process to avoid mixing LightGBM's OpenMP runtime with PyTorch on macOS (all tree arms share the same 11 features).
- **13 bootstrap band wording, sequential caveat, & `median_cell` test:**
  - `projects/13-model-serving/src/model_serving/bench.py`: renamed `*_ci95` → `*_bootstrap_band`.
  - `projects/13-model-serving/src/model_serving/report.py`: added `_normalize_cell_bands` so `reports/metrics.json` emits `*_bootstrap_band` without re-running the live benchmark; updated `paired_payloads` and `evaluation_metadata.json` protocol wording to `"5-repeat bootstrap bands"` and `"backends run sequentially, not interleaved"`.
  - `projects/13-model-serving/src/model_serving/figures.py`: updated `backend_comparison_slope` takeaway to state `"backends run sequentially, not interleaved"`; re-rendered and visually inspected `docs/assets/projects/13-model-serving/backend_comparison_slope.png` (`257,722 bytes`, clean).
  - `projects/13-model-serving/tests/test_bench_math.py`: added `test_median_cell_five_repeat_bootstrap_band` asserting deterministic seed-42 `*_bootstrap_band` bounds inside `[min, max]` and bracketing the median, with no legacy `*_ci95` keys.
  - Updated copy in `projects/13-model-serving/{README.md,story.yaml}` and `docs/projects/13-model-serving.md`.
  - Re-ran `model_serving.cli report --params-file params.yaml` and pytest → **`45 passed`** (up from `44`).
- **03 VUS-PR wording:**
  - Replaced `"Published VUS-PR"` / `"published VUS-PR"` with `"VUS-PR (Paparrizos et al. 2022 definition, reimplemented)"` across `projects/03-anomaly-detection/{README.md,story.yaml}`, `docs/projects/03-anomaly-detection.md`, `src/anomaly_detection/{nab_vus.py,cli.py}`, and regenerated `reports/nab_vus_pr.json` via `anomaly_detection.cli nab-vus` (identical numbers: `0.575 / 0.559 / 0.527 / 0.363`).
  - Verification: `OMP_NUM_THREADS=1 uv run pytest projects/03-anomaly-detection -q -o addopts="" --import-mode=importlib --disable-warnings` → **`131 passed`**.

### 6. OQ-2 (Project 04) — Fix `dvc.yaml` Overlapping Outputs

- Replaced `- reports/figures` in `projects/04-nlp-classification/dvc.yaml` (`evaluate.outs`) with the 14 individual figure files produced by `evaluate` (`confusion_matrix_selected.{html,json}`, `eda_class_balance.{html,json}`, `hpo_history.{html,json}`, `hpo_importance.{html,json}`, `per_class_f1_comparison.{html,json}`, `scale_ladder.{html,json}`, `training_curve.{html,json}`), removing the overlap with `llm_cascade`'s `reports/figures/llm_cascade_comparison.json`.
- **Verification:** `uv run dvc status` from the repo root exited **0** with **no overlapping-outputs error** (`dvc commit` not run). `projects/04-nlp-classification` pytest → **`96 passed`**.

---

## Follow-Up Round Final Gate Results

| Gate / Suite | Command | Result |
|---|---|---|
| Regenerate surfaces | `gen_story_short.py`, `gen_static_registry.py`, `gen_route_manifest.py` | **PASS** (14 stories, 14 projects / 2 demos, 28 routes) |
| Ruff lint | `uv run ruff check .` | **PASS** (`All checks passed!`) |
| Ruff format (whole repo) | `uv run ruff format --check .` | **PASS** (`1215 files already formatted`) |
| Mypy | `uv run mypy libs projects apps` | **PASS** (`Success: no issues found in 287 source files`) |
| Story language lint | `uv run python scripts/lint_story_language.py` | **PASS** (`14 stories — 0 errors, 0 warnings`) |
| Headline numbers | `uv run python scripts/check_headline_numbers.py --check` | **PASS** (`24 claims checked, 0 finding(s)`) |
| Docs gate | `uv run python scripts/check_docs.py` | **PASS** (`check-docs: OK`) |
| Short copy | `uv run python scripts/check_short_copy.py --check` | **PASS** (`42 surfaces across 14 stories`) |
| Demo contract | `uv run python scripts/check_demo_contract.py` | **PASS** (`demo-contract: OK`) |
| Static registry / storyShort / routes `--check` | `gen_static_registry.py --check`, `gen_story_short.py --check`, `gen_route_manifest.py --check` | **PASS** (all current) |
| Diagram fences | `uv run python scripts/check_diagram_fences.py` | **PASS** (`71 fences, 77 registered specs, 0 unresolved`) |
| MkDocs build | `uv run mkdocs build --strict` | **PASS** (`built in 0.49 seconds`) |
| Showcase Web | `cd apps/showcase-web && npm test && npm run lint && npm run build` | **PASS** (`56` files / `771` tests, eslint clean, build `12.24s`) |
| Monorepo DVC status | `uv run dvc status` | **PASS** (exit 0, no overlapping-outputs error) |
| `projects/02-demand-forecasting` | `OMP_NUM_THREADS=1 uv run pytest projects/02-demand-forecasting -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`218 passed`) |
| `projects/03-anomaly-detection` | `OMP_NUM_THREADS=1 uv run pytest projects/03-anomaly-detection -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`131 passed`) |
| `projects/04-nlp-classification` | `OMP_NUM_THREADS=1 uv run pytest projects/04-nlp-classification -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`96 passed`) |
| `projects/05-ml-pipeline-churn` | `OMP_NUM_THREADS=1 uv run pytest projects/05-ml-pipeline-churn -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`70 passed`) |
| `projects/07-open-data-mobility` | `OMP_NUM_THREADS=1 uv run pytest projects/07-open-data-mobility -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`75 passed`, up from `73`) |
| `projects/13-model-serving` | `OMP_NUM_THREADS=1 uv run pytest projects/13-model-serving -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`45 passed`, up from `44`) |
| `libs/portfolio-core` + `apps/showcase-api` | `OMP_NUM_THREADS=1 uv run pytest libs/portfolio-core apps/showcase-api -q -o addopts="" --import-mode=importlib --disable-warnings` | **PASS** (`235 passed`) |

## Owner Restamp + `dvc commit` List (Unchanged 4 Files — Now Unblocked by OQ-2)

Verified via `uv run python scripts/stamp_metrics_meta.py --check` (`4 stale, 4 invalid across 17 artifacts`; all other 13 `metrics.json` files including `02-demand-forecasting/reports_m5_full/metrics.json` remain valid and untouched; `uv run dvc status` now runs cleanly from the repo root):

1. `projects/05-ml-pipeline-churn/reports/metrics.json`
2. `projects/07-open-data-mobility/reports/metrics.json`
3. `projects/10-uplift-experimentation/reports/metrics.json`
4. `projects/13-model-serving/reports/metrics.json`

Protected files (`01` sealed sets, `04` `reports/llm_cascade.json`, `15` sealed files, `02` `reports_m5_full/{metrics.json,demo_payload.json}` / `groups.ensemble.rule`, all `**/dvc.lock`) verified untouched (`git diff --name-only` empty).
