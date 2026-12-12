# Batch 2 · 03 (`03-anomaly-detection`): Draft v1

Date: 2026-12-12
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§4 Batch 2 → 03, §6 F-03a, F-03b), the `01-rag-agent` and `07-open-data-mobility` exemplars, and `main` at `eae3d596`.

## How to read and mark up this draft

- **§A** lists fact flags and judgment calls. A1 (F-03a), A2 (F-03b) and A3 (a new diagram-spec flag, F-03c) come first.
- **§B** is the complete replacement for `projects/03-anomaly-detection/story.yaml`. `roadmap` and `figure_captions` are byte-identical to `main`; `key_concepts` changes one word (A6). The implementer ports this block as-is.
- **§C** is the complete replacement for `docs/projects/03-anomaly-detection.md`.
- **§D** gives the new `short_version` and the two containment edits.
- **§E** has the rubric self-check, the scratch lint and gate pre-checks, and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser (backticked words counted). "Prose only" drops table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) it carries |
|---|---:|---:|---|---|
| `background` | 219 / 220 cap | 219 | Failure: 16 of 17 incidents found at 1,609 alerts (plan §4 opening) | The headline detector's raw alert count |
| `objectives` | 512 | 391 | The naive approach: grade by pointwise PR-AUC, which never sees the pager | 0.527 PR-AUC against the ≈0.23 random floor (F-03a, F-03b) |
| `data` | 334 | 334 | What the data is | Three NAB families; the three quiet series; machine-temperature's two ~47 h windows; 17%–34% in-window share |
| `eda` | 287 | 287 | A finding that set a design limit (synthetic is too easy) | kNN distance 20.5 vs 9.5; ambient temperature: 508 alerts on 2,163 readings |
| `training` | 681 | 681 | A failure (1,609 alerts are not 1,609 events) | 1,609 → 258 → 80; AWS request-latency series (IF 4 pages / 1 caught vs ensemble 2 pages / 2 caught); `_ranks` excerpt |
| `evaluation` | 522 | 357 | A failure of the measurement itself (recall is nearly free) | Random recall 0.885; seasonal-naive baseline; seven threats in a table |
| `results` | 774 | 641 | Direct answer ("Paging rules did most of the work…") | Request-latency and single-page traffic sensors; `nyc_taxi` panel (3 of 4, 179 alerts, clipped Thanksgiving window); three incidents lost to the cap; 9 of 19 false pages on the quiet series |
| `conclusions` | 2,648 (689 visible, rest collapsed) | — | A lesson led by its story (508 alerts on 2,163 readings) | Ambient temperature; fusion's failed coverage gate |
| **Main thread (7 sections)** | **3,329** | **2,910** | | |

Bold first lines: 0 of 8 (cap 3; old article 7). `(#sec-…)` links: 0 (old article 7). Cards: `background`, `data`, `results`, `conclusions`; numbers per card 0, 0, 0, 0. Code spans in main-section prose: **0** (old article: about 220). Figure IDs in prose: 0 (old: 12 distinct IDs, 16 mentions). Diagram tours: 0 (old: "Follow the flow in three steps", "Read the diagram from left to right", "The diagram connects the limits to the decision path"). Plural voice: 0 (old: 7).

The old article had 1,907 main-thread words; this draft has 3,329, against 01's 3,845. Prose only, it reads in about 12 minutes. The largest growth is `training` (the three mechanisms now carry failure → fix → example → evidence) and `results` (four behaviours, each with a real series).

## A. Fact flags & notes

**A1. F-03a, two different 0.527 values (resolved in copy).** `nab_metrics.json` holds `overall.pr_auc = 0.5271` (pointwise PR-AUC, macro mean over the nine scored series) and `overall.pa_k_2.range_precision = 0.5274` = `pa_k_2_precision_interval.point` (range precision when each series alerts on the top 2% of its scored readings). The checker's `0.527` is the second. The old `background` used `0.527` as PR-AUC. In the draft:
- `background` and `results` attach `0.527` with `0.230 to 0.811` to **range precision at the 2% budget** only.
- `objectives` names the other one as pointwise PR-AUC and says in one sentence that the matching digits are a coincidence.
- Exact numbers gives both at four decimals with their JSON keys. The docs page does the same in one sentence.
- `evaluation` says plainly that the 2%-budget precision comes from a threshold **sweep** (each series alerts on exactly its top readings). It is a ranking check, not the fixed train-anchored threshold, whose raw-stream range precision is 0.107. The old article never said this in the main thread.

**A2. F-03b, "≈0.23 test-span prevalence floor" (traced, kept).** The overall PR-AUC is the macro mean of the nine per-series PR-AUCs (checked: mean = 0.5271). A random ranking's expected average precision equals prevalence, and the mean of `series.*.point_prevalence` over the nine evaluable series in `nab_metrics.json` is **0.2313**. So the floor is sound but derived; no committed field holds it. The draft keeps "about 0.23 for a random ranking" in `objectives` and names its derivation in Exact numbers and on the docs page. It is distinct from the no-skill **range**-PR area 0.228. *Optional code follow-up:* add `overall.point_prevalence_mean` to `nab_metrics.json` so the floor becomes a committed field.

**A3. New flag F-03c: background spec `03-detection-pipeline` has two loose labels (non-blocking).** All of its numbers match committed metrics (0.527 PR-AUC, 1,609, 16 of 17, 80, 0.157 → 0.315, 0.729, 0.107). Three words are off:
- The `detector` node says "tuned on train-side validation". The NAB detectors use config defaults (`nab_sweep.py:11` "untuned (config defaults)"; `nab_refinement.py:19` "NAB carries no tuned variants by convention"). The headline cell runs at the default (2%, 24 h) operating point.
- The `features` node says "windows [10, 60] minutes". On NAB the windows are 10 and 60 **samples** (`nab.py:187`, `rolling_mean(window_size=w)`), and NAB series are not sampled once a minute.
- The node label "Rolling features" omits the residual columns of the headline rolling+residual cell.

The story does not repeat these claims. The diagram's one-line caption ("The detector never changes; all the savings come from the two steps after its threshold") is true as drawn. I recommend a B0.3-style relabel ("Untuned fit on the first 70%"; "Rolling mean/std over 10 and 60 samples, plus rolling-median residuals"). This is a code change, outside this draft.

**A4. Opening sentence carries numbers (deliberate).** Rubric item 1 allows only scale in the first sentence. The plan's recommended opening ("16 of the 17 … 1,609 alerts") is the scene itself, and the owner approved it in §4, so I kept it verbatim.

**A5. Derived anchors (all from committed fields, none new measurements).** The owner should know these are computed, not quoted:
- **Lost to the daily cap.** Dedup-only 258 alerts touching 16/17 comes from `nab_refinement.json → candidates.isolation_forest.overall.streams.deduped`. The budgeted stream touches 12/17 (same file). The ensemble's 13/17 and IsolationForest-rolling's 13/17 come from `nab_vus_pr.json → summary.*.budgeted_events_detected`.
- **"Not the same 13".** Per-series budgeted `events_detected` in `nab_sweep.json` show IsolationForest catching both occupancy windows and one request-latency window, and the ensemble the reverse.
- **Three incidents lost to the cap (ensemble).** Raw vs budgeted `events_detected` in `nab_sweep.json → series[*|ensemble+rolling]`: `ec2_cpu_utilization_24ae8d` 2→1, `speed_7578` 2→1, `occupancy_t4013` 2→1. "The cap held back the alert" follows by construction: the dedup stream still detects 16, and only the cooldown removes episodes.
- **9 of the 19 false pages.** Budgeted `alerts_fired` on the three series with `n_windows = 0` (4 + 4 + 1). With no window, every page is outside by the `nab_page_analysis.json` derivation rule.
- **Ambient temperature.** `n_test = 2,163`, `alerts_fired = 508` (23.5%) from `nab_metrics.json → series`. "Nearly a quarter" is that ratio.
- **In-window share.** "17% to 34%" is the min and max `point_prevalence` (0.167, 0.341) over the nine evaluable series.
- **NYC taxi's missed window.** It is the `2014-11-25 12:00 → 2014-11-29 19:00` window. `nab_official_score.json → corpus.window_clips` records it as clipped to start at the first scored timestamp, `2014-11-28 20:30`, so about 22.5 h are scored. The `nab_timelines.json` figure spec has no alert inside it (50, 6 and 74 alerts inside the other three; 49 outside). "Thanksgiving week" is my reading of the dates (Thanksgiving was 27 Nov 2014). Strike the word if you prefer the date range.

**A6. Claims corrected on purpose.**
- **"Minute" → "reading" for NAB.** In prose, the Protocol "Streams" bullet and one `key_concepts` word (`minute''s` → `reading''s`). NAB series are not per-minute; the synthetic stream is, and its captions keep "minute".
- **The 2% threshold is a training-side quantile.** Protocol now says so ("It bounds the training alert rate, not the test rate"). The old article implied a test alert budget.
- **"Same recall" no longer means "same incidents".** Both rolling detectors catch 13 of 17, but different ones (A5). Results and cards say "as many incidents".
- **"It does not halve missed incidents" → "it does not catch more incidents".** Same fact, plainer.
- **"Halves 66 pages to 35" is always tied to a single detector on rolling features.** It is never read as following the 80-page rolling+residual cell, which the old docs warned against.

