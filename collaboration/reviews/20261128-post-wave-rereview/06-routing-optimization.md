# Post-wave re-review: 06 routing optimization (2026-11-29, read-only)

Project: 06-routing-optimization, VRPTW on the 56 Solomon 100-customer instances
Prior grade (record): 8.8 (re-review-fixed, 2026-11-28)
Sub-scores: C 9.0 · L 8.9 · R 8.9 · Q 9.1 · S 8.1 · T 9.0 · V 8.7
Axes: Contents 8.95 · Results 8.50 · Technologies 9.05 · Visualizations 8.7
Overall: **8.8**. (8.95 + 8.50 + 9.05 + 8.70) / 4 = 35.20 / 4 = 8.80
Verdict vs prior: same. The wave fixed `llms.txt`, the diagram node, the frontier sentence, the fleet-limit disclosure and the docs table. It also added a "no strong external baseline" limit. The landing card and the SOTA placement are still open.

## Why each sub-score is below 9.0

- **L 8.9.** Some stale or wrong copy is left. The landing card still says "certifies small cases only". The glossary calls best-known "the shortest published plans", but they are fleet-first references. The plain-terms line says "roughly 4 extra trucks" against 3.73 measured. The phrase "statuses are not committed" is repeated in about 9 places. The training section is 558/550 words.
- **R 8.9.** Every headline number recomputes exactly (see below). Two problems remain. The small-case optimality results (191.8 in 2.9 s, the 5-customer case in 0.1 s, and the 1.4 s feasibility proof on C101) are in no committed artifact, yet they are quoted with numbers. The 4.23% gap compares a distance-only search against fleet-first references, and no distance-objective reference is used. So the "negative gaps" partly reflect the change of objective, not better search.
- **S 8.1.** The new limit line (docs `:99-100`) admits there is no external solver. It does not place the result against the literature. Proven distance-only optima exist for all 56 instances (Pecin et al. 2017). HGS/PyVRP is the practical state of the art. The copy says "Best-known references are not proven optima", which is true of the SINTEF table but leaves out that proven optima exist under ALNS's own objective.
- **V 8.7.** Unchanged since the last review. The figures support the claims and the captions match `metrics.json`. The family_gap chart largely repeats the per-family table. No figure shows the vehicle–distance trade per instance, which is the key caveat. The README's figure count is inconsistent: "eight" in story `:420` and README `:255`, "seven" in DESIGN `:157`.

(C 9.0, Q 9.1 and T 9.0 are at or above 9.0.)

## Remaining gaps to 9.0 (ranked)

1. **SOTA placement is missing.** `docs/projects/06-routing-optimization.md:97-100`, `story.yaml:316-317`, `README.md:262-269`. Add two sentences with sources. First, all 56 Solomon 100-customer instances have proven optima under the distance-only objective (Pecin, Contardo, Desaulniers and Uchoa, INFORMS JoC 29(3), 2017). Second, the SINTEF references used here are fleet-first and not comparable to those optima, and HGS/PyVRP-class solvers are the practical baseline and were not run. Fix type: copy-only. A PyVRP run is optional (new run, owner funds) and is needed only for 9.5.
2. **Wrong glossary definition.** `story.yaml:411`. Replace "the shortest published plans" with "published plans ranked fewest vehicles first, then distance (SINTEF convention); not the shortest possible distance". Fix type: copy-only.
3. **Stale landing card.** `apps/showcase-web/src/lib/cardCopy.ts:57`. Replace "an exact solver certifies small cases only" with "small cases were solved to optimality in local runs (not committed)". Check `apps/showcase-web/src/__tests__/ProjectsIndex.test.tsx:578` (it asserts only the first clause, so it should still pass). Fix type: copy-only.
4. **Uncommitted small-case numbers.** `docs/projects/06-routing-optimization.md:89-91`, `story.yaml:172-174, :373`, `README.md:177-184`. Either drop the numbers (191.8, 2.9 s, 0.1 s, 1.4 s) and keep a single "not committed" sentence, or commit a small `reports/small_case_cp_sat.json` with status, objective and runtime. The second option is a new run, local, about 5 s. Fix type: copy-only, or a cheap new run.
5. **Truck-count inconsistency and repetition.** `story.yaml:21`: change "roughly 4 extra trucks" to "about 3.7 extra trucks". Cut "solved to optimality in local runs; statuses are not committed" to one occurrence per surface, keeping the docs Limits line and the story results-limits bullet. Also shorten the hero (`docs/projects/06-routing-optimization.md:12`, `story.yaml:3`) to "small cases solved optimally in local runs only". Trim the training section to 550 words or fewer. Fix type: copy-only.
6. **README internal drift.** `README.md:40`: "five deterministic solvers" is followed by six. Change to "six". `README.md:113-115`: the sentence "ALNS here ran on a quieter machine than the committed run" contradicts the committed runtimes. Delete it, or say which run it means. `DESIGN.md:157`: "all seven solvers" should be eight. Fix type: copy-only.

