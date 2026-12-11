# 04 · NLP Multi-class Classification with Transformers

**Status:** working showcase on the standard portfolio platform
(flagship projects are [01](../01-rag-agent/README.md) and [07](../07-open-data-mobility/README.md)).
**Domain:** Deep learning NLP · **Data:** AG News (real, HuggingFace `fancyzhx/ag_news`)

## Problem

Classify short news headlines + descriptions into four categories (World, Sports,
Business, Sci/Tech). The engineering question is not "can a transformer do this"
— it is **how much a fine-tuned DistilBERT actually buys you over a strong
classical baseline, on the same bounded data, trained with code you can read
line by line** on a laptop CPU.

## Design summary

Two approaches are trained on the **same seeded, stratified subsample** and
scored on the same bounded test split:

| Approach | Model | Trainable params | Why |
|---|---|---|---|
| Baseline | TF-IDF (word 1–2 grams, 8000 features) + LogisticRegression | ~32k | The honest bar any deep model must clear |
| Fine-tune | `distilbert-base-uncased` + fresh classification head, **hand-written PyTorch loop** | ~67M | The showcase: no `Trainer`, no callbacks |

The hand-written loop implements everything the frameworks usually hide:
AdamW, a **linear warmup + linear decay LR schedule written by hand**
(`lr_at_step`), per-epoch train/val loss and validation macro-F1, and early
stopping with patience 1 that restores the best `state_dict`.

**Bounded data contract:** full AG News is 120k train rows, far beyond a CPU
showcase. We download the real dataset once and draw a seeded
(`numpy.random.RandomState`), per-class stratified subsample:
**4000 train (3600 train / 400 val after a stratified carve-out) / 1000 test**.
That bound keeps the whole pipeline under ~15 minutes on CPU and is documented
in [`DESIGN.md`](DESIGN.md).

Data quality gates (`portfolio_core.dq`): zero empty texts, labels within
`[0, 3]`, checked per split, persisted to `data/dq_*.md`, enforced with
`raise_if_failed()`. The prepared snapshot carries a `DatasetContract`
(name, source, license, snapshot date, sha256, row count).

See [DESIGN.md](DESIGN.md) for requirements, options considered, and the
pipeline diagram.

## Results (real runs, this machine: CPU ladder, full-data run on Apple MPS)

Bounded test split: **1000 rows**, perfectly stratified (250 per class),
seed 42. Every run below is scored on that identical, shared split with the
platform's `classification_metrics` + weighted F1. Full numbers in
[`reports/metrics.json`](reports/metrics.json).

| # | Run | Accuracy | F1 macro | What it is |
|---|---|---|---|---|
| 1 | `naive_majority` | 0.2500 | 0.1000 | most frequent training class, always |
| 2 | `random_uniform` | 0.2540 | 0.2533 | seeded uniform chance floor |
| 3 | `baseline_tfidf_logreg` | 0.8720 | 0.8714 | TF-IDF (1–2g, 8k) + LogisticRegression |
| 4 | `encoder_b` | 0.8980 | 0.8982 | roberta-base, default hypers, 2 epochs |
| 5 | `distilbert` | **0.9020** | **0.9021** | DistilBERT, default hypers |
| 6 | `distilbert_tuned` | **0.9010** | **0.9011** | validation-selected HPO-retrained artifact (see below) |
| 7 | `distilbert_full_120k` | **0.9460** | **0.9460** | full 120k fine-tune on Apple-Silicon MPS |

### Committed selected policy: transformer + selective LLM cascade

The committed reference keeps the full-data transformer prediction at
confidence **τ=0.6** and sends only lower-confidence rows to `kimi-for-coding`
in **8-row batches**. It does not send every item to an LLM. Exact results from
[`reports/llm_cascade.json`](reports/llm_cascade.json):

| split | transformer macro-F1 → cascade | accuracy → cascade | reviews |
|---|---:|---:|---:|
| validation (89% in-sample) | 0.9601531 → 0.9602051 | 0.960 → 0.960 | 6 |
| bounded test | 0.9460236 → 0.9490153 | 0.946 → 0.949 | 16 |
| fresh 1,000, disjoint | 0.9529432 → 0.9539265 | 0.953 → 0.954 | 22 |

