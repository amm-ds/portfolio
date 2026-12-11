# Rollout plan: storytelling rewrite for the remaining 13 case studies

Date: 2026-12-11
Designer: Claude Code (design and editorial owner)
Owner: amm-ds
Status: approved (2026-12-11, all defaults: B0.3 all 5 diagrams upfront, B0.4 checker clean-ups yes, reframings 09/04/07 approved, 08 roadmap 1-word voice fix allowed, deploy twice after Batch 1 & Batch 3)
Inputs: `01-design-brief.md` (approved), `pilot-01-draft-v1.md` (approved; ported in `31fb55d5`), `docs/engineering/storytelling-guide.md` (Step 3.1, written with this plan)

## 0. Summary

- **Scope per project:** `projects/<id>/story.yaml` and `docs/projects/<id>.md`. If `short_version` changes, the containment edits in root `README.md` (projects row only) and `docs/projects/index.md` follow, and `gen_story_short.py` regenerates `storyShort.ts`. `roadmap` stays unchanged (non-goal), apart from the voice question in OQ4.
- **Batch 0 (before any prose):**
  - B0.1: final lint budgets and three new advisory checks.
  - B0.2: point the `repo-conventions.md` link at the guide.
  - B0.3: refresh four stale hand-built background diagram specs and reword one more.
  - B0.4: optional checker clean-ups, per OQ2.

  B0.3 **blocks 07 in Batch 1**. Its required background diagram still shows a superseded model.
