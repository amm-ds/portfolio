# Committed-tree re-review: 06 routing optimization

Date: 2026-12-01 (read-only, HEAD 2c23aa20 plus uncommitted 2026-12-01 cover-issues edits)
Project: `projects/06-routing-optimization`, `docs/projects/06-routing-optimization.md`
Prior grade: 8.9 (committed-tree re-review, 2026-11-30)

Changed since prior: `docs/projects/06-routing-optimization.md`, `projects/06-routing-optimization/README.md`,
`projects/06-routing-optimization/story.yaml`, plus the 06 entries in
`apps/showcase-web/src/lib/storyShort.ts` and `cardCopy.ts`. The change is copy only: no new runs and no new figures.

| Axis | Sub-scores | Score | Reason |
|---|---|---|---|
| Contents | C 9.1 · L 9.2 | **9.15** | The small-case optimality claim is gone from the hero, card, short version, plain-terms line, results table and README intro. The fleet cap is now in the docs gates, and the frontier-vs-headline sentence is on the docs page. It still survives in three low-traffic places (see gap 1). |
| Results | R 9.1 · S 8.8 | **8.95** | Headline numbers are unchanged and still match `solutions.json`. No result is claimed without a committed artifact any more. Single-seed ALNS is now disclosed in docs, README and story, but the variance itself is still not measured. |
| Technologies | Q 9.1 · T 9.0 | **9.05** | Unchanged: 176 offline tests pass, plus DVC stages, the pydantic `RoutePlan` hard gate and the OR-Tools CP-SAT arms. |
| Visualizations | V 8.8 | **8.8** | No figure change. There is still no per-instance view of the vehicle-vs-distance trade, `gap_pct`/`solver_profile` still overlap, and the Guarantees diagram node still carries the retracted small-case line. |

**Overall: 9.0** — (9.15 + 8.95 + 9.05 + 8.80) / 4 = 8.9875 → 9.0 (not a midpoint, so it rounds normally).
Verdict vs prior: up 0.1. This is a thin 9.0. Overall would drop below 9.0 if L slipped by about 0.1 or V by 0.2.

Prior gaps:
- Gap 1 (small-case optimality): **mostly closed.** It is removed from every evidence surface named in the prior review except `DESIGN.md:53`. A non-committed sentence remains in Limits (`docs:105-106`, `README:269-270`, `story.yaml:321-322`). Residuals are listed below.
- Gap 2 (single seed): **closed on the copy path.** See `docs:91-92`, `README:273-275` and `story.yaml:290-291`. The 5-seed run is not done, so S is capped near 8.8.
- Gap 3 (frontier vs headline): **closed on the docs page** (`docs:71-75`). The story frontier bullet (`story.yaml:270-272`) does not have the matching sentence.
- Gap 4 (per-instance vehicle/distance figure): **open.**
- Gap 5 (fleet cap in docs gates): **closed** (`docs:25-28`; counts 12/5/2 match the prior verification).

## Gaps to a robust 9.0+ (ranked)

1. **Residual small-case wording contradicts the new Limits line.** The Limits line says "no small-case
   optimality proof is claimed". Three places still assert or imply local optimality results:
   - The Guarantees diagram node label "exact solver: · small cases solved locally; statuses not
     committed". It is hard-coded in `apps/showcase-web/scripts/mermaid-to-flow.mjs:66-70`
     (`SPEC_OVERRIDES`) and emitted to `apps/showcase-web/src/diagrams/auto/06-routing-optimization-4.ts:31`.
   - `story.yaml:331-332`: "treat small-case optimality runs as local evidence".
   - `DESIGN.md:53`: "Small <=25-customer subproblems were solved to optimality in local runs".
     The changelog line `DESIGN.md:155` is historical and acceptable.

   Fix: replace the diagram override with something like "exact solver: · hinted cross-check, UNKNOWN
   on 56/56", drop the clause from story `:332`, and reword DESIGN `:53` to match Limits. This is copy
   and generator config only. L goes to about 9.3 and V to about 8.9.
2. **No figure shows the per-instance vehicle/distance trade.** This is unchanged from the prior review. The
   negative gaps (R202, R207, R211, RC105, RC202, which use +3 to +10 vehicles) are described only in prose. A gap% vs
   vehicle-delta scatter by family, drawn from committed `metrics.json:instances`, would replace the
   redundant `gap_pct`/`solver_profile` pairing. Figure only, no new run. V goes to about 9.1.
3. **Story frontier bullet lacks the headline caveat.** `story.yaml:270-274` says vehicles are untracked
   but not that the 10 s distance-only gap is not a better headline than the 120-iteration budget.
   Mirror `docs:71-75`. Copy only.
4. **ALNS seed variance is disclosed but not measured.** This is the optional owner-approved 5-seed local
   re-run of about 5 min, reporting the spread of the mean gap. It lifts S from about 8.8 to about 9.1. It is not required for 9.0.

## Verified claims

- The diff against HEAD for 06 is copy only. `reports/metrics.json`, `solutions.json` and the figures are untouched, so the
  2026-11-30 recomputation still holds: ALNS 4.2322% / +3.732 vehicles / 1.150 s, bootstrap CI
  [3.2232, 5.2815], ranking 52/4 by distance and 38/5/13 fleet-first, negative gaps, and the frontier at
  median 0.0006% and mean 0.887% at 10 s.
- New docs gate sentence: 12 randomized, 5 NN and 2 CW/2-opt plans exceed `max_vehicles=25`. ALNS,
  `alns_fleet` and `ortools_cp` never exceed it. This is consistent with the prior verification.
- New README bullet: hinted CP-SAT is UNKNOWN on 56/56 and unhinted finds no feasible plan. This matches `metrics.json`.
- Hero, `storyShort.ts` and `cardCopy.ts` agree, and none carries the small-case claim.

## Gate/tests run

| Command | Exit |
|---|---|
| `uv run python scripts/lint_story_language.py` (14 stories, 0 errors, 0 warnings) | 0 |
| `uv run pytest projects/06-routing-optimization -p no:cacheprovider -o addopts="" -q` (176 passed) | 0 |
| `git diff` / `grep` over the 06 surfaces and the showcase diagram generator | 0 |

No dvc repro, seal_read, hosted/paid calls, benchmarks or git mutations. This file is the only write.
