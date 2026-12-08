# 06: Routing Optimization on Public Benchmark Instances

Combinatorial optimization showcase: three hand-written, deterministic
heuristics for the **Vehicle Routing Problem with Time Windows (VRPTW)**,
benchmarked against published best-known solutions on the Solomon
100-customer instances.

- **Domain:** combinatorial optimization
- **Data:** Solomon VRPTW benchmark (CVRPLIB, 100-customer instances; real
  academic benchmark, full set of 56 instances, ~1 MB)
- **Status:** working showcase on the standard platform (flagships: 01 and 07)
- **Runtime:** the hand-written heuristics solve all 56 instances in seconds;
  the full solve stage takes **~15 min** because the ALNS-hinted CP-SAT
  cross-check arm spends its 10 s/instance budget on every instance

## Problem

A fleet of identical vehicles leaves a central depot, must serve every customer
exactly once within its time window `[ready, due]`, respects vehicle capacity,
and returns to the depot. Objective: minimize total travel distance. Solomon's
instances are the canonical VRPTW benchmark; each 100-customer file pins the
coordinates, demand, time window and service time of every customer plus the
fleet capacity, and published best-known solutions provide fleet-first
references for distance and vehicle-count gaps.

This project answers a question every optimization engagement starts with:
*how close do classical construction + improvement heuristics get to the best
known solutions, how fast, and at what code complexity?*

## Design summary

See [DESIGN.md](DESIGN.md) for the full requirements/options/decision record.

- `config.py`: `VRPConfig` (settings, instance list, 2-opt iteration cap).
- `schemas.py`: pydantic `Customer` / `Problem` / `RoutePlan`;
  `RoutePlan.validate_against` hard-gates exactly-once service and capacity.
- `parser.py`: Solomon `.txt` parser (4 header lines + `id x y demand ready
  due service` rows), tolerant of blank lines and split headers.
- `solver.py`: six deterministic solvers, Euclidean distances:
  1. `randomized`: seeded shuffle of customers packed into feasible routes
     with a return-leg repair pass; no local search. The flat feasible
     reference that makes the other solvers' improvement legible.
  2. `nearest_neighbor`: sequential NN with capacity + time-window
     feasibility checks; routes seeded by earliest due time.
  3. `clarke_wright_savings`: parallel savings with capacity and full-route
     time-window feasibility checks on every merge.
  4. `two_opt`: 2-opt on the better construction plan: intra-route segment
     reversals **and** inter-route 2-opt* tail exchanges (acceptance and
     tail-exchange parameterized); every move preserves feasibility.
  5. `alns`: adaptive large-neighborhood search (Ropke–Pisinger): destroy by
     random / worst / Shaw time-window-relatedness removal, repair by greedy
     regret-2 insertion, operator weights adapted per segment, simulated-
     annealing acceptance; starts from the tuned 2-opt plan, iteration-capped
     from config.
  6. `alns_fleet`: the identical seeded ALNS optimizing the hierarchical
     fleet-first objective instead: acceptance and incumbents score
     `distance + 10,000 × vehicles`, a per-vehicle penalty larger than any
     achievable distance gain, so one fewer vehicle always beats a shorter
     route. Labeled separately in every table and figure.