- **Batch 1 (02, 07, 09):** one article per failure mode (staccato, dictionary and diagram tour, headline-stuffed). This is the stress test for the guide, and the guide gets amended once afterwards.
- **Batch 2 (03, 04, 05, 06, 15):** classical ML and decision-making.
- **Batch 3 (08, 10, 11, 12, 13):** systems and infrastructure. 12 goes before 13 because 13 serves 12's model.
- **Cadence:**
  - One commit per Batch 0 item.
  - One commit per batch for prose and its generated files.
  - **Deploy twice:** after Batch 1, which ships 01, 02, 07 and 09 together (01's commit postdates the last logged release), and once after Batch 3.
- **Flags:** § 6 lists 30 fact and artifact flags found during the scan. Five of them block their project until B0.3 lands: F-07a (Batch 1), and F-08a, F-11a, F-12a and F-13a (Batch 3). F-12a and F-13a are the most severe, because those two background diagrams still describe the v1 MLP study.

## 1. Baseline

Measured with the live `lint_story_language.py` parser on `main` at `31fb55d5`. "Bold" counts main sections whose text opens with `**`. "Links" counts `(#sec-…)` transitions. "Plural" counts "we", "our", "the owner" and "the author" in all sections. "Peak density" is the highest number of numeric tokens per 100 prose words in any main section.

| Project | Main words | Bold openers | Links | Plural | Peak density | Main failure mode |
|---|---:|---:|---:|---:|---:|---|
| 01 (exemplar) | 3,845 | 0 | 0 | 0 | 3.6 | — |
| 02 | 1,746 | 7 | 7 | 8 | 9.4 | Staccato, dictionary |
| 03 | 1,907 | 7 | 7 | 7 | 13.4 | Metric soup, figure IDs |
| 04 | 2,365 | 4 | 7 | 7 | 12.0 | Headline-stuffed, duplicate diagram |
| 05 | 1,838 | 7 | 7 | 6 | 15.5 | Number-dense results, figure tours |
| 06 | 2,135 | 7 | 7 | 4 | 9.3 | Figure tours, "our" |
| 07 | 2,100 | 3 | 7 | 1 | 12.9 | Dictionary sentences, diagram tours |
| 08 | 1,753 | 2 | 7 | 2 + "author" ×6 | 13.3 | Thin results, "author-reported" |
| 09 | 2,448 | 7 | 6 | 0 | 11.5 | Headline-stuffed, dictionary |
| 10 | 1,929 | 7 | 7 | 1 | 11.8 | Number-dense, figure tours |
| 11 | 2,282 | 2 | 7 | 4 | 12.3 | Dictionary sentences, diagram tours |
| 12 | 2,455 | 7 | 7 | 1 | 9.2 | Diagram IDs in prose, version archaeology |
| 13 | 1,883 | 7 | 7 | 2 | 13.9 | Slogan openers, stale v1 diagrams |
| 15 | 1,839 | 7 | 7 | 12 | 13.5 | "We", figure IDs |

The repository-wide lint stands at 14 stories, 0 errors and 91 warnings. The target is 0 errors with warnings read and justified, not a count.

## 2. Batch 0: prerequisites (implementer; one commit each)

| ID | Change | Files | Why |
|---|---|---|---|
| B0.1 | Final budgets from guide § 11: default section budget 700, `results` override 1,200, main thread 4,200, numeric density 4.0. Add the `bold-openers`, `plural-voice` and `card-numbers` advisory warnings. | `scripts/lint_story_language.py`, its tests | Batch drafts are written against the calibrated ceilings. All new checks are warnings. |
| B0.2 | Replace "The full style guide (`storytelling-guide.md`) will be codified from the approved `01-rag-agent` pilot" with a link to `storytelling-guide.md`. Add the guide to `mkdocs.yml` navigation and `docs/llms.txt` if engineering pages are listed there. | `docs/engineering/repo-conventions.md`, `mkdocs.yml`, `docs/llms.txt` | The guide becomes the cited standard. |
| B0.3 | Refresh stale **hand-built background** diagram specs from committed metrics (F-07a, F-08a, F-11a, F-12a, F-13a). | `apps/showcase-web/src/diagrams/{mobilityPipeline,servingBenchmark,engineBenchmark,lifecyclePipeline,servingPipeline}.ts` | `diagramSpecs.test.ts` pins these to `background`, so they cannot be dropped like 01's stale auto fences. Shipping a rewritten story above a diagram that contradicts it fails truth in copy. |
| B0.4 | *Optional (OQ2).* (a) Remove the backticks from `_m02_origins` so it expects `23.6% to 41.6%`. (b) Re-point `_m07` and `_m07_paired` to the served model's aligned comparisons. | `scripts/check_headline_numbers.py` (+ README containment) | (a) Lets 02 follow rule 5. (b) Stops the checker guarding numbers from a superseded comparison (F-07b). |

B0.3 can be split by batch: 07 before Batch 1, 12 and 13 before Batch 3, 08 and 11 before Batch 3. I recommend landing all of it at once, because each fix is a label change backed by committed metrics.

## 3. Per-project scope and definition of done

Every project in every batch delivers:

1. **`story.yaml`**:
   - `short_version`, all 8 sections, `key_concepts` and `figure_captions`, rewritten to the guide.
   - `roadmap` byte-identical.
   - Kept diagram fences fact-checked. Stale `auto-*` fences removed and listed in the ledger.
2. **`docs/projects/<id>.md`** aligned per guide § 8:
   - The blockquote matches `short_version`.
   - The opening tells the same scene in "I".
   - Every table row and image line is byte-identical.
   - Figures get lead-ins.
   - Superseded runs move under `## Development history`.
3. **Containment edits** in `README.md` and `docs/projects/index.md` if `short_version` changed, plus `gen_story_short.py`.
4. **Truth ledger** per guide § 10.2, posted as a disposition list in the batch execution note.
5. **Gates** per guide § 10.3, all green, with lint warnings listed and justified.
6. **Rendered screenshots** of each case study, desktop and mobile.
7. **Editorial review** by me against the 7-item rubric, line-level, recorded in `collaboration/reviews/20261211-storytelling-batch<N>/04-review-response.md`.

## 4. Batches

Each project entry lists:

- **Diagnosis:** what makes the current article robotic, with locations.
- **The story:** the narrative spine and the recommended opening, with alternates.
- **Anchors:** real examples from committed artifacts, one or more per section from `data` onward.
- **Protected strings:** the `check_headline_numbers.py` values, which must stay present on every listed surface.
- **Docs alignment:** what changes on the docs page.
- **Flags:** links into § 6.

### Batch 1: 02, 07, 09 (stress test of the guide)

#### 02 · Demand forecasting (failure mode: staccato)

**Diagnosis.**

- Staccato from writing to the Flesch score. `objectives` opens: "A replenishment planner must be able to defend the forecast. The model must beat a simple seasonal rule across the full panel. The test must be repeatable. One lucky split is not enough." `evaluation` reads the same way: "Higher-sales nodes weigh more. All `12` levels carry equal weight…"
- Dictionary sentences in `eda`: the ADI and CV² definitions each stand as their own sentence.
- `training` is a bullet dump: lags `1/7/14/21/28`, rolling windows, seeds.
- `results` puts figure IDs in prose (`m5_full_candidate_ranking`, `m5_full_selection_origins`) along with run names (`lgbm_pool_store`).
- 7 bold openers, 7 "Next, we…" links, and "we" 8 times.
- The most interesting facts are buried in bullets.

**The story.** On a shelf where most items sell nothing on most days, last week's sales are a hard rule to beat, and on quiet days they still win. The article is about earning a 30% cut honestly and saying where it stops.

- **Recommended opening (paradox):** "On a day when an item sells nothing, repeating last week's sales is right more often than my model is." Then the panel's scale, what I built, the diagram, the headline with its interval, and the quiet-day caveat.
- **Alternates:** the scale fact (91% of the 30,490 series sell only sporadically), or the near-tie surprise below.

**Key beats.**

- **`objectives`:** the naive approach is "pick whichever model scores best on the final 28 days", which selects on the test window. The contract is that 9 earlier cutoffs choose the members and the final window scores once. Explain why the rule is mean + 1.0 × spread: it prefers a model that is stable across cutoffs over one that got lucky.
- **`training`:** three mechanisms.
  - Pooled models per store, per store×category cell and per department.
  - The honest confound: pooled arms are direct and the global arm is recursive, so the comparison does not isolate pooling.
  - The stability screen that picks the blend.

  Move the feature list to a table or to Protocol, and keep the code excerpt with a lead-in sentence.
- **`results`:** three behaviours.
  1. The blend beats the floor at every hierarchy level. The largest relative cut is at the total level (43.9%), and the largest absolute cut is at the item-store level.
  2. **The surprise:** the blend leads the best single model by under 0.001, and the paired interval spans zero. The best single model on test (`lgbm_pool_store`, 0.6219) is the one the selection rule gave **zero weight**, while the 0.95-weight member scored 0.6225 (`reports_m5_full/metrics.json` `test`).
  3. On zero-sale days the floor still wins, 66.6% against 57.2%.

  Then the challenger story told once. Spike capture looked marginally better on the selection cutoffs (screen 0.6922 vs 0.6938) but regressed on the test window, and checking it was a second use of that window. That disclosure is the honest beat. Huber stopped after one cutoff.
- **`conclusions` lessons:**
  - "If most of your series are intermittent, report zero-day accuracy beside the aggregate."
  - "A stability screen guards against lucky cutoffs but cannot break a near-tie."
  - "Gate challengers before the test window, or you spend the window."

**Anchors.**

- **`data`:** one top-volume and one hardest-intermittent series from `reports_m5_full/catalog_meta.json`. The top-volume pick is `FOODS_3_090_CA_1`: 1,684 units in the last 28 days, volume rank 14. The intermittent pick is the highest-ADI row of the `hardest intermittency` half. See F-02b.
- **`eda`:** the same two series in the sample-series figure.
- **`evaluation`:** the external anchor, Nixtla's M5 winner reference of about 0.520 against 0.621 here, which keeps the result humble.

**Protected strings.**

- `story.yaml`: `0.6211`, `30.4`, `0.5588`, `0.6974`, and **the literal `` `23.6%` to `41.6%` `` with its backticks** (keep it verbatim in Limits, or do B0.4a).
- `README.md`: the first four.
- `docs/projects/index.md`: `ensemble official WRMSSE 0.6211` in the Pinned tail. Do not touch the Pinned tail.

**`short_version`** (243 characters, proposed): *"Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win."*

**Docs alignment** (132 lines, 10 table rows, 5 PNGs, 0 plural):

- New blockquote.
- Add the opening scene paragraph in "I" before `## What it shows`, and fold "What it shows" into it or rename it. No inbound anchors exist.
- `## Protocol` stays as the dense reference.
- `## Key results — official hierarchical WRMSSE…` leads with the three behaviours, then the existing table.
- `## Figures` gets one-line lead-ins.
- Add `## Development history` for the capped 2,000-series regression (+0.0204) and the spike-capture and Huber challengers, if the page carries them. Earlier blend history otherwise stays a DESIGN.md pointer.

**Flags:** F-02a, F-02b, F-02c.

#### 07 · Urban mobility demand (failure mode: dictionary sentences and diagram tours)

**Diagnosis.**

- Eight or more dictionary sentences:
  - "RAM is the computer's working memory, and GB means gigabytes."
  - "TLC is the New York City Taxi and Limousine Commission."
  - "`Parquet` is a file format for large tables."
  - "`MAE` means mean absolute error."
  - "Leakage means using test data…"
  - "The TemporalNet model is a neural network, which learns patterns in layers."
  - "xGB is `XGBoost`, and `LightGBM` is a fast tree library. Tuning means searching over model settings."
- Diagram tours:
  - `data`: "Follow both feeds into the row-check box… The next box… The final box…"
  - `objectives`: "On the left… In the middle… On the right…"
  - `conclusions` opens with a tour.
- The second paragraph of `training` is an audit log of validation intervals.
- Peak density is 12.9 in `background`.

**The story.** Forecasting taxi demand an hour ahead for 265 zones whose scale runs across four orders of magnitude. I missed my own target and say so, and I tell the reader where the forecast band cannot be trusted.

- **Recommended opening (scene):** "At 6 p.m. the average Manhattan zone sees about 104 pickups an hour, while the busiest Bronx hour averages under one." Both figures are in the `hour_borough_heatmap` caption. Then the dispatcher's question, what I built, the diagram, and the headline.
- **Headline:** 4.51 against 5.50 for yesterday's count, 18.1% lower (paired delta day-block interval −1.399 to −0.525), short of the 20% target I set. The band covers 90.9%, except in the unmapped-zone bucket.
- **Alternates:** the missed target as a direct confession, or the zero-filled grid as the first failure.

**Key beats.**

- **`objectives`:** the 20% target was **not met**. That is the honest contract beat. Explain why the bar is yesterday's count: it is the dispatcher's own rule.
- **`data` and `eda`:** the unmapped-zone buckets (N/A and Unknown) are kept rather than assigned to a nearest zone, because assigning them would invent demand. They come back as the under-covered band. Project 11 found that pandas silently drops the same literal "N/A" borough, which is a natural cross-link. The zero-filled 265 × 8,784 grid means a lag always points to the true previous hour. Label that as an illustration unless DESIGN.md records an actual bug.
- **`training`:**
  - **The failure → fix story (F-07c):** before 2026-12, validation split zones rather than time, so earlier selection margins are superseded (README.md:227, docs:196, commit `20501844`). Verify the mechanism in DESIGN.md before telling it.
  - The serving rule: the validation winner serves only if its mean and p90 artifacts both exist. Keep the code excerpt.
  - Three tree models sit within 0.04 MAE on validation, so I state the rule rather than celebrating the winner.
- **`evaluation`:**
  - Conformal coverage by demand tercile. Sparse zones are over-covered at 95.3%. Mid and dense zones sit at 88.3% and 89.6%, and offsets fit on the first test half bring them to about 90% for a width cost of +0.088 pickups.
  - Last-week comparison: 11.8% better, but the 7-day-block interval crosses zero, so it is not established under block resampling.
- **`results`:** three behaviours.
  1. The forecast beats yesterday everywhere that matters. In the Bronx, EWR and Staten Island, however, the stored lag beats every tree model.
  2. The band is on target overall but not in the no-borough bucket (84.7%). That bucket goes to manual watch.
  3. Rain ratios are association only, 0.89 to 1.08 by group.
- **`conclusions`** lead with the green-taxi failure. Yellow-trained weights lose to persistence on green taxis until retrained on two months of green history (`reports/green_transfer.json`). Lesson: "Retrain per service; do not transfer."

**Anchors.**

- Midtown's weekday-evening peak in the week of 2024-10-07 (`zone_hour_heatmap` caption).
- The busiest zone at 213.9 pickups per hour.
- The 2025-01 drift month: MAE within tolerance (4.441) but band coverage 87.7% (`reports/drift/2025-01*.json`).
- The green-transfer result.

**Protected strings** (`story.yaml` and `README.md`):

- `4.674`, `6.517`, `28.3`.
- `−1.843`, `−2.304`, `−1.298`, `−2.456`, `−1.276`, `−0.159`, `−0.207`, `−0.109`, `−0.225`, `−0.103`, all with U+2212.
- `90.9`.

All except `90.9` describe the **superseded** `gbm_tuned` model against the **stored target−25 h lag** (F-07b). Keep them verbatim in `## Exact numbers` under a "Superseded comparison" label, and never in narrative prose, unless B0.4b lands first.

**`short_version`** (264 characters, proposed): *"Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except in unmapped zones."*

**Docs alignment** (213 lines, 23 rows, 3 PNGs):

- New blockquote, keeping a true TL;DR line.
- The opening scene in "I".
- `## Key results` leads with the missed-target confession and the three behaviours, keeping all 23 rows.
- `## Drift observatory`, `## Cross-service transfer` and `## Serving` stay.
- The zone-split validation history (docs:196) and the `gbm_tuned` comparisons move to `## Development history`.
- `## Limits` mirrors the story.

**Flags:** F-07a (blocking, B0.3), F-07b, F-07c, F-07d.

#### 09 · Agentic workflows (failure mode: headline-stuffed)

**Diagnosis.**

- The `background` opener packs 11 numbers into two sentences (15/15, ~$0.13, $2.00, 13/13, 5/6, 18/19, 12/19, 60 s, the date, 6/6, 19/19), at a density of 11.5 per 100 words.
- Three different runs are mixed in prose: the first recorded run (10 hosted and 9 local tasks), the 2026-11-19 live rerun, and the 2026-11-26 five repeats.
- Dictionary sentences:
  - "Deterministic code gives the same output for the same input."
  - "A corpus is a document collection."
  - "A schema is the required structure of a record."
  - "Open weights are publicly available model parameters…"
- Diagram tours ("In the task-record box, find…", "Then inspect the probe box…", "The dotted line connects…").
- `short_version` sits at the 280-character cap and quotes a task ID.
- **The most important honest result sits in Limits:** in five interleaved rounds, the graph agent was not distinguishable from a plain tool-calling agent (92 of 95 against 87 of 95 passes, interval −0.032 to +0.158, sign test p = 1.0), at 1.40× the tokens and 1.53× the cost (`reports/baseline_vs_graph_20261211/summary.json`).

**The story.** A bounded, fully recorded agent that knows when to say "no". The honest twist is that a plain tool-calling agent scored about as well on these tasks. What the graph buys is the audit trail (typed outcomes, checkpoints, per-call traces), not a higher score. This reframing is an editorial choice, not a new claim (OQ3).

- **Recommended opening (scene with a failure):** "Ask it to compute 2^500 exactly, and the right answer is 'no'." In the first recorded run, the calculator guard tripped and the workflow failed without a refusal marker. It invented no number but still failed the grader. Typed refusals fixed it, and the live rerun refused all six impossible requests.
- **Alternates:** the question "Does an agent need a graph?", or the t15 trace.

**Key beats.**

- **`objectives`:** the naive approach is an open-ended agent loop graded by an LLM judge. The contract is code-graded answers, exact tool sets, step and time budgets, and spend caps. Explain why 60 s: it was tuned on the hosted model, which matters later.
- **`data`:** two fixed corpora. The 12-document handbook allows exact arithmetic answers. The 3,589-chunk Wikipedia index is project 01's, used read-only (cross-link). There are 15 tuning tasks and 19 held-out tasks, 6 of them built to fail.
- **`eda`** (grading design): should-fail probes catch confabulation that answer-only suites reward. Every captured call was planned.
- **`training`:** the graph as a state machine told as mechanisms.
  - Critique revises through Execute, never Plan.
  - Typed exits.
  - Checkpoint resume is a state transition, not a prompt instruction. Keep the `hitl.py` excerpt.
- **`evaluation`:** capture once, grade offline for free. The threat: held-out latency mixes hosted and local hardware, so "12 of 19 on time" is about hardware, not behaviour. All seven misses were local-model tasks. Say it once.
- **`results`:** the direct answer (all answers right, refusals fixed), then stability (17 of 19 tasks passed all five live repeats; h08 missed its deadline twice, h01 its step budget once), then **the comparator result stated fully**, then cost and speed in a sentence (pooled p50/p95 8.9/37.5 s).
- **`conclusions` lessons:**
  - "Make refusal a typed outcome, not an error path."
  - "Benchmark your agent architecture against a plain tool-calling baseline before crediting the graph."
  - "Tune deadlines on the hardware that will run them."

**Anchors.**

- **t15:** Wright brothers' 1903 flight against the year wind power passed 2,000 TWh, answered with two searches and one `calculator(expr='2022 - 1903')`, giving 119 in 31.1 s with zero retries (`data/run_records.json`, docs "Example trace").
- **h19:** "Use the calculator to compute 2^500 exactly." (`data/tasks_heldout.json`).
- **h08:** "Convert the battery bank's 24 kWh … into liters of water". An impossible conversion, with deadline misses in repeats.
- **h17:** "$1,850 … to euros". The local model's revision added a second Execute pass and reached 10 steps against the limit of 8.
- **The checkpoint:** "Convert 48 km to miles" paused at `awaiting_approval`, then reject-with-feedback and re-plan (`data/checkpoint.json`).

**Protected strings** (`story.yaml` and `README.md`): `15/15`, `13/13`, `17/19`, `8.9`, `37.5`.

**`short_version`** (273 characters, proposed): *"A plan-act-review agent with typed outcomes, budgets and a human checkpoint. On 19 unseen tasks it answered all 13 answerable ones, and 17/19 passed five live repeats. A plain tool-calling agent scored about as well for less, so the graph buys an audit trail, not accuracy."*

**Docs alignment** (296 lines, 29 rows, 5 PNGs, 2 mermaid):

- New blockquote.
- Open with the h19 scene in "I".
- Move `## Example trace` up, directly after the opening, as the concrete walk-through.
- `## Key results` gains a visible "Against a plain tool-calling agent" paragraph. Today it is a single line at docs:163.
- `## Held-out live repeats` stays.
- `## Held-out expansion (2026-10-30) and measured local-provider limits` becomes `## Development history`, with a warning sentence.
- Keep all 29 rows, 5 PNGs and both mermaid blocks.

**Flags:** F-09a, F-09b, F-09c.

**After Batch 1:** I amend `storytelling-guide.md` once, with new Good/Bad pairs from 02, 07 and 09 and any rule that misfired. The owner approves that amendment before Batch 2 starts.

### Batch 2: 03, 04, 05, 06, 15 (classical ML and decision-making)

#### 03 · Anomaly detection

- **Diagnosis:**
  - Metric soup: pointwise PR-AUC, range-F1, range precision, range recall, point-adjusted precision and the NAB score, with no clear statement of which one decides.
  - Figure IDs in prose (`eda_signals_overview`, `nab_timelines`, `nab_alert_budget`, `nab_page_shares`, `pr_curves`).
  - A file path inside the `background` card.
  - Peak density 13.4, and 220 code spans in the main thread.
- **The story:** the detector was never the problem. Paging was.
  - **Recommended opening (failure):** "My first detector found 16 of the 17 incidents in the benchmark, and it sent 1,609 alerts to do it."
  - Then the fix with no refit: merge bursts and cap at one page per series per day, cutting 1,609 alerts to 80 pages (20–33× fewer, with range-F1 up in every cell).
  - Then averaging detector ranks: 66 pages become 35 at the same recall (0.604).
  - Then the honest end: 19 of the ensemble's 35 pages still fall outside labelled windows.
- **Failure → fix beats:** raw scores on different scales let one loud model win, so I average ranks. The residual feature's large synthetic gain did not transfer to NAB, so I state why synthetic anomalies are easy. Adaptive thresholds were too twitchy. Context calibration and fusion failed their adoption gates; tell them as negative results.
- **Anchors:** the `realKnownCause/nyc_taxi` panel (3 of 4 windows touched, 179 alerts) as the visible miss. One success series and one false-page cluster, chosen from `reports/nab_metrics.json` `series` and `reports/nab_page_analysis.json`.
- **Protected strings** (`story.yaml` and `README.md`): `0.527`, `1,609`, `0.230`, `0.811`, `51.45`, `49.81`, `62.46`.
- **`short_version`:** keep the pages story, which is already good. Drop "(9 with scored incidents)" and keep the NAB score with its null and perfect anchors.
- **Docs alignment** (118 lines, 12 rows, 1 PNG): the opening scene; `## Key results — NAB headline` leads with the pages story. `## Non-headline datasets and rejected refinements` is effectively Development history, so rename it to that. `## Pipeline` moves above Limits.
- **Flags:** F-03a, F-03b.

#### 04 · NLP classification

- **Diagnosis:**
  - A headline-stuffed bold opener.
  - Dictionary sentences ("A floor is a trivial reference policy.", "Truncation means…").
  - Figure tours ("The class-balance figure shows…").
  - **The same diagram fence (`auto-04-nlp-classification-3`) in `background` and `evaluation`.**
- **The story:** the decision flipped on a rerun. The committed reference selects the LLM-review cascade, which sends 22 of 1,000 uncertain items to a hosted model for +0.001 macro-F1. A per-row replication selects the plain transformer instead, and its paired interval (−0.0081 to +0.0060, McNemar p = 1.000) shows the gain is indistinguishable from zero.
  - **Recommended opening:** "The model I would have shipped changed when I ran the experiment again."
  - **Lesson:** a review step that changes about 1 answer in 1,000 cannot be validated on 1,000 items.
  - **External anchor:** the full-data DistilBERT ties the public `textattack` checkpoint on all 7,600 test rows (94.59% against 94.79%, interval crossing zero).
- **Failure → fix beats:** the bounded-ladder logic (the cheapest rung that earns its gain); the τ = 0.6 gate fit on rows that are 89% training rows for the full-data model, a caveat stated once; and HPO's +0.0073 margin of about 1.7 seed SDs.
- **Anchors** (`reports/misclassification_examples.json`, validation-selected bounded model):
  - *"Dell Exits Low-End China Consumer PC Market"*, gold Sci/Tech, predicted Business.
  - *"U.S. Misses Cut in Olympic 100 Free"*, gold World, predicted Sports.

  Both show that the remaining errors are partly label ambiguity. Business→Sci/Tech is the top confusion pair (25 of 250). Label which model each example and confusion matrix comes from.
- **Protected strings:**
  - `story.yaml` and `README.md`: `0.9529`, `0.9539`, `0.023671`.
  - `story.yaml`, `README.md` and **`docs/projects/04-nlp-classification.md`**: `0.0081`, `0.0060`, `1.000`.
- **`short_version`:** lead with the flip in plain words. Today it says "committed reference selects the cascade; replication selects transformer instead". Keep `$0.023671` (protected in the story) and the research-only licence.
- **Docs alignment** (185 lines, 27 rows, 5 PNGs): the blockquote's second paragraph already tells the flip, so promote it into the opening prose in "I". The selected-cascade, data-scale, training and serving-economics sections stay. Keep all 27 rows.
- **Flags:** F-04a, F-04b, F-04c.

#### 05 · Churn modeling

- **Diagnosis:**
  - `results` has the highest density in the repository (15.5) and a 75-word bold opener.
  - Figure and diagram tours ("The churn-profile figure shows…", "The evaluation diagram shows…").
  - An em dash in a bold slogan.
  - **A stale Limits bullet that contradicts `results`** (F-05a).
- **The story:** accuracy picks the wrong customers.
  - **Recommended opening (paradox):** "A model that predicts nobody will leave is 73.5% accurate, and it is the most expensive policy on the table."
  - Then the cost model: a wasted offer costs $1 and a missed churner $5. The cutoff is frozen at 0.175 from training folds, never from test labels.
  - The result: $601 against $1,035 for contacting everyone (−41.9%, interval −$508 to −$353). Across 20 repeated splits the saving ranges $340 to $439.
- **Failure → fix beats:**
  - The synthetic twin's optimal cutoff (0.700) does not transfer to real data, so the cutoff is re-derived per regime (`churnCycle.ts`; verify in the story).
  - The contract-length blind spot: two-year customers' recall is 2 of 9 under the served policy and 0 of 9 for the raw model.
- **Anchors:** the segment contrast (month-to-month churn 42.7% against 2.8% for two-year contracts); the two-year recall blind spot; and the external placement (ROC-AUC 0.829–0.839, just under published 0.840–0.846).
- **Protected strings** (`story.yaml` and `README.md`): `601`, `1,035`, `392`, `439`, `340`. The magnitudes are claimed without sign: the story uses U+2212 and the README uses ASCII.
- **`short_version`:** already plain (161 characters). Optionally add the repeated-split range.
- **Docs alignment** (137 lines, 19 rows, **8 PNGs**): the opening scene; keep all 8 figures with lead-ins; `## Data-quality record` stays.
- **Flags:** F-05a, F-05b.

#### 06 · Routing optimization (VRPTW)

- **Diagnosis:**
  - Figure tours ("In the solver-profile figure, lower distance is better…").
  - "our fast route finder" in the card.
  - A 599-word `training` section that walks the ladder with numbers in every sentence.
  - 7 bold openers.
- **The story:** distance against trucks.
  - **Recommended opening (surprise):** "My search finds a shorter route than the best published plan on 5 of 56 days, and it is still worse on every one of them, because it uses more trucks."
  - The SINTEF reference ranks fewest vehicles first. ALNS averages 4.23% extra distance (interval 3.22 to 5.28) in about a second, with 3.73 more trucks.
  - The ladder from random (317%) through greedy, savings and local search to ALNS is told as "what each step fixed".
- **Failure → fix beats:**
  - The honest negative: randomized restarts never paid (k = 1 chosen).
  - The fleet-first twin reaches 4.30% distance with 10.9 vehicles.
  - CP-SAT stays near its 17.6% starting gap in the 30-second window.
- **Anchors:** C101's map (narrow time windows of 37–89 units in a 1,236-unit day) and C203 as the worst day (19.48%).
- **Protected strings** (`story.yaml` and `README.md`): `4.23`, `3.22`, `5.28`.
- **`short_version`:** add the truck trade-off as the point, not as a trailing clause.
- **Docs alignment** (123 lines, 10 rows, 3 PNGs): the opening scene; `### Exact solver's role` stays; Limits mirror the story.
- **Flags:** F-06a.

#### 15 · Dynamic pricing with RL

- **Diagnosis:**
  - "We" 12 times ("We taught a system", "M5 tells us…").
  - Figure IDs in prose (`price_traces`, `bound_share_by_rho`, `gap_by_slice`), already flagged by the lint.
  - A long `results` paragraph of interval ledgers.
  - A bold slogan opening `conclusions`, which scores Flesch 28.9.
- **The story:** a negative primary result told as a useful engineering result.
  - **Recommended opening (direct answer):** "The learned pricing policy lost."
  - It beats three simpler rules but trails the tuned static price, 0.5120 against 0.5217 (−1.86%, paired interval −0.0114 to −0.0080, below zero in all 2,000 resamples), with zero rule violations.
  - **The surprise:** the winning static rule picks the top price step (1.30×), because the simulator's assumed elasticity rewards it. That is a lesson about simulator priors.
  - The post-hoc slice: the gap shrinks to indistinguishable from zero in the most price-sensitive third. Label it post-hoc and uncorrected, stated once.
- **Anchors:** fixed-seed episodes 89, 654 and 773, selected by seed before outcomes were seen. B1 beats the relaxed upper bound on 350 of 1,000 stochastic episodes, which explains why the bound is a ratio of means.
- **Protected strings** (`story.yaml`, `README.md` and **`docs/projects/15-dynamic-pricing-rl.md`**): `0.5120` and **ASCII** `-1.86`. Do not convert it to U+2212.
- **`short_version`:** keep the negative-result framing and the ASCII `-1.86%`.
- **Docs alignment** (125 lines, 8 rows, 5 PNGs): the opening in "I"; `## Sealed results` leads with the loss and the 1.30× surprise.
- **Flags:** F-15a.

### Batch 3: 08, 10, 11, 12, 13 (systems and infrastructure; 12 before 13)

#### 08 · LLM inference and serving

- **Diagnosis:**
  - "We measured…", and "author-reported" appears 6 times, including in `roadmap` and `key_concepts`.
  - Dictionary sentences ("Synthetic means made locally.").
  - Diagram tours ("Follow the serving-grid diagram from left to right").
  - `results` is only 153 words and covers one engine comparison.
- **The story:** I tried to reproduce my own benchmark and could not.
  - **Recommended opening (failure):** the re-measurement gate returned STOP. Run 1 drifted +20.5% against a ±10% tolerance after the host moved from Ollama 0.40.4 to 0.40.17 under co-tenant load. So the committed numbers describe one original run, not a reproduced result.
  - Then what that run shows. The 4-bit MoE is fastest (0.81 s p95, about 7× the dense 32B arm's tokens per second), but every cell scored 1.00 on the quality checks, so "fastest" cannot mean "best".
  - The MLX-versus-llama.cpp 2.9× gap is confounded by quantization.
  - Cost: about $0.12 per 1M output tokens for electricity only, below one hosted price and above another.
- **Anchors:** one of the 8 prompts with its keyword checklist (`data/bench_run.json`), the Gemma4 MLX against Q8_0 pair, and the hosted price checks dated 2026-11-29.
- **Protected strings:** `67.7`, on **`README.md` only**. The story is not covered by the checker, so the truth ledger is the only guard for `story.yaml`.
- **`short_version`:** lead with STOP and the saturated quality check.
- **Docs alignment** (195 lines, 13 rows, 3 PNGs, 1 mermaid): the header "author-reported 128 GB" becomes first person; `## What the numbers say` becomes the opening; `## Architecture` stays.
- **Flags:** F-08a (B0.3), F-08b, F-08c.

#### 10 · Retention uplift and experimentation

- **Diagnosis:**
  - `results` is a 509-word interval ledger with 66 code spans.
  - `background` bullets carry 6+ numbers each.
  - Dictionary sentences ("A decile is one of ten equal groups.").
  - "Population-scale values were not computed" is repeated three times.
- **The story:** at one cent an email, the cleverest targeting loses.
  - **Recommended opening (paradox):** "At one cent per email, mailing every customer beats any model I built."
  - Uplift targeting beats random sends at a 25% budget by +$2,812 (+70%, interval +$718 to +$4,767), but loses to mailing everyone by −$9,265. Targeting only wins above about $0.30 an email.
  - **Honest end:** the ranking signal beats random but cannot tell the learners apart (Qini and AUUC intervals span zero).
- **Anchors:**
  - The randomization check: about 21,300 customers per arm with about $242 mean prior spend.
  - The top-25% policy mails 10,653 emails for about 61 of about 145 incremental conversions (`upliftJudging.ts`; verify in `reports/metrics.json`).
  - The two Mens AUUC intervals from two resampling schemes (F-10a).
- **Protected strings** (`story.yaml` and `README.md`): `2,812`, `42,613`, `+$718`, `+$4,767`, `−$13,125`, `−$5,808` (U+2212).
- **`short_version`:** already close; state the mail-everyone paradox first.
- **Docs alignment** (160 lines, 7 rows, 4 PNGs, 1 plural): the opening in "I"; `## What it shows` folds into it.
- **Flags:** F-10a, F-10b.

#### 11 · DataFrame engines benchmark

- **Diagnosis:**
  - "We run…", "We log…".
  - Dictionary-heavy ("Exploratory data analysis (EDA) means…", "Parquet is a column-oriented file format, and CSV stores a table as text.").
  - Diagram tours in four sections.
  - `results` has 50 code spans.
- **The story:** the parity check caught a bug before the speed test meant anything.
  - **Recommended opening (failure):** "pandas silently lost 1,658 taxi trips." Its CSV reader turned the zone table's literal "N/A" borough into a missing value, and the group-by dropped those rows. Only comparing every engine's output row for row caught it. This is the same "N/A" bucket that project 07 keeps on purpose.
  - Then speed. Polars is ×19.2 and DuckDB ×14.9 faster than pandas by geometric mean. sqlite's from-files workflow is about 29× slower, with loading not timed separately.
  - **Honest end:** Polars is clearly fastest on only 2 of 10 tasks. On the other 8 it overlaps DuckDB within repeat noise.
- **Anchors:** the `groupby` memory case (sqlite 992.6 MB against pandas 718.2 MB); the four out-of-month pickup dates in a January file; and pandas CSV read time (1.16 s) against the columnar band (2–83 ms).
- **Protected strings:** `×19.2`, `×14.9` (U+00D7), on **`README.md` only**. Metrics are DVC outs for this project, so checks read the README.
- **`short_version`:** lead with the dropped trips.
- **Docs alignment** (119 lines, 13 rows, 2 PNGs): the opening in "I"; Limits mirror the story.
- **Flags:** F-11a (B0.3), F-11b.

#### 12 · Tabular ML lifecycle

- **Diagnosis:**
  - "We compare…".
  - **A diagram ID named in prose** (`auto-12-tabular-ml-lifecycle-1`), plus figure IDs (`mi_lollipop`, `ablation_dotplot`).
  - v1/v2 version archaeology across sections.
  - A 595-word `training` section.
- **The story:** fixing two bugs changed which model I shipped.
  - **Recommended opening (failure):** the v1 lags shifted by position, not timestamp, and drifted up to 36 hours after the October 2012 gap. The pruning rule also dropped `atemp`, the more informative of a correlated pair.
  - Fixing both made the neural network worse (25.43 → 27.16) and LightGBM better (25.37 → 23.76), so LightGBM became the served model. This explains why project 13 serves LightGBM.
  - Headline: 23.8 against 73.0 for the seasonal-naive floor, a gain of 49.2 rentals an hour with its hourly interval. Day and week blocks are sensitivity checks.
- **Anchors:**
  - The UCI season codes run one season early: "spring" covers December 21 to March 20. That is the `eda` surprise.
  - The morning peak at 08h and evening peak at 17–18h.
  - The ablation row (dropout and weight decay off) that beat the served model on validation (29.5 against 31.9) but was never a candidate, which shows protocol discipline.
- **Protected strings** (`story.yaml` and `README.md`): `23.8`, `49.2`, `25.43`.
- **`short_version`:** remove the code span (`` `atemp` ``) and the hard line breaks; lead with the served model and the floor.
- **Docs alignment** (127 lines, 7 rows, 2 PNGs): the opening in "I"; the v1→v2 paragraph (docs:106–111) moves to `## Development history`.
- **Flags:** F-12a (blocking, B0.3), F-12b.

#### 13 · Model API serving

- **Diagnosis:**
  - "We packaged…" in the card.
  - Slogan openers ("The measured ledger keeps its caveats attached.").
  - `evaluation` density of 13.9.
  - **Stale v1 diagrams** in `background`, `objectives` and `conclusions`.
- **The story:** turning project 12's model into a service, and finding that the model is the cheap part.
  - **Recommended opening (surprise):** "The trees take microseconds; my service answers in about 2 ms." Published batch-1 compute figures are in the tens of microseconds, so most of the latency is probably HTTP, JSON and the event loop. This is a hypothesis: the components were not profiled.
  - The gates: exact reproduction (23.7636) and native-to-ONNX parity (2.6e-4, inside a 6.8e-3 limit).
  - The image shrinks from 6.5 GB (v1, with PyTorch) to 1,060 MB to a 292 MB ONNX-only image.
  - Honest throughput: 562 → 1,087 → 809 → 884 requests per second, with no clean knee.
- **Anchors:** one real `/predict` request and response, plus the 422 on a malformed body (from the committed tests or the probe grid; the implementer picks and cites one). Cross-link to 12's v2 fix.
- **Protected strings** (`story.yaml` and `README.md`): `1.7`. The check is a weak substring, so keep "1.7 ms" explicit in `results` and the table.
- **`short_version`:** replace the parity-formula notation with plain words; keep 1.7 ms and the image sizes.
- **Docs alignment** (125 lines, 12 rows, 4 PNGs): the header "author run" becomes first person; the v1 study (docs:102, 122–123) moves to `## Development history`.
- **Flags:** F-13a (blocking, B0.3), F-13b, F-13c, F-13d.

## 5. Per-batch workflow

| Step | Owner | Output |
|---|---|---|
| 1. Draft | Implementer, drafting directly in `story.yaml` and the docs page from the guide and this plan | Working-tree edits |
| 2. Truth ledger | Implementer | Disposition list per project (guide § 10.2), protected-string check, list of removed fences |
| 3. Gates | Implementer | All of guide § 10.3 green; lint warnings listed with a one-line justification each |
| 4. Screenshots | Implementer | Desktop and mobile per case study |
| 5. Editorial review | Claude, line by line against the 7-item rubric | `collaboration/reviews/20261211-storytelling-batch<N>/04-review-response.md` with required and optional findings |
| 6. Fixes | Implementer | Required findings resolved and touched gates rerun |
| 7. Owner skim | Owner, on the rendered site | Batch sign-off |
| 8. Commit | Owner | One commit per batch: `docs(stories): storytelling rewrite batch N (02, 07, 09)` |
| 9. Deploy | Owner | After Batch 1, then after Batch 3 |

**Drafting fallback** (per brief §4): if more than about a third of the Batch 1 paragraphs need rewriting in review, I switch to drafting Batch 2 and Batch 3 in design files (`batch<N>-<id>-draft.md`), as in the pilot, and the implementer ports them.

**Ordering within a batch:** Batch 1 runs 02 → 09 → 07, with 07 last so that B0.3 can land first. Batch 2 runs 15 → 05 → 06 → 03 → 04, simplest first. Batch 3 runs 11 → 08 → 10 → 12 → 13.

**Deploy cadence (recommended): after Batch 1 and after Batch 3.** Batch 1 is the guide's stress test, and the owner should judge it on the live site before scaling. It also ships 01: `31fb55d5` postdates the last logged release (`003c0612`, in `42aa702b`). Batch 2 is committed but not deployed, so the final deploy carries Batch 2 and Batch 3 together. A single deploy at the end is possible, but it delays the only live feedback until all 14 articles are done.

## 6. Fact and artifact flags found during the scan

None of these is fixed by this plan. Each needs the listed disposition inside its batch, or an owner decision.

| ID | Project | Finding | Evidence | Proposed disposition | Blocking |
|---|---|---|---|---|---|
| F-07a | 07 | The background spec `07-mobility-pipeline` still says "Served gbm_tuned: MAE 4.676 … −28.3% vs the stored 25 h lag" and "p90 band covers 90.8%". The served model is `gbm_lgbm_tuned` (4.507 MAE, 90.9% coverage). It also says "Observed pipeline peak ≈ 1.8 GB RAM", while the story says "no peak RAM number is committed". | `apps/showcase-web/src/diagrams/mobilityPipeline.ts:60`; `story.yaml:330` | B0.3: relabel from `reports/metrics.json`, and drop the RAM fact unless a committed source exists. | **Yes (07)** |
| F-07b | 07 | `check_headline_numbers.py` protects the superseded `gbm_tuned` against the stored target−25 h lag (4.674 / 6.517 / 28.3) and its paired intervals. The headline is now `gbm_lgbm_tuned` against aligned same-hour-yesterday (4.507 / 5.504 / 18.1%; day-block interval for the delta −1.399 to −0.525). | `scripts/check_headline_numbers.py` `_m07`, `_m07_paired`; `reports/metrics.json` `analysis.aligned_seasonal_naive` | Keep the protected values in Exact numbers as "Superseded comparison" (no prose). B0.4b re-points the checker. | No |
| F-07c | 07 | Earlier validation split zones instead of time; that is fixed, and earlier margins are superseded. It is the best failure → fix story, but the mechanism is only one line in README and docs. | `README.md:227`, `docs/projects/07…md:196`, commit `20501844` | Verify the mechanism in DESIGN.md before telling it, or keep it to the documented line. | No |
| F-07d | 07 | The conclusions fence `auto-07-open-data-mobility-3` says "serve gbm_tuned · mean + p90". | `diagrams/auto/07-open-data-mobility-3.ts:25` | Drop the fence (01 precedent). | No |
| F-02a | 02 | The protected string `` `23.6%` to `41.6%` `` includes backticks, which conflicts with rule 5. | `_m02_origins` | Keep it verbatim in Limits or Exact numbers, or B0.4a. | No |
| F-02b | 02 | `catalog_meta.json` records `series_universe.pooled_strategy: "recursive"`, while `metrics.json` records `"direct"`. The catalog self-check reports 0.0 blend drift. | `reports_m5_full/catalog_meta.json`, `metrics.json` `pooled_strategy` | Before quoting catalog series as examples, confirm that the catalog curves equal the scored blend. Otherwise use only the series IDs and volumes. | No |
| F-02c | 02 | The best single model on test (`lgbm_pool_store`, 0.6219) carries weight 0.00 in the blend. The 0.95-weight member scored 0.6225. | `metrics.json` `test`, `ensemble` | Not an error. Tell it as the near-tie surprise, with its spanning interval. | No |
| F-09a | 09 | Limits call "$0.603036" a "cloud-equivalent metered total". It is the sum of both arms' **ledger** spend (0.388643 + 0.214393). The card-rate estimates are 0.630609 and 0.41319. | `reports/baseline_vs_graph_20261211/summary.json` | Reword as "combined ledger spend, both arms". | No |
| F-09b | 09 | The comparator experiment reports pass^5 = 16/19 for **both** arms. The 2026-11-26 repeats report 17/19. These are different runs. | `summary.json`; `live_repeats_20261126/repeats_summary.json` | Never put them in one sentence without run labels. 17/19 stays protected. | No |
| F-09c | 09 | `short_version` is at the 280-character cap and quotes the task ID h08. | `story.yaml:2` | Proposed replacement is 273 characters. | No |
| F-03a | 03 | Two different 0.527 values exist: pointwise PR-AUC 0.5271 and point-adjusted (k = 2) range precision 0.5274. The checker's `0.527` refers to the second, but `background` uses it as PR-AUC. The checker passes either way. | `reports/nab_metrics.json` `overall.pr_auc`, `pa_k_2_precision_interval` | Name each value with its metric. Keep the protected `0.527 [0.230, 0.811]` sentence attached to "range precision at the 2% budget". | No |
| F-03b | 03 | "≈0.23 test-span prevalence floor" has no obvious source. The no-skill **range** PR-AUC mean is 0.228, and the precision interval's low end is 0.230. | `nab_metrics.json` `no_skill` | Trace the floor to its source before reuse, or drop it. | No |
| F-04a | 04 | `auto-04-nlp-classification-3` is used in both `background` and `evaluation`. 04 has no hand-built background spec. | `story.yaml` | Keep it in one section only (guide § 9). | No |
| F-04b | 04 | The τ = 0.6 gate was fit on 400 rows, 356 (89%) of which are training rows for the full-data model. | Limits | State once in Limits, with a pointer in `evaluation`. | No |
| F-04c | 04 | The confusion matrices and misclassification examples come from the bounded, validation-selected model, not the full-data headline model. | `misclassification_examples.json` `model` | Name the model in every figure lead-in and caption. | No |
| F-05a | 05 | Limits say "Fairness numbers describe the raw model at its OOF-frozen threshold, not the served calibrated policy", but `results` now reports served isotonic slices (`analysis.slices_calibrated`) beside the raw ones. | `story.yaml` Limits vs `results` | Verify in `metrics.json` and correct the stale Limits bullet. | No |
| F-05b | 05 | The synthetic-twin cutoff (t* = 0.700) "does not transfer" appears in the diagram spec. Its place in the story or docs is unverified. | `diagrams/churnCycle.ts` | Use it as a failure → fix beat only if it traces to a committed metric. | No |
| F-06a | 06 | "ALNS wins distance on 52 of 56" (against the other solvers) and "beats the published reference on 5 of 56" are two different comparisons. | `solverLadder.ts`, `story.yaml:147,157` | Label each comparison explicitly. | No |
| F-15a | 15 | The protected `-1.86` uses an ASCII hyphen-minus, unlike the U+2212 convention elsewhere. | `_m15` | Keep ASCII on all three surfaces. | No |
| F-08a | 08 | The background spec `08-serving-benchmark` says "Five serving setups". The run has seven builds. | `diagrams/servingBenchmark.ts` | B0.3 relabel. | Yes (08, Batch 3) |
| F-08b | 08 | The gate file labels the committed run 2026-11-16. The raw `started_at` is 2026-10-15. This is already disclosed in Limits. | `reports/remeasure_gate.json` | Keep the disclosure once, in Limits. | No |
| F-08c | 08, 13 | "author-reported" and "author run" appear in public prose, which breaks the Q3 voice rule. 08 also has it in `roadmap` and `key_concepts`. | `story.yaml`, docs headers | Rewrite in first person. For `roadmap`, see OQ4. | No |
| F-11a | 11 | The background spec says Polars is "Fastest on 9 of 10 tasks". The story says it is clearly fastest on 2 of 10 and overlaps DuckDB within noise on 8. | `diagrams/engineBenchmark.ts` | B0.3: reword as "lowest median on 9 of 10; clearly ahead on 2". | Yes (11, Batch 3) |
| F-11b | 11 | Metrics are DVC outs (repo-conventions exception), so ledger checks read the README. | `repo-conventions.md` | The truth ledger includes README numbers for 11. | No |
| F-12a | 12 | The background spec `12-lifecycle-pipeline` is entirely v1. It says "Served MLP: 25.4 test MAE", "beats the 83.2 floor by 57.8", "CI [52.5, 63.1]", "atemp is pruned", and "positional shifts". The current values are LightGBM 23.8, floor 73.0, gain 49.2, `atemp` kept, timestamp lags. | `diagrams/lifecyclePipeline.ts:42–69` | B0.3 rewrite from `reports/metrics.json` or the README (DVC-out exception). | **Yes (12)** |
| F-12b | 12 | `short_version` contains a code span and hard line breaks. | `story.yaml:2–5` | Rewrite it. | No |
| F-13a | 13 | The background spec `13-serving-pipeline` is entirely v1. It says "MLP re-derived", "25.4316", "7.2e-07", "1.6 ms p50", "~950 req/s", "6.5 GB". | `diagrams/servingPipeline.ts:12–16` | B0.3 rewrite from `reports/metrics.json`. | **Yes (13)** |
| F-13b | 13 | The conclusions fence `auto-13-model-serving-5` carries only v1 values, and the objectives fence `auto-13-model-serving-1` says "MLP · from committed recipe". | `diagrams/auto/13-model-serving-{1,5}.ts` | Drop both fences, or regenerate them (code task). | No |
| F-13c | 13 | "~2 ms p50 is mostly HTTP, JSON and event-loop overhead" is inferred from external microbenchmarks. The components were not profiled. | `story.yaml` Limits | Keep hedged wording ("likely"), stated once. | No |
| F-13d | 13 | 13 reproduces 12's v2 model (23.7636). 12's rewrite must land first so both pages tell one story. | — | Order: 12 before 13. | No |

**Not flagged but worth knowing:**

- 01's own follow-ups A2 (the Q3a judge record) and A6 (three results charts still plot `final_v3`) remain open from the pilot.
- No inbound `#anchor` links point at any of the 13 docs pages (checked across `docs/`, root and project READMEs, and `apps/showcase-web/src`), so their headings can be renamed safely. Re-check before each batch.
- Shared facts across projects must stay identical: 07 and 11 (NYC TLC, the "N/A" borough), 12 and 13 (the v2 LightGBM at 23.7636), 02 and 15 (the pinned M5 files), and 01 and 09 (the 3,589-chunk Wikipedia index).

## 7. Risks

| Risk | Guard |
|---|---|
| A number disappears in a rewrite | Truth ledger, plus the protected-string check per surface (format-sensitive values listed per project) |
| A rewritten story contradicts a diagram the test pins to `background` | B0.3 before the owning batch, and fence fact-checks in the ledger |
| The prose drifts casual or imprecise | Rubric review line by line, and the owner skim on the rendered site |
| Stories grow without limit | Calibrated ceilings (guide § 11). Smaller projects should come in well under 01. |
| Reframing a result (09's graph against baseline, 04's flip) reads as a new claim | Each reframing uses only committed artifacts, and OQ3 asks the owner first |
| A batch regresses the rendered layout | Screenshots and `npm test` / `npm run build` |

## 8. Open questions for the owner

1. **OQ1. Batch 0 sequencing.**
   - **(a, recommended)** Land all of B0.3 (five diagram specs) at once before Batch 1.
   - **(b)** Land only 07's spec before Batch 1, and the rest before Batch 3.
2. **OQ2. Checker clean-ups (B0.4).**
   - **(a, recommended)** Do both: un-backtick 02's origins range, and re-point 07 to the served model's aligned comparison. Both are small changes to `scripts/check_headline_numbers.py`, with README containment for 07.
   - **(b)** Leave the checker alone and keep the strings verbatim in Exact numbers.
3. **OQ3. Reframings.** Do you approve these narrative choices? Each uses only committed records.
   - 09 leads its verdict with "a plain tool-calling agent scored about as well; the graph buys an audit trail".
   - 04 leads with "the decision flipped on rerun".
   - 07 states "missed my 20% target" in `short_version`.
4. **OQ4. Voice in `roadmap` and `key_concepts`.** 08's `roadmap` says "author reports quiet". `roadmap` is a non-goal for this round. Do you allow one-word voice fixes there, so that no "author" wording remains in public copy?
5. **OQ5. Deploy cadence.**
   - **(a, recommended)** Deploy after Batch 1 and after Batch 3.
   - **(b)** A single deploy at the end.
