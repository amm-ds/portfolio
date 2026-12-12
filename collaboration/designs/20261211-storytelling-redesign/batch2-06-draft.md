# Batch 2 · 06 (`06-routing-optimization`): Draft v1

Date: 2026-12-12
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§3, §4 Batch 2 → 06, §6 F-06a), the `01-rag-agent` and `02-demand-forecasting` exemplars, and the committed artifacts under `projects/06-routing-optimization/` (`reports/metrics.json`, `reports/multiseed_alns.json`, `reports/frontier.json`, `reports/dq.md`, `reports/results.md`, `reports/figures/*.json`, `params.yaml`, `data/raw/C101.txt`).

## How to read and mark up this draft

- **§A** lists the fact flags and judgment calls. A1 (two stale facts in the hand-built background diagram) and A2 (F-06a) matter most.
- **§B** is the complete replacement for `projects/06-routing-optimization/story.yaml`. `roadmap` is copied byte for byte. Port this block as-is.
- **§C** is the complete replacement for `docs/projects/06-routing-optimization.md`.
- **§D** gives the exact `short_version` for the two containment edits.
- **§E** has the rubric self-check, the scratch lint result and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser, which counts backticked words. "Prose only" leaves out table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) it carries |
|---|---:|---:|---|---|
| `background` | 217 / 220 cap | 217 | Surprise: shorter than the published plan on five days, and worse on every one | R211 (8 trucks vs 2), unnamed in prose |
| `objectives` | 435 | 337 | The naive approach (report distance alone) | The validator; the fleet-first convention; the unenforced 25-truck cap |
| `data` | 354 | 314 | What the data is | C101 (10 published trucks) vs R211 (2); C101 due times 67 to 1,236; the 42 missing references |
| `eda` | 244 | 244 | A finding that changed the plan (the C101 map) | Windows 37–89 in a 1,236 day; customers 43 and 47, three units apart, windows closing at 80 and opening at 1,054; greedy needs 20 trucks vs 10 |
| `training` | 693 | 693 | A failure (the valid but useless random floor) | The ladder as "what each step fixed"; restarts never paid (k = 1); 2-opt saturating after 15 moves on C101; ALNS on C101 (15 → 11 trucks, −18% distance); the fleet-first twin (4.30%, 10.9 trucks) |
| `evaluation` | 354 | 354 | A question ("How could these numbers mislead?") | The two comparisons (F-06a); hinted vs unhinted CP-SAT; five seeds |
| `results` | 669 | 543 | Direct answer ("ALNS gets close on distance and pays for it in trucks.") | R211 (shorter with 8 trucks vs 2; greedy's 4 trucks outrank it); C203 worst day (19.48%); frontier (CP-SAT near 17.6%) |
| `conclusions` | 1,900 (636 visible, rest collapsed) | 1,480 | A lesson led by its story (the five "wins" that are losses) | The truck column; the fleet-first twin; the unhinted control; the negative tuning results |
| **Main thread (7 sections)** | **2,966** | **2,702** | | |

- Bold first lines: **0 of 8** (cap 3; the old article had 7).
- `(#sec-…)` links: **0** (the old article had 7).
- Cards: `background`, `data`, `results`, `conclusions`, each with **0** digits.
- Code spans in main-section prose: **0**. Run codes in main prose: none; solvers have plain names ("greedy nearest neighbour", "savings", "the polish", "the fleet-first twin").
- Figure and diagram tours: **0** (the old article had them in `objectives`, `data`, `eda`, `training`, `evaluation`, `results` and `conclusions`). "Our fast route finder" and every "we"/"our" are gone.
- Old main thread: 2,135 words. New: 2,966, 39% more and about 23% under 01's 3,845. The extra length is the failure → fix → evidence beats the plan asked for. Prose only, it reads in about 11 minutes.

## A. Fact flags and judgment calls

**A1. Two stale or over-broad facts in the hand-built background diagram (F-06b, recommend fixing before the Batch 2 deploy).** `06-solver-ladder` is pinned to `background`, so it cannot be dropped.
- `apps/showcase-web/src/diagrams/solverLadder.ts:51` says two_opt_tuned is "−0.45 points over untuned". That figure comes from the Wave 3 run on a 10-instance subset (`DESIGN.md:124-125`, `two_opt_tuned` at 19.08%). The committed 56-instance values are 13.7535% → 13.6272%, a gain of **0.13 points** (the `roadmap` already says 0.13), or −0.11% in mean per-instance distance. Suggested label: "Seeded knob search: gap 13.63%, −0.13 points over untuned."
- `solverLadder.ts:88` says "From scratch the exact model produces nothing at 100-customer scale." The evidence covers a 10 s budget only. Suggested label: "From scratch, at a 10 s budget, the exact model returns no plan on any of the 56."
- The project README repeats the stale "two_opt_tuned (−0.45 %)" in "Why the improvement happens" (`projects/06-routing-optimization/README.md:213`). Out of scope here; a one-line follow-up for Kimi.

**A2. F-06a: both comparisons are now labelled everywhere in the new copy, but the diagram still is not.**
- Story: `training` says "Against the other solvers in my ladder, not the published plans, ALNS has the shortest distance on 52 of 56 days". `evaluation` has a whole paragraph, "Two comparisons sound alike", that names both. The Exact numbers record table's rows are now "distance, within my ladder", "vehicles first, within my ladder" and "against the published reference".
- Docs: Key results has a paragraph with **Within my ladder** and **Against the published reference** in bold.
- Remaining gap: `solverLadder.ts:61` says "Wins distance on 52 of 56 instances". Suggested label: "Shortest distance on 52 of 56 among the ladder solvers." This can go in the same code commit as A1.

**A3. The opening sentence carries a count.** Rubric item 1 says "no number in the first sentence except scale". The plan's approved opening has "5 of 56". I kept it and spelled the count ("five of the 56 days"). The surprise does not work without the count. If you want the first sentence strictly number-free, use this instead: "My search finds shorter routes than the best published plans on several of the standard test days, and it is still worse on every one of them, because it uses more trucks." The count then moves to sentence two.

**A4. Fence decisions.**
- **Kept `06-solver-ladder`** (`background`, required). Its facts match `metrics.json` except the two labels in A1 and the F-06a label in A2.
- **Kept `auto-06-routing-optimization-2`** (`objectives`). Its labels (serve once, capacity, windows, fixed seed → validator → gap and vehicle delta → "fewer trucks first") are all accurate.
- **Kept `auto-06-routing-optimization-3`** (`data`). Its labels are accurate: 56 pinned instances, DQ gates on nulls and ranges, six families, the curated registry, and the 42-case local supplement. It is not redundant here, because the background diagram is the solver ladder, not the data path.
- **Kept `auto-06-routing-optimization-4`** (`evaluation`). Its labels are accurate: 8 solvers on 56 instances at seed 42, hinted cross-check UNKNOWN on 56/56, both criteria together.
- **Dropped `auto-06-routing-optimization-5`** (`conclusions`). It repeats the background ladder's endpoints (316.95% → 4.23%). Its "limits: … exact search not faster" label also states a general ordering that the article's own Limits disclaim ("Neither arm proves … a general runtime ordering"). The spec file stays registered, so `check_diagram_fences.py` is unaffected.

**A5. Corrections to claims the old copy made.**
- The old `results` opener said ALNS "always needs more trucks". It matches the published fleet on **4 days** (C108, C109, C207, C208; `vehicle_delta` 0). The new copy says "matches the published fleet on only four". "Always with more trucks" stays true for the five shorter-than-published days.
- The old copy called the frontier's CP-SAT "cold-start". In `frontier.json` it starts from the same Clarke-Wright plan as ALNS. Its mean gap there, 18.31%, equals `clarke_wright`'s mean gap, so it never improves on that plan within 10 s. The new copy says "CP-SAT, given the same savings plan". README and the frontier caption elsewhere still say "cold-start" (out of scope).
- The old training bullet said move budgets "saturate near twenty accepted moves". The committed trace is more specific: on C101 the polish stops after **15** accepted moves, and tuned and untuned finish on the same plan, 1046.53 (`convergence_C101.json`). The new copy uses that number.
- "Our fast route finder" (two cards) and "Our search" / "Our fast solver" (two more cards) are removed.

**A6. Values added from committed artifacts** (new to the story, not new measurements; all are listed in the ledger):
- **Shorter-than-published days** (`metrics.json` `instances`): R202 (−1.03%, 13 trucks vs 3), R207 (−3.51%, 7 vs 2), R211 (−3.43%, 8 vs 2), RC105 (−2.78%, 16 vs 13), RC202 (−3.85%, 12 vs 3), plus RC102 for `alns_fleet` (−1.78%, 15 vs 12). The old copy named only RC202.
- **Fleet comparisons:** ALNS ties the published fleet on C108, C109, C207 and C208. The fleet-first ranking split is `nearest_neighbor` 10 and `randomized` 3, all on type-2 days. On R211, nearest neighbour uses 4 trucks at +45.79%.
- **Worked examples:**
  - C203: 706.35 with 6 trucks against 591.17 with 3.
  - C101: nearest neighbour 20 trucks; Clarke-Wright 1127.48 with 15 trucks; ALNS trace 1046.53 → 993.45 → 927.39 → 860.21 at iterations 0/24/48/72 (`alns_convergence_C101.json`).
  - RC105: tuned 2-opt 1901.18 with 23 trucks.
  - C101 customers 43 and 47 (`data/raw/C101.txt`, committed): 3 units apart, windows 16–80 and 1054–1127.
  - C101 due-time range 67 to 1,236 (`reports/dq.md`).
- **Ladder and runs:**
  - Per-instance mean distance reductions: −68.3%, −3.7%, −0.11% and −7.9%. The first two match the README's −68% and −3.7%.
  - `two_opt` row in the Exact numbers headline table: Δ gap vs nn −57.89.
  - Mean distance 1062.02 / 1062.23 and mean vehicles 10.96 / 10.89 (`summary`).
  - Fleet-cap counts: 12 randomized, 5 nearest neighbour, 2 Clarke-Wright, 2 for each 2-opt arm. These are already on the docs page.
  - Per-seed mean fleet 10.84 to 11.07 (`multiseed_alns.json`).
  - Tuning grids from `params.yaml`; best mean distances 1156.92 and 1099.83 (`tuning`).
  - Frontier buckets (`frontier.json`).
  - Best-known fleet ranges by family (C1 10, C2 3, R2 2–4, RC2 3–4).

**A7. One hedged explanation is labelled as a hypothesis.** The README attributes C2's and C203's residual gaps to the fixed destroy size of 10 ("under-diversifies", "tight chains … resist"). No committed run tests it, because destroy size was fixed, not tuned. The story says "My reading is …, so this is untested". Both Limits sections list it as a hypothesis.

**A8. The docs page has 2 PNGs and 1 SVG, not 3 PNGs.** All three image lines (`route_map_C101.png`, `family_gap.png`, `route_map_C101_before_after.svg`) are kept byte-identical, each with a one-line lead-in. The `### What the figures show` heading is removed and its content becomes the lead-ins and the Key results text. No inbound `#anchor` links point at this page (checked in `docs/`, `README.md`, `apps/showcase-web/src`, `projects/`).

**A9. Out of scope, noticed in passing.** The project README says "our plain-distance, full-precision solutions" (`README.md:203`, voice). The `docs/projects/index.md` `Pinned:` tail for 06 is still accurate, so it needs no change.

## B. Full `story.yaml`

Complete replacement for `projects/06-routing-optimization/story.yaml` (ready to port).

````yaml
project_id: 06-routing-optimization
short_version: "My route planner trades trucks for distance. On 56 benchmark days with time windows, it lands 4.23% above the best published distance in about a second, with 3.73 more trucks on average. On 5 days it drives less than the published plan and still loses: fewer trucks rank first."
sections:
- id: background
  text_md: |
    My search finds a shorter route than the best published plan on five of the 56 days, and it is still worse on every one of them, because it uses more trucks. On one of those days it needs eight trucks where the published plan needs two. The benchmark ranks fleet size before distance, so the shorter plan loses.

    I built a ladder of route planners for the standard Solomon benchmark (VRPTW): one depot, 100 customers a day, each with a delivery time window, and trucks with a load limit. Code checks every plan's loads and windows before it is scored.

    ```diagram 06-solver-ladder
    ```

    The ladder shows where the distance went: sensible route building removes most of the random floor's waste, and the cross-route search at the top closes most of the rest.

    That top rung, adaptive large neighbourhood search (ALNS), averages **4.23%** more distance than the published plans (95% bootstrap interval 3.22 to 5.28) in about a second per day. It also averages 3.73 more trucks, and a version that ranks trucks first barely moves either number.

    **In plain terms:** This planner gets within a few percent of the best published distances in about a second, but pays for it in trucks. Where fleet size is the main cost, the published plans are still better.
  figures: []
- id: objectives
  text_md: |
    The easy way to report a route planner is total distance, and on this benchmark that rewards the wrong thing. Adding a truck can shorten the total drive, because more trucks can serve customers in tighter loops. A planner judged on distance alone can therefore win by spending fleet, which is the opposite of what a dispatcher with a fixed number of vans wants. So before running any solver, I fixed the rules every result had to meet.

    **Only valid plans count.** Every customer is served exactly once, no truck carries more than its load limit, and every arrival falls inside its window. A validator checks every plan from every solver before a score is written, so a route that breaks a window never appears as a result. The one benchmark rule it does not enforce is the cap on fleet size, and the training section shows where that matters.

    **Distance and trucks are always reported together.** The distance gap is how far a plan's total distance sits above the best published plan for that day. The truck delta is how many more trucks it uses. The published table ranks fewest trucks first and distance second, so a plan can sit below the published distance and still rank behind it.

    **Every run replays exactly.** One fixed seed drives every random choice and nothing else carries state between runs, so the same command returns the same plan. I later reran the main search with four more seeds to check that the first one was not lucky.

    **Speed is part of the result.** Every score sits beside its runtime. The full heuristic run, both tuning searches included, takes about two minutes, and adding the exact-solver check brings the stage to about fifteen.

    **Bad tuning results stay in.** Each tuning search reports what it tried and what lost, because a setting that did not help is evidence about where the remaining gap lives.

    ```diagram auto-06-routing-optimization-2
    ```

    Both scores leave the same validator, so no number in this article comes from an invalid plan.

    | Rule | Threshold | Result (ALNS unless noted) |
    |---|---|---|
    | Valid plans | Every plan from every solver, checked in code before scoring | All eight ladder solvers on all 56 days; the unhinted exact solver returns no plan |
    | Distance gap to best-known | Reported with a 95% interval over the 56 days | 4.23% [3.22%, 5.28%] |
    | Truck delta | Reported beside every gap | +3.73 mean (fleet-first twin +3.66) |
    | Repeatability | Seed 42, no hidden state | Seeds 42–46: 4.34% ± 0.31% |
    | Runtime | Measured on a shared machine | ~1.1 s per day; ~2 min for the full heuristic run with tuning |
  figures: []
- id: data
  text_md: |
    The test set is the Solomon benchmark: 56 delivery days of 100 customers each, the standard public test for routing with time windows. Each file fixes every customer's position, demand, window and service time, plus the truck load limit. The days come in six families that cross two properties. Customers are clustered, scattered at random, or a mix, which the family names mark as C, R and RC. The C1, R1 and RC1 days are short with tight windows, and the C2, R2 and RC2 days are long with wide ones, which lets a few trucks run long routes.

    Two days show the range. C101 is clustered with tight windows, and its best published plan uses ten trucks. R211 is scattered with wide windows, and its best published plan uses two.

    | Family | Days | Layout | Windows |
    |---|---:|---|---|
    | C1 | 9 | Clustered | Tight, short day |
    | C2 | 8 | Clustered | Wide, long day |
    | R1 | 12 | Random | Tight, short day |
    | R2 | 11 | Random | Wide, long day |
    | RC1 | 8 | Mixed | Tight, short day |
    | RC2 | 8 | Mixed | Wide, long day |

    The files come from the public [CVRPLIB snapshot](https://amm-ds.github.io/portfolio/data-registry/cvrplib-solomon/) on the SINTEF mirror, pinned by a checksum so the exact bytes are identifiable. Before any solver runs, automatic checks reject missing demand and out-of-range values. On C101, for example, every due time falls between 67 and 1,236, inside the allowed range.

    The references were the harder part. The curated best-known table I started from had no entry for 42 of the 56 days, so most days would have had nothing to score against. I added a project-local supplement copied from the SINTEF table and merged the two into one table of distance and truck count per day.

    ```diagram auto-06-routing-optimization-3
    ```

    The instance files and the references take separate paths, and every scored day needs both.

    A best-known plan is the best result published so far under the fleet-first rule. It is not a proof that nothing better exists, and the distance-only optima are a different target (see Limits).

    **In plain terms:** Every score comes from the same pinned public days, measured against a published plan for each one, and the reference table now covers every day.
  figures: []
- id: eda
  text_md: |
    The first map changed how I read every later number. On C101 the customers sit in tight clusters around the depot, which looks like an easy day: visit one cluster, then the next. The colours say otherwise. Every window on that day is only 37 to 89 units wide, in a day 1,236 units long.

    Customers 43 and 47 show what that means. They stand three units apart, yet one window closes at 80 and the other opens at 1,054, so the right order of visits is set by the clock as much as by the map.

    A planner that reads only the map pays for that. Greedy nearest neighbour drives to the closest customer it can still reach in time, and on that day it needs 20 trucks where the published plan uses ten. The likely reason is the one that pair illustrates: a customer next door in space is often not next in time.

    That set three rules for the rest of the work. The validator checks windows on every plan, because a plan that looks good on the map can still be invalid. Truck count sits beside distance in every result, because the clock, not the map, decides how many trucks a day needs. And results are reported by family as well as overall, because a wide-window day, where the published plans use two to four trucks, is a different problem from a clustered, tight-window day that needs ten.
  figures: [eda_instance_map]
- id: training
  text_md: |
    A plan that obeys every rule is easy to build and nearly useless. My floor shuffles the customers at random and packs them into trucks in that order, keeping every route valid. On average it drives about four times the published distance, a 317% gap. Each rung above it fixes a specific failure of the one below.

    ### Greedy: stop wandering

    The obvious fix, greedy nearest neighbour, drives to the closest customer next, starts each route from the customer due earliest, and cuts the gap to 72%. Its limit is the one the C101 map showed: the nearest customer in space is often not the next one in time.

    ### Savings: share the trips to the depot

    Clarke-Wright savings starts with one truck per customer and merges two routes whenever joining them saves distance and the merged route still meets the load limit and every window. Sharing the drive out of the depot is the biggest single step on the ladder: per day, it removes about 68% of the random floor's distance, for an 18% gap.

    It also exposed the one rule the validator does not enforce, the benchmark's 25-truck cap. Savings builds more routes than the cap allows on two days, and the random floor and greedy do so more often. ALNS and its fleet-first twin never exceed the cap, so the headline is unaffected, but the lower rungs' truck counts include plans a real fleet could not run.

    ### Polish, and the tuning that did not pay

    The 2-opt polish reverses a stretch of a route when that shortens it, and its cross-route move swaps the endings of two routes, always keeping the plan valid. It brings the gap to about 14%.

    I expected restarts to help the polish: run it from several shuffled starts and keep the best. They never paid. Over 24 seeded trials on every day, the tuner could choose between one and eight starts, and the winning setting uses one.

    The move budget saturates as well. On C101 the polish stops improving after 15 accepted moves, and the tuned and untuned versions finish on the same plan. Across all days, tuning moved the mean gap by about a tenth of a point.

    ### ALNS: move customers between trucks

    What the polish cannot do is lift one customer out of one truck and put it into another, and that is where most of the remaining distance was. Each ALNS step removes ten customers, chosen at random, by cost, or by how related their time windows are (Shaw removal), and reinserts them with regret repair, which first places the customer that would lose most by waiting. The search shifts weight toward the removal methods that have been helping, and early on it accepts some worse plans to escape a dead end (simulated annealing).

    On C101 it starts from the polished plan's 15 trucks and reaches 11, cutting the distance by 18%, well before its iteration limit.

    Across all days the gap falls from 13.63% to 4.23%, about two-thirds of what the polish left, in about a second per day.

    Against the other solvers in my ladder, not the published plans, ALNS has the shortest distance on 52 of 56 days.

    ### The fleet-first twin

    ALNS minimises distance, while the published plans minimise trucks first, so part of its truck gap could come from the goal rather than the search. To test that, I ran the same search with a penalty of 10,000 distance units per truck, more than any distance a plan could save, so one fewer truck always wins.

    It barely helps. The twin reaches a 4.30% gap with 10.9 trucks on average, against 11.0 for ALNS, so most of the truck gap is a limit of the search. Among my solvers, the twin has the shortest distance on the other four days.

    Look for the acceptance test in the search core: a worse plan can still be kept, with a probability that shrinks as the search cools.

    ```python
    def _sa_accept(delta: float, temp: float, rng: random.Random) -> bool:
        return delta <= _EPS or rng.random() < math.exp(-delta / max(temp, 1e-9))

    di = _weighted_index(weights_d, rng)
    removed, reduced = destroy_ops[di](current, destroy_q)
    repaired = _regret2_repair(problem, dist, reduced, removed)
    if repaired is not None:
        new_dist = _total_distance(dist, repaired)
        new_obj = objective(repaired, new_dist)
        temp = temp0 * (temp_end / temp0) ** (it / max(max_iterations - 1, 1))
        if _sa_accept(new_obj - current_obj, temp, rng):
            current, current_dist = repaired, new_dist
            current_obj = new_obj
            if new_obj < best_obj - _EPS:
                best = [list(r) for r in repaired]
                best_dist, best_obj = new_dist, new_obj
    ```

    Abridged from [solver.py](https://github.com/amm-ds/portfolio/blob/main/projects/06-routing-optimization/src/routing_optimization/solver.py). The charts beside this section show each solver's distance spread, the same results as gaps to the published plans, and the C101 plan ALNS returns.
  figures: [solver_profile, gap_pct, route_map_C101]
  metrics_keys: [randomized, clarke_wright, two_opt, two_opt_tuned, alns, alns_fleet, ortools_cp]
- id: evaluation
  text_md: |
    How could these numbers mislead? I found five ways, and each has a control.

    **The reference is not an optimum.** A best-known plan is the best result published under the fleet-first rule, so a gap below zero is possible, and reading it as a win would contradict the table's own ranking. Every gap in this article is reported with its truck delta, and every day that sits below the published distance is listed with its trucks.

    **Two comparisons sound alike.** "Shortest distance on 52 of 56 days" compares ALNS with the other solvers in my ladder. "Shorter than the published plan on 5 of 56 days" compares it with the reference table. I label each claim with its comparison, because mixing them would turn a win inside my ladder into a claim about the literature.

    **An exact solver that agrees is not independent.** Google's CP-SAT solver matches ALNS on every day, which looks like confirmation. It is not: it receives the ALNS plan as its starting hint, reaches its 10-second limit on every day without proving anything (status UNKNOWN), and returns the hint unchanged. The control is a second arm with the same model and the same budget, but no hint and no fallback. It found no valid plan on any day, so the tie is a consistency check, and at this budget the exact model depends on the search's plan.

    ```diagram auto-06-routing-optimization-4
    ```

    Every solver's plan passes the same validator before either score is computed, and the exact-solver probe sits on its own branch because its result depends on ALNS.

    **One seed could be lucky.** The headline uses a single seed. Rerun with four more seeds, the mean gap stays between 4.08% and 4.86%, and the average fleet stays within a quarter of a truck.

    **The interval and the clock have limits.** The 95% interval resamples the benchmark days, so it describes how much the mean depends on which days are in the set, not how the planner would do on a company's real routes. Runtimes come from one shared machine whose speed varied with other work, so they are context, not a benchmark.
  figures: []
- id: results
  text_md: |
    ALNS gets close on distance and pays for it in trucks. Over the benchmark it averages **4.23%** above the published distance (95% bootstrap interval 3.22 to 5.28), in about 1.1 seconds per day. It also uses 3.73 more trucks on average. No solver in my ladder uses fewer trucks than the published plan on any day, and ALNS matches the published fleet on only four.

    **Shorter than the published plan, and still worse.** Against the reference table, ALNS drives less on five days, each time with more trucks. R211 is the clearest case: about 3.4% less distance, with eight trucks against the published two.

    On the other four days the extra trucks run from three to ten. Three more days tie the published distance to rounding, with the same fleet, so I do not count them as shorter.

    The fleet-first twin adds one more shorter day, and the exact numbers list every one of these days with its trucks.

    **Under the benchmark's own rule, my crudest planners beat my best one on 13 days.** Ranked by trucks first, ALNS wins 38 days and its twin five. Greedy nearest neighbour and the random floor take the rest, all of them wide-window days, by using fewer trucks at far worse distance.

    R211 shows that trade in a single day. Greedy uses four trucks and drives 46% more than the published plan, while ALNS uses eight and drives less. By trucks first, greedy ranks higher.

    **The worst day is clustered, with wide windows.** On C203 ALNS sits 19.48% above the published distance with twice the published fleet, and the C2 family has the highest family mean. My reading is that removing a fixed ten customers per step is too small a change to reorganise long, wide-window routes, and that tight chains of customers like C203's resist it. The removal size was fixed, not tuned, so this is untested.

    **Given more time, the distance gap nearly closes, and the truck question stays open.** In a separate run, ALNS and single-worker CP-SAT start from the same savings plan with a cap of thirty seconds per day. The ALNS median gap falls from 6.6% to about zero within ten seconds.

    Its mean gap at that point is 0.89%, but this run does not track trucks, so it is not a better headline than the one-second result. CP-SAT, given the same savings plan, stays near its 17.6% starting gap for the whole window.

    Two caveats bound all of this. The distances are straight lines between coordinates on textbook instances, with no streets, traffic or re-planning during the day, so the gap here is not a measured road-distance gap. The runtimes come from one shared machine and are context, not a benchmark.

    The table gives every solver's mean gap, trucks and runtime over the 56 days. The charts show the same results by family, against runtime, and over elapsed time.

    | Solver | Mean gap to best-known | Mean trucks | Mean truck Δ | Mean runtime |
    |---|---:|---:|---:|---:|
    | Random floor (`randomized`) | 316.95% | 18.3 | +11.09 | 0.6 ms |
    | Greedy nearest neighbour | 71.64% | 14.0 | +6.75 | 1.1 ms |
    | Savings (Clarke-Wright) | 18.31% | 13.0 | +5.79 | 3.2 ms |
    | 2-opt polish | 13.75% | 13.0 | +5.79 | 4.1 ms |
    | 2-opt polish, tuned | 13.63% | 13.0 | +5.79 | 9.2 ms |
    | **ALNS** | **4.23%** [3.22%, 5.28%] | **11.0** | **+3.73** | **1.15 s** |
    | ALNS, fleet-first twin | 4.30% | 10.9 | +3.66 | 1.14 s |
    | CP-SAT, hinted by ALNS (10 s budget) | 4.23% | 11.0 | +3.73 | 12.0 s |
    | CP-SAT, unhinted (10 s budget) | No valid plan on any of 56 | — | — | 13.1 s |

    **In plain terms:** Use this planner when distance is what you pay for and a few extra trucks are acceptable; it returns a checked plan in about a second. When fleet size is the binding cost, it is not ready, because tuning it for trucks does not close the truck gap.
  figures: [family_gap, pareto_gap_runtime, frontier_gap_time]
- id: conclusions
  text_md: |
    ## What I would reuse

    The five "wins" over the published plans were the most instructive result, because each one was a loss by the benchmark's rule. **If you benchmark a routing planner against published plans, report the truck count on every row beside the distance.** A distance-only table here would have shown five records that the reference table ranks as defeats.

    **Test whether a gap comes from the goal or from the search.** The fleet-first twin was one penalty term on the same search, and it settled a question I could otherwise only argue about. Ranking trucks first moved the truck gap by less than a tenth of a truck, so the search, not the convention, is the limit.

    **Do not count a hinted exact solver as confirmation.** If an exact solver starts from your heuristic's plan, run it again without the hint at the same budget. Here the second run found nothing, which turned an apparent agreement into a dependency.

    **Keep the tuning that did not help.** Restarts never paid and the polish budget saturated after a handful of moves. Those two results showed that the next gain had to come from a new kind of move, which is what ALNS supplied, rather than from tuning the old one.

    ## Limits

    - Means over 56 instances hide per-instance spread (worst C203: 19.48%) and truck trade-offs. ALNS family means run from 3.00% (RC2) to 6.50% (C2), and its family truck deltas from +1.00 to +6.75.
    - ALNS uses 3.73 more trucks than the published plans on average and matches the published fleet on only 4 days (C108, C109, C207, C208). The fleet-first twin reaches +3.66. No solver beats the best-known fleet size on any day.
    - The [SINTEF table](https://www.sintef.no/projectweb/top/vrptw/100-customers/) ranks fewest vehicles first, then distance. [Pecin et al. (2017)](https://doi.org/10.1287/ijoc.2016.0744) separately proved optimal total-distance solutions for all 56 instances; those distance-only optima are not directly comparable to this table.
    - Hybrid genetic search (HGS) is the practical state of the art, and [PyVRP](https://arxiv.org/abs/2403.13795) implements the algorithm that won the 2021 DIMACS VRPTW challenge. Neither HGS nor PyVRP was run here; the committed comparison is within the project's solver ladder and against the published references.
    - The 25-vehicle fleet cap is not enforced by the validator. 12 randomized, 5 nearest-neighbour, 2 Clarke-Wright and 2 polish plans (each 2-opt arm) exceed it, including 27 trucks for randomized on C101 and 31 for Clarke-Wright on R101. ALNS, the fleet-first twin and hinted CP-SAT never exceed it.
    - Hinted CP-SAT is ALNS-hinted, not independent of ALNS: it ends UNKNOWN (no optimality proof) on all 56 and returns the ALNS plan unchanged. Unhinted at the same 10 s budget, CP-SAT finds no feasible plan on any instance. Neither arm proves a full-scale optimum or a general runtime ordering, and small-case CP-SAT optimality runs are not committed, so no small-case optimality proof is claimed.
    - The 56 deterministic instances support no sampling-uncertainty claim about a broader population of delivery days. Across five ALNS seeds (42–46), mean distance gap is 4.34% ± 0.31% (range 4.08%–4.86%; seed 42 is 4.23%) and mean fleet size is 10.97 ± 0.09 vehicles.
    - The anytime frontier tracks distance only. Its 10 s gap (mean 0.89%) has no truck count beside it and is not a headline.
    - The C2 and C203 explanation (a fixed removal size of 10 is too small for long, wide-window routes) is a hypothesis; removal size was not tuned.
    - Euclidean textbook routes omit street networks, traffic and dynamic re-optimization. No fuel, emissions or realized operating-cost effect is measured.
    - Runtimes from one shared, load-sensitive machine are context, not stable benchmarks.
    - Evidence covers 100 customers. Larger Gehring–Homberger instances and solver-as-a-service, a hosted route-solving interface, remain deferred and unproven here.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/06-routing-optimization/) holds every chart and the per-family results.

    ## Exact numbers

    **Headline table** (means over 56 instances; Δ means difference, `nn` means nearest neighbor; run ids in `reports/metrics.json`):

    | solver | mean gap | mean veh Δ | Δ gap vs nn | mean runtime |
    |---|---|---|---|---|
    | randomized (floor) | 316.95% | +11.09 | +245.31 points | <10 ms |
    | nearest_neighbor | 71.64% | +6.75 | — | <10 ms |
    | clarke_wright | 18.31% | +5.79 | −53.33 points | <10 ms |
    | two_opt (untuned) | 13.75% | +5.79 | −57.89 points | <10 ms |
    | two_opt_tuned (HPO) | 13.63% | +5.79 | −58.01 points | <10 ms |
    | **alns (HPO-tuned)** | **4.23%** | **+3.73** | **−67.41 points** | **~1.1 s** |
    | **alns_fleet (vehicles-first)** | **4.30%** | **+3.66** | −67.34 points | ~1.1 s |
    | ortools_cp (ALNS-hinted; not independent of ALNS, 10 s) | 4.23% | +3.73 | −67.41 points | 12.0 s |
    | ortools_cp_unhinted (10 s) | no feasible plan on any of 56 | — | — | 13.1 s |

    ALNS mean gap 4.2322 with 95% bootstrap CI [3.2232, 5.2815] (2,000 seeded resamples over the 56 instances, seed 42; `metrics.json` `intervals.mean_gap_pct`), reported as 4.23% [3.22%, 5.28%]. Mean distance 1062.02 (ALNS) and 1062.23 (`alns_fleet`); mean vehicles 10.96 and 10.89. Per-instance mean distance reductions: randomized → Clarke-Wright −68.3%, Clarke-Wright → `two_opt` −3.7%, `two_opt` → `two_opt_tuned` −0.11%, `two_opt_tuned` → ALNS −7.9% (69% of the remaining gap to best-known).

    **Record** (per-instance tables in `reports/results.md`; references: best-known registry + SINTEF TOP supplement, 42 references restored):

    | finding | record |
    |---|---|
    | distance, within my ladder | ALNS wins 52/56; `alns_fleet` wins the other 4 (R103, RC102, RC107, RC202). Fleet-first reaches different, occasionally shorter-distance local optima (best within a search neighborhood). |
    | vehicles first, within my ladder | ALNS wins 38/56, `alns_fleet` 5/56, `nearest_neighbor` 10 and `randomized` 3 (all type-2 days) using fewer vehicles at far worse distance; no solver beats best-known fleet size (+3.73 mean, +3.66 fleet-first) |
    | against the published reference | ALNS undercuts 5 of 56 references, excluding three −0.00% rounding ties (C108, C109, C207), 6 counting `alns_fleet` (RC202: ALNS −3.85%, alns_fleet −5.79%); residual gaps include C2 6.50%, C203 19.48% and C103 11.67% |
    | exact solver | hinted CP-SAT: UNKNOWN (no optimality proof) on all 56 at 100 customers, incumbents unchanged; mean runtime 12.0 s versus ~1.1 s for ALNS; unhinted at equal 10 s budget: no feasible plan or incumbent |

    Days where a ladder plan is shorter than the published reference (`metrics.json` `instances`):

    | Day | Published distance / trucks | ALNS distance / trucks | ALNS gap | `alns_fleet` gap / trucks |
    |---|---:|---:|---:|---:|
    | R202 | 1191.70 / 3 | 1179.42 / 13 | −1.03% | −1.03% / 13 |
    | R207 | 890.61 / 2 | 859.35 / 7 | −3.51% | −3.51% / 7 |
    | R211 | 885.71 / 2 | 855.35 / 8 | −3.43% | −3.43% / 8 |
    | RC105 | 1629.44 / 13 | 1584.15 / 16 | −2.78% | −2.78% / 16 |
    | RC202 | 1365.65 / 3 | 1313.10 / 12 | −3.85% | −5.79% / 12 |
    | RC102 | 1554.75 / 12 | 1587.01 / 16 | +2.07% | −1.78% / 15 |

    Per-family mean distance gap / mean vehicle delta:

    | family | instances | two_opt_tuned | alns |
    |---|---|---|---|
    | C1 | 9 | 18.62 % / +3.44 | 4.48 % / +1.00 |
    | C2 | 8 | 21.48 % / +2.50 | 6.50 % / +1.00 |
    | R1 | 12 | 14.95 % / +6.92 | 4.10 % / +3.42 |
    | R2 | 11 | 7.28 % / +7.64 | 3.04 % / +6.73 |
    | RC1 | 8 | 13.29 % / +5.88 | 4.75 % / +2.88 |
    | RC2 | 8 | 7.23 % / +7.38 | 3.00 % / +6.75 |

    Worked examples: C101 ALNS 860.21 with 11 trucks against best-known 828.94 with 10 (gap 3.77%); tuned 2-opt 1046.53 with 15 routes; Clarke-Wright start 1127.48 with 15; nearest neighbor 20 trucks; ALNS best distance 1046.53 → 993.45 → 927.39 → 860.21 at iterations 0, 24, 48 and 72 of 120. R211: nearest neighbor 4 trucks at +45.79%, ALNS 8 trucks at −3.43%, best-known 2 trucks. C203: ALNS 706.35 with 6 trucks against 591.17 with 3 (gap 19.48%). RC105: tuned 2-opt 1901.18 with 23 trucks, ALNS 1584.15 with 16, best-known 1629.44 with 13.

    Anytime frontier (`reports/frontier.json`, 30 s cap, buckets 0.25/0.5/1/2/5/10/30 s): ALNS median gap 6.58% → 5.31% → 4.56% → 3.17% → 1.67% → 0.00% → −0.00%, mean 7.02% → 0.89% at 10 s → 0.11% at 30 s; CP-SAT median 17.60% through 10 s, 17.06% at 30 s (mean 18.31% → 17.92%).

    ## Measured alternatives

    - **Ladder definition** (seeded, deterministic): `randomized` packs a seeded shuffle into feasible routes with a return-leg repair pass; `nearest_neighbor` inserts stops greedily, routes seeded by earliest due time; `clarke_wright` merges savings within capacity and windows; `two_opt` and `two_opt_tuned` (HPO) apply feasible 2-opt within routes and 2-opt* tail exchanges across routes; `alns` uses random, worst, or Shaw destroy (by chance, cost, or similarity) and regret-2 repair, with segment-adapted weights and annealing acceptance, started from the tuned 2-opt plan; `alns_fleet` ranks incumbents, the best valid plans found so far, by distance + 10,000 × vehicles; `ortools_cp` / `ortools_cp_unhinted` run CP-SAT at 10 s/instance, hinted or unhinted, with no fallback solver.
    - **2-opt tuning:** 24 seeded random-search trials on all 56 instances over budget (50, 100, 200, 500), acceptance (first, best), tail exchange (on, off) and restarts (1, 2, 3, 4, 6, 8). Winner: budget 50, best acceptance, tail exchange on, `k=1` restart; best mean distance 1156.92. Mean gap 13.75% → 13.63%.
    - **ALNS tuning:** 12 seeded trials on a 6-instance subset (C101, C104, R104, R108, RC104, RC105) over segment length (25, 50, 100), reaction factor (0.1, 0.3, 0.5) and initial weights (uniform, biased). Winner: segment 100, reaction 0.5, uniform; subset mean distance 1099.83. Destroy size 10 and 120 iterations are fixed in `params.yaml`, not selected by HPO; the selected settings persist there.
    - **Fleet-first twin:** +0.07 points of mean gap for 0.07 fewer mean vehicles (4.30% vs 4.23%; +3.66 vs +3.73).
    - **Multi-seed ALNS** (`reports/multiseed_alns.json`, seeds 42–46): mean distance gap 4.34% ± 0.31% (4.08%–4.86%), mean fleet size 10.97 ± 0.09 vehicles; per-seed mean fleet 10.84 to 11.07.

    ## Protocol

    - **Benchmark:** 56 Solomon 100-customer instances (C1, C2, R1, R2, RC1, RC2), seed 42; all eight solvers, all instances. Snapshot from the SINTEF TOP mirror, SHA-256 pinned; references from the curated registry plus `best_known_supplement.csv` (42 SINTEF TOP values).
    - **Metrics:** gap is percent above best-known distance; vehicle delta is the fleet-count difference; runtime is elapsed time on a shared machine. Interval: 2,000-resample seeded bootstrap of the mean gap over instances.
    - **Exact-solver arms:** hinted CP-SAT starts from ALNS at 10 s/instance, single worker, fixed seed; unhinted gets the same budget, no hint, no fallback.
    - **Run time:** the documented heuristic run, including both tuning searches, takes about 2 min; the full stage with hinted CP-SAT takes about 15 min.
    - **Sources for quoted examples:** per-day distances, trucks, gaps and rankings from `reports/metrics.json` (`instances`, `ranking`, `summary`, `families`, `family_vehicle_deltas`); C101 window widths from `reports/figures/eda_instance_map.json`; C101 customers 43 (position 33, 35; window 16–80) and 47 (position 30, 35; window 1054–1127) from `data/raw/C101.txt`; C101 due-time range from `reports/dq.md`; C101 2-opt descent from `reports/figures/convergence_C101.json`; ALNS descent from `reports/figures/alns_convergence_C101.json`; frontier from `reports/frontier.json`; seeds from `reports/multiseed_alns.json`; tuning choices from `params.yaml`; fleet-cap counts from `metrics.json` `n_vehicles`.

    **In plain terms:** A seeded one-second search is a sound default when distance is the cost, and every plan it returns is checked. Closing the truck gap needs a different search, not more tuning of this one.
  figures: []
  metrics_keys: []
roadmap:
- status: shipped
  title: Pin the benchmark and merge references
  detail: Standard instances pinned; the supplement restores 42 references.
- status: shipped
  title: Build the seeded, machine-checked solver ladder
  detail: Eight solvers; every plan validated before scoring.
- status: shipped
  title: Tune search settings with seeded HPO
  detail: Restarts never pay; 2-opt HPO gains 0.13 points.
- status: shipped
  title: Add hinted and unhinted CP-SAT arms
  detail: Hinted ties ALNS at ~10× runtime; unhinted finds no plan at 10 s.
- status: next
  title: Extend to larger Gehring-Homberger instances
  detail: 'Gate: pin one instance size, then re-run validity, gap, and runtime checks.'
key_concepts:
- '**Optimality gap:** the percentage by which a plan''s distance exceeds the best-known published distance.'
- '**Best-known solutions:** published plans ranked fewest vehicles first, then distance under the SINTEF convention; not the shortest possible distance.'
- '**Vehicle delta:** how many more trucks a plan uses than the best-known plan for the same day. It is reported beside every distance gap.'
- '**ALNS:** adaptive large-neighborhood search removes and reinserts stops, then adapts operator weights over search segments.'
- '**Fleet-first ranking:** a smaller fleet ranks ahead of a shorter distance. Always read distance and truck count together.'
figure_captions:
  eda_instance_map: C101 customers form several clusters spread around the depot (star); color shows time-window width.
    Every customer window is narrow (37–89 units within a 1,236-unit horizon), so the clock constrains visit order as much
    as the map does.
  pareto_gap_runtime: Mean runtime against mean gap to published best-known distance over 56 instances, annotated with mean
    vehicle deltas. Hinted CP-SAT returns the ALNS plan unchanged at 12.0 s mean runtime versus ~1.1 s for ALNS; the
    fleet-first twin lands beside ALNS.
  solver_profile: Route-distance distributions for all eight ladder solvers over 56 instances. Boxes show medians and interquartile
    ranges; points show single days. Savings construction removes most of the random floor's excess distance.
  frontier_gap_time: Median gap to best-known over elapsed wall-clock time for ALNS and single-worker CP-SAT, both starting
    from the same Clarke-Wright plan on all 56 instances with a 30 s cap. Trucks are not tracked in this run.
  gap_pct: Distance-gap distributions to published best-known for every solver over 56 instances. ALNS averages 4.23% versus
    13.63% for tuned 2-opt; below zero, ALNS drives less than the published plan on 5 of 56 days, each time with more
    trucks.
  family_gap: Mean distance gap and vehicle-count delta to best-known by Solomon family. ALNS averages +1.00 to +6.75 vehicles
    by family, so distance-only comparisons are incomplete.
  route_map_C101: The feasible ALNS C101 plan uses 11 routes and 860.21 distance, 3.77% above the published best-known 828.94.
    This 100-customer case is not certified optimal.
````

## C. Full `docs/projects/06-routing-optimization.md`

Complete replacement for `docs/projects/06-routing-optimization.md` (ready to port).

````markdown
# 06 · Routing Optimization (VRPTW)

**Domain:** combinatorial optimization ·
**Data:** CVRPLIB Solomon VRPTW benchmark (all 56 100-customer instances) ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/06-routing-optimization) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/06-routing-optimization/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/cvrplib-solomon/)

> My route planner trades trucks for distance. On 56 benchmark days with time windows, it lands 4.23% above the best published distance in about a second, with 3.73 more trucks on average. On 5 days it drives less than the published plan and still loses: fewer trucks rank first.

My search finds a shorter route than the best published plan on five of the 56
days, and it is still worse on every one of them, because it uses more trucks.
On one of those days it needs eight trucks where the published plan needs two.
The benchmark ranks fleet size before distance, so the shorter plan loses.

I built a ladder of route planners for the standard Solomon benchmark: one
depot, 100 customers a day, each with a delivery time window, and trucks with a
load limit. Every plan passes a code check for load and windows before it is
scored. The top rung, adaptive large neighbourhood search (ALNS), removes and
reinserts customers across trucks. It averages 4.23% more distance than the
SINTEF best-known plans (95% bootstrap interval 3.22% to 5.28%) in about 1.1 s
per day, with 3.73 more trucks on average. SINTEF best-known routes are
published fleet-first references, not distance-only optimality certificates, so
distance and fleet size are reported together: adding vehicles can shorten
distance, and either number alone hides the trade.

The C101 plan below is what a checked one-second answer looks like: one more
truck than the published plan, at 3.77% more distance.

![The feasible ALNS C101 plan uses 11 routes and 860.21 distance, 3.77% above the published best-known 828.94; this case is not certified optimal](../assets/projects/06-routing-optimization/route_map_C101.png){ width="100%" }

## Acceptance gates

I fixed these rules before running any solver:

- Reject any plan that misses a customer, repeats service, exceeds capacity, or
  violates a time window. The validator does not enforce the 25-vehicle fleet
  cap: 12 randomized, 5 nearest-neighbor, and 2 Clarke-Wright / 2-opt plans
  exceed `max_vehicles=25`; ALNS, `alns_fleet`, and `ortools_cp` never exceed it.
- Use seed 42 with no hidden state so each run can be replayed.
- Report distance gap, vehicle-count delta, and runtime for all 56 instances,
  and keep per-family spread beside the means.
- Treat published best-known plans as references, not optimality certificates,
  and keep the hinted exact-solver probe separate from independent comparisons.

## Key results

ALNS gets close on distance and pays for it in trucks. Its mean gap is 4.23%
with a +3.73 vehicle delta and ~1.1 s mean runtime per instance. No solver in
my ladder uses fewer vehicles than the published plan on any instance, and ALNS
matches the published fleet on only four (C108, C109, C207, C208).

**Shorter than the published plan, and still worse.** Against the published
reference, ALNS undercuts five distances (three more are −0.00% rounding ties
with the same fleet), always with more vehicles. R211 is the clearest case:
3.43% less distance with 8 trucks against 2. RC202 is the largest undercut, at
−3.85% with 12 trucks against 3. The fleet-first twin adds RC102.

**Under the benchmark's own rule, crude planners beat ALNS on 13 days.** Within
my ladder, ranked with fleet size first, ALNS wins 38 of 56, `alns_fleet` five,
and naive solvers 13 by using fewer vehicles at much worse distance, all on
wide-window type-2 days. On R211, nearest neighbor uses 4 trucks at a 45.79%
gap and outranks ALNS's 8.

**The worst day is C203, at 19.48%**, with 6 trucks against the published 3.
The means therefore do not describe every instance.

**Given more time, the distance gap nearly closes.** In a separate anytime run,
ALNS and single-worker CP-SAT start from the same Clarke-Wright plan with a
30-second cap. ALNS's median gap improves from 6.6% to best-known distance
level by 10 seconds (mean gap 0.89%). Vehicles are not tracked in this frontier,
so the 10 s gap is distance-only and is not a better headline than the
120-iteration budget (~1.1 s, 4.23% with vehicle deltas tracked). CP-SAT, given
the same plan, stays near 17.6%. This is a measured trace, not a general
exact-solver speedup claim.

Distances are Euclidean on textbook instances, and runtimes come from one
shared, load-sensitive machine, so they are context rather than a stable
hardware benchmark.

Mean gap is the percentage above published best-known distance; lower is better.
Δ gap is the change versus `nearest_neighbor` in percentage points.

| Solver | Mean gap to best-known | Mean vehicle Δ | Δ gap vs NN | Mean runtime |
|---|---|---|---|---|
| randomized (feasible floor) | 316.95% | +11.09 | +245.31 pp | <10 ms/instance |
| nearest_neighbor | 71.64% | +6.75 | — | <10 ms/instance |
| clarke_wright | 18.31% | +5.79 | −53.33 pp | <10 ms/instance |
| two_opt_tuned (HPO) | 13.63% | +5.79 | −58.01 pp | <10 ms/instance |
| **alns (HPO-tuned) ← best distance** | **4.23%** | **+3.73** | **−67.41 pp** | **~1.1 s/instance** |
| alns_fleet (vehicles-first) | 4.30% | +3.66 | −67.34 pp | ~1.1 s/instance |
| ortools_cp (ALNS-hinted, 10 s budget) | 4.23% | +3.73 | −67.41 pp | 12.0 s/instance |
| ortools_cp_unhinted (10 s budget) | No feasible plan on any of 56 | — | — | 13.1 s/instance |

Two comparisons in this page sound alike and are different. **Within my
ladder**, ALNS wins 52 of 56 distance comparisons and `alns_fleet` wins the
other four. **Against the published reference**, ALNS is shorter on five of
56 instances and never uses fewer vehicles. No solver beats the best-known
fleet size.

The family view shows why one mean is not enough: ALNS family means range from
3.00% on RC2 to 6.50% on C2, and the vehicle deltas sit beside distance.

![Mean distance gap and vehicle-count delta by Solomon family; C2 has the largest family mean gap at 6.50%](../assets/projects/06-routing-optimization/family_gap.png){ width="100%" }

The before-and-after map shows the move the polish cannot make. Moving
customers between routes takes C101 from tuned 2-opt's 15 routes and 1046.53 to
ALNS's 11 routes and 860.21. This is one instance, not evidence that every plan
improves by the same amount.

![Feasible C101 plans before and after ALNS: tuned 2-opt uses 15 routes and 1046.53 distance; ALNS uses 11 routes and 860.21](../assets/projects/06-routing-optimization/route_map_C101_before_after.svg){ width="100%" }

### Exact solver's role

The hinted CP-SAT arm starts from the ALNS plan, so I treat it as an
incumbent-improvement probe, not an independent baseline. It ends UNKNOWN on
all 56 100-customer instances and returns the ALNS plan unchanged; its measured
mean runtime is 12.0 s versus ~1.1 s for ALNS. At the same 10-second budget
without a hint or fallback, CP-SAT finds no feasible plan on any instance.
Neither arm proves a full-scale optimum or a general runtime ordering.

## Limits

- The 56 deterministic instances have family and per-instance spread (worst
  C203 at 19.48%); there is no sampling-uncertainty claim about a broader
  population. Across five ALNS seeds (42–46, `reports/multiseed_alns.json`),
  mean distance gap is 4.34% ± 0.31% (range 4.08%–4.86%; seed 42 is 4.23%) and
  mean fleet size is 10.97 ± 0.09 vehicles, confirming seed-to-seed stability.
- ALNS uses 3.73 more vehicles than the published plans on average; the
  fleet-first twin reaches only +3.66, so most of the fleet gap is a search
  limit.
- The [SINTEF table](https://www.sintef.no/projectweb/top/vrptw/100-customers/)
  ranks fewest vehicles first, then distance. Separately,
  [Pecin et al. (2017)](https://doi.org/10.1287/ijoc.2016.0744) proved optimal
  total-distance solutions for all 56 Solomon 100-customer instances; those
  distance-only optima are not directly comparable to the fleet-first table.
- Hybrid genetic search (HGS) is the practical state of the art, and
  [PyVRP](https://arxiv.org/abs/2403.13795) implements the algorithm that won
  the 2021 DIMACS VRPTW challenge. Neither HGS nor PyVRP was run here; the
  committed comparison is within the project's solver ladder and against the
  published references.
- Small-case CP-SAT optimality runs are not committed, so no small-case
  optimality proof is claimed here.
- The anytime frontier tracks distance only, and the C2 and C203 explanation (a
  fixed destroy size of 10 under-diversifies long, wide-window routes) is a
  hypothesis; destroy size was not tuned.
- Euclidean textbook routes omit street networks, traffic, and dynamic
  re-optimization. No fuel, emissions, or realized operating-cost effect is
  measured.
- Evidence covers 100 customers. Larger instances and hosted solver deployment
  remain unproven here.

## Reproduce

```bash
uv run python -m routing_optimization.cli all   # from projects/06-routing-optimization
```

Exact per-instance records and interactive figures live in
`projects/06-routing-optimization/reports/`, including `results.md`,
`metrics.json`, `report.html`, and `figures/`.
````

## D. `short_version` (README & index sync)

Exact new `short_version` (277 characters, ≤ 280). The truck trade-off is now the first sentence, not a trailing clause:

```text
My route planner trades trucks for distance. On 56 benchmark days with time windows, it lands 4.23% above the best published distance in about a second, with 3.73 more trucks on average. On 5 days it drives less than the published plan and still loses: fewer trucks rank first.
```

1. **Root `README.md`**, Projects table row 06 (`README.md:55`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: hand-written ALNS vs best-known solutions, dual distance + vehicle gap |` unchanged.
2. **`docs/projects/index.md`**, row 06 (`docs/projects/index.md:18`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave `<br>Pinned: …` untouched. It is still accurate: 4.23%, worst 19.48%, +3.73, and unhinted CP-SAT with no feasible plan.
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

The project README (`projects/06-routing-optimization/README.md`) is the `check_headline_numbers.py` "README.md" surface for 06. It is not edited, and it already carries `4.23`, `3.22` and `5.28`.

Optional code follow-up (separate from the prose port, A1 + A2): three label edits in `apps/showcase-web/src/diagrams/solverLadder.ts` (lines 51, 61, 88).

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge; see A3) | The plan's surprise: shorter than the published plan, and worse on every one. The paradox resolves in sentence four ("ranks fleet size before distance"). The first sentence carries the count "five of the 56" (A3 offers a count-free alternative). |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training` tells every rung as "what it fixed": the random floor (valid but 317%) → greedy (72%, but nearest in space ≠ next in time) → savings (68% less distance; exposes the unenforced cap) → polish (≈14%; restarts never paid, budget saturates at 15 moves) → ALNS (moves customers between trucks; C101 15 → 11 trucks; 13.63% → 4.23%) → fleet-first twin (a goal or the search? 4.30% at 10.9 trucks, so the search). `evaluation` pairs five threats with controls, including the hinted-tie failure and the unhinted control. `data` tells the 42 missing references → supplement. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: C101 vs R211, the C101 due-time range. `eda`: customers 43 and 47; greedy's 20 trucks on C101. `training`: the C101 2-opt and ALNS traces. `evaluation`: the hinted vs unhinted CP-SAT arms. `results`: R211 (twice), C203, the frontier. `conclusions`: the five "wins". Protocol names every source file. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | Checked by hand per paragraph. Spelled small counts are counted, and instance names (C101, R211) are not, per rule 3. Only the two headline paragraphs exceed 4: `background` (4.23, 95%, 3.22, 5.28, 3.73) and `results` (4.23, 95%, 3.22, 5.28, 1.1, 3.73, four). |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | Truck gap: `results` and Limits (mentions in `background` and the cards are the point of the story, not a repeated caveat). Fleet cap: fully in `training`, pointer in `objectives`, Limits. Hinted CP-SAT: fully in `evaluation`, Limits. Euclidean/runtime: `results`, with a short pointer in `evaluation` ("context, not a benchmark"), and Limits. Frontier distance-only: `results`, Limits. C2/C203 hypothesis: `results`, Limits. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | `background`: close on distance, paid in trucks; fleet-bound operators should prefer the published plans. `data`: one pinned set with a complete reference table. `results`: when to use it and when not. `conclusions`: sound default for distance; the truck gap needs a different search. No card has a digit, an interval or a run code. |
| 7 | Every number accounted for | **Pass** | E.3: 2 numeric tokens and 1 code span from the old `story.yaml` are absent, each with a disposition. The docs page loses 0 numeric tokens and 1 code span (a figure ID). All 10 table rows and 3 image lines are byte-identical. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as a scratch `story.yaml` under `$SCRATCH/proj/06-routing-optimization/` (outside the repo, with a copy of `portfolio.yaml`):

- `uv run python scripts/lint_story_language.py --projects-root $SCRATCH/proj`: **0 errors, 0 warnings.** Per-section numeric density (lint tokens per 100 prose words, cap 4.0): background 3.2, objectives 0.0, data 2.9, eda 3.7, training 3.5, evaluation 2.3, results 3.5. Longest sentence: 38 words, in `training`. `bold-openers` 0, `plural-voice` 0, `card-numbers` 0, `formulaic-transition` 0, `figure-id-in-prose` 0.
- Lint quirk worth knowing: `_NUMERIC_TOKEN_RE` counts the trailing digits of instance names ("C101" → "01", "R211" → "11"). Rule 3 says names are not quantities, so the lint over-counts on 06. I stayed under 4.0 anyway, partly by spelling small counts ("eight trucks", "ten customers").
- `portfolio_core.story.load_story` on the scratch copy: **schema valid**, `short_version` **277** characters.
- `roadmap` diffed against the current file: **byte-identical**.
- `check_short_copy.docs_opening_blockquote(...).contains(short_version)` on §C: **True**.
- Protected strings (`check_headline_numbers.py` `_m06`, surfaces `story.yaml` and the project `README.md`): `4.23` ×14, `3.22` ×6, `5.28` ×6 in the new `story.yaml`. The project README is unchanged and already carries all three.
- Diagram fences: `06-solver-ladder` (`background`), `auto-06-routing-optimization-2` (`objectives`), `-3` (`data`), `-4` (`evaluation`), all registered and each used once. Figures: all 7 caption keys are used exactly once, with at most 3 per section, and the figure assignments are unchanged.
- No "we", "our", "us", "the owner" or "the author" in either file.

Not run, because they need the real files in place: `gen_story_short.py --check`, `check_short_copy.py --check` (README and index rows), `check_docs.py`, `mkdocs build --strict`, `check_diagram_fences.py`, `npm test` / `npm run build`. Those are the port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`) and every backticked span from the current `story.yaml` (106 numeric, 58 code spans) and the current docs page (67 numeric, 13 code spans). I then searched for each one in the new file, sign-insensitively.

**`story.yaml`: numeric tokens absent (2).**

| Old token | Disposition |
|---|---|
| `19.5` (old `results` card, "worst day 19.5%") | Formatting variant: `19.48%` is kept in `results`, Limits and Exact numbers |
| `202,` | Tokenizer artifact of "RC202," in the old record row; RC202 is kept in the Exact numbers record and shorter-days tables |

**`story.yaml`: code spans absent (1).**

| Old span | Disposition |
|---|---|
| `` `~1 s` `` | Formatting variant: "about a second" in prose, "~1.1 s" in the tables |

Note on code spans: numeric values that the old file wrapped in backticks are kept but de-backticked, per rule 5. Examples: `` `316.95%` ``, `` `4.23%` ``, `` `+3.73` ``, `` `19.48%` ``, `` `2 min` ``, `` `15 min` ``, `` `4.34% ± 0.31%` ``, `` `10,000` ``. The search counts them as present because their text survives. Identifiers keep their backticks in the collapsed sections (`alns_fleet`, `two_opt`, `ortools_cp`, `k=1`, `params.yaml`, `reports/metrics.json`).

**Docs page: numeric tokens absent: 0. Code spans absent (1).**

| Old span | Disposition |
|---|---|
| `` `frontier_gap_time` `` | Figure ID removed from prose (rule 4). The frontier result stays in Key results, and the figure is still `results`' third chart in `story.yaml` |

`` `family_gap` `` and `` `route_map_C101_before_after` `` still survive as text inside the byte-identical image paths. All 10 table rows (header, separator and 8 solver rows) and all 3 image lines are byte-identical, checked by script.

**Claims changed on purpose:**
- "always needs more trucks" became "matches the published fleet on only four" (A5).
- Frontier CP-SAT went from "cold-start" to "given the same savings plan" (A5).
- "budgets saturate near twenty accepted moves" became "stops improving after 15 accepted moves" on C101 (A5).
- Every "52 of 56" and "5 of 56" is now labelled with its comparison (F-06a, A2).
- The C2 and C203 destroy-size explanation is now an explicit hypothesis (A7).
- `short_version` leads with the truck trade-off; "Hand-written search", "~1 s each" and "~3.7 more vehicles" became "about a second" and "3.73 more trucks".
- Removed: 7 bold openers, 7 "Next, … (X →)" transitions, figure and diagram tours in 7 sections, about 6 dictionary sentences ("A validator is software that…", "The median is the middle result…"), and "our fast route finder" ×2.
- Conclusions headings: "Results summary" and "What the results show" became `## What I would reuse`. `## Measured alternatives` was added. The "What to do with this" line is folded into the `results` and `conclusions` cards.
- Docs: `### What the figures show` became figure lead-ins (no inbound anchors). A Key results direct answer was added. Acceptance gates are now in "I". Limits gained the truck-gap and hypothesis bullets to mirror the story.

**Values added from committed artifacts:** see A6.

**Diagram fences:**
- kept `06-solver-ladder` (A1 and A2 code follow-ups), `auto-06-routing-optimization-2`, `-3` and `-4`, with labels verified against `metrics.json`;
- removed `auto-06-routing-optimization-5` (A4). The spec stays registered.
