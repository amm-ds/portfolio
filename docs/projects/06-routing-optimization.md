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
