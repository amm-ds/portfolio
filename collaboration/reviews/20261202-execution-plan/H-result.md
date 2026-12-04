# Group H result — central generation, manifest, and gates

## Items

| item | status | evidence |
|---|---|---|
| H1 | done | Root README project 08 stack now says `one Q8_0-vs-QAT quantization pair`; `quantization frontier` is removed. |
| H2 | done | Added 13 `backend_comparison_slope` and `batch_throughput_curve`, plus 08 `toks_per_s`, to `DOCS_FIGURES`. Every stem is embedded in its docs page. E1-3 was skipped, so no 06 stem was added. |
| H3 | done | Owner accepted the two earlier out-of-ownership edits and approved the docs-index sync. Strict YAML parsing passed for all 14 stories; both generators reran successfully. Root README, `cardCopy.ts`, project docs, and `docs/projects/index.md` carry project 10's short copy. Closeout `check_short_copy.py --check` exits 0 across 42 surfaces. |
| H4 | done | Full owner commit manifest below; every listed path returned `git check-ignore` exit 1 (not ignored). |
| H5 | superseded by closeout | The first central run is retained below for history. The owner-required visible-count full pytest and all final gates are recorded in `CLOSE-result.md`. |

## Central gates

| command | exit | result |
|---|---:|---|
| `uv run ruff check .` | 0 | All checks passed. |
| `uv run ruff format --check .` | 0 | 1184 files already formatted. |
| `uv run mypy libs projects apps` | 0 | Success: no issues in 282 source files. |
| `uv run pytest -q` | 0 | Reached 100% with one visible skip; coverage 97.09% against the 80% floor. The command did not print a final test-count summary. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |
| `uv run python scripts/check_short_copy.py --check` | 1 | One violation across 42 surfaces: only the project 10 row in `docs/projects/index.md` lacks the new `short_version`. |
| `uv run python scripts/check_demo_contract.py` | 0 | Forecast workbench, churn sandbox, and static registry snapshot OK. |
| `uv run python scripts/gen_static_registry.py --check` | 0 | Static registry current. |
| `uv run python scripts/gen_story_short.py --check` | 0 | Story short map current. |
| `uv run python scripts/gen_route_manifest.py --check` | 0 | 28 routes current. |
| `uv run python scripts/stamp_metrics_meta.py --check` | 0 | 17 artifacts carry valid `_meta`; no restamp performed. |
| `uv run mkdocs build --strict` | 0 | Documentation built in 0.54 s; existing nav/Material notices only. |
| `git diff --check` | 0 | No whitespace errors. |
| `cd apps/showcase-web && npm test` | 0 | 56 files, 771 tests passed. |
| `cd apps/showcase-web && npm run lint` | 0 | ESLint passed. |
| `cd apps/showcase-web && npm run build` | 0 | TypeScript and Vite build passed in 18.19 s; existing large-chunk warning. |
| protected-path check | 0 with documented exceptions | Only pre-existing 02/03 `dvc.yaml` diffs; their hashes and `CONSOLIDATED.md` hash did not grow. |

Protected baseline hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

## Owner commit manifest

All paths below are present and not ignored (`git check-ignore` exit **1**). The first 13 are the plan's pre-existing evidence manifest; the next five are Phase 1 code/PNG deliverables; the final entries are review records.

| path | check-ignore exit |
|---|---:|
| `projects/02-demand-forecasting/reports_m5_full/paired_intervals.json` | 1 |
| `projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.html` | 1 |
| `projects/02-demand-forecasting/reports_m5_full/figures/m5_full_selection_origins.json` | 1 |
| `projects/03-anomaly-detection/reports/nab_ensemble_bootstrap.json` | 1 |
| `projects/03-anomaly-detection/reports/figures/nab_page_shares.json` | 1 |
| `projects/04-nlp-classification/reports/hpo_selection_summary.json` | 1 |
| `projects/04-nlp-classification/reports/figures/confusion_matrix_full_data.json` | 1 |
| `docs/assets/projects/04-nlp-classification/confusion_matrix_full_data.png` | 1 |
| `docs/assets/projects/04-nlp-classification/llm_cascade_comparison.png` | 1 |
| `docs/assets/projects/04-nlp-classification/scale_ladder.png` | 1 |
| `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png` | 1 |
| `projects/08-inference-serving/reports/latency_bootstrap.json` | 1 |
| `projects/10-uplift-experimentation/scripts/rebuild_committed_figures.py` | 1 |
| `projects/13-model-serving/tests/test_readme_numbers.py` | 1 |
| `docs/assets/projects/13-model-serving/backend_comparison_slope.png` | 1 |
| `docs/assets/projects/13-model-serving/batch_throughput_curve.png` | 1 |
| `projects/11-data-engineering/tests/test_report.py` | 1 |
| `docs/assets/projects/08-inference-serving/toks_per_s.png` | 1 |
| `collaboration/reviews/20261202-execution-plan/A-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/B-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/C-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/D-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/E-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/F-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/G-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/H-result.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/plan.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/phase1-approval.md` | 1 |
| `collaboration/reviews/20261202-execution-plan/execution-message.md` | 1 |

`catalog_forecasts.parquet` remains local-only and gitignored. Scratch backups live under ignored `artifacts/20261202-execution-plan-scratch/` and are not deliverables.

## Closeout acceptance

The owner accepted the two earlier out-of-ownership edits to `projects/02-demand-forecasting/story.yaml` and `docs/projects/10-uplift-experimentation.md` as they are. The owner also approved the project 10 `docs/projects/index.md` synchronization; final closeout gates are recorded in `CLOSE-result.md`.
