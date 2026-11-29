# Group E result — post-wave re-review (06 + 11)

## Per-item results

### 06 Routing Optimization

- done — `docs/projects/06-routing-optimization.md:97-106`, `projects/06-routing-optimization/story.yaml:313-320`, `projects/06-routing-optimization/README.md:259-270`: generic “no strong external baseline / references are not proven optima” → verified SINTEF fleet-first convention, Pecin et al. (2017) distance-only optima for all 56 instances, and HGS/PyVRP placement with neither solver run.
- done — external verification: opened SINTEF’s 100-customer table (hierarchical vehicles-then-distance objective and non-comparability note), Pecin et al.’s INFORMS JoC record (all 56 Solomon 100-customer instances solved), and the PyVRP paper (HGS; 2021 DIMACS VRPTW winner). No unverified per-instance optimum or PyVRP gap was added.
- done — `projects/06-routing-optimization/story.yaml:337-339,415`: “shortest published plans” → published references ranked fewest vehicles first, then distance; not the shortest possible distance.
- done — `apps/showcase-web/src/lib/cardCopy.ts:57`: “an exact solver certifies small cases only” → “small cases were solved to optimality in local runs (not committed)”.
- done — `projects/06-routing-optimization/story.yaml:21`: “roughly 4 extra trucks” → measured `3.73` extra trucks.
- done — `docs/projects/06-routing-optimization.md:12,89-91,107-108`, `projects/06-routing-optimization/story.yaml:3,164-173,237-244,321-326,377`, `projects/06-routing-optimization/README.md:176-179,272-274`: repeated uncommitted-status clauses and numeric local results (`191.8`, `2.9 s`, `0.1 s`, `1.4 s`) → qualitative local-only evidence, with the status caveat retained once per surface; no local run or new status JSON was needed.
- done — `projects/06-routing-optimization/DESIGN.md:154-156`: uncommitted `191.8 in 2.9 s` changelog detail → qualitative local result; “all seven solvers” → “all eight solvers”.
- done — `projects/06-routing-optimization/README.md:40`: “five deterministic solvers” → “six deterministic solvers”, matching the six-item list.
- done — `projects/06-routing-optimization/README.md:113-115`: contradictory “quieter machine” sentence → shared, load-sensitive runtime context.
- done — `projects/06-routing-optimization/story.yaml:164-173`: removing the small-case numeric digression also brought Training under the language-lint budget; no 06 warning remains.

### 11 Data Engineering

- done — `projects/11-data-engineering/src/data_engineering/figures.py:146-157`: sqlite-panel `enumerate(panel_tasks)` positions → shared-axis `tasks.index(t)` positions; pandas now appears in the legend from column 2.
- done — `projects/11-data-engineering/tests/test_figures.py:10-23`: added regression coverage proving no right-panel points occupy the `write_parquet` row, every engine has a `partitioned_read` point, and pandas is shown in the legend.
- done — `projects/11-data-engineering/src/data_engineering/report.py:209-218`, `projects/11-data-engineering/src/data_engineering/cli.py:214-223`: offline `build-report` now rebuilds figures from committed `metrics.json` before rebuilding the reports, rather than preserving stale figure JSON.
- done — regenerated through `uv run python -m data_engineering.cli build-report`: `reports/figures/speedup_overview.{json,html}`, the other four figure HTML files, and `reports/report.html`; re-exported `docs/assets/projects/11-data-engineering/speedup_overview.png` through `scripts/export_readme_figures.py:render_png`. Visual inspection confirms an empty sqlite-panel `write_parquet` row, populated `partitioned_read` row, and pandas legend entry.
- done — `projects/11-data-engineering/tests/test_committed_parity.py:1-26`: new committed-artifact test applies `rows_equal` to every real-run engine cell against pandas; **39/39 checks, zero failures**.
- done — `projects/11-data-engineering/story.yaml:57-58,293,381,408`, `docs/projects/11-data-engineering.md:46,69-73`, `projects/11-data-engineering/DESIGN.md:118-122`, `projects/11-data-engineering/src/data_engineering/tasks.py:30-33`, `apps/showcase-web/src/lib/cardCopy.ts:34`: cross-engine “parity gate” wording → post-run parity check; the separate in-run determinism gate remains accurately named.
- done — `projects/11-data-engineering/README.md:102-118,164-168`, `docs/projects/11-data-engineering.md:23,68-70`, `docs/projects/index.md:23`, `apps/showcase-web/src/lib/cardCopy.ts:67`: conversion-dominance/causal wording → from-files load-plus-query workflow with loading included but not separately timed, so its share is unknown.
- done — `apps/showcase-web/src/diagrams/engineBenchmark.ts:24`: pandas CSV `1.17 s` → committed `1.1648 s`.
- done — `apps/showcase-web/src/diagrams/engineBenchmark.ts:92-93`: `tasks → parity → compared+timed` → `tasks → compared+timed → post-run parity`, so timing precedes the check.
- done — `projects/11-data-engineering/README.md:201-204`: false “same four engines tie” → Polars/DuckDB `strings_groupby` comparison (`25.1×` vs `25.0×`) and their committed `4.1×–43.5×` range ahead of pandas.
- done — `docs/projects/11-data-engineering.md:90-117`: added Limits and Reproduce sections, including fresh-interpreter versus cold-cache scope, synthetic scalability scope, sqlite loading scope, and offline rebuild/test commands.
- done — `projects/11-data-engineering/story.yaml:327-331`, `projects/11-data-engineering/README.md:171-174`, `docs/projects/11-data-engineering.md:102-105`: added opened-source Polars PDS-H placement; its different vendor-run queries, hardware, and scale are explicitly not comparable to this taxi slice.

