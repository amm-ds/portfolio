# Committed-tree re-review: 06 routing optimization

Date: 2026-11-30 (read-only, HEAD 2c23aa20)
Project: `projects/06-routing-optimization`, `docs/projects/06-routing-optimization.md`
Prior grade: 8.8 (post-wave re-review, 2026-11-29)

| Axis | Sub-scores | Score | Reason |
|---|---|---|---|
| Contents | C 9.1 · L 9.0 | **9.05** | Clear ladder story with fleet-first caveat, SOTA placement and fixed glossary/card; the uncommitted small-case optimality claim is still repeated on ~12 surfaces. |
| Results | R 8.9 · S 8.6 | **8.75** | Every headline number recomputes exactly from `solutions.json` + best-known CSVs; small-case optimality has no artifact, and a stochastic ALNS is reported on one seed only. |
| Technologies | Q 9.1 · T 9.0 | **9.05** | 176 offline tests incl. property tests and committed-solution checks, DVC stages, pydantic hard gate, OR-Tools CP-SAT arms; fits the problem well. |
| Visualizations | V 8.8 | **8.8** | Figures and captions match `metrics.json` and the count is now consistent; still no per-instance vehicle-vs-distance view of the key trade-off, and `gap_pct`/`solver_profile` overlap. |

**Overall: 8.9** — (9.05 + 8.75 + 9.05 + 8.80) / 4 = 8.9125 → 8.9.
Verdict vs prior: up 0.1. Prior gaps 1 (SOTA placement), 2 (glossary), 3 (landing card),
5 (truck count, hero, training length) and 6 (README "six" solvers, DESIGN "eight") are fixed.
Gap 4 (uncommitted small-case results) is half-fixed: the numbers were dropped, the claim stays.

## Gaps to 9.0 (ranked)

1. **Small-case optimality is still claimed without a committed artifact.** The numbers are gone,
   but the claim "small cases were solved to optimality" remains as evidence in the hero and many
   other places: `docs/projects/06-routing-optimization.md:10`, `:86-87`, `:103-104`;
   `projects/06-routing-optimization/README.md:24-25`, `:176-178`, `:270-271`;
   `projects/06-routing-optimization/story.yaml:3`, `:172`, `:239`, `:244`, `:320`, `:331`, `:377`;
   `projects/06-routing-optimization/DESIGN.md:53`; `apps/showcase-web/src/lib/cardCopy.ts:57`.
   Either commit `reports/small_case_cp_sat.json` (status, objective, runtime; local, about 5 s,
   owner-approved new run) or drop the claim from the hero/card/plain-terms lines and keep one
   "not committed" sentence in Limits. This alone moves R to about 9.1 and L to about 9.2.