**A7. Structure changes.**
- The old `## What the experiment taught` became `## What I would reuse`, and `## Measured alternatives` was added.
- The `auto-03-anomaly-detection-3` fence moved from the collapsed Protocol to the visible lessons, with a "what it proves" sentence.
- `figures:` placement is unchanged (12 figures, at most 3 per section).
- Docs: `## Non-headline datasets and rejected refinements` became `## Development history`, with the warning sentence. `## Pipeline` now sits above `## Limits`. No inbound `#anchor` links to this page (re-checked with a grep at `eae3d596`).

**A8. Diagram fences, fact-checked against committed metrics.**

| Fence | Section | Verdict |
|---|---|---|
| `03-detection-pipeline` (hand-built) | `background` | Kept (required). Numbers match; three loose labels flagged as F-03c |
| `auto-03-anomaly-detection-1` | `objectives` | Kept. 70% train, last-20% tune, later span scored, top-2% threshold, seeded random floor, two metric families all match Protocol |
| `auto-03-anomaly-detection-2` | `data` | Kept. 12 series, 9 evaluable / 3 train-only, 16 of 17, synthetic mechanics-only, NSL-KDD probe all match |
| `auto-03-anomaly-detection-3` | `conclusions` (moved up from Protocol) | Kept. Dedup, 24 h cap, +0.05 adoption, ensemble +0.010 below margin all match `nab_tune.json` |

None is stale; none is used twice.

## B. Full `story.yaml`

Complete replacement for `projects/03-anomaly-detection/story.yaml`. The `roadmap` and `figure_captions` blocks are copied byte for byte from `main`.

````yaml
project_id: 03-anomaly-detection
short_version: "On 12 NAB monitoring series, IsolationForest touches 16 of 17 incidents but fires 1,609 alerts. Merging bursts and a daily cap cut that to 80 pages; averaging three detectors' ranks cuts 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100)."
sections:
- id: background
  text_md: |
    My first detector found 16 of the 17 incidents in the benchmark, and it sent 1,609 alerts to do it. The fix was not in the model. It sat after the detector, in the rules that decide when an alert becomes a page.

    I scored that layer on a dozen real monitoring series from the Numenta Anomaly Benchmark (NAB). Three classic detectors rank each reading by how unusual it looks. Each burst of alerts then becomes one page, and no series pages more than once a day.

    ```diagram 03-detection-pipeline
    ```

    The detector never changes; all the savings come from the two steps after its threshold.

    With no refit, those rules cut the alerts to 80 pages, and averaging the detectors' rankings roughly halved a single detector's pages at the same recall. Range precision credits each caught incident once and charges every stray alert. When each series may alert on its top 2% of readings, it is **0.527** (bootstrap interval 0.230 to 0.811), about six times that of random alerts. The catch: I picked the averaged detector on the test spans, and about half its pages fall outside labelled incidents.

    **In plain terms:** Alert fatigue here was a paging problem more than a model problem. Paging rules did most of the work; a person still reads what is left.
  figures: []
- id: objectives
  text_md: |
    The usual way to grade an anomaly detector is to rank every reading by how unusual it looks and report the area under a precision-recall curve (pointwise PR-AUC). By that measure my first detector looked respectable: 0.527, against about 0.23 for a random ranking. That 0.527 is a different metric from the range precision in the opening, and the matching digits are a coincidence. More to the point, pointwise PR-AUC never sees the 1,609 alerts, because it grades a ranking and not a pager. So before scoring anything, I fixed the rules a result had to pass.

    ```diagram auto-03-anomaly-detection-1
    ```

    All three gates are set before the later span is scored, so no test label can move a split, a threshold or a metric.

    **Train on the past, score the future once.** Each series trains on its first 70% and is scored once on the rest. Tuning uses only the last 20% of the training span, so no test incident shapes a fit or an operating point. Detector choice was the exception, see results.

    **Fix the alert budget in advance.** The threshold sits at the top 2% of each series' training scores, which is the share of readings I assume to be anomalous. Test labels never move it, because a budget chosen after seeing the incidents would flatter the result.

    **Count incidents, not readings.** NAB labels windows that last from hours to weeks, and a window counts as caught when at least one alert lands inside it. Range recall is the share of windows caught. Range precision counts each caught window once and charges every alert that lands outside a window, and range-F1 balances the two. This stops one long incident from scoring as hundreds of hits, and it keeps a storm of stray alerts in plain view.

    **Beat chance, measured the same way.** Sixteen seeded random detectors alert at the same rate and are scored by the same rules. A detector that cannot clear their band has not shown skill, however good its recall looks.

    **Change a default only for a clear gain.** A tuned operating point replaces the default of a 2% budget and a 24-hour cooldown only if it improves validation range-F1 by at least 0.05. I set that margin before the search ran, so a lucky setting on a few validation windows cannot slip in.

    | Rule | Fixed before scoring | What it showed |
    |---|---|---|
    | Past-only split | Train on the first 70%, tune on the last 20% of training, score the rest once | Operating point is test-blind; the averaged detector was chosen on test spans |
    | Fixed budget | Top 2% of each series' training scores | 1,609 raw alerts on the headline detector |
    | Incident scoring | A window counts as caught when at least one alert lands inside it | 16 of 17 windows touched raw; 13 of 17 after paging rules (averaged detector) |
    | Random floor | 16 seeded random detectors at the same alert rate | Range precision 0.527 against 0.082 at the 2% budget |
    | Adoption margin | +0.05 validation range-F1 | Averaged detector's best change +0.010, so its default stays |
  figures: []
  metrics_keys: [random, isolation_forest]
- id: data
  text_md: |
    Twelve real series from the Numenta Anomaly Benchmark carry every headline number. They come from three families: AWS CloudWatch metrics such as CPU use and load-balancer request counts, failures with a known cause such as an overheating industrial machine and New York taxi demand, and road sensors that measure speed, travel time and occupancy. Each series is pinned by checksum, and the incident labels come from NAB's own combined windows file ([NAB dataset card](https://amm-ds.github.io/portfolio/data-registry/nab/)).

    Splitting each series by time leaves an awkward remainder. Nine series have at least one labelled incident in the scored 30%, 17 windows in all. The other three have labels only in their training span. I kept them: they count as zero in the twelve-series range recall, and any page they raise counts as false. Dropping them would hide exactly the pages a quiet series costs.

    What makes NAB hard to read is how wide its windows are. Between 17% and 34% of the readings in each scored span fall inside a labelled window. The machine-temperature series, for example, has two windows of about two days each in its scored span, and a detector that fires anywhere in those two days gets full credit. That is why a random alert stream already catches most windows, and why recall alone proves little here.

    ```diagram auto-03-anomaly-detection-2
    ```

    Only the nine series with scored incidents feed the incident metrics, and the synthetic and network sources never touch the headline.

    Two other sources test plumbing, not performance. A seeded synthetic stream of 20,000 one-minute rows, with 2% injected anomalies across CPU, memory and latency, gives the pipeline labelled data to check its mechanics against. The pinned NSL-KDD network-intrusion set checks that the code accepts a different data contract. With 56.9% of its test rows labelled as attacks, it says nothing about rare telemetry incidents.

    **In plain terms:** The headline rests on nine real series with incidents. The three quiet ones still count against the detector, and the synthetic and network data only check the plumbing.
  figures: []
- id: eda
  text_md: |
    The synthetic stream taught me what not to trust. Every injected anomaly spikes CPU and latency together while memory carries on as usual, and the anomalies sit far from everything else: their mean distance to the 20 nearest neighbours is about 20.5, against 9.5 for normal rows. Anomalies that isolated are easy for any detector, so the synthetic stream can show that the pipeline runs, but it cannot rank detectors by real precision.

    NAB looked nothing like that. IsolationForest scores overlap heavily inside and outside the labelled windows, and no threshold I tried separated incidents from normal traffic. A better threshold was not going to appear, so I stopped searching for one and started measuring what happens after it.

    A second finding made that decision urgent. The threshold is set so that 2% of training readings exceed it, but scored data does not have to behave like the training span. On the ambient-temperature failure series, the scored span holds 2,163 readings, and the detector raised 508 alerts on them, nearly a quarter. The budget, written as a score quantile, did not cap the test alert rate. Only a hard cap on pages would.

    So I measured three alert streams under the same threshold:

    - **Raw:** every reading above the threshold alerts. This is what trusting the detector alone costs.
    - **Deduplicated:** each unbroken run of above-threshold readings alerts once, at its highest score, because a burst is usually one event.
    - **Budgeted:** deduplication plus at most one page per series per 24 hours, because on-call attention is a hard limit even when the scores are not.

    The charts beside this section show the three synthetic channels and how far NAB scores overlap inside and outside labelled windows.
  figures: [eda_signals_overview, nab_score_distribution]
