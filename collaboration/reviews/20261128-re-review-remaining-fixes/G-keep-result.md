# Group G keep-closing result — 08 + 05

Outcome: **11 skipped (closed in wave), 4 fixed now, 0 blocked**. The four fixes were 05's headline interval, literature placement, stale generated `report.html`, and retained-bootstrap wording. No `OPEN_QUESTIONS.md` was needed.

## 08 Inference serving

1. **Skipped (closed in wave) — hosted-cost placement.** `docs/projects/08-inference-serving.md:100-110` and `projects/08-inference-serving/story.yaml:329-337` use dated, linked public output prices: Qwen3.6 hosted from $0.40/1M versus local electricity $0.12, and hosted gpt-oss-20b from $0.085/1M versus local $0.21. Hardware, input-token, and unmatched-task caveats are explicit. The hypothetical `cloud_usd_per_mtok_output` mapping is absent.
2. **Skipped (closed in wave) — offline aggregation claim and record fields.** `docs/projects/08-inference-serving.md:35-38`, `projects/08-inference-serving/README.md:47-51`, and `story.yaml:121-126` now say a test re-derives all 19 cells while `report` only re-renders stored cells. `tests/test_bench_math.py:97-122` checks all 19 cells / 760 records exactly. `src/inference_serving/schemas.py:38-43` has optional legacy-compatible `engine` and `concurrency` fields.
3. **Skipped (closed in wave) — outside placement.** `docs/projects/08-inference-serving.md:52-59` and `story.yaml:322-328` cite arXiv:2511.05502, vllm-metal v0.28, and SiliconBench, with protocol and Ollama/batching caveats.
4. **Skipped (closed in wave) — dead quality module.** `src/inference_serving/quality.py` is absent; the `quality-subset`, `quality-eval`, and `quant-pair` commands are absent. `README.md:79-80` and `story.yaml:347-348` disclose that the unused path was removed and produced no results.
5. **Skipped (closed in wave) — setup count.** `docs/projects/08-inference-serving.md:7`, `story.yaml:2,47-48,167-174`, `docs/llms.txt:27`, root `README.md:57`, `docs/projects/index.md:20`, and generated `storyShort.ts:18` all say seven; the story lists all seven model builds.
6. **Skipped (closed in wave) — latency caption and gate date.** `docs/projects/08-inference-serving.md:72` describes p95 growth, the 5.5–9.6× range, p50–p99 whiskers, and measured rungs only. `docs/projects/08-inference-serving.md:45-46` and `projects/08-inference-serving/README.md:69-71` distinguish gate label 2026-11-16 from raw `started_at` 2026-10-15. `params.yaml:37` says unrecorded MLX quantization.

## 05 Churn

