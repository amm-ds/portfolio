# 04 · NLP Classification with Transformers

**Domain:** Deep learning NLP · **Data:** AG News (real, HuggingFace `fancyzhx/ag_news`) ·
**Status:** Working showcase

> AG News: committed reference selects the cascade; replication selects transformer instead (validation macro-F1 0.9602 → 0.9577; fresh 0.9529 → 0.9519). Reference: 22/1,000 fresh reviews, $0.023671 cloud-equivalent. License: research purposes.
>
> The headline cascade decision flips on re-run even though the divergence stays within the 0.003 replication tolerance. Bounded-test improvement still holds in the replication; only fresh non-regression fails.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification)

The committed cascade delta is +0.001 macro-F1: no measurable change, not
established superiority. A per-row replication instead has a fresh delta of
−0.0011 macro-F1, with paired 95% interval [−0.0081, +0.0060] (McNemar b = 6,
c = 7, p = 1.000), so that replication delta is not distinguishable from zero.
The dollar figure is a rate-card estimate rather than an observed cloud bill.

The task is to sort English headline-plus-description items into four topics.
A transformer predicts every item; only predictions below the validation-fitted
confidence threshold τ=0.6 receive batched LLM review. TF-IDF + logistic
regression remains the cheaper baseline.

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
reviews, $0.037022 cloud-equivalent) show macro-F1 **0.9459 → 0.9478** (+0.0018
[−0.0002, +0.0040]; McNemar b = 41, c = 27, p = 0.114). The full-test cascade
gain is **not distinguishable at n = 6,600**; the cascade stays the selected
policy with that caveat. Exact artifacts:
`projects/04-nlp-classification/reports/llm_cascade.json` (committed reference),
`reports/llm_cascade_paired_ci.json` (replication interval), and
`reports/llm_cascade_full_test.json` (full-test frozen-τ evaluation).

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

![Controlled data-scale ladder: test macro-F1 rises with training rows on the same MPS protocol](../assets/projects/04-nlp-classification/scale_ladder.png){ width="100%" }

### Training, calibration, and errors

In `training_curve`, read the two histories separately: the solid two-epoch
headline run and the dotted four-epoch probe have different learning-rate
schedules. The star marks only the headline endpoint. The probe peaks at
validation macro-F1 0.9477 in epoch 3, then declines while validation loss
rises; extra epochs overfit rather than establish a better champion.

![Separate full-data histories: the two-epoch headline run and the four-epoch probe, which peaks in epoch 3 and then overfits](../assets/projects/04-nlp-classification/training_curve.png){ width="100%" }

Temperature scaling is implemented, but neither the fitted temperature nor a
before/after ECE pair is committed, so no calibration improvement is claimed.
In `confusion_matrix_selected`,
Business → Sci/Tech is the dominant bounded-test error at 25 of 250 Business
items. The selected bounded model records 25/250 and the full-data model 14/250;
more data reduces but does not remove this ambiguity.

![Actual versus predicted topics for the selected bounded model; Business to Sci/Tech remains the dominant confusion](../assets/projects/04-nlp-classification/confusion_matrix_selected.png){ width="100%" }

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

- The evidence covers English-only, single-label items with four clean topics;
  hybrid Business/Sci-Tech articles need a multi-label contract.
- Committed cascade deltas are small and cover 44 reviews on fixed splits. The
  separate replication's fresh delta is −0.0011, with paired 95% interval
  [−0.0081, +0.0060] (McNemar p = 1.000). That inconclusive replication does
  not justify reviewing every item with an LLM.
- Published [XLNet results](https://arxiv.org/abs/1906.08237) report about 95.5%
  accuracy on the full AG News test set. Locally scored on all 7,600 AG News
  test rows (`reports/distilbert_full_test_7600.json`), this project's full-120k
  DistilBERT reaches **94.59%** macro-F1 / accuracy versus **94.79%** for the
  public [`textattack/distilbert-base-uncased-ag-news`](https://huggingface.co/textattack/distilbert-base-uncased-ag-news)
  checkpoint (paired bootstrap delta −0.0020, 95% CI [−0.0051, +0.0011],
  statistically indistinguishable).
- Serving speeds are machine-specific, and quantized quality is not measured on
  test data.

## Artifacts and reproduction

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification/README.md) — run ladder, protocol, and commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification/DESIGN.md) — requirements and design history
- `story.yaml` — canonical eight-section case study
- `reports/metrics.json` and `reports/llm_cascade.json` — committed measurements;
  `reports/selection.json` and `reports/fresh_holdout.json` are local, not committed
- `reports/figures/` — interactive figure payloads

```bash
uv run python -m nlp_classification.cli all
# Provider-backed selective review; not part of offline reproduction:
uv run python -m nlp_classification.cli llm-cascade
```

Dataset card: [data-registry/ag-news](https://amm-ds.github.io/portfolio/data-registry/ag-news/).