The 44 reviews across validation, test, and fresh holdout take **96.933 s** total
review latency and an estimated **$0.023671 cloud-equivalent**. The threshold is
fitted on the bounded 400-row validation split, but **356 of those rows (89%)
are in the full-data model's training set**; the validation row is therefore
mostly in-sample, not a held-out threshold-fit estimate. Test and fresh are each
scored once, and the 1,000 fresh items are disjoint from the bounded test split
by construction. Test and fresh labels do not tune the router: bounded-test
improvement and fresh-holdout non-regression gate cascade adoption instead.

The full-data transformer reaches 0.9529432 fresh; the committed cascade moves
it by +0.001 macro-F1 with 22 reviews, no measurable change. A per-row
replication run
([`reports/llm_cascade_rows_20261126.jsonl`](reports/llm_cascade_rows_20261126.jsonl))
instead has a fresh delta of **−0.0011** macro-F1, with paired 95% interval
**[−0.0081, +0.0060]** and McNemar b = 6, c = 7, p = 1.000
([`reports/llm_cascade_paired_ci.json`](reports/llm_cascade_paired_ci.json)),
so the replication delta is not distinguishable from zero and the point deltas
are descriptive rather than established superiority. The replication reverses the
selection to **transformer**: validation macro-F1 moves **0.9602 → 0.9577** and
fresh macro-F1 **0.9529 → 0.9519**.

To power the paired test beyond 1,000 rows, we scored the full 7,600-row AG News
test partition once at the frozen threshold **τ = 0.6** without refitting
([`reports/llm_cascade_full_test.json`](reports/llm_cascade_full_test.json),
[`reports/llm_cascade_full_test_rows.jsonl`](reports/llm_cascade_full_test_rows.jsonl);
`reports/llm_cascade.json` untouched). On the **6,600 rows disjoint from the
bounded test split** (primary), the cascade routes **154** reviews and moves
macro-F1 **0.9459 → 0.9477** (**+0.0018**, paired 95% CI **[−0.0003, +0.0042]**,
2,000 bootstrap resamples, seed 42; accuracy **0.9459 → 0.9477**, **+0.0018**
[−0.0003, +0.0042]; exact McNemar b = 37, c = 25, p = 0.162). Across all **7,600**
test rows, it routes **170** reviews and moves macro-F1 **0.9459 → 0.9478**
(**+0.0018** [−0.0002, +0.0040]; accuracy **0.9459 → 0.9478**, **+0.0018**
[−0.0003, +0.0039]; McNemar b = 41, c = 27, p = 0.114), for **$0.037022**
cloud-equivalent metered spend (17,689 input / 5,773 output tokens, 63.293 s).
Because the disjoint 95% interval spans zero, the gain is **not distinguishable
at n = 6,600**; the cascade stays the selected policy with that caveat.

Macro-F1 ladder vs. the better naive floor (`random_uniform`): TF-IDF **+61.8
pp.**, encoder_b **+64.5 pp.**, bounded DistilBERT family **+64.9 pp.**, full-data
DistilBERT **+69.3 pp.**. DistilBERT beats
the TF-IDF baseline by **+3.1 pp.** and its roberta-base challenger by **+0.4
pp.**, inside test noise (±1.9 pp.), so read the two encoders as tied at this
data scale. `naive_majority` looks deceptively good on accuracy (0.25 =
chance on a balanced test split) but collapses on macro-F1 (0.10), exactly
why the portfolio scores runs with macro-F1, not accuracy.

### Serving economics (probe-hardware numbers, not the headline)

Measured, not estimated, this machine (Apple M4 Max, torch 2.14.1, CPU
with 12 torch threads), batch=1 end-to-end serving (tokenize + forward for
the transformers, vectorize + predict for sklearn), n=200 held-out test
rows per variant, p50 per prediction. These are single-machine probe
figures for a routing decision, not production benchmarks; other hardware
moves the milliseconds, not the ordering conclusions. Model size: artifact
bytes for the
sklearn pipeline, serialized `state_dict` for torch. Accuracy/F1 in the
first table are the committed 1000-row test-split numbers (no
re-evaluation). The int8 row's quality is measured on a 2,000-row *train*
sample, a different split, so it is reported separately below rather than
mixed into the test-split table: **int8 − fp32 = +0.0010 macro-F1 on the same
in-sample rows**. The dollar column is a **hypothetical
API-equivalent rate-card calculation** ($1 / 1M input tokens, $4 / 1M output
tokens) using tokenizer counts (~51.5 input + ~3.5 output tokens per
prediction; classification output ≈ the tokenized class name). These local
models incur no per-token API bill. Full data:
[`reports/latency_probe.json`](reports/latency_probe.json), reproduce with
`uv run python -m nlp_classification.latency_probe --n 200`.

