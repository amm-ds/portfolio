# 04 · NLP Classification with Transformers

**Domain:** Deep learning NLP · **Data:** AG News (real, HuggingFace `fancyzhx/ag_news`) ·
**Status:** Working showcase

> The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification)

This project evaluates a **hybrid text-classification pipeline** for sorting English news headlines and descriptions into four AG News topics: a fast local transformer classifies every article, and only predictions below a validation-fitted confidence threshold (**τ=0.6**) escalate to a hosted LLM reviewer. The benchmark climbs a cost-ordered ladder — majority/random floors, TF-IDF + logistic regression, bounded and full-data DistilBERT, and selective LLM review — to verify whether each step earns a statistically reliable gain.

- **Data:** 127,600 AG News articles (120,000 train / 7,600 test; research-only licence), split into a 3.6k bounded sample, full 108k split, shared 1,000-row bounded test, and disjoint 1,000-row fresh holdout.
- **Transformer baseline:** Full-data DistilBERT reaches **0.9460** bounded-test macro-F1 and **0.9529** on the fresh holdout; TF-IDF + logistic regression remains the cheaper **0.8714** baseline (~40× faster on CPU).
- **LLM cascade outcome:** In the committed run, reviewing **22 of 1,000** fresh articles moved macro-F1 from **0.9529 to 0.9539** (+0.001, **$0.023671** rate-card estimate — not an invoice), clearing the strict adoption rule. A per-row replication fell to **0.9519** (delta **−0.0011**, paired 95% interval **[−0.0081, +0.0060]**, McNemar **b = 6, c = 7, p = 1.000**), staying within the 0.003 replication tolerance yet flipping the selection back to the plain transformer.
- **Takeaway:** A review step touching ~2% of items and shifting ~1 answer in 1,000 cannot be validated on 1,000 rows; neither run establishes cascade superiority over the plain transformer.

## Acceptance gates

- Select the bounded candidate and cascade threshold on validation data only;
  gate cascade adoption on bounded-test improvement and fresh-holdout
  non-regression. For the full-data cascade, disclose that the bounded
  validation split is mostly in-sample for the routed model.
- Compare accuracy and macro-F1 on the same fixed splits. Macro-F1 gives each
  topic equal weight.
- Report selective-review counts, latency, and estimated token cost beside the
  quality delta; do not claim superiority without paired uncertainty.

## Key results

Neither policy wins on the evidence I have. The full-data transformer does the
real work, and the review step's effect is too small to measure on these
test sets.

- **The reviewer's changes cancel out.** In the per-row rerun it changed 13 of
  the 22 fresh answers it saw: 6 to the right topic and 7 away from it. Eight
  of the 13 swapped Business and Sci/Tech in one direction or the other.
- **The gate cannot see most mistakes.** The full-data transformer gets 47
  fresh articles wrong, and only 10 of them fall below τ=0.6, so even a perfect
  reviewer could fix at most about a fifth of them.
- **A bigger test leans the same way but does not settle it.** On the 6,600
  test rows outside the bounded set, the frozen gate sends 154 items to review
  and macro-F1 rises by +0.0018, but the paired interval still includes zero.
- **The transformer is in line with public work.** On all 7,600 test rows it
  ties a public DistilBERT checkpoint fine-tuned on AG News (see Limits).

The full 120k fine-tune of DistilBERT (seed 42, two epochs) reaches **0.9460
macro-F1** on the shared 1,000-row bounded test split and **0.9529** on the
disjoint 1,000-row fresh holdout. The ladder below uses the same bounded test
split; the rows are historical rungs, not independent experiments.

| Run | Accuracy | F1 macro |
|---|---|---|
| `naive_majority` | 0.2500 | 0.1000 |
| `random_uniform` | 0.2540 | 0.2533 |
| `baseline_tfidf_logreg` | 0.8720 | 0.8714 |
| `encoder_b` (roberta-base) | 0.8980 | 0.8982 |
| `distilbert` (bounded 3.6k) | 0.9020 | 0.9021 |
| `distilbert_tuned` (bounded; validation-selected HPO) | 0.9010 | 0.9011 |
| `distilbert_full_120k` | **0.9460** | **0.9460** |

Validation selects the HPO candidate by +0.0073 macro-F1, but its paired 95% CI
[−0.0048, +0.0204] crosses zero. The tuning result is therefore inconclusive.
Three seeded searches average 0.8910 ± 0.0042 validation macro-F1.

### Committed selected cascade

At τ=0.6, only lower-confidence full-data transformer rows go to LLM review,
batched eight rows per call. Test and fresh are scored after the threshold is
frozen; the fresh 1,000 are disjoint from bounded test. Bounded-test improvement
and fresh-holdout non-regression gate cascade adoption. **The threshold fit is
not held out from the full-data model:** 356 of the 400 bounded-validation rows
(89%) are in that model's training set, so the validation row is 89% in-sample.
The fresh risk-coverage curve has AURC 0.0068 with 95% CI [0.0037, 0.0106]
(`reports/risk_coverage/metrics.json`), showing that confidence ranks errors;
this does not establish that LLM review improves quality.

