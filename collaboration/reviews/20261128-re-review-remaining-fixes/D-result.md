# Group D result: projects 01 and 10

Date: 2026-11-28
Scope: Step 1 copy/claim fixes only. No `OPEN_QUESTIONS.md` was needed.

## Per-item result

- **01 — rerun caveat: done.** `projects/01-rag-agent/README.md:9,16-18,103,261-269`, `projects/01-rag-agent/story.yaml:2,16,186,209,218,292`, and `docs/projects/01-rag-agent.md:5,14-16,85,200-208`: uncaveated F1 `0.9091` → original `final_v3` result explicitly paired with `final_v4_rerun` (same 120 questions, fresh answers) scoring F1 `0.8466`; the values match committed `reports/final_v4_rerun/agreement.json`.
- **01 — published comparison: done.** `projects/01-rag-agent/README.md:269-270`, `projects/01-rag-agent/story.yaml:211`, and `docs/projects/01-rag-agent.md:96-97`: no comparison statement → plain statement that no published external comparison exists for this custom question set and agent configuration.
- **10 — missing primary interval target: done.** `docs/projects/10-uplift-experimentation.md:62-68`: “primary policy-value interval below” without the interval → T-learner-minus-random 25%-budget interval `[+$718, +$4,767]`, sourced only from committed `reports/metrics.json` key `analysis.ci.t_learner_vs_random.profit_at_budget_diff_ci` and distinguished from per-arm AUUC.
- **10 — determinism claim: done.** `projects/10-uplift-experimentation/DESIGN.md:11-13` and matching `README.md:225-226`: blanket “deterministic under `seed: 42`” → named same-seed component test `test_bootstrap_is_deterministic_under_seed`, with end-to-end determinism explicitly not tested.
- **10 — uncounted DQ gates: done.** `docs/projects/10-uplift-experimentation.md:27`: “DQ gates” → “data-quality validation”; no unsupported gate count added.
- **10 — literature placement: done after opening both papers.** `projects/10-uplift-experimentation/README.md:211-216`, `MODEL_CARD.md:72-77`, `story.yaml:306-311`, and `docs/projects/10-uplift-experimentation.md:97-102`: search-result-only references → verified, qualified placement stating that UTBoost is not like-for-like (normalized Qini, different HILLSTROM arm construction, no local arm) and UpliftBench motivates caution about Qini rather than supplying a project score.
- **10 — uplift-by-decile chart: done by explicit scope statement.** `docs/projects/10-uplift-experimentation.md:106-108`: chart absent without explanation → `uplift_by_decile` explicitly identified as story-only on the docs page; no figure was regenerated.

## Paper verification

