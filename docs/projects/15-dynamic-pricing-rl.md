# 15 · Dynamic Pricing with RL

**Domain:** reinforcement learning & pricing simulation ·
**Data:** 600 M5 store-item series with an explicit elasticity assumption ·
**Status:** working showcase; pre-registered primary hypothesis failed —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl/DESIGN.md) ·
[Dataset card](../data-registry/m5-nixtla-mirror.md)

> Masked PPO for constrained pricing on 600 M5-calibrated series reaches 0.5120 sealed mean profit, but trails tuned static B1 by -1.86% (paired 95% CI [-0.0114, -0.0080]); zero violations across all executable policies.

**TL;DR:** a learned pricing policy can be competent without being the best
choice. Masked PPO beats the reference, markdown, and adaptive Thompson
baselines, but loses to the validation-selected static 1.30× rule. The sealed
result is reported as a P1 failure; P2 passes because every executable policy
has zero violations on all 1,000 test episodes. These are simulator results,
not observed retail revenue.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl)

## Experiment design

The environment runs 91-day episodes with a seven-step price ladder, a
seven-day cooldown, inventory limits, and common random demand streams. M5
calibrates demand scale, weekday seasonality, negative-binomial dispersion, and
reference price from 600 series. Item-level splitting yields 140/30/30
train/validation/test items with seed 42.

M5 does not identify causal elasticity. The simulator instead declares a
truncated normal prior with mean -2.5 and standard deviation 0.8, anchored to
Bijmolt et al. (2005), plus stress means -1.5 and -3.5. No reference-price or
substitution effects are modelled.

![Distributions of recent demand, dispersion, and modal reference price for 600 M5-calibrated series.](../assets/projects/15-dynamic-pricing-rl/calibration_overview.png){ width="100%" }

Three PPO seeds each requested 3,000,000 steps through SubprocVecEnv(8). A
custom encoder combines two convolution layers over 14 days of price/demand
history with current inventory and time features. Seed 1 wins validation at
0.514370 mean normalised profit; only that checkpoint is retained. B1 was tuned
on 2,000 train episodes and locked as comparator on 300 validation episodes
before PPO selection. B1's train grid rises at every step and 1.30× is the top
ladder price, so the cap binds. B2's tuned optimum (20% behind, 5% ahead) also
sits at a grid corner, so B2 may be under-tuned. UB sits only 1.42% above B1 (0.5291 versus
0.5217), so P1's +1.0% bar required RL to capture about 70% of the remaining
headroom. B1 also beat the learner on validation (0.5225 against seed 1's
0.5144, from `reports/baselines_val.json` and `reports/ppo_val.json`), so the
test loss was visible before the sealed read. The story quotes the
action-mask implementation from `src/dynamic_pricing/env.py:183-197`.

## Sealed results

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

![Sealed mean normalised profit with episode-bootstrap intervals; RL remains behind B1.](../assets/projects/15-dynamic-pricing-rl/profit_vs_baselines.png){ width="100%" }

P1 requires at least +1.0% relative lift over B1 and a paired 95% bootstrap CI
above zero. Measured lift is **-1.86%**; the paired difference is -0.009696
with CI [-0.011437, -0.007998], using 2,000 resamples and seed 42. **P1 fails.**
All executable policies have zero test violations, so **P2 passes**. RL beats
B0 by 24.72%, B2 by 28.69%, and B3 by 1.82%, but those secondary comparisons
do not change the primary verdict.

The paired gap breaks down by demand sensitivity (`gap_by_slice` in
`reports/gap_by_slice.json`, computed by `src/dynamic_pricing/analyse_gap_by_slice.py`).
This slice analysis was computed after the sealed read, is post-hoc, and its
intervals are uncorrected for multiple comparisons. From least to most
price-sensitive (|epsilon| terciles, cuts 2.178 and 2.878), the mean RL - B1
gap is -0.0174 [-0.0205, -0.0143], -0.0105 [-0.0138, -0.0073], and -0.0012
[-0.0033, +0.0010]. The RL - B1 gap is **not distinguishable from zero in the
most-sensitive third** because that CI includes zero; the other two intervals
are negative.
RL wins 35.1% of the 1,000 paired episodes. By stock pressure rho, the mean gap
is -0.0082 [-0.0107, -0.0055] at 0.7, -0.0107 [-0.0137, -0.0080] at 1.0, and
-0.0102 [-0.0139, -0.0070] at 1.3. Resampling the primary
paired contrast keeps the learner behind in all 2,000 resamples (seed 42),
separately from these post-hoc slices.

![Post-hoc paired RL minus B1 gap by elasticity tercile and stock-pressure bucket with 95% episode-bootstrap intervals.](../assets/projects/15-dynamic-pricing-rl/gap_by_slice.png){ width="100%" }

![B1 and RL price paths for three fixed-seed sealed test episodes, each covering 91 days.](../assets/projects/15-dynamic-pricing-rl/price_traces.png){ width="100%" }

The bound view makes the remaining gap concrete: RL reaches 96.76% of the fluid
upper bound overall and B1 reaches 98.60%. UB bounds expected profit rather than
individual stochastic episodes (B1 exceeds UB on 350 of 1,000 test episodes), so
bound share is meaningful only as a ratio of means. Under stress means -1.5 and -3.5, RL
trails B1 by 3.52% and 0.40%, while beating B3 by 1.75% and 1.34%. Stress and
bound share are P3 context only.

![Fluid-bound attainment by inventory pressure for every policy.](../assets/projects/15-dynamic-pricing-rl/bound_share_by_rho.png){ width="100%" }

## Limits and next step

The learned policy should not be deployed from this evidence. B1 climbs from
1.10× to 1.30× over the first 14 days, then holds 1.30× for the rest of the
episode, capturing margin under the assumed demand response, while PPO's
adaptive paths do not outperform it. Gallego and van Ryzin
([1994](https://doi.org/10.1287/mnsc.40.8.999)) establish conditions where a
fixed price is asymptotically optimal under known stochastic demand and finite
inventory, explaining why this strong fixed rule is hard to beat. Results cover only this simulator: elasticity is not
causal M5 elasticity, no real prices changed, and customer memory and product
substitution are absent. Test-set seed variance is not measured; on validation
the three seeds span 0.5125–0.5144, all below B1's 0.5225, and only seed 1's
checkpoint was retained. No matched external benchmark exists: published
RL-pricing studies compare PPO mainly with dynamic programming or heuristic
policies ([Nomura et al., 2025](https://www.mdpi.com/2076-3417/15/5/2421);
[Jiang et al., 2024](https://arxiv.org/abs/2403.00318)), not with a tuned static
price under matched constraints. Future mechanisms need development-split work followed
by a fresh sealed protocol; the consumed test sets cannot become tuning data.

## Artifacts and reproduction

- Sealed metrics & gap-by-slice analysis: `reports/metrics.json`, `reports/gap_by_slice.json`, `reports/sealed_access.json`, and `reports/figures/gap_by_slice.{html,json}`.
- Reproduce offline tests: `OMP_NUM_THREADS=1 uv run pytest -o addopts="" projects/15-dynamic-pricing-rl/tests`.