| Split | Transformer macro-F1 → cascade | Accuracy → cascade | Reviews |
|---|---:|---:|---:|
| Validation (89% in-sample) | 0.9601531 → 0.9602051 | 0.960 → 0.960 | 6 |
| Bounded test | 0.9460236 → 0.9490153 | 0.946 → 0.949 | 16 |
| Fresh holdout | 0.9529432 → 0.9539265 | 0.953 → 0.954 | 22 |

The 44 total reviews take 96.933 s and an estimated $0.023671 cloud-equivalent
across validation, test, and fresh. The committed fresh cascade gain is +0.001
macro-F1. The per-row replication instead has a −0.0011 fresh delta; its paired
95% interval is [−0.0081, +0.0060] (McNemar b = 6, c = 7, p = 1.000), so
neither small point delta establishes superiority. The replication reverses the
selection to **transformer**: validation macro-F1 moves **0.9602 → 0.9577** and
fresh macro-F1 **0.9529 → 0.9519**. On the full 7,600-row test partition scored
once at frozen τ=0.6 (`reports/llm_cascade_full_test.json`), the **6,600
disjoint rows** (154 reviews) show macro-F1 **0.9459 → 0.9477** (+0.0018,
paired 95% CI [−0.0003, +0.0042]; accuracy 0.9459 → 0.9477, +0.0018 [−0.0003,
+0.0042]; McNemar b = 37, c = 25, p = 0.162), and all **7,600 rows** (170
reviews, $0.037022 cloud-equivalent metered spend; $0.040781 at the rate card)
show macro-F1 **0.9459 → 0.9478** (+0.0018 [−0.0002, +0.0040]; McNemar b = 41,
c = 27, p = 0.114). The full-test cascade gain is **not distinguishable at
n = 6,600**; the cascade stays the selected policy with that caveat. Exact
artifacts: `projects/04-nlp-classification/reports/llm_cascade.json` (committed
reference), `reports/llm_cascade_paired_ci.json` (replication interval), and
`reports/llm_cascade_full_test.json` (full-test frozen-τ evaluation).

This chart shows the full-data transformer against the committed cascade on all
three splits, and below it both runs' fresh changes: the replication's interval
straddles zero.

![Committed cascade scores and separate fresh deltas for the committed run and replication; the replication interval includes zero](../assets/projects/04-nlp-classification/llm_cascade_comparison.png){ width="100%" }

### Controlled data scale

The scale ladder holds the device, seed, and hyperparameters fixed. Each tripling
of training rows adds +1.5 / +1.6 / +1.3 macro-F1 points on bounded test.
Same-rows CPU/MPS twins differ by 0.0002 test macro-F1, so device choice does not
explain the scale gain.

| Train rows | Run | Device | Val F1 | Test macro-F1 |
|---|---|---|---|---|
| 3.6k | `distilbert` (earlier bounded config) | CPU | 0.8880 | 0.9021 |
| 3.6k | `distilbert_scale_4000` | MPS | 0.8849 | 0.9019 |
| 10.8k | `distilbert_scale_12000` | MPS | 0.9120 | 0.9170 |
| 36k | `distilbert_scale_40000` | MPS | 0.9320 | 0.9331 |
| 108k | `distilbert_full_120k` | MPS | 0.9464 | **0.9460** |

This chart shows DistilBERT's bounded-test macro-F1 rising at every data step
on the same device and settings.

![Controlled data-scale ladder: test macro-F1 rises with training rows on the same MPS protocol](../assets/projects/04-nlp-classification/scale_ladder.png){ width="100%" }

### Training, calibration, and errors

The full-data training curve holds two separate histories: the solid two-epoch
headline run and the dotted four-epoch probe have different learning-rate
schedules. The star marks only the headline endpoint. The probe peaks at
validation macro-F1 0.9477 in epoch 3, then declines while validation loss
rises; extra epochs overfit rather than establish a better champion.

This chart shows, for the full-data DistilBERT, that a longer run peaks once
and then overfits.

![Separate full-data histories: the two-epoch headline run and the four-epoch probe, which peaks in epoch 3 and then overfits](../assets/projects/04-nlp-classification/training_curve.png){ width="100%" }

Temperature scaling is implemented, but neither the fitted temperature nor a
before/after ECE pair is committed, so no calibration improvement is claimed.
The gate runs on the full-data transformer's raw maximum softmax probability.