- Opened [UTBoost, arXiv 2312.02573](https://arxiv.org/html/2312.02573). Its Table 1 gives HILLSTROM `42,693` rows, and Section 5.1 reports CausalGBM relative gains of “1.1%, 1.3%, 22.7%, and 1.5%” across the four datasets; the HILLSTROM entry is `1.3%`. The paper specifies 10-fold cross-validation and normalized Qini. These numbers were verification evidence only and were not added to project copy.
- Opened [UpliftBench, arXiv 2608.00915](https://arxiv.org/abs/2608.00915). Its abstract evaluates `12` estimators across `7` dataset families and reports Qini mean rank correlation with effect accuracy of `+0.07`, 95% CI `[-0.03, +0.16]`, across `100` IHDP realizations. These numbers were verification evidence only and were not added to project copy.

No literature citation was added from search snippets alone.

## Gates and exit codes

- Project 01 `uv run pytest -q -o addopts=""`: **0** — 190 passed, 2 warnings in 3.77s (final rerun; the first run also passed in 3.72s).
- Project 01 `uv run ruff check src tests`: **0** — all checks passed.
- Project 01 `uv run ruff format --check src tests`: **0** — 46 files already formatted.
- Project 01 `uv run mypy src`: **0** — no issues in 22 source files.
- Project 10 `uv run pytest -q -o addopts=""`: **0** — 71 passed in 36.38s.
- Project 10 `uv run ruff check src tests`: **0** — all checks passed.
- Project 10 `uv run ruff format --check src tests`: **0** — 26 files already formatted.
- Project 10 `uv run mypy src`: **0** — no issues in 15 source files.
- Root `uv run python scripts/lint_story_language.py`: **0** — 0 errors, 6 non-blocking existing warnings (03, 06, 07, 12, 13). An intermediate project-01 first-section-cap error was fixed before this final run.
- Root `uv run python scripts/check_docs.py`: **0** — OK.
- Root `uv run python scripts/check_headline_numbers.py`: **0** — 24 claims checked, 0 findings.
- Root `uv run python scripts/check_short_copy.py --check`: **1** — project 01 passes after shortening its `short_version`; the remaining error is outside group D, at `projects/04-nlp-classification/story.yaml` `roadmap.3.detail` (over 90 characters).
- Root `uv run mkdocs build --strict`: **0** — documentation built in 0.46s; existing unlisted-navigation messages only.
- Scoped `git diff --check`: **0** — no whitespace errors.
- Root `uv run python scripts/stamp_metrics_meta.py --check`: **1**, expected — 5 stale, 0 invalid across 17 artifacts: projects 02, 07, 12, 13, and 15. None belongs to group D; nothing was restamped.

No coverage-floor failure occurred because the required `-o addopts=""` form was used. No tests or source files were changed.

## Files changed by group D

- `projects/01-rag-agent/README.md`
- `projects/01-rag-agent/story.yaml`
- `docs/projects/01-rag-agent.md`
- `projects/10-uplift-experimentation/README.md`
- `projects/10-uplift-experimentation/MODEL_CARD.md`
- `projects/10-uplift-experimentation/DESIGN.md`
- `projects/10-uplift-experimentation/story.yaml`
- `docs/projects/10-uplift-experimentation.md`
- `collaboration/reviews/20261128-re-review-remaining-fixes/D-result.md`

## Integrity and constraints

- Metric keys changed: **none**. Both projects' `reports/metrics.json` files have no worktree-vs-HEAD diff.
- Every `dvc.lock`, `sealed_access.json`, and `test_episodes.json` remains byte-identical to HEAD (`git diff --quiet` exit 0 for each scoped check).
- No `_meta` block was edited or restamped. Project 08's `bench_run_repeat.json` was not read or touched.
- No git mutation, `dvc repro`, `seal_read`, benchmark, lockfile hand-edit, or hosted/paid model call occurred. Public arXiv pages were fetched solely for the required citation verification.
- No central generator was run. Because project 01's `short_version` changed, the central `storyShort.ts` regeneration remains for the designated central owner; group D did not edit that generated file.
- No figure was re-rendered and no shared root/index/discovery file was touched.

---

# Post-wave re-review: group D (01 + 10), 2026-11-29

## Per-item result

- **01 — DVC overlap: done; workspace DAG verification blocked outside group D.** `projects/01-rag-agent/dvc.yaml:49-62`: whole-directory `reports/figures` output → 14 individually declared evaluation figure files, disjoint from `evaluate_kimi`'s `kimi_generation_comparison.json`; `uv run dvc dag` now exits **255** only on project 04's separate `reports/figures`/`llm_cascade_comparison.json` overlap, recorded in `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`.
- **01 — full-pipeline reproduction copy: done.** `projects/01-rag-agent/README.md:42-50`: `uv run dvc repro` as the full-pipeline command → `dvc dag`/`dvc metrics show` plus explicit disclosure that final_v3 E2E and final_v4_rerun are not DVC stages.
- **01 — method comparison: done after opening all three sources.** `projects/01-rag-agent/story.yaml:211` and `docs/projects/01-rag-agent.md:98-108`: “no published external comparison” alone → sourced comparison with Anthropic Contextual Retrieval, MiniCheck, and Wataoka et al.'s same-family/self-preference judge bias, with the local methodological differences stated.
- **01 — v3 budget/refusal lesson: done.** `projects/01-rag-agent/story.yaml:193,203`: v3-only overcaution/four-budget-stop lesson → both failure modes, including the rerun's 17 unanswerable budget stops and 24 total stops.
- **01 — recall denominators: done.** `projects/01-rag-agent/story.yaml:100,105`, `README.md:117-119`, and `docs/projects/01-rag-agent.md:125-129`: unexplained `0.9636` versus `0.831` → article-level `53/55` answerable versus `54/65` all-question denominators explicitly distinguished.
- **01 — calibrated confidence: done.** `docs/projects/01-rag-agent.md:22-24` and `projects/01-rag-agent/src/rag_agent/agent.py:6`: “calibrated confidence” → self-reported, uncalibrated confidence.
- **01 — trace persistence: done.** `projects/01-rag-agent/story.yaml:170`: “every trace committed” → question-level traces committed but final_v3 answer texts not persisted, so the original run cannot be re-graded.
- **01 — current audit placed under Superseded: done.** `docs/projects/01-rag-agent.md:197-225`: judge audit/rerun paragraph under “Superseded grounding configuration” → separate `## Judge audit and replication`; only set C/history remains under Superseded.
- **01 — clipped subtitles and overlapping labels: done.** `projects/01-rag-agent/src/rag_agent/figures.py:524-528,588,666`: all-arm bar labels and unwrapped subtitles → R0/S3 labels only, wrapped subtitles, and larger top margins; `scripts/build_final_figures.py` regenerated the figure JSON/HTML and scoped `render_png` calls regenerated `retrieval_ladder.png`, `final_outcome.png`, and the README ladder. Both PNGs were visually inspected with no clipping or subtitle/subplot collision.
- **01 — v3-versus-rerun figure: done.** `projects/01-rag-agent/src/rag_agent/figures.py:679`, `scripts/build_final_figures.py:144-156`, `story.yaml:182,194,293`, and `docs/projects/01-rag-agent.md:119`: no replication visual → committed-data `rerun_comparison` covering F1, budget stops, and unanswerable refusals; new `reports/figures/rerun_comparison.json` and `docs/assets/projects/01-rag-agent/rerun_comparison.png` were generated and the PNG was visually inspected.
- **10 — contradictory headline: done.** `docs/projects/10-uplift-experimentation.md:14-19`: response-model ranking presented as wholly unestablished → value advantage established by the paired CI, with only the Qini-area ranking unresolved.
- **10 — literature copy: done after opening both papers.** `projects/10-uplift-experimentation/README.md:211-217`, `MODEL_CARD.md:72-78`, `story.yaml:306-312`, and `docs/projects/10-uplift-experimentation.md:101-107`: “weak Qini alignment”/unspecified arm construction → no detectable IHDP alignment, single-model SoloModel leading on Hillstrom, UTBoost's Womens-versus-control 42,693-row contrast, and no local S-learner arm. The 42,693 total matches committed `segment_summary.json` Womens plus control counts.
- **10 — dataset provenance path: done, no restamp.** `scripts/stamp_metrics_meta.py:85-93`: only `data/raw/dataset_contract.json` → fallback to `data/dataset_contract.json`; a direct `block_for` check matched the committed contract SHA exactly, and metrics/_meta bytes were not changed.
- **10 — docs Limits and Reproduce: done.** `docs/projects/10-uplift-experimentation.md:109-127`: sections absent → explicit campaign/cost/bootstrap/planning/best-arm limits and offline-aware reproduction commands.
- **10 — decile title and missing chart: done.** `projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py:765`, `scripts/rebuild_decile_figure.py:1-25`, and `docs/projects/10-uplift-experimentation.md:79`: “tracks the observed contrast”/no docs chart → “ranks coarsely; top decile over-predicts about 2.25x” plus embedded `uplift_by_decile.png`; regenerated solely from committed `analysis.deciles`, and the PNG was visually inspected.
- **10 — flaky ranking test: done.** `projects/10-uplift-experimentation/tests/test_models_evaluate.py:60-63`: uncontained worker parallelism → `threadpool_limits(limits=1)` around fixed-seed cross-fitting; five consecutive targeted runs exited **0** (1 passed each), and the full-suite result is recorded below.

## Gates and exit codes (post-wave)

- Project 01 `uv run pytest -q -o addopts=""`: **0** — 189 passed, 1 skipped.
- Project 01 `uv run ruff check src tests`: **0**; `uv run ruff format --check src tests`: **0** (46 files); `uv run mypy src`: **0** (22 source files).
- Project 10 `uv run pytest -q -o addopts=""`: **0** — 71 passed in 370.00s.
- Project 10 `uv run ruff check src tests`: **0**; `uv run ruff format --check src tests`: **0** (26 files); `uv run mypy src`: **0** (15 source files).
- Targeted figure regressions: project 01 **0** (2 passed); project 10 **0** (1 passed).
- Root `uv run python scripts/lint_story_language.py`: **1** — group D stories clean; remaining error is project 07's first-section cap, with warnings in 03 and 09.
- Root `uv run python scripts/check_docs.py`: **0** — OK.
- Root `uv run python scripts/check_headline_numbers.py`: **0** — 24 claims, 0 findings.
- Root `uv run python scripts/check_short_copy.py --check`: **1** — project 07 `short_version` over 280 characters; no group D finding.
- Root `uv run python scripts/stamp_metrics_meta.py --check`: **1** — 5 stale, 0 invalid, all outside group D (02, 07, 12, 13, 15); no group D artifact flagged and nothing restamped.
- Scoped `git diff --check`: **0** — no whitespace errors.

## Files changed in this post-wave pass

- `projects/01-rag-agent/dvc.yaml`, `README.md`, `story.yaml`, `src/rag_agent/agent.py`, `src/rag_agent/figures.py`, `scripts/build_final_figures.py`, `tests/test_figures.py`
- `projects/01-rag-agent/reports/figures/{failure_taxonomy,final_outcome,retrieval_ladder,rerun_comparison}.json` and their generated HTML; `docs/assets/projects/01-rag-agent/{retrieval_ladder,final_outcome,rerun_comparison}.png`; `docs/assets/readme/rag-retrieval-ladder.png`
- `docs/projects/01-rag-agent.md`
- `projects/10-uplift-experimentation/README.md`, `MODEL_CARD.md`, `story.yaml`, `src/uplift_experimentation/evaluate.py`, `tests/test_figure_titles.py`, `tests/test_models_evaluate.py`, `scripts/rebuild_decile_figure.py`
- `projects/10-uplift-experimentation/reports/figures/uplift_by_decile.{json,html}`; `docs/assets/projects/10-uplift-experimentation/uplift_by_decile.png`; `docs/projects/10-uplift-experimentation.md`
- `scripts/stamp_metrics_meta.py`, `scripts/export_readme_figures.py` (scoped figure registrations only; the central generator was not run)
- `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`, `collaboration/reviews/20261128-re-review-remaining-fixes/D-result.md`

## Integrity and constraints (post-wave)

- Metric keys changed: **none**; both projects' `reports/metrics.json` files remain byte-identical to HEAD. Only figure payloads and permitted source/copy files changed.
- Every `dvc.lock`, `sealed_access.json`, and `test_episodes.json` remains byte-identical to HEAD (`git diff --quiet` exit 0). Project 08's `bench_run_repeat.json` was not read or touched.
- No `_meta` restamp, git mutation, `dvc repro`, `seal_read`, benchmark, hosted/paid model call, central generator run, or hand-edited lockfile occurred. Public paper pages were fetched only for citation verification.
- Part B was not started: no S-learner arm or other new model run was added.
