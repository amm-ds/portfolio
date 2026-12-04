# Group E keep-closing result — 06 + 11

Date: 2026-11-29  
Scope: the six ranked 06 gaps and five ranked 11 gaps in `../20261128-post-wave-rereview/keep-closing-gaps-plan.md`.

Summary: **9 skipped (closed in wave), 1 fixed now, 1 blocked by file ownership**. No new run, benchmark, generated-artifact regeneration, metric edit, lock edit, or central generator was used.

## 06 Routing Optimization

### 1. SOTA placement — skipped (closed in wave)

Current evidence:

- `docs/projects/06-routing-optimization.md:93-100` distinguishes SINTEF's fleet-first table from Pecin et al.'s distance-only optima for all 56 instances and says neither HGS nor PyVRP was run.
- `projects/06-routing-optimization/story.yaml:313-319` and `projects/06-routing-optimization/README.md:259-268` carry the same placement and comparability caveat.

### 2. Wrong glossary definition — skipped (closed in wave)

- `projects/06-routing-optimization/story.yaml:338-339,415` now defines best-known solutions as published plans ranked fewest vehicles first, then distance under the SINTEF convention, not the shortest possible distance.
- The former "shortest published plans" wording is absent.

### 3. Stale landing card — skipped (closed in wave)

- `apps/showcase-web/src/lib/cardCopy.ts:57` says "small cases were solved to optimality in local runs (not committed)"; the old "an exact solver certifies small cases only" wording is absent.
- The associated `ProjectsIndex` tests passed in the web gate below.

### 4. Uncommitted small-case numbers — skipped (closed in wave)

- The small-case passages are qualitative in `projects/06-routing-optimization/story.yaml:164-172,320-321,377`, `projects/06-routing-optimization/README.md:176-178,270-271`, `docs/projects/06-routing-optimization.md:103-104`, and `projects/06-routing-optimization/DESIGN.md:152-156`.
- The former uncommitted `191.8`, `2.9 s`, `0.1 s`, and `1.4 s` small-case claims are gone. The copy retains the local-only/not-committed caveat.
- Copy-only resolution confirmed; no local run or new status JSON was created.

### 5. Truck count, repetition, hero, and training budget — skipped (closed in wave)

- `projects/06-routing-optimization/story.yaml:3` and `docs/projects/06-routing-optimization.md:10` use the shortened hero with about 3.7 more vehicles and local-only small-case evidence.
- `projects/06-routing-optimization/story.yaml:21` uses the measured `3.73` extra trucks; "roughly 4 extra trucks" is absent.
- The explicit not-committed status caveat is retained once per principal surface (`story.yaml:320-321`, `README.md:270-271`, docs `:103-104`).
- Root `uv run python scripts/lint_story_language.py` exited 0 with **14 stories, 0 errors, 0 warnings**, confirming the 06 Training section no longer exceeds the 550-word soft budget.

### 6. README/DESIGN internal drift — skipped (closed in wave)

- `projects/06-routing-optimization/README.md:40` says **six deterministic solvers**.
- The contradictory "quieter machine" sentence is absent.
- `projects/06-routing-optimization/DESIGN.md:156` says **all eight solvers**.

## 11 Data Engineering

### 1. `speedup_overview` row placement and legend — skipped (closed in wave)

- `projects/11-data-engineering/src/data_engineering/figures.py:146-157` uses `tasks.index(t)` for the shared axis and enables the pandas legend entry in column 2.
- `projects/11-data-engineering/tests/test_figures.py:11-24` pins the empty sqlite `write_parquet` row, populated `partitioned_read` row, and pandas legend.
- A direct read of committed `reports/figures/speedup_overview.json` confirmed all three right-panel traces use the corrected shared-axis positions and pandas has `showlegend: true`.
- The full project suite, including these regression tests, passed. No rebuild was needed in this pass.

### 2. Committed cross-engine parity check — skipped (closed in wave)

- `projects/11-data-engineering/tests/test_committed_parity.py:9-24` loads the real committed `reports/metrics.json`, applies `rows_equal`, and asserts **39 checks with zero failures**.
- The test passed in the full 49-test project suite.

### 3. Cross-engine parity "gate" wording — blocked (one group-A-owned occurrence remains)

All E-owned/project surfaces and the group-G handoff are closed:

- `projects/11-data-engineering/story.yaml:57-58,381,408`, `docs/projects/11-data-engineering.md:34-37,46,69-72`, and `projects/11-data-engineering/DESIGN.md:118-122` distinguish the in-run determinism gate from the post-run cross-engine parity check.
- `apps/showcase-web/src/lib/cardCopy.ts:34` says "post-run row-parity check".
- `docs/llms.txt:30` says "post-run parity check".

**Remaining blocker:** root `README.md:60` still has `Stack: ... sqlite, parity gate, ...`. Group A owns root `README.md`, so E did not edit it. This item needs that one delegated copy replacement (`parity gate` → `post-run parity check`) by group A/central close-out.

### 4. Conversion-dominance contradiction — fixed now

The wave had fixed the explicitly listed table/alt-text surfaces, but several residual statements still attributed the entire measured sqlite time to conversion even though loading is not timed separately. This pass removed only those residual overclaims:

