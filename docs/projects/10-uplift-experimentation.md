# 10 · Retention Uplift & Experimentation

**Domain:** Decision Science · **Data:** Hillstrom email marketing
(MineThatData, ~64k customers, sha256-pinned from Kevin Hillstrom's MineThatData site) ·
**Status:** working showcase on the standard platform

> At one cent per email, mailing every customer beat every targeting model I
> built. With a 25% send budget, uplift targeting still beat random sends on
> 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in
> sample-scale revenue minus send cost.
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

At one cent per email, mailing every customer beats any model I built. That is
an awkward finding for a project about choosing who gets an email, and it is
the most useful thing the project found.

In March 2008 a retailer split 64,000 customers at random between a men's
merchandise email, a women's email and no email. Because chance decided who got
what, the gap between the groups is what the email caused, and a model that
ranks customers by that gap (their uplift) can be judged against real outcomes
rather than against its own predictions. I work mainly on the men's email
against no email, 42,613 customers.

Before any model, I validate the pinned snapshot and check that the groups are
balanced, then read the campaign effect as a plain difference in means:
conversion rises by 0.68 percentage points, with a standard error of 0.09. I
test whether CUPED with prior-year spend sharpens that read, and it barely
does: it removes 0.08% of conversion variance and 0.52% of visit variance. A
power analysis shows the read needs 3,063 customers per arm at 5% significance
and 80% power, against 21,306 available.

I then rank customers three ways: a response model of who will buy, which is
what most campaign scoring does, and a T-learner and an X-learner that estimate
what the email adds, all hand-rolled on scikit-learn with five-fold cross-fitted
scores. I judge each ranking by its Qini curve and by revenue minus send cost
under a documented cost model: $114 of revenue per extra conversion, the
measured mean spend of converters, and $0.01 per email. The snapshot has no
product costs, so this is revenue, not margin. Every learned policy carries a
paired-bootstrap 95% interval from 1,000 resamples of the out-of-fold scores,
with one shared resample per replication, and a cost sweep finds the send cost
at which targeting beats mailing everyone.

## Key results (out-of-fold, seed 42)

Targeting beat random, and mailing everyone beat targeting. At a 25% send
budget the T-learner's top quarter beats a random quarter by **+$2,812
(+70%)**, paired 95% CI [+$718, +$4,767]. Mailing all 42,613 customers earns
$16,103, and the T-learner's paired gap to full mail is −$9,265
[−$13,125, −$5,808]. Three behaviours sit behind those two numbers:

- **The win over random is concentration.** Among customers who got the email,
  the top quarter of the ranked list (10,653 customers) holds about 61 of the
  ~145 measured incremental conversions, where a random quarter holds about 36.
- **Price decides.** At one cent a send, every extra buyer further down the list
  is worth more than the postage. Above ≈$0.30 per email the top quarter beats
  mailing everyone.
- **The learners do not separate.** Every paired Qini difference spans zero. On
  money at the budget the T-learner beats the response model narrowly, but its
  edge over the X-learner, [−$222, +$4,366], spans zero.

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

The X-learner row predates the switch to the known 1:1 design propensity. The
current committed values are 5.70 [−5.71, 17.32] Qini, $4,554
[$2,203, $7,297] at the 25% budget, and +$529 over random.

The Qini curves show the response model and the T-learner both well above
random, with bands that overlap each other.

![The response model posts the highest Qini area but the paired difference CI spans zero, the curve-area ranking is not established while T-learner's value advantage is.](../assets/projects/10-uplift-experimentation/qini_curves.png){ width="100%" }

The table's Qini intervals come from resampling the two-arm Mens-versus-control
frame. The per-arm AUUC read resamples all three arms together, and the same
Mens score of 12.03 then gets [−0.47, 24.21] instead of [0.77, 24.39]; Womens is
3.37 [−6.78, 13.75]. Both per-arm intervals span zero, so neither per-arm
ranking is established, and the Mens ranking's lower bound sits near zero under
either scheme. The primary T-learner-minus-random policy-value interval at the
25% budget is [+$718, +$4,767]
(`analysis.ci.t_learner_vs_random.profit_at_budget_diff_ci`); it is not
interchangeable with these AUUC intervals.

The value frontier shows mailing everyone on top at one cent, and the
T-learner leading inside the 25% budget.

![Top-25% T-learner targeting beats random by +$2,812 (+70%) at equal budget while mail-everyone still maximizes revenue minus send cost at $0.01/email.](../assets/projects/10-uplift-experimentation/profit_frontier.png){ width="100%" }

The decile check shows how coarse the ranking is: the order roughly holds, but
the top decile's predicted lift is about 2.25× its measured lift.

![Predicted versus empirical uplift by decile: the ordering is coarse and the top decile over-predicts by about 2.25×.](../assets/projects/10-uplift-experimentation/uplift_by_decile.png){ width="100%" }

The ranking verdict depends on which number you ask. The response model posts
the highest Qini area, but the paired Qini difference (response − T) of
[−8.18, 9.52] spans zero, so the curve-area ranking is not established. On
money the paired difference is [−$3,617, −$48], entirely below zero, so the
T-learner's value advantage over the response model is established. The policy
is chosen on the money, under a rule fixed in advance; the curve explains why.

The cost sweep shows where targeting starts to pay as each send gets dearer.

![Above ≈$0.30/email the top-25% T-learner policy beats mail-everyone, $1,618 vs −$4,777 at $0.50, the break-even where targeting is the difference between a net gain and a net loss.](../assets/projects/10-uplift-experimentation/cost_sensitivity.png){ width="100%" }

The value-maximizing share drops below full mail by ≈$0.20 per email, and above
≈$0.30 (analytic break-even c\* ≈ $0.2999) the top-25% policy beats mailing
everyone, $1,618 against −$4,777 at $0.50. That is the list-wear regime, where
targeting is the difference between a net gain and a net loss.

**Scale.** Every two-arm dollar above is sample-scale. Only half the customers
in the comparison were emailed, so two-arm `inc(f)` counts incremental
conversions among the treated half of each slice (`≈ f·N/2`), while send cost
is charged on all `f·N` rows (`qini.py:6-18, :93`). That understates the revenue
of a real send by about half. The population-scale sweep, which doubles the
lift so revenue and cost cover the same customers
(`analysis.cost_sensitivity.population_scale`, scale factor 2.0), keeps mailing
everyone on top at $0.01 and moves the break-even to about $0.60 ($0.5998). It
carries no intervals, so this page quotes sample-scale dollars, and neither
scale is compared directly with the multi-arm DR block.

CUPED: ATE unchanged (+0.00680 vs +0.00681), unbiased by construction;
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

This is one 2008 campaign. The $114 conversion value is revenue, not margin,
and contact fatigue is not priced. Two-arm dollars and the ≈$0.30 break-even are
sample-scale; the population-scale break-even is about $0.60 and has no
interval. Bootstrap intervals hold the fitted models and rules fixed, omitting
model-refit uncertainty. No learner ranking is established: every paired Qini
difference and both per-arm AUUC intervals span zero. The planning layer's
predicted spread is 3–4× too wide, and its dollars are model-estimated rather
than observed. Best-arm targeting beats random, but its advantage over
single-arm Mens is not established.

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
  two-arm paired bootstrap intervals, `analysis.cost_sensitivity.population_scale`
  with the population-scale sweep, `multi_arm` block with its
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
