# Group H result — project 09 Step 1

## Per-item results

- **done — sealed wording:** `projects/09-agentic-workflows/README.md:163-169`, `projects/09-agentic-workflows/story.yaml:301-306`, `docs/projects/09-agentic-workflows.md:154-159`: unqualified sealed-set implication → the task definitions and expected answers are fixed in committed JSON, but no evaluation split is access-sealed or score-once; the held-out set was expanded and rerun. The original occurrences at `docs/index.md:29` and `docs/llms.txt:28` remain unchanged because those files are explicitly owned by other groups.
- **done — single-prompt baseline:** `projects/09-agentic-workflows/README.md:165-167`, `projects/09-agentic-workflows/story.yaml:364-365`, `docs/projects/09-agentic-workflows.md:156-158`: baseline absence unstated → no single-prompt or plain tool-calling baseline exists, so the results do not isolate the explicit graph's contribution.
- **done — τ-bench comparison:** `projects/09-agentic-workflows/README.md:167-169`, `projects/09-agentic-workflows/story.yaml:304-306`, `docs/projects/09-agentic-workflows.md:158-159`: pass^5 reported without external placement → no τ-bench comparison exists, and these synthetic single-turn tasks are not evidence of performance on τ-bench's multi-turn policy tasks.

## Gates

All commands ran from `projects/09-agentic-workflows`:

- `uv run pytest -q -o addopts=""` — exit **0**; **107 passed, 1 warning** in 13.51 s. The coverage-floor override was used as instructed; no coverage-floor failure occurred.
- `uv run ruff check src tests` — exit **0**; all checks passed.
- `uv run ruff format --check src tests` — exit **0**; 25 files already formatted.
- `uv run mypy src` — exit **0**; no issues found in 13 source files.
- `git diff --check -- projects/09-agentic-workflows/README.md projects/09-agentic-workflows/story.yaml docs/projects/09-agentic-workflows.md` — exit **0**.

## Changed files and invariance

Files changed by group H:

- `projects/09-agentic-workflows/README.md`
- `projects/09-agentic-workflows/story.yaml`
- `docs/projects/09-agentic-workflows.md`
- `collaboration/reviews/20261128-re-review-remaining-fixes/H-result.md`

Pre-existing working-tree edits in project 09's `README.md` and `story.yaml` were preserved. No metric keys or metric values changed (`reports/metrics.json` diff vs HEAD: exit **0**). All tracked `dvc.lock`, `sealed_access.json`, and `test_episodes.json` files remain byte-identical to HEAD (combined `git diff --quiet`: exit **0**). No `_meta` blocks, generated outputs, forbidden discovery/index files, or project 08 benchmark files were touched. No generators, pipelines, hosted/paid calls, benchmarks, `seal_read`, or git mutations were run.

---

## Post-wave re-review items

