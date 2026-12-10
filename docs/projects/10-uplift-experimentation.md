# 10 · Retention Uplift & Experimentation

**Domain:** Decision Science · **Data:** Hillstrom email marketing
(MineThatData, ~64k customers, sha256-pinned from the author's site) ·
**Status:** working showcase on the standard platform

> On 42,613 Hillstrom customers, uplift targeting beat random by +$2,812 (+70%)
> at a 25% send budget, CI [+$718, +$4,767], on two-arm sample scale. Mailing
> everyone wins at $0.01 per email; the population-scale cost grid was not computed.
>
> A marketer who mails "most likely to convert" targets sure things —
> and wastes the budget that persuadables would repay.
> Headline: on the canonical Hillstrom benchmark, the recommended top-25%
> T-learner targeting beats random by **+$2,812 (+70%)** at equal budget,
> the gain over random is established by a paired bootstrap. Its value advantage
> over a plain response model is also established (paired CI [−$3,617, −$48]
> for response − T); only the Qini-area ranking is not.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/10-uplift-experimentation)

## What it shows

Marketers deciding who gets the next send face a counterfactual
question (who buys *because of us*?) that conversion scorers cannot
answer. This project runs the full experimentation stack that turns a
randomized campaign into an operating targeting policy. On the canonical
Hillstrom benchmark (Mens E-Mail arm vs no-email control, 42,613 customers):
data-quality validation and balance checks on the pinned snapshot; the honest difference-in-means read (conversion +0.68pp,
SE 0.09pp); **CUPED** variance reduction with a strictly pre-period covariate
(measured, not assumed: 0.08% on conversion, 0.52% on visit, covariate
quality is the whole game); an **analytic power analysis** (3,063 per arm
required at alpha 0.05 / power 0.8 vs 21,306 available); and three targeting
policies, the marketing-practice **response model**, a hand-rolled **T-learner**
and **X-learner** on sklearn (5-fold cross-fitted scores, no causallib) —
judged by **Qini curves/coefficient** and by **incremental revenue minus
send cost under a documented campaign cost model** ($114 revenue per conversion =
`revenue_per_conversion`, measured mean converter spend, no COGS in the
snapshot; $0.01 per email) against random, treat-everyone, and no-campaign
baselines. Every learned policy carries a **paired-bootstrap 95% CI** (paired
row bootstrap of the out-of-fold scores, n=1000, seeded, one shared
row-resample per replication; random and treat-everyone are point baselines),
and a **cost sweep** locates the break-even send cost where targeted mail beats
mailing everyone. **Two-arm scale convention (`qini.py:6-18, :93`):** two-arm
`inc(f)` counts incremental conversions among the treated half of each slice
(`≈ f·N/2`), whereas send cost is charged on all `f·N` rows; the $0.01 verdict
holds on either scale. Public copy reports only two-arm sample-scale dollars;
population-scale values and its cost grid were not computed, so they are not
compared directly with the multi-arm DR block.

## Key results (out-of-fold, seed 42)

Qini is the curve area above random in conversion units (higher is
better); the value column is expected revenue minus send cost from mailing
the top 25% by
score under the cost model; the Δ columns are at the same 25% budget vs
random. Δ Qini in incremental conversions, Δ value in dollars, with 95%
CIs from a paired row bootstrap.

| policy | Qini [95% CI] | revenue minus send cost @ 25% budget [95% CI] | Δ Qini vs random | Δ value vs random |
|---|---|---|---|---|
| response model | 13.01 [1.83, 24.36] | $4,881 [$2,246, $7,386] | +13.01 | +$856 |
| **T-learner (recommended) ← best** | **12.03 [0.77, 24.39]** | **$6,838 [$4,430, $9,370]** | **+12.03** | **+$2,812** |
| X-learner | 5.90 [−5.45, 17.48] | $4,564 [$2,150, $7,306] | +5.90 | +$539 |
| random | 0.0 | $4,026 | — | — |
| treat-everyone | 0.0 | — (full-mail $16,103) | — | — |

