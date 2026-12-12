# Batch 2 draft: 05 · Churn modeling (`05-ml-pipeline-churn`)

Date: 2026-12-12
Designer: Claude Code (design sub-agent)
Status: draft for owner review, ready to port after the yes/no calls in § A
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` § 4 (05) and § 6 (F-05a, F-05b), exemplars `01-rag-agent` and `02-demand-forecasting`, and every committed 05 report.

The project directory is `projects/05-ml-pipeline-churn/`, and the docs page is `docs/projects/05-ml-pipeline-churn.md`. The plan calls it "05-churn-modeling".

**Story arc:** accuracy picks the wrong customers. The opening is a paradox: the contact-nobody policy is 73.5% accurate and the most expensive. Then the cost model, the headline ($601 against $1,035, a 95% interval of $353 to $508 on the saving, and a 20-split range of $340 to $439), and the honest counterweight: a month-to-month rule gets most of the same saving, and two-year churners are nearly invisible.

## A. Fact flags & notes

**A1. F-05a confirmed and fixed (story); a residue remains outside scope.** `reports/metrics.json` → `analysis.slices_calibrated` holds served-policy slices at t = 0.175 (overall cost 601, two-year recall 2/9, one-year 16/36, gender 0.881 / 0.901). The old story's Limits bullet ("Fairness numbers describe the raw model at its OOF-frozen threshold, not the served calibrated policy") was stale. The new bullet says the slices describe the served isotonic policy, with the raw model shown beside it. The docs page's Limits were already correct. Two places outside these two files still carry the stale claim:
- `DESIGN.md:66-67` says "Fairness slices remain explicitly attached to the raw policy rather than the served calibrated policy."
- `apps/showcase-web/src/diagrams/auto/05-ml-pipeline-churn-3.ts`, watch node: "Watch · row-resampling noise + raw-policy contract slices." I **dropped this fence** from `evaluation` (see A5).

I recommend a one-line DESIGN.md fix in the port commit. It is not a story file, so the owner decides.

**A2. F-05b is not traceable to a committed metric, so I did not use it as a beat. The hand-built background spec needs a one-line fix (blocking per guide § 9).** `t*=0.700` appears only in `DESIGN.md:146-147`, the changelog entry for 2026-10-15. That entry belongs to the holdout-selected protocol, which `DESIGN.md:164-165` marks "historical, test-selected evidence; … superseded by wave 15". No committed JSON report contains a synthetic-track threshold. `churnCycle.ts`'s `cut` node still says "Re-derived per regime — the synthetic track's t*=0.700 does not transfer." Because `05-churn-cycle` is the required background diagram, guide § 9 says to fix it in code rather than drop it. Proposed replacement fact, backed by committed artifacts (`reports/models/serving/meta.json`, `reports/metrics.json` `analysis.threshold_selection`):
> "Frozen from three-fold training OOF predictions before the holdout is scored."

The 0.700 value survives only in the docs page's new `## Development history`, labelled as belonging to the earlier protocol. The failure-to-fix beat I used instead is traceable: the **holdout-selected cutoff corrected to training-side OOF selection** (DESIGN.md changelog for 2026-11-16, `reports/repeated_splits.json` reproduction gate). It opens `evaluation` and leads `## What I would reuse`.

**A3. New flag F-05c: the logistic-at-0.5 interval exists, and the old story said it did not (claim corrected; needs a yes).** `reports/metrics.json` → `analysis.cost_delta_ci_logreg` gives point −90, 95% CI [−159, −26], 2,000 resamples, significant. The old story said "The committed reports do not retain a numeric interval against logistic-at-0.5, so this article does not quote one". Its Protocol and the docs acceptance gates also called logistic "a point-cost comparator without a retained interval". The docs page and project README already quote −90 [−159, −26]. The new story quotes it in `results` ("beats it by $90 … interval of $26 to $159") and in Exact numbers and Protocol. Still stale outside scope: `README.md:71-72` ("logistic-at-0.5 remains a point-cost comparator without a retained interval"), `DESIGN.md:62-63`, and `DESIGN.md:172-173` ("No numeric logistic interval is retained in the JSON reports"). That last line was probably true at the time of the 2026-11-16 changelog entry; `metrics.json` `_meta.created_at` is 2026-12-10.

**A4. New flag F-05d: raw OOF cost $2,440 traces only to a gitignored file.** `data/operating_policy.json` is ignored (`.gitignore:15`, `data/`). Calibrated OOF cost $2,425 is committed in `reports/models/serving/meta.json` (`training_oof_min_cost`). Raw $2,440 is not committed anywhere. I kept both values in Exact numbers and Protocol, because the old story had them, and added a disclosure modelled on the README's handling of $2,523: "which is local and not committed". Say drop, and I will cut $2,440 and keep $2,425.

**A5. Diagram fences: 4 kept, 1 dropped. I fact-checked every label against committed reports.**
- `05-churn-cycle` (background, required). Labels are correct apart from the F-05b fact (A2).
- `auto-05-ml-pipeline-churn-1` (objectives). Cost model FP 1 / FN 5, 41-point grid, argmin, saving and interval, stability against FN price: all correct.
- `auto-05-ml-pipeline-churn-2` (data). IBM mirror and twin, gates, stratified 80/20 at seed 42, 5,634 / 1,409: all correct.
- `auto-05-ml-pipeline-churn-4`, **moved from `conclusions` to `training`**, where the pipeline mechanism is told. Its labels (OutlierCapper, MissingValueIndicator, impute + scale, one-hot, ColumnTransformer, XGBoost) are correct.
- **Dropped:** `auto-05-ml-pipeline-churn-3` (evaluation). Its "raw-policy contract slices" label is stale (F-05a). No test requires it (`diagramSpecs.test.ts` checks only that referenced ids resolve), and the spec file stays. Its header says it was generated from story mermaid that no longer exists, so it cannot be regenerated. This follows the 01 precedent.

**A6. Figures moved.**
- `precision_recall_curve` moves from `eda` to `results`, beside the outside-placement sentence. It is a model output, not data exploration.
- `bootstrap_ci` moves from `conclusions` to `results`, where the headline interval lives.
- `results` now has 3 cards (the maximum), `eda` 1, `training` 3, and `conclusions` 0.
- Figure captions, `key_concepts` and `roadmap` are byte-identical to the current file.

**A7. The opening differs slightly from the plan's wording.** The plan's sentence ("…is 73.5% accurate, and it is the most expensive policy on the table") puts a non-scale number in the first sentence, which fails rubric item 1. The first sentence now carries the paradox without the number ("is right about most customers"). The 73.5% figure arrives in sentence two.

**A8. New observations from committed artifacts (needs a yes).**
- **The calibrated cutoff coincides with its holdout minimum.** Source: `reports/figures/business_cost_curve.json`. The holdout curve minima are $601 for isotonic (at the frozen 0.175), $619 for raw XGBoost (frozen 0.225 costs $644) and $611 for logistic (frozen 0.450 costs $655). I use this in `training` as the calibration beat ("on this split's holdout it turned out to be exactly the cheapest point"), hedged to one split, with the minima in Exact numbers labelled "diagnostics, not selections".
- **The break-even reasoning is mine, not a committed metric.** At FP 1 / FN 5, contacting is cheaper when p > 1/6, and 0.175 is the grid point next to 1/6. Exact numbers shows the arithmetic. At FN 8 the cutoff (0.150) sits above the 1/9 break-even, so I make no general claim.
- **The list arithmetic is derived from committed values.** It uses `analysis.slices_calibrated.overall` precision 0.4568 and recall 0.8904: 729 flagged, 333 caught, 396 wasted offers, 41 misses, 396 + 205 = 601, which reproduces the headline exactly. Prose says "about half … nine in ten".
- **Two-year false positives are derived.** Precision 0.105 on 2 true positives means 19 flagged and 17 who stay; cost 17 + 7 × 5 = 52 matches the slice cost.
- **Raw-model gender and senior slices** (`analysis.slices`: 0.834 / 0.829 / 0.898 / 0.808) are new to the story, in the results group table.

**A9. The demo profiles are labelled as profiles, not as real customers.** `reports/demo_payload.json` `customers` holds labelled demo profiles ("new month-to-month fiber customer", 0.5961; "loyal two-year DSL customer", 0.0345). The data section calls them "two customer profiles from the live demo".

