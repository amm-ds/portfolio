# Batch 2 · 04 (`04-nlp-classification`): Draft v1

Date: 2026-12-12
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§4 Batch 2 → 04, §6 F-04a/b/c), exemplars `projects/01-rag-agent/story.yaml` and `projects/09-agentic-workflows/story.yaml`, reframing approved under OQ3 ("the decision flipped on a rerun")

## How to read and mark up this draft

- **§A** lists fact flags and judgment calls. A1 to A5 are the ones that change wording or add derived values; please read those first.
- **§B** is the complete replacement for `projects/04-nlp-classification/story.yaml`. `roadmap` is copied byte for byte (checked with `diff`). Kimi ports this block as-is.
- **§C** is the complete replacement for `docs/projects/04-nlp-classification.md`. All 27 table lines and all 5 image lines are byte-identical (checked with `diff`).
- **§D** gives the exact `short_version` string and the two containment edits.
- **§E** is my self-check: rubric, scratch lint and schema runs, and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser (backticked words counted). "Prose only" leaves out tables.

| Section | Lint words (old → new) | Prose only | Numbers / 100 words (old → new) | Opening move | Real example(s) |
|---|---:|---:|---:|---|---|
| `background` | 183 → **218** / 220 cap | 218 | 12.0 → 5.0 | Surprise: "The model I would have shipped changed when I ran the experiment again." | The rerun's 6 fixes and 7 breaks |
| `objectives` | 331 → 403 | 282 | 0.9 → 0.7 | The naive approach (send every article to an LLM) | Target-vs-result table, including the pass/fail of the fresh check in both runs |
| `data` | 280 → 300 | 210 | 6.1 → 1.9 | What the data is, with real items | "Amazon Snaps Up China's Largest Web Retailer" (Business) vs "Dell Exits Low-End China Consumer PC Market" (Sci/Tech) |
| `eda` | 209 → 186 | 186 | 5.3 → 3.2 | A finding that ruled out two explanations | The 22-word Mount Sinai item |
| `training` | 461 → 387 | 387 | 5.4 → 3.9 | The obvious design and why it lost (tune harder) | Tuned 0.9011 vs untuned 0.9021; scale ladder; 4-epoch probe; risk-coverage 4.7% vs 0.2% |
| `evaluation` | 590 → 370 | 370 | 11.9 → 3.5 | A failure of the measurement itself (totals-only run → rerun) | The adoption rule in code; the rerun's one-answer shortfall |
| `results` | 311 → 626 | 525 | 5.8 → 5.1 | Direct answer ("Neither policy wins on the evidence I have.") | Rerun churn (13 changes, 8 Business/Sci-Tech swaps), fresh row 48, 10-of-47 gate coverage, Dell and Olympic misses |
| `conclusions` | 1,455 → 2,184 (≈750 visible, rest collapsed) | 1,903 | — | A lesson led by its story (the flip) | McNemar 13 vs 62 discordant answers |
| **Main thread (7 sections)** | **2,365 → 2,490** | **2,178** | | | |

Main thread grows 5%, far under the 4,200 ceiling; reading time is about 10 minutes. Bold first lines: 0 of 8 (was 4). `(#sec-…)` links: 0 (was 7). "we/our": 0 (was 7). Code spans in main-section prose: **0** outside the one code fence (was dozens). Figure IDs and file paths in narrative prose: 0 (was 6 figure IDs). Dictionary sentences: 0. The old article had at least 8 ("A floor is a trivial reference policy.", "A seed fixes…", "`TF-IDF` means…", "Stratified means…", "A holdout is…", "Truncation means…", "A cascade is…", "An epoch is…"). Cards: `background`, `training`, `results`, `conclusions` (was 8 of 8, carrying 2 to 4 numbers each); the four kept cards carry 0 numbers.

## A. Fact flags & notes

**A1. Why the rerun existed (new in prose, sourced).** `evaluation` now opens with "The committed run could not tell me how sure to be. It saved only totals, and a paired interval needs to know which articles changed." This comes from `collaboration/designs/20261118-next-wave/00-next-wave-plan.md:19` ("Paired interval needs per-row LLM decisions, not committed") and `collaboration/designs/20261117-04-nlp-review-fixes/OPEN_QUESTIONS.md:14`, plus the shipped roadmap item "Persist per-row review decisions". `llm_cascade.json` indeed has no per-row field. The results table marks the committed row "totals only, no interval" for the same reason. Please confirm; it is the causal hinge of the new story.

**A2. Values derived from committed rows (new, arithmetic only).** From `reports/llm_cascade_rows_20261126.jsonl`, fresh split, 22 routed rows:
- 13 changed (6 corrected = McNemar b, 7 broken = McNemar c). Already implied by b and c; "13 of 22" is new.
- 8 of the 13 are Business↔Sci/Tech swaps (5 corrections, 3 breaks).
- The transformer has 47 fresh errors; 10 of them are routed (confidence < 0.6). "At most about a fifth" = 10/47 = 21%.
- Example row `fresh holdout:48`: confidence 0.502401, transformer Sci/Tech = gold, reviewer → Business.
- From `reports/risk_coverage/metrics.json`: risk 0.047 at full coverage and 0.002 at 50% coverage (already committed; the docs page cited the AURC only).
- From `reports/figures/confusion_matrix_full_data.json`: Sci/Tech → Business = 11/250 (decoded from the committed heatmap).

**A3. F-04a (diagram duplicate), resolved.** `auto-04-nlp-classification-3` now appears once, in `background`. `evaluation` has no diagram. Kept fences, all fact-checked against committed metrics:
- `auto-…-3` (`background`): full-data transformer → τ=0.6 → Kimi review in 8-row calls → "Selected cascade". True of the committed reference (`llm_cascade.json` `selected: cascade`), which stays the published policy.
- `auto-…-1` (`objectives`): ladder labels correct. One soft spot: "Same model, 120k rows" is the 120k training portion (108k train / 12k validation). Not false; the prose and data table say 108k/12k. Non-blocking.
- `auto-…-2` (`data`): "120k train / 7,600 test", "3,600 train / 400 validation", "3.6k → 108k", "6,600", "1,000": all match.
- `auto-…-4`: moved from Limits to **Protocol**, introduced as "the committed selected path that every cascade number above measures". Its "0.9539265 fresh macro-F1" matches `llm_cascade.json` (0.9539264554…, 7-decimal rounding). It sat inside Limits before, which a diagram does not belong in. Say so if you would rather drop it as a near-duplicate of `-3`.
- Not used, and stale: the hand-built `04-routing` spec (`apps/showcase-web/src/diagrams/routing.ts`) still describes the superseded keyword-first router (TF-IDF → τ=0.50 → DistilBERT). The background test excludes 04, so nothing forces it in. **Non-blocking flag F-04d:** delete or rebuild it later; do not embed it.