1. **Skipped (closed in wave) — stale public interval.** `docs/index.md:24` and `apps/showcase-web/src/lib/cardCopy.ts:55` use −508 to −353. `apps/showcase-web/src/__tests__/ProjectsIndex.test.tsx:581,745` pins the corrected card text; no −485 to −343 occurrence remains on those surfaces.
2. **Skipped (closed in wave) — duplicated CI and search label.** Root `README.md:54` and `docs/projects/index.md:17` each contain one CI clause, not two. The root row no longer says `cost-aware HPO`; `docs/llms.txt:24` says `cost-priced OOF thresholds`.
3. **Fixed now — ambiguous headline interval.** In `projects/05-ml-pipeline-churn/story.yaml:2-3` and `docs/projects/05-ml-pipeline-churn.md:6`, the old `contact-everyone (95% CI -$508 to -$353)` wording became `contact-everyone (cost delta −$434, 95% CI −$508 to −$353)`. The new `short_version` is 160 characters, below the 244-character cap. The contract-rule caveat remains in the body (`docs/projects/05-ml-pipeline-churn.md:57-59`, `story.yaml:250-254`). Root `README.md`, `docs/projects/index.md`, and generated `storyShort.ts` still hold the old copy because they belong to A/E/central close-out; they were not edited.
4. **Fixed now — literature placement.** Added one matching sentence to `docs/projects/05-ml-pipeline-churn.md:49` and `projects/05-ml-pipeline-churn/story.yaml:234`: holdout ROC-AUC 0.832–0.839 is at or just below published tuned-GBDT results of 0.840–0.846, with tabular foundation models at 0.848–0.850; no CatBoost or TabPFN arm was run. Both full arXiv HTML texts were opened and read before citing. [arXiv:2611.12942](https://arxiv.org/abs/2611.12942), Table 17 reports Telco means 0.844 LightGBM, 0.846 XGBoost, 0.845 CatBoost, and 0.848–0.850 for TabICL/TabPFN; [arXiv:2607.10260](https://arxiv.org/abs/2607.10260), Table VIII reports 0.8408 XGBoost, 0.8397 LightGBM, and 0.8403 CatBoost. This resolves the snippet disagreement from the paper's actual table.
5. **Skipped (closed in wave) — search overclaims.** `projects/05-ml-pipeline-churn/README.md:3-6,31-43,49-61,94,153` describes a grid-searched logistic baseline, fixed-config XGB, and Optuna only with `model_family: auto`; `GridSearchCV(C)` is on the logistic branch. `docs/llms.txt:24` says cost-priced OOF thresholds.
6. **Skipped (closed in wave) — trial-count wording.** `docs/projects/05-ml-pipeline-churn.md:39-43`, `projects/05-ml-pipeline-churn/README.md:83-87`, and `story.yaml:336` say zero trials and no search score, and disclose that the earlier XGBoost search record was not kept.
7. **Fixed now (residual generated report) — comparator curves and legends.** The wave had already fixed `evaluate.py:778-811`, the standalone figure JSON/HTML, and the docs PNG: contact-everyone and the logistic curve/frozen 0.450 star are present, and the PR legend is `logistic baseline`. However, committed `reports/report.html` still embedded the old `naive majority` and `logreg wave-2` traces without the logistic curve. Regenerated `projects/05-ml-pipeline-churn/reports/report.html` through `portfolio_eval.report.ReportBuilder` from committed `metrics.json` and figure JSON in a temporary directory, copying only the generated HTML back; it now contains `contact everyone`, `logistic baseline`, and the 0.450 star. No fit or metric write occurred.
8. **Skipped (closed in wave) — stale design.** `projects/05-ml-pipeline-churn/DESIGN.md:10-11,27-49` describes fixed-config calibrated XGBoost on the 7,043-row telco split, with the logistic grid-search baseline kept explicit; the mermaid diagram has the 5,634/1,409 split and both branches.
9. **Fixed now — logistic interval not retained.** Chose the permitted copy-only option; no metric or sibling report was added. Old claims of two retained bootstraps became one retained 2,000-resample bootstrap against contact-everyone, with logistic-at-0.5 explicitly a point-cost comparator without a retained interval. Updated `docs/projects/05-ml-pipeline-churn.md:21-22,50-54`, `projects/05-ml-pipeline-churn/story.yaml:192-194,364-369`, `projects/05-ml-pipeline-churn/README.md:68-73`, and `projects/05-ml-pipeline-churn/DESIGN.md:61-64`. Existing exact-number disclosures at `story.yaml:316-317` and `README.md:102-103` remain consistent. `reports/metrics.json` is byte-identical.

## Gates and exit codes

All commands below exited **0**.

- Project 08: `uv run pytest -q -o addopts=""` — **19 passed** in 1.83 s.
- Project 08: `uv run ruff check src tests` — passed.
- Project 08: `uv run ruff format --check src tests` — 12 files already formatted.
- Project 08: `uv run mypy src` — no issues in 7 source files.
- Project 05: `uv run pytest -q -o addopts=""` — **69 passed** in 40.63 s.
- Project 05: `uv run ruff check src tests` — passed.
- Project 05: `uv run ruff format --check src tests` — 23 files already formatted.
- Project 05: `uv run mypy src` — no issues in 11 source files.
- Root: `uv run python scripts/lint_story_language.py` — 14 stories, 0 errors, 0 warnings.
- Root: `uv run python scripts/check_docs.py` — OK.
- Root: `uv run python scripts/check_headline_numbers.py` — 24 claims, 0 findings.
- Scoped `git diff --check` — clean.
- Protected `git diff --exit-code` over every `dvc.lock`, `sealed_access.json`, `test_episodes.json`, `reports/metrics.json`, and `data/bench_run_repeat.json` — no differences.

## Files changed by this keep-closing run

- `docs/projects/05-ml-pipeline-churn.md`
- `projects/05-ml-pipeline-churn/story.yaml`
- `projects/05-ml-pipeline-churn/README.md`
- `projects/05-ml-pipeline-churn/DESIGN.md`
- `projects/05-ml-pipeline-churn/reports/report.html` (regenerated through `ReportBuilder`)
- `collaboration/reviews/20261128-re-review-remaining-fixes/G-keep-result.md`

`docs/llms.txt` was audited but needed no new edit. Temporary downloaded paper text was removed after verification.

## Close-out handoff and constraints

- Central close-out must regenerate `apps/showcase-web/src/lib/storyShort.ts` from the updated 05 `story.yaml`; it still has the old headline. A/E own the matching root `README.md:54` and `docs/projects/index.md:17` copies, which also still have the old headline. G did not edit those files or run central generators.
- No git mutations, `dvc repro`, lock edits, `_meta` restamps, `seal_read`, hosted/paid inference calls, benchmarks, grades-report edits, or central generators.
- Every `dvc.lock`, sealed/RL artifact, and committed `reports/metrics.json` remains byte-identical. Project 08's `bench_run_repeat.json` was not modified. No metric values changed and no new model run was performed.