- `ortools_solver.py`: two time-bounded OR-Tools CP-SAT arms: `ortools_cp`,
  an **ALNS-hinted incumbent-improvement probe** (not an independent
  baseline: a time-bounded CP-SAT model (per-vehicle circuits over
  time-window-filtered arcs, fleet capped at the hinted fleet + slack, ALNS
  plan injected as the hint). Single worker, fixed seed, deterministic
  within the limit; when the limit expires before CP-SAT confirms a
  solution, the hinted plan is returned, so the arm never degrades the
  incumbent. On all 56 instances it ended `UNKNOWN` at the hint with no
  improvement, see the cross-check section below. And
  `ortools_cp_unhinted`, the same model at the **same wall-time budget with
  no hint and no fallback**, the honest equal-budget comparison: whatever
  it returns is entirely its own work.
- `tuning.py`: seeded random-search HPO, run twice: over the 2-opt stage
  (budget, acceptance, tail exchange, restarts; all instances) and over the
  ALNS knobs (segment length, reaction factor, init weights; 6-instance
  subset); winners persisted to `params.yaml` as `solver_best` / `alns_best`.
- `evaluate.py`: per-instance runs on all 56 Solomon instances, gap vs the
  registry table + project supplement, per-family aggregation, DQ gates,
  markdown + plotly artifacts.
- `cli.py`: typer: `download`, `solve`, `evaluate`, `all`.

## Results (real run, seed 42, all 56 Solomon instances)

Full pipeline: `uv run python -m routing_optimization.cli all` (benchmark +
both HPO searches + ALNS ≈ 2 min; the CP-SAT hinted arm adds its
10 s/instance budget, ≈ 15 min total).
Artifacts in `reports/` (see `reports/results.md`, `reports/report.html`,
`reports/metrics.json`).

Mean over all 56 instances (`reports/metrics.json`), the solver ladder.
**ALNS wins 52 of 56 instances on distance** (fleet-first `alns_fleet` takes the
other 4; the vehicle-first convention is reported below) at a mean distance gap
of **4.23 %** to the published best-known solutions, 95 % bootstrap CI over the
56 instances **[3.22 %, 5.28 %]** (2,000 seeded resamples, `metrics.json:intervals`).
**Two gaps are reported**: distance gap % and vehicle-count delta (veh Δ) vs
the published best-known solutions. Solomon's references optimize **vehicles
first**; the main ALNS arm minimizes distance. Switching ALNS to the
vehicles-first `alns_fleet` objective trims the delta only from **+3.73** to
**+3.66**, so most of the fleet gap is a search limit, not a convention.

| solver | mean distance gap | mean distance | mean vehicles | mean veh Δ | mean runtime |
|---|---|---|---|---|---|
| randomized (feasible floor) | 316.95 % | 3868.55 | 18.3 | +11.09 | 0.6 ms |
| nearest_neighbor | 71.64 % | 1694.18 | 14.0 | +6.75 | 1.1 ms |
| clarke_wright | 18.31 % | 1200.06 | 13.0 | +5.79 | 3.2 ms |
| two_opt (untuned) | 13.75 % | 1158.34 | 13.0 | +5.79 | 4.1 ms |
| two_opt_tuned (HPO) | 13.63 % | 1156.92 | 13.0 | +5.79 | 9.2 ms |
| **alns (HPO-tuned)** | **4.23 %** | **1062.02** | **11.0** | **+3.73** | 1.15 s |
| **alns_fleet (vehicles-first)** | **4.30 %** | 1062.23 | **10.9** | **+3.66** | 1.14 s |
| ortools_cp (ALNS-hinted, 10 s/instance) | 4.23 % | 1062.02 | 11.0 | +3.73 | 12.0 s |
| ortools_cp_unhinted (10 s/instance) | no feasible plan on any of the 56 | — | — | — | 13.1 s |

Runtimes are wall-clock on a shared, load-sensitive machine, so the seconds
are context rather than a stable hardware benchmark. Distances and gaps are
seeded and deterministic. The `ortools_cp` arm is **ALNS-hinted; not
independent of ALNS**, it starts from the ALNS plan and returns it unchanged
on timeout, so it cannot rank ALNS against a from-scratch solver (the unhinted
arm below is that test). The unhinted arm's verdict is a status,
not a gap: `UNKNOWN` on all 56 instances means CP-SAT produced no feasible
plan within the budget, so there is no distance to report.

Per-family mean distance gap / mean vehicle delta (figure `family_gap`, now a
two-panel view of both criteria):

| family | instances | two_opt_tuned | alns |
|---|---|---|---|
| C1 | 9 | 18.62 % / +3.44 | 4.48 % / +1.00 |
| C2 | 8 | 21.48 % / +2.50 | 6.50 % / +1.00 |
| R1 | 12 | 14.95 % / +6.92 | 4.10 % / +3.42 |
| R2 | 11 | 7.28 % / +7.64 | 3.04 % / +6.73 |
| RC1 | 8 | 13.29 % / +5.88 | 4.75 % / +2.88 |
| RC2 | 8 | 7.23 % / +7.38 | 3.00 % / +6.75 |

Ranking under the two conventions (instances won, intra-ladder):

- **Distance-only**: ALNS wins 52/56; the fleet-first run (`alns_fleet`) wins
  the other 4, a different search path under the hierarchical objective
  occasionally lands in a better-distance optimum.
- **Vehicles-first (benchmark convention)**: ALNS wins 38/56, `alns_fleet`
  5/56, `nearest_neighbor` "wins" 10 and `randomized` 3 by using fewer
  vehicles at far worse distance. Distance-only comparison flatters; the
  vehicle column is the honest one for fleet planning.
- **Vs the published references**: no run of any solver uses fewer vehicles
  than best-known (best is ALNS at +3.73 mean); the vehicle gap is largest
  exactly where the references' hierarchical objective bites hardest
  (R2/RC2, +6–8 vehicles). Both directions of the comparison are reported
  wherever they occur.

## Cross-check: ALNS-hinted OR-Tools CP-SAT (ortools_cp)

The ladder's top run is cross-checked against Google's CP-SAT solver
(`ortools_solver.py`): a classic VRPTW model, one circuit per vehicle over
time-window-filtered travel arcs, time and capacity propagated along arcs, the
ALNS plan injected as the solution hint, run single-worker with a fixed seed
for a **10 s wall-time budget per instance** (vs ALNS's measured ~1.1 s).

What this arm is and is not: it is an **incumbent-improvement probe and
small-scale verifier**, not an independent baseline. Because the ALNS plan is
injected as the hint and returned unchanged on timeout, the arm cannot rank
ALNS against a solver that starts from scratch. The separate unhinted arm below
provides the cold-start check.

Verdict, honestly stated:

- **CP-SAT does not improve the ALNS incumbent anywhere on the 100-customer
  benchmark.** On all 56 instances it ended its budget at `UNKNOWN` and returned
  the ALNS plan unchanged: identical distances and vehicle counts. Measured mean
  runtime is 12.0 s for this arm versus ~1.1 s for ALNS. This is a recorded probe
  result, not evidence of a general exact-solver speedup or a proof of incumbent
  quality.
- **The unhinted equal-budget arm supplies the cold-start result.** Same model,
  same 10 s/instance, no hint, no fallback: status UNKNOWN on all 56 instances,
  with no feasible plan. The hinted tie therefore depends on its head start;
  the cold-start arm does not establish a general solver ordering beyond these
  instances and budgets.
- **CP-SAT probe is a cross-check, not an independent baseline.** Hinted
  CP-SAT returns UNKNOWN (no optimality proof) on all 56 100-customer
  instances; unhinted CP-SAT finds no feasible plan on any instance.
- Every returned plan re-passes the `RoutePlan` hard gate (`_finish`).

Key findings:

- **ALNS closes the gap**: 13.63 % → **4.23 %** mean gap (−9.4 points, −69 %
  of the remaining tuned-2-opt distance-to-best-known), winning on **52/56**
  instances (the fleet-first twin wins the other 4), in ~1 s/instance. Chosen
  by the seeded knob search (12 trials on a 6-instance subset): segment 100,
  reaction 0.5, uniform init weights, persisted to `params.yaml` as
  `alns_best`.
- **Fleet-first is nearly free:** `alns_fleet` (hierarchical objective via a
  10,000/vehicle search penalty) trades +0.07 pp mean gap (4.30 % vs 4.23 %)
  for −0.07 mean vehicles (+3.66 vs +3.73) and wins 5/56 under the benchmark
  convention, the vehicle/distance trade moves at less than a tenth of a
  point of gap, in the direction a fleet client would pick.
- **Constraint-aware construction remains the first big lever** (randomized →
  savings −68 % of baseline distance); the metaheuristic is the second.
- **Single digits on every family**; best on wide-window R2/RC2 (~3 %).
  Honest residuals: C2 6.50 % (wide horizon, few-vehicle best-known reference —
  destroy size 10 under-diversifies there), C103 11.67 % / C203 19.48 % (tight
  chains that resist q-customer destroy/repair).
- **Negative gaps are real and reported**: ALNS lands *below* the published
  reference on 5 instances, or 6 including `alns_fleet` (RC202: ALNS −3.85 %,
  fleet variant −5.79 %; RC105 −2.78 %). The SINTEF
  table mixes conventions (hierarchical vehicle-first objective, double
  precision, some values flagged as rounding artifacts), our plain-distance,
  full-precision solutions legitimately undercut a few references.
- Earlier honest negatives stand: randomized restarts never pay (two-opt HPO
  chose k=1), and 2-opt budgets saturate (≤ ~20 accepted moves).

Why the improvement happens, in measured deltas:

- **randomized → clarke_wright: −68 % of baseline distance.** Feasible routes
  are easy; savings builds them around shared depot legs and joint time-window
  feasibility instead of a random permutation.
- **clarke_wright → two_opt (−3.7 %) → two_opt_tuned (−0.45 %)**: local
  polish inside one route topology.
- **→ alns: another −69 % of the remaining distance-to-best-known.** 2-opt only
  reorders or swaps pieces of existing routes; it cannot move a customer to a
  different route. ALNS's destroy (random / worst / Shaw time-window
  relatedness removal) + regret-2 repair re-sequences customers *across*
  routes, exactly the neighborhood the gap lived in.

Honest caveats: the 25-vehicle fleet limit is not enforced. Some baseline plans
exceed it (randomized uses 27 on C101; Clarke-Wright uses 31 on R101). Capacity
and time-window feasibility still hold, and the vehicle count flags where a
construction heuristic fragments.

Figures (`reports/figures/`, HTML + JSON for the showcase API):

- `eda_instance_map`: C101 customer scatter colored by time-window tightness
  (window width = due − ready); the depot is the star marker.
- `gap_pct`: gap-% distribution per solver (median, IQR, and instance outliers).
- `family_gap`: mean gap per Solomon family per solver; baselines greyed,
  ALNS promoted.
- `solver_profile`: route-distance distribution per solver (log scale) with
  baselines greyed and ALNS promoted.
- `convergence_C101` / `convergence_RC105`: 2-opt descent, tuned vs untuned.
- `alns_convergence_C101` / `alns_convergence_RC105`, two-panel ALNS traces:
  best distance vs iteration at 6 checkpoints (top) and destroy-operator
  weights per adapted segment (bottom).
- `pareto_gap_runtime`: mean-runtime vs mean-gap scatter across all eight
  ladder solvers (log-x), annotated with the mean vehicle-count delta.
  (The unhinted CP-SAT arm has no point to plot: no feasible plan on any
  instance.)
- `route_map_C101`: best C101 plan (ALNS: 11 vehicles, 860.21, gap 3.77 %).
- `route_map_C101_before_after.svg`: static two-panel C101 map (committed
  copy in `docs/assets/projects/06-routing-optimization/`): the improvement
  heuristic before/after. Left: HPO-tuned 2-opt on the Clarke–Wright plan
  (15 routes, 1046.53, regenerated deterministically, matches the committed
  `two_opt_tuned` distance); right: the committed ALNS plan (11 routes,
  860.21). Both verified capacity- and time-window-feasible by the project
  validator. Embedded in the docs case study
  (`docs/projects/06-routing-optimization.md`).
- `runtime`: solver-runtime distribution per instance (log scale).
- `frontier_gap_time`: median and mean anytime gap at fixed wall-clock budgets
  for ALNS and cold-start, single-worker CP-SAT from the committed frontier run.

## Limits

The [SINTEF references](https://www.sintef.no/projectweb/top/vrptw/100-customers/)
rank fewest vehicles first, then distance. Separately,
[Pecin et al. (2017)](https://doi.org/10.1287/ijoc.2016.0744) proved optimal
total-distance solutions for all 56 instances; the two objectives are not
directly comparable. The search trades fleet for distance: +3.73 mean vehicles
vs best-known.

Hybrid genetic search (HGS) is the practical state of the art, and
[PyVRP](https://arxiv.org/abs/2403.13795) implements the algorithm that won the
2021 DIMACS VRPTW challenge. Neither HGS nor PyVRP was run here.

Small-case CP-SAT optimality statuses are not committed, so no small-case
optimality proof is claimed here. The hinted CP-SAT cross-check could not
improve any incumbent, so the ladder is honest about what it checks (capacity
and time-window feasibility, not the 25-vehicle limit) and what it does not
establish (committed optimality proofs). Across five ALNS seeds (42–46,
`reports/multiseed_alns.json`), mean distance gap is 4.34% ± 0.31% (range
4.08%–4.86%; seed 42 is 4.23%) and mean fleet size is 10.97 ± 0.09 vehicles,
confirming seed-to-seed stability alongside the 56-instance bootstrap interval.

## Reproduce

```bash
cd projects/06-routing-optimization
uv run python -m routing_optimization.cli all       # download + solve + evaluate
# or staged:
dvc repro projects/06-routing-optimization/dvc.yaml
# or individually:
uv run python -m routing_optimization.cli download  # fetch Solomon archive -> data/raw
uv run python -m routing_optimization.cli solve     # -> reports/solutions.json, reports/dq.md
uv run python -m routing_optimization.cli evaluate  # -> reports/{results.md,metrics.json,report.html,figures/}
```

Tests (offline, hypothesis property tests included):

```bash
uv run pytest projects/06-routing-optimization -q
```

## Common errors

| symptom | cause | fix |
|---|---|---|
| `solve` or `evaluate` reports no instances | the Solomon archive has not been downloaded — `solve`/`evaluate` do not fetch | run `uv run python -m routing_optimization.cli download` first (checksum-pinned, idempotent), or use `cli all` which downloads as its first step |

## What this demonstrates for a client

- **Feasibility first:** every solution is machine-checked (exactly-once
  service, capacity, time windows) before it is reported, optimization results
  you can ship to dispatch without a manual audit.
- **Honest benchmarking:** gaps are computed against published best-known
  values on standard instances, so quality claims are verifiable and
  comparable to literature.
- **Speed-to-value:** the hand-written ladder solves the whole benchmark in
  seconds; a transparent heuristic baseline is available in minutes, not
  weeks, and marks the improvement a metaheuristic must justify.
- **Reproducibility:** pinned data snapshot (sha256 dataset card), DVC stages,
  deterministic seeded solvers, DQ gates that halt the pipeline.

Larger Gehring–Homberger 200–1000 customer instances and a solver-as-a-service
endpoint remain engagement-dependent extensions.

## Figures

| figure | file |
|---|---|
| alns convergence C101 | [reports/figures/alns_convergence_C101.html](reports/figures/alns_convergence_C101.html) |
| alns convergence RC105 | [reports/figures/alns_convergence_RC105.html](reports/figures/alns_convergence_RC105.html) |
| convergence C101 | [reports/figures/convergence_C101.html](reports/figures/convergence_C101.html) |
| convergence RC105 | [reports/figures/convergence_RC105.html](reports/figures/convergence_RC105.html) |
| eda instance map | [reports/figures/eda_instance_map.html](reports/figures/eda_instance_map.html) |
| family gap | [reports/figures/family_gap.html](reports/figures/family_gap.html) |
| frontier gap time | [reports/figures/frontier_gap_time.html](reports/figures/frontier_gap_time.html) |
| gap pct | [reports/figures/gap_pct.html](reports/figures/gap_pct.html) |
| pareto gap runtime | [reports/figures/pareto_gap_runtime.html](reports/figures/pareto_gap_runtime.html) |
| route map C101 | [reports/figures/route_map_C101.html](reports/figures/route_map_C101.html) |
| runtime | [reports/figures/runtime.html](reports/figures/runtime.html) |
| solver profile | [reports/figures/solver_profile.html](reports/figures/solver_profile.html) |