- `projects/11-data-engineering/README.md:40-43`: old "the load is timed, honestly, as the conversion tax" → new "loading is included in each timed cell but not measured separately".
- `projects/11-data-engineering/README.md:133-136`: old "linear in the data with a large conversion constant" → new from-files cells include loading, which is not timed separately; the committed 10M-row comparison is unchanged.
- `projects/11-data-engineering/README.md:152-153`: old figure description "including sqlite's conversion tax" → new "including sqlite's load-plus-query cells".
- `projects/11-data-engineering/README.md:201-204`: old "conversion tax is quantified, not assumed" → new "from-files load-plus-query workflow is measured end to end".
- `projects/11-data-engineering/DESIGN.md:108-113`: old "documented conversion tax" → new loading is inside the timed cell but not measured separately.
- `projects/11-data-engineering/story.yaml:310-313`: old "per-task conversion cost of seconds" → new from-files load-plus-query cells take seconds, with loading not timed separately.
- `docs/projects/11-data-engineering.md:35-37`: old "that conversion is the honest cost" → new loading is included but not timed separately; the measurement covers the full load-plus-query workflow.
- `apps/showcase-web/src/diagrams/engineBenchmark.ts:51`: old "40.55 s total — the load-into-memory conversion tax, timed honestly" → new "40.55 s total — from-files load-plus-query cells; loading is not timed separately".

No numeric result changed. The already-correct surfaces remain aligned: `story.yaml:200-201`, `README.md:164-167`, `docs/projects/11-data-engineering.md:97-99`, `docs/projects/index.md:23`, and `cardCopy.ts:67`.

### 5. Hero/README facts, Limits/Reproduce, and PDS-H placement — skipped (closed in wave)

- `apps/showcase-web/src/diagrams/engineBenchmark.ts:21,24` says pandas **2.3.3** and committed CSV median **1.1648 s**; edges `:92-93` order tasks → compared+timed → post-run parity.
- `projects/11-data-engineering/README.md:201-204` names the Polars/DuckDB `strings_groupby` tie (25.1× vs 25.0×) and their 4.1×–43.5× range ahead of pandas; the false "same four engines tie" wording is absent.
- `projects/11-data-engineering/README.md:162-176` and `docs/projects/11-data-engineering.md:90-117` contain Limits and Reproduce sections.
- Opened-source Polars PDS-H placement and its non-comparability caveat are present at `projects/11-data-engineering/story.yaml:327-331`, `README.md:171-174`, and docs `:102-105`.

## Gates and exit codes

| Command | Exit | Result |
|---|---:|---|
| `cd projects/06-routing-optimization && uv run pytest -q -o addopts=""` | 0 | **176 passed** in 2.96 s |
| `cd projects/06-routing-optimization && uv run ruff check src tests` | 0 | All checks passed |
| `cd projects/06-routing-optimization && uv run ruff format --check src tests` | 0 | 23 files already formatted |
| `cd projects/06-routing-optimization && uv run mypy src` | 0 | No issues in 13 source files |
| `cd projects/11-data-engineering && uv run pytest -q -o addopts=""` | 0 | **49 passed**, one pytest-config warning, in 122.88 s |
| `cd projects/11-data-engineering && uv run ruff check src tests` | 0 | All checks passed |
| `cd projects/11-data-engineering && uv run ruff format --check src tests` | 0 | 22 files already formatted |
| `cd projects/11-data-engineering && uv run mypy src` | 0 | No issues in 14 source files |
| `cd apps/showcase-web && npx vitest run src/__tests__/ProjectsIndex.test.tsx src/__tests__/diagramSpecs.test.ts` | 0 | 2 files, **223 tests passed**; one non-fatal React `act(...)` warning |
| `uv run python scripts/check_diagram_fences.py` | 0 | 71 fences, 77 registered specs, 0 unresolved |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings |
| Scoped `git diff --check` on the five edited content files | 0 | No whitespace errors |
| `git diff --exit-code -- ':(glob)**/dvc.lock' ':(glob)**/sealed_access.json' ':(glob)**/test_episodes.json' projects/06-routing-optimization/reports/metrics.json projects/11-data-engineering/reports/metrics.json` | 0 | Protected files byte-identical to HEAD |

## Files changed by E in this keep-closing pass

- `apps/showcase-web/src/diagrams/engineBenchmark.ts`
- `docs/projects/11-data-engineering.md`
- `projects/11-data-engineering/DESIGN.md`
- `projects/11-data-engineering/README.md`
- `projects/11-data-engineering/story.yaml`
- `collaboration/reviews/20261128-re-review-remaining-fixes/E-keep-result.md`

No changes were made to `docs/index.md`, `docs/projects/index.md`, `cardCopy.ts`, root `README.md`, `docs/llms.txt`, generated reports/figures, metrics, `_meta`, any `dvc.lock`, sealed/test-episode artifacts, or 08's `bench_run_repeat.json`.

## Follow-up / invariants

- Sole open handoff: root `README.md:60` `parity gate` → `post-run parity check`, owned by group A.
- No `OPEN_QUESTIONS.md` was needed: no step required a new run, metric/sealed/RL change, lock change, paid/hosted call, benchmark, or other prohibited action. The remaining root copy edit is an ownership handoff, not a request for an exception.
- No git mutations, `dvc repro`, seal reads, central generators, grades-report edits, or 06 small-case run.