- **skipped — landing-page repeat claim:** `docs/index.md:33-34`: “two repeat hosted passes confirming 15/15” → already absent in the working tree; no H edit because this file is explicitly owned by group E. A scoped search for `repeat hosted|confirming 15/15` returned no match.
- **done — configurable grading provenance:** `projects/09-agentic-workflows/src/agentic_workflows/report.py:29,190-195,280-282,397-400,433-437,472-485`, `projects/09-agentic-workflows/src/agentic_workflows/cli.py:169-227`: two hard-coded `run_label` values → `DEFAULT_RUN_LABEL` plus keyword arguments and CLI `evaluate --run-label`, forwarded on tuning and held-out paths. `reports/live_repeats_20261126/run_repeats.sh:37-40` now supplies its per-run label; `tests/test_cli.py` and `tests/test_evals.py` cover custom labels.
- **done — six offline re-grades:** `reports/live_confirmation_20261119/live_grading_metrics.json:7` and `reports/live_repeats_20261126/run{1,2,3,4,5}/live_grading_metrics.json:7`: “legacy recorded run — each task executed once” → “live confirmation, 2026-11-19” and “live repeat i of 5, 2026-11-26”. Each file was regenerated through `cli evaluate --heldout --run-label`; parsed-before/parsed-after comparison asserted that only `detail.heldout.run_label` changed, and byte comparison against the expected serialization passed.
- **done — story grammar:** `projects/09-agentic-workflows/story.yaml:314-316`: “unlike the first recorded run, mix of `10` hosted and `9` local tasks” → “unlike the first recorded run, which mixed `10` hosted and `9` local tasks”.
- **done — Results word budget:** `projects/09-agentic-workflows/story.yaml:263-320`: 559 → **529 words** against the 550-word soft budget; the stale “chart does not plot” sentence and redundant table-transition sentence were removed. `lint_story_language.py` reports no warning for 09.
- **done — nested cross-reference parenthesis:** `docs/projects/09-agentic-workflows.md:110-111`: “(see Held-out live repeats (2026-11-26))” → “; see the Held-out live repeats section”.
- **done — local-provider parenthesis:** `docs/projects/09-agentic-workflows.md:171-175`: parenthesis spanning a full sentence → close after the model tag, then a standalone “Hosted credentials were blanked…” sentence.
- **done — latency parenthesis:** `docs/projects/09-agentic-workflows.md:189-194`: “speeds. 12/19 held-out latency passes overall)” → “speeds). Overall, 12/19 held-out tasks met the latency budget.”
- **done — `suite_summary` held-out budgets:** `projects/09-agentic-workflows/src/agentic_workflows/figures.py:49-195`: no held-out all-task budget series → “held-out all tasks (19)” bars for step **18/19** and latency **12/19**, with a fourth series color and updated takeaway. Regenerated `reports/figures/suite_summary.json`, `.html`, and `docs/assets/projects/09-agentic-workflows/suite_summary.png`; `tests/test_figures.py:13-31` asserts both counts. Docs chart prose/alt text at `docs/projects/09-agentic-workflows.md:49-55` now includes both results.
- **done — `live_repeats` docs embed:** `docs/projects/09-agentic-workflows.md:154`: figure mentioned but not embedded → embedded `docs/assets/projects/09-agentic-workflows/live_repeats.png`, rendered from committed `reports/figures/live_repeats.json` with `scripts.export_readme_figures.render_png`; the PNG was visually checked.

## Post-wave gates

All project commands ran from `projects/09-agentic-workflows`:

- `uv run pytest -q -o addopts=""` — exit **0**; **108 passed, 1 warning** in 40.26 s. No coverage-floor failure occurred.
- `uv run ruff check src tests` — exit **0**; all checks passed.
- `uv run ruff format --check src tests` — exit **0**; 25 files already formatted.
- `uv run mypy src` — exit **0**; no issues found in 13 source files.
- Repo-root `uv run python scripts/lint_story_language.py` — exit **0**; 0 errors, 2 warnings in projects 03 and 08, none in 09.
- Scoped `git diff --check` — exit **0**.

## Post-wave changed files and invariance

Files touched in this round:

- `projects/09-agentic-workflows/src/agentic_workflows/cli.py`, `figures.py`, and `report.py`.
- `projects/09-agentic-workflows/tests/test_cli.py`, `test_evals.py`, and `test_figures.py`.
- `projects/09-agentic-workflows/story.yaml` and `docs/projects/09-agentic-workflows.md`.
- `projects/09-agentic-workflows/reports/live_confirmation_20261119/live_grading_metrics.json` and the five `reports/live_repeats_20261126/run<i>/live_grading_metrics.json` files.
- `projects/09-agentic-workflows/reports/live_repeats_20261126/run_repeats.sh`.
- `projects/09-agentic-workflows/reports/figures/suite_summary.json` and `suite_summary.html`.
- `docs/assets/projects/09-agentic-workflows/suite_summary.png` and new `live_repeats.png`.
- `collaboration/reviews/20261128-re-review-remaining-fixes/H-result.md`.

Metric keys changed: **none**. Graded numeric values changed: **none**; only the six requested `run_label` metadata values changed. `reports/metrics.json` remains byte-identical to HEAD (`git diff --quiet`: exit **0**). All tracked `dvc.lock`, `sealed_access.json`, and `test_episodes.json` files remain byte-identical to HEAD (combined `git diff --quiet`: exit **0**); project 09's lock SHA-256 stayed `e246e3635e2778683fce251989dd1bce9e15a01646d2ccaf5ab176a7bc2fb614`. No `_meta` block was restamped. Project 08's `bench_run_repeat.json` and all files owned by other groups were left untouched. Generated outputs were regenerated through their CLI/figure/render functions; no central generator, `dvc repro`, hosted/paid call, benchmark, `seal_read`, lock edit, or git mutation was run. Part B was not started, and no `OPEN_QUESTIONS.md` was needed.