| Variant | Size (MB) | p50 latency (ms) | Throughput (pred/s) | Hypothetical API-equivalent $/1k | Accuracy | F1 macro |
|---|---|---|---|---|---|---|
| `tfidf_logreg` | 0.5 | 0.2 | 4477.8 | 0.0000 | 0.8720 | 0.8714 |
| `distilbert_tuned` fp32 (bounded) | 255.5 | 9.0 | 110.7 | 0.0656 | 0.9010 | 0.9011 |
| `distilbert_full_120k` fp32 | 255.5 | 8.7 | 112.5 | 0.0654 | 0.9460 | 0.9460 |

**In-sample train-quality check (int8, separate from the test-split rows
above).** The int8 quality numbers come from a 2,000-row *train* sample, not
the committed 1,000-row test split, so they are not comparable with the
Accuracy/F1 columns above:

| Variant | Size (MB) | p50 latency (ms) | Throughput (pred/s) | Hypothetical API-equivalent $/1k | Accuracy (in-sample train) | F1 macro delta (in-sample train) |
|---|---|---|---|---|---|---|
| `distilbert_full_120k` int8 (dynamic) | 132.3 | 13.2 | 77.6 | 0.0654 | — | int8 − fp32 = +0.0010 |

Read the table as a routing decision: TF-IDF is ~40x faster and free of
token-metered cost, at −7.4 pp. macro-F1; the full DistilBERT buys that back
at ~110 pred/s on a laptop CPU, with a hypothetical API-equivalent rate-card
value of ~$0.065 per 1k items. Dynamic int8
(`torch.quantization.quantize_dynamic`, qnnpack on arm64) halves model size
with no measured quality loss on the in-sample train rows but is **slower**
here (13.2 vs 8.7 ms p50), on Apple Silicon the int8 kernels lose to fp32
Accelerate at batch=1, so quantization buys memory and transfer, not speed.

### Full-data path

`train-nn --full-data` runs the real scaling route: the full 120k AG News
train split (108k train / 12k val after the same stratified carve-out), gated
behind an accelerator. `--device auto|mps|cpu` picks the device (default
`auto`: CUDA → Apple MPS → CPU; the bounded showcase stays CPU-first). On
machines with no accelerator the full-data path errors with an honest
wall-clock estimate (~45–50 min/epoch on this CPU) unless `--force-cpu` /
`--device cpu` is passed; `--subset N` gives bounded evidence runs.

**The full run** (this machine, Apple Silicon MPS, torch 2.14.1, batch 32 —
verified by an up-front memory probe at 256 MiB allocated, seed 42, 2
epochs, val macro-F1 0.9433 → **0.9464**): **0.9460 test macro-F1** on the
shared 1000-row split, **+4.4 pp. over the 3.6k-row models**. Honest
measured wall-clock: **27.5 min for epoch 1 (1651 s), 18.0 min for epoch 2
(1079 s)**, the training loop totalled ~46 min, the whole command ~47 min
end-to-end, versus the ~50 s / 3.6k-row CPU epoch this path is gated on
(full 120k ≈ 45–50 min/epoch on CPU, ~1.5–2 h for 2 epochs). Epoch 1 ran
while other jobs shared this machine; steady state is ~18 min/epoch, and
epoch-to-epoch variance tracks machine load, not GPU thermal drift. MPS
quirks documented: the libomp-dependent classical stack (lightgbm, xgboost)
and torch MPS coexist in one process here (the workspace libomp repair
holds), MPS has no OOM recovery so the batch is probed with a synthetic
forward+backward before training, and single-process tokenization of the
120k split is CPU-bound (~10 s, batched HF tokenizer, not a bottleneck).

