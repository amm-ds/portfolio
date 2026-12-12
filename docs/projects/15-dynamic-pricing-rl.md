# 15 · Dynamic Pricing with RL

**Domain:** reinforcement learning & pricing simulation ·
**Data:** 600 M5 store-item series with an explicit elasticity assumption ·
**Status:** working showcase; pre-registered primary hypothesis failed —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl/DESIGN.md) ·
[Dataset card](../data-registry/m5-nixtla-mirror.md)

> A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price.

The learned pricing policy lost. I gave a reinforcement-learning agent 91 days
to price each product in a shop simulator calibrated from Walmart's M5 sales
data, under hard rules: one price step at a time, at most one change a week,
and no selling stock it did not have. It learned well enough to beat the
reference, markdown and adaptive Thompson baselines. It did not beat a fixed
rule that walks the price up to the top of the ladder, 1.30×, and holds it there.

The primary test fails: on 1,000 sealed test episodes the learner trails that
fixed rule. The safety gate passes: every executable policy finished every test
episode with zero rule violations. These are simulator results, and the top
price wins under a shopper response to price that I assumed rather than
measured. I would not deploy the learner; what I would keep is the test bench
that made the loss impossible to miss.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl)

## Experiment design

The environment runs 91-day episodes on a seven-step price ladder from 0.70×
to 1.30×, with one-step moves, a seven-day cooldown, inventory limits, and
common random demand streams, so every policy faces the same draws. Action
masks remove illegal moves during both learning and prediction, and violations
are counted outside the reward. I calibrated demand scale, weekday seasonality,
negative-binomial dispersion, and reference price from 600 M5 series, read
from three files pinned by project 02. Item-level splitting yields 140/30/30
train/validation/test items with seed 42, so no product appears in two splits.

M5 does not identify causal elasticity: it records what sold at the prices
Walmart chose. The simulator instead declares a truncated normal prior with
mean -2.5 and standard deviation 0.8, anchored to Bijmolt et al. (2005), plus
stress means -1.5 and -3.5. No reference-price or substitution effects are
modelled.

The calibrated panel has long tails: a typical series sells about 7 units a
day and the busiest about 97. I kept the tails rather than trimming them.

![Distributions of recent demand, dispersion, and modal reference price for 600 M5-calibrated series.](../assets/projects/15-dynamic-pricing-rl/calibration_overview.png){ width="100%" }

I trained three PPO seeds of 3,000,000 requested steps each through
SubprocVecEnv(8). A custom encoder combines two convolution layers over 14 days
of price/demand history with current inventory and time features. Seed 1 wins
validation at 0.514370 mean normalised profit; only that checkpoint is
retained. I tuned B1 on 2,000 train episodes and locked it as comparator on 300
validation episodes before PPO selection.

Tuning gave the first warning. B1's train grid rises at every step and 1.30× is
the top ladder price, so the cap binds. B2's tuned optimum (20% behind, 5%
ahead) also sits at a grid corner, so B2 may be under-tuned. UB sits only 1.42%
above B1 (0.5291 versus 0.5217), so P1's +1.0% bar required RL to capture about
70% of the remaining headroom. B1 also beat the learner on validation (0.5225
against seed 1's 0.5144, from `reports/baselines_val.json` and
`reports/ppo_val.json`), so the test loss was visible before the sealed read.
The story quotes the action-mask implementation from
`src/dynamic_pricing/env.py:183-197`.

## Sealed results

The learner lost to the simplest strong rule I tested. B1 steps the price up
once a week, from 1.10× on the first day to 1.30× on day 14, the top of the
ladder, and holds it for the rest of the episode. That rule wins because of
what the simulator assumes: under the elasticity prior, the margin a higher
price adds outweighs the sales it loses all the way to the cap.

One invocation evaluated B0–B3, selected masked PPO seed 1, and the relaxed
fluid upper bound on 1,000 test specs and two 500-spec stress sets. The access
log contains exactly one read per set; the evaluator permanently refuses a
second read. Verdicts are code-computed from the frozen pre-registration.

| Policy | Mean normalised profit | 95% mean CI | Bound share | Violations |
|---|---:|---:|---:|---:|
| B0 reference | 0.4105 | [0.4052, 0.4160] | 77.59% | 0 |
| B1 static 1.30× | **0.5217** | [0.5160, 0.5277] | **98.60%** | 0 |
| B2 markdown | 0.3978 | [0.3933, 0.4022] | 75.19% | 0 |
| B3 Thompson | 0.5028 | [0.4970, 0.5090] | 95.03% | 0 |
| RL masked PPO | 0.5120 | [0.5065, 0.5177] | 96.76% | 0 |
| UB — expected-profit bound | 0.5291 | [0.5237, 0.5348] | 100.00% | n/a |

The profit chart shows each policy's own interval. RL's and B1's overlap, but
because both faced the same demand draws, the paired comparison below separates
them.

![Sealed mean normalised profit with episode-bootstrap intervals; RL remains behind B1.](../assets/projects/15-dynamic-pricing-rl/profit_vs_baselines.png){ width="100%" }