**A4. F-04b (gate fit in-sample), resolved.** Stated once in full in Limits (first bullet: 356 of 400, 89%, not a held-out estimate; test and fresh disjoint). `evaluation` carries the pointer "Those validation rows are mostly in-sample, see Limits." The `llm_cascade_comparison` caption shrinks to "fit on mostly in-sample validation rows (see Limits)". Table row labels "validation (89% in-sample)" stay (story Exact numbers and the byte-identical docs table), as do the Protocol line and the docs Committed-cascade paragraph, which is reference depth. Removed from: `background`, the old `evaluation` bold sentence, two `conclusions` bullets, and the `key_concepts` entry.

**A5. F-04c (which model is in each figure), resolved.** Every figure caption now names its model: bounded DistilBERT for `hpo_history`; full-data DistilBERT for `training_curve` and `llm_cascade_comparison`; DistilBERT at each size for `scale_ladder`; "Bounded, validation-selected DistilBERT (3,600 training rows), not the full-data headline model" for `confusion_matrix_selected`; "Headline full-data DistilBERT … using the transformer predictions saved in the per-row cascade replication" for `confusion_matrix_full_data`. The `results` prose names the bounded model before the Dell and Olympic examples. A Limits bullet states it in full, and Protocol names `misclassification_examples.json` and its model. On the docs page, every figure now has a "This chart/matrix shows …" lead-in naming the model.

**A6. `$0.037022` relabelled.** `llm_cascade_full_test.json` `ops` gives `meter_spend_usd: 0.037022` and `est_cost_usd: 0.040781`. The old story called $0.037022 "cloud-equivalent spend", which suggests the rate-card figure. The draft says "$0.037022 cloud-equivalent metered spend (rate-card estimate $0.040781)", matching the project README's "cloud-equivalent metered spend". Same pattern as F-09a. The committed $0.023671 is `est_cost_usd` (rate card) and is labelled an estimate throughout.

**A7. The adoption rule is quoted as code.** The `evaluation` excerpt is copied verbatim from `src/nlp_classification/llm_cascade.py` (the `improves` / `fresh_holds` / `selected` lines). It replaces the old temperature-scaling excerpt in `training`. That code is not used by the gate and produces no committed number, so it explained nothing the story needed. Calibration stays as one paragraph in `training`, a Limits bullet and a Protocol line.

**A8. The full-test verdict rule is called "written into the code before that run".** Backed by the `_full_test_gate` docstring ("Pre-stated adoption gate on the disjoint 6,600-row macro-F1 95% CI") and the `gate` block in `llm_cascade_full_test.json`. The claim "the cascade stays the selected policy with that caveat" is unchanged from the README and the old story; `results` adds "and I make no claim that it helps".

**A9. Figures moved between sections.** `llm_cascade_comparison` moves from `evaluation` to `results`, because its lower panel *is* the flip. `scale_ladder` moves from `results` to `training`, beside the scale-ladder mechanism. `evaluation` now has no figure. Each section still has at most 3.

**A10. Rounded or worded values in prose (exact values in tables and Exact numbers):** "under two minutes" = 96.933 s; "about 40 times faster" = 4,477.8 ÷ 112.5 = 39.8 (old "~40×"); "nineteen in twenty" = 0.953 accuracy; "under two standard deviations" = 1.7 × 0.0042; "between 1.3 and 1.6 points" = +1.5/+1.6/+1.3; "two articles in a thousand" = 0.954 − 0.952 accuracy; "one answer short" = fresh accuracy 0.953 → 0.952 in the rerun.

**A11. Observation, not changed: bounded-test seed.** `llm_cascade.json`, `risk_coverage/metrics.json` and the old Protocol say the bounded test draw uses seed 43; `misclassification_examples.json` and the project README say seed 42. The draft keeps "seed 43" in Protocol, as before. Non-blocking (F-04e): worth one line in the README if 42 is the global seed and 43 the test-draw seed.

**A12. Docs page structure.**
- The blockquote keeps only `short_version` and the GitHub link line. Its second paragraph ("The headline cascade decision flips on re-run…") is promoted into the opening prose in "I", with every number kept (0.003, bounded-test improvement holds, only fresh non-regression fails).
- The opening prose has no run codes, file paths or code spans.
- `## Key results` now opens with the direct answer and four behaviour bullets, then the ladder table.
- New: the Dell and Olympic examples (bounded model named), the Sci/Tech-vs-Business gate coverage, a fuller `## Limits` (gate in-sample, figure models, calibration), the rate-card $0.040781 beside the metered $0.037022, and two artifact pointers.
- No `## Development history`: the page carries no superseded runs.
- Headings are unchanged, and no inbound `#anchor` links to this page exist (grep).

**A13. `short_version` (269 characters).** It leads with the flip, keeps `$0.023671` and "License: research purposes", and uses plain words ("a tie with the plain transformer") rather than "replication selects transformer". The 0.9602 → 0.9577 validation pair leaves `short_version` but stays in the story's Limits and replication table and on the docs page.

## B. Full `story.yaml`

Complete replacement for `projects/04-nlp-classification/story.yaml`. `roadmap` is byte-identical to the current file.

````yaml
project_id: 04-nlp-classification
short_version: "The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes."
sections:
- id: background
  text_md: |
    The model I would have shipped changed when I ran the experiment again.

    I built a news sorter for the four AG News topics. A transformer labels every article, and the few it doubts go to a hosted language model for a second opinion. My rule adopts that review step only if it improves one test set without lowering a second, fresh one.

    ```diagram auto-04-nlp-classification-3
    ```

    Only articles below the confidence gate reach the reviewer, so it can change only answers the transformer already doubted.

    In the committed run, the reviewer saw 22 of 1,000 fresh articles and moved macro-F1, which weights all topics equally, from 0.9529 to 0.9539 for an estimated $0.023671, so the rule picked the review step. A rerun with every decision saved reversed it: the reviewer fixed 6 answers and broke 7, and the rule picked the plain transformer. The paired 95% interval on the rerun's change runs from −0.0081 to +0.0060 (McNemar p = 1.000), so neither run can tell the two policies apart.

    A review step that changes about one answer in a thousand cannot be validated on a thousand items.

    **In plain terms:** The transformer alone gets roughly nineteen in twenty fresh articles right. The language-model review costs pennies, but no test so far shows that it helps.
  figures: []