**Why two epochs?** Because the third and fourth are measured to buy nothing.
A probe re-ran the full fine-tune with the budget raised to 4 epochs and
early stopping disabled (`uv run python -m nlp_classification.epochs_probe`,
same hypers, seed 42, ~13 min/epoch with the machine quieter than during the
headline run): val macro-F1 goes 0.9407 → 0.9474 → **0.9477** → 0.9471 —
epochs 3-4 add **+0.0003 / −0.0003** over epoch 2, inside run-to-run noise,
while val loss rises again (0.1566 → 0.1609 → 0.1774) and train loss keeps
falling (0.1425 → 0.0959 → 0.0634): textbook overfitting onset, ~27 extra
minutes for no quality. (Probe epochs 1-2 don't bit-match the shipped run —
the LR schedule depends on the total step count.) Both histories come from
the **full 120k data**, not the bounded subsample: `reports/history_fulldata.json`
is the shipped headline run (2 epochs, early stopping enabled, val macro-F1
0.9433 → 0.9464); `reports/history_probe4.json` is this 4-epoch probe of the
same full-data fine-tune. Read the probe as "extra epochs overfit", not as
a better headline, its peak 0.9477 vs the shipped 0.9464 is the validation
split under a different LR schedule, inside run-to-run noise. The combined
`reports/figures/training_curve.*` keeps the two histories in separate panels
and marks the headline endpoint with a star.

Scaling evidence uses a controlled data-scale ladder:
all rungs use the same seeded stratified protocol and identical hypers; the
MPS rungs vary **data size only**, and the 3.6k rung exists on both devices
(same rows by construction) to separate the device component. The committed
comparison uses the shared 1,000-row test split; per-rung wall-clock and device
provenance live in `reports/scale_meta_<N>.json`.

| Train rows | Run | Device | Val F1 | Test macro-F1 | Δ vs 3.6k (same device) |
|---|---|---|---|---|---|
| 3.6k | `distilbert` (legacy bounded) | CPU | 0.8880 | 0.9021 | — |
| 3.6k | `distilbert_scale_4000` | MPS | 0.8849 | 0.9019 | — |
| 10.8k | `distilbert_scale_12000` | MPS | 0.9120 | 0.9170 | +1.5 pp. |
| 36k | `distilbert_scale_40000` | MPS | 0.9320 | 0.9331 | +3.1 pp. |
| 108k | `distilbert_full_120k` | MPS | 0.9464 | **0.9460** | +4.4 pp. |

