# Phase 1 closeout result

## Fixes

| fix | status | files changed | evidence |
|---|---|---|---|
| Owner acceptance of H edits | done | `H-result.md` | Owner explicitly accepted `projects/02-demand-forecasting/story.yaml` and `docs/projects/10-uplift-experimentation.md` as they are; acceptance is recorded in H-result. |
| Project 10 index short copy | done | `docs/projects/index.md` | Row contains the exact new `short_version`; `check_short_copy.py --check` exits 0 across 42 surfaces. |
| Revert 02 payload source drift | done | `projects/02-demand-forecasting/src/demand_forecasting/m5_full_payload.py`, `A-result.md` | Before `a626e39a962dbd15cc09626859ff2520258cd73a7186c95bcf46ee3b7e79c9ff`; after `15fcf471602a9abc18fdb4e7563d482eaaba10b1ebf0bff51cc96d1a37347359`, matching the recovery copy and HEAD. No pre-edit source backup existed; preflight proved the file clean, so the HEAD blob was saved as the recovery original. `demo_payload.json` untouched. |
| Importlib scoped gates | done | `A-result.md` through `G-result.md` | Every scoped command has `--import-mode=importlib` immediately after `-o addopts=""`. A: 262 passed; C: 220 passed. B's extra combined-only invocation crashed natively, detailed below; full suite passed. Obsolete packaging questions removed. |
| Full pytest count | done | `CLOSE-result.md` | `uv run pytest -q -v` exited 0 and printed `1578 passed, 1 skipped, 20 warnings in 882.67s (0:14:42)`. |
| Project 12 local model wording | done | project 12 `README.md`, `story.yaml`, docs page | `lightgbm.pkl` is described as local, gitignored DVC output; all three surfaces restore that the CLI intervals are not yet in committed `metrics.json`. Grep for `committed lightgbm.pkl` is clean. |
| Project 01 positive-count wording | done | project 01 `README.md`, `story.yaml`, docs page, `D-result.md` | Copy says 4 of 84 rows treated as answerable and distinguishes 92 actual positives. `f1_summary.json`: TP 80, FP 4, FN 12; TP+FP=84 and TP+FN=92. |
| Project 07 card baseline | done | `apps/showcase-web/src/lib/cardCopy.ts` | 4.68 versus 6.52 is labelled stored 25 h lag, not same-hour-yesterday. |
| Strict YAML and generators | done | all 14 stories parsed; generated `storyShort.ts` and `staticRegistry.ts` | `yaml.safe_load` succeeded for all 14. Both generators reran; their checks exit 0. The quoted project 02 caption remains valid. |
| Remove derived population figures | done | project 10 `story.yaml`, `README.md`, `DESIGN.md`, docs page, `D-result.md` | `$32.6k`, `$32.4k`, `+$5.6k`, and `≈$0.60` are absent from public copy. Only qualitative not-computed population-scale caveats remain. |
| Project 09 count labels | done | `figures.py`, suite JSON/HTML, `suite_summary.png`, `G-result.md` | White count labels are start-anchored inside bars, clear of whiskers. Trace values, labels, and intervals are unchanged; regenerated PNG viewed. |
| Project 08 latency title | done | `figures.py`, latency JSON/HTML, `latency_concurrency.png`, `F-result.md` | Neutral `across measured rungs` wording replaces `near-linearly`; trace data unchanged and PNG viewed. |
| Protected invariants | done | no protected files changed | Protected diff contains only the expected 02/03 `dvc.yaml`; hashes below. Gitignored repeat benchmark retained hash `4afaccb6…0099`. |

## Required gates