- id: training
  text_md: |
    Those alerts were not 1,609 separate events. A single disturbance pushes a run of consecutive readings over the threshold, and the raw stream pages for every one of them.

    ### Merge the burst, cap the day

    The first fix needed no refit. Merging each unbroken run into one alert at its peak, then allowing each series at most one page a day, changes only what reaches the pager. On the headline detector, merging alone took the alerts down to 258 and still touched every incident but one.

    The daily cap took them to 80 pages, and that step has a price. A page spent on a false alarm silences its series for a day, so an incident that starts inside that day goes unpaged. The budgeted stream reaches 12 of the 17 windows.

    The trade holds across the whole sweep. In all eight combinations of detector and feature set, the two rules cut load by 20 to 33 times and raised range-F1, while range recall fell by 0.13 to 0.25.

    ### Average ranks, not scores

    Combining detectors was the next lever, and the obvious way to do it lets one model decide. IsolationForest, the local outlier factor (LOF) and the one-class SVM report scores on unrelated scales, so a plain average follows whichever model has the widest range. I replace each detector's scores with their ranks within the series, scaled to the same range, and average those, so each model gets an equal vote on which readings are most unusual.

    An AWS request-latency series with two labelled failures shows the effect. On rolling features, IsolationForest alone sent four pages there and caught one failure. The averaged detector sent two, one inside each failure, and nothing else.

    Across all twelve series on rolling features, the averaged detector cut 66 pages to 35 and held range recall at 0.604. A paired bootstrap over series keeps the cut clear of zero, so it is not one series' luck.

    Ranking quality alone barely moved: on pointwise PR-AUC the averaged and single detectors sit within a few hundredths of each other. The gain shows up where paging needs it, in which alerts survive the rules.

    The whole mechanism fits in a few lines. Look for the rank step before the mean:

    ```python
    def _ranks(scores: np.ndarray) -> np.ndarray:
        order = np.argsort(scores, kind="stable")
        out = np.empty(len(scores), dtype=float)
        out[order] = np.arange(len(scores), dtype=float)
        return out / max(len(scores) - 1, 1)

    members = [fit_detector(d, x_fit, config) for d in BASE_DETECTORS]

    def score_ensemble(x: np.ndarray) -> np.ndarray:
        return np.mean([_ranks(member(x)) for member in members], axis=0)
    ```

    Excerpt from [nab_sweep.py](https://github.com/amm-ds/portfolio/blob/main/projects/03-anomaly-detection/src/anomaly_detection/nab_sweep.py).

    ### Tuning buys quiet with incidents

    The obvious next step was to tune the budget and the cooldown. I searched both on the training side only, fitting on the first four-fifths of each training span and validating on the rest. The averaged detector's best setting improved validation range-F1 by 0.010, far below the 0.05 margin, so it keeps its default.

    IsolationForest did clear the margin with a tighter budget, and its result shows what tuning buys. On rolling features its pages fell from 66 to 33, while range recall fell from 0.604 to 0.500. The averaged detector reached a similar page count at the default with no loss of recall. The validation evidence behind every tuning decision is thin: six labelled windows across five series.

    ### What did not help

    - **Residual features.** Rolling-median residuals lifted synthetic IsolationForest to near-perfect ranking. On NAB the same features left it with more pages and lower recall than rolling features alone, because real anomalies are not separable by construction.
    - **Context calibration.** Scoring each reading against training readings from the same hour of the week was meant to absorb daily rhythm. It raised 2,546 raw alerts, more than the uncalibrated detector, and lost on both precision and range-F1.
    - **Fusing IsolationForest with LOF.** The best fusion improved precision and range-F1 but touched only 14 of 17 windows, below the 16 my adoption rule required. I count that as a failed gate, not a near miss.
    - **Adaptive thresholds.** A drift trigger calibrated on synthetic data never fired on synthetic chunks, then fired on 31 of 120 real NAB chunks. It needs real-data calibration before it can run.

    The charts beside this section show the synthetic flags, which setting mattered when tuning the one-class SVM, and the validation surfaces with the default ringed.
  figures: [telemetry_flags, hpo_importance, nab_tune_surface]
- id: evaluation
  text_md: |
    Recall is nearly free on this benchmark, and that could have fooled me first. Because NAB windows are wide, the 16 random detectors, alerting on the same 2% of readings, catch 0.885 of evaluable windows on average. A detector that reports high recall alone has shown almost nothing, so every claim here pairs recall with precision against the same random band.

    Against that band the ranking is clearly real. Allowed to alert on the top 2% of each scored span, IsolationForest reaches range precision 0.527, against 0.082 for random alerts.

    Swept over every budget, its range-PR area is 0.804, against 0.228 for the random band. These are ranking checks. In the sweep, each series alerts on exactly its top readings, so the numbers say how well the detector orders readings, not how the fixed threshold behaves on new data.

    Readings and incidents answer different questions. Pointwise metrics grade the order of individual readings, while range metrics grade whole incidents and charge for stray alerts. I report both and decide on the range metrics, because a pager sees incidents.

    Would a simple baseline do as well? A causal seasonal-naive detector, which flags readings far from the value at the same time yesterday, is the cheapest credible alternative. On VUS-PR, a threshold-free ranking measure, the averaged detector beats it by 0.212 (95% interval 0.162 to 0.257). Against single IsolationForest the same measure is a tie, which the results return to.

    Synthetic results could pass for evidence. Tuned one-class SVM won the synthetic selection on validation and then reached test average precision 0.136 against a 1.89% prevalence floor. That is a pipeline check, so no synthetic number enters the NAB conclusions.

    An outside scorer could disagree with mine. I also ran NAB's own scorer, vendored at a pinned commit, on the same nine scored spans. It picks each profile's threshold on the test data, so it is a cross-check, not a test-blind result.

    | Way the score could mislead | Control | What it found |
    |---|---|---|
    | Wide windows make recall cheap | 16 seeded random detectors at the same alert rate | Random recall 0.885 at the 2% budget; detector precision 0.527 against 0.082 |
    | Readings mistaken for incidents | Separate pointwise and range metric families | Pointwise PR-AUC 0.527 but range-F1 0.157 on the same raw stream |
    | A simple baseline would do | Causal 24 h seasonal-naive residual detector | VUS-PR 0.575 against 0.363; paired Δ +0.212 [+0.162, +0.257] |
    | Test labels shape the choice | Past-only splits; operating point tuned on the training side | Operating point is test-blind; the averaged detector was chosen on test spans |
    | Synthetic optimism | Synthetic data kept to pipeline checks | Residual features reach 0.9999 ROC-AUC on synthetic data and do not transfer |
    | Drift | Adaptive threshold trial | Fires on 31 of 120 NAB chunks, so it stays off |
    | Scorer choice | Official NAB scorer, three profiles | 51.45 on the standard profile; thresholds chosen on test spans |

    The charts beside this section show the synthetic precision-recall curves, the NAB range-PR sweep against the random band, and fixed against adaptive thresholds on the synthetic stream.
  figures: [pr_curves, range_pr, adaptive_stream]
- id: results
  text_md: |
    Paging rules did most of the work, and averaging the detectors did the rest.

    On all twelve NAB series, scored once after the operating point was frozen, the averaged detector on rolling features sends **35** pages and catches 13 of the 17 labelled incidents, a range recall of 0.604. Single IsolationForest on the same features and rules sends 66 pages and catches as many, though not the same ones. Range-F1 rises from 0.388 to 0.533, with a paired bootstrap interval of 0.009 to 0.291 on the gain. As a ranking, the headline IsolationForest reaches range precision **0.527** at the 2% budget (95% interval 0.230 to 0.811 across nine series), well above the random band.

    That comparison has a weakness I cannot remove after the fact. I chose the averaged detector from the test-span sweep, so only its operating point is test-blind. Validation agrees at the default point, but tuned IsolationForest scores higher there, and over the nine series with incidents the gain's lower bound is 0.002, barely above zero.

    **Where it works, it is quiet.** On the AWS request-latency series from the training section, the averaged detector's two pages are its only pages, each inside a failure. On the occupancy sensor and both speed sensors it sends one page apiece, and each lands in an incident, though two of those sensors had a second incident that went unpaged.

    **The visible miss.** The NYC taxi panel is the one displayed series with a missed incident. IsolationForest touches three of its four windows while raising 179 alerts. The window it misses opens in Thanksgiving week inside the training span, so less than a day of it is left to score.

    **The paging rules cost incidents too.** Three incidents that the averaged detector's raw alerts touched get no page at all: one on a CPU metric and one each on two traffic sensors. In each case the series had paged within the previous day, so the cap held back the alert that would have caught the incident.

    **About half the pages are still false.** Pooled across every series, 19 of the averaged detector's 35 pages fall outside labelled windows, against 47 of 66 for IsolationForest.

    Nine of those land on the three quiet series, which have no labelled incident in their scored span. The benchmark counts them as false, and the labels cannot tell me whether some are real but unlabelled events. Either way, a person still has to read every page. The averaged detector reduces false pages; it does not catch more incidents.

    **Ranking is a tie; paging is not.** On VUS-PR the averaged detector leads IsolationForest by only 0.016, and the interval spans zero. Its established edge is the budgeted page stream, not ranking quality.

    **The official score is a cross-check.** NAB's own scorer gives the headline IsolationForest **51.45** on its standard profile, on a scale where a null detector scores 0 and a perfect one 100.

    The profile that punishes false positives harder scores a little lower, and the one that punishes misses harder scores well above it. The scorer chooses each profile's threshold on the scored spans and covers only the nine series' scored spans, so the score is not a place on the NAB scoreboard.

    The table sets the averaged detector beside single IsolationForest and the seasonal-naive baseline, on identical series and paging rules.

    | Budgeted stream (12 NAB series) | Averaged detector, rolling | IsolationForest, rolling | Seasonal-naive residual (24 h lag) |
    |---|---:|---:|---:|
    | Pages | **35** | 66 | 66 |
    | Pages outside labelled windows | 19 | 47 | — |
    | Windows touched | 13/17 | 13/17 | 11/17 |
    | Range recall (12 series) | 0.604 | 0.604 | — |
    | Range precision (12 series, macro) | 0.553 | 0.347 | — |
    | Range-F1 (12 / 9 series) | **0.533** / 0.711 | 0.388 / 0.517 | 0.312 / 0.416 |
    | VUS-PR (9 scored series) | 0.575 | 0.559 | 0.363 |
    | Paired change against IsolationForest, 95% CI | pages −31 [−72, −5]; range-F1 +0.146 [+0.009, +0.291] (12), +0.194 [+0.002, +0.377] (9); VUS-PR +0.016 [−0.031, +0.054] | — | — |
    | Paired change against seasonal-naive, 95% CI | pages −31 [−63, −8]; range-F1 +0.221 [+0.067, +0.381] (12), +0.295 [+0.102, +0.468] (9) | — | — |

    The charts beside this section show raw alerts against labelled incidents on six series, range-F1 by benchmark family across alert budgets for IsolationForest, and pages inside and outside windows for both detectors.

    **In plain terms:** Page through the averaged detector with burst merging and a daily cap, and it catches as many incidents as a single detector with about half the interruptions. Roughly half of what remains still needs a person to dismiss it.
  figures: [nab_timelines, nab_alert_budget, nab_page_shares]
  metrics_keys: [random, isolation_forest, lof, ocsvm, isolation_forest_tuned, lof_tuned, ocsvm_tuned]
- id: conclusions
  text_md: |
    ## What I would reuse

    The number that changed this project was not a score. It was 508 alerts on 2,163 readings from one temperature sensor, under a threshold meant to fire on 2% of them.

    **If you set an alert budget as a score quantile, enforce it again as a hard cap on pages,** because a quantile fitted on the past does not bound the alert rate on new data. Here merging bursts and the cap together cut load by 20 to 33 times without refitting anything.

    **Average ranks, not raw scores, when you combine detectors.** Their scores live on unrelated scales, and ranks give each model an equal vote. In this study that halved the pages at the same recall.

    **Put a random detector beside every recall number.** On a benchmark with wide windows, a random alert stream catches most incidents, so recall without a precision floor proves nothing.

    **Name the gate a candidate failed.** The IsolationForest and LOF fusion looked better on precision and range-F1 and still failed, because it dropped incidents my coverage rule protected. Writing the failed gate down kept me from adopting it on the strength of its better numbers.

    **Keep synthetic data in its lane.** Residual features made synthetic anomalies trivially separable and did nothing for NAB. Use a synthetic stream to test plumbing, never to choose features.

    The checklist I would run on a new telemetry series follows the same path, and anything multivariate or unlabelled leaves it before a claim is made, because nothing here tested those cases.

    ```diagram auto-03-anomaly-detection-3
    ```

    ## Limits

    - **Detector chosen on test spans.** The rank-average ensemble was chosen from the test-span sweep; only the frozen (`2%`, `24 h`) operating point is test-blind. Validation favours it at the default point (`range-F1 0.288` against IsolationForest `0.237`), but tuned IsolationForest reaches `0.318` on validation, and the nine-series paired `Δrange-F1` lower bound is `+0.002`.
    - **Ranking is a tie.** On VUS-PR the ensemble's `+0.016 [−0.031, +0.054]` edge over single IsolationForest spans zero; its established edge is budgeted paging load.
    - **Precision is the limiting factor.** Range precision is `0.107` at the fixed budget on the raw stream, `0.306` budgeted for headline `IsolationForest`, and `0.553` for the rank ensemble on the rolling cell. The rank ensemble fires `19` of `35` pages outside labelled windows, `9` of them on the three series with no scored incident. Range precision at the `2%` budget is `0.527 [0.230, 0.811]` over nine series, wide and from a threshold sweep. This supports alert-budget design, not unattended paging or adaptive-threshold rollout, until real-data precision and drift calibration improve.
    - **Paging rules cost recall.** The `24 h` cap is an operating assumption. It reduces range recall by `0.13`–`0.25` across sweep cells, and operating-point tuning sees only six validation windows across five series.
    - **No external comparison.** No comparison with current published detectors exists. The results cover the in-project detector families, refinements and a causal seasonal-naive baseline, not external deep or foundation TSAD benchmarks on the full NAB corpus. The official score chooses thresholds on the scored test spans, covers nine series and `30%` test spans, and cannot provide a NAB-scoreboard placement; Wu and Keogh also document NAB label-quality problems ([arXiv:2009.13807](https://arxiv.org/abs/2009.13807)).
    - **Synthetic evidence does not transfer.** Synthetic anomalies are easy to separate. The residual fix's large synthetic gain does not transfer to `NAB`, and the synthetic stream cannot show real precision.
    - **NSL-KDD is a probe.** Its `56.9%` prevalence, labelled split, unseen attack categories, and network-flow semantics differ from the `NAB` setting, so it is not transfer evidence.
    - **Drift is untested on real data.** The synthetic-calibrated adaptive trigger fires on `31` of `120` real `NAB` chunks. No result supports multivariate detectors or drifted telemetry.
    - **One refinement configuration.** The refinement ablation deliberately tests one fusion pair, one context granularity, and one budget. A production study could revisit coarser contexts or train-side selection under the same adoption gate. That remains unproven here.

    The full evaluation report, with every chart and table, is on the [project page](https://amm-ds.github.io/portfolio/projects/03-anomaly-detection/).

    ## Exact numbers

    `NAB` headline (fixed `2%` budget, `IsolationForest` with rolling+residual features,
    scored once per series):

    | NAB group | pointwise PR-AUC | range-F1 | windows touched (alerts emitted) |
    |---|---|---|---|
    | realTraffic | 0.728 | 0.310 | 5/5 (188) |
    | realKnownCause | 0.438 | 0.074 | 8/9 (1,289) |
    | realAWSCloudwatch | 0.404 | 0.088 | 3/3 (132) |
    | **overall** | **0.527** | **0.157** | **16/17 (1,609)** |

    Of the `1,609` raw alerts, `1,545` fall on the nine scored series. Range-F1 is `0.157` over all `12` series and `0.210` over the nine. The overall pointwise `PR-AUC` is `0.5271` (`nab_metrics.json → overall.pr_auc`), a macro mean over the nine scored series; its random-ranking floor is `≈0.23`, the mean `point_prevalence` of those nine series (`0.231`).

    Range-PR sweep + no-skill controls (threshold sweep over score quantiles,
    window matching throughout; artifact `reports/nab_metrics.json → no_skill`).
    The range-PR result uses one deterministic `IsolationForest` fit per series; the no-skill band is `16`
    seeded random baselines (per [Lyu 2026](https://arxiv.org/abs/2607.11969), preprint: report the number of runs;
    single unreplicated source):

    | measure | IsolationForest (1 run/series) | no-skill band (16 seeds) |
    |---|---|---|
    | range-PR area | **0.804** | 0.228 [0.081, 0.401] |
    | precision at 0.5% of stream | 0.680 | — |
    | precision at 1% of stream | 0.632 | — |
    | precision at 2% of stream (recall 0.944) | 0.527 | 0.082 [0.063, 0.105] |
    | precision at 5% of stream | 0.234 | — |
    | no-skill recall at 2% | — | 0.885 [0.806, 0.962] |

    Averaged per series, range precision at the `2%` budget (point-adjusted, `k = 2`) is `0.5274`, `95%` `CI` `[0.230, 0.811]` over `9` series (`2,000` resamples, seed `42`; `nab_metrics.json → pa_k_2_precision_interval`). This is a different metric from the pointwise `PR-AUC` above, which is `0.5271`; both round to `0.527` by coincidence. The interval sits above the no-skill band `[0.063, 0.105]` but is wide.

    Sweep cells, raw → budgeted stream (alerts | range recall | `range-F1`):

    | sweep cell | alerts | range recall | range-F1 |
    |---|---|---|---|
    | isolation_forest + rolling | 1,864 → 66 | 0.729 → 0.604 | 0.154 → 0.388 |
    | isolation_forest + rolling_residual | 1,609 → 80 | 0.729 → 0.562 | 0.157 → 0.315 |
    | ensemble + rolling | 1,157 → 35 | 0.729 → 0.604 | 0.485 → 0.533 |
    | ensemble + rolling_residual | 1,003 → 45 | 0.729 → 0.562 | 0.316 → 0.365 |
    | lof + rolling_residual | 3,586 → 122 | 0.750 → 0.542 | 0.088 → 0.200 |

    For `isolation_forest + rolling_residual`, deduplication alone gives `258` alerts touching `16/17` windows; the `24 h` cap then gives `80` pages touching `12/17` (`nab_refinement.json → candidates.isolation_forest.overall.streams`). Across all eight sweep cells, budgeting cuts load `20–33×`, raises `range-F1` in every cell, and reduces range recall by `0.13`–`0.25`.

    Pooled budgeted page shares on the rolling cell (`reports/nab_page_analysis.json → budgeted_page_shares`): `IsolationForest` puts `47` of `66` pages outside labelled windows, the ensemble `19` of `35`. Both keep recall at `0.604`. The macro `1 − range precision` values are `44.7%` (ensemble, range precision `0.553`) and `65.3%` (`IsolationForest`, `0.347`); they are not page shares.

    The official `NAB` score, computed with the vendored scorer at a pinned upstream commit on the same nine scored spans, is `51.45` on the standard profile (null `0`, perfect `100`), `49.81` on `reward_low_FP_rate`, and `62.46` on `reward_low_FN_rate` (`reports/nab_official_score.json`). Unlike the frozen sweep operating point, the official scorer chooses each profile's threshold on the scored test spans. The `51.45` score is not comparable to the NAB scoreboard because it covers nine series and 30% test spans.

    ## Measured alternatives

    The rank-average `ensemble` was **chosen from the test-span sweep**, where it beats every single-family point at the frozen default: `35` pages at `range-F1 0.533` and recall `0.604`. Validation also favors it at the default point (`range-F1 0.288` versus IsolationForest `0.237`, LOF `0.196`, and OCSVM `0.150`), although tuned IsolationForest reaches `0.318` on validation. Across `6` validation windows on `5` series, the ensemble's best operating-point gain of `+0.010` stays below the `+0.05` adoption margin, so the default remains.

    Paired series bootstrap, ensemble minus `IsolationForest` on the rolling budgeted cell (`12` series, `2,000` resamples, seed `42`, `reports/nab_ensemble_bootstrap.json`): `Δpages −31` [`−72`, `−5`], `Δrange-F1 +0.146` [`+0.009`, `+0.291`]; both hold recall at `0.604`. Over the nine scored series, `Δrange-F1` is `+0.194` [`+0.002`, `+0.377`], whose lower bound nearly touches zero. Pointwise `PR-AUC` is `0.566–0.577` for the ensemble and `0.515–0.574` for single models, a negligible edge.

    Budgeted stream, default → tuned: `isolation_forest + rolling` moves `66` → `33` pages, `range-F1` `0.388` → `0.433`, and recall `0.604` → `0.500`; `isolation_forest + rolling_residual` moves `80` → `46` pages, `range-F1` `0.315` → `0.382`, and recall `0.562` → `0.479`. Tuned `IsolationForest` adopts `(0.5%, 24 h)` with validation gain `+0.081`. Tuned `ocsvm` adopts `(0.5%, 72 h)` with validation gain `+0.056` over the `+0.05` margin and cuts rolling/rolling+residual pages from `87/91` to `35/35`, with recall losses of `0.229/0.125`; test `range-F1` changes by `−0.043/+0.033`. The `ensemble` and `lof` cells keep their defaults.

    Detector-layer ablation, identical windows (raw stream at the `2%` budget;
    pages = deduped + `24 h` cap; artifact `reports/nab_refinement.json`).
    Here `precision@budget` is the refinement artifact's macro mean over series at the fixed alert allowance. It differs from the `0.527` `range_pr` value, which comes from the threshold sweep in `nab_metrics.json`; these are distinct artifacts and aggregations:

    | candidate | alerts (raw → pages) | precision@budget | range-F1 | windows touched | PR-AUC |
    |---|---|---|---|---|---|
    | isolation_forest (baseline) | 1,609 → 80 | 0.512 | 0.157 | 16/17 | 0.527 |
    | if_calibrated | 2,546 → 103 | 0.490 | 0.148 | 16/17 | 0.522 |
    | fusion_if_lof | 786 → 41 | 0.650 | 0.403 | 14/17 | 0.587 |
    | fusion_if_lof_norm | 887 → 52 | 0.637 | 0.391 | 15/17 | 0.573 |

    The ablation shows that `if_calibrated`, `fusion_if_lof`, and `fusion_if_lof_norm` all fail at least one adoption condition: calibration fails precision and `range-F1`; both fusions pass precision but fail the `16/17` coverage requirement, at `14/17` and `15/17`. The original detector remains the baseline.

    `VUS-PR` (Paparrizos et al. 2022 definition, reimplemented; `max_buffer=100`, `step=2`, `250` thresholds; artifact `reports/nab_vus_pr.json`) on the nine scored `NAB` series, paired with a causal `24 h` seasonal-naive residual baseline and `16`-seed random no-skill band (`0.285 [0.274, 0.297]`):

    | detector | VUS-PR (9 scored) | budgeted pages (12) | budgeted range-F1 (12 / 9) |
    |---|---|---|---|
    | **ensemble + rolling** | **0.575** | **35** | **0.533 / 0.711** |
    | isolation_forest + rolling | 0.559 | 66 | 0.388 / 0.517 |
    | isolation_forest + rolling_residual | 0.527 | 80 | 0.315 / 0.420 |
    | seasonal_naive_residual (24 h lag) | 0.363 | 66 | 0.312 / 0.416 |

    Paired `2,000`-resample series bootstraps (`seed=42`): on `VUS-PR`, `ensemble + rolling` beats `seasonal_naive_residual` by `+0.212 [+0.162, +0.257]` (`isolation_forest + rolling_residual` beats it by `+0.164 [+0.104, +0.222]`), while `ensemble + rolling` minus `isolation_forest + rolling` is `+0.016 [−0.031, +0.054]` and spans zero. On the budgeted stream versus `seasonal_naive_residual`, the ensemble cuts pages by `−31 [−63, −8]` and lifts `range-F1` by `+0.221 [+0.067, +0.381]` across `12` series (`+0.295 [+0.102, +0.468]` across `9`).

    Adaptive thresholds (`reports/detect.json`): tuned `IsolationForest` fires no drift trigger on the five synthetic chunks; fixed precision/recall are `0.150/0.159` versus `0.150/0.150` adaptive. Separately, synthetic-calibrated triggers fire on `31` of `120` real `NAB` chunks. This supports rejecting adaptive thresholds for now, not claiming drift readiness.

    Synthetic window (`5,983` test rows, `1.89%` prevalence): untuned `IsolationForest`
    `0.9158` `ROC-AUC` / `0.1239` `PR-AUC`; tuned `IsolationForest` `0.9171` `ROC-AUC`; tuned
    `OCSVM` `0.1355` `PR-AUC`; random `0.5091` / `0.0194`; rolling-median residual features
    lift `IsolationForest` to `0.9999` / `0.9960` without `NAB` transfer. `NSL-KDD` probe:
    `0.8877` / `0.8979` at `56.9%` test prevalence. In `threshold_sweep`, the marked
    `2%` point adds the tuned `OCSVM` point-level view: 17 of 120 flags hit injected anomalies,
    `14.2%` precision, not 17 distinct anomalies. Synthetic selection (validation, `2,791` rows, `2.15%` prevalence): tuned `OCSVM` `PR-AUC` `0.1514` versus tuned `IsolationForest` `0.1330`; test `PR-AUC` `0.1355` versus tuned `IsolationForest` `0.1208` and random `0.0194`. The separate `OCSVM` HPO objective is `0.126`; it is not the selection metric. Synthetic anomalies' mean 20-nearest-neighbour distance is `≈20.5` against `≈9.5` for normal rows (`reports/residual_probe.json`).

    ## Protocol

    - **Data:** `NAB` labels come from `combined_windows.json`. The synthetic
      stream has three channels, `cpu`, `mem`, and `latency_ms`. The ensemble
      averages per-series ranks normalized to `[0, 1]` across `IsolationForest`,
      `LOF`, and `OCSVM`.
    - **Splits:** Train on the first `70%` of each series and score the later
      span once. The hyperparameter and champion-selection slice is the last
      `20%` of training. Select the synthetic champion by validation `PR-AUC` and
      freeze it before test scoring. Exactly `30` seeded Tree-structured Parzen
      Estimator (TPE) trials guide the past-only search by learning from
      earlier trials. The `NAB` detectors use config defaults (no hyperparameter tuning).
    - **Threshold:** Fix the train-anchored top-2% quantile of each series'
      scores before scoring. This is the assumed contamination budget, with
      no label tuning. It bounds the training alert rate, not the test rate.
    - **Event rule:** A labelled window counts as detected when at least one
      alert lands inside it. Range precision is detected windows ÷ (detected
      windows + alerts outside windows), computed per series before
      macro-averaging; it is not alerts inside windows divided by all alerts.
      Range recall is the mean over all `12` series, with the three train-only
      series counting as zero. The raw detected fraction is reported separately
      as windows touched.
    - **Streams:** Raw pages every above-threshold reading. Deduped pages each
      contiguous run once at its maximum-score reading. Budgeted adds at most
      one page per series per 24 h.
    - **Tune stage:** Use an inner `80/20` split of each series' training
      window. The budget grid is 0.5–`8%` and the cooldown grid is 6–72 h. The
      objective is mean budgeted `range-F1` over all 12 series × both feature
      sets, or 24 runs per point. Adoption needs `+0.05` over the documented
      (`2%`, `24 h`) default, six validation windows across five series, and
      exactly one test evaluation per family, across four families.
    - **Refinement stage (`nab-refine`):** Score candidates on identical
      windows against the baseline stored in the artifact. Adoption requires
      precision at the budget and `range-F1` to improve while windows touched
      holds at 16/17. Calibration references are non-anomalous training
      scores for each hour-of-week context. Thin contexts fall back to the
      series-global set, then to the original raw cutoff.
    - **Quoted examples and their sources:**
      - Ambient-temperature alert rate: `realKnownCause/ambient_temperature_system_failure`, `n_test` `2,163`, `alerts_fired` `508` (`reports/nab_metrics.json → series`).
      - Request-latency success: `realKnownCause/ec2_request_latency_system_failure`, rolling cell budgeted stream: ensemble `2` pages, `2/2` windows, range precision `1.0`; `isolation_forest` `4` pages, `1/2` windows (`reports/nab_sweep.json → series`).
      - Single-page sensors: `realTraffic/occupancy_t4013`, `realTraffic/speed_7578`, `realTraffic/speed_6005`, ensemble rolling budgeted stream, `1` page each, windows `1/2`, `1/2`, `1/1` (`reports/nab_sweep.json → series`).
      - Quiet-series pages: `realAWSCloudwatch/ec2_cpu_utilization_53ea38` (`4`), `realAWSCloudwatch/ec2_disk_write_bytes_1ef3de` (`4`) and `realTraffic/TravelTime_387` (`1`), ensemble rolling budgeted pages on series with no scored window (`reports/nab_sweep.json → series`).
      - `nyc_taxi` miss: `realKnownCause/nyc_taxi`, `3/4` windows, `179` raw alerts, range recall `0.750`, pointwise `PR-AUC` `0.462` (`reports/nab_metrics.json → series`); the missed window `2014-11-25 12:00` to `2014-11-29 19:00` is clipped to start at the first scored timestamp `2014-11-28 20:30` (`reports/nab_official_score.json → corpus.window_clips`) and holds no alert in `reports/figures/nab_timelines.json`.
      - Machine-temperature windows: `realKnownCause/machine_temperature_system_failure`, two scored windows of about `47` hours each (`reports/nab_metrics.json → series.windows`).
      - Window prevalence range: `point_prevalence` `0.167` to `0.341` over the nine evaluable series (`reports/nab_metrics.json → series`).

    **In plain terms:** Merge alert bursts, cap each series at one page a day, and average detector rankings before anything reaches on-call. That catches as many incidents with far fewer pages, but a person still has to read each one.
  figures: [threshold_sweep]
roadmap:
- status: shipped
  title: Lock the event-aware evaluation contract
  detail: Past-only splits, frozen 2% alert budget, 16 seeded random floors.
- status: shipped
  title: Halve paged load with rank averaging
  detail: Rolling cell 66 to 35 pages at recall 0.604; range-F1 0.388 to 0.533.
- status: shipped
  title: Publish the detector-challenge negative result
  detail: Fusion fails coverage at 14/17 or 15/17; calibration fails precision.
- status: shipped
  title: Publish the exact alert ledger
  detail: Sweep, tuning, and refinement artifacts preserve every reported cell.
- status: shipped
  title: Evaluate TSB-AD VUS-PR and univariate baseline
  detail: Ensemble VUS-PR 0.575 beats seasonal-naive 0.363 (+0.212); ties IF (+0.016).
key_concepts:
- '**Alert-budget stream:** Deduplicated alert episodes capped at one page per series per 24 h, turning 1,609 raw IsolationForest rolling+residual alerts into 80 pages.'
- '**Rank-average ensemble:** The mean of each reading''s normalized ranks under IsolationForest, LOF, and OCSVM; it wins the budgeted rolling comparison at the frozen default.'
- '**Event-aware range-F1:** A balance of event precision and recall that counts a labelled window as detected once one alert lands inside it.'
- '**Past-only splits:** Each series trains on its first 70% and scores a later span once, so no test incident leaks into fitting, hyperparameter tuning, operating-point selection, or synthetic champion selection; the NAB ensemble itself is chosen from the test-span sweep.'
- '**Windows touched:** The raw share of labelled windows hit, reported apart from range recall''s mean over all 12 series, including zeros for train-only series.'
- '**Synthetic ladder:** A seeded stream that checks pipeline mechanics; its large residual-feature gains never appeared on NAB.'
- '**Operating point:** The threshold-budget and cooldown pair chosen on training data alone; adoption needs +0.05 on validation and exactly one test evaluation, with transfer checked rather than assumed.'
figure_captions:
  eda_signals_overview: Two days (2,880 minutes) of the seeded synthetic stream. CPU, memory, and latency follow a repeating
    daily cycle; injected anomalies appear as simultaneous CPU+latency spikes.
  telemetry_flags: Synthetic test-window flags at the fixed 2% alert budget, compared with ground-truth anomalous minutes.
    The flags track simultaneous CPU+latency spikes; this is not a NAB result.
  hpo_importance: 'One-Class Support Vector Machine tuning on synthetic train-only validation: gamma, the boundary-width setting,
    carries 99% of importance, moving from the failing `scale` default to 0.0131. The best HPO objective is 0.126, distinct from champion-selection PR-AUC.'
  pr_curves: Pointwise precision-recall curves on the synthetic test window, with the 1.89% prevalence floor. Tuned OCSVM
    was frozen by selection PR-AUC 0.1514 before this test AP 0.136 was measured; these curves do not select the champion
    or measure event-window recall.
  range_pr: NAB event-aware precision-recall across score-quantile thresholds. Range-PR area is 0.804 versus a 16-seed no-skill
    band of 0.228 [0.081, 0.401]. At 2% of the stream, precision is 0.527 and recall over evaluable windows is 0.944; these
    are threshold-sweep values, not the fixed-budget raw headline's range precision or twelve-series range recall.
  threshold_sweep: 'Tuned OCSVM synthetic test-window precision and recall across alert budgets, with the fixed 2% point marked:
    17 of 120 flags hit injected anomalies, 14.2% precision. This is point-level load, not 17 distinct anomalies.'
  adaptive_stream: 'Tuned IsolationForest synthetic test-window outcomes for fixed and adaptive thresholds: 120 alerts, 18 true positives, and 102
    false positives fixed; 113, 17, and 96 adaptive. Precision/recall are 0.150/0.159 fixed and 0.150/0.150 adaptive. The
    right panel shows drift z for all five chunks against the trigger at 1.0; none fires. Separately, the same synthetic-calibrated
    rule fires on 31 of 120 real NAB chunks, so adaptive thresholds remain rejected for the headline operating point.'
  nab_timelines: 'Six representative NAB test windows: amber bands are labelled events and pink crosses are IsolationForest
    alerts. These panels contain 897 alerts; nyc_taxi misses one window while the other five series touch theirs. This matrix
    is the single timeline presentation; the nyc_taxi miss is not repeated in a separate figure.'
  nab_score_distribution: IsolationForest scores across evaluable NAB series, split by in-window versus outside-window minutes.
    Their overlap explains why no tested threshold cleanly separates incidents from normal traffic.
  nab_alert_budget: Event-aware range-F1 by NAB benchmark group across alert budgets. Only IsolationForest is evaluated here;
    the curve exposes the trade-off between event detection and false-alert load, not a cross-detector ranking.
  nab_page_shares: Pooled budgeted pages across all 12 NAB series on the default rolling cell. Stacked bars separate pages inside
    and outside labelled windows for IsolationForest (19 inside, 47 outside; 66 total) and the rank ensemble (16 inside, 19 outside;
    35 total). Both cells retain range recall 0.604. Counts come from reports/nab_page_analysis.json and differ from macro range precision.
  nab_tune_surface: 'Train-side operating-point selection surfaces: validation range-F1 of the budgeted alert stream vs per-series
    cooldown, one line per threshold budget, per detector family (four panels). The ring is the documented (2%, 24 h) default.
    IsolationForest (0.5%, 24 h, +0.081) and OCSVM (0.5%, 72 h, +0.056) clear the 0.05 margin; only IsolationForest
    improves test range-F1 in both feature sets. The ensemble''s flat surface (+0.010 at best) keeps the default.'
````

## C. Full `docs/projects/03-anomaly-detection.md`

Complete replacement. The header lines, all 12 table lines and the image line are byte-identical to `main`.

````markdown
# 03 · Anomaly Detection over Telemetry

**Domain:** anomaly detection / systems monitoring · **Data:** Numenta Anomaly
Benchmark (12 series; seeded synthetic telemetry as the labelled CI fast path;
NSL-KDD transfer probe) · **Status:** working showcase

> On 12 NAB monitoring series, IsolationForest touches 16 of 17 incidents but fires 1,609 alerts. Merging bursts and a daily cap cut that to 80 pages; averaging three detectors' ranks cuts 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)

My first detector found 16 of the 17 incidents in the benchmark, and it sent
1,609 alerts to do it. The fix was not in the model. It sat after the
detector, in the rules that decide when an alert becomes a page: merge each
burst of alerts into one, and let a series page at most once a day. With no
refit, those two rules cut the alerts to 80 pages. Averaging three detectors'
rankings cut a single detector's 66 pages to 35 at the same recall, and 19 of
those 35 pages still land outside labelled incidents.

I tested this on 12
[Numenta Anomaly Benchmark](https://github.com/numenta/NAB) series, with a
seeded synthetic stream for pipeline checks and NSL-KDD only as a
non-transferable contract probe. Nine NAB series have incidents in the scored
span; three have labels only in training and leave the incident aggregates.
Range recall instead averages over all 12 series, counting those three as zero.
Windows touched and range recall therefore have different denominators.

## Key results — NAB headline (9 evaluable series, 17 incident windows)

Paging rules did most of the work, and averaging the detectors did the rest.
On the headline IsolationForest, merging bursts alone took 1,609 raw alerts to
258 and still touched 16 of 17 windows; the 24-hour cap then took them to 80
pages, touching 12. Across all eight detector and feature cells, the two rules
cut load 20–33× and raised range-F1 in every cell, at a cost of 0.13–0.25 in
range recall. The recommended rank-average ensemble sends 35 pages and touches
13 of 17 windows. On an AWS request-latency series it sends two pages, one
inside each labelled failure, and nothing else. About half its pages are still
false: 19 of 35 fall outside labelled windows, and 9 of those land on the three
series with no incident in the scored span.

The chart below shows where raw IsolationForest alerts fall against labelled
incidents on six representative series: amber bands are incidents and pink
crosses are alerts. Crosses inside the bands are detections; crosses outside
are on-call load. The 897 alerts in these panels do not prove production
readiness. The NYC taxi panel is the one displayed miss: three of four windows
touched with 179 alerts. The missed window opens in Thanksgiving week inside
the training span, so less than a day of it is scored.

![Six representative NAB series: 897 alerts, with nyc_taxi missing one labelled event](../assets/projects/03-anomaly-detection/nab_timelines.png){ width="100%" }

| NAB group | pointwise PR-AUC | range-F1 | windows touched (raw alerts) |
|---|---:|---:|---:|
| realAWSCloudwatch | 0.404 | 0.088 | 3/3 (132) |
| realKnownCause | 0.438 | 0.074 | 8/9 (1,289) |
| realTraffic | 0.728 | 0.310 | 5/5 (188) |
| **overall** | **0.527** | **0.157** | **16/17 (1,609)** |

The overall pointwise PR-AUC 0.527 stands against a ≈0.23 test-span prevalence
floor: a random ranking scores the share of readings inside labelled windows,
which averages 0.231 across the nine evaluable series. Range-F1 is 0.157 over
all 12 series and 0.210 over the nine, and 1,545 of the 1,609 raw alerts fall
on the nine scored series.

Pointwise PR-AUC and range precision at the 2% budget are different metrics
that both round to 0.527 (0.5271 and 0.5274). The range-PR sweep gives area
0.804 against a 16-seed no-skill band of 0.228 [0.081, 0.401]. At a 2% stream
budget it reports range precision 0.527 [0.230, 0.811] (series bootstrap,
2,000 resamples, seed 42) and recall 0.944 over evaluable windows, against
no-skill precision 0.082 [0.063, 0.105] and no-skill recall 0.885. These
threshold-sweep values are not the raw headline's range precision 0.107 or
twelve-series range recall 0.729.

The official NAB score (vendored scorer, pinned upstream commit) is **51.45 on
the standard profile** (null 0, perfect 100), 49.81 on `reward_low_FP_rate`,
and 62.46 on `reward_low_FN_rate`, scored on the same nine post-training spans
(`reports/nab_official_score.json`). Unlike the frozen sweep operating point,
the official scorer chooses each profile's threshold on the scored test spans.
This 51.45 is not comparable to the NAB scoreboard because it covers nine
series and 30% test spans; Wu and Keogh also document NAB label-quality
problems ([arXiv:2009.13807](https://arxiv.org/abs/2009.13807)). No comparison
with current published detectors exists: the results cover only the in-project
detector families and refinements, not an external detector on a shared
full-benchmark protocol.

## Alert budgeting and the recommended detector

Deduplication emits one page per contiguous burst; the budgeted stream adds at
most one page per series per 24 hours. Compare raw and budgeted values within
each row, not across different feature sets:

| detector and feature cell | raw → budgeted pages | range recall | range-F1 |
|---|---:|---:|---:|
| IsolationForest + rolling | 1,864 → 66 | 0.729 → 0.604 | 0.154 → 0.388 |
| IsolationForest + rolling+residual | 1,609 → 80 | 0.729 → 0.562 | 0.157 → 0.315 |
| **rank-average ensemble + rolling** | **1,157 → 35** | **0.729 → 0.604** | **0.485 → 0.533** |
| rank-average ensemble + rolling+residual | 1,003 → 45 | 0.729 → 0.562 | 0.316 → 0.365 |

I average each detector's normalized ranks rather than its raw scores, because
IsolationForest, LOF and One-Class SVM score on unrelated scales and a raw
average follows whichever has the widest range. The recommended detector is
the ensemble on rolling features at the frozen (2%, 24 h) default, **chosen
from the test-span sweep**. Against IsolationForest on that same budgeted
rolling stream, it cuts 66 pages to 35 (paired series bootstrap Δ −31, 95% CI
[−72, −5]), raises range-F1 0.388 → 0.533 (Δ +0.146 [+0.009, +0.291] over 12
series; +0.194 [+0.002, +0.377] over the nine scored series) and range
precision 0.347 → 0.553, and holds range recall at 0.604. These are
macro-averaged range metrics, not page shares. Pooled counts put 47 of 66
IsolationForest pages and 19 of 35 ensemble pages outside labelled windows
(`reports/nab_page_analysis.json → budgeted_page_shares`). The 1,609 → 80
headline is a different feature cell and compares raw with budgeted load; it is
not a 1,609 → 35 ensemble claim.

On threshold-free VUS-PR, the ensemble (0.575) and single IsolationForest
(0.559) are a tie: the paired difference is +0.016 [−0.031, +0.054]. The
ensemble's established edge is budgeted paging load. Against a causal 24 h
seasonal-naive residual baseline (0.363), it leads by +0.212 [+0.162, +0.257].

Validation also favors the ensemble at the default point: range-F1 0.288 versus
IsolationForest 0.237, LOF 0.196, and OCSVM 0.150. Tuned IsolationForest scores
higher on validation (0.318). Train-side tuning adopts (0.5%, 24 h) for
IsolationForest, reducing its rolling and rolling+residual cells to 33 and 46
pages, and (0.5%, 72 h) for OCSVM with validation gain +0.056, above the +0.05
margin. Only IsolationForest improves test range-F1 in both feature sets. The
ensemble's best validation gain is only +0.010, so it keeps its default.
Tuning buys quiet with incidents: IsolationForest's rolling recall falls from
0.604 to 0.500 at 33 pages.

## Development history

These are the non-headline datasets and the refinements I tried and rejected.
Their numbers use different data, denominators or operating points from the
NAB headline, so do not combine them with the results above.

- The synthetic test window has 5,983 rows at 1.89% prevalence. Validation
  PR-AUC selects tuned OCSVM before test scoring; its test AP is 0.136. Large
  residual-feature gains (0.9999 ROC-AUC / 0.9960 PR-AUC) do not transfer to NAB.
- On the synthetic stream the adaptive threshold shows no drift trigger on
  five chunks, while the same synthetic-calibrated rule fires on 31 of 120 real
  NAB chunks. Adaptive thresholds remain rejected, not drift-ready.
- NSL-KDD has 56.9% prevalence and different network-flow semantics. Its probe
  scores cannot establish transfer to rare telemetry.
- Context calibration and two IsolationForest+LOF fusion variants fail the joint
  precision, range-F1, and 16/17 coverage gate. The best fusion reaches
  range-F1 0.403 but touches only 14/17 windows.

## Pipeline

`prepare → validate → features → train → tune → evaluate → detect →
residuals → nsl → nab`, each a Typer command (`uv run python -m
anomaly_detection.cli all` runs everything) and a DVC stage
(`dvc repro projects/03-anomaly-detection`).

## Limits

- The rank-average ensemble was chosen from the test-span sweep; only the
  frozen (2%, 24 h) operating point is test-blind. Tuned IsolationForest scores
  higher on validation (0.318), and the paired 9-series budgeted range-F1
  bootstrap lower bound (`+0.002`) sits close to zero.
- Only 9 of 12 NAB series have labeled incident windows (17 windows total). On
  VUS-PR (Paparrizos et al. 2022 definition, reimplemented;
  `reports/nab_vus_pr.json`) the ensemble (`0.575`) beats the causal 24 h
  seasonal-naive residual baseline (`0.363`, paired `Δ +0.212 [+0.162, +0.257]`)
  and the 16-seed random band (`0.285 [0.274, 0.297]`), while its
  `+0.016 [−0.031, +0.054]` VUS-PR edge over single IsolationForest (`0.559`)
  spans zero. External deep or foundation TSAD benchmarks on the full NAB corpus
  were not run, and the official score cannot provide a NAB-scoreboard placement.
- Range precision limits the claim: 0.107 on the raw stream, 0.306 budgeted for
  headline IsolationForest, and 0.553 for the ensemble, which still puts 19 of
  35 pages outside labelled windows. The 2%-budget range precision
  0.527 [0.230, 0.811] is wide. This supports alert-budget design, not
  unattended paging.
- The 24-hour cap is an operating assumption that costs 0.13–0.25 range recall,
  and operating-point tuning sees only six validation windows across five
  series.
- Synthetic anomalies are easy to separate and their residual-feature gain does
  not transfer to NAB. NSL-KDD is a probe, not transfer evidence. The adaptive
  drift trigger fires on 31 of 120 NAB chunks, so no result supports drifted
  telemetry or multivariate detectors.
- Operating-point sweep metrics are diagnostic on the test spans; train-side tuning (`reports/nab_tune.json`) is reported separately.

## Artifacts

- NAB metrics: `reports/nab_metrics.json` (PR-AUC 0.527 against a ≈0.23 test-span prevalence floor) · NAB sweep + alert budgets: `reports/nab_sweep.json` · paired ensemble-vs-IF series bootstrap: `reports/nab_ensemble_bootstrap.json` (Δpages −31 [−72, −5], Δrange-F1 +0.146 [+0.009, +0.291] over 12 series; +0.194 [+0.002, +0.377] over nine scored series, with the lower bound nearly touching zero) · VUS-PR (Paparrizos et al. 2022 definition, reimplemented) + seasonal-naive residual baseline: `reports/nab_vus_pr.json` (ensemble 0.575 vs IF rolling 0.559, IF residual 0.527, seasonal-naive 0.363, 16-seed random 0.285 [0.274, 0.297]) · page shares: `reports/nab_page_analysis.json` · refinement ablations: `reports/nab_refinement.json` · train-side operating-point tuning: `reports/nab_tune.json` · official NAB score (vendored scorer): `reports/nab_official_score.json` · synthetic ladder: `reports/metrics.json` (7 runs)
- Probes: `reports/detect.json` (adaptive stream), `reports/residual_probe.json`,
  `reports/nsl_probe.json`
- Evaluation report: `reports/report.html`
- Figures: committed Plotly JSON specs live in `reports/figures/` in the [case study on GitHub](https://github.com/amm-ds/portfolio/tree/main/projects/03-anomaly-detection)
- DQ report: `reports/dq_report.html` — 8/8 gates passing
````

## D. `short_version` (README & index sync)

New `short_version` (274 characters; cap 280):

> On 12 NAB monitoring series, IsolationForest touches 16 of 17 incidents but fires 1,609 alerts. Merging bursts and a daily cap cut that to 80 pages; averaging three detectors' ranks cuts 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).

Following plan §4, it keeps the pages story, drops "(9 with scored incidents)", and keeps the NAB score with its null and perfect anchors. "Detector averaging halves 66 pages to 35" became "averaging three detectors' ranks cuts 66 pages to 35", which names the mechanism. "Burst-merging and daily caps" became "Merging bursts and a daily cap".

Containment edits (replace this text only, nothing else on the line):

1. **Root `README.md`, line 52 (projects row 03).** Replace
   `Across 12 NAB series (9 with scored incidents), IsolationForest touches 16 of 17 incidents and fires 1,609 alerts. Burst-merging and daily caps cut that to 80 pages. Detector averaging halves 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).`
   with the new `short_version`. Keep the `<br>Stack: event-based metrics (PR-AUC, range-F1), detector HPO, threshold sweeps |` tail.
2. **`docs/projects/index.md`, line 15.** Make the same replacement. Keep the `<br>Pinned: …` tail and `| Working showcase |`.
3. **Docs page blockquote.** Already updated in §C.
4. Run `uv run python scripts/gen_story_short.py`, then `--check`.

`projects/03-anomaly-detection/README.md` is unchanged. It carries every protected string and is not a `short_version` surface.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge; A4) | A failure with a paradox: 16 of 17 found, at 1,609 alerts. The next sentence says the fix was not in the model. The first sentence's numbers are the plan's approved opening. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training` has three mechanisms. Merge and cap: raw pages per reading → merge plus daily cap → 1,609 → 258 → 80 → 20–33× and the recall price. Average ranks: unrelated scales → ranks → request-latency series → 66 → 35 at 0.604. Tuning: the obvious next lever → train-side search with +0.05 margin → ensemble +0.010, IF 66 → 33 at 0.604 → 0.500. Then four "what did not help" items, each with its failed condition. `evaluation` pairs each threat with its control. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: machine-temperature windows, the three quiet series. `eda`: kNN distances, ambient temperature 508 / 2,163. `training`: the headline detector's 258 / 80, the request-latency series. `evaluation`: random recall 0.885, seasonal-naive. `results`: request-latency and traffic sensors, the `nyc_taxi` panel, three incidents lost to the cap, 9 quiet-series pages. `conclusions`: ambient temperature, fusion's coverage gate. Every source is in Protocol → "Quoted examples and their sources". |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | A scripted per-paragraph count flags only the two headline paragraphs: `background` (5) and `results` (14). The other flags are a bullet list counted as one block ("What did not help": 6 across 4 bullets, ≤ 3 each) and the Limits bullets, which may be dense. |
| 5 | Each caveat is stated once, fully, where it bites | **Pass, one judgment call** | Ensemble chosen on test spans: fully in `results` and Limits, short in `background` (its one caveat), a 7-word pointer in `objectives`, a table cell in `evaluation`. About half the pages false: fully in `results` and Limits, short in `background`. Ranking tie: `results` and Limits, plus a 9-word pointer in `evaluation`. Synthetic non-transfer: the evidence in `eda` and `training`, a control row in `evaluation`, the lesson, and Limits. Each has a different job, but it is the caveat to trim if you want fewer mentions. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | `background`: a paging problem, not a model one; a person still reads the rest. `data`: the headline rests on nine series, and the quiet ones count against it. `results`: page through the averaged detector, about half as many interruptions, roughly half still dismissed by hand. `conclusions`: the three steps before on-call, as many incidents, still read every page. Every card has 0 numbers, no intervals, no run codes and no paths, and none restates its section's first sentence. |
| 7 | Every number accounted for | **Pass** | E.3. Old `story.yaml`: 0 numeric tokens absent. Old docs page: 1 formatting variant. 45 de-backticked spans, 3 of them formatting variants. All 12 docs table rows and the 1 image line are byte-identical. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as `$SCRATCH/proj/03-anomaly-detection/story.yaml`, outside the repo:

- `uv run python scripts/lint_story_language.py --projects-root $SCRATCH/proj`: **0 errors, 0 warnings.** Per section: `background` 219 words (cap 220), density 3.7, longest sentence 29. `objectives` 2.6 / 28. `data` 2.1 / 42. `eda` 2.4 / 40. `training` 3.5 / 32. `evaluation` 3.9 / 30. `results` 3.7 / 36. Main thread 3,329 (budget 4,200). `bold-openers` 0, `plural-voice` 0, `card-numbers` 0, `figure-id-in-prose` 0, `formulaic-transition` 0.
- `portfolio_core.story.load_story` on the scratch copy: **schema valid** (sections, captions ↔ rendered figures). `short_version` is 274 characters.
- `roadmap`: **byte-identical** to `main` (string compare). `figure_captions`: byte-identical. `key_concepts`: one word changed (A6).
- Protected strings, `check_headline_numbers.py` `_m03` and `_m03_nab_official` (surfaces `story.yaml`, project `README.md`). Counts in the new `story.yaml`:

  | String | Count | Where in the main thread |
  |---|---:|---|
  | `0.527` | 19 | `background`, `results` (range precision); `objectives` (PR-AUC, named) |
  | `1,609` | 10 | `background`, `objectives`, `training` |
  | `0.230` | 4 | `background`, `results`, Limits, Exact numbers |
  | `0.811` | 4 | same |
  | `51.45` | 5 | `results`, `evaluation` table, Exact numbers |
  | `49.81` | 1 | Exact numbers |
  | `62.46` | 1 | Exact numbers |

  The project README is unchanged, so its surface still passes.
- `check_short_copy.docs_opening_blockquote(§C)` contains the new `short_version`: **passes**.
- Diagram fences: `03-detection-pipeline`, `auto-03-anomaly-detection-1`, `-2`, `-3`, one per section, all registered.
- Voice: no "we", "our", "us", "the owner" or "the author" in either file (regex over the story's main prose and the whole docs page).

Not run, because they need the real files in place: `gen_story_short.py --check`, `check_headline_numbers.py --check`, `check_short_copy.py --check`, `check_docs.py`, `mkdocs build --strict`, `npm test` / `npm run build`. Those are the port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`, sign-insensitive) and every backticked span from the current `story.yaml` and docs page. Then I searched for each one in the new file.

**`story.yaml`, numeric tokens absent: 0.** The one early miss, `0.462` (`nyc_taxi` pointwise PR-AUC), is restored in Protocol → Quoted examples.

**`story.yaml`, code spans absent: 45.** All are de-backticked under rule 5, and the value survives as plain text in prose, tables, captions or `metrics_keys`. Three are formatting variants rather than verbatim:

| Old span | Disposition |
|---|---|
| `` `range-F1 0.315` `` | Formatting variant: "0.157 → 0.315" (sweep and ablation tables), "range-F1 0.315 / 0.420" (VUS table) |
| `` `0.729 -> 0.562` `` | Formatting variant (`->` → `→`): "0.729 → 0.562" in the sweep-cells table |
| `` `range-F1 0.382` `` | Formatting variant: "`range-F1` `0.315` → `0.382`" (Measured alternatives) |

The other 42 are kept verbatim as plain text:
- **Numbers (25):** `0.533`, `20,000`, `2,880`, `20`, `0.136`, `0.804`, `0.228`, `0.081`, `0.401`, `0.680`, `0.5%`, `0.632`, `1%`, `0.234`, `5%`, `0.944`, `0.082`, `0.063`, `0.105`, `2,546`, `0.650`, `0.403`, `897`, `PR-AUC 0.527`, `range-F1 0.157`.
- **Terms (7):** `contamination`, `random`, `range precision`, `range recall`, `rolling`, `rolling+residual`, `(2%, 24 h)`.
- **Figure IDs (10):** `eda_signals_overview`, `nab_score_distribution`, `nab_tune_surface`, `telemetry_flags`, `hpo_importance`, `pr_curves`, `adaptive_stream`, `nab_timelines`, `nab_alert_budget`, `nab_page_shares`. Rule 4 removes them from prose; they stay in `figures:` and `figure_captions`.

`combined_windows.json`, `latency_ms`, `[0, 1]` and `LOF` were briefly absent and are restored as code spans in Protocol → Data; `0.750` and `0.462` are restored in Protocol → Quoted examples.

**Docs page, numeric tokens absent: 1.** `35,` is a punctuation artifact of "66 pages to 35, raises"; `35` appears 9 times.

**Docs page, code spans absent: 2.** `` `nab_timelines` `` and `` `adaptive_stream` `` are figure IDs removed from prose (rule 4 and guide § 8.2). `nab_timelines` survives in the image path. All 12 table lines and the image line are byte-identical (script check).

**Values added from committed artifacts:** see A5. 258 dedup alerts (16/17); 12/17 budgeted (IF rolling+residual); 13/17 (ensemble and IF rolling); 0.2313 mean point prevalence; 17%–34% window share; ambient 2,163 / 508; quiet-series pages 4 + 4 + 1; three cap-lost incidents; `nyc_taxi` clipped window; machine-temperature windows of about 47 h; IF tuning validation gain +0.081 (previously only in the `nab_tune_surface` caption).

**Claims changed on purpose:** see A6. Also:
- Removed 7 "Next, … (X →)" transitions, 7 bold openers, 3 diagram tours, 12 distinct figure IDs in prose, and the file path from the `background` card.
- The old "Each part of the NAB sweep tests one lever" bullet block became connected paragraphs.
- The old conclusions paragraphs (headline restatement, selection paragraph, six bullets) moved to Exact numbers and Measured alternatives, with their numbers intact.

**Diagram fences:** all four kept and fact-checked (A8). `auto-03-anomaly-detection-3` moved from Protocol to the visible lessons.

**Headline surfaces:** `check_headline_numbers.py` lists `README.md` and `story.yaml` for 03. All 7 protected strings are in the new `story.yaml` (E.2). The README is untouched.
