# Group D keep-closing result: projects 01 and 10

Date: 2026-11-29. Scope: only the seven ranked gaps for each project in `keep-closing-gaps-plan.md`.

## Per-item result

### 01-rag-agent

1. **blocked (01 overlap closed in wave; workspace DAG verification still fails)** — `projects/01-rag-agent/dvc.yaml:47-62`: whole-directory `reports/figures` output → `report.html` plus 14 individual figure files, disjoint from `evaluate_kimi`'s `kimi_generation_comparison.json` at `:66-77`; root `uv run dvc dag` exits **255** on project 03's `reports/figures` (`evaluate`) versus `reports/figures/nab_tune_surface.json` (`nab_tune`) overlap. The exact error and ownership handoff are recorded in `../20261128-post-wave-rereview/OPEN_QUESTIONS.md`.
2. **skipped-closed** — `projects/01-rag-agent/story.yaml:211` and `docs/projects/01-rag-agent.md:98-108`: single “no published comparison” line → sourced Anthropic Contextual Retrieval, MiniCheck, and Wataoka same-family/self-preference comparison, including the local methodological differences.
3. **skipped-closed** — `projects/01-rag-agent/story.yaml:20,193,203`: v3-only unsupported-answer/budget lesson → `1` v3 versus `2` rerun unsupported answers, both failure modes, and `4` v3 versus `17` rerun unanswerable budget stops (`24` total rerun stops).
4. **skipped-closed** — `projects/01-rag-agent/story.yaml:100,105,220-224` and `docs/projects/01-rag-agent.md:125-135`: unexplained `0.9636` versus `0.831` → article-level `53/55` answerable and `54/65` all-question denominators explicitly distinguished.
5. **fixed now** — `projects/01-rag-agent/story.yaml:103`: “recall@5 climbed from 0.9239 to 0.9457” without uncertainty → R0/S3 values plus `85→87 of 92; Wilson intervals overlap`; `projects/01-rag-agent/story.yaml:253`: no caveat → the same count and Wilson-overlap caveat. The other two parts were already closed at `docs/projects/01-rag-agent.md:23` (“self-reported … not calibrated”) and `story.yaml:170` (answer texts not persisted).
6. **fixed now** — `projects/01-rag-agent/story.yaml:2` and `docs/projects/01-rag-agent.md:5`: lead containing `Cited QA`, `final_v3`, and `final_v4_rerun` → plain-language original/rerun lead without run ids; `docs/projects/01-rag-agent.md:229-244`: absent sections → short `Limits` and `Reproduce` sections. The audit was already outside “Superseded” under `docs/projects/01-rag-agent.md:211`.
7. **skipped-closed** — `projects/01-rag-agent/src/rag_agent/figures.py:524-528,588-596,666-675`: all-arm labels/unwrapped subtitles → R0/S3 labels only, wrapped subtitles, and larger margins; `:679-730` plus `scripts/build_final_figures.py:144-154`: no replication figure → committed-data `rerun_comparison`; `story.yaml:182,194,293` and `docs/projects/01-rag-agent.md:119` embed it. The three current PNGs were visually inspected with no clipped subtitles.

### 10-uplift-experimentation

