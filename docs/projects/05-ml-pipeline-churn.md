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