Fixing 1–3 and 5 (all copy-only) should lift L to about 9.1 and S to about 8.6. Results would then be about 8.75, still under 9.0, and the overall would be about 8.9. Reaching 9.0 overall also needs item 4 (commit the small-case statuses) or a funded PyVRP run that lifts S to 9.0 or higher.

## Verified claims (recomputed from `reports/metrics.json`)

All of these match.

- **ALNS gap.** Mean gap 4.2322% from the per-instance gap_pct values. Recomputing it from distance / best_known gives 4.2322%.
- **Bootstrap CI.** [3.2232, 5.2815]. My own 2,000-resample bootstrap with `numpy.default_rng(42)` reproduced it exactly.
- **Vehicles.** Mean vehicle delta +3.732.
- **Worst instance.** C203, at 19.484%.
- **Distance wins.** ALNS 52 and alns_fleet 4. Under the fleet-first ranking: ALNS 38, alns_fleet 5, NN 10, randomized 3.
- **Negative gaps.** Five real ones (R202, R207, R211, RC105, RC202 at −3.85%), each with 3 to 10 extra vehicles. Three −0.00% ties (C108, C109, C207).
- **Ladder means.** 316.95 / 71.64 / 18.31 / 13.75 / 13.63 / 4.23 / 4.30 / 4.23%.
- **Vehicle deltas.** +11.09 / +6.75 / +5.79 / +5.79 / +5.79 / +3.73 / +3.66.
- **Runtimes.** CP-SAT hinted 12.0 s, unhinted 13.09 s, ALNS 1.15 s.
- **Unhinted CP-SAT.** UNKNOWN on 56 of 56.
- **Family means.** C1 4.48, C2 6.50, R1 4.10, R2 3.03, RC1 4.75, RC2 3.00.
- **Frontier.** ALNS median 6.58% at the start and 0.0006% at 10 s. ALNS mean 0.887% at 10 s. CP-SAT median 17.60%.

## Unverified or contradicted claims

- Small-case optimality runs and the 1.4 s feasibility proof (`README.md:177-184`, `docs/projects/06-routing-optimization.md:89-91`). These are in no committed artifact.
- `story.yaml:411`: "the shortest published plans" is contradicted by SINTEF's own statement that its table is fleet-first.
- `apps/showcase-web/src/lib/cardCopy.ts:57`: "certifies small cases" contradicts the corrected story.

## SOTA check (2026-11-29)

- **Exact optima.** Pecin et al., "New Enhancements for the Exact Solution of the VRPTW", INFORMS JoC 2017. Its branch-price-and-cut solves all 56 Solomon 100-customer instances to optimality under the total-distance objective (https://econpapers.repec.org/RePEc:inm:orijoc:v:29:y:2017:i:3:p:489-502). Gap: proven optima exist under ALNS's objective, but the article only says best-knowns "are not proven optima". No per-instance values were retrieved, so none are quoted.
- **Reference table.** The SINTEF TOP 100-customer table is fleet-first (vehicles, then distance). It notes that exact methods use a distance-only objective with low precision, so the two kinds of result are not directly comparable (https://www.sintef.no/projectweb/top/vrptw/100-customers/). This explains the negative gaps better than the current "rounding/convention" wording does.
- **Practical baseline.** PyVRP (HGS, winner of the DIMACS 2021 VRPTW challenge) reports a 0.27% mean gap on the 1000-customer Gehring–Homberger instances (arXiv 2403.13795, https://arxiv.org/abs/2403.13795). No Solomon-specific PyVRP numbers were retrieved. The article does not quantify its distance from this class of solver.

## Tests and gates run

- `uv run python scripts/lint_story_language.py`: exit 0. 0 errors, 1 warning for 06 (training 558/550 words).
- `uv run pytest projects/06-routing-optimization -p no:cacheprovider --no-cov`: 176 passed, exit 0.

## Stop conditions hit

- I could not fetch the DIKU optimal-solution table (connection refused), so no per-instance distance-only optima are quoted.
- No dvc repro, seal_read, hosted or paid calls, benchmarks, web-app tests or git mutations were run.
- No project files were edited. This report is the only file written.
