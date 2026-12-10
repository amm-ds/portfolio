# 05 · Churn Modeling with Production-Grade sklearn Pipelines

**Domain:** Classical ML · **Data:** IBM telco churn (7,043 rows, 26.5% churn)
with a seeded synthetic CI path · **Status:** working showcase

> On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353).

The 601 and 1,035 values are modeled cost units on one 1,409-row holdout, not
realized ROI. The output is a priced contact list. A false alarm costs one retention voucher;
a missed churner costs five. Accuracy prices those mistakes alike, so the
project optimizes decision cost instead. One fitted `sklearn.Pipeline` applies
outlier caps, missingness indicators, imputation, scaling, and one-hot encoding
in both training and serving.

## Acceptance gates

- Select models and thresholds from training-side cross-validation/OOF
  predictions, then freeze them before holdout scoring.
- Compare every candidate under the same FP=1/FN=5 cost model; report cost
  beside ROC-AUC, macro F1, and calibration error.
- Bootstrap the exact frozen policy against contact-everyone; keep
  logistic-at-0.5 as a point-cost comparator.
- Treat the synthetic twin as an offline pipeline test, never business evidence.

## Key results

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
claim that isotonic calibration always helps.

![Holdout cost across thresholds; stars mark training-side OOF-frozen policies, including the served isotonic policy at 601 cost units versus the flat 1,035 contact-everyone line](../assets/projects/05-ml-pipeline-churn/business_cost_curve.png){ width="100%" }

The served policy costs **601 versus 1,035**, a 41.9% reduction in modeled cost.
For outside placement, this project's single holdout split has ROC-AUC 0.829–0.839 (including the 0.829 logistic arm), just below published IBM Telco results of 0.840–0.846 for tuned XGBoost, CatBoost, and LightGBM. The repeated-split study also reports logistic regression at 0.845 and tabular foundation models at 0.848–0.850 as 10-split means, not single-split scores; no CatBoost or TabPFN arm was run here ([arXiv:2611.12942](https://arxiv.org/abs/2611.12942), Table 17; [arXiv:2607.10260](https://arxiv.org/abs/2607.10260), Table VIII).
The paired cost delta against contact-everyone is −434 with 95% CI [−508, −353],
using 2,000 paired holdout resamples at fixed thresholds (stored in committed
`reports/metrics.json → analysis`, `reports/sensitivity.json`, `reports/demo_payload.json`,
and `reports/figures/bootstrap_ci.json`, aligned with `dvc.lock`). Against logistic-at-0.5,
the paired cost delta is −90 with 95% CI [−159, −26] (`cost_delta_ci_logreg`).
`analysis.cost_permutation_importance` scores model features (excluding demographics) on
business-cost increase at `t = 0.175` (`tenure_months +408.3`, `contract +243.9`,
`monthly_charges +94.7`, `internet_service +44.6`), and `analysis.slices_calibrated` records
fairness slices at the served `0.175` policy. This interval estimates
customer-row sampling variation only, not model-search or threshold-selection
instability.
Across 20 repeated splits with the threshold re-selected each time, the delta's
median is −392 with 95% range [−439, −340] (`reports/repeated_splits.json`).
A second baseline contacts only month-to-month customers. Against this contract
rule, the served-minus-baseline cost margin has median −23 per split and range
−67 to +28 across the same 20 splits; the served model loses on 4 of 20.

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
churners and all 9 two-year churners (`0 / n=9`). Longer-contract recall
therefore remains a fresh-data rollout gate.

### Additional diagnostic figures

![Real telco churn by contract, charges, and tenure](../assets/projects/05-ml-pipeline-churn/eda_churn_profile.png){ width="100%" }

![Raw versus isotonic reliability diagram on the 1,409-row holdout (ECE 0.028 to 0.016)](../assets/projects/05-ml-pipeline-churn/calibration_curve.png){ width="100%" }

![Precision-recall curves versus the 26.5% no-skill prevalence floor](../assets/projects/05-ml-pipeline-churn/precision_recall_curve.png){ width="100%" }

![Decision-curve net benefit versus threshold probability](../assets/projects/05-ml-pipeline-churn/decision_curve.png){ width="100%" }

![Holdout permutation importance (F1 decrease, 5 repeats)](../assets/projects/05-ml-pipeline-churn/permutation_importance.png){ width="100%" }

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
- Evidence covers one operator and 21 columns; transfer is unmeasured.

## Artifacts and links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/05-ml-pipeline-churn/README.md) — full results and reproduce commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/05-ml-pipeline-churn/DESIGN.md) — requirements and experiment history
- `story.yaml` — canonical eight-section case study
- `reports/metrics.json`, `data/operating_policy.json`, and
  `reports/sensitivity.json` — exact policies and measurements
- `reports/figures/` — interactive figures; `reports/report.html` — standalone report
- Dataset card: [data-registry/telco-churn](https://amm-ds.github.io/portfolio/data-registry/telco-churn/)