**A10. Pipeline runtime: "well under a minute".** The source is the README reproduce comment ("~35 s"). It is not a committed metric, so I wrote it loosely. Cut it if you prefer.

**A11. `short_version` (224 characters).** It keeps the old sentence and adds the plan's optional repeated-split clause: "Across 20 re-run splits the saving's 95% range is $340 to $439." That needs containment edits (§ D).

**A12. Docs page structure.**
- All 19 table rows and all 8 PNG lines are byte-identical (checked by script).
- Two opening paragraphs in "I" replace the old third-person paragraph. They contain no code spans; `sklearn.Pipeline` became "scikit-learn pipeline".
- `## Key results` now opens with the direct answer and three behaviours, then the table.
- Each figure has a one-line lead-in. The decision-curve claim ("at or above treat-all at every threshold") was checked against `decision_curve.json`, with a minimum margin of +0.0002.
- A new `## Development history` holds the holdout-selected protocol (DESIGN.md changelog, 2026-10-15 and 2026-10-29), opening with the denominator warning.
- `## Limits` grows from 4 bullets to 7 to mirror the story; the 4 original bullets are byte-identical.
- The acceptance-gate bullet about logistic was updated (A3).
- No headings were renamed, and `grep` finds no inbound `#anchor` links to this page.

## B. Full `story.yaml`

Target: `projects/05-ml-pipeline-churn/story.yaml`. Replace the whole file. `roadmap`, `key_concepts` and `figure_captions` are byte-identical to the current file.

````yaml
project_id: 05-ml-pipeline-churn
short_version: |
  On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353). Across 20 re-run splits the saving's 95% range is $340 to $439.
sections:
- id: background
  text_md: |
    A churn model that predicts nobody will leave is right about most customers, and it is the most expensive policy on the table. On my held-out test customers it is 73.5% accurate, because most of them stay. It also misses everyone who leaves, and when a lost customer costs five times a retention offer, no policy I priced costs more.

    So I graded the contact list on cost instead. On IBM's public sample of 7,043 telco customers, boosted trees estimate each customer's chance of leaving, calibration aligns those chances with observed churn, and a cutoff chosen on training data alone decides who gets an offer.

    ```diagram 05-churn-cycle
    ```

    The cutoff is fixed before the held-out customers are scored, so the final bill is a test, not a fit.

    On that holdout the served policy costs **$601** against $1,035 for contacting everyone, 41.9% less, and the 95% bootstrap interval on the saving runs from $353 to $508. The caveat that matters most: calling only month-to-month customers gets most of the same saving.

    **In plain terms:** Choosing who to call by the cost of each mistake, not by accuracy, cuts the modeled cost of a retention campaign by about two fifths. A simple contract rule comes close, so the model's own edge is small.
  figures: []
- id: objectives
  text_md: |
    The retention team does not need to know who will leave. It needs a list of who to call, and every list makes two kinds of mistake. Calling a customer who would have stayed wastes an offer, and skipping a customer who leaves loses them. I priced the first mistake at $1 and the second at $5, and every candidate in this project is judged on the bill those prices produce.

    Those prices are an assumption, not a measurement, and the ratio between them matters more than the amounts. At five to one, a customer is worth an offer once their chance of leaving passes about one in six, because one wasted offer costs less than a sixth of a lost customer. The dollar figures throughout are modeled cost units on the held-out customers, not revenue or realized savings.

    ```diagram auto-05-ml-pipeline-churn-1
    ```

    Every candidate passes through the same prices and the same grid of cutoffs, so the comparison ranks models rather than pricing choices.

    I fixed four targets before scoring anything:

    - **One bill for every candidate.** Contacting everyone, logistic regression and boosted trees are all priced with the same two costs on the same holdout, because a comparison across different cost models would rank the prices, not the models.
    - **A cutoff from training data only.** The cutoff is chosen on out-of-fold predictions, where each training customer is scored by a model that never saw them, and it is saved before the holdout is read. Picking it on the holdout would make the final score part of the fit.
    - **An interval on the saving.** One holdout bill could be luck, so the saving against contacting everyone needs a bootstrap interval that excludes zero.
    - **A choice that survives a price change.** If the winner flips when a missed churner costs three or eight instead of five, the result depends on a number I made up, so I re-ran the whole choice at both.

    | Target | Why this bar | Result |
    |---|---|---|
    | Price every candidate with one cost model on one holdout | Otherwise the ranking compares pricing choices | 5 policies on the same 1,409 customers |
    | Choose the cutoff on training folds only | A holdout-picked cutoff turns the test into a fit | 0.175 from three-fold OOF predictions, frozen before scoring |
    | Bound the saving against contact-everyone | One bill could be luck | −$434, 95% interval −$508 to −$353 |
    | Re-check at other missed-churner prices | The 5-to-1 ratio is an assumption | Interval excludes zero at prices 3, 5 and 8 |
  figures: []
- id: data
  text_md: |
    The data is IBM's public telco churn sample: 7,043 customers of one operator, 21 columns each, and a flag for whether they left, which 26.5% did. I pinned the file by checksum, so a changed byte stops the pipeline instead of quietly changing the score, and the [dataset card](https://amm-ds.github.io/portfolio/data-registry/telco-churn/) records where it came from.

    The model uses four of those columns: how long the customer has stayed (tenure), the monthly charge, the contract type and the internet service. Two customer profiles from the live demo show the range. A month-to-month fiber customer four months in scores a 60% chance of leaving and goes on the list. A two-year DSL customer of almost five years scores 3% and does not.

    Before any split, five data-quality gates check the file: no more than one value in twenty may be missing for tenure or charges, values must sit inside allowed ranges, and the churn flag must have exactly two outcomes. All five pass on this file. They exist for the next one, a client's CRM extract, which goes through the same gates and stops the pipeline loudly if it fails them.

    ```diagram auto-05-ml-pipeline-churn-2
    ```

    The split in the diagram happens once, after the gates, and the holdout it creates is scored once, at the end.

    A stratified 80/20 split with a fixed seed gives 5,634 training customers and 1,409 held out, each with the same churn share. Inside the training rows, a separate fifth is set aside to fit only the calibration step, so calibration never sees the customers the trees learned from or the holdout.

    There is also a synthetic twin, and it is not evidence. It has 8.8% churn, planted missing values and one monthly charge of 9,999, and it exists so the automated tests can run the whole pipeline without a network. Every result in this article comes from the real customers.
  figures: []
- id: eda
  text_md: |
    Contract length separates churners more sharply than anything else in the file. Month-to-month customers left at 42.7% and two-year customers at 2.8%, with one-year contracts in between, as the chart beside this section shows.

    The other two panels point the same way. Customers who left paid more each month, about $74 against $61, and had stayed about half as long as those who remained.

    That pattern matters twice later. It means a plain rule, call every month-to-month customer, is a serious competitor rather than a strawman, and the results price it beside the model. It also marks where the model is weakest. Two-year customers rarely leave, so the holdout contains only 9 two-year churners among 336 two-year customers, and the model sees very few examples of what a departing long-contract customer looks like.

    The snapshot has one more property that limits everything after it: it has no dates. I cannot tell which customers left first, so I cannot test the model on later customers than the ones it learned from.
  figures: [eda_churn_profile]