| command | exit | result |
|---|---:|---|
| `uv run ruff check .` | 0 | All checks passed. |
| `uv run ruff format --check .` | 0 | 1187 files already formatted. |
| `uv run mypy libs projects apps` | 0 | Success: no issues in 282 source files. |
| `uv run pytest -q -v` | 0 | **1578 passed, 1 skipped, 20 warnings in 882.67s (0:14:42)**; coverage 97.09%. |
| `uv run python scripts/check_short_copy.py --check` | 0 | Short copy single-sourced across 42 surfaces and 14 stories. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/gen_story_short.py --check` | 0 | Story short map current. |
| `uv run python scripts/gen_static_registry.py --check` | 0 | Static registry current. |
| `uv run python scripts/gen_route_manifest.py --check` | 0 | 28 routes current. |
| `uv run python scripts/stamp_metrics_meta.py --check` | 0 | 17 valid `_meta` blocks; no restamp. |
| `uv run python scripts/check_demo_contract.py` | 0 | Both demos and static registry snapshot OK. |
| `uv run mkdocs build --strict` | 0 | Documentation built in 0.51 s; existing nav/Material notices only. |
| `git diff --check` | 0 | No whitespace errors. |
| `cd apps/showcase-web && npm test` | 0 | 56 files, 771 tests passed. |
| `cd apps/showcase-web && npm run lint` | 0 | ESLint passed. |
| `cd apps/showcase-web && npm run build` | 0 | TypeScript and Vite build passed in 14.07 s; existing large-chunk warning. |

Additional scoped verification:

| command | exit | result |
|---|---:|---|
| `uv run pytest projects/02-demand-forecasting projects/12-tabular-ml-lifecycle -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 262 passed, 4 warnings in 352.10 s. |
| `uv run pytest projects/03-anomaly-detection projects/04-nlp-classification -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 220 passed, 3 warnings in 44.00 s. |
| `uv run pytest projects/13-model-serving projects/15-dynamic-pricing-rl scripts/tests -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 139 | Three attempts reached 61% then hit a native torch convolution segfault in project 15 `test_ppo.py`. The required full suite passed those tests in the complete run. |

## Protected paths

```text
 projects/02-demand-forecasting/dvc.yaml | 17 ++++++++++++-
 projects/03-anomaly-detection/dvc.yaml  | 42 +++++++++++++++++++++++++++++++++
 2 files changed, 58 insertions(+), 1 deletion(-)
```

