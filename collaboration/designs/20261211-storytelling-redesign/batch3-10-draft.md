# Batch 3 · 10 Retention uplift and experimentation — storytelling draft

Status: draft for the implementer to port. Designer: Claude. Date: 2026-12-12.
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` § 4 (Batch 3 → 10) and § 6, the 01 and 05 exemplars, and the committed 10 artifacts (`reports/metrics.json`, `reports/report.html`, `reports/figures/*.json`, `README.md`, `DESIGN.md`, `src/uplift_experimentation/{models,evaluate,qini}.py`, `docs/data-registry/hillstrom.md`).

Port § B verbatim to `projects/10-uplift-experimentation/story.yaml`, § C verbatim to `docs/projects/10-uplift-experimentation.md`, and § D into the two index rows. Nothing else in the repo was changed.

## A. Fact flags & notes

The rollout plan cites F-10a and F-10b in § 4, but § 6 has no rows for them. I define them below, together with two new flags (F-10c, F-10d) that I found while checking the copy against `metrics.json`. **F-10b and F-10c need an owner yes before the port, and F-10c/F-10d need a background-spec edit before the story ships (guide § 9).**

**A1. F-10a: one Mens score, two intervals. Handled in copy, no decision needed.** The Mens T-learner Qini/AUUC is 12.03 in both reads. Resampling only the two-arm frame (seed 1041, `analysis.ci.policies.t_learner.qini_ci`) gives [0.77, 24.39], which excludes zero. Resampling all three arms together (seed 2041, `multi_arm.per_arm.mens.qini_ci`) gives [−0.47, 24.21], which spans zero. The story tells this once, in `evaluation`, as "an interval also depends on what gets resampled", and reads it as "the lower bound sits near zero under either scheme". Every other mention (Limits, Exact numbers, the per-arm caption, the docs page) labels the interval with its resampling scheme. Neither interval is quoted alone without its label.

**A2. F-10b: the population-scale cost sweep *is* computed and committed. The copy says it is not. Needs an owner yes.**
- `metrics.json` → `analysis.cost_sensitivity.population_scale` has held `scale_factor` 2.0, `breakeven_cost_per_email` 0.5998 and an 8-row grid since `05ad899c` (2026-12-04). The 2026-12-09 re-review records it ("R8 closed … a population-scale cost sweep (`cost_sensitivity.population_scale`, ×2.0)"). The code is `evaluate.py:244-372` (`cost_sensitivity_read`).
- The current copy says "population-scale values were not computed" seven times in `story.yaml`, plus in `short_version`, the docs page, `README.md:75`, the root README row and the `docs/projects/index.md` row. Those statements are now false.
- History: the owner removed *derived* population figures in the 2026-12-02 closeout (`collaboration/reviews/20261202-execution-plan/close-message.md:31`), because at the time they "appear in no committed file". That reason no longer holds.
- **What the draft does:** it states the scale caveat once, fully, in `results`. Two-arm lift is counted among the emailed half of each slice while send cost is charged on all of it, so the sample-scale dollars understate a real send's revenue by about half. Rescaled, the break-even roughly doubles to about 60 cents and full mail still wins at one cent. The draft quotes sample-scale dollars because only they carry paired intervals. Limits, Exact numbers (the full population grid), the cost-sweep key concept and the docs "Scale" paragraph carry the same facts. The plan's "Targeting only wins above ~$0.30" survives, labelled as sample-scale everywhere.
- **Fallback if the owner says no:** delete the population-scale sentence in `results`, the Limits clause after "all of it.", the "Cost sweep, population scale" paragraph in Exact numbers and the second clause of the cost-sweep key concept. Do **not** restore "not computed".
- **Outside this draft's scope (one-line fixes recommended in the port commit):** `README.md:75` ("population-scale values and its cost grid were not computed") and the `DESIGN.md:49` mixed-scale paragraph.

**A3. The plan's anchor "mails 10,653 emails for ~61 of ~145 incremental conversions" is mixed-scale (part of F-10b).** The 61 is `inc(0.25)`: incremental conversions among the *treated half* of the top quarter, about 5,300 emailed customers. A real 10,653-email send would expect about twice that. I re-derived the 61 from `t_learner.profit_at_budget` as (6,838.15 + 10,653 × 0.01) / 114 = 60.9, and the random 36 the same way (36.3). The draft words it scale-free: "Among the customers who actually got the email, the top quarter … accounts for about 61 of the 145 extra purchases … where a random quarter holds about 36." The 10,653 appears only as the size of the quarter (Exact numbers, docs). The background spec's verdict node uses the mixed-scale wording; see A6.

**A4. F-10c (new): the X-learner row is stale everywhere except `metrics.json` and `report.html`. Needs an owner yes.**
- `05ad899c` switched the X-learner's combination weight from a fitted logistic propensity to the known design value g = 0.5 (`models.py:128-131`). The 2026-12-09 re-review notes it ("X-learner propensity = known design 0.5").
- Committed values now: Qini 5.70 [−5.71, 17.32], $4,554 [$2,203, $7,297] at the 25% budget, +$529 over random. `report.html`'s policy ladder agrees.
- Stale 5.90 [−5.45, 17.48] / $4,564 [$2,150, $7,306] / +$539 appear in the old `story.yaml`, `README.md:66`, the docs table row, and `apps/showcase-web/src/diagrams/upliftJudging.ts` (xlearner node). `DESIGN.md:40-41` (decision 4) still describes the "regularized logistic propensity `g`, clipped to [0.05, 0.95]".
- **What the draft does:**
  - `story.yaml` uses the committed values in its results table and in `training` (5.70). The superseded row is kept, labelled, in Measured alternatives, sourced to `metrics.json` at `2c23aa20`.
  - The docs table row stays byte-identical, as guide § 8.3 requires. A two-sentence note under the table gives the current values.
- **On approval**, replace the docs row with
  `| X-learner | 5.70 [−5.71, 17.32] | $4,554 [$2,203, $7,297] | +5.70 | +$529 |`
  and delete the note. Apply the same values to `README.md:66` (`| X-learner | 5.70 [−5.71, 17.32] | $4,554 [$2,203, $7,297] | +$529 |`) and to DESIGN.md decision 4.

**A5. F-10d (new): "highest curve area yet lowest budget profit" is false.** The response model's $4,881 is above the X-learner's $4,554 (it was also above the stale $4,564). The phrase appears in `upliftJudging.ts` (response node), `README.md:113` ("highest area, lowest budget value") and the old docs ranking bullet. The draft says "the largest Qini area … yet at the quarter-list budget it earns $4,881 against $6,838 for the T-learner", and the docs ranking paragraph was rewritten without the claim.

**A6. The background spec `10-uplift-judging` needs four fact edits before the story ships (blocking per guide § 9; F-10b, F-10c, F-10d).** Each replacement prints only numbers already in `metrics.json`, so `diagramSpecs.test.ts`'s committed-number check still passes:
- `response` fact 2: "Highest curve area, yet less money than the T-learner at 25%: $4,881."
- `xlearner` fact 1: "Qini 5.70 [−5.71, 17.32] — the ranking signal is not established."
- `xlearner` fact 2: "Known 1:1 propensity (0.5); built for lopsided arms, and these are balanced."
- `profit` fact 2: "At $0.01 per email, mailing everyone wins: $16,103 (sample scale)."
- `verdict` fact 2: "Top 25% of the list holds ~61 of ~145 measured incremental conversions."

**A7. The honest end is stated precisely (claim refined on purpose).** "Cannot tell the learners apart" holds for curve area: all three paired Qini differences span zero. On money at the budget, the T-learner *does* beat the response model narrowly ([−$3,617, −$48]), but not the X-learner. The T-minus-X money interval, [−$222, +$4,366], is new to the copy (`analysis.ci.pairs["t_learner - x_learner"]`). The draft says "my three learners cannot be told apart on ranking quality" (background), and `results` spells out the money split.

**A8. The channel-plan failure is the evaluation's "it actually happened" beat.** Summed predicted uplift puts best-arm at $36,253 against $30,101 for single-arm Mens, a gain of $6,152. Observed DR says −$2,962 [−$7,861, +$2,006], and IPW says −$2,094 [−$6,982, +$2,793]. Both numbers are committed. The draft rounds the planning gain to "about $6,150" in prose and gives the exact $6,152 in Exact numbers.

**A9. The X-learner failure → fix beat in `training` traces to DESIGN.md decision 4 (fitted, clipped propensity) and `models.py:128-131` (known 0.5).** I make no claim that the switch improved the score (it moved 5.90 → 5.70), and prose does not quote the old value. It says only that I removed "a noisy model of a number I already knew".

**A10. Diagram fences: 2 kept, 2 dropped.**
- Kept `10-uplift-judging` (background, required; needs A6).
- Kept `auto-10-uplift-experimentation-3` (data). Its labels check out: 64,000 · sha256-gated; Mens + control, 42,613; column roles; the pre-treatment feature list.
- Dropped `auto-10-uplift-experimentation-2` (objectives). Its four generic boxes repeat the background diagram's judging path.
- Dropped `auto-10-uplift-experimentation-4` (conclusions). "mail everyone · $16,103 profit" is an unlabelled sample-scale dollar called profit, and the box adds nothing to the Limits.
- The spec files stay. `diagramSpecs.test.ts` checks only that referenced ids resolve, and the auto-count test covers only 01, 04 and 05.

**A11. Figures moved.** `cost_sensitivity` moves from `evaluation` to `results`, where the break-even story is told. `qini_per_arm` moves from `results` to `evaluation`, where F-10a is told. That leaves `results` with 3 figures (the cap) and `evaluation` with 2. All 9 captions were rewritten to 1–2 sentences, with no "not computed" claim (F-10b). The captions keep every number from the old captions except the `$0.01–$0.50` range, which is now `$0.005 to $0.50`, the sweep's actual low end.

**A12. `key_concepts`:** 2 of 7 changed. T/X-learner now says "blends the two estimates by the known assignment rate" (F-10c). The cost-sweep break-even drops "not computed" and adds about $0.60 (F-10b). The other 5 are byte-identical. **`roadmap`** is byte-identical (checked by block compare and parsed equality). Its "Sample scale: break-even ≈$0.30 …" detail remains true.

**A13. Smaller notes.**
- The CUPED effect is given as +0.006805 unadjusted against +0.006808 adjusted (`analysis.cuped.conversion`). The docs bullet's "(+0.00680 vs +0.00681)" truncates the first value and is kept verbatim.
- The "Surburban" spelling (data example) comes from `docs/data-registry/hillstrom.md`.
- The visit rates are said in words in prose ("one in ten … nearly one in five"), and exact in the Exact numbers table.
- `README.md` calls `reports/segment_summary.json` local and gitignored, but the docs Artifacts bullet lists it as an artifact. I left the Artifacts list as is, apart from the population-scale key. Owner's call.

**A14. `short_version` (260 characters).** It leads with the paradox, then the protected headline. "Sample-scale" stays in it, because the +$2,812 is a sample-scale figure. § D gives the containment edits.

## B. Full `story.yaml`

````yaml
project_id: 10-uplift-experimentation
short_version: At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.
figure_captions:
  eda_segment_profile: >-
    Three randomized arms from the checksum-pinned March 2008 snapshot of 64,000 customers: Mens (21,307), Womens (21,387)
    and control (21,306), with mean prior-year spend of about $242 per arm. Both emails lift visits and purchases: Mens
    conversion rises from 0.57% in the control group to 1.25%, Womens to 0.88%.
  uplift_by_decile: >-
    Predicted against measured conversion uplift in each tenth of the T-learner's out-of-fold ranking on the
    Mens-versus-control comparison (42,613 customers), with 95% binomial error bars. The order is broadly useful but not
    steady, the top tenth over-predicts about 2.25×, and the predicted spread is about 3–4× too wide.
  cost_sensitivity: >-
    Best targeting share against mailing everyone as the send cost runs from $0.005 to $0.50, in two-arm sample-scale
    dollars with 95% paired-bootstrap bands. Mailing everyone wins at $0.01; the best share drops to 90% at $0.20, and
    above the ≈$0.30 break-even the top 25% wins, $1,618 against −$4,777 at $0.50.
  qini_curves: >-
    Extra conversions by targeted share for each ranking on the two-arm frame, with 95% paired-bootstrap bands. The
    response-minus-T curve-area difference, [−8.18, 9.52], spans zero; the T-learner's money gain over random at the 25%
    budget, [+$718, +$4,767], does not.
  profit_frontier: >-
    Revenue minus send cost by mailed share on the two-arm frame at $114 per conversion and $0.01 per email, in
    sample-scale dollars. Mailing everyone earns $16,103; within a 25% budget the T-learner beats random by +$2,812 (+70%).
  cuped_variance: >-
    On the Mens-versus-control frame, CUPED with log prior-year spend leaves the effect estimate unchanged and removes only
    0.08% of conversion variance against 0.52% for visits. Adding recency gives 0.12% and 0.95%.
  qini_per_arm: >-
    Per-email AUUC with 95% intervals from resampling all three arms together: Mens 12.03 [−0.47, 24.21] and Womens 3.37
    [−6.78, 13.75], both crossing the dashed zero line. Resampling only the two-arm frame gives the same Mens score the
    interval [0.77, 24.39].
  profit_frontier_multi_arm: >-
    Model-estimated planning frontier at the measured three-arm converter spend ($116.36), not observed outcomes. At a 25%
    budget best-arm estimates $36.3k against $30.1k for Mens only and $16.9k for random; mailing everyone the Mens email
    ($50.9k) beats best-arm until sends cost about $0.31 ($0.314), and unconstrained best-arm estimates $67.6k.
  recommended_arm_distribution: >-
    On the three-arm frame, the model picks the largest of Mens uplift, Womens uplift and no send for each customer: Mens
    76.0%, Womens 20.2%, none 3.8%. This is a model-based channel-choice list, not a validated arm-assignment policy.
sections:
- id: background
  text_md: |
    At one cent per email, mailing every customer beats any model I built. That is an awkward finding for a project about choosing who gets an email, and it is the most useful thing the project found.

    In March 2008 a retailer split its customers at random between a men's merchandise email, a women's email and no email. Because chance decided who got what, the gap between the groups is what the email caused. I ranked customers by that gap, their uplift, and priced each ranking as revenue from the extra purchases minus the cost of each send.

    ```diagram 10-uplift-judging
    ```

    Every policy faced the same randomized customers, the same prices and the same resampled intervals.

    With a budget for a quarter of the list, my best ranking, a T-learner, beat a random quarter by **$2,812** (70%) on the 42,613 customers in the men's-email comparison, with a paired interval of +$718 to +$4,767. Mailing everyone still earned $9,265 more. In these sample-scale dollars the top quarter beats mailing everyone only once a send costs about 30 cents, and my three learners cannot be told apart on ranking quality.

    **In plain terms:** When email is almost free, send it to everyone. A targeting model earns its keep only when the budget is capped or each send costs real money.
  figures: []
- id: objectives
  text_md: |
    The obvious way to choose who gets an email is to rank customers by how likely they are to buy. That list is full of people who would have bought anyway, so the email takes credit for sales it did not cause and the budget goes to customers who needed no persuading. I built the success rules around the extra purchases instead, and fixed them before scoring any policy.

    The first rule was that the experiment itself had to hold up. The three groups had to look alike before the campaign, and each needed enough customers to detect the effect I later measured. If either check failed, no model built on top could be trusted.

    The second rule fixed the money. A policy earns $114 for each extra purchase, the average spend of customers who bought, and pays one cent per email. That is revenue rather than margin, because the 2008 file carries no product costs. I compare policies at a budget of a quarter of the list, because a capped budget is where choosing matters, and the recommended policy is whichever earns the most at that budget, whatever its ranking score says.

    The third rule was about certainty. Every gap between two policies gets a 95% interval from 1,000 paired bootstrap resamples, in which the same resampled customers score every policy, and a claim counts only when its interval clears zero. The fourth rule was that the verdict had to survive a change of price, so I swept the send cost from half a cent to 50 cents.

    | Rule, fixed before scoring | Result |
    |---|---|
    | The groups look alike before the campaign | Pass: about 21,300 customers per arm, mean prior-year spend $241 to $243 |
    | Enough customers to detect the effect | Pass: 3,063 needed per arm, 21,306 available |
    | The recommended ranking beats random at a 25% budget | Pass: +$2,812, interval +$718 to +$4,767 |
    | The recommended ranking beats mailing everyone at one cent | Fail: −$9,265, interval −$13,125 to −$5,808 |
    | One learner ranks clearly better than the others | Not established: every paired curve-area interval spans zero |
  figures: []
- id: data
  text_md: |
    Each of the 64,000 rows is one customer as the retailer saw them before the campaign. It records months since their last purchase, prior-year spend, whether they had bought men's or women's merchandise, whether they were new, whether they bought by phone, on the web or both, and the type of area they lived in. One area type arrives spelled "Surburban", and I keep the upstream spelling rather than clean it. Three outcomes follow the campaign: whether the customer visited the site, whether they bought, and how much they spent.

    The file is pinned by its checksum, so the run fails loudly if the upstream copy ever changes. From it I build two frames. The two-arm frame keeps only the men's email and the no-email group, 42,613 customers, because one clean contrast keeps the money comparison readable and the men's email moved purchases most. The three-arm frame keeps all 64,000 customers, for reading each email separately and for choosing between them per customer.

    ```diagram auto-10-uplift-experimentation-3
    ```

    The lineage shows why the headline and the per-email reads never share a dollar figure: they come from different frames of the same pinned file.

    Models see only what was known before the campaign. The assignment and the three outcomes never enter a feature set, so a score can only reflect who a customer was before the email, never how they answered it.
  figures: []
- id: eda
  text_md: |
    The emails moved visits by points and purchases by fractions of a point. About one customer in ten visited the site without an email, against nearly one in five after the men's email.

    Purchases sit on a different scale. The no-email group bought at 0.57%, the men's email lifted that to 1.25%, and the women's to 0.88%. Money attaches to purchases, so purchase became the outcome that decides policy, and the men's email, with the larger lift, became the headline contrast.

    Before trusting any of those gaps, I checked that the groups started alike. Each holds about 21,300 customers, and their mean prior-year spend is within about two dollars of $242. Prior spend is the strongest pre-campaign signal in the file, so a broken randomization would most likely show there, and it does not.

    Prior spend turned out to be a weak lever in a second way. CUPED, which subtracts the part of an outcome that pre-campaign data already predicts, left the effect unchanged and removed only 0.08% of the variance in purchases and 0.52% in visits. Adding recency as a second covariate barely moved either.

    That null result settled where the experiment's precision comes from: size, not adjustment. Each arm holds about seven times the 3,063 customers a two-proportion test needs to detect the measured lift.
  figures: [eda_segment_profile, cuped_variance]
- id: training
  text_md: |
    A model that predicts who will buy is good at finding customers who would have bought anyway. That was my first ranking, the response model, and it is how most campaign scoring works. Its flaw shows up in money rather than in its curve. It has the largest Qini area of my three rankings, 13.01, measured between its curve of extra purchases and random targeting, yet at the quarter-list budget it earns $4,881 against $6,838 for the T-learner.

    The fix is to model the gap directly. A T-learner fits one purchase model on emailed customers and another on the no-email group, then scores each customer by the difference, an estimate of what the email adds for that person. The paired interval on the response model's shortfall runs from $48 to $3,617, so the T-learner's money edge is real, though its low end sits close to zero.

    The X-learner is built for experiments where one group is much smaller than the other. It imputes each customer's effect from the opposite group's model, fits a second model to those imputed effects, and blends the two by the chance of being emailed. An earlier version estimated that chance with its own model. Assignment here was a fair coin between two equal groups, so I replaced the estimate with the known 0.5 rather than add a noisy model of a number I already knew.

    The excerpt shows both learners: the T-learner's score is the difference of its two predictions in the return value, and the X-learner's blend uses the fixed weight.

    ```python
    # T-learner arms.
    mu1_model = make_classifier(seed)
    mu1_model.fit(X1, y1)
    mu0_model = make_classifier(seed + 1)
    mu0_model.fit(X0, y0)
    mu1 = mu1_model.predict_proba(Xs)[:, 1]
    mu0 = mu0_model.predict_proba(Xs)[:, 1]

    # X-learner: imputed effects + propensity-weighted combination.
    d1 = y1 - mu0_model.predict_proba(X1)[:, 1]
    d0 = mu1_model.predict_proba(X0)[:, 1] - y0
    tau1_model = make_regressor(seed + 2)
    tau1_model.fit(X1, d1)
    tau0_model = make_regressor(seed + 3)
    tau0_model.fit(X0, d0)
    # Propensity g(x) = P(T=1|X) for the X-learner combination weighting:
    # Hillstrom Mens vs No E-Mail is a 1:1 randomized experiment, so use the
    # known design propensity g = 0.5 rather than fitting a noisy propensity model.
    g = 0.5
    x_learner = g * tau0_model.predict(Xs) + (1.0 - g) * tau1_model.predict(Xs)

    return {
        "response": response,
        "t_learner": mu1 - mu0,
        "x_learner": x_learner,
    }
    ```

    Excerpt from [models.py](https://github.com/amm-ds/portfolio/blob/main/projects/10-uplift-experimentation/src/uplift_experimentation/models.py).

    Even with the known weight, the X-learner trails, with a Qini area of 5.70 whose interval spans zero. Its design pays off when the groups are lopsided, and these are balanced, so I read the result as a poor fit for this experiment rather than a verdict on the method.

    Every score is out of fold. A model that scores the customers it trained on looks better than it is, so I split the customers into five folds and score each fold with models trained on the other four. The run stops if any customer is left without a score, so every number downstream is graded on customers the scoring model never saw.

    For the three-arm frame I trained one T-learner per email and let each customer take whichever email promised more, or none when neither promised a gain. That plan sends the men's email to 76% of customers, the women's to 20% and nothing to 4%.

    The plan's own arithmetic sums predicted uplift, and by that measure it earns $36.3k at the quarter-list budget against $30.1k for sending only the men's email. Those are the model's dollars, graded by the model, and the evaluation tests them against what customers actually did.
  figures: [profit_frontier_multi_arm, recommended_arm_distribution]
- id: evaluation
  text_md: |
    How could these dollar figures mislead? I checked four ways, and one of them actually happened.

    Two policies scored on the same customers share most of their noise, and comparing their separate intervals throws that away. The response model's money interval, $2,246 to $7,386, overlaps the T-learner's, $4,430 to $9,370, which suggests no difference. The paired bootstrap draws the customers once per resample and scores every policy on that same draw, so the shared noise cancels and the gap between the two clears zero.

    An interval also depends on what gets resampled. The men's-email ranking has one Qini score, 12.03, and two intervals. Resampling only the two-arm frame gives 0.77 to 24.39, while resampling all three arms together, as the per-email comparison does, gives one that starts just below zero. Neither is wrong, and together they say the ranking's lower bound sits near zero, so I treat the curve-area evidence as weak whichever version a reader picks.

    The failure that actually happened was in the channel plan. Summing predicted uplift, the plan beat sending only the men's email by about $6,150. When I valued the same two policies on observed purchases, using doubly robust and inverse-propensity estimates with the known one-in-three assignment, the plan came out $2,962 behind, with an interval from −$7,861 to +$2,006. The plan's own arithmetic promised a gain that the observed outcomes do not support, so planning dollars and observed dollars live in separate tables, and only the observed ones count as results.

    The last check asks whether a predicted effect means anything for one customer. Splitting the ranked list into tenths, the top tenth was predicted a lift of 2.5 percentage points and measured 1.1, about 2.25 times too optimistic, while the bottom tenth was predicted to lose purchases and measured a small, uncertain gain. The order is broadly right and the sizes are not, so the ranking can sort a mailing list but cannot promise how any one customer will respond.

    **In plain terms:** Treat the ranking as a coarse sorting tool, not a forecast for each customer, and do not trust the model's own dollar estimates until an experiment confirms them.
  figures: [uplift_by_decile, qini_per_arm]
- id: results
  text_md: |
    Targeting beat random, and mailing everyone beat targeting. On the men's-email comparison, the T-learner's top quarter beats a random quarter by **$2,812** (+70%) in revenue minus send cost, and the paired 95% interval runs from +$718 to +$4,767. Mailing all 42,613 customers earns $16,103, and the paired gap from the top-quarter policy to full mail is −$9,265, with an interval from −$13,125 to −$5,808. Both intervals clear zero, so both statements survive resampling.

    The win over random is concentration. Among the customers who actually got the email, the top quarter of the ranked list accounts for about 61 of the 145 extra purchases the email caused, where a random quarter holds about 36.

    Full mail wins because at one cent a send costs almost nothing, so every extra buyer further down the list is worth more than the postage to reach them. Raise the price and that changes. Trimming the list by a tenth starts to pay at 20 cents, and the top quarter alone beats mailing everyone above about 30 cents.

    At 50 cents the top quarter still earns $1,618 while mailing everyone loses $4,777, which is where targeting separates a profit from a loss.

    Those dollars carry one caveat that moves the break-even. Only half the customers in the comparison were emailed, so the extra purchases I can count come from the emailed half of each slice, while the send cost is charged on every customer in it. That sample-scale accounting understates the revenue of a real send by about half. Rescaled so that revenue and cost cover the same customers, the break-even roughly doubles to about 60 cents, and at one cent full mail still wins. I quote the sample-scale dollars because they are the ones the paired intervals were computed on.

    The ranking beats random, but the learners cannot be told apart. Every paired difference in Qini area spans zero. On money at the budget the T-learner beats the response model narrowly, but its edge over the X-learner spans zero too. I recommend the T-learner because the rule fixed in advance picks the most money at the budget, not because it is a proven better ranker.

    The same caution covers the second email. Per-customer channel choice beats random sends on observed purchases but not the men's email alone, as the evaluation shows, and the women's email has a weak ranking of its own, with a Qini interval that spans zero.

    Three limits frame every dollar here. The $114 is revenue, not margin, and contact fatigue is not priced, so real margins would be thinner. The data are a single campaign, so the next one needs its own randomized no-email holdout before these numbers guide a send.

    The first table prices each ranking at the quarter-list budget; the second gives the paired gaps the verdicts rest on, all from the same resamples of the two-arm frame.

    | Policy | Qini area [95% CI] | Revenue minus send cost at 25% budget [95% CI] | Gain over random |
    |---|---|---|---|
    | response model | 13.01 [1.83, 24.36] | $4,881 [$2,246, $7,386] | +$856 |
    | **T-learner (recommended)** | **12.03 [0.77, 24.39]** | **$6,838 [$4,430, $9,370]** | **+$2,812** |
    | X-learner | 5.70 [−5.71, 17.32] | $4,554 [$2,203, $7,297] | +$529 |
    | random | 0.0 | $4,026 | — |
    | mail everyone | 0.0 | full mail $16,103 | — |

    | Paired comparison | 95% interval | Verdict |
    |---|---|---|
    | T-learner − random, money at 25% | [+$718, +$4,767] | T-learner wins |
    | T-learner − mail everyone, money | [−$13,125, −$5,808] | mailing everyone wins |
    | response − T-learner, money at 25% | [−$3,617, −$48] | T-learner wins, narrowly |
    | T-learner − X-learner, money at 25% | [−$222, +$4,366] | not established |
    | response − T-learner, Qini area | [−8.18, 9.52] | not established |
    | T-learner − X-learner, Qini area | [−5.88, 18.14] | not established |
    | response − X-learner, Qini area | [−5.37, 19.87] | not established |

    **In plain terms:** Use the ranking when the budget is capped or postage is expensive. Expect it to sort the list roughly, not to settle which learner or which email is best.
  figures: [qini_curves, profit_frontier, cost_sensitivity]
  metrics_keys: []
- id: conclusions
  text_md: |
    ## What I would reuse

    - **Choose the policy on money at a fixed budget, and write that rule down first.** My response model had the largest Qini area and still earned less than the T-learner at the budget. With the rule fixed in advance, the curve explains the choice instead of making it.
    - **Value a plan on observed outcomes before quoting it.** Summed predicted uplift said per-customer channel choice gained about $6,150 over the men's email alone. Doubly robust and inverse-propensity estimates on the randomized outcomes could not tell it apart from sending one email, and their point estimates pointed the other way.
    - **Make revenue and cost cover the same customers, or label the scale on every dollar.** In a two-arm experiment only the emailed half produces countable lift, and charging postage on the full slice halves the apparent break-even.
    - **Check the experiment before the model.** Balance and power are what make every later dollar causal. Here the groups matched on prior spend and each arm held about seven times the customers the measured lift needed.

    ## Limits

    - **Revenue, not margin.** The $114 (two-arm) and $116.36 (three-arm) values are mean spend among converters. The snapshot has no product costs, and neither margin nor contact fatigue is priced, so every break-even here is optimistic.
    - **Sample-scale dollars.** Two-arm dollars, their intervals and the ≈$0.30 break-even credit lift only among the emailed half of each slice while charging send cost on all of it. The population-scale sweep (scale factor 2.0) moves the break-even to about $0.60 and has no intervals.
    - **One campaign.** The data are a single March 2008 campaign. The next spend needs a fresh randomized no-email holdout, and no prospective test of the policy has been run.
    - **No learner ranking.** All three paired Qini differences span zero. The per-email AUUC intervals span zero under three-arm resampling (Mens [−0.47, 24.21], Womens [−6.78, 13.75]); two-arm resampling gives Mens [0.77, 24.39].
    - **No channel-choice advantage.** Best-arm beats random on observed DR and IPW values, but its difference from single-arm Mens spans zero under both. Planning dollars are model-estimated and run about twice the DR values.
    - **Fixed-model intervals.** Every bootstrap holds the fitted models and policy rules fixed, so the intervals omit model-refit uncertainty.
    - **Coarse effect sizes.** The predicted uplift spread is about 3–4× too wide, so the ranking supports list sorting, not per-customer forecasts.
    - **X-learner scope.** Its weak result is specific to this balanced, strong-overlap design, not a general ranking of learners.
    - **Literature placement.** [UTBoost](https://arxiv.org/abs/2312.02573) evaluates the Womens-versus-control Hillstrom contrast (42,693 rows) with normalized Qini, so it is context rather than a like-for-like benchmark; no UTBoost arm was run here. [UpliftBench](https://arxiv.org/abs/2608.00915) finds no detectable Qini alignment with effect accuracy on IHDP, and its single-model SoloModel estimator leads on Hillstrom under its protocol. No S-learner arm was run here, and no UpliftBench score is claimed.
    - **Chart uncertainty.** The value frontier shows its 95% bootstrap whisker only at the 25% budget; full-curve bands are not drawn. The decile chart carries per-decile 95% binomial error bars, and the cost sweep carries per-cost 95% paired-bootstrap bands.

    Every interval above, with the charts, is in the [full evaluation report](https://amm-ds.github.io/portfolio/projects/10-uplift-experimentation/).

    ## Exact numbers

    All two-arm dollars below are sample-scale unless marked. Value = incremental conversions × $114 − mailed × send cost. Policy intervals use 1,000 paired row bootstraps.

    Experiment groups (March 2008 snapshot, 64,000 customers):

    | segment | n | visit rate | conversion rate | mean prior spend |
    |---|---|---|---|---|
    | Mens E-Mail | 21,307 | 0.183 | 0.0125 | ~$243 |
    | Womens E-Mail | 21,387 | 0.151 | 0.0088 | ~$243 |
    | No E-Mail | 21,306 | 0.106 | 0.0057 | ~$241 |

    The measured average treatment effect (ATE) of the Mens email on conversion is +0.68 percentage points, with a standard error of 0.09 points; the Womens email adds +0.31 points. At 5% significance and 80% power, the two-proportion test needs 3,063 customers per arm (minimum detectable effect 0.20 points); 21,306 are available. CUPED with log prior-year spend leaves the estimate essentially unchanged (+0.006805 unadjusted, +0.006808 adjusted) and cuts conversion variance by 0.08% and visit variance by 0.52%; adding recency gives 0.12% and 0.95%. Womens yields 66.5 incremental conversions [33.10, 104.69] at full send.

    Cost sweep, two-arm sample scale (best share / best value [mail everyone]): $0.005 → 100% / $16,316 [$16,316]; $0.01 → 100% / $16,103 [$16,103]; $0.02 → 100% / $15,677; $0.05 → 100% / $14,399; $0.10 → 100% / $12,268 [$12,268]; $0.20 → 90% / $8,065 [$8,007]; $0.30 → 90% / $4,230 [$3,745]; $0.50 → 25% / $1,618 [−$4,777]. Analytic break-even for the top 25% against mailing everyone: $0.2999 (≈$0.30).

    Cost sweep, population scale (two-arm lift × 2.0; no intervals): $0.01 → 100% / $32,632; $0.10 → 100% / $28,797; $0.20 → 100% / $24,535; $0.30 → 100% / $20,274; $0.50 → 90% / $12,294 [$11,751]. Break-even: $0.5998 (≈$0.60).

    Concentration at the 25% budget: the top quarter is 10,653 of 42,613 customers and holds about 61 of about 145 measured incremental conversions (42%); a random quarter holds about 36. Paired T-learner − mail everyone: −$9,265 [−$13,125, −$5,808].

    Per-email reads on randomized arm-versus-control pairs, three-arm resampling: Mens AUUC 12.03 [−0.47, 24.21], incremental conversions at full send 145.0 [107.97, 181.88]; Womens AUUC 3.37 [−6.78, 13.75], incremental 66.5 [33.10, 104.69]. The same Mens score under two-arm resampling: [0.77, 24.39].

    Observed-outcome policy value, three-arm frame at $116.36 per conversion and $0.01 per email:

    | policy | DR revenue minus send cost [95% CI] | IPW revenue minus send cost [95% CI] |
    |---|---|---|
    | best-arm @25% | $18,342 [$11,110, $25,990] | $19,039 [$11,709, $26,719] |
    | single-arm Mens @25% | $21,304 [$14,143, $28,835] | $21,134 [$14,152, $28,473] |
    | random, stochastic | $11,207 [$8,259, $14,499] | $10,580 [$7,526, $13,809] |
    | mail-everyone-Mens | $49,705 [$36,811, $63,313] | $49,977 [$36,362, $63,591] |
    | mail-everyone-Womens | $22,421 [$10,914, $34,688] | $22,748 [$11,578, $34,626] |

    Paired observed differences: best-arm − random DR +$7,135 [+$1,131, +$13,557], IPW +$8,459 [+$2,438, +$14,834]; best-arm − single-arm Mens DR −$2,962 [−$7,861, +$2,006], IPW −$2,094 [−$6,982, +$2,793]; mail-everyone-Mens − best-arm DR $31,363 [$20,206, $43,192]. DR incremental conversions: best-arm 159.0 [96.85, 224.73], single-arm Mens 184.5 [122.92, 249.18].

    Model-estimated planning, three-arm frame: best-arm $36,253 [35.8k, 36.7k] against single-arm Mens $30,101 and random $16,910 at the 25% budget, a planning gain of +$6,152 that the observed DR difference (−$2,962) does not support. Recommended shares: Mens 76.0%, Womens 20.2%, none 3.8%. Mail-everyone-Mens ($50,863) beats best-arm at a 25% budget until sends cost about $0.31 ($0.3144); unconstrained best-arm is $67,638.

    Decile check (T-learner, two-arm, out of fold): top tenth predicted 2.50 points against 1.11 measured (about 2.25×); bottom tenth predicted −0.83 against +0.33 measured. The predicted spread is about 3–4× too wide.

    ## Measured alternatives

    - **Response model:** Qini 13.01 [1.83, 24.36], the largest area, but $4,881 at the budget; paired money gap to the T-learner [−$3,617, −$48].
    - **X-learner with the known 0.5 propensity (current):** Qini 5.70 [−5.71, 17.32], $4,554 [$2,203, $7,297], +$529 over random.
    - **X-learner with a fitted propensity (superseded):** Qini 5.90 [−5.45, 17.48], $4,564 [$2,150, $7,306], +$539 over random. Replaced because assignment was a known 1:1 randomization.
    - **CUPED with recency added:** variance reduction 0.12% (conversion) and 0.95% (visit), against 0.08% and 0.52% for prior spend alone; the effect estimate is unchanged.
    - **Per-customer channel choice (best-arm):** beats random on observed DR and IPW, not single-arm Mens (Exact numbers).

    ## Protocol

    - **Anchor:** randomized assignment on the pinned March 2008 snapshot. The primary read keeps Mens and control, 42,613 customers. The three-arm frame (64,000) supports per-email reads, channel choice and observed DR/IPW values.
    - **Scores:** five-fold cross-fitting with gradient-boosted trees on pre-treatment features only (`log_history`, `recency`, merchandise flags, `newbie`, `channel`, `zip_code`). Seed 42 anchors cross-fitting, with fold seeds offset by 10 per fold; arm outcome nuisances use seed 1042.
    - **Intervals:** 1,000 paired row bootstraps, percentile 95% intervals. Seed 1041 for the two-arm read, 2041 for three-arm planning and per-email AUUC, 3041 for observed DR/IPW. Bootstraps hold the fitted models and policy rules fixed. The two-arm intervals are persisted in `reports/metrics.json` (`analysis.ci`, per-policy intervals in `analysis.ci.policies`) and rendered in `reports/report.html`.
    - **Metrics:** the Qini coefficient (AUUC) is the area between a ranking's incremental-conversion curve and random targeting. Value = incremental conversions × $114 − mailed × send cost, at a 25% budget and $0.01 per email; three-arm reads use $116.36.
    - **Observed policy value:** DR combines policy-weighted outcome predictions with an observed-arm residual correction; IPW weights observed conversion by policy probability over the known assignment probability of 1/3.
    - **Power:** two-proportion test at 5% significance and 80% power. **CUPED:** log prior-year spend; the multivariate version adds recency.
    - **Worked examples and their sources:** arm sizes, visit and conversion rates and prior spend from `reports/figures/eda_segment_profile.json`; policy ladder, paired intervals, cost sweeps (`analysis.cost_sensitivity.rows`, `analysis.cost_sensitivity.population_scale`), deciles (`analysis.deciles`) and CUPED from `reports/metrics.json` `analysis`; per-email AUUC, observed DR/IPW and planning from `reports/metrics.json` `multi_arm`; the top-quarter concentration from `t_learner.profit_at_budget` and `random.profit_at_budget` (value + 10,653 × $0.01, divided by $114); column list and the "Surburban" spelling from `docs/data-registry/hillstrom.md`; the learner excerpt from `src/uplift_experimentation/models.py`; the superseded X-learner row from `reports/metrics.json` at commit `2c23aa20`.

    **In plain terms:** The experiment is sound and the ranking is useful when sends are capped or costly. Before spending on it, rerun with a fresh no-email holdout and real margins.
  figures: []
key_concepts:
- '**Uplift versus response modeling:** Uplift scores the extra purchase an email causes. A response model predicts purchases,
  including those that would happen anyway.'
- '**T-learner and X-learner:** T fits one model per arm and subtracts no-email from email predictions. X imputes each
  customer''s effect from the opposite arm and blends the two estimates by the known assignment rate.'
- '**Paired bootstrap policy intervals:** The same resampled customers score every policy, producing comparable confidence
  intervals for revenue-minus-send-cost gaps.'
- '**Qini coefficient / AUUC:** The area between a ranking curve and random targeting, showing how well a list captures incremental
  purchases.'
- '**Cross-fitted DR/IPW policy value:** Observed-outcome evaluation using out-of-fold arm predictions and known randomization
  probabilities, kept separate from summed-uplift planning.'
- '**CUPED:** A method that uses pre-campaign information to reduce noise. Here it left the estimate unchanged and removed
  almost no conversion variance.'
- '**Cost-sweep break-even:** On the two-arm sample scale, top-25% targeting beats mailing everyone above the analytic ≈$0.30
  per email; rescaled so revenue and cost cover the same customers, the break-even is about $0.60.'
roadmap:
- status: shipped
  title: Validate randomization and size the read
  detail: Power needs 3,063 per arm; 21,306 are available.
- status: shipped
  title: Cross-fit three rankers on pre-treatment features
  detail: Five-fold splits; paired bootstraps judge every policy gap.
- status: shipped
  title: Keep observed and estimated value separate
  detail: Best-arm beats random on DR/IPW; not established over single-arm.
- status: shipped
  title: Price the win against email costs
  detail: 'Sample scale: break-even ≈$0.30; grid drops at $0.20, hits 25% at $0.50.'
- status: next
  title: Run a prospective randomized holdout
  detail: 'Gate: pre-register margin, fatigue costs, arms, and the send budget.'
````

## C. Full `docs/projects/10-uplift-experimentation.md`

````markdown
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
````

## D. `short_version` (README & index sync)

New `short_version` (260 characters; at most 280):

> At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.

Containment edits (guide § 8.9). Replace only the short-version text and keep each tail:

- **`README.md:59`**, Highlights cell, becomes:
  `At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.<br>Stack: CUPED, power analysis, T/X-learner uplift, Qini & value curves`
- **`docs/projects/index.md:22`**, "Impact in one line" cell, becomes:
  `At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.<br>Pinned: targeting value advantage established by paired bootstrap; mail-everyone named as the bar`

Then run `uv run python scripts/gen_story_short.py` and `uv run python scripts/check_short_copy.py --check`. The docs page blockquote in § C already carries the new text; I checked it with `check_short_copy.docs_opening_blockquote(...).contains(short_version)` → True.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | Pass | Paradox opener: "At one cent per email, mailing every customer beats any model I built." No digits in the first sentence. Scale (2008, 42,613) arrives later. |
| 2 | Each mechanism is told as problem → fix → evidence | Pass | `training`: response model ranks sure things (failure) → T-learner models the gap (fix) → 13.01 area but $4,881 against $6,838 (example) → paired shortfall $48 to $3,617, low end near zero (evidence). X-learner: a fitted propensity for a known coin flip (failure) → known 0.5 (fix) → still 5.70, interval spans zero, read as design mismatch. Cross-fitting: self-scoring flatters (failure) → five folds, run stops on unscored rows (fix). `evaluation`: four threats, each with its control; the channel plan is the one that actually happened. |
| 3 | Each section from `data` onward has a real example | Pass | data: the "Surburban" value and the 64,000 / 42,613 frames. eda: arm sizes and $242 prior spend; 0.57% → 1.25%; CUPED 0.08%. training: 13.01 against $4,881 / $6,838; 76/20/4 shares; $36.3k against $30.1k. evaluation: overlapping single intervals; the two Mens intervals; +$6,150 planning against −$2,962 observed; top decile 2.5 against 1.1. results: 61 of 145 against 36; $1,618 against −$4,777. conclusions: lessons cite the same items. Sources are in Protocol → "Worked examples and their sources". |
| 4 | No narrative paragraph has more than 4 numbers | Pass | Only the two headline paragraphs exceed 4: background (7) and the first `results` paragraph (10). Checked per paragraph by script. |
| 5 | Each caveat is stated once, fully, where it bites | Pass | Sample scale: full in `results` and Limits; pointers in background ("these sample-scale dollars") and the captions. Revenue not margin: objectives (the rule) and `results` → Limits. Learner ranking: full in `results` and Limits; pointer in background. Channel choice: full in `evaluation` and Limits; one-clause pointer in `results`. F-10a: full in `evaluation`; labelled in Limits. "Not computed": stated **0** times (it is false, A2). |
| 6 | Each card adds a consequence | Pass | 4 cards (background, evaluation, results, conclusions), 0 digits each, none restating its section's opener. |
| 7 | Every number is accounted for | Pass | § E.3. |

Bold section openers: **0 of 8** (was 7). `#sec-` transition links: **0** (was 7). Plural voice ("we", "our", "us", "the owner", "the author"): **0** in both files (was 1 "We" in the old story's `data` card, plus 1 "us" and 1 "the author" on the docs page). Figure IDs in narrative prose: **0** (was 3). Dictionary sentences ("A decile is one of ten equal groups.", "Conversion means a customer purchase.", "Contact fatigue means …", "Strong overlap means …"): **0**. Terms are defined in clauses (CUPED, Qini area, T-learner, X-learner). Code spans in main-section prose: **0** (was 164; `results` alone had 66). The only code is the fenced `models.py` excerpt in `training`.

### E.2 Scratch gate results

Run on a scratch copy outside the repo (`<scratchpad>/lint/projects/10-uplift-experimentation/story.yaml`, which is § B verbatim):

```text
$ uv run python scripts/lint_story_language.py --projects-root <scratchpad>/lint/projects
lint-story-language: 1 stories — 0 errors, 0 warnings
```

(The live story currently draws 15 warnings: numeric-density ×5, card-numbers ×4, long-sentence ×2, and one each of bold-openers, figure-id-in-prose, formulaic-transition and plural-voice.)

- **Schema:** `portfolio_core.story.load_story` loads it: 8 sections, captions match rendered figures, roadmap within limits.
- **`short_version`:** 260 characters, at most 280.
- **Protected strings in `story.yaml`** (count): `2,812` 6 · `42,613` 7 · `+$718` 6 · `+$4,767` 6 · `−$13,125` 4 · `−$5,808` 4. Both minus signs are U+2212, checked with `ascii()`. All six are in `results` prose and in the paired-difference table. Background carries the first four. The project `README.md` is untouched and still carries all six.
- **`roadmap`:** byte-identical (block compare and parsed equality).
- **Docs page:** 7 of 7 table lines and 4 of 4 PNG lines byte-identical; the blockquote contains `short_version`; no code spans, paths or run codes in the opening; plural voice 0.
- **Diagram fences:** `10-uplift-judging` and `auto-10-uplift-experimentation-3`, both registered.

Not run, because they need the port: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check`, `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, and the web tests. The web tests matter for the A6 spec edit.

Word counts (lint parser, code spans counted):

| Section | Old words | New words | Old density | New density | Longest sentence |
|---|---:|---:|---:|---:|---:|
| `background` | 170 | 219 (cap 220) | 11.8 | 3.7 | 40 |
| `objectives` | 250 | 351 | 3.2 | 1.9 | 37 |
| `data` | 225 | 229 | 3.1 | 1.3 | 39 |
| `eda` | 263 | 224 | 8.0 | 3.6 | 32 |
| `training` | 228 | 471 | 4.4 | 2.5 | 37 |
| `evaluation` | 284 | 372 | 6.7 | 3.8 | 43 |
| `results` | 509 | 672 | 10.4 | 3.8 | 37 |
| **Main thread** | **1,929** | **2,538** (budget 4,200) | | | |
| `conclusions` (collapsed audit ledger) | 1,415 | 1,663 | 12.0 | 13.7 (not linted) | |

Docs page: 1,378 → 1,869 words. The growth is the four opening paragraphs in "I", the results lead with three behaviours, the figure lead-ins, the X-learner note and the corrected "Scale" paragraph.

### E.3 Truth ledger (guide § 10.2)

The extraction used numeric tokens (`\d[\d,]*(\.\d+)?`) and backticked spans from the old files, searched in the new ones.

**Old `story.yaml` → new `story.yaml`.**

| Missing token | Disposition |
|---|---|
| `10.6`, `15.1`, `18.3` (visit rates, and the spans `10.6%` `15.1%` `18.3%`) | Formatting variant: 0.106 / 0.151 / 0.183 in the Exact numbers experiment table. Prose says "one in ten … nearly one in five". |
| `33.1`, `104.7` (and the span `[33.1, 104.7]`) | Formatting variant: [33.10, 104.69] in Exact numbers (two per-email paragraphs). |
| `256` (from `sha256`) and the span `sha256` | Formatting variant: "pinned by its checksum". The SHA-256 is at `docs/data-registry/hillstrom.md:28`. |
| Spans `+0.68 pp`, `0.09 pp` | Formatting variant: "+0.68 percentage points … 0.09 points" (Exact numbers). |
| Spans `−0.08%`, `−0.52%`, `−0.12%`, `−0.95`% | Sign variant: "cuts conversion variance by 0.08% … 0.52%; adding recency gives 0.12% and 0.95%". |
| Span `$0.01–$0.50` | Corrected range: the sweep starts at $0.005 (`analysis.cost_sensitivity.rows[0]`); captions and Exact numbers say "$0.005 to $0.50". |
| Span `+0.31` | Present without backticks: "the Womens email adds +0.31 points" (Exact numbers). |
| Span `95% CI [+$718, +$4,767]` | Formatting variant: "paired 95% interval runs from +$718 to +$4,767" and the paired-difference table. |
| Span `ATE` | Present without backticks: "average treatment effect (ATE)" (Exact numbers). |
| Span `COGS` | Plain-words variant: "product costs" (objectives, Limits). `COGS` stays in `README.md:71` and `DESIGN.md:42`. |
| Span `value = incremental_conversions × $114 − mailed × send_cost` | Formatting variant: "Value = incremental conversions × $114 − mailed × send cost" (Exact numbers, Protocol). |
| Spans `analysis.ci`, `analysis.ci.policies`, `reports/report.html` | Present as code spans in Protocol → Intervals. |
| All other backticked numbers (about 100 spans) | Formatting variant (rule 5): every value is present without backticks (checked by script). |

**Old `docs/projects/10-uplift-experimentation.md` → new docs page.**

| Missing token | Disposition |
|---|---|
| `0.05`, `0.8` ("alpha 0.05 / power 0.8") | Formatting variant: "5% significance and 80% power". |
| `1000` ("n=1000") | Formatting variant: "1,000 resamples". |
| Span `revenue_per_conversion` | Removed from the opening (guide § 8.2: no code spans). Kept at `README.md` (Cost model) and `DESIGN.md:42`. |
| "who buys *because of us*?" | Removed for voice (plural "us"). The idea is carried by "the gap between the groups is what the email caused". |
| "sha256-pinned from the author's site" | Voice fix: "from Kevin Hillstrom's MineThatData site" (header). |

**Claims changed on purpose.**
- "Population-scale values / the population-scale cost grid were not computed" became the committed population-scale facts: break-even about $0.60, full mail still wins at one cent, no intervals (F-10b, A2). This covers the story ×7, `short_version`, the docs "Two-arm scale convention" paragraph, the captions and the key concept.
- The X-learner values changed to the committed 5.70 [−5.71, 17.32] / $4,554 [$2,203, $7,297] / +$529 in `story.yaml`. The old values moved to Measured alternatives as superseded. The docs row is byte-identical, with a note (F-10c, A4).
- "Highest curve area yet lowest budget value" was dropped (F-10d, A5).
- "Mails 10,653 emails for ~61 of ~145" became the scale-free "among the customers who actually got the email, the top quarter accounts for about 61 of the 145" (A3). This touches the old Exact numbers line and the docs "Headline economics" bullet.
- "X-learner … combines them by propensity" became "blends the two by the chance of being emailed … replaced the estimate with the known 0.5" (`models.py:128-131`).
- "Cannot tell learners apart" became precise: on curve area, all three paired differences span zero; on money, T beats response narrowly but not X (A7).
- The CUPED effect was restated at six decimals (+0.006805 / +0.006808) in the story. The docs bullet is kept verbatim (A13).
- Docs ranking paragraph: "**T-learner's value advantage IS established**" was kept as a claim, in plain case.
- The `objectives` "In plain terms" card (contact fatigue, COGS exclusion) was dropped. Both facts live in `results` and Limits.

**Values added from committed artifacts.**
- `reports/metrics.json`:
  - `analysis.cost_sensitivity.population_scale`: scale factor 2.0, break-even 0.5998, and rows at $0.01 / $0.10 / $0.20 / $0.30 / $0.50 (32,632 / 28,797 / 24,535 / 20,274 / 12,294 [11,751], 90% at $0.50).
  - `analysis.cost_sensitivity.rows`: $0.005, $0.02 and $0.05 rows (16,316 / 15,677 / 14,399).
  - `analysis.ci.pairs`: `t_learner - x_learner` money [−$222, +$4,366] and Qini [−5.88, 18.14]; `response - x_learner` Qini [−5.37, 19.87].
  - `x_learner`: 5.70 / $4,554 / +$529, with intervals [−5.71, 17.32] and [$2,203, $7,297].
  - `analysis.power.mde`: 0.20 points.
  - `analysis.deciles`: decile 1 predicted 2.50 against measured 1.11; decile 10 predicted −0.83 against measured +0.33.
  - `analysis.cuped.conversion.ate_naive/ate_cuped`: 0.006805 / 0.006808.
  - `multi_arm.policy_value`: IPW single-arm $21,134 [$14,152, $28,473]; random DR $11,207 [$8,259, $14,499] and IPW $10,580 [$7,526, $13,809]; mail-everyone rows; mail-everyone-Mens − best-arm DR $31,363 [$20,206, $43,192]. These were in the README, not the old story.
  - Planning gain +$6,152 (36,253 − 30,101).
- Derived from `t_learner.profit_at_budget` and `random.profit_at_budget`: 61 and 36 incremental conversions in the top and random quarters (A3).
- `reports/figures/eda_segment_profile.json`: prior spend 240.88 / 242.54 / 242.84, which gives "$241 to $243" and "within about two dollars of $242".
- `docs/data-registry/hillstrom.md`: the "Surburban" spelling, and the channel values phone / web / both.
- `DESIGN.md:40-41` and `models.py:128-131`: the X-learner propensity change (A9).
- The superseded X-learner row comes from `metrics.json` at `2c23aa20` (Measured alternatives).

**Diagram fences.** Kept: `10-uplift-judging` (background; needs the A6 spec edits), `auto-10-uplift-experimentation-3` (data). Removed: `auto-10-uplift-experimentation-2` (objectives, redundant), `auto-10-uplift-experimentation-4` (conclusions, unlabelled sample-scale "profit", redundant). A10 gives the reasons.

**Headline surfaces (`check_headline_numbers.py`).** `_m10` and `_m10_metrics_ci` list `README.md` (the project README) and `story.yaml`. All six strings are in the new `story.yaml`, with the two U+2212 forms verified. The project README is untouched. The docs page is not a listed surface, but it carries `2,812`, `42,613`, `+$718`, `+$4,767`, `−$13,125` and `−$5,808` anyway.