1. **skipped-closed** — `docs/projects/10-uplift-experimentation.md:16-18,81-87`: wholly unestablished response-model comparison → established value advantage (paired response−T CI `[−$3,617, −$48]`) with only the Qini-area ranking unresolved.
2. **skipped-closed** — `projects/10-uplift-experimentation/README.md:211-217`, `MODEL_CARD.md:72-78`, `story.yaml:306-312`, and `docs/projects/10-uplift-experimentation.md:101-107`: “weak alignment”/unspecified arm → no detectable IHDP alignment, SoloModel leading on Hillstrom, UTBoost's Womens-versus-control `42,693`-row contrast, and no local S-learner arm.
3. **blocked** — `projects/10-uplift-experimentation/src/uplift_experimentation/models.py` and the policy surfaces remain unchanged: adding an S-learner and its paired intervals requires a new model run and committed metric changes; owner decision, not started. Recorded in `../20261128-post-wave-rereview/OPEN_QUESTIONS.md`.
4. **skipped-closed** — `scripts/stamp_metrics_meta.py:85-93`: only `data/raw/dataset_contract.json` → fallback to `data/dataset_contract.json`; `projects/10-uplift-experimentation/reports/metrics.json:4` retains a non-null contract SHA. No `_meta` restamp was performed.
5. **skipped-closed** — `docs/projects/10-uplift-experimentation.md:109-126`: absent sections → explicit campaign/cost/bootstrap/planning/best-arm `Limits` and offline-aware `Reproduce` commands.
6. **skipped-closed** — `projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py:765`: “tracks the observed contrast” → “ranks coarsely; the top decile over-predicts about 2.25x”; `scripts/rebuild_decile_figure.py:14-21` regenerates solely from committed `analysis.deciles`; `docs/projects/10-uplift-experimentation.md:79` embeds the chart. The current PNG was visually inspected.
7. **skipped-closed** — `projects/10-uplift-experimentation/tests/test_models_evaluate.py:60-63`: uncontained worker parallelism → `threadpool_limits(limits=1)` around fixed-seed cross-fitting; five fresh targeted runs passed (`1 passed` each), in addition to the full suite below.

## Gates and exit codes

- Root `uv run dvc dag`: **255** — current blocker is project 03's `reports/figures` versus `reports/figures/nab_tune_surface.json`; no `dvc repro` was run.
- Project 01 `uv run pytest -q -o addopts=""`: **0** — `189 passed, 1 skipped` in 4.58s.
- Project 01 `uv run ruff check src tests`: **0**; `uv run ruff format --check src tests`: **0** (46 files); `uv run mypy src`: **0** (22 source files).
- Project 10 `uv run pytest -q -o addopts=""`: **0** — `71 passed` in 48.02s.
- Project 10 `uv run ruff check src tests`: **0**; `uv run ruff format --check src tests`: **0** (26 files); `uv run mypy src`: **0** (15 source files).
- Project 10 targeted ranking test, five consecutive runs: **0, 0, 0, 0, 0** — `1 passed` each.
- Root `uv run python scripts/lint_story_language.py`: **0** — 14 stories, 0 errors, 0 warnings.
- Root `uv run python scripts/check_short_copy.py --check`: **1** — the new project-01 `short_version` is not yet copied into root `README.md` or `docs/projects/index.md`; those files belong to groups A/E, so the synchronization handoff is recorded in `OPEN_QUESTIONS.md` and neither file was edited.
- Root `uv run python scripts/check_docs.py`: **1** — unrelated existing project-02 finding at `projects/02-demand-forecasting/README.md:112` (`changelog` development history); no group-D finding.
- Root `uv run mkdocs build --strict`: **0** — documentation built in 0.74s; existing unlisted-navigation messages only.
- Scoped `git diff --check`: **0** — no whitespace errors.

## Files changed in this keep-closing pass

- `projects/01-rag-agent/story.yaml`
- `docs/projects/01-rag-agent.md`
- `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md` (group-D entries only)
- `collaboration/reviews/20261128-re-review-remaining-fixes/D-keep-result.md`

No project-10 file was changed.

## Integrity and constraints

- Both projects' `reports/metrics.json` files remain byte-identical to HEAD (`git diff --quiet` exit **0**). Every `dvc.lock`, `sealed_access.json`, and `test_episodes.json` remains byte-identical to HEAD (`git diff --quiet` exit **0**). Project 08's `bench_run_repeat.json` was not read or touched.
- No git mutation, `dvc repro`, `seal_read`, hosted/paid call, benchmark, lockfile edit, `_meta` restamp, committed metric/sealed/RL value change, central generator, or grades-report edit occurred.
- No owned-by-other-groups root/index/discovery file was edited. No generated figure or metric file was changed in this pass.
