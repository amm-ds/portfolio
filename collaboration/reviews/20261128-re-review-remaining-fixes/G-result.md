# Group G result — post-wave re-review (08 + 05)

## Per-item results

### 08 Inference serving

- done — `docs/projects/08-inference-serving.md:100-112`, `projects/08-inference-serving/story.yaml:329-337`, `projects/08-inference-serving/README.md:102-105`, `projects/08-inference-serving/DESIGN.md:64-71`: invented cloud-rate-card comparison → dated hosted output prices checked 2026-11-29; Qwen3.6 starts at $0.40/1M in the opened [LiteLLM catalog](https://models.litellm.ai/models/qwen3.6-35b-a3b), while gpt-oss-20b starts at $0.085/1M on opened [OpenRouter pricing](https://openrouter.ai/openai/gpt-oss-20b/pricing), below the committed local $0.21 electricity estimate; hardware/input exclusions and non-matched-task caveat added.
- done — `projects/08-inference-serving/params.yaml:49-52`, `src/inference_serving/config.py:81-83`, `src/inference_serving/report.py:50-63,80-84`: hypothetical `cloud_usd_per_mtok_output` mapping and report column removed; report regenerated through `inference_serving.cli report`.
- done — `docs/projects/08-inference-serving.md:35-38`, `projects/08-inference-serving/README.md:47-52`, `projects/08-inference-serving/story.yaml:28-29,121-126`: “re-aggregate with `report`” → an offline test re-derives all cells, while `report` re-renders precomputed cells.
- done — `projects/08-inference-serving/tests/test_bench_math.py:97-122`: new committed-artifact test splits all 760 raw records into 19 ordered 40-record cells and asserts exact `build_cell` equality; passed in the full suite.
- done — `projects/08-inference-serving/src/inference_serving/schemas.py:38-44`, `src/inference_serving/bench.py:345-349`, `tests/test_fake_server.py:155`: optional legacy-compatible `engine` and `concurrency` fields added to `RequestRecord`; new runs populate both, with fake-server coverage.
- done — `docs/projects/08-inference-serving.md:52-59`, `projects/08-inference-serving/story.yaml:322-328`: “no outside comparison” → opened-source placement citing [arXiv:2511.05502](https://arxiv.org/abs/2511.05502), [vllm-metal v0.28](https://vllm.ai/blog/2026-09-22-vllm-metal-v0-28-0), and [SiliconBench](https://neurips.cc/virtual/2026/poster/139658); different-protocol caveat and Ollama-specific flat/falling-throughput possibility stated.
- done — default deletion chosen for unused quality path: `projects/08-inference-serving/src/inference_serving/quality.py` deleted; `quality-subset`, `quality-eval`, and `quant-pair` commands/helpers removed from `src/inference_serving/cli.py`; disclosures updated at `docs/projects/08-inference-serving.md:49-50`, `projects/08-inference-serving/README.md:77-81`, and `story.yaml:347-348`.
- done — seven-build wording: `docs/projects/08-inference-serving.md:7`, `projects/08-inference-serving/story.yaml:2,47-48,167-174`, `docs/llms.txt:27`: “five setups” → seven model builds, with all seven tags listed in the story.
- done (E ownership, verified) — `apps/showcase-web/src/lib/cardCopy.ts:28`, `docs/projects/index.md:20`: five → seven; E reports both edits complete.
- skipped (central close-out) — `apps/showcase-web/src/lib/storyShort.ts:18`: source `story.yaml` now says seven, but the generated file still says five; not hand-edited and `gen_story_short` was not run, as instructed.
- skipped (A ownership handoff) — root `README.md:57`: sweep found “five LLM serving setups” still present; G did not edit A’s file. A should change it to seven during close-out.
- done — `docs/projects/08-inference-serving.md:72`: throughput-only latency caption → p95 growth, 5.5–9.6× c=8/c=1 range, p50–p99 whiskers, and no implied measurements between rungs.
- done — `docs/projects/08-inference-serving.md:45-46`, `projects/08-inference-serving/README.md:65-71`: gate-only date ambiguity → explicit 2026-11-16 gate label versus raw `started_at` 2026-10-15, with the latter identified as the run date.
- done — `projects/08-inference-serving/params.yaml:37`: “Q8_0 vs 4-bit” → “Q8_0 vs unrecorded MLX quantization”.

### 05 Churn

- done (E ownership, verified) — `docs/index.md:23-24`, `apps/showcase-web/src/lib/cardCopy.ts:55`: stale [−485, −343] → committed [−508, −353]; E reports both edits complete.
- done (A/E ownership, verified) — root `README.md:54` and `docs/projects/index.md:17`: duplicated CI clause removed; one primary CI statement remains on each surface.
- done — `projects/05-ml-pipeline-churn/README.md:3-6,31-40,94,153`, `docs/llms.txt:24`, `projects/05-ml-pipeline-churn/portfolio.yaml:4-9`: “grid-searched regularization”, “cost-HPO XGB”, and served-run “cost-aware HPO” → grid-searched logistic baseline, fixed-config XGB, cost-priced OOF thresholds, and Optuna only with `model_family: auto`.
- skipped (central close-out) — `apps/showcase-web/src/lib/staticRegistry.ts:124`: source `portfolio.yaml` now says cost-priced OOF thresholds, but the generated registry still says cost-aware HPO; `gen_static_registry` was not run, as instructed.
- done — `docs/projects/05-ml-pipeline-churn.md:44-46`, `projects/05-ml-pipeline-churn/story.yaml:336`, `projects/05-ml-pipeline-churn/README.md:83-87`: “no valid trial count” → zero trials and no search score, with the earlier search’s missing record disclosed.
- done — `projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py:697-698,797-811`: cost chart now includes the logistic baseline curve and its OOF-frozen 0.450 star; “naive majority” legend → “contact everyone”.
- done — `projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py:778-786`: PR legend “logreg wave-2” → “logistic baseline”.
- done — `projects/05-ml-pipeline-churn/tests/test_evaluate.py:119-147`: regression assertions cover both renamed legends and the logistic curve/frozen star.
- done — `projects/05-ml-pipeline-churn/src/churn_pipeline/cli.py:446-480,625-638`: added offline `rebuild-figures` path; it loads persisted holdout/models and calls `predict_proba` without fitting, writes only the two requested figure pairs, and leaves metrics/sensitivity byte-identical.
- done — regenerated `projects/05-ml-pipeline-churn/reports/figures/business_cost_curve.{html,json}` and `precision_recall_curve.{html,json}` through `churn_pipeline.cli rebuild-figures`; re-exported `docs/assets/projects/05-ml-pipeline-churn/business_cost_curve.png` through `scripts/export_readme_figures.py:render_png` and visually checked the logistic curve/star and renamed legends.
- done — `projects/05-ml-pipeline-churn/DESIGN.md:10-11,27-28,35-49`: logistic-only/5,000-row synthetic design → fixed-config calibrated XGBoost on the 7,043-row telco split, with the grid-searched logistic baseline kept explicit.
- done (E handoff to G) — `docs/llms.txt:30`: project 11 “behind a parity gate” → “with a post-run parity check”.

## Gates and exit codes

- Project 08 `uv run pytest -q -o addopts=""`: exit **0** — **19 passed** in 0.88 s.
- Project 08 `uv run ruff check src tests`: exit **0**; `uv run ruff format --check src tests`: exit **0** (12 files); `uv run mypy src`: exit **0** (7 source files).
- Project 05 `uv run pytest -q -o addopts=""`: exit **0** — **69 passed** in 56.72 s.
- Project 05 `uv run ruff check src tests`: exit **0**; `uv run ruff format --check src tests`: exit **0** (23 files); `uv run mypy src`: exit **0** (11 source files).
- Project 08 `uv run python -m inference_serving.cli report`: exit **0**. Its default metrics rewrite removed `_meta` and reordered keys, so the exact pre-run HEAD bytes were restored immediately; final metrics SHA-256 is `daab9ae72d3391943aec9b0057895eacc0c29d6c80a1c5c847038adb1302aa34`, byte-identical to the pre-run file. No restamp was run.
- Project 05 `uv run python -m churn_pipeline.cli rebuild-figures`: exit **0**; metrics and sensitivity before/after SHA-256 checks were byte-identical.
- Single-figure PNG `render_png` export: exit **0**; kaleido reported its unclean-browser-kill fallback, and the PNG was read back successfully.
- Root `uv run python scripts/lint_story_language.py`: exit **0** — 0 errors, one remaining warning in project 03; no G warning.
- Root `uv run python scripts/check_docs.py`: exit **0**. Root `uv run python scripts/check_headline_numbers.py`: exit **0** — 24 claims, 0 findings.
- Scoped `git diff --check`: exit **0**. Protected-path `git diff --exit-code` over every `dvc.lock`, `sealed_access.json`, `test_episodes.json`, both projects’ metrics, and 05 sensitivity: exit **0**.

## Files changed by G

- Docs: `docs/llms.txt`, `docs/projects/05-ml-pipeline-churn.md`, `docs/projects/08-inference-serving.md`, `docs/assets/projects/05-ml-pipeline-churn/business_cost_curve.png`.
- Project 05 source/copy: `DESIGN.md`, `README.md`, `portfolio.yaml`, `story.yaml`, `src/churn_pipeline/cli.py`, `src/churn_pipeline/evaluate.py`, `tests/test_evaluate.py`.
- Project 05 generated: `reports/figures/business_cost_curve.{html,json}`, `reports/figures/precision_recall_curve.{html,json}`.
- Project 08 source/copy: `DESIGN.md`, `README.md`, `params.yaml`, `story.yaml`, `src/inference_serving/{bench,cli,config,report,schemas}.py`, `src/inference_serving/quality.py` (deleted), `tests/{test_bench_math,test_config,test_fake_server}.py`.
- Project 08 generated: `reports/report.html`, `reports/figures/{engine_panel,latency_concurrency,toks_per_s,quality_quant}.{html,json}`; protected `reports/metrics.json` was restored byte-for-byte and is not changed.
- This result file.

No metric keys or committed metric values changed. Every `dvc.lock`, `sealed_access.json`, and `test_episodes.json` remains byte-identical. No `_meta` restamps, git mutations, `dvc repro`, `seal_read`, hosted/paid inference calls, benchmarks, central generators, or Part B work. Project 08’s `bench_run_repeat.json` was not read or modified. No `OPEN_QUESTIONS.md` was needed.