![The response model posts the highest Qini area but the paired difference CI spans zero, the curve-area ranking is not established while T-learner's value advantage is.](../assets/projects/10-uplift-experimentation/qini_curves.png){ width="100%" }

The table's Qini intervals are the primary two-arm Mens-versus-control
analysis. The separate per-arm AUUC read is Mens 12.03 [−0.47, 24.21] and
Womens 3.37 [−6.78, 13.75]; both intervals span zero, so neither per-arm
ranking is established. The primary T-learner-minus-random policy-value
interval at the 25% budget is [+$718, +$4,767]
(`analysis.ci.t_learner_vs_random.profit_at_budget_diff_ci`), reported with the
headline economics below; it is not interchangeable with these AUUC intervals.

- Headline economics: at $0.01/email, **mail-everyone maximizes revenue
  minus send cost ($16,103)**. The recommended top-25% T-learner policy's value is
  **concentration**: **+$2,812 (+70%) vs random at the same budget** (~61 of
  ~145 incremental conversions from 10,653 emails).

![Top-25% T-learner targeting beats random by +$2,812 (+70%) at equal budget while mail-everyone still maximizes revenue minus send cost at $0.01/email.](../assets/projects/10-uplift-experimentation/profit_frontier.png){ width="100%" }

![Predicted versus empirical uplift by decile: the ordering is coarse and the top decile over-predicts by about 2.25×.](../assets/projects/10-uplift-experimentation/uplift_by_decile.png){ width="100%" }

- Ranking verdict, with intervals: the response model posts the highest Qini
  area but the lowest budget value; the paired Qini-difference CI
  (response − T) of [−8.18, 9.52] **spans zero, the curve-area ranking is
  NOT established**, while the paired revenue-minus-send-cost-difference CI
  [−$3,617, −$48]
  is entirely below zero. **T-learner's value advantage IS established**.
  Policy is chosen on the money; the curve explains why.
- Cost sensitivity: the value-maximizing fraction drops below full-mail by
  ≈$0.20/email; above ≈$0.30/email (analytic break-even c\* ≈ $0.2999) the
  top-25% policy beats mail-everyone, $1,618 vs −$4,777 at $0.50, the
  list-wear regime where targeting is the difference between a net gain and
  a net loss.

![Above ≈$0.30/email the top-25% T-learner policy beats mail-everyone, $1,618 vs −$4,777 at $0.50, the break-even where targeting is the difference between a net gain and a net loss.](../assets/projects/10-uplift-experimentation/cost_sensitivity.png){ width="100%" }

- CUPED: ATE unchanged (+0.00680 vs +0.00681), unbiased by construction;
  conversion variance reduction is only 0.08% because prior spend barely
  predicts a ~1% event. Predicting conversions ≠ changing them, the same
  lesson as Project 05's fairness finding.

Literature placement: [UTBoost](https://arxiv.org/abs/2312.02573) evaluates
the Womens-versus-control Hillstrom contrast (42,693 rows) with normalized
Qini, so it is context rather than a like-for-like benchmark; no UTBoost arm
was run here. [UpliftBench](https://arxiv.org/abs/2608.00915) finds no
detectable Qini alignment with effect accuracy on IHDP, and its single-model
SoloModel estimator leads on Hillstrom under its protocol. No S-learner arm
was run here, and no UpliftBench score is claimed.

## Limits

This is one 2008 campaign. The $114 conversion value is revenue, not margin.
Bootstrap intervals hold the fitted models and rules fixed, omitting model-refit
uncertainty. The planning layer's predicted spread is 3–4× too wide, and its
dollars are model-estimated rather than observed. Best-arm targeting beats
random, but its advantage over single-arm Mens is not established.

## Reproduce

```bash
uv sync --all-packages --dev
cd projects/10-uplift-experimentation
uv run python -m uplift_experimentation.cli all
```

The initial preparation fetches the checksum-pinned Hillstrom CSV; tests and
the committed-artifact decile rebuild run offline.

## Artifacts

- Figures: committed `.json` specs per figure id in `reports/figures/` (served
  to the showcase app; ids referenced from `story.yaml`; `.html` is gitignored).
  `profit_frontier` shows the committed 95% CI whisker at 25% budget from
  `analysis.ci.policies`, `uplift_by_decile` renders per-decile 95% binomial error
  bars from `analysis.deciles`, and `cost_sensitivity` shades per-cost 95%
  paired-bootstrap bands from `analysis.cost_sensitivity.rows`. Multi-arm
  revenue-minus-send-cost figures and `multi_arm` metrics use the measured
  three-arm converter mean spend (`$116.36`, vs `$114` for the primary two-arm read).
- Metrics: `reports/metrics.json` (policy ladder, `analysis.ci` with the
  two-arm paired bootstrap intervals, `multi_arm` block with its
  own `ci`; `_meta` is the provenance stamp)
  · Report: `reports/report.html` (renders the two-arm paired bootstrap intervals,
  including the headline CI [+$718, +$4,767], CUPED, power and the cost
  sweep) · Segments: `reports/segment_summary.json`
- Dataset identity: `data/dataset_contract.json` ·
  [dataset card](../data-registry/hillstrom.md)

## Links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/10-uplift-experimentation/README.md) —
  results, reproduce commands, client takeaways
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/10-uplift-experimentation/DESIGN.md) —
  meta-learner options, cost-model rationale, Qini conventions, changelog
- Story: `projects/10-uplift-experimentation/story.yaml` (8 canonical sections
  + roadmap, served by the showcase API)
- Source: `projects/10-uplift-experimentation/src/uplift_experimentation/`