- id: training
  text_md: |
    The first thing to go was the default cutoff. A classifier normally flags a customer when leaving is more likely than staying, a cutoff of 0.5, which is the right rule only when both mistakes cost the same. Here a missed churner costs five times a wasted offer, so a customer with a one-in-four chance of leaving is already worth calling, and the default leaves them off the list.

    ### The cutoff is chosen by price

    The fix is to treat the cutoff as a decision and price it. For each candidate I score every training customer with a model that never saw them, price a grid of 41 cutoffs on those out-of-fold scores, and save the cheapest before the holdout is opened. Accuracy never enters the calculation.

    Logistic regression shows the effect with the model held fixed. Its cutoff moved from 0.5 to 0.450, and its holdout bill fell from $691 to $655 without a single change to the model.

    The cost function is short. Look for the two prices on the confusion counts and the argmin over the grid:

    ```python
    def business_cost(y_true, proba, threshold, fp_cost, fn_cost) -> float:
        y_pred = (proba >= threshold).astype(int)
        _tn, fp, fn, _tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
        return fp_cost * float(fp) + fn_cost * float(fn)

    def cost_curve(cfg, y_true, proba):
        costs = np.array(
            [
                business_cost(y_true, proba, t, cfg.fp_cost, cfg.fn_cost)
                for t in cfg.threshold_grid
            ],
            dtype=float,
        )
        return costs, float(cfg.threshold_grid[int(np.argmin(costs))])
    ```

    Excerpt from [evaluate.py](https://github.com/amm-ds/portfolio/blob/main/projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py).

    ### Calibration puts the cutoff where the prices say

    Boosted trees (XGBoost) ranked customers better than logistic regression, but their raw scores ran off the observed churn rates. A cutoff tuned on scores like that is tuned to their quirks, and it can land in the wrong place on new customers.

    So I added isotonic calibration, a step-shaped correction that maps raw scores onto observed churn rates, fitted on the slice of training data the trees never learned from. On the holdout the expected calibration error (ECE), the average gap between predicted and observed churn, fell from 0.028 to 0.016.

    The cutoff is where that pays off. The calibrated model's cheapest training-side cutoff is 0.175, next to the one-in-six break-even the prices imply, and on this split's holdout it turned out to be exactly the cheapest point on the served model's curve. The raw trees' training-side cutoff, 0.225, missed their holdout best, and the frozen policy's bill fell from $644 raw to $601 calibrated.

    Calibration has a price of its own. It merges many scores into ties, so ranking quality dips slightly (ROC-AUC 0.839 to 0.832). I accepted that because the list is set by the cutoff, not the ranking, and calibration lowered the bill at all three mistake prices I tested.

    ### One artifact from raw row to score

    A model trained on clean columns breaks on the first messy export, and the synthetic twin's charge of 9,999 is the kind of row that would wreck a scaler. Every preparation step therefore lives inside one fitted scikit-learn pipeline: extreme values are capped at training-time limits, missing values are flagged before they are filled, numbers are scaled and categories become indicator columns.

    ```diagram auto-05-ml-pipeline-churn-4
    ```

    Because those steps sit inside the saved model, the serving API accepts a raw CRM row and applies exactly the preparation the model was trained with.

    Shuffling one column at a time shows what the model leans on. Tenure and contract dominate, internet service is a distant third, and monthly charges add little once the other three are known.

    One gap in the record: the boosted-tree settings come from an earlier search whose log was not kept, and the committed run reused them without searching again. The choice of model rests on training-side cost, not on a recorded search.
  figures: [business_cost_curve, calibration_curve, permutation_importance]
  metrics_keys: [naive_majority, logreg_threshold_0.450, selected_model, selected_model_calibrated]
- id: evaluation
  text_md: |
    The most serious threat to this score was one I built in myself. In earlier versions the cutoff was chosen by looking at the holdout bill, and a cutoff picked that way always looks good on the customers that picked it.

    I moved the choice to training-side out-of-fold predictions, wrote the frozen cutoffs to a policy file, and made the evaluation and serving code load that file rather than search for a cutoff of their own. The rerun produced the same $601 bill. I report that as an observation, not a target, and I retired every interval from the earlier protocol.

    **The interval could be too narrow.** The bootstrap resamples held-out customers with the cutoff fixed, so it measures which customers happened to land in the holdout, not the luck of the cutoff search. To cover that, I re-ran the whole procedure on 20 fresh splits, refitting the calibrated model and re-choosing the cutoff each time. Before pricing any new split, the script re-ran the committed split and had to reproduce its bill, its contact-everyone cost and its cutoff exactly. It did.

    **The baseline could be too easy.** Contacting everyone is the obvious comparator and a weak one. So the served policy is also compared, on the same customers, with logistic regression at its default cutoff and with the month-to-month rule the exploration suggested, across all 20 splits.

    **The average could hide a group.** A policy can look cheap overall while failing a whole segment. I sliced recall and cost by contract, gender and senior status for the served policy itself, not only for the raw model, because the two cutoffs flag different customers.

    **The snapshot has no future.** No control here can stand in for a test on later customers, because the data has no dates. That gap stays open until the data owner provides a time-stamped feed, and Limits states it in full.
  figures: []
- id: results
  text_md: |
    Calling only the customers the model flags beats calling everyone, by more than the noise can explain. On the held-out customers, scored once, the served policy costs **$601** against $1,035 for contacting everyone, and the paired bootstrap's 95% interval on the saving runs from $353 to $508. That interval holds the cutoff fixed, so I re-ran the whole procedure on 20 fresh splits with the cutoff re-chosen each time: the median saving was $392, the 95% range $340 to $439, and every split saved money.

    The committed split sits on the favorable side of that range, so the headline is a good draw rather than a typical one.

    The list itself names about half of the held-out customers and catches nine in ten of those who leave. Most of the bill is offers to customers who would have stayed, which is the trade the prices ask for.

    Most of the saving comes from targeting at all. Logistic regression at its default cutoff already costs about a third less than contacting everyone. The served policy beats it by $90 on the same customers, with an interval of $26 to $159, so the priced cutoff, the trees and calibration together add a smaller edge that is still clear of zero.

    **A contract rule comes close.** Calling every month-to-month customer and nobody else is the policy a retention manager could write without a model. Across the 20 splits the served policy beat that rule by a median of $23 per split, and it lost on one split in five.

    On the split where the model fared worst, the rule cost $651 against the model's $679. The model's own contribution is real on average but small, and a single split cannot show it reliably.

    **Long-contract churners are almost invisible.** The holdout holds 9 customers on two-year contracts who left. The served policy catches 2 of them, and the raw model before calibration catches none. One-year contracts fare better but still poorly, with fewer than half of their churners caught, against nearly all month-to-month churners.

    At these prices the gap is partly the cost model working as designed. To catch those two, the policy also sent 17 offers to two-year customers who stayed, because so few of them leave. Nine churners are too few to estimate recall with any precision, so this is a rollout gate on fresh data, not a measured rate. Gender shows no comparable gap: recall is about the same for women and men.

    **The choice survives a change of prices.** When a missed churner costs three or eight instead of five, the cutoff moves, as it should, and the saving against contacting everyone stays clear of zero at both.

    The ranking chart beside this section shows both models' precision well above the base churn rate across the range of recall. For outside placement, my single split's best ROC-AUC, 0.839, sits just below the 0.840 to 0.846 that two published benchmarks report for tuned boosted trees on the same dataset ([first](https://arxiv.org/abs/2611.12942), [second](https://arxiv.org/abs/2607.10260)). I ran no CatBoost or tabular foundation model, so I claim no rank.

    The whole pipeline runs end to end in well under a minute. The first table prices every policy on the same holdout; the second breaks the served and raw policies down by group.

    | Policy (cutoff frozen on training folds) | Cutoff | ROC-AUC | F1 (macro) | ECE | Holdout cost ($) |
    |---|---|---|---|---|---|
    | contact everyone (fixed) | 0.000 | 0.5000 | 0.2098 | – | 1,035 |
    | logistic, default | 0.500 | 0.8292 | 0.7022 | – | 691 |
    | logistic, OOF-frozen | 0.450 | 0.8292 | 0.6796 | – | 655 |
    | selected raw XGB | 0.225 | 0.8387 | 0.6981 | 0.028 | 644 |
    | selected + isotonic ← served | 0.175 | 0.8317 | 0.6745 | **0.016** | **601** |

    | Group (holdout churners) | Served recall at 0.175 | Raw recall at 0.225 | Served cost ($) | Raw cost ($) |
    |---|---|---|---|---|
    | Month-to-month (329) | 0.957 | 0.918 | 416 | 431 |
    | One-year (36) | 0.444 (16 of 36) | 0.250 (9 of 36) | 133 | 168 |
    | Two-year (9) | 0.222 (2 of 9) | 0.000 (0 of 9) | 52 | 45 |
    | Female (193) | 0.881 | 0.834 | 308 | 314 |
    | Male (181) | 0.901 | 0.829 | 293 | 330 |
    | Senior (98) | 0.929 | 0.898 | 101 | 115 |
    | Not senior (276) | 0.877 | 0.808 | 500 | 529 |
    | All (374) | 0.890 | 0.832 | 601 | 644 |

    **In plain terms:** Pricing the call list beats calling everyone on every split I tried. A rule that calls only month-to-month customers gets most of the way there, and the model almost never flags a long-contract customer who is about to leave, so both need checking on fresh data before rollout.
  figures: [bootstrap_ci, fairness_slices, precision_recall_curve]
- id: conclusions
  text_md: |
    ## What I would reuse

    The mistake I would not repeat is choosing the cutoff on the test set. Early versions of this project read the holdout bill to pick the cutoff, which made the holdout bill part of the fit. **If you tune a decision threshold, choose it on out-of-fold training predictions, save it to a file, and make evaluation and serving load that file.** Then neither can quietly re-tune on the data it is supposed to judge.

    **Price the rule an expert would write before you claim a model's saving.** Against contacting everyone, this model saves about two fifths of the bill. Against calling month-to-month customers only, it saves a median of $23 per split and sometimes loses. Without that comparison the article would overstate what the model adds.

    **Calibrate before you set a cost cutoff.** On calibrated scores the training-side cutoff landed next to the break-even the prices imply, and it moved in the expected direction when the prices moved. On raw scores, the training-side cutoff missed the holdout's cheapest point.

    **Slice the policy you serve, not the model you trained.** My fairness numbers once described the raw model at its own cutoff. The served policy flags different customers, and on two-year contracts the difference is between catching none and catching some.

    **Ship the preparation inside the model.** One fitted pipeline turns a raw CRM row into a score, so the serving API and a client's extract cannot drift from what training saw.

    ## Limits

    - Final metrics come from one random snapshot split. Bootstrap resamples do not capture model-search or threshold-selection instability. Across 20 repeated splits with the threshold re-selected each time, the cost delta has median −$392 and 95% range −$439 to −$340; the committed split (−$434) sits inside that range, on its favorable side, and the headline keeps it.
    - The snapshot has no time axis, so it supports no drift, seasonality or causal claim. Temporal validation waits for a time-stamped feed from the data owner.
    - Costs encode an assumed 1-versus-5 mistake price. They are modeled cost units, not revenue, savings realized in production, or ROI.
    - Fairness slices describe the served isotonic policy at its OOF-frozen 0.175 threshold, with the raw model at 0.225 shown beside it. Contract-length recall stays low on longer contracts even under the served policy: 0.444 one-year (16 of 36) and 0.222 two-year (2 of 9), against 0 of 9 for the raw model. Nine two-year churners are too few for a stable recall estimate, so longer-contract recall is a rollout gate on fresh data.
    - A month-to-month-only contact rule captures most of the saving. Served-minus-rule cost has median −$23 per split, range −$67 to +$28, and the served model loses on 4 of 20 splits.
    - The XGBoost settings come from an earlier search whose record was not kept; the selection artifact records zero trials and no search score. No CatBoost or tabular foundation-model arm was run.
    - The source covers one operator and 21 columns; the pipeline uses 4 model features. Transfer to other customer bases is plausible, not measured.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/05-ml-pipeline-churn/) holds every figure, and the [live demo](https://amm-ds.github.io/portfolio/demos/churn-sandbox/) lets you move the cutoff yourself and watch the bill change.

    ## Exact numbers

    Cost model. FP means false positive, a customer contacted who would have stayed. FN means false negative, a churner the list misses:

    | cost parameter | value | meaning |
    |---|---|---|
    | FP cost | $1 | one retention offer / false alarm |
    | FN cost | $5 | one lost customer |
    | holdout churn rate | 26.5% | 374 of 1,409 customers |
    | threshold grid | 41 points (0.00–1.00) | training-side OOF cost search |

    The served list flags 729 of 1,409 holdout customers and catches 333 of 374 churners (`analysis.slices_calibrated.overall`: precision 0.457, recall 0.890), so its cost is 396 wasted offers × $1 plus 41 missed churners × $5 = $601.

    Contact-nobody, the opening's policy: 1,035 of 1,409 holdout customers stay, so it is 73.5% accurate, and it misses all 374 churners for a cost of $1,870 at $5 each. Every candidate's holdout cost curve reaches $1,870 at a cutoff of 1.0, the highest point on each curve. Contact-everyone (`naive_majority` in `reports/metrics.json`) is 26.5% accurate and costs $1,035. Break-even reasoning: with an offer at $1 and a lost customer at $5, contacting a customer with churn probability p is cheaper when 1 − p < 5p, that is p > 1/6.

    Headline bootstrap (`analysis.cost_delta_ci`): the exact calibrated policy minus contact-everyone is −$434, 95% CI [−$508, −$353], over 2,000 paired holdout resamples at fixed thresholds. Against logistic-at-0.5 (`analysis.cost_delta_ci_logreg`), the paired delta is −$90, 95% CI [−$159, −$26], 2,000 resamples. Cost falls $1,035 → $601 (−41.9%) against contacting everyone.

    Repeated splits (`reports/repeated_splits.json`, seeds 1000–1019): each split refits the calibrated model and re-selects its threshold from its own stratified three-fold OOF predictions. Cost delta against contact-everyone: median −$392 (−391.5), 95% range [−$439, −$340] (−438.6 to −340.4, linear percentiles), minimum −$441, maximum −$338, all below zero. Re-selected thresholds: median 0.175, range 0.15 to 0.225, 4 distinct values. Reproduction gate: seed 42 reproduced calibrated cost 601, naive cost 1,035 and threshold 0.175 exactly before any new split was priced. Month-to-month-only rule: median cost $667.5, median delta −$367.5 against contact-everyone; served-minus-rule median −$23 per split, range −$67 to +$28; the served model loses on 4 of 20 splits (seeds 1004, 1008, 1010 and 1014; seed 1004: rule $651, model $679).

    Holdout cost curves (`reports/figures/business_cost_curve.json`): the minimum over the 41-point grid is $611 for logistic, $619 for raw XGBoost and $601 for the isotonic model. The OOF-frozen cutoffs cost $655 (logistic, 0.450), $644 (raw, 0.225) and $601 (isotonic, 0.175), so only the calibrated cutoff coincides with its holdout minimum. These minima are diagnostics, not selections.

    Isotonic calibration ties many scores, which reduces ranking resolution; this explains the small ROC-AUC decrease from 0.8387 to 0.8317 while calibration error and frozen-policy cost improve.

    Cost-model sensitivity, re-scored via `cli sensitivity` into `reports/sensitivity.json`, re-freezes each cutoff from the same persisted training OOF predictions before scoring the holdout:

    | FN cost | served threshold | served cost | contact-everyone cost | delta 95% CI |
    |---|---|---|---|---|
    | 3 | 0.250 | 514 | 1,035 | [−581, −456] |
    | 5 | 0.175 | 601 | 1,035 | [−508, −353] |
    | 8 | 0.150 | 718 | 1,035 | [−418, −204] |

    Calibration helps at all three tested prices: raw → calibrated cost $518 → $514 at FN 3, $644 → $601 at FN 5, and $725 → $718 at FN 8. Every contact-everyone interval excludes zero.

    Feature importance on the selected model. Holdout F1 decrease after shuffling one column, five repeats: tenure 0.213, contract 0.174, internet service 0.088, monthly charges 0.033. Business-cost increase at t = 0.175, demographics excluded (`analysis.cost_permutation_importance`): `tenure_months` +408.3, `contract` +243.9, `monthly_charges` +94.7, `internet_service` +44.6.

    External placement: this project's single holdout split has ROC-AUC 0.829–0.839 (including the 0.829 logistic arm), just below published IBM Telco results of 0.840–0.846 for tuned XGBoost, CatBoost and LightGBM. The repeated-split study also reports logistic regression at 0.845 and tabular foundation models at 0.848–0.850 as 10-split means, not single-split scores; no CatBoost or TabPFN arm was run here ([arXiv:2611.12942](https://arxiv.org/abs/2611.12942), Table 17; [arXiv:2607.10260](https://arxiv.org/abs/2607.10260), Table VIII).

    Exploratory profile (`reports/figures/eda_churn_profile.json`, all 7,043 customers): churn rate 42.7% month-to-month, 11.3% one-year, 2.8% two-year; mean monthly charge $74.4 for churners against $61.3 for stayers; mean tenure 18.0 months against 37.6. Holdout contract mix: 773 month-to-month (329 churners), 300 one-year (36), 336 two-year (9). The served policy flags 19 two-year customers, 2 of them churners (precision 0.105, slice cost $52).

    Record. CV means cross-validation, which estimates training performance on held-out folds. For expert readers, `n_estimators` counts trees, `learning_rate` scales each tree's contribution, `max_depth` limits tree depth, and `subsample` sets the fraction of rows used:

    | record | detail |
    |---|---|
    | selected model | XGBoost with n_estimators 211, learning_rate 0.0309, max_depth 3, subsample 0.5187; the selection artifact records zero trials and no search score, and its parameters come from an earlier search whose record was not kept; the isotonic twin uses only the train-side calibration split |
    | operating policy | stratified three-fold OOF predictions on all 5,634 training rows; raw OOF cost $2,440 versus calibrated $2,425, a small training-side advantage; threshold 0.175 frozen before holdout scoring and loaded unchanged by evaluation and serving |
    | fairness slices | served isotonic at t=0.175 (`analysis.slices_calibrated`, plotted in `fairness_slices.json` alongside raw XGBoost at t=0.225): served gender recall 0.881 female / 0.901 male; senior recall 0.929 versus 0.877 non-senior; contract recall 0.957 month-to-month, 0.444 one-year (misses 20/36), 0.222 two-year (catches 2/9, misses 7/9), total cost 601; raw XGBoost at t=0.225 scores 0.918 / 0.250 / 0.000 (misses 27/36 one-year and 0/9 two-year), total cost 644 |

    ## Protocol

    - **Split:** stratified `80/20` at seed 42 → `5,634` training rows and the `1,409`-row holdout, scored once. The raw selected base learner fits on `80%` of training rows; the separate `20%` fits isotonic calibration.
    - **Threshold selection:** stratified three-fold OOF predictions price `41` grid points spaced by `0.025`. Raw OOF cost is `$2,440` versus `$2,425` calibrated, so the training-side calibrated advantage is small. The calibrated figure is committed in `reports/models/serving/meta.json` (`training_oof_min_cost`); both persist in `data/operating_policy.json`, which is local and not committed, before evaluation or serving.
    - **Judging:** one cost model and one holdout; `ROC-AUC`, macro F1, business cost at each frozen policy, and `10`-bin ECE; fairness slices on contract, gender, and senior status for both the served isotonic policy (`analysis.slices_calibrated`) and the raw model (`analysis.slices`).
    - **Uncertainty:** paired bootstraps use `2,000` resamples at fixed thresholds to compare the exact calibrated policy with contact-everyone and with logistic-at-0.5. They measure row-sampling variation, not selection instability; the 20 repeated splits in `reports/repeated_splits.json` add threshold re-selection.
    - **Synthetic twin:** `8.8%` churn, planted nulls, and one `9,999` outlier charge provide `CI` evidence only.
    - **Worked examples:** demo profiles and their served churn probabilities (0.5961 for the month-to-month fiber customer, 0.0345 for the two-year DSL customer) come from `reports/demo_payload.json` `customers`; the contract and charge profile from `reports/figures/eda_churn_profile.json`; slices from `reports/metrics.json` `analysis`; the rule-versus-model splits from `reports/repeated_splits.json` `splits`; holdout cost curves from `reports/figures/business_cost_curve.json`. The earlier holdout-selected protocol and its retired intervals are recorded in DESIGN.md.

    **In plain terms:** For a retention team, a priced call list is a safe step up from calling everyone, though a simple contract rule gets most of the same gain. Before rollout, the open questions are whether the saving holds on later customers and whether long-contract churners get caught at all.
  figures: []
roadmap:
- status: shipped
  title: Pin one reproducible panel and twin
  detail: Use 5,634 training and 1,409 holdout rows; keep the synthetic twin separate.
- status: shipped
  title: Choose the cutoff from OOF cost
  detail: Freeze 0.175 from three-fold training predictions; holdout cost is $601.
- status: shipped
  title: Bound savings with bootstraps
  detail: Use 2,000 paired resamples; the 95% cost-delta CI is −$508 to −$353.
- status: shipped
  title: Re-freeze the cutoff as prices move
  detail: Cutoffs are 0.250, 0.175, 0.150 at missed-churner prices 3, 5, 8.
- status: next
  title: Gate rollout on owner data
  detail: 'Gate: on a later time-stamped cohort, re-check cost and contract-group recall.'
key_concepts:
- '**Decision cost**: Price false alarms and missed churners separately, then tune the model on the bill rather than accuracy.'
- '**Cost-ratio sensitivity**: The served threshold moves when a missed churner''s price moves. The cutoff is a policy choice,
  not a constant.'
- '**Calibration before serving**: Isotonic fitting is flexible calibration learned on a train-side split so predicted probabilities
  better match observed churn rates.'
- '**The data-quality gate checklist**: Missing-value, range, and two-outcome target checks must pass before fitting or scoring.'
- '**Frozen-policy evaluation**: Select thresholds from training-side OOF predictions, persist them, and only then score the
  reserved holdout. Bootstrap resampling estimates row noise at those fixed policies.'
figure_captions:
  eda_churn_profile: Real telco churn by contract, charges, and tenure. Month-to-month churn is 42.7% versus 2.8% for two-year
    contracts. Synthetic extreme-value and NaN, or not-a-number, fixtures are separate evidence for automated software checks.
  calibration_curve: Raw versus isotonic reliability on the 1,409-row holdout. Reliability compares predicted probabilities
    with observed rates. Isotonic improves ECE, or expected calibration error, 0.028 → 0.016; the separately frozen policies
    cost 644 → 601.
  precision_recall_curve: Logistic and selected-model precision-recall curves with the dashed no-skill baseline at the 26.5%
    prevalence floor. Ranked probabilities lift precision well above that floor across recall levels.
  business_cost_curve: Holdout cost across thresholds for each candidate. Stars mark training-side OOF-frozen policies, not
    holdout optima. The served isotonic policy costs 601 versus the constant 1,035 line for fixed contact-everyone.
  permutation_importance: Holdout decrease in F1, the combined precision-recall measure, after shuffling one column. Five
    repeats include error bars. Tenure (0.213), contract (0.174), internet service (0.088), and monthly charges (0.033) rank in that order.
  fairness_slices: Served isotonic slices at OOF-frozen threshold t=0.175 (cost 601) plotted alongside raw XGBoost at t=0.225
    (cost 644). Served contract recall is 0.957 month-to-month, 0.444 one-year (16/36), and 0.222 two-year (2/9); raw misses
    all 9 two-year churners (labeled 0 / n=9). Gender recall stays level (0.881 F / 0.901 M).
  bootstrap_ci: Two thousand paired holdout resamples of the exact calibrated policy minus fixed contact-everyone. The cost-delta
    95% confidence interval [−508, −353] excludes zero. It does not include model or threshold-selection variance.
````

## C. Full `docs/projects/05-ml-pipeline-churn.md`

Target: `docs/projects/05-ml-pipeline-churn.md`. Replace the whole file.

````markdown
# 05 · Churn Modeling with Production-Grade sklearn Pipelines

**Domain:** Classical ML · **Data:** IBM telco churn (7,043 rows, 26.5% churn)
with a seeded synthetic CI path · **Status:** working showcase

> On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353). Across 20 re-run splits the saving's 95% range is $340 to $439.

A churn model that predicts nobody will leave is right about most customers,
and it is the most expensive policy on the table. On the 1,409 customers I held
out for the final test, it is 73.5% accurate because most of them stay, and it
misses all 374 who leave. With a wasted retention offer priced at 1 and a missed
churner at 5, that is a bill of 1,870, more than any policy I priced.

So I graded the contact list on cost instead of grading the model on accuracy.
Boosted trees estimate each customer's chance of leaving, isotonic calibration
brings those chances in line with observed churn, and a cutoff chosen on
training data alone decides who gets an offer. The 601 and 1,035 values are
modeled cost units on one 1,409-row holdout, not realized ROI. One fitted
scikit-learn pipeline applies outlier caps, missingness indicators, imputation,
scaling and one-hot encoding in both training and serving, so the serving API
accepts a raw CRM row.

## Acceptance gates

- Select models and thresholds from training-side cross-validation/OOF
  predictions, then freeze them before holdout scoring.
- Compare every candidate under the same FP=1/FN=5 cost model; report cost
  beside ROC-AUC, macro F1, and calibration error.
- Bootstrap the exact frozen policy against contact-everyone and against
  logistic-at-0.5, and re-run the whole procedure on repeated splits to cover
  threshold-selection noise.
- Treat the synthetic twin as an offline pipeline test, never business evidence.

## Key results

Calling only the customers the model flags beats calling everyone by more than
the noise explains. The served policy costs **601 versus 1,035**, a 41.9%
reduction in modeled cost. The paired cost delta against contact-everyone is
−434 with 95% CI [−508, −353], using 2,000 paired holdout resamples at fixed
thresholds. Because that interval holds the threshold fixed, I also re-ran the
procedure on 20 repeated splits with the threshold re-selected each time: the
delta's median is −392 with 95% range [−439, −340], every split saves money,
and the committed split sits inside that range on its favorable side.

Three behaviours sit behind that number:

- **Most of the saving comes from pricing the decision.** Logistic regression
  at its default 0.5 cutoff already costs 691. Against it, the served policy's
  paired cost delta is −90 with 95% CI [−159, −26] (`cost_delta_ci_logreg`),
  a smaller edge that still excludes zero.
- **A one-line contract rule comes close.** Contacting only month-to-month
  customers gives a median delta of −367.5 against contact-everyone across the
  same 20 splits, versus −391.5 for the model. The served-minus-rule margin has
  median −23 per split and range −67 to +28, and the model loses on 4 of 20.
- **Long-contract churners are nearly invisible.** The served policy catches 2
  of the 9 two-year churners in the holdout, and the raw model catches none
  (see Cost sensitivity and fairness below).

The stratified seed-42 split produces 5,634 training rows and one 1,409-row
holdout. A separate 20% training carve-out fits isotonic calibration. The
thresholds below are training-side OOF-frozen, not holdout optima; lower business
cost is better.

| Run | Threshold | ROC-AUC | F1 (macro) | ECE | Business cost |
|---|---|---|---|---|---|
| Contact everyone (fixed) | 0.000 | 0.5000 | 0.2098 | – | 1,035 |
| Logistic, default | 0.500 | 0.8292 | 0.7022 | – | 691 |
| Logistic, OOF-frozen | 0.450 | 0.8292 | 0.6796 | – | 655 |
| Selected raw XGB | 0.225 | 0.8387 | 0.6981 | 0.028 | 644 |
| **Selected + isotonic ← served** | **0.175** | **0.8317** | **0.6745** | **0.016** | **601** |

The selection artifact records XGBoost with zero trials and no search score;
its parameters come from an earlier search whose record was not kept. On the
holdout, isotonic calibration improves ECE 0.028 → 0.016 and the
separately frozen policy cost 644 → 601. These are measured outcomes here, not a
claim that isotonic calibration always helps. On this split the calibrated
model's training-side cutoff (0.175) is also the cheapest point on its own
holdout curve (601), while the raw and logistic cutoffs miss their holdout
minima (619 and 611); the minima are diagnostics, not selections.

The cost curves show why a cutoff, not a ranking, decides the bill: every
candidate climbs to 1,870 when it contacts nobody, and the stars mark the
cutoffs frozen from training data.

![Holdout cost across thresholds; stars mark training-side OOF-frozen policies, including the served isotonic policy at 601 cost units versus the flat 1,035 contact-everyone line](../assets/projects/05-ml-pipeline-churn/business_cost_curve.png){ width="100%" }

For outside placement, this project's single holdout split has ROC-AUC 0.829–0.839 (including the 0.829 logistic arm), just below published IBM Telco results of 0.840–0.846 for tuned XGBoost, CatBoost, and LightGBM. The repeated-split study also reports logistic regression at 0.845 and tabular foundation models at 0.848–0.850 as 10-split means, not single-split scores; no CatBoost or TabPFN arm was run here ([arXiv:2611.12942](https://arxiv.org/abs/2611.12942), Table 17; [arXiv:2607.10260](https://arxiv.org/abs/2607.10260), Table VIII).

The headline interval and its companions are stored in committed
`reports/metrics.json → analysis`, `reports/sensitivity.json`, `reports/demo_payload.json`,
and `reports/figures/bootstrap_ci.json`, aligned with `dvc.lock`.
`analysis.cost_permutation_importance` scores model features (excluding demographics) on
business-cost increase at `t = 0.175` (`tenure_months +408.3`, `contract +243.9`,
`monthly_charges +94.7`, `internet_service +44.6`), and `analysis.slices_calibrated` records
fairness slices at the served `0.175` policy. The bootstrap interval estimates
customer-row sampling variation only, not model-search or threshold-selection
instability; the 20-split rerun is stored in `reports/repeated_splits.json`.

The bootstrap distribution shows how far the saving can move when only the
held-out customers are resampled; zero sits well outside it.

![Two thousand paired holdout resamples of the exact served policy minus contact-everyone; the 95% cost-delta interval is −508 to −353](../assets/projects/05-ml-pipeline-churn/bootstrap_ci.png){ width="100%" }

### Cost sensitivity and fairness

Changing the missed-churner price re-freezes the cutoff from the same training
OOF predictions before holdout scoring:

| FN cost | Served threshold | Served cost | Contact-everyone cost | Delta 95% CI |
|---|---|---|---|---|
| 3 | 0.250 | 514 | 1,035 | [−581, −456] |
| 5 | 0.175 | 601 | 1,035 | [−508, −353] |
| 8 | 0.150 | 718 | 1,035 | [−418, −204] |

`fairness_slices` plots the **served isotonic policy** at its OOF-frozen `0.175`
threshold (`analysis.slices_calibrated`, total cost 601) alongside the raw XGB
model at `0.225` (cost 644). Under the served policy, contract recall is 0.957
for month-to-month, 0.444 for one-year (16/36 caught, 20 missed), and 0.222 for
two-year contracts (2/9 caught, 7 missed), while gender recall stays nearly
level (0.881 female / 0.901 male). The raw model misses 27 of 36 one-year
churners and all 9 two-year churners (`0 / n=9`). To catch its 2 two-year
churners, the served policy also flags 17 two-year customers who stay, because
so few of them leave. Nine churners are too few for a stable recall estimate, so
longer-contract recall remains a fresh-data rollout gate.

### Additional diagnostic figures

The churn profile is where the contract story starts: month-to-month customers
churn at 42.7% against 2.8% on two-year contracts.

![Real telco churn by contract, charges, and tenure](../assets/projects/05-ml-pipeline-churn/eda_churn_profile.png){ width="100%" }

Calibration narrows the average gap between predicted and observed churn
rates on the holdout.

![Raw versus isotonic reliability diagram on the 1,409-row holdout (ECE 0.028 to 0.016)](../assets/projects/05-ml-pipeline-churn/calibration_curve.png){ width="100%" }

Both models keep precision well above the base churn rate across the range of
recall.

![Precision-recall curves versus the 26.5% no-skill prevalence floor](../assets/projects/05-ml-pipeline-churn/precision_recall_curve.png){ width="100%" }

Both models' net benefit stays at or above contact-everyone (treat-all) at every
threshold shown.

![Decision-curve net benefit versus threshold probability](../assets/projects/05-ml-pipeline-churn/decision_curve.png){ width="100%" }

Tenure and contract carry most of the model's signal; monthly charges add little
once the other features are known.

![Holdout permutation importance (F1 decrease, 5 repeats)](../assets/projects/05-ml-pipeline-churn/permutation_importance.png){ width="100%" }

The slices show the long-contract blind spot under both the served and the raw
policy, and no comparable gap by gender.

![Served isotonic (t=0.175) vs raw XGBoost (t=0.225) fairness slices; zero-height raw two-year bar labeled 0 / n=9](../assets/projects/05-ml-pipeline-churn/fairness_slices.png){ width="100%" }

### Data-quality record

All five gates pass on the pinned real snapshot. The synthetic twin separately
exercises missing values and extreme charges in CI.

| Gate | Column | Contract | Observed | Status |
|---|---|---|---|---|
| Null rate ≤ 5% | tenure_months | ≤ 0.050 | 0.000 | Pass |
| Null rate ≤ 5% | monthly_charges | ≤ 0.050 | 0.000 | Pass |
| Range [0, 240] | tenure_months | Within bounds | [0.0, 72.0] | Pass |
| Range [0, 10,000] | monthly_charges | Within bounds | [18.25, 118.75] | Pass |
| Binary {0, 1} | churned | Within bounds | [0.0, 1.0] | Pass |

## Development history

The numbers in this section come from an earlier protocol that chose
thresholds on the holdout itself. Do not combine them with the final results
above. DESIGN.md records them in its changelog.

- **Holdout-selected thresholds (2026-10-15 and 2026-10-29).** When the real
  telco data became the primary track, the operating threshold was picked on
  holdout cost. That protocol reported a cost of 1,035 → 601 and a bootstrap
  delta of −416 [−485, −343], and FN = 3/5/8 sensitivity of 510/601/699 at
  thresholds 0.200/0.175/0.100 (deltas −547/−416/−344, CIs [−618, −474],
  [−485, −343], [−426, −258]). Under it, the raw model beat the calibrated one
  at FN = 8 (691 vs 699). The synthetic track's threshold under that protocol
  was 0.700 against 0.175 on telco, one reason the cutoff is re-derived per
  dataset rather than carried over.
- **Training-side OOF thresholds (2026-11-16).** I moved threshold selection to
  three-fold OOF predictions on the training rows, persisted the frozen policy,
  and made evaluation, sensitivity and serving load it. The served cost came
  out at 601 again, an observed regeneration rather than a target, and every
  earlier interval was retired.
- **Fairness on the served policy.** Fairness slices were first reported for
  the raw model only. They now cover the served isotonic policy
  (`analysis.slices_calibrated`), which is what the Limits below describe.

## Limits

- Final metrics come from one random snapshot split. Bootstrap intervals omit
  selection instability; the 20-split rerun bounds it (median −392, 95% range
  [−439, −340]), and the committed split sits inside that range on its
  favorable side. No time axis supports drift or seasonality claims.
- Cost units encode an assumed 1-versus-5 mistake price; they are not revenue,
  savings realized in production, or ROI.
- Contract-length recall remains low on longer-term contracts even under the
  served calibrated policy (0.444 one-year, 0.222 two-year; raw XGB missed all
  9 two-year churners).
- Nine two-year churners are too few for a stable recall estimate, so
  longer-contract recall is a rollout gate on fresh data, not a measured rate.
- A month-to-month-only contact rule captures most of the saving: the
  served-minus-rule margin has median −23 per split (range −67 to +28), and the
  model loses on 4 of 20 splits.
- The XGBoost settings come from an earlier search whose record was not kept;
  no CatBoost or tabular foundation-model arm was run.
- Evidence covers one operator and 21 columns; transfer is unmeasured.

## Artifacts and links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/05-ml-pipeline-churn/README.md) — full results and reproduce commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/05-ml-pipeline-churn/DESIGN.md) — requirements and experiment history
- `story.yaml` — canonical eight-section case study
- `reports/metrics.json`, `data/operating_policy.json`, and
  `reports/sensitivity.json` — exact policies and measurements
- `reports/repeated_splits.json` — 20 repeated splits with re-selected thresholds
  and the month-to-month rule baseline
- `reports/figures/` — interactive figures; `reports/report.html` — standalone report
- Dataset card: [data-registry/telco-churn](https://amm-ds.github.io/portfolio/data-registry/telco-churn/)
````

## D. `short_version` (README & index sync)

New `short_version` (224 characters, under the 280 limit; schema-validated with `portfolio_core.story.load_story`):

```text
On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353). Across 20 re-run splits the saving's 95% range is $340 to $439.
```

The first sentence is unchanged. The second is the plan's optional repeated-split clause, worded as a 95% range because 340 and 439 are the 2.5th and 97.5th percentiles; the observed extremes are 338 and 441.

Containment edits. Replace the text only, nothing else:

1. **`README.md:54`** (root projects row). Replace the old sentence that sits before `<br>Stack: pipeline-embedded preprocessing, calibrated probabilities, fairness slices |` with the new `short_version`, and keep the `<br>Stack: …` tail byte-identical.
2. **`docs/projects/index.md:17`**. Replace the old sentence that sits before `<br>Pinned: cuts retention-campaign cost 41.9% vs contact-everyone (CI excludes zero); …` with the new `short_version`, and keep the `<br>Pinned: …` tail byte-identical.
3. **`docs/projects/05-ml-pipeline-churn.md`** blockquote. Already done in § C.
4. Run `uv run python scripts/gen_story_short.py && uv run python scripts/gen_story_short.py --check` to regenerate `apps/showcase-web/src/lib/storyShort.ts`, then `uv run python scripts/check_short_copy.py --check`.

No change is needed in the project `projects/05-ml-pipeline-churn/README.md`. It already carries every protected string (`601`, `1,035`, `392`, `439`, `340`).

Recommended follow-ups outside the two story files (owner decides; none of them blocks the prose):

- **`apps/showcase-web/src/diagrams/churnCycle.ts`, `cut` node (F-05b).** Replace the fact "Re-derived per regime — the synthetic track's t*=0.700 does not transfer." with "Frozen from three-fold training OOF predictions before the holdout is scored." Guide § 9 treats a stale hand-built background spec as a fix before ship.
- **`DESIGN.md:66-67` (F-05a residue).** "Fairness slices remain explicitly attached to the raw policy…" should say that the slices cover the served isotonic policy (`analysis.slices_calibrated`) and the raw model.
- **`README.md:71-72`, `DESIGN.md:62-63`, `DESIGN.md:172-173` (F-05c).** "logistic-at-0.5 remains a point-cost comparator without a retained interval" should cite `analysis.cost_delta_ci_logreg` (−90, [−159, −26]).

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Opening makes you want to read on | Pass | Paradox opener: "A churn model that predicts nobody will leave is right about most customers, and it is the most expensive policy on the table." No number in the first sentence; 73.5% arrives in sentence two (A7). |
| 2 | Each mechanism is told as problem → fix → evidence | Pass | `training`: default 0.5 cutoff (failure) → priced OOF grid (fix) → logistic 0.5 → 0.450 (example) → $691 → $655 (evidence). Raw scores off observed rates (failure) → isotonic on a held-apart slice (fix) → ECE 0.028 → 0.016 and the cutoff at the holdout minimum on this split (evidence, hedged). Messy rows (failure, the 9,999 charge) → one fitted pipeline (fix). `evaluation`: holdout-picked cutoff (failure) → frozen policy file (fix) → reproduction gate (example) → same $601, intervals retired (evidence). |
| 3 | Each section from `data` onward has a real example | Pass | data: two demo profiles (0.5961, 0.0345). eda: 42.7% against 2.8%, and 9 two-year churners among 336. training: logistic cutoff move and calibrated cutoff. evaluation: reproduction gate. results: seed 1004 ($651 rule against $679 model), 2 of 9 two-year churners, 17 wasted two-year offers. conclusions: the holdout-cutoff mistake. Every source is named in Protocol → "Worked examples". |
| 4 | No narrative paragraph has more than 4 numbers | Pass | Only the two headline paragraphs exceed 4: `background` (6) and the first paragraph of `results` (10). Checked per paragraph by script. |
| 5 | Each caveat is stated once, fully, where it bites | Pass | Contract rule: full in `results`, Limits; pointer in background ("calling only month-to-month customers gets most of the same saving") and conclusions lesson. Two-year blind spot: full in `results`, Limits; pointers in eda, card. Single split: full in `results` headline, Limits; pointer in `evaluation`. No time axis: eda, evaluation pointer ("Limits states it in full"), Limits. Cost units: objectives, Limits. |
| 6 | Each card adds a consequence | Pass | 3 cards (background, results, conclusions); 0 digits in each; none restates its section's opener. |
| 7 | Every number is accounted for | Pass | § E.3. |

Bold section openers: **0 of 8** (was 7). Section-link transitions: **0** (was 7). Plural voice ("we", "our", "us", "the owner", "the author"): **0** in both files (was 6). Em dashes in `story.yaml`: **0**. The 75-word bold `results` opener and all figure and diagram tours ("Follow the cycle…", "The churn-profile figure shows…", "Follow the measurement chain…") are gone. Code spans in main-section prose: **0** (was 121).

### E.2 Scratch gate results

Run on a scratch copy outside the repo (`<scratchpad>/lint/projects/05-ml-pipeline-churn/story.yaml`, which is `§ B` verbatim):

```text
$ uv run python scripts/lint_story_language.py --projects-root <scratchpad>/lint/projects
lint-story-language: 1 stories — 0 errors, 0 warnings
```

- Schema: `portfolio_core.story.load_story` loads it (8 sections, captions match rendered figures, roadmap titles and details within limits).
- `short_version`: 224 characters, at most 280.
- Protected strings in `story.yaml`: `601` ✓ `1,035` ✓ `392` ✓ `439` ✓ `340` ✓. They are in `results` prose, Limits and Exact numbers.
- `roadmap`: byte-identical to the current file (regex block compare and parsed equality). `key_concepts` and `figure_captions` are also unchanged.
- Docs page: 19/19 table rows and 8/8 PNG lines byte-identical; the blockquote equals `short_version`; `## Data-quality record` kept.
- Diagram fences: `05-churn-cycle`, `auto-05-ml-pipeline-churn-1`, `-2` and `-4` are all registered in `diagrams/index.ts` and `diagrams/auto/index.ts`.

Not run, because they need the port: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check`, `check_docs.py`, `mkdocs build --strict`, and the web tests. The implementer runs them after porting § B, § C and § D.

Word counts (lint parser, code spans counted):

| Section | Old words | New words | Old density | New density | Longest sentence |
|---|---:|---:|---:|---:|---:|
| `background` | 143 | 213 (cap 220) | 9.1 | 3.8 | 37 |
| `objectives` | 195 | 408 | 5.1 | 0.6 | 33 |
| `data` | 256 | 316 | 5.5 | 3.2 | 38 |
| `eda` | 217 | 172 | 3.7 | 3.5 | 31 |
| `training` | 475 | 573 | 8.2 | 2.6 | 37 |
| `evaluation` | 249 | 315 | 5.2 | 1.0 | 35 |
| `results` | 303 | 761 | **15.5** | **3.8** | 38 |
| **Main thread** | **1,838** | **2,758** (budget 4,200) | | | |
| `conclusions` (collapsed audit ledger) | 1,093 | 1,826 | 8.0 | 11.2 (not linted) | |

Docs page: 1,146 → 1,940 words. Most of the growth is the opening scene, the results lead, figure lead-ins, Development history and three new Limits bullets.

### E.3 Truth ledger (guide § 10.2)

The extraction used numeric tokens (`[−\-+]?\d[\d,]*(\.\d+)?`, sign-normalised) and backticked spans from the old files, searched in the new ones.

**Old `story.yaml` → new `story.yaml`.**

| Missing token | Disposition |
|---|---|
| `256` (from `` `sha256` ``) | Formatting variant: "pinned the file by checksum". The SHA-256 is in `docs/data-registry/telco-churn.md:24` and `README.md:221`. |
| `-3` (sign variant) | Formatting variant: `3` is present (FN cost 3, sensitivity table). |
| Backticked numbers (`` `$601` ``, `` `0.175` ``, `` `42.7%` `` …, 75 spans) | Formatting variant (rule 5): every value is present without backticks. Checked by script; only the 7 spans below are missing even without backticks. |
| `` `$416` `` `` `$133` `` `` `$431` `` `` `$168` `` `` `$45` `` (slice costs) | Formatting variant: present as `416`, `133`, `431`, `168`, `45` in the results group table, under the header "Served cost ($)" / "Raw cost ($)". |
| `` `ColumnTransformer` `` | Duplicate: it is a node label of `auto-05-ml-pipeline-churn-4`, now rendered in `training`, and appears in `README.md:38,57`. The prose says "one fitted scikit-learn pipeline". |
| `` `sha256` `` | See `256` above. |

**Old `docs/projects/05-ml-pipeline-churn.md` → new docs page.** All numeric tokens are present.

| Missing token | Disposition |
|---|---|
| `` `sklearn.Pipeline` `` | Formatting variant: the opening may carry no code spans (guide § 8.2), so it is now "scikit-learn pipeline". It stays at `README.md:4,22`. |

**Claims changed on purpose.**
- Limits: the stale raw-only fairness bullet was replaced with the served-policy statement (F-05a, A1).
- The logistic-at-0.5 interval: "not retained / not quoted" became −$90 [−$159, −$26] (F-05c, A3). The story Protocol "Uncertainty" bullet and the docs acceptance gate were updated to match.
- Story Limits gained three bullets carried from the docs page and README: cost units are not ROI, the month-to-month rule margin, and XGBoost settings without a recorded search. The fairness bullet now adds "Nine two-year churners are too few for a stable recall estimate".
- Background card: "cuts retention cost by 42%" became "about two fifths"; "assuming a lost customer costs 5×" moved to the prose.
- The `eda` "Use both figures under the same judging rules" bullet list, with its metric definitions (ROC-AUC, macro F1, precision, recall), was dropped from prose. Its judging rules live in `objectives`, and the metrics live in Protocol "Judging" and the tables. "The base rate is the overall churn share" survives as the PR-curve caption's "26.5% prevalence floor".

**Values added from committed artifacts.**
- `reports/metrics.json`: `analysis.cost_delta_ci_logreg` (−90, [−159, −26]); raw-model gender and senior slices (recall 0.834, 0.829, 0.898, 0.808; costs 314, 330, 115, 529); served gender and senior costs (308, 293, 101, 500); holdout contract mix and churners (773/329, 300/36, 336/9); `cost_permutation_importance` (+408.3, +243.9, +94.7, +44.6, previously in the docs page and README only).
- Derived from `analysis.slices_calibrated`: overall list of 729 flagged, 333 caught, 396 + 41 × 5 = 601; two-year 19 flagged, 17 stay, precision 0.105.
- `reports/repeated_splits.json`: median −391.5, p2.5 −438.6, p97.5 −340.4, min −441, max −338, all below zero; thresholds median 0.175, range 0.15–0.225, 4 distinct; reproduction gate matched (601 / 1,035 / 0.175); rule median cost 667.5 and delta −367.5; losing seeds 1004, 1008, 1010, 1014; seed 1004 rule $651 against model $679.
- `reports/figures/business_cost_curve.json`: holdout minima 611 / 619 / 601; every curve reaches 1,870 at a cutoff of 1.0.
- `reports/figures/eda_churn_profile.json`: one-year churn 11.3%; means $74.4 / $61.3 and 18.0 / 37.6 months (previously rounded to $74 / $61 and 18 / 38).
- `reports/demo_payload.json` `customers`: 0.5961 and 0.0345 (the prose rounds them to 60% and 3%).
- `reports/sensitivity.json`: unchanged values (518 / 725 raw costs were already present).
- Arithmetic, not an artifact: the p > 1/6 break-even (A8).
- README reproduce note: "well under a minute" (A10).
- Docs only, from `DESIGN.md` changelog (Development history): −416 [−485, −343]; 510/601/699 at 0.200/0.175/0.100; deltas −547/−416/−344; CIs [−618, −474], [−485, −343], [−426, −258]; raw 691 against calibrated 699 at FN = 8; synthetic t* 0.700.

**Diagram fences.** Kept: `05-churn-cycle` (background; needs the F-05b one-line spec fix), `auto-05-ml-pipeline-churn-1` (objectives), `auto-05-ml-pipeline-churn-2` (data), `auto-05-ml-pipeline-churn-4` (moved from conclusions to training). Removed: `auto-05-ml-pipeline-churn-3` (evaluation), because its stale "raw-policy contract slices" label conflicts with F-05a.

**Headline surfaces (`check_headline_numbers.py`).** `_m05` (`601`, `1,035`) and `_m05_repeated` (`392`, `439`, `340`) list only `README.md` and `story.yaml` as surfaces. All five strings are in the new `story.yaml`. The project README is untouched. The docs page is not a listed surface, but it carries all five anyway.
