# Committed-Tree Re-Review — Cover Issues Result (`2026-12-01`)

Executed all 8 groups (`A`–`H`, covering Items 1–18 of `cover-issues-plan.md`) under `cover-issues-approval.md` and `gemini-continuation-report.md`.

## Group Results
- **Group A (`02 + 12`, Items 1, 4, 5, 14):** [A-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/A-result.md) — `02` pytest `25 passed`, `12` pytest `44 passed`.
- **Group B (`13 + 15`, Items 8, 15):** [B-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/B-result.md) — `13` pytest `24 passed`, `15` pytest `17 passed`.
- **Group C (`03 + 04`, Items 3, 17, 18 + ECE/T gap close):** [C-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/C-result.md) — `03` pytest `59 passed`, `04` pytest `31 passed`; `04/reports/calibration_summary.json` added from committed `ood_probabilities.csv`.
- **Group D (`01 + 10`, Items 7, 16 + Item 7 gap close):** [D-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/D-result.md) — `01` pytest `79 passed`, `10` pytest `40 passed`; `profit_frontier.json` regenerated with committed `f = 0.25` CI whisker `[$4,430, $9,370]` and dynamic metrics-backed titles.
- **Group E (`06 + 11`, Items 9, 13):** [E-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/E-result.md) — `06` pytest `176 passed`, `11` pytest `49 passed`; `memory_lollipop.png` and `speedup_overview.png` re-exported and inspected.
- **Group F (`07`, Item 10):** [F-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/F-result.md) — `07` pytest `70 passed`; `gbm_vs_nn`, `borough_mae`, `actual_vs_pred_top5`, and `green_transfer` regenerated offline; `gbm_vs_nn.png` and `borough_mae.png` inspected.
- **Group G (`08 + 05`, Items 2, 6, 11):** [G-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/G-result.md) — `08` pytest `30 passed`, `05` pytest `58 passed`; `08` `story.yaml` roadmap lengths trimmed to `<= 90` chars during central `gen_story_short.py`.
- **Group H (`09`, Item 12):** [H-result.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/H-result.md) — `09` pytest `108 passed`; provenance READMEs, pre-pass call count removal, `108` test count, `--no-cov` / `-o addopts=""` command, and `pass^5 = 17/19` plain-terms summary updated.

## Central Gates (after all edits)
- `uv run ruff check .` → exit `0` (`All checks passed!`)
- `uv run ruff format --check .` → exit `0` (`1156 files already formatted`)
- `uv run mypy libs projects apps` → exit `0` (`Success: no issues found in 282 source files`)
- `uv run python scripts/lint_story_language.py` → exit `0` (`14 stories — 0 errors, 0 warnings`)
- `uv run python scripts/check_headline_numbers.py` → exit `0` (`24 claims checked, 0 finding(s)`)
- `uv run python scripts/check_docs.py` → exit `0` (`check-docs: OK`)
- `uv run python scripts/check_short_copy.py --check` → exit `0` (`42 surfaces across 14 stories`)
- `uv run python scripts/gen_static_registry.py --check` → exit `0`
- `uv run python scripts/gen_story_short.py --check` → exit `0`
- `uv run python scripts/check_diagram_fences.py` → exit `0` (`71 fences, 77 registered specs, 0 unresolved`)
- `uv run python scripts/stamp_metrics_meta.py --check` → exit `0` (`17 artifacts carry a valid _meta`)
- `uv run mkdocs build --strict` → exit `0` (`Documentation built in 0.52 seconds`)
- `git diff --check` → exit `0`
- `cd apps/showcase-web && npm test && npm run lint && npm run build` → exit `0` (`56` test files passed, lint clean, `vite build` succeeded)
- `uv run --offline dvc dag` → exited `0` with sandbox SQLite note (`ERROR: unexpected error - unable to open database file`); pre-existing `04-nlp-classification` / `07-open-data-mobility` DVC graph items remain documented in `OPEN_QUESTIONS.md`.

## Protected Files & Owner Decisions
- `git status --short` on `projects/*/dvc.lock`, `projects/*/reports/metrics.json`, `projects/*/reports/sealed_access.json`, `projects/*/reports/test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, and `collaboration/reviews/20261130-committed-rereview/CONSOLIDATED.md` → empty (all unchanged).
- Deferred owner-only decisions (model refits, `dvc.yaml`/`dvc.lock` updates, `_meta` restamps) are recorded in [OPEN_QUESTIONS.md](file:///Users/alejandro/work/portfolio/collaboration/reviews/20261130-committed-rereview/OPEN_QUESTIONS.md).