- **Device component measured, not assumed:** the same-rows twins differ by
  0.0002 macro-F1 on the test split (the MPS twin's best-restored epoch is 2,
  the CPU twin's is 1, depth + fp noise, still inside the ±1.9 pp. CI). The
  bounded↔full gap is **not** a device artifact.
- **Data component measured:** at fixed device each 3× step buys +1.5 / +1.6 /
  +1.3 pp. on the test split, a monotone, decelerating curve.
- MPS rung wall-clock measured end-to-end on this machine: 84 s / 292 s /
  995 s for the 3.6k / 10.8k / 36k rungs (batch 32, 2 epochs, shared-machine
  load inflates the largest, epoch time tracks load, as the full run did).

The dominant confusion pair is **stable across the measured runs**:
Business → Sci/Tech, 25/250 for the selected bounded model → 14/250 for the
full-data model, the
same hybrid technology-business headlines (e.g. *"Amazon Snaps Up China's
Largest Web Retailer…"*) still trip the model, just nearly half as often.
That residual is a labeling-ambiguity floor, not a data-scale problem. Hybrid
articles require a separate multi-label contract.

Classifier serving economics, size, latency, throughput, and token cost —
are measured in the [Serving economics](#serving-economics-probe-hardware-numbers-not-the-headline) table above;
LLM-serving stacks (llama.cpp vs MLX on Apple Silicon) are benchmarked in
[08 · LLM Inference & Serving](../08-inference-serving/README.md).

### HPO, and the honest part

Optuna searched the hand-written loop's hypers (seeded TPE sampler, median
pruning between epochs, 12 trials; lr log 1e-5…5e-5, warmup 0…0.2, weight
decay 0…0.1, epochs 2…4; batch fixed at 32). Validation macro-F1 improved
from **0.8880** (defaults) to **0.8953** (best trial: lr 3.82e-5, warmup
0.042, wd 0.018, 2 epochs; 2/12 trials pruned). The tuned model reproduces
its trial's validation score bit-for-bit when retrained (`reports/hpo_study.json`).

Validation-only selection chooses the **HPO-retrained artifact**: +0.0073
macro-F1 over the default, with a paired 2,000-resample bootstrap 95% CI of
**[−0.0048, +0.0204]**. The interval crosses zero, so the selection is
**inconclusive**, not a demonstrated tuning win
(`reports/selection.json`, local, not committed). After freezing that
choice, test macro-F1 is **0.9011** for HPO versus **0.9021** for the default.
Test labels do not enter bounded-model selection; for the cascade, bounded-test
improvement and fresh-holdout non-regression gate adoption.

**Seed variance: is the HPO gain even real?** The `hpo-seeds` stage re-ran
the study under 3 fixed sampler seeds (6 trials each, epochs 2–3 budget):
best val macro-F1 0.8953 (seed 42), 0.8852 (seed 43), 0.8926 (seed 44) —
**mean 0.8910 ± 0.0042**. Against 0.8880 for defaults, the mean HPO gain is
~+0.3 pp., i.e. **smaller than the seed standard deviation**: at 400 validation
rows, run-to-run HPO variance exceeds the effect being chased. (Seed 42's best
matches the 12-trial study bit-for-bit, same RNG stream, determinism
re-confirmed.) Summary committed in `reports/hpo_selection_summary.json`
(full local file `reports/hpo_seeds.json`, gitignored).

**Calibration.** The pipeline includes post-hoc temperature scaling
(`calibrate.py`, fitting one temperature `T` on validation NLL without changing
argmax predictions), though neither the fitted `T` nor the before/after test
`ECE` is recorded in committed artifacts, and the full-data cascade gate uses
raw softmax probabilities.

Hand-written loop history for the default run (validation macro-F1 drives
early stopping):

| Epoch | Train loss | Val loss | Val F1 macro | LR |
|---|---|---|---|---|
| 1 | 0.6933 | 0.3590 | **0.8880** | →2e-5 ramp |
| 2 | 0.2840 | 0.3525 | 0.8823 | decay → 0 |

Early stopping fired after epoch 2 (patience 1); best epoch-1 weights were
restored and saved to `reports/models/distilbert.pt`.

**Error analysis.** The dominant confusion of the selected bounded transformer is
**Business → Sci/Tech (25 of 250 Business rows)**; the full-data model shows
the **same pair (14 of 250)**, e.g. *"Amazon Snaps Up China's Largest Web
Retailer…"* and *"PeopleSoft customers reassured…"*, stories about
technology companies that are legitimately business news. The selected bounded
model records 25 of 250 and the full-data model 14 of 250; only the frequency
shrinks with data. Full table in `reports/error_analysis.md` (local, not committed);
per-class comparison vs the TF-IDF baseline in
`reports/figures/per_class_f1_comparison.*`.

**Misclassified examples**: selected bounded transformer (`distilbert_tuned`,
HPO-retrained artifact per `reports/selection.json`, local, not committed) on the shared 1,000-row
bounded test split; reproduced by running the committed artifact on the committed
test split, the reproduced predictions bit-match `reports/metrics.json`
(accuracy 0.9010, macro-F1 0.9010575861537158). Full list with all 8
examples and per-pair confusion counts:
[`reports/misclassification_examples.json`](reports/misclassification_examples.json).

| text snippet | true | predicted |
|---|---|---|
| "Dell Exits Low-End China Consumer PC Market HONG KONG (Reuters) - Dell Inc. &lt;DELL.O&gt;, the world's largest PC maker, said on Monda…" | Sci/Tech | Business |
| "U.S. Misses Cut in Olympic 100 Free ATHENS, Greece - Top American sprinters Jason Lezak and Ian Crocker missed the cut in the Olympic 100…" | World | Sports |
| "Future Doctors, Crossing Borders Students at the Mount Sinai School of Medicine learn that diet and culture shape health in East Harlem." | World | Sci/Tech |
| "Hurricane center #39;s projection on Charley not far off, data show FORT LAUDERDALE, Fla. - (KRT) - Despite criticism that it should have better anticipated Hurricane Charley #39;s…" | Sci/Tech | Business |
| "Amazon Snaps Up China's Largest Web Retailer (NewsFactor) NewsFactor - Amazon.com (Nasdaq: AMZN) has said it will buy Joyo.com Limited --…" | Business | Sci/Tech |
| "Senate Republican Unveils Plan for Intelligence The plan would give the proposed national director responsibility for intelligence-gathering of the C.I.A. and the Pentagon." | World | Sci/Tech |

**Why fine-tuning beats bag-of-words here.** TF-IDF + logistic regression sees
each headline as an unordered weighted word bag: it captures which *words*
predict a topic, but not word order, negation, or how words compose. DistilBERT's
pre-trained attention layers already encode syntax and topical semantics;
fine-tuning only re-points that representation at the four classes, so ~3.6k
labeled rows are enough to learn discriminations an 8k-feature sparse vector
cannot express.

**Honest limits.** Deliberately bounded showcase at the core: 4k train / 1k
test stratified subsample for the bounded ladder, ≤4 epochs, max_length 128.
The HPO studies (12-trial main + 3×6 seed variance) are small-budget
demonstrations whose gains sit within seed noise. Validation selects
`distilbert_tuned`, but its paired interval crosses zero. For the cascade,
bounded-test improvement and fresh-holdout non-regression gate adoption, while
356 of the 400 threshold-fit rows (89%) overlap full-model training. The
full-data model's fresh point score is 0.9529 versus 0.9460 on bounded test.
The controlled scale ladder removes the last confound on test: same-rows CPU/MPS
twins at 3.6k differ by 0.0002 macro-F1, and the same-device rungs isolate a
data-scale slope of +1.3–1.6 pp. per 3× step. No calibration improvement is
claimed because neither fitted temperatures nor before/after ECE values are
committed. Published
[XLNet results](https://arxiv.org/abs/1906.08237) report about **95.5% accuracy**
on the full AG News test set. Locally scored on the entire 7,600-row AG News
test split (`reports/distilbert_full_test_7600.json`), this project's full-120k
DistilBERT reaches **94.59%** macro-F1 / accuracy versus **94.79%** for the
public [`textattack/distilbert-base-uncased-ag-news`](https://huggingface.co/textattack/distilbert-base-uncased-ag-news)
checkpoint (paired bootstrap delta `−0.0020`, 95% CI `[−0.0051, +0.0011]`,
statistically indistinguishable). Full-data and rung MPS timings are machine-specific.

Figures (interactive HTML + showcase-API JSON in `reports/figures/`):

- `eda_class_balance.{html,json}`: class distribution across splits + train text-length histogram
- `hpo_history.{html,json}`: per-trial validation macro-F1 + best-so-far
- `hpo_importance.{html,json}`: fANOVA parameter importance over the study
- `training_curve.{html,json}`: separate headline and four-epoch-probe panels: train/val loss + val macro-F1
- `scale_ladder.{html,json}`: controlled data-scale ladder: test macro-F1 vs train rows, by device
- `confusion_matrix_selected.{html,json}`: selected bounded transformer, counts
- `confusion_matrix_full_data.json`: headline full-data transformer on the same bounded rows, from committed cascade predictions
- `llm_cascade_comparison.{html,json}`: committed cascade scores plus separate committed/replication fresh deltas
- `per_class_f1_comparison.{html,json}`: selected bounded transformer vs TF-IDF baseline, per class

Human-readable report: [`reports/report.html`](reports/report.html).

## Limits

Validation→test non-transfer is documented, and the remaining error is a
labeling-ambiguity floor (Business/Sci-Tech), not a data-scale problem. More
rows do not fix it; hybrid articles need a separate multi-label contract with
multi-hot labels and different metrics. The cascade's gains are small and
measured on these fixed splits; they do not establish production breadth or
justify reviewing every row with an LLM. AG News terms are research-purposes
only (see the [dataset card](https://amm-ds.github.io/portfolio/data-registry/ag-news/)).

## Reproduce

```bash
# from the repository root, one stage at a time
uv run python -m nlp_classification.cli prepare          # ~6s (downloads AG News once)
uv run python -m nlp_classification.cli train-baseline   # ~1s
uv run python -m nlp_classification.cli train-nn         # ~3 min on CPU
uv run python -m nlp_classification.cli hpo              # 12-trial study, median pruning
uv run python -m nlp_classification.cli hpo-seeds          # 3-seed variance study (~1 h CPU)
uv run python -m nlp_classification.cli train-tuned      # retrains with HPO best params
uv run python -m nlp_classification.cli train-encoder-b  # roberta-base candidate
uv run python -m nlp_classification.cli evaluate         # full ladder (incl. scale rungs when trained) + selection + calibration

# fresh-holdout diagnostics (no retraining or bounded-model reselection):
uv run python -m nlp_classification.cli fresh-holdout      # -> reports/fresh_holdout.json (~1 min)

# selective-review cascade; test/fresh gate adoption (provider-backed; not run by offline gates):
uv run python -m nlp_classification.cli llm-cascade       # -> reports/llm_cascade.json
# offline figure rebuild from committed JSON/JSONL (no inference or provider calls):
uv run python -m nlp_classification.cli cascade-figures   # full-data matrix + docs PNGs

# full-data path (accelerator-gated; auto = CUDA → MPS → CPU):
uv run python -m nlp_classification.cli train-nn --full-data            # full 120k on MPS (~47 min measured)
uv run python -m nlp_classification.cli evaluate                        # full ladder + selection + calibration

# controlled data-scale ladder (one device, per-rung artifacts; ~1.5/5/17 min on MPS):
uv run python -m nlp_classification.cli train-nn --full-data --subset 4000 --device mps    # 3.6k twin rung
uv run python -m nlp_classification.cli train-nn --full-data --subset 12000 --device mps   # 10.8k rung
uv run python -m nlp_classification.cli train-nn --full-data --subset 40000 --device mps   # 36k rung
# each rung writes reports/models/distilbert_scale_<N>.pt + history_scale_<N>.json
# + scale_meta_<N>.json (device/rows/wall-clock); evaluate + fresh-holdout pick them up

# bounded evidence run on CPU (any subset size; never clobbers the full-data artifact):
uv run python -m nlp_classification.cli train-nn --full-data --subset 20000 --force-cpu

# or everything at once
uv run python -m nlp_classification.cli all

# or via DVC
dvc repro projects/04-nlp-classification
```

Tests run fully offline (synthetic in-memory fixtures, mocked loader/tokenizer):

```bash
uv run pytest projects/04-nlp-classification -q
```

## Common errors

| symptom | cause | fix |
|---|---|---|
| `train-nn --full-data` crawls for hours | the device ladder auto-falls back to CPU (`CUDA → MPS → CPU`), where the full 120k run is an overnight job | train on an accelerator, or scope a bounded CPU evidence run: `uv run python -m nlp_classification.cli train-nn --full-data --subset 20000 --force-cpu` |

## What this demonstrates for a client

- **Honest benchmarking culture:** every deep-learning claim is anchored to a
  tuned classical baseline on identical, quality-gated data.
- **Deep learning without black boxes:** the training loop, LR schedule, and
  early-stopping logic are hand-written and unit-tested (loss decreases on
  random data; schedule warmup/decay endpoints asserted exactly).
- **Bounded, reproducible data contracts:** real data, stratified subsampling,
  sha256-pinned snapshot metadata, DQ gates that halt the pipeline loudly.
- **CPU-first engineering:** the full pipeline fits in a coffee break, so
  experiments stay cheap and reviewable before anyone rents a GPU.
- **Production-shaped reporting:** platform-standard metrics JSON, themed
  plotly figures, and an HTML report a stakeholder can open anywhere.

## Figures (committed Plotly JSON specs)

| figure | file |
|---|---|
| confusion matrix full data | [reports/figures/confusion_matrix_full_data.json](reports/figures/confusion_matrix_full_data.json) |
| confusion matrix selected | [reports/figures/confusion_matrix_selected.json](reports/figures/confusion_matrix_selected.json) |
| eda class balance | [reports/figures/eda_class_balance.json](reports/figures/eda_class_balance.json) |
| hpo history | [reports/figures/hpo_history.json](reports/figures/hpo_history.json) |
| hpo importance | [reports/figures/hpo_importance.json](reports/figures/hpo_importance.json) |
| llm cascade comparison | [reports/figures/llm_cascade_comparison.json](reports/figures/llm_cascade_comparison.json) |
| per class f1 comparison | [reports/figures/per_class_f1_comparison.json](reports/figures/per_class_f1_comparison.json) |
| scale ladder | [reports/figures/scale_ladder.json](reports/figures/scale_ladder.json) |
| training curve | [reports/figures/training_curve.json](reports/figures/training_curve.json) |