- id: objectives
  text_md: |
    The obvious way to sort news with a language model is to send it every article. That is the most expensive option, and it skips the question that matters: how much does each step up in cost actually buy? So I built a ladder of models, cheapest first, and fixed the rules for climbing it before scoring anything.

    ```diagram auto-04-nlp-classification-1
    ```

    Every rung faces the same judge on the same test set, so a gap between two rungs can only come from the models.

    Two floors come first: always predicting the most common topic, and seeded random guessing. A model that cannot beat them has learned nothing. Next is a keyword model (TF-IDF with logistic regression), which is fast, free to run and hard to beat on short text. The transformer comes last, first on a small sample that trains on a laptop and then on the full training split. Each rung must beat the one below it, or its extra cost buys nothing I can measure.

    The judge reports accuracy and macro-F1, the mean of the per-topic F1 scores, so a weak topic cannot hide behind strong ones. I chose candidates on validation data only and scored the test sets once, with a paired interval on each comparison so that a result could come back inconclusive.

    The review step had the hardest rule to set. It is adopted only if it raises macro-F1 on the bounded test set and does not lower it on the fresh holdout. I wrote "does not lower" as a strict comparison, and on 1,000 items one changed answer moves macro-F1 by about 0.001. A one-answer swing is enough to flip the decision, and that is what happened.

    | Rung or rule | Target | Result |
    |---|---|---|
    | Floors (majority topic, random guessing) | the bar every model must clear | macro-F1 0.1000 and 0.2533 on the bounded test |
    | Keyword model (TF-IDF + logistic regression) | beat both floors | 0.8714 |
    | Transformer, 3,600-row sample | beat the keyword model | 0.9021 untuned; 0.9011 for the validation-selected tuned model |
    | Transformer, full training split | beat the sample model | **0.9460** |
    | Model choice | validation only, with a paired interval | tuning chosen by +0.0073; interval crosses zero |
    | Review step on the bounded test | cascade above transformer | committed 0.9460 → 0.9490; rerun 0.9460 → 0.9470 |
    | Review step on the fresh holdout | cascade not below transformer | committed 0.9529 → 0.9539 (pass); rerun 0.9529 → 0.9519 (fail) |
  figures: []