2. **Single-seed result for a stochastic metaheuristic.** `story.yaml:289-290` ("Seed 42 makes
   runs exactly repeatable") and `README.md:93-94` give a bootstrap CI over instances only;
   there is no seed-to-seed variance for ALNS (`metrics.json` has no multi-seed block). Either
   add a 5-seed ALNS re-run (about 5 min, local, new run) reporting the spread of the mean gap,
   or add one Limits sentence stating that ALNS variance across seeds is unmeasured and the CI
   covers instance spread only. Copy-only path lifts S to about 8.8; the run lifts it to about 9.1.
3. **Headline budget vs frontier tension is not explained.** `metrics.json:frontier` shows ALNS
   at 10 s reaching median 0.0006% and mean 0.89%, against the 4.23% headline at ~1.1 s
   (`docs/projects/06-routing-optimization.md:66-71`). Vehicles are not tracked in the frontier,
   so the 10 s plans may buy distance with extra trucks. Add one sentence saying the headline is
   the 120-iteration budget, and that the 10 s frontier gap is distance-only (vehicles untracked),
   so it is not a better headline. Copy-only.
4. **No figure shows the per-instance vehicle/distance trade.** The key caveat (negative gaps on
   R202, R207, R211, RC105, RC202 with +3 to +10 vehicles) is only in prose
   (`docs/projects/06-routing-optimization.md:52-55`). A scatter of gap% vs vehicle delta per
   instance, colored by family, from committed `metrics.json:instances` would replace the
   redundant `gap_pct`/`solver_profile` pairing. Figure-only, no new run. V to about 9.1.
5. **Docs acceptance gates omit the fleet limit.** `docs/projects/06-routing-optimization.md:25-26`
   lists the rejection rules but not that the 25-vehicle cap is not enforced; 12 randomized,
   5 nearest-neighbor and 2 Clarke-Wright/2-opt plans exceed `max_vehicles=25`. README `:222`
   and story `:142`, `:297` disclose it; the docs page does not. Copy-only.

Fixing 1 (copy path) + 2 (copy path) + 3 + 5 gives about R 9.0, S 8.8, L 9.2 → overall about 9.0.
Adding item 4 makes 9.0 robust.

## Verified claims

Recomputed independently from `reports/solutions.json` and
`docs/data-registry/best_known/solomon100.csv` + `best_known_supplement.csv` (56/56 references):

- ALNS mean gap 4.2322%, vehicle delta +3.732, mean runtime 1.150 s (docs "~1.1 s", README 1.15 s).
- Ladder mean gaps: randomized 316.95, NN 71.64, CW 18.31, 2-opt 13.75, 2-opt tuned 13.63,
  ALNS 4.23, alns_fleet 4.30, ortools_cp 4.23. Vehicle deltas +11.09 / +6.75 / +5.79 ×3 /
  +3.73 / +3.66 / +3.73. Hinted CP-SAT runtime 12.00 s. Δ vs NN column (+245.31, −53.33, −58.01,
  −67.41, −67.34) checks.
- Bootstrap 95% CI [3.2232, 5.2815]: reproduced exactly with `numpy.default_rng(42)`, 2,000 resamples.
- Ranking: by distance ALNS 52 / alns_fleet 4; fleet-first ALNS 38 / alns_fleet 5 / NN 10 /
  randomized 3 (= "naive 13").
- Negative gaps: R202 −1.03 (+10 veh), R207 −3.51 (+5), R211 −3.43 (+6), RC105 −2.78 (+3),
  RC202 −3.85 (+9); C108, C109, C207 are −0.00 ties. Worst C203 19.48%.
- Family means C1 4.48, C2 6.50, R1 4.10, R2 3.03, RC1 4.75, RC2 3.00; family vehicle deltas
  +1.00 to +6.75 (caption matches).
- C101: ALNS 11 routes / 860.21 / 3.77% vs best-known 828.94; tuned 2-opt 15 routes / 1046.53.
- Unhinted CP-SAT: status UNKNOWN on 56/56, mean runtime 13.1 s; its interval is explicitly
  null with a reason in `metrics.json:intervals`.
- Frontier: ALNS median 6.58% at 0.25 s → 0.0006% at 10 s, mean 0.887% at 10 s; CP-SAT median 17.60%.
- Tuning: ALNS best segment 100, reaction 0.5, uniform init, 12 trials on a 6-instance subset;
  2-opt HPO 24 trials.
- ALNS, alns_fleet and ortools_cp never exceed the 25-vehicle cap; baseline violations are disclosed
  in README and story.
- SOTA placement (Pecin et al. 2017 distance-only optima; SINTEF fleet-first; HGS/PyVRP not run)
  now present in docs `:93-102`, README `:259-268`, story `:312-319`. PyVRP absence not counted (owner exclusion).

Not verifiable: small-case optimality results (no artifact); per-route feasibility cannot be
re-derived because `solutions.json` stores totals, not route sequences (covered by
`tests/test_committed_solutions.py` and the `RoutePlan` gate at solve time).

## Gate/tests run

| Command | Exit |
|---|---|
| `uv run python scripts/lint_story_language.py` (14 stories, 0 errors, 0 warnings) | 0 |
| `uv run pytest projects/06-routing-optimization -p no:cacheprovider --no-cov -q` (176 passed) | 0 |
| Read-only Python recomputation of gaps, deltas, ranking, bootstrap from committed JSON/CSV | 0 |

No dvc repro, seal_read, hosted/paid calls, benchmarks or git mutations. This file is the only write.