P1 requires at least +1.0% relative lift over B1 and a paired 95% bootstrap CI
above zero. Measured lift is **-1.86%**; the paired difference is -0.009696
with CI [-0.011437, -0.007998], using 2,000 resamples and seed 42, and all
2,000 resamples fall below zero. **P1 fails.** All executable policies have
zero test violations, so **P2 passes**. RL beats B0 by 24.72%, B2 by 28.69%,
and B3 by 1.82%, but those secondary comparisons do not change the primary
verdict.

The stress tests point the same way as the elasticity explanation. Under stress
means -1.5 and -3.5, RL trails B1 by 3.52% and 0.40%, while beating B3 by 1.75%
and 1.34%: the less price-sensitive the assumed shoppers, the more the fixed
top price is worth.

After the sealed read, I broke the paired gap down by demand sensitivity
(`gap_by_slice` in `reports/gap_by_slice.json`, computed by
`src/dynamic_pricing/analyse_gap_by_slice.py`). This slice analysis is
post-hoc, and its intervals are uncorrected for multiple comparisons. From
least to most price-sensitive (|epsilon| terciles, cuts 2.178 and 2.878), the
mean RL - B1 gap is -0.0174 [-0.0205, -0.0143], -0.0105 [-0.0138, -0.0073], and
-0.0012 [-0.0033, +0.0010]. The RL - B1 gap is **not distinguishable from zero
in the most-sensitive third** because that CI includes zero; the other two
intervals are negative. RL wins 35.1% of the 1,000 paired episodes. By stock
pressure rho, the mean gap is -0.0082 [-0.0107, -0.0055] at 0.7, -0.0107
[-0.0137, -0.0080] at 1.0, and -0.0102 [-0.0139, -0.0070] at 1.3.

The slice chart shows the gap shrinking toward zero as shoppers become more
price-sensitive, and staying negative at every stock level.

![Post-hoc paired RL minus B1 gap by elasticity tercile and stock-pressure bucket with 95% episode-bootstrap intervals.](../assets/projects/15-dynamic-pricing-rl/gap_by_slice.png){ width="100%" }

The three traced episodes, 89, 654 and 773, were drawn by a fixed seed before
any outcome was seen and traced during the single sealed pass. In all three,
RL copies B1's opening climb within a few days, then mostly steps between 1.20×
and 1.30× every seven to twelve days, about as often as the cooldown allows.
Episode 773 is where that paid: RL sold 742 units to B1's 636 and finished
ahead, 0.4261 to 0.4192. In episodes 89 and 654, RL finished behind.

![B1 and RL price paths for three fixed-seed sealed test episodes, each covering 91 days.](../assets/projects/15-dynamic-pricing-rl/price_traces.png){ width="100%" }

The bound view makes the remaining gap concrete: RL reaches 96.76% of the fluid
upper bound overall and B1 reaches 98.60%. UB bounds expected profit rather than
individual stochastic episodes (B1 exceeds UB on 350 of 1,000 test episodes), so
bound share is meaningful only as a ratio of means. Stress and bound share are
P3 context only. The bound chart shows RL's share slipping slightly as stock
tightens.

![Fluid-bound attainment by inventory pressure for every policy.](../assets/projects/15-dynamic-pricing-rl/bound_share_by_rho.png){ width="100%" }

## Limits and next step

I would not deploy the learned policy from this evidence. B1 climbs from
1.10× to 1.30× over the first 14 days, then holds 1.30× for the rest of the
episode, capturing margin under the assumed demand response, while PPO's
adaptive paths do not outperform it. Gallego and van Ryzin
([1994](https://doi.org/10.1287/mnsc.40.8.999)) establish conditions where a
fixed price is asymptotically optimal under known stochastic demand and finite
inventory, explaining why this strong fixed rule is hard to beat.

- **Simulator only.** Elasticity is not causal M5 elasticity, no real prices
  changed, and customer memory and product substitution are absent.
- **One retained seed.** Test-set seed variance is not measured; on validation
  the three seeds span 0.5125–0.5144, all below B1's 0.5225, and only seed 1's
  checkpoint was retained.
- **Grid edges.** B1's optimum is the top ladder price, so the cap binds, and
  B2's optimum sits at a grid corner, so B2 may be under-tuned.
- **Post-hoc slices.** The elasticity and stock-pressure slices are post-hoc
  and uncorrected; they describe a pattern, not a pre-registered finding.
- **The bound is not a ceiling.** UB bounds expected profit, and B1 exceeds it
  on 350 of 1,000 test episodes.
- **No matched external benchmark.** Published RL-pricing studies compare PPO
  mainly with dynamic programming or heuristic policies
  ([Nomura et al., 2025](https://www.mdpi.com/2076-3417/15/5/2421);
  [Jiang et al., 2024](https://arxiv.org/abs/2403.00318)), not with a tuned
  static price under matched constraints.

Future mechanisms need development-split work followed by a fresh sealed
protocol; the consumed test sets cannot become tuning data.

## Artifacts and reproduction

- Sealed metrics & gap-by-slice analysis: `reports/metrics.json`, `reports/gap_by_slice.json`, `reports/sealed_access.json`, and `reports/figures/gap_by_slice.{html,json}`.
- Reproduce offline tests: `OMP_NUM_THREADS=1 uv run pytest -o addopts="" projects/15-dynamic-pricing-rl/tests`.