The two confusion matrices below come from different models on the same 1,000
bounded-test rows. For the selected bounded model (`distilbert_tuned`, trained
on the 3,600-row sample), Business → Sci/Tech is the dominant bounded-test
error at 25 of 250 Business items. The full-data model records 14/250; more
data reduces but does not remove this ambiguity. The selected bounded model's
misses include "Dell Exits Low-End China Consumer PC Market" (labelled Sci/Tech,
predicted Business) and "U.S. Misses Cut in Olympic 100 Free" (labelled World,
predicted Sports), both defensible readings of the headline.

This matrix is the selected bounded model, not the headline model: Business
read as Sci/Tech is its largest error.

![Actual versus predicted topics for the selected bounded model; Business to Sci/Tech remains the dominant confusion](../assets/projects/04-nlp-classification/confusion_matrix_selected.png){ width="100%" }

This matrix is the full-data headline model on the same rows, using the
transformer predictions saved in the per-row replication.

![The headline full-data model on the same bounded test rows; Business to Sci/Tech falls to 14 of 250](../assets/projects/04-nlp-classification/confusion_matrix_full_data.png){ width="100%" }

## Serving economics

These are one-machine Apple M4 Max CPU probes at batch size 1, n=200, not
production benchmarks. The dollar column is a **hypothetical API-equivalent**
calculation: a declared $1/M-input + $4/M-output rate card multiplied by
tokenizer counts. These local models incur no per-token API bill. The int8
quality scores are **in-sample**, measured on 2,000 training rows rather than
test data.

| Variant | Size (MB) | p50 latency (ms) | Throughput (pred/s) | Hypothetical API-equivalent $/1k | Accuracy | F1 macro |
|---|---|---|---|---|---|---|
| `tfidf_logreg` | 0.5 | 0.2 | 4477.8 | 0.0000 | 0.8720 | 0.8714 |
| `distilbert_tuned` fp32 (bounded) | 255.5 | 9.0 | 110.7 | 0.0656 | 0.9010 | 0.9011 |
| `distilbert_full_120k` fp32 | 255.5 | 8.7 | 112.5 | 0.0654 | 0.9460 | 0.9460 |
| `distilbert_full_120k` int8 (dynamic) | 132.3 | 13.2 | 77.6 | 0.0654 | —* | int8 − fp32 = +0.0010* |

\* The F1 delta is measured on the same 2,000 training rows (in-sample), not
on test data. Dynamic int8 halves model size but is slower than fp32 in this
probe. Data: `reports/latency_probe.json`.

## Limits

- The τ=0.6 threshold was fit on the bounded 400-row validation split, and 356
  of those rows (89%) are training rows for the full-data model it gates, so
  that fit is mostly in-sample. Test and fresh remain disjoint from its
  training set.
- Committed cascade deltas are small and cover 44 reviews on fixed splits. The
  separate replication's fresh delta is −0.0011, with paired 95% interval
  [−0.0081, +0.0060] (McNemar p = 1.000), and the 6,600-row full-test gain is
  not distinguishable at n = 6,600. That inconclusive evidence does not justify
  reviewing every item with an LLM.
- The selected-model confusion matrix and the quoted misclassifications come
  from the bounded, validation-selected model (`distilbert_tuned`), not the
  full-data headline model.
- Calibration is not measured: no fitted temperature or before/after ECE is
  committed, and the gate uses raw confidence.
- The evidence covers English-only, single-label items with four clean topics;
  hybrid Business/Sci-Tech articles need a multi-label contract.
- Published [XLNet results](https://arxiv.org/abs/1906.08237) report about 95.5%
  accuracy on the full AG News test set. Locally scored on all 7,600 AG News
  test rows (`reports/distilbert_full_test_7600.json`), this project's full-120k
  DistilBERT reaches **94.59%** macro-F1 / accuracy versus **94.79%** for the
  public [`textattack/distilbert-base-uncased-ag-news`](https://huggingface.co/textattack/distilbert-base-uncased-ag-news)
  checkpoint (paired bootstrap delta −0.0020, 95% CI [−0.0051, +0.0011],
  statistically indistinguishable).
- Serving speeds are machine-specific, and quantized quality is not measured on
  test data. Dollar figures are rate-card or metered estimates, not bills.

## Artifacts and reproduction

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification/README.md) — run ladder, protocol, and commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification/DESIGN.md) — requirements and design history
- `story.yaml` — canonical eight-section case study
- `reports/metrics.json` and `reports/llm_cascade.json` — committed measurements;
  `reports/selection.json` and `reports/fresh_holdout.json` are local, not committed
- `reports/llm_cascade_rows_20261126.jsonl` — per-row replication decisions;
  `reports/misclassification_examples.json` — bounded-model error examples
- `reports/figures/` — interactive figure payloads

```bash
uv run python -m nlp_classification.cli all
# Provider-backed selective review; not part of offline reproduction:
uv run python -m nlp_classification.cli llm-cascade
```

Dataset card: [data-registry/ag-news](https://amm-ds.github.io/portfolio/data-registry/ag-news/).
