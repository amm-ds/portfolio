# Re-review of the fixed copy: 06 routing optimization, VRPTW Solomon 56 (2026-11-28, read-only)

Prior record: 9.0. Prior re-review: 8.8. Re-review overall: **8.8** (same). Sub-scores C 9.0 · L 8.9 · R 8.8 · Q 9.1 · S 8.0 · T 9.0 · V 8.7. Axes: Contents 8.95, Results 8.40, Technologies 9.05, Visualizations 8.7. Arithmetic: 35.10 / 4 = 8.775.

## Fix verification
1. `docs/index.md:25-26`: "mean gap 4.23% to best-known across 56 instances (worst 19.48%)": landed.
2. `docs/projects/index.md:18` pinned cell: landed (with +3.73 vehicles).
3. Frontier sentence: "with more trucks" removed; 10 s mean 0.89% added; "vehicles are not tracked in this frontier" stated (`story.yaml:273-275`, `docs/projects/06-routing-optimization.md:71-73`): landed.
4. "within 4.2%" → "mean 4.2% above best-known": landed in `story.yaml:3, :21, :390`, docs blockquote, `README.md:55`, `docs/projects/index.md:18`, `storyShort.ts:16`.
5. Outside the list, also landed: "certifies small cases" → "solved to optimality in local runs; statuses are not committed"; 25-vehicle limit disclosed as not enforced; Clarke-Wright row gained +5.79.

## Remaining defects
1. `docs/llms.txt:25` still says "within 4.23% of best-known" (the exact wording the fix targeted). Copy fix.
2. `apps/showcase-web/src/lib/cardCopy.ts:57` landing card: "within 4.2% of best-known distance … an exact solver certifies small cases only." The test at `apps/showcase-web/src/__tests__/ProjectsIndex.test.tsx:578` asserts the old wording; both change together. Copy fix plus test update.
3. `apps/showcase-web/src/diagrams/auto/06-routing-optimization-4.ts:31` node label "exact solver: · certifies small cases" contradicts the new copy. No mermaid source found; the generated file is stale relative to the story. Fix the source or spec and regenerate.
4. No SOTA or strong-baseline placement (no PyVRP, HGS, GLS, or OR-Tools routing). Largest gap to 9.5. Copy disclosure is cheap; a PyVRP run is a new run.
5. `story.yaml:21` "roughly 4 extra trucks" vs ~3.7 elsewhere (measured 3.73). Minor copy inconsistency.
6. "solved to optimality in local runs; statuses are not committed" repeats about 8 times (`story.yaml:3, :172, :241, :246, :259, :316, :327, :373`). Training section 558 words vs 550 budget. Copy fix.

## Verified (from `reports/metrics.json` and `reports/frontier.json`)
ALNS mean gap 4.2322%, worst C203 19.4841%, bootstrap CI [3.2232, 5.2815] (2,000 resamples, seed 42). Mean vehicle delta +3.732. Wins 52 of 56 by distance. Five real negative gaps (R202, R207, R211, RC105, RC202), each with 3–10 extra vehicles, plus three −0.00% ties. Fleet counts: randomized 27 on C101; Clarke-Wright 31 on R101. Frontier: ALNS median 6.58% → 0.0006% at 10 s; mean 0.8866% at 10 s; CP-SAT median 17.60%. Ladder means 316.95 / 71.64 / 18.31 / 13.63 / 4.23 / 4.30%. Runtimes CP-SAT 12.0 s vs ALNS 1.15 s. Unhinted CP-SAT UNKNOWN on all instances.

## Unverified
The small-case optimality results (C101 25-customer prefix 191.8 in 2.9 s; a 5-customer case in 0.1 s) are in no committed artifact. The copy now says so.

## SOTA check (2026-11-28)
PyVRP/HGS reports state-of-the-art VRPTW results (arXiv 2403.13795; INFORMS JoC 10.1287/ijoc.2023.0055). Modern metaheuristics essentially match published best-knowns on Solomon and are vehicle-first; the article does not say so. No Solomon-specific HGS numbers were retrieved, so none are quoted.

## Gates run by reviewer
`lint_story_language.py`: exit 0, one soft warning (training section 558/550). `pytest` in project 06: 176 passed.

## Not run
No `dvc repro`, `seal_read`, hosted calls, benchmarks, or web app tests. No files edited; nothing committed.