### Delegated shared-file items

- done — `docs/index.md:23-24`, `apps/showcase-web/src/lib/cardCopy.ts:55`, `apps/showcase-web/src/__tests__/ProjectsIndex.test.tsx:581,745`: stale churn interval `−485…−343` → committed `−508…−353`.
- done — `docs/projects/index.md:17`: removed the duplicated parenthetical churn CI while retaining the primary CI statement.
- done — `apps/showcase-web/src/lib/cardCopy.ts:28`, `docs/projects/index.md:20`: “five LLM serving setups” → “seven LLM serving setups”.
- done — `docs/index.md:33-34`: removed unsupported “two repeat hosted passes confirming 15/15” wording.
- skipped (ownership handoff) — root `README.md`: group A owns its remaining duplicated 05 CI clause and 11 parity-gate wording; E did not edit it.
- skipped (ownership handoff) — `docs/llms.txt`: group G owns its 11 parity-gate wording; E did not edit it.
- skipped (central close-out) — generated `storyShort.ts` and central registry/diagram generators were not run or hand-edited, as instructed.

## Gates and exit codes

- project 06, `uv run pytest -q -o addopts=""`: exit **0** — **176 passed** in 6.63 s.
- project 06, `uv run ruff check src tests`: exit **0**; `uv run ruff format --check src tests`: exit **0** (23 files); `uv run mypy src`: exit **0** (13 source files).
- project 11 focused figure/parity tests, first run: exit **1** — two test-side assumptions failed (task ordering and whether the 39 checks include the pandas baseline); after correcting those assertions, rerun exit **0** — **4 passed** in 0.57 s.
- project 11, `uv run pytest -q -o addopts=""`, first full run under concurrent gate load: exit **1** — 48 passed, one existing timing-sensitive `test_scalability_schema` failure (`loglog_slope -0.653`).
- project 11, isolated `tests/test_metrics.py::test_scalability_schema`: exit **0** — 1 passed in 4.83 s.
- project 11, full `uv run pytest -q -o addopts=""` rerun without concurrent load: exit **0** — **49 passed**, one pytest-config warning, in 233.66 s.
- project 11, `uv run ruff check src tests`: exit **0**; `uv run ruff format --check src tests`: exit **0** (22 files); `uv run mypy src`: exit **0** (14 source files).
- project 11, `uv run python -m data_engineering.cli build-report`: exit **0**, offline from committed metrics; no benchmark/evaluate run.
- docs PNG, single-figure `render_png` export: exit **0**; kaleido reported its unclean-browser-kill fallback, and the resulting PNG was read back and visually verified.
- web, `npx vitest run src/__tests__/ProjectsIndex.test.tsx src/__tests__/diagramSpecs.test.ts`: exit **0** — 2 files, **223 tests passed**; one non-fatal React `act(...)` warning.
- root, `uv run python scripts/check_diagram_fences.py`: exit **0** — 71 fences, 77 registered specs, 0 unresolved.
- root, `uv run python scripts/lint_story_language.py`: exit **1** — remaining errors are in concurrently owned 01 (figure cap and opening length) and 07 (opening length); warnings are 03 reading ease and 09 results length. No 06 or 11 error/warning remains.
- scoped `git diff --check`: exit **0**.
- `git diff --exit-code -- ':(glob)**/dvc.lock' ':(glob)**/sealed_access.json' ':(glob)**/test_episodes.json' projects/06-routing-optimization/reports/metrics.json projects/11-data-engineering/reports/metrics.json`: exit **0**.

## Files changed by E in this pass

- `apps/showcase-web/src/__tests__/ProjectsIndex.test.tsx`
- `apps/showcase-web/src/diagrams/engineBenchmark.ts`
- `apps/showcase-web/src/lib/cardCopy.ts`
- `docs/assets/projects/11-data-engineering/speedup_overview.png`
- `docs/index.md`
- `docs/projects/06-routing-optimization.md`
- `docs/projects/11-data-engineering.md`
- `docs/projects/index.md`
- `projects/06-routing-optimization/DESIGN.md`
- `projects/06-routing-optimization/README.md`
- `projects/06-routing-optimization/story.yaml`
- `projects/11-data-engineering/DESIGN.md`
- `projects/11-data-engineering/README.md`
- `projects/11-data-engineering/reports/figures/memory_lollipop.html`
- `projects/11-data-engineering/reports/figures/normalized_heatmap.html`
- `projects/11-data-engineering/reports/figures/scalability_lines.html`
- `projects/11-data-engineering/reports/figures/speedup_overview.html`
- `projects/11-data-engineering/reports/figures/speedup_overview.json`
- `projects/11-data-engineering/reports/figures/task_times_dotplot.html`
- `projects/11-data-engineering/reports/report.html`
- `projects/11-data-engineering/src/data_engineering/cli.py`
- `projects/11-data-engineering/src/data_engineering/figures.py`
- `projects/11-data-engineering/src/data_engineering/report.py`
- `projects/11-data-engineering/src/data_engineering/tasks.py`
- `projects/11-data-engineering/story.yaml`
- `projects/11-data-engineering/tests/test_committed_parity.py` (new)
- `projects/11-data-engineering/tests/test_figures.py`
- `collaboration/reviews/20261128-re-review-remaining-fixes/E-result.md`

## Invariants

No metric keys or values, `_meta`, `dvc.lock`, sealed-access, or test-episode files changed. Project 08’s `bench_run_repeat.json` was not touched. No git mutations, `dvc repro`, seal reads, hosted/paid calls, standalone benchmarks, central generators, or Part B work. No `OPEN_QUESTIONS.md` was needed because the uncommitted 06 small-case numbers were removed instead of regenerated.