- id: data
  text_md: |
    AG News holds 127,600 headline-plus-description items in four topics, with 120,000 for training and 7,600 for testing. Its licence allows research use only, per [the dataset card](https://amm-ds.github.io/portfolio/data-registry/ag-news/). The items read like wire copy, and some of the labels are close calls: "Amazon Snaps Up China's Largest Web Retailer" is labelled Business, while "Dell Exits Low-End China Consumer PC Market" is labelled Sci/Tech.

    Those two headlines show what makes this data hard. Both describe an American technology company changing its business in China, and they carry different labels. A model that learns "tech company plus market move" will miss one of them, and more training cannot settle a boundary the labels themselves do not draw cleanly. That boundary comes back in every section from here on.

    Five fixed views keep the comparisons fair, and each one exists for a reason:

    | View | Size | Why it exists |
    |---|---|---|
    | Bounded sample | 3,600 train / 400 validation, seeded and stratified | Fast enough to tune on a laptop |
    | Bounded test | 1,000 articles, exactly 250 per topic | One shared test for every rung |
    | Full split | 108k train / 12k validation from the 120k training portion | Tests whether the recipe scales |
    | Fresh holdout | 1,000 articles from the other 6,600 test rows | A second test that no choice ever saw |
    | Scale ladder | 3.6k, 10.8k, 36k and 108k training rows | Changes data size and nothing else |

    The fresh holdout is disjoint from the bounded test by construction, so no article is scored twice in the main comparison. Later I scored the whole test partition at the frozen gate, and the 6,600 rows outside the bounded test became the larger check in the results.

    ```diagram auto-04-nlp-classification-2
    ```

    Model choice and threshold fitting stay on the validation branch, so no test or fresh label ever chooses anything.
  figures: []
- id: eda
  text_md: |
    Looking at the bounded splits ruled out the two cheap explanations for a gap between models. Every topic holds exactly a quarter of each split, so no model can gain by favouring a common topic. That is also why the majority floor scores 0.25 accuracy but only 0.10 macro-F1: always guessing one topic is right a quarter of the time and useless on the other three, and macro-F1 makes that visible.

    Length was the second check. Training texts cluster at 20 to 50 words, well inside the 128-token input limit I gave the transformer, so cutting off long text cannot explain an error. A test item about medical students is typical. Its headline, "Future Doctors, Crossing Borders", comes with the description "Students at the Mount Sinai School of Medicine learn that diet and culture shape health in East Harlem", and the model reads all 22 words.

    With balance and length ruled out, a remaining error has to come from the model or from the labels. The Business and Sci/Tech boundary from the data section is where the two are hardest to tell apart.
  figures: [eda_class_balance]
- id: training
  text_md: |
    With only the small sample to train on, the obvious next step was to tune harder. A seeded search lifted validation macro-F1 from 0.8880 to 0.8953, but the paired interval on that gain crosses zero.

    The gain was also smaller than the noise between searches. Three reruns of the search with different seeds varied enough that the tuning margin is under two standard deviations of that seed noise. On the bounded test, the tuned model scored 0.9011, a hair below the untuned 0.9021.

    So I spent the budget on data instead. The scale ladder repeats the same settings at four sizes, from 3.6k to 108k training rows, so only the data size changes.

    Each tripling added between 1.3 and 1.6 points of macro-F1 on the bounded test, and the full split reached 0.9460. The gains slow, but they have not stopped.

    One control keeps the hardware out of that claim. The smallest rung trained once on a CPU and once on an Apple GPU, and the two land 0.0002 apart, so the slope belongs to the data.

    ### Two epochs, not four

    More passes over the data looked like a free gain, so I ran a separate four-epoch probe on the full split. It peaked at validation macro-F1 0.9477 in epoch 3, then slid while validation loss rose, which is the model memorising training detail. The two-epoch run I kept ends at 0.9464. The training-curve chart keeps the two histories in separate panels, because their learning-rate schedules differ and one does not continue the other.

    ### Confidence the gate can use

    The review gate needs the transformer's confidence to rank its own mistakes, and raw neural confidence can be too sure of itself. I implemented temperature scaling, which rescales confidence without changing any prediction, but no fitted temperature or before-and-after calibration error is committed, so the gate runs on raw confidence and I claim no calibration gain.

    Raw confidence still ranks errors well. On the fresh holdout, the full-data transformer gets 4.7% of all articles wrong but only 0.2% of its most confident half. The catch is where the gate sits, which the results take up.

    **In plain terms:** Tripling the data moved the score more than any tuning did, so the budget went to data.
  figures: [scale_ladder, training_curve, hpo_history]
  metrics_keys: [baseline_tfidf_logreg, encoder_b, distilbert, distilbert_tuned, distilbert_scale_4000, distilbert_scale_12000,
    distilbert_scale_40000, distilbert_full_120k]
- id: evaluation
  text_md: |
    The committed run could not tell me how sure to be. It saved only totals, and a paired interval needs to know which articles changed. So I reran the reviewer with every decision saved, and that rerun reversed the choice.

    The rerun passed its own consistency check. Its fresh score with review landed 0.0020 from the committed one, inside the 0.003 tolerance I accept for a replication, because the hosted reviewer's verdicts are not reproducible bit for bit. It still failed the adoption rule, because that rule compares two scores on 1,000 items and the rerun came in one answer short. Look at the second comparison in the rule: it allows no slack at all.

    ```python
    improves = (
        result["bounded test"]["cascade_f1_macro"] > result["bounded test"]["baseline_f1_macro"]
    )
    fresh_holds = (
        result["fresh holdout"]["cascade_f1_macro"] >= result["fresh holdout"]["baseline_f1_macro"]
    )
    result["selected"] = "cascade" if improves and fresh_holds else "transformer"
    ```

    Excerpt from [llm_cascade.py](https://github.com/amm-ds/portfolio/blob/main/projects/04-nlp-classification/src/nlp_classification/llm_cascade.py). In the rerun, the bounded test still improved, but the fresh score fell from 0.9529 to 0.9519, so the second check failed and the rule chose the transformer.

    That is the failure that actually happened. The other ways this score could mislead each have a control.

    **Tuning on the test.** Model choice and the gate threshold come from validation data only, and each test set is scored once. Validation picked τ = 0.6 from five candidates, on a gain of +0.00005 from 6 reviews and a tie-break toward fewer reviews. Those validation rows are mostly in-sample, see Limits.

    **A test set that wears out.** Every rung is diagnosed on the bounded test, so the adoption rule also needs the fresh holdout, drawn from the other 6,600 test rows with zero overlap.

    **A sample too small to see the effect.** Every comparison gets a paired bootstrap interval and an exact McNemar test on the answers that changed. When 1,000 fresh articles could not settle it, I scored the whole 7,600-row test partition once at the frozen gate. The verdict rule was written into the code before that run: the review step counts as an improvement only if the interval on the rows outside the bounded test excludes zero.

    **A cost mistaken for a bill.** Every dollar figure prices the reviewer's tokens at a public rate card of $1 per million input and $4 per million output tokens. None of it is an invoice.
  figures: []
- id: results
  text_md: |
    Neither policy wins on the evidence I have. On the 1,000 fresh articles, the transformer alone scores 0.9529 macro-F1. The committed run with review scores 0.9539 after 22 reviews, and the per-row rerun, reviewing the same number, scores 0.9519. The paired 95% interval on the rerun's change is −0.0081 to +0.0060, and an exact McNemar test on the 13 changed answers gives p = 1.000. The two runs differ by two articles in a thousand.

    **The reviewer's changes cancel out.** In the rerun it changed more than half of the answers it saw: 6 to the right topic and 7 away from it.

    Most of that churn sits on one boundary. Eight of those changes swapped Business and Sci/Tech in one direction or the other, the same close-call boundary the data section showed. In one saved row, the transformer had a fresh Sci/Tech article right at 0.50 confidence, and the reviewer moved it to Business.

    **The gate cannot see most mistakes.** The transformer gets 47 fresh articles wrong, and only 10 of them fall below the gate. The rest are confident errors, so even a perfect reviewer could fix at most about a fifth of them.

    **A bigger test leans the same way but does not settle it.** On the 6,600 test articles outside the bounded set, the frozen gate sent 154 to review and macro-F1 rose by 0.0018. The interval still reaches just below zero, so by the rule I wrote before that run, the gain is not distinguishable at n = 6,600. The cascade stays the published policy with that caveat, and I make no claim that it helps.

    **The transformer is in line with public work.** Scored on the whole test partition, my full-data DistilBERT reaches 94.59% against 94.79% for a public DistilBERT checkpoint fine-tuned on AG News, and the interval on that gap crosses zero.

    **The errors that remain are partly in the labels.** The two confusion matrices beside this section score different models on the same bounded-test rows. For the bounded, validation-selected model trained on the small sample, Business read as Sci/Tech is the largest error, 25 of 250. The full-data headline model cuts it to 14.

    The bounded model's misses include "Dell Exits Low-End China Consumer PC Market", labelled Sci/Tech and predicted Business, and "U.S. Misses Cut in Olympic 100 Free", labelled World and predicted Sports. Both predictions are defensible readings of the headline, which is why more data shrinks this error without removing it.

    The reviews across all three splits took under two minutes and an estimated $0.023671. On one machine, the keyword model serves about 40 times faster than the transformer at no token cost, which matters if throughput binds before accuracy does.

    The table sets the runs of the review step side by side. The first two use the fresh holdout; the last two come from the whole test partition.

    | Run | Articles | Reviews | Transformer → with review (macro-F1) | Change, paired 95% interval | McNemar (fixed vs broken, p) |
    |---|---:|---:|---|---|---|
    | Committed reference, fresh | 1,000 | 22 | 0.9529 → **0.9539** | +0.001 (totals only, no interval) | — |
    | Per-row rerun, fresh | 1,000 | 22 | 0.9529 → 0.9519 | −0.0011 [−0.0081, +0.0060] | 6 vs 7, p = 1.000 |
    | Test rows outside the bounded set | 6,600 | 154 | 0.9459 → 0.9477 | +0.0018 [−0.0003, +0.0042] | 37 vs 25, p = 0.162 |
    | All test rows | 7,600 | 170 | 0.9459 → 0.9478 | +0.0018 [−0.0002, +0.0040] | 41 vs 27, p = 0.114 |

    **In plain terms:** The transformer does the real work. The published policy keeps the review step as the committed reference, but nothing yet shows that it helps or hurts.
  figures: [llm_cascade_comparison, confusion_matrix_selected, confusion_matrix_full_data]
- id: conclusions
  text_md: |
    ## What I would reuse

    The flip taught me to size a test by the answers a step can change, not by the items it sees. The review step touched 22 fresh articles, so McNemar had 13 changed answers to work with. The run on the 6,600 test articles outside the bounded set gave it 62 and still could not separate the two policies. **If you add a step that rarely changes an answer, work out how many changed answers your test needs before you run it, because a strict pass-or-fail rule on a small test turns noise into a decision.**

    **Save every decision per row from the first run.** A total cannot be paired. Saving the rerun's decisions turned two disagreeing totals into a paired test, and it showed the churn sat on the Business and Sci/Tech boundary.

    **Climb the ladder cheapest first.** The keyword baseline reached 0.8714 macro-F1 at about 40 times the transformer's speed and no token cost. If throughput binds before the last few points of accuracy, it is a defensible place to stop.

    **Spend on data before tuning.** Tuning on a small sample produced a gain inside seed noise. Tripling the data moved the score every time.

    **Name the model behind every chart.** My error examples and one confusion matrix come from the bounded model, while the headline comes from the full-data model. Labelling each figure with its model keeps a reader from pinning one model's errors on the other.

    ## Limits

    - **The gate was fit on mostly in-sample rows.** The τ = 0.6 threshold was fit on the bounded 400-row validation split, and 356 of those rows (89%) are training rows for the full-data model it gates. That fit is therefore not a held-out estimate. Test and fresh remain disjoint from the full-data model's training set.
    - **The review step is unproven.** The committed cascade deltas are +0.00005 on validation, +0.0030 on the bounded test and +0.001 on fresh, on these fixed splits only. The per-row replication's fresh delta is −0.0011, with paired 95% interval [−0.0081, +0.0060] (McNemar b = 6, c = 7, p = 1.000), and it reverses the selection to transformer: validation macro-F1 moves 0.9602 → 0.9577 and fresh 0.9529 → 0.9519. Its fresh cascade score diverges from the committed one by 0.0020, inside the 0.003 replication tolerance. At frozen τ = 0.6, the 6,600 test rows disjoint from the bounded test (154 reviews) move macro-F1 0.9459 → 0.9477 (+0.0018, paired 95% CI [−0.0003, +0.0042], McNemar p = 0.162), and all 7,600 rows (170 reviews) move 0.9459 → 0.9478 (+0.0018 [−0.0002, +0.0040], McNemar p = 0.114): not distinguishable at n = 6,600. The cascade stays the selected policy with that caveat. None of this justifies sending every item to an LLM, or establishes production breadth or superiority.
    - **Some figures use the bounded model.** The confusion matrix of the selected model and every quoted misclassification come from the bounded, validation-selected model (`distilbert_tuned`, 3,600 training rows), not the full-data headline model. The full-data matrix scores the same 1,000 bounded-test rows using the transformer predictions saved in the per-row replication.
    - **Calibration is not measured.** The gate uses the full-data transformer's raw maximum softmax probability. Temperature scaling is implemented, but neither a fitted temperature `T` nor a before/after test ECE is committed, so no calibration gain is claimed.
    - **Tuning is inconclusive.** Validation selects the tuned bounded model by +0.0073 macro-F1, but its paired 95% CI [−0.0048, +0.0204] crosses zero, and the margin is about 1.7 times the 0.0042 standard deviation across three seeded searches (mean 0.8910). A larger budget might separate the candidates; this project neither proves nor disproves that.
    - **Narrow scope.** The evidence covers English-only, single-label items with four clean topics. Hybrid Business/Sci-Tech articles need a multi-label contract with a different metric.
    - **Public reference points.** Published [XLNet results](https://arxiv.org/abs/1906.08237) report about 95.5% accuracy on the full AG News test set. Locally scored on all 7,600 AG News test rows (`reports/distilbert_full_test_7600.json`), this project's full-120k DistilBERT reaches 94.59% macro-F1 / accuracy versus 94.79% for the public [`textattack/distilbert-base-uncased-ag-news`](https://huggingface.co/textattack/distilbert-base-uncased-ag-news) checkpoint (paired bootstrap delta −0.0020, 95% CI [−0.0051, +0.0011], statistically indistinguishable).
    - **One machine, estimated costs.** All serving speeds come from one Apple M4 Max at CPU batch size 1. Dollar figures are rate-card estimates, not bills: $0.023671 for the committed 44 reviews, and $0.037022 cloud-equivalent metered spend for the 170 full-test reviews (rate-card estimate $0.040781).

    The cascade chart in the results and the [full evaluation report](https://amm-ds.github.io/portfolio/projects/04-nlp-classification/) hold every supporting number.

    ## Exact numbers

    The bounded ladder uses the shared 1,000-row test set and records its run ids in `reports/metrics.json`. `DistilBERT` and `RoBERTa` are transformer model designs.

    | # | run | accuracy | f1_macro |
    |---|---|---|---|
    | 1 | `naive_majority` | 0.2500 | 0.1000 |
    | 2 | `random_uniform` | 0.2540 | 0.2533 |
    | 3 | `baseline_tfidf_logreg` | 0.8720 | 0.8714 |
    | 4 | `encoder_b` (roberta-base) | 0.8980 | 0.8982 |
    | 5 | `distilbert` (bounded) | 0.9020 | 0.9021 |
    | 6 | `distilbert_tuned` (bounded; validation-selected HPO) | 0.9010 | 0.9011 |
    | 7 | `distilbert_full_120k` | 0.9460 | 0.9460 |

    Fresh scores below come only from the committed cascade reference, its committed replication and the committed full-test run. Other diagnostics in gitignored `reports/fresh_holdout.json` are omitted because they are not committed evidence.

    Selected cascade, committed reference (`reports/llm_cascade.json`; τ=0.6, eight rows per review call, `selected=cascade`):

    | split | transformer → cascade macro-F1 | transformer → cascade accuracy | reviews |
    |---|---:|---:|---:|
    | validation (89% in-sample) | 0.9602 → 0.9602 | 0.960 → 0.960 | 6 |
    | bounded test | 0.9460 → 0.9490 | 0.946 → 0.949 | 16 |
    | fresh holdout | 0.9529 → 0.9539 | 0.953 → 0.954 | 22 |

    Fresh reviews: 22 of 1,000 rows (2.2%). Total: 44 reviews, `96.933` s measured review latency, and `$0.023671` estimated cloud-equivalent cost (9,807 input and 3,466 output tokens). The threshold is fitted on the bounded 400-row validation split; `356` rows (`89%`) overlap full-model training. Test and fresh are scored once, with no fresh/bounded overlap and no test/fresh labels or examples used for tuning. Bounded-test improvement and fresh-holdout non-regression gate cascade adoption.

    Per-row replication (`reports/llm_cascade_paired_ci.json`, rows in `reports/llm_cascade_rows_20261126.jsonl`; same τ and reviewer, `selected=transformer`):

    | split | transformer → cascade macro-F1 | transformer → cascade accuracy | reviews |
    |---|---:|---:|---:|
    | validation | 0.9602 → 0.9577 | 0.960 → 0.9575 | 6 |
    | bounded test | 0.9460 → 0.9470 | 0.946 → 0.947 | 16 |
    | fresh holdout | 0.9529 → 0.9519 | 0.953 → 0.952 | 22 |

    Fresh paired comparison: delta `−0.0011` macro-F1, paired `95%` interval [`−0.0081`, `+0.0060`] (2,000 bootstrap resamples, seed 42); accuracy delta −0.001 [−0.008, +0.006]; exact McNemar b = 6, c = 7 (13 discordant), p = `1.000`. The replication's fresh cascade score diverges from the committed cascade score by `0.0020`, inside the `0.003` replication tolerance. Replication ops: 9,807 input and 3,231 output tokens, 35.39 s review latency, $0.022731 rate-card estimate, $0.020583 metered. Of the 22 fresh rows reviewed, the reviewer changed 13: 6 corrections, 7 new errors, and 8 of the 13 were Business/Sci-Tech swaps. The transformer's 47 fresh errors include 10 below the gate.

    Full test partition at frozen `τ = 0.6` (`reports/llm_cascade_full_test.json`; threshold not refitted; `reports/llm_cascade.json` untouched):

    | rows | reviews | macro-F1 | accuracy | macro-F1 delta [95% CI] | McNemar b / c, p |
    |---|---:|---|---|---|---|
    | 6,600 disjoint from bounded test (primary) | 154 | 0.9459 → 0.9477 | 0.9459 → 0.9477 | +0.0018 [−0.0003, +0.0042] | 37 / 25, p = 0.162 |
    | all 7,600 | 170 | 0.9459 → 0.9478 | 0.9459 → 0.9478 | +0.0018 [−0.0002, +0.0040] | 41 / 27, p = 0.114 |
    | 1,000 bounded test (third run on these rows) | 16 | 0.9460 → 0.9480 | 0.946 → 0.948 | +0.0020 [−0.0029, +0.0069] | 4 / 2, p = 0.6875 |

    Pre-stated gate on the 6,600 disjoint rows: improvement only if the interval excludes zero; status "spans zero", verdict "not distinguishable at n = 6,600". Full-test ops: 17,689 input / 5,773 output tokens, 63.293 s, `$0.037022` cloud-equivalent metered spend ($0.040781 at the rate card).

    At fixed device and hyperparameters, each `3×` data step buys +1.5, +1.6, and +1.3 `macro-F1` points on test. Same-rows device twins differ by `0.0002` test `macro-F1`. Committed confusion matrices show Business → Sci/Tech errors dropping from `25/250` on the bounded tuned model (`reports/figures/confusion_matrix_selected.json`) to `14/250` on the 120k full-data model (`reports/figures/confusion_matrix_full_data.json`); the full-data model's next-largest cell is Sci/Tech → Business at 11/250. Fresh risk-coverage for the full-data model: AURC 0.0068 [0.0037, 0.0106]; error rate 4.7% at full coverage and 0.2% at 50% coverage. The four-epoch probe peaks at validation `macro-F1` `0.9477` in epoch 3; the two-epoch headline run ends at 0.9464.

    Serving economics come from an Apple M4 Max probe with CPU batch=1 and n=200 measured items. The rate card is $1/M input + $4/M output tokens. API-equivalent $/1k is a hypothetical rate-card value per `1,000` items, not a bill for local inference.

    | variant | MB | p50 ms | pred/s | API-equivalent $/1k | acc | f1 |
    |---|---|---|---|---|---|---|
    | `tfidf_logreg` | 0.5 | 0.2 | 4477.8 | 0.0000 | 0.8720 | 0.8714 |
    | `distilbert_tuned` fp32 | 255.5 | 9.0 | 110.7 | 0.0656 | 0.9010 | 0.9011 |
    | `distilbert_full_120k` fp32 | 255.5 | 8.7 | 112.5 | 0.0654 | 0.9460 | 0.9460 |

    ## Measured alternatives

    - **Tuned versus untuned bounded transformer:** validation selects HPO by +0.0073 (0.8953 against 0.8880); paired `95%` `CI` [`−0.0048`, `+0.0204`]; on bounded test the tuned model scores 0.9011 and the untuned 0.9021.
    - **RoBERTa challenger (`encoder_b`, roberta-base, default settings):** 0.8982 bounded-test macro-F1, against 0.9021 for bounded DistilBERT; read the two encoders as tied at this data scale.
    - **Four training epochs instead of two:** the probe peaks at 0.9477 validation macro-F1 in epoch 3, then declines while validation loss rises; the two-epoch default stays.
    - **Other gate thresholds:** validation swept τ in {0.5, 0.6, 0.7, 0.8, 0.9}; τ = 0.6 won with `+0.00005` macro-F1 from 6 reviews and a tie-break toward fewer reviews.
    - **Keyword model as the serving path:** 0.8714 bounded-test macro-F1 at ~`4,478` items/s against ~111 items/s for the transformer (about `40×`), zero token cost.

    ## Protocol

    ```diagram auto-04-nlp-classification-4
    ```

    This is the committed selected path that every cascade number above measures.

    - Bounded sample split: seeded, stratified `4,000` articles → `3,600` train / 400 validation; shared test set of `1,000` articles, exactly 250 per topic (bounded test draw seed 43). Full split: 108k train / 12k validation from the 120k training portion.
    - Model selection: validation `macro-F1` chooses HPO over the default by +0.0073. A paired row bootstrap uses `2,000` resamples and seed 42; its interval crosses zero, so the result is inconclusive. The choice is frozen before test scoring.
    - Fresh holdout: `1,000` articles from the 6,600-row complement, per-class stratified, seed 45, disjoint by construction; no retraining or bounded-model reselection. Its non-regression gates cascade adoption.
    - Scale ladder: identical hyperparameters and seed 42: learning rate 2e-5, weight decay `0.01`, warmup ratio 0.1, batch 32, early-stop patience 1.
    - Metrics: accuracy and macro-F1. Temperature scaling fits one `T` on validation NLL and measures `ECE` (`calibrate.py`), though neither `T` nor `ECE` is recorded in committed artifacts. Seeded `Optuna` TPE with median pruning; a 12-trial study peaks at `0.8953`; three 6-trial seed reruns give `0.8953` / `0.8852` / `0.8926` (mean `0.8910` ± `0.0042`).
    - Serving probe: Apple M4 Max, CPU batch=1, n=200; hypothetical API-equivalent rate card `$1` per 1M input + `$4` per 1M output tokens, not a local inference bill.
    - Selected cascade: fit τ on the bounded 400-row validation split, where `356` rows (`89%`) overlap full-model training; the gate reads the full-data transformer's raw, uncalibrated maximum softmax probability; review rows below τ=0.6 with `kimi-for-coding` in batches of eight, then score test and fresh once. No test/fresh labels or examples enter tuning or prompts. Adoption rule in `src/nlp_classification/llm_cascade.py`: bounded-test cascade macro-F1 strictly above the transformer, and fresh cascade macro-F1 at or above it.
    - Full-test evaluation: all 7,600 test rows scored once at frozen τ = 0.6; the 6,600 rows outside the bounded test are the primary estimate; paired bootstrap (2,000 resamples, seed 42) and exact two-sided McNemar.
    - Example sources: the Amazon, Dell, Olympic 100 Free and Mount Sinai items, with their gold and predicted labels, come from `reports/misclassification_examples.json` (bounded `distilbert_tuned` model, bounded test). The fixed/broken counts, the Business/Sci-Tech swaps, the 10-of-47 gate coverage and the 0.50-confidence row (`fresh holdout:48`) come from `reports/llm_cascade_rows_20261126.jsonl`. Text lengths come from `reports/figures/eda_class_balance.json`; the confusion counts from `reports/figures/confusion_matrix_selected.json` and `confusion_matrix_full_data.json`; the confidence-ranking figures from `reports/risk_coverage/metrics.json`.

    **In plain terms:** Start with the cheap model and more data, and treat any step that changes one answer in a thousand as unproven until a test built for that size says otherwise.
  figures: []
  metrics_keys: []
roadmap:
- status: shipped
  title: Measure the data-scale response
  detail: Each tripling of rows buys about +1.5 macro-F1 points.
- status: shipped
  title: Ship full-data training at default settings
  detail: HPO's bounded edge has a CI crossing zero; scale, not tuning, set the model.
- status: shipped
  title: Ship the selective LLM cascade
  detail: 'Committed reference: rows below τ=0.6 get review, 22 of 1,000 fresh, +0.001 macro-F1.'
- status: shipped
  title: Persist per-row review decisions
  detail: 'All 2,400 rows saved; replication gain CI [−0.0081, +0.0060] includes zero.'
- status: next
  title: Calibrate the cascade gate
  detail: 'Gate: fit temperature on full-data validation confidence, then re-fit τ.'
key_concepts:
- '**Macro-F1**: the unweighted mean of per-topic F1, so a weak topic counts as much as a strong one.'
- '**Model ladder**: rungs ordered cheapest first and judged by one metric pair. A rung must beat the rung below it to justify its extra cost.'
- '**Scale ladder**: the identical seeded protocol repeated at 3.6k / 10.8k / 36k / 108k training rows, so data size is the only factor that changes.'
- '**Fresh holdout**: 1,000 articles disjoint from the bounded test, never used for fitting or model choice; the review step must not lower its score.'
- '**Confidence-gated review (selective LLM cascade)**: the full-data transformer labels every item with its raw maximum softmax confidence. Items below τ=0.6 go to a hosted LLM in batches of eight; the rest keep the transformer label. TF-IDF remains a separate, cheaper baseline.'
- '**Adoption rule**: the review step is selected only if it raises bounded-test macro-F1 and does not lower fresh macro-F1. On 1,000 items, a one-answer swing can flip it.'
- '**Paired comparison**: a paired bootstrap interval and an exact McNemar test score two policies on the same items; McNemar looks only at the items where they disagree.'
- '**Calibration (ECE)**: expected calibration error measures the mismatch between confidence and observed accuracy. Temperature scaling is implemented, but no fitted temperature or before/after ECE pair is committed, so no calibration gain is claimed.'
figure_captions:
  eda_class_balance: Each bounded split has 25% per class, and training texts cluster at 20–50 words. Neither topic frequencies nor
    the 128-token cap explains the differences between models on the bounded test.
  scale_ladder: Controlled data-scale ladder for DistilBERT on the bounded 1,000-row test split. The MPS rungs (3.6k/10.8k/36k/108k
    train rows, identical hyperparameters) rise by +1.3–1.6 points per 3× step. The lone CPU marker is the bounded model, whose
    same-rows MPS twin sits 0.0002 test F1 away, so the fixed-device rungs carry the scale claim.
  training_curve: Two distinct full-data DistilBERT histories in separate panels. Solid lines are the shipped two-epoch headline
    run; dotted lines are the four-epoch probe, whose learning-rate schedule is not a continuation of the headline run. The star
    marks the headline's final validation macro-F1 (0.9464) beside, not within, the probe history. The probe peaks at 0.9477
    in epoch 3, then declines while validation loss rises.
  hpo_history: Bounded DistilBERT on the 3,600-row sample, seeded 12-trial Optuna search. Validation macro-F1 per trial and running
    best. The paired HPO/default validation CI crosses zero; the +0.0073 margin is about 1.7 seed standard deviations.
  llm_cascade_comparison: Full-data DistilBERT versus the committed τ=0.6 selective LLM cascade on validation, bounded test,
    and disjoint fresh holdout. The committed fresh macro-F1 moves from 0.9529 to 0.9539 (+0.001) with 22 reviews. A separate
    lower panel plots each run's fresh delta on a zoomed axis; the replication's paired 95% interval is [−0.0081, +0.0060]
    (McNemar p = 1.000) around −0.0011 and includes zero. The threshold was fit on mostly in-sample validation rows (see Limits).
  confusion_matrix_selected: Bounded, validation-selected DistilBERT (3,600 training rows), not the full-data headline model.
    Actual versus predicted topics on the 1,000-row bounded test sample; Business → Sci/Tech is the dominant off-diagonal pair
    at 25 of 250.
  confusion_matrix_full_data: Headline full-data DistilBERT on the same 1,000 bounded-test rows, using the transformer predictions
    saved in the per-row cascade replication. Business → Sci/Tech is 14 of 250 Business items.
````

## C. Full `docs/projects/04-nlp-classification.md`

Complete replacement for `docs/projects/04-nlp-classification.md`. Table and image lines are byte-identical to the current page.

````markdown
# 04 · NLP Classification with Transformers

**Domain:** Deep learning NLP · **Data:** AG News (real, HuggingFace `fancyzhx/ag_news`) ·
**Status:** Working showcase

> The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/04-nlp-classification)

The model I would have shipped changed when I ran the experiment again. I built
a news sorter for the four AG News topics: a transformer labels every article,
and the few it doubts go to a hosted language model for a second opinion. My
adoption rule keeps that review step only if it improves the bounded test set
and does not lower the score on a separate, fresh holdout.

In the committed run, the reviewer saw 22 of 1,000 fresh articles and moved
macro-F1 by +0.001, so the rule picked the review step. That is no measurable
change, not established superiority. I then reran the reviewer with every
decision saved per row. The rerun's fresh delta is −0.0011 macro-F1, with
paired 95% interval [−0.0081, +0.0060] (McNemar b = 6, c = 7, p = 1.000), so
that replication delta is not distinguishable from zero either. The headline
cascade decision still flipped on re-run, even though the divergence stays
within the 0.003 replication tolerance: bounded-test improvement holds in the
replication, and only fresh non-regression fails. A review step that changes
about one answer in a thousand cannot be validated on a thousand items. The
dollar figure is a rate-card estimate rather than an observed cloud bill.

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
````

## D. `short_version` (README & index sync)

Exact string (269 characters):

```text
The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes.
```

1. **Root `README.md`**, Projects table row 04 (`README.md:53`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: hand-written fine-tuning loop, selective LLM cascade (τ=0.6), calibration analysis` and the rest of the row unchanged.
2. **`docs/projects/index.md`**, row 04 (`docs/projects/index.md:16`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Keep the `<br>Pinned: …` tail unchanged.
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

`check_headline_numbers.py` reads `projects/04-nlp-classification/README.md` (the project README), `story.yaml` and `docs/projects/04-nlp-classification.md` for 04, not the root README. The project README is untouched and still carries every protected string.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide §10.1)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | The approved surprise line, with no number. Then what I built, the diagram with a "what it proves" sentence, the headline with its interval, the lesson in one sentence, and the card. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: tuning lost to noise (failure) → spend on data (fix) → ladder rungs (example) → device twins 0.0002 (evidence); the four-epoch probe; raw confidence → temperature scaling not committed → risk-coverage 4.7% vs 0.2%. `evaluation`: totals-only run → per-row rerun → the rule in code → the rerun one answer short. Each other threat is paired with its control. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: Amazon vs Dell labels. `eda`: the Mount Sinai item (22 words). `training`: tuned vs untuned rows, ladder rungs, probe epochs. `evaluation`: the rule's code and the rerun's fresh scores. `results`: fresh row 48, the 13 changes, the Dell and Olympic misses. `conclusions`: 13 vs 62 discordant answers. Protocol names every source file. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass, with the guide's exception** | A scripted per-paragraph count finds exactly two paragraphs over 4: the `background` headline (11) and the `results` headline (10). |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | Review step unproven: fully in `results`, fully in Limits; `background` and the docs opening carry the interval as the headline. Gate in-sample: Limits in full, `evaluation` pointer (A4). Bounded-model figures: `results` names the model, Limits in full, captions name it (F-04c requires naming in every caption). Calibration: `training` and Limits. Tuning inconclusive: `training` and Limits. Scope (English, single-label): Limits only. External reference: `results` (one sentence) and Limits. |
| 6 | Each card adds a consequence | **Pass** | Four cards, 0 numbers each. `background`: the transformer is the reliable part; the review is cheap but unproven. `training`: the budget went to data. `results`: the published policy keeps the review as the reference, but nothing shows it helps or hurts. `conclusions`: start cheap, add data, treat a one-in-a-thousand step as unproven. None restates its section's opening. |
| 7 | Every number is accounted for | **Pass** | See E.3. |

Other contract items:
- `roadmap` byte-identical (`diff` clean).
- First person "I" throughout both files; 0 hits for we/our/the owner/the author (scripted).
- 0 bold openers, 0 `#sec-` links, 0 dictionary sentences, 0 diagram tours.
- 0 code spans in main-section prose; backticks only in the code fence, Limits, Exact numbers and Protocol.
- `auto-04-nlp-classification-3` appears once (F-04a).
- All protected strings are present in `story.yaml`. Counts in §B: `0.9529` ×12, `0.9539` ×7, `0.023671` ×5, `0.0081` ×7, `0.0060` ×7, `1.000` ×6. On the docs page: `0.0081`, `0.0060` and `1.000` are present.

### E.2 Scratch gate runs

I assembled §B as `<scratch>/projects/04-nlp-classification/story.yaml` outside the repo and ran:

- `uv run python scripts/lint_story_language.py --projects-root <scratch>/projects`: **0 errors, 2 advisory warnings.**
  - `background [numeric-density]` 5.0 per 100, against an advisory cap of 4. This is the headline paragraph with its interval, the guide's allowed exception. The old section was at 12.0.
  - `results [numeric-density]` 5.1 per 100. The headline paragraph (10 tokens) accounts for it; the other paragraphs carry 0 to 4 each. The old section was at 5.8. I would cut the "transformer is in line with public work" paragraph first if you want it under 4.
  - The current article raises 14 warnings for 04. Gone: `bold-openers`, `formulaic-transition` (7 links), `plural-voice` (7), 2 `card-numbers`, 2 `figure-id-in-prose`, 1 `long-sentence`, and the density warnings in `data`, `eda`, `training` and `evaluation`.
- `portfolio_core.story.load_story` on the scratch copy: schema valid, `short_version` 269 characters (cap 280), 3 figures maximum per section, and every caption key matches a rendered figure.
- `check_short_copy.docs_opening_blockquote` + `Surface.contains` on §C: **passes.**
- Diagram fences: 4 kept, all registered `auto-04-*` IDs, each used once.

Not run, because they need the real files in place: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check` (README and index rows), `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, and `npm test` / `npm run build`. Those are Kimi's port gates.

### E.3 Truth ledger (guide §10.2)

**Docs page:** every numeric token in the old page appears in §C (scripted: 0 misses). All 27 table lines and all 5 image lines are byte-identical (`diff` clean). Code spans whose text is no longer a span: `` `training_curve` `` and `` `confusion_matrix_selected` ``. Both are figure IDs removed from prose per rule 4; they remain in the image paths.

**`story.yaml`, numeric tokens missing from the new file:**

| Old token | Disposition |
|---|---|
| `1,000,` / `16,` / `200,` | Tokenizer artifacts (trailing comma). `1,000`, `16` and `200` are all present. |
| `95.3` / `95.4` | Formatting variant. These were the old cards' "95.3% … 95.4%", which are the fresh accuracies 0.953 and 0.954, present in the committed-cascade table. The new `background` card says "nineteen in twenty". |

**`story.yaml`, code spans whose exact text is gone:** every one of the 57 has its text present in the new file, de-backticked per rule 5 (numbers such as `0.9529`, `[−0.0051, +0.0011]`, `n = 6,600`; terms such as `AG News`, `TF-IDF`, `LLM`, `HPO`, `p50`), except three:
- `2.2%`: now "22 of 1,000 rows (2.2%)" in Exact numbers. Plain text, present.
- `~40×`: formatting variant. Now "about `40×`" in Measured alternatives and "about 40 times" in prose.
- `reports/distilbert_full_test_7600.json`: present as a code span in Limits.

Figure IDs `hpo_history`, `scale_ladder`, `training_curve`, `confusion_matrix_selected` and `confusion_matrix_full_data` leave prose (rule 4) and remain as `figures:` entries and caption keys.

**Claims changed on purpose:**
- `short_version` is rewritten (A13).
- The bold headline opener and three "Fast pass / Confidence gate / Outcome" bullets in `background` are replaced by the flip story.
- 7 "We next … (X →)" transitions are removed, along with 8 dictionary sentences and 6 figure tours.
- The temperature-scaling code excerpt is replaced by the adoption-rule excerpt (A7).
- `$0.037022` is relabelled metered spend (A6).
- The old `## Results summary` and `## What the experiment taught` headings become `## What I would reuse`. Their numbers live in Limits, Exact numbers and Measured alternatives.
- The old `key_concepts` pair "Confidence-gated cascade" and "Selective LLM cascade" (near-duplicates) merges into one entry. "Adoption rule" and "Paired comparison" are added. The 356/400 overlap leaves `key_concepts` (A4).
- The docs blockquote's second paragraph moves into the opening prose (A12).

**Values added from committed artifacts (new to the story, not new measurements):**
- Replication per-split values and ops (`llm_cascade_paired_ci.json`): accuracies 0.9575, 0.947 and 0.952; bounded 0.9470; 3,231 output tokens; 35.39 s; $0.022731 and $0.020583; accuracy delta −0.001 [−0.008, +0.006]; 13 discordant.
- Full-test bounded-1,000 row and ops (`llm_cascade_full_test.json`): 0.9480, +0.0020 [−0.0029, +0.0069], McNemar 4/2, p = 0.6875; 17,689 / 5,773 tokens; 63.293 s; $0.040781; gate status.
- Committed ops tokens 9,807 / 3,466 (`llm_cascade.json`).
- Row-derived counts (A2): 13 changed, 8 swaps, 47 errors, 10 routed, row 48.
- Risk-coverage 4.7% and 0.2%; Sci/Tech → Business 11/250 (A2).
- τ candidates {0.5, 0.6, 0.7, 0.8, 0.9} (`config.py` `cascade_taus`).
- Hyperparameters in Protocol (unchanged values, condensed).

**Diagram fences:**
- Kept: `auto-04-nlp-classification-3` (`background` only), `-1` (`objectives`), `-2` (`data`) and `-4` (moved from Limits to Protocol).
- Removed: the duplicate `-3` in `evaluation` (F-04a).

**Caveats checked one by one (all kept):**
- gate fit 89% in-sample;
- committed deltas small and split-bound (+0.00005, +0.0030, +0.001);
- replication −0.0011 [−0.0081, +0.0060], p = 1.000, with the selection reversed (0.9602 → 0.9577, 0.9529 → 0.9519);
- divergence 0.0020 inside 0.003;
- full test not distinguishable at n = 6,600, with the cascade kept with that caveat;
- no all-items LLM review, no production breadth or superiority;
- tuning inconclusive (+0.0073 [−0.0048, +0.0204], 1.7 × 0.0042, mean 0.8910);
- English-only, single-label, four clean topics;
- XLNet ~95.5% and the textattack tie (94.59% vs 94.79%, −0.0020 [−0.0051, +0.0011]);
- one machine at batch 1;
- calibration not measured;
- fresh_holdout.json is gitignored and its values are not used;
- costs are rate-card or metered estimates;
- bounded-model figures (F-04c, now explicit).