- 02 `dvc.yaml` diff sha256: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml` diff sha256: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `projects/08-inference-serving/data/bench_run_repeat.json` sha256: `4afaccb6a952a3bcf9b2e14ff8ec3005d0af0f42490a62a7e41f2d793b480099`

## Changed tracked files (157)

```text
README.md
apps/showcase-web/scripts/mermaid-to-flow.mjs
apps/showcase-web/src/diagrams/auto/06-routing-optimization-4.ts
apps/showcase-web/src/diagrams/engineBenchmark.ts
apps/showcase-web/src/lib/cardCopy.ts
apps/showcase-web/src/lib/staticRegistry.ts
apps/showcase-web/src/lib/storyShort.ts
collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md
collaboration/reviews/20261127-grade-review-all/phase-corrections-gates.md
collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md
docs/assets/projects/01-rag-agent/final_outcome.png
docs/assets/projects/01-rag-agent/rerun_comparison.png
docs/assets/projects/01-rag-agent/retrieval_ladder.png
docs/assets/projects/07-open-data-mobility/gbm_vs_nn.png
docs/assets/projects/08-inference-serving/latency_concurrency.png
docs/assets/projects/09-agentic-workflows/suite_summary.png
docs/assets/projects/10-uplift-experimentation/profit_frontier.png
docs/assets/projects/11-data-engineering/memory_lollipop.png
docs/assets/projects/11-data-engineering/speedup_overview.png
docs/assets/readme/rag-retrieval-ladder.png
docs/projects/01-rag-agent.md
docs/projects/02-demand-forecasting.md
docs/projects/03-anomaly-detection.md
docs/projects/04-nlp-classification.md
docs/projects/05-ml-pipeline-churn.md
docs/projects/06-routing-optimization.md
docs/projects/07-open-data-mobility.md
docs/projects/08-inference-serving.md
docs/projects/09-agentic-workflows.md
docs/projects/10-uplift-experimentation.md
docs/projects/11-data-engineering.md
docs/projects/12-tabular-ml-lifecycle.md
docs/projects/13-model-serving.md
docs/projects/15-dynamic-pricing-rl.md
docs/projects/index.md
projects/01-rag-agent/README.md
projects/01-rag-agent/reports/figures/final_outcome.json
projects/01-rag-agent/reports/figures/rerun_comparison.json
projects/01-rag-agent/reports/figures/retrieval_ladder.json
projects/01-rag-agent/src/rag_agent/figures.py
projects/01-rag-agent/story.yaml
projects/02-demand-forecasting/DESIGN.md
projects/02-demand-forecasting/README.md
projects/02-demand-forecasting/dvc.yaml
projects/02-demand-forecasting/portfolio.yaml
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_candidate_ranking.html
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_candidate_ranking.json
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_per_level_wrmsse.html
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_per_level_wrmsse.json
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_pooling_panel.html
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_pooling_panel.json
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_sample_series.html
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_sample_series.json
projects/02-demand-forecasting/reports_m5_full/report.html
projects/02-demand-forecasting/src/demand_forecasting/cli.py
projects/02-demand-forecasting/src/demand_forecasting/m5_full.py
projects/02-demand-forecasting/src/demand_forecasting/m5_full_figures.py
projects/02-demand-forecasting/src/demand_forecasting/m5_full_refit.py
projects/02-demand-forecasting/src/demand_forecasting/m5_full_report.py
projects/02-demand-forecasting/story.yaml
projects/02-demand-forecasting/tests/test_figure_diet.py
projects/02-demand-forecasting/tests/test_m5_full_payload.py
projects/02-demand-forecasting/tests/test_m5_full_refit.py
projects/02-demand-forecasting/tests/test_readme_numbers.py
projects/03-anomaly-detection/README.md
projects/03-anomaly-detection/dvc.yaml
projects/03-anomaly-detection/src/anomaly_detection/cli.py
projects/03-anomaly-detection/src/anomaly_detection/nab_page_analysis.py
projects/03-anomaly-detection/story.yaml
projects/03-anomaly-detection/tests/test_cli.py
projects/03-anomaly-detection/tests/test_nab_page_analysis.py
projects/04-nlp-classification/DESIGN.md
projects/04-nlp-classification/README.md
projects/04-nlp-classification/src/nlp_classification/cli.py
projects/04-nlp-classification/src/nlp_classification/llm_cascade.py
projects/04-nlp-classification/story.yaml
projects/04-nlp-classification/tests/test_evaluate.py
projects/04-nlp-classification/tests/test_llm_cascade.py
projects/05-ml-pipeline-churn/DESIGN.md
projects/05-ml-pipeline-churn/README.md
projects/05-ml-pipeline-churn/reports/report.html
projects/05-ml-pipeline-churn/story.yaml
projects/06-routing-optimization/DESIGN.md
projects/06-routing-optimization/README.md
projects/06-routing-optimization/story.yaml
projects/07-open-data-mobility/README.md
projects/07-open-data-mobility/reports/figures/actual_vs_pred_top5.json
projects/07-open-data-mobility/reports/figures/borough_mae.json
projects/07-open-data-mobility/reports/figures/gbm_vs_nn.json
projects/07-open-data-mobility/reports/figures/green_transfer.json
projects/07-open-data-mobility/src/mobility/evaluate.py
projects/07-open-data-mobility/src/mobility/transfer.py
projects/07-open-data-mobility/story.yaml
projects/07-open-data-mobility/tests/test_transfer.py
projects/08-inference-serving/README.md
projects/08-inference-serving/reports/figures/latency_concurrency.json
projects/08-inference-serving/reports/figures/toks_per_s.json
projects/08-inference-serving/src/inference_serving/bench.py
projects/08-inference-serving/src/inference_serving/figures.py
projects/08-inference-serving/story.yaml
projects/08-inference-serving/tests/test_bench_math.py
projects/09-agentic-workflows/DESIGN.md
projects/09-agentic-workflows/README.md
projects/09-agentic-workflows/reports/figures/suite_summary.json
projects/09-agentic-workflows/reports/live_confirmation_20261119/README.md
projects/09-agentic-workflows/reports/live_repeats_20261126/README.md
projects/09-agentic-workflows/reports/live_repeats_20261126/run_repeats.sh
projects/09-agentic-workflows/src/agentic_workflows/figures.py
projects/09-agentic-workflows/story.yaml
projects/09-agentic-workflows/tests/test_figures.py
projects/10-uplift-experimentation/DESIGN.md
projects/10-uplift-experimentation/README.md
projects/10-uplift-experimentation/reports/figures/profit_frontier.json
projects/10-uplift-experimentation/reports/figures/qini_curves.json
projects/10-uplift-experimentation/reports/figures/recommended_arm_distribution.json
projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py
projects/10-uplift-experimentation/story.yaml
projects/10-uplift-experimentation/tests/test_figure_titles.py
projects/11-data-engineering/DESIGN.md
projects/11-data-engineering/README.md
projects/11-data-engineering/reports/figures/memory_lollipop.html
projects/11-data-engineering/reports/figures/normalized_heatmap.html
projects/11-data-engineering/reports/figures/scalability_lines.html
projects/11-data-engineering/reports/figures/speedup_overview.html
projects/11-data-engineering/reports/figures/speedup_overview.json
projects/11-data-engineering/reports/figures/task_times_dotplot.html
projects/11-data-engineering/reports/figures/task_times_dotplot.json
projects/11-data-engineering/reports/report.html
projects/11-data-engineering/reports/results.md
projects/11-data-engineering/src/data_engineering/figures.py
projects/11-data-engineering/src/data_engineering/report.py
projects/11-data-engineering/story.yaml
projects/12-tabular-ml-lifecycle/README.md
projects/12-tabular-ml-lifecycle/reports/figures/mi_lollipop.html
projects/12-tabular-ml-lifecycle/reports/figures/mi_lollipop.json
projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/cli.py
projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/features.py
projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/stages.py
projects/12-tabular-ml-lifecycle/story.yaml
projects/12-tabular-ml-lifecycle/tests/test_figures.py
projects/12-tabular-ml-lifecycle/tests/test_stages.py
projects/13-model-serving/DESIGN.md
projects/13-model-serving/README.md
projects/13-model-serving/src/model_serving/service/__init__.py
projects/15-dynamic-pricing-rl/DESIGN.md
projects/15-dynamic-pricing-rl/README.md
projects/15-dynamic-pricing-rl/reports/figures/bound_share_by_rho.html
projects/15-dynamic-pricing-rl/reports/figures/calibration_overview.html
projects/15-dynamic-pricing-rl/reports/figures/gap_by_slice.html
projects/15-dynamic-pricing-rl/reports/figures/gap_by_slice.json
projects/15-dynamic-pricing-rl/reports/figures/price_traces.html
projects/15-dynamic-pricing-rl/reports/figures/profit_vs_baselines.html
projects/15-dynamic-pricing-rl/reports/report.html
projects/15-dynamic-pricing-rl/src/dynamic_pricing/figures.py
projects/15-dynamic-pricing-rl/story.yaml
scripts/check_headline_numbers.py
scripts/export_readme_figures.py
```

## New untracked files and `git check-ignore` exits (85)

Every entry returns exit 1, meaning not ignored. Format: `path | exit`.

```text
collaboration/reviews/20261128-post-wave-rereview/keep-closing-gaps-plan.md | 1
collaboration/reviews/20261128-post-wave-rereview/keep-closing-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/A-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/B-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/C-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/D-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/E-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/F-keep-result.md | 1
collaboration/reviews/20261128-re-review-remaining-fixes/G-keep-result.md | 1
collaboration/reviews/20261130-committed-rereview/01-rag-agent.md | 1
collaboration/reviews/20261130-committed-rereview/02-demand-forecasting.md | 1
collaboration/reviews/20261130-committed-rereview/03-anomaly-detection.md | 1
collaboration/reviews/20261130-committed-rereview/04-nlp-classification.md | 1
collaboration/reviews/20261130-committed-rereview/05-ml-pipeline-churn.md | 1
collaboration/reviews/20261130-committed-rereview/06-routing-optimization.md | 1
collaboration/reviews/20261130-committed-rereview/07-open-data-mobility.md | 1
collaboration/reviews/20261130-committed-rereview/08-inference-serving.md | 1
collaboration/reviews/20261130-committed-rereview/09-agentic-workflows.md | 1
collaboration/reviews/20261130-committed-rereview/10-uplift-experimentation.md | 1
collaboration/reviews/20261130-committed-rereview/11-data-engineering.md | 1
collaboration/reviews/20261130-committed-rereview/12-tabular-ml-lifecycle.md | 1
collaboration/reviews/20261130-committed-rereview/13-model-serving.md | 1
collaboration/reviews/20261130-committed-rereview/15-dynamic-pricing-rl.md | 1
collaboration/reviews/20261130-committed-rereview/A-result.md | 1
collaboration/reviews/20261130-committed-rereview/B-result.md | 1
collaboration/reviews/20261130-committed-rereview/C-gap-close-message.md | 1
collaboration/reviews/20261130-committed-rereview/C-result.md | 1
collaboration/reviews/20261130-committed-rereview/D-gap-close-message.md | 1
collaboration/reviews/20261130-committed-rereview/D-result.md | 1
collaboration/reviews/20261130-committed-rereview/E-result.md | 1
collaboration/reviews/20261130-committed-rereview/F-result.md | 1
collaboration/reviews/20261130-committed-rereview/G-result.md | 1
collaboration/reviews/20261130-committed-rereview/H-result.md | 1
collaboration/reviews/20261130-committed-rereview/OPEN_QUESTIONS.md | 1
collaboration/reviews/20261130-committed-rereview/cover-issues-approval.md | 1
collaboration/reviews/20261130-committed-rereview/cover-issues-message.md | 1
collaboration/reviews/20261130-committed-rereview/cover-issues-plan.md | 1
collaboration/reviews/20261130-committed-rereview/cover-issues-result.md | 1
collaboration/reviews/20261130-committed-rereview/gemini-continuation-report.md | 1
collaboration/reviews/20261201-committed-rereview/01-rag-agent.md | 1
collaboration/reviews/20261201-committed-rereview/02-demand-forecasting.md | 1
collaboration/reviews/20261201-committed-rereview/03-anomaly-detection.md | 1
collaboration/reviews/20261201-committed-rereview/04-nlp-classification.md | 1
collaboration/reviews/20261201-committed-rereview/05-ml-pipeline-churn.md | 1
collaboration/reviews/20261201-committed-rereview/06-routing-optimization.md | 1
collaboration/reviews/20261201-committed-rereview/07-open-data-mobility.md | 1
collaboration/reviews/20261201-committed-rereview/08-inference-serving.md | 1
collaboration/reviews/20261201-committed-rereview/09-agentic-workflows.md | 1
collaboration/reviews/20261201-committed-rereview/10-uplift-experimentation.md | 1
collaboration/reviews/20261201-committed-rereview/11-data-engineering.md | 1
collaboration/reviews/20261201-committed-rereview/12-tabular-ml-lifecycle.md | 1
collaboration/reviews/20261201-committed-rereview/13-model-serving.md | 1
collaboration/reviews/20261201-committed-rereview/15-dynamic-pricing-rl.md | 1
collaboration/reviews/20261202-execution-plan/A-result.md | 1
collaboration/reviews/20261202-execution-plan/B-result.md | 1
collaboration/reviews/20261202-execution-plan/C-result.md | 1
collaboration/reviews/20261202-execution-plan/CLOSE-result.md | 1
collaboration/reviews/20261202-execution-plan/D-result.md | 1
collaboration/reviews/20261202-execution-plan/E-result.md | 1
collaboration/reviews/20261202-execution-plan/F-result.md | 1
collaboration/reviews/20261202-execution-plan/G-result.md | 1
collaboration/reviews/20261202-execution-plan/H-result.md | 1
collaboration/reviews/20261202-execution-plan/OPUS-review.md | 1
collaboration/reviews/20261202-execution-plan/close-message.md | 1
collaboration/reviews/20261202-execution-plan/execution-message.md | 1
collaboration/reviews/20261202-execution-plan/phase1-approval.md | 1
collaboration/reviews/20261202-execution-plan/plan.md | 1
docs/assets/projects/04-nlp-classification/confusion_matrix_full_data.png | 1
docs/assets/projects/04-nlp-classification/llm_cascade_comparison.png | 1
docs/assets/projects/04-nlp-classification/scale_ladder.png | 1
docs/assets/projects/08-inference-serving/toks_per_s.png | 1
docs/assets/projects/13-model-serving/backend_comparison_slope.png | 1
docs/assets/projects/13-model-serving/batch_throughput_curve.png | 1
docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png | 1
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.html | 1
projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.json | 1
projects/02-demand-forecasting/reports_m5_full/paired_intervals.json | 1
projects/03-anomaly-detection/reports/figures/nab_page_shares.json | 1
projects/03-anomaly-detection/reports/nab_ensemble_bootstrap.json | 1
projects/04-nlp-classification/reports/figures/confusion_matrix_full_data.json | 1
projects/04-nlp-classification/reports/hpo_selection_summary.json | 1
projects/08-inference-serving/reports/latency_bootstrap.json | 1
projects/10-uplift-experimentation/scripts/rebuild_committed_figures.py | 1
projects/11-data-engineering/tests/test_report.py | 1
projects/13-model-serving/tests/test_readme_numbers.py | 1
```

## Not finished

- The extra Group B three-path scoped pytest invocation remains reproducibly exit 139 in native torch at 61%; this was not one of the required central closeout gates. The required full run passed all 1,578 tests plus one skip. No required fix or central gate is unfinished.
