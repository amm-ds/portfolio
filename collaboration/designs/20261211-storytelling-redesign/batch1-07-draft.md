# Batch 1 · 07 (`07-open-data-mobility`): Draft v1

Date: 2026-12-11
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§3, §4 Batch 1 → 07, §6 F-07a to F-07d), the approved `01-rag-agent` exemplar, and Batch 0 as landed at `9ec43f09` (B0.3 refreshed `07-mobility-pipeline`; B0.4 re-pointed `_m07` and `_m07_paired` to the served `gbm_lgbm_tuned`).

## How to read and mark up this draft

- **§A** lists the fact and judgment calls. A2 and A5 correct or flag claims that are currently live, so please read those first.
- **§B** is the complete replacement for `projects/07-open-data-mobility/story.yaml`. `roadmap` is copied byte for byte. Kimi ports this block as-is.
- **§C** is the complete replacement for `docs/projects/07-open-data-mobility.md`.
- **§D** gives the exact `short_version` for the two containment edits.
- **§E** has my self-check against the 7-item rubric, the scratch lint result, and the truth ledger.

## Section map and word counts

The counts come from the live `lint_story_language.py` parser, which counts backticked words. "Prose only" leaves out table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) it carries |
|---|---:|---:|---|---|
| `background` | 218 / 220 cap | 218 | Scene: Manhattan's evening peak against a Bronx zone's busiest hour | Demand scale (`hour_borough_heatmap`) |
| `objectives` | 395 | 316 | The naive approach (beat a baseline nobody uses) | The dispatcher's own rule as the bar; the missed 20% target |
| `data` | 522 | 427 | What the data is | The Jan 2025 file (3,475,226 → 3,330,979 rows); the "Outside of NYC" zone; labelled overnight-gap illustration |
| `eda` | 248 | 195 | A finding that changed the plan | Upper East Side South at 213.9/h; Midtown Center 686 pickups, Thu 10 Oct 18:00; LaGuardia nights at zero |
| `training` | 550 | 550 | A failure (validation that cut zones, not time) | Zones 187–265 (79 of 265); three trees within 0.04; the serving-rule code |
| `evaluation` | 555 | 417 | A question ("How much better than yesterday, really?") | The 25-hour stale baseline; demand-tercile coverage; six threats in a table |
| `results` | 739 | 554 | Direct answer ("It beats yesterday, but by less than I promised.") | Staten Island 0.02 vs 0.18; JFK request 217 / 263; Jan 2025 drift month |
| `conclusions` | 2,659 (772 visible, rest collapsed) | 2,360 | A lesson led by its story (green-taxi transfer failure) | Green March 2024: 0.309 vs 0.212, retrained 0.180 |
| **Main thread (7 sections)** | **3,227** | **2,677** | | |

Bold first lines: 0 of 8 (cap 3). `(#sec-…)` links: 0 (cap 3; the old article had 7). Cards: `background`, `data`, `results`, `conclusions`, each with 0 numbers. Code spans in main-section prose: 2 (`gbm_tuned` once, `continue` once), down from about 200. Run codes in main prose: `gbm_tuned` introduced once with a plain name; everything else uses "LightGBM", "XGBoost", "the tuned scikit-learn model". Dictionary sentences: 0 (the old article had at least 8). Diagram tours: 0 (the old article had tours in `objectives`, `data`, `eda`, `evaluation` and `conclusions`).

The old article had 2,100 main-thread words; this draft has 3,227, 54% more, against 01's 3,845. Prose only, it reads in about 11 minutes. A11 lists cuts if you want it shorter.

## A. Fact and judgment calls for the owner

**A1. F-07c verified, and told as the `training` failure story (needs your yes).** DESIGN.md does **not** record the zone-split defect. Its tuning and wave-11 notes still describe the old split and `gbm_tuned` serving (`DESIGN.md:64-66`, `:89-92`, `:241-245`). The mechanism is recorded in the committed brief `collaboration/designs/20261209-post-wave3-fixes/01-design-brief.md:17-24` (shipped in `20501844`), and the fix is in code and tests:
- the training table was sorted `(zone_id, ts)`, so the "most recent" HPO cap `tail(500_000)` kept **zones 187–265 only (79 of 265)** over all nine months, and **every validation row was at or before the last fit timestamp**;
- the fix is `_time_ordered` + `_temporal_val_split_ts` (`src/mobility/gbm.py:22-52`): fit until `2024-09-14 05:00`, validation `2024-09-15 06:00` to `2024-09-30 23:00`, 265 zones on both sides (`reports/validation_paired_intervals.json`);
- `tests/test_model.py:102` (`test_temporal_val_split_ts_multi_zone`) checks the split on a shuffled multi-zone panel;
- the served model changed from `gbm_tuned` to `gbm_lgbm_tuned` under the unchanged rule (old wave-11 validation: `gbm_tuned` 3.165 beat 3.173 and 3.182, `DESIGN.md:241-245`).

The draft tells this in `training` and as a lesson in `conclusions`, with the numbers 187–265 and 79 of 265 taken from the brief. The full mechanism goes in Protocol and the docs page's Development history. **Follow-up (out of scope):** `DESIGN.md` should get a one-paragraph entry for the fix, so that the story's source for the mechanism is not a collaboration file.

**A2. Correction: the story's drift record was stale, and the docs page had one wrong MAPE.** The current `story.yaml` Exact numbers drift block (2024-11 `5.059` against pinned `4.676`, `+8.2%`; 2024-12 `5.046`; 2025-01 `4.442`, `−5.0%`, MAPE `59.6%`, coverage `87.4%`, "about 2.6 points below") describes the **previously served `gbm_tuned`**. The committed `reports/drift/2024-11.json`, `2024-12.json`, `2025-01.json` and `DRIFT.md` are all pinned to `gbm_lgbm_tuned` at 4.507: 4.908 (+8.9%, p90 91.0%), 4.776 (+6.0%, 91.5%), and 4.441 (−1.47%, MAPE **60.22%**, +34.7% vs naive, p90 87.7%). The draft:
- puts the committed values in Exact numbers, `results` and the docs Drift section;
- keeps the old values verbatim under "Superseded drift run" (story) and "Drift against the previously served model" (docs Development history);
- corrects the docs page's "MAPE 59.6%" for 2025-01 to **60.2%**.

**Out of scope, same staleness:** `projects/07-open-data-mobility/README.md:206` also says 59.6%, and `MODEL_CARD.md:43` still lists `gbm_tuned (served)` at 4.676. I recommend a two-line follow-up for Kimi.

**A3. Clarification: the under-covered "no-borough" bucket is pickups recorded outside NYC.** In the committed zone table (`reports/models/serving/zones.json:1317-1326`), location 264 is borough "Unknown", zone "N/A", and location **265 is borough "N/A", zone "Outside of NYC"**. The 84.7% bucket is borough N/A, so it is the outside-NYC catch-all, not an unmapped NYC zone. The draft says "pickups recorded outside New York City" in prose and keeps "N/A (no borough, zone "Outside of NYC")" in Limits and the ledger. This changes the plan's proposed `short_version` tail from "except in unmapped zones" to **"except for pickups outside NYC"** (§D). Say if you prefer the plan's wording.

**A4. F-07d done, plus one optional extra drop.**
- **Dropped `auto-07-open-data-mobility-3`** (per F-07d). It says "serve gbm_tuned", and its "sparse, flagged" edge labels the outside-NYC bucket as demand-sparse, which contradicts the article's own Limits.
- **Also dropped `auto-07-open-data-mobility-2`** (the `data` lineage diagram). Its labels are accurate, but it repeats the background diagram (feeds → checks → grid), and it is the diagram the old `data` prose toured box by box. This one is optional: if you want it back, it goes after the "Every month passes row checks" paragraph with the lead-in "Both feeds pass checks before either reaches the grid."
- **Kept `auto-07-open-data-mobility-1`** in `objectives`. Its labels match the corrected split (time-ordered validation with a 24 h gap, test Oct–Dec at 584,855 zone-hours, judged against the yesterday rule).
- `07-mobility-pipeline` stays in `background`, as `diagramSpecs.test.ts` requires.

**A5. New stale fact in the background diagram (F-07e, recommend fixing before the Batch 1 deploy).** B0.3 relabelled the model node but missed one fact on the `features` node: "Permutation importance: lag_168 (0.80) > lag_24 (0.64) > lag_1 (0.55)" (`apps/showcase-web/src/diagrams/mobilityPipeline.ts:51`). The committed `reports/figures/gbm_feature_importance.json` gives lag_168 **3.59**, lag_1 **3.38** and lag_24 **2.38**, so both the values and the order of lag_1 and lag_24 are wrong. One-line fix: "Permutation importance (on gbm_tuned): lag_168 (3.59) > lag_1 (3.38) > lag_24 (2.38)." It is the same truth-in-copy issue as F-07a, so I would not deploy Batch 1 with the old line.

**A6. Three committed figures lag the copy (F-07f, a figure-regeneration follow-up like 01's A6, not prose-blocking).**
- `actual_vs_pred_top5` plots `gbm_tuned`, not the served model, and its built-in title says "served GBM MAE 4.67". The new caption says what is plotted: "the tuned scikit-learn GBM (the previously served model)".
- `p90_band`'s title says "empirical 91.0%" over the first 14 test days. The caption keeps the full-window served figure, 90.9%, and makes no claim about which model draws the band.
- `zone_hour_heatmap` has **no values from Saturday 08:00 to Sunday 23:00** (40 of 168 columns empty in the committed JSON), although the old caption said "Monday through Sunday". The new caption says so plainly. It can be cut once the figure is regenerated.

**A7. One figure moved.** `hour_borough_heatmap` moves from `results` to `eda`, because demand scale is an EDA finding that drives the metric and the per-borough reporting. `eda` now has 3 figures (the cap), and `results` keeps `p90_band` and `weather_elasticity`. `metrics_keys` on `results` is unchanged.

**A8. Values added from committed artifacts** (new to the story, not new measurements; all listed in the ledger):
- per-borough MAE for the served model against the stored lag: Manhattan 13.71 vs 20.85, Bronx 0.50 vs 0.48, EWR 0.26 vs 0.15, Staten Island 0.18 vs 0.02 (`reports/figures/borough_mae.json`);
- the JFK example request, 216.710 / 263.405, already on the docs page (`reports/models/serving/meta.json`);
- Jan 2025 DQ rows 3,475,226 raw → 3,330,979 clean (`reports/drift/2025-01.dq.json`), and scored rows per drift month;
- validation rows 393,470 fit and 100,170 validation; 578,230 of 578,230 rows confirming the stored lag is target−25 h; conformal halves of 292,295 and 292,560 rows; 92 test days; a 200,000-row importance slice (`metrics.json`, `validation_paired_intervals.json`, figure titles);
- the Bronx peak hour 07:00, the busiest zone's name (Upper East Side South, location 237), and Midtown Center's 686 pickups at 18:00 on Thu 2024-10-10 (figure JSONs plus `zones.json`);
- green-retrained n = 337,080, yellow-trained `gbm_mean` at 0.297 (`green_transfer.json`), and LightGBM 3.58% below `gbm_tuned` (`metrics.json` `deltas`).

**A9. The transfer study did not test the served model.** `reports/green_transfer.json` scores yellow-trained `gbm_tuned` and `gbm_mean`, not `gbm_lgbm_tuned`. The prose says "the yellow-trained model", which is true. Exact numbers names `gbm_tuned`. The lesson does not depend on which tree family was transferred.

**A10. The `docs/projects/index.md` `Pinned:` tail is stale, but I left it untouched as instructed.** It still says "the first unseen drift month (2025-01, against prior pinned `gbm_tuned`) scored in-window at −5.0%". The current committed record is −1.5% against `gbm_lgbm_tuned`. This needs your decision: a one-clause fix, outside this draft's containment edit.

**A11. Length.** If you want 07 closer to 2,700 words, I would cut in this order:
1. the `results` JFK sentence (about 35 words);
2. the `evaluation` "test months could leak" paragraph, which repeats the `training` serving rule (about 40);
3. the `data` splits table's drift and green rows (about 30);
4. the `objectives` table, whose rows repeat the four bold paragraphs (about 80).

I would not cut the zone-split or stale-baseline stories. They are the article's two best failure → fix beats.

## B. Complete `projects/07-open-data-mobility/story.yaml` (ready to port)

````yaml
project_id: 07-open-data-mobility
short_version: "Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC."
sections:
- id: background
  text_md: |
    At the evening peak, the average Manhattan taxi zone sees more than a hundred pickups an hour. In the Bronx, the busiest hour of the day averages fewer than one per zone. A dispatcher staging cars an hour ahead must plan for both, and the usual rule is simple: expect what happened at this hour yesterday.

    I built a forecast to beat that rule in every city taxi zone. It counts each yellow-taxi pickup by zone and hour, adds Central Park weather, and trains a tree model (LightGBM) to predict the next hour, plus an upper band to staff to.

    ```diagram 07-mobility-pipeline
    ```

    Every step from the two public downloads to the served model replays from one command.

    On October to December, months no tuning step ever saw, it misses by **4.507** pickups per zone-hour against 5.504 for yesterday's count: 18.1% less error (95% interval on the gap, by week-long blocks: −1.399 to −0.525 pickups). I had set a 20% target before training, so it falls short. Its upper band covers 90.9% of zone-hours, except for pickups recorded outside New York City.

    **In plain terms:** The forecast reliably beats the dispatcher's yesterday rule, though by less than I aimed for. Its staffing band can be trusted everywhere except for trips that start outside the city.
  figures: []
  metrics_keys: []
- id: objectives
  text_md: |
    The easy way to make a forecast look good is to beat a baseline nobody uses, such as the city-wide average. I chose the bar a dispatcher already holds: the count at the same hour yesterday. If the model cannot clearly beat that rule, it adds nothing to a decision people already make by habit. I wrote the targets down before training anything, and one of them was missed.

    ```diagram auto-07-open-data-mobility-1
    ```

    The contract lets exactly one frozen model cross from validation to the test months, and nothing learned on those months flows back into the choice.

    **Cut error by a fifth against yesterday.** The target was a mean absolute error (MAE, the average number of pickups the forecast misses by) at least 20% below same-hour-yesterday on the frozen holdout. The served model reaches 18.1%. I report that as a miss rather than moving the bar.

    **A band that means what it says.** A dispatcher staffs to the upper band, so the band has to contain the real count about as often as it claims to. I set it at the 90th percentile and asked for coverage within about two points of target overall, with every group that misses named. A band that covers too little leaves zones short of cars, and one that covers too much pays for idle drivers.

    **Ordinary hardware, one command.** The pipeline had to stay inside an 8 GB memory budget and replay end to end from one command, so anyone can rerun the study without renting a server. Peak memory was never recorded, so the budget is a design constraint rather than a measured result.

    **Choose on validation only.** Tuning and model choice use only a time-ordered slice at the end of the training months. A model that scores better on the test months cannot be promoted after the freeze, because choosing on the test set would leak it into the decision.

    | Target | Threshold | Result on the Oct–Dec 2024 holdout |
    |---|---|---|
    | Error against same hour yesterday | at least 20% lower MAE | 18.1% lower (4.507 vs 5.504), **not met** |
    | Upper band coverage | 90%, within about 2 points, every miss named | **90.9%** overall; outside-NYC bucket 84.7% |
    | Memory | under 8 GB | streaming design; peak not recorded |
    | Replay | one command | one DVC pipeline rebuilds the 2,327,760-row panel |
    | Selection | validation only | served model chosen at validation MAE 4.557 |
  figures: []
  metrics_keys: []
- id: data
  text_md: |
    Two public sources feed the study. The NYC Taxi and Limousine Commission publishes every yellow-taxi trip as monthly files, and I use all of 2024: 41.2 million trips, about 1.5 GB downloaded once and pinned by checksum ([dataset card](https://amm-ds.github.io/portfolio/data-registry/nyc-tlc/)). NOAA's daily record from the Central Park station adds rain, snow and temperature ([dataset card](https://amm-ds.github.io/portfolio/data-registry/noaa-ghcn/)). Weather is daily, so each day's values are copied to every hour of that day, and a day counts as rainy at 1 mm or more.

    Every month passes row checks before it joins the panel: keys, zones and timestamps for trips, and station quality flags for weather. A failed weather check becomes a missing value, which the tree models handle natively, rather than a guess. As a real example, when the January 2025 file arrived for the drift check, 3,475,226 raw rows went in and 3,330,979 came out clean.

    The zone table has a quirk I kept on purpose. It maps trips to 263 zones with official boundaries plus two catch-alls: one whose borough is "Unknown", and one whose borough is "N/A" and whose zone is "Outside of NYC". Assigning those trips to the nearest real zone would invent demand in places that never saw it, so both stay as their own rows. That choice matters later, because the outside-NYC bucket is the one place the band fails. It is the same literal "N/A" that made pandas silently drop 1,658 trips in my [DataFrame engine benchmark](https://amm-ds.github.io/portfolio/projects/11-data-engineering/).

    The last step builds a complete grid with one row for every zone and every hour of the year, 265 zones by 8,784 hours, and an explicit zero wherever nothing happened. As an illustration of why: if a quiet zone had no pickups overnight, a table of only non-empty hours would put the last evening row directly before the first morning row, and a "previous hour" feature would read a count from many hours earlier. With the zeros in place, every lag points at the hour it names.

    Time decides every split. The models train on January to September, tune on the last two weeks of that window after a one-day gap, and are scored once on October to December. Later months test the saved model without retraining, and a separate green-taxi window tests whether the recipe carries over to another fleet.

    | Window | Dates | Zone-hours | Used for |
    |---|---|---:|---|
    | Training | Jan–Sep 2024 | all training hours | Final model fits |
    | Validation | 15 Sep 06:00 to 30 Sep 23:00, 2024, after a 24-hour gap | 100,170 | Tuning and model choice |
    | Test | Oct–Dec 2024 | 584,855 (584,590 paired with the aligned baselines) | Headline, scored once |
    | Drift replays | Nov and Dec 2024 | 152,110 / 152,375 | Checking the monitoring wiring |
    | Drift, unseen | Jan 2025 | 152,640 | First month after the study window |
    | Green taxi | Jan–Feb 2024 train, Mar 2024 test | 337,080 / 197,160 | Transfer to another fleet |

    **In plain terms:** Every number in this study comes from one complete zone-by-hour table built from public data, and the awkward trips from outside the city are kept in view rather than quietly reassigned.
  figures: []
  metrics_keys: []
- id: eda
  text_md: |
    The first thing the data showed is that the city is not one forecasting problem. The busiest zone, Upper East Side South, averages 213.9 pickups an hour across the year, and JFK airport is close behind, while most of the 263 mapped zones barely register. Averaged by borough, Manhattan's evening peak is more than four orders of magnitude above Staten Island's quietest hours. A city-wide error number is therefore mostly a Manhattan number, so I decided early to report error by borough and to judge the band group by group.

    Scale also chose the metric. Percentage errors explode when the true count is zero or one, which describes most hours outside Manhattan, so error in pickups is the headline and percentage error (MAPE) stays secondary.

    The second finding was rhythm. In the week of 7 October, Midtown Center peaked at 686 pickups in Thursday's 6 p.m. hour, while LaGuardia's weekday peaks came in mid-afternoon and its nights fell to zero. That weekly shape is why every row carries the hour, the weekday and the count from exactly one week earlier, and the one-week lag later proved to be the most useful single input.

    | Panel statistic | Value |
    |---|---|
    | Zones (263 mapped + 2 catch-alls) | 265 |
    | Hours in 2024 | 8,784 |
    | Zone-hour rows | 2,327,760 |
    | Busiest zone, mean pickups per hour | 213.9 (Upper East Side South) |
    | Manhattan peak, mean pickups per zone-hour | 103.7 at 18:00 |
    | Bronx peak, mean pickups per zone-hour | 0.73 at 07:00 |
  figures: [hour_borough_heatmap, zone_demand_map, zone_hour_heatmap]
  metrics_keys: []
- id: training
  text_md: |
    For most of this project my model selection was quietly broken, and nothing on the test side showed it. The training table was sorted by zone and then by time, and my tuning code took "the most recent" rows by taking the last rows of that table. On zone-sorted data that meant the highest-numbered zones over all nine months, not the latest weeks across the city.

    ### A validation slice that cut zones, not time

    The capped tuning window held zones 187 to 265 only, 79 of 265, and every validation row sat at or before the last timestamp the models trained on. Selection was being made on contemporaneous data from a minority of zones, which is not a forecast at all. The fix was to sort by time first and to split on timestamps rather than row positions. Fitting now ends a day before validation begins, and both sides hold every zone. A test shuffles a small multi-zone panel and checks that the split comes out identical and that the gap holds.

    After retuning on the corrected split, the served model changed, from the tuned scikit-learn boosted trees I had been serving (`gbm_tuned`) to LightGBM. The October cutoff for the test months was always a clean date cut, so the bug reached the headline only through tuning and the choice of model.

    ### Choosing by a rule, not a leaderboard

    Three tree models finished within 0.04 of each other on validation MAE: LightGBM at 4.557, XGBoost at 4.572 and the tuned scikit-learn model at 4.595. Gaps that small invite cherry-picking, so the rule is fixed in code. The lowest validation score wins, but only among models whose mean and upper-band files both exist, so the holdout has no vote and a challenger that cannot produce a band cannot serve.

    Paired intervals on the validation rows show how much of that ranking is real. LightGBM's edge over the old served model holds whether I resample by day or by zone. Its edge over XGBoost, about 0.02 pickups, does not. On the test months LightGBM also posted the lowest error, with XGBoost 0.008 behind, but the rule would have served it either way.

    The rule is short enough to read whole. The `continue` on a missing file is what keeps an incomplete challenger out:

    ```python
    best: tuple[str, str, str] | None = None
    best_mae = float("inf")
    for kind, (run, stem, p90_stem) in _ARMS.items():
        result = hpo_result(cfg, kind)
        mean_ok = (cfg.models_dir / f"{stem}.joblib").exists()
        p90_ok = (cfg.models_dir / f"{p90_stem}.joblib").exists()
        if result is None or not (mean_ok and p90_ok):
            continue
        mae = float(result["best_val_mae"])
        if mae < best_mae:
            best_mae = mae
            best = (run, stem, p90_stem)
    if best is None:
        raise FileNotFoundError("no servable arm — run tune + train-baselines first")
    return best
    ```

    Excerpt from [serving.py](https://github.com/amm-ds/portfolio/blob/main/projects/07-open-data-mobility/src/mobility/serving.py).

    ### What did not help

    The neural network did not earn its place. Two versions of a small feed-forward network (TemporalNet), trained on log counts, finished at 6.13 and 6.43 MAE on the test months, behind every tree model and behind yesterday's count itself. Tuning the scikit-learn trees did not help either: the tuned version ended slightly worse on test than its defaults, 4.674 against 4.626.

    Weather barely moved point accuracy. Shuffling one input at a time and measuring how much error rises puts the one-week lag first, adding 3.59 pickups of error, with the previous hour close behind at 3.38. Shuffling the weather columns changes error by roughly zero. I computed these on the old served model, which uses the same eleven inputs, because the evaluation process cannot load LightGBM alongside the neural network on macOS.

    The chart beside this section ranks every model on the test months against both aligned baselines.
  figures: [gbm_vs_nn]
  metrics_keys: []
- id: evaluation
  text_md: |
    How much better than yesterday is the forecast, really? My first answer, 30.9%, was wrong. I had reused the stored "same hour yesterday" feature as the baseline. A forecast is issued an hour before the hour it predicts, so that feature is really a day and an hour older than its target, and a check over every comparable row confirms it. Against a baseline rebuilt from timestamps the gain is 18.1%, and that is the number that misses my target. The older comparison stays in the tables, labelled as the stored 25-hour lag.

    **Noise could pass for skill.** Three months of test data are one sample of weather, holidays and events. Each comparison therefore carries a paired bootstrap interval resampled two ways: by week-long blocks of days, which keeps a bad week together, and by whole zones, which keeps a zone's quirks together. Against yesterday the gain survives both. Against the same hour last week it survives only the zone resampling, as the results show.

    **The test months could leak into the choice.** They are scored once, after the model is frozen, and no score from them feeds tuning or selection. The serving rule in the previous section enforces this in code rather than by habit.

    **A city-wide average could hide whole boroughs.** I report error per borough beside the stored lag, and the result is uncomfortable: in the Bronx, at Newark airport (EWR) and on Staten Island, the stored lag beats every tree model.

    **A band can be right on average and wrong where it matters.** Split by demand level, the raw band over-covers the sparsest third of zones at 95.3% and sits just under target in the densest third at 89.6%. Split-conformal calibration fits a small offset for each third on the first half of the test months and checks it on the second half, which brings all three to about 90% for less than a tenth of a pickup of extra band height. Those offsets are fit on test data, so the served band does not use them; they show where the raw band drifts, not a tuned result.

    **The future could look different.** A scheduled drift check scores each newly published month with the saved model and no retraining, and it flags a regression if error rises more than 15% above the test-window figure.

    | Way the score could mislead | Control | What it found |
    |---|---|---|
    | Stale baseline | Rebuild same hour yesterday and last week from timestamps | 18.1% gain against yesterday, not 30.9% |
    | Noise | Paired bootstrap, 2,000 resamples, by 7-day blocks and by zones | Yesterday gain holds under both; last-week gain crosses zero under day blocks |
    | Test leakage | Select and tune on validation only; score the test months once | Served model chosen at validation MAE 4.557 |
    | Hidden boroughs | Per-borough MAE beside the stored lag | Stored lag wins in the Bronx, EWR and Staten Island |
    | Band wrong by group | Coverage by borough and by demand third; split conformal | Outside-NYC bucket 84.7%; demand thirds 88.3% to 95.3% raw, about 90% calibrated |
    | Drift | Monthly check against the pinned model, ±15% tolerance | Three months within tolerance; Jan 2025 band coverage 87.7% |

    The charts beside this section show forecasts against actual demand in the five busiest zones, error by borough, and band coverage before and after calibration.
  figures: [actual_vs_pred_top5, borough_mae, conformal_coverage]
  metrics_keys: []
- id: results
  text_md: |
    It beats yesterday, but by less than I promised. On the October to December holdout, scored once, the served LightGBM misses by **4.507** pickups per zone-hour against **5.504** for the same hour yesterday, which is 18.1% less error. The paired change in error is −0.997 pickups, with a 95% interval of −1.399 to −0.525 when resampled by week-long blocks; the zone-resampled interval is in the table. My target was 20%, and the model does not reach it.

    In practical terms, the dispatcher's rule misses by about five and a half pickups in an average zone-hour, and the forecast removes about one of them. Three behaviours sit behind that average.

    **It wins where the volume is, and loses where there is almost nothing to predict.** In Manhattan, error against the stored lag falls by about a third. On Staten Island, where most hours have no pickups at all, the stored lag misses by 0.02 pickups and the served model by 0.18. Repeating yesterday's zero is nearly perfect there, and a model trained mostly on busy zones adds a little noise. The Bronx and Newark airport behave the same way, so the city-wide gain is a Manhattan and airport gain.

    **The band holds across the city, except outside it.** The upper band covered 90.9% of test zone-hours, on target overall, and every named borough sits at or above target or within a couple of points of it. The one group well under target is the outside-NYC bucket at 84.7%, so those pickups go to manual watch rather than to the band. In practice, a sample request for JFK returns about 217 pickups with an upper band of 263, and the gap between the two is the extra capacity a dispatcher staffing to the band plans for.

    **It held up on a month it had never seen.** January 2025 falls outside every window the model was built or tested on, and the drift check fetched it live. The saved model scored 4.441 MAE, slightly better than on the test months and well inside tolerance. Its band, though, covered only 87.7%, so coverage, not error, is what I would watch first.

    **Weather is a correlation, not a lever.** Comparing hours on rainy days with hours on dry days, mean pickups by group move by roughly a tenth in either direction. These are raw ratios with no adjustment for hour of the week and no per-group sample counts, so they describe an association, not an effect of rain.

    The comparison with last week is weaker, and I do not claim it. Against the same hour last week the served model removes 11.8% of error, but resampled by week-long blocks the interval on that change runs from −1.321 to 0.038 pickups and crosses zero. Resampled by zone it excludes zero, which is not enough on its own.

    The table sets the served model beside both aligned baselines and its nearest challengers. The charts beside this section show the city-wide band against actual demand and the rain ratios by group.

    | Metric (Oct–Dec 2024 holdout) | Served LightGBM | Reference |
    |---|---:|---|
    | MAE, pickups per zone-hour (584,855 rows) | **4.507** | XGBoost 4.515; tuned scikit-learn GBM 4.674 |
    | MAE on paired rows (584,590) | 4.506 | same hour yesterday 5.504; same hour last week 5.107 |
    | Error reduction against same hour yesterday | **18.1%** (target 20%, not met) | XGBoost 18.0%; tuned scikit-learn GBM 15.1% |
    | Paired ΔMAE against yesterday, 95% CI (7-day blocks / zones) | **−0.997** [−1.399, −0.525] / [−1.417, −0.626] | XGBoost −0.989 [−1.414, −0.499] / [−1.393, −0.633] |
    | Error reduction against same hour last week | 11.8% | 7-day-block CI [−1.321, 0.038] crosses zero; zone CI [−0.837, −0.379] |
    | Corrected MASE (aligned in-sample 24 h scale, 5.243) | 0.859 | 1.0 = the yesterday rule on training data |
    | Upper band coverage (target 90%) | **90.9%** | outside-NYC bucket 84.7%; Brooklyn 88.5%; Staten Island 99.2% |
    | Validation MAE (selection) | 4.557 | XGBoost 4.572; tuned scikit-learn GBM 4.595 |
    | First unseen month (Jan 2025) | MAE 4.441 (−1.5% vs 4.507), band 87.7% | tolerance ±15% |

    **In plain terms:** Staff to this forecast instead of yesterday's count in Manhattan and at the airports, and keep trips from outside the city on manual watch. The gain is real but smaller than I promised.
  figures: [p90_band, weather_elasticity]
  metrics_keys: [naive_lag24, gbm_mean, gbm_tuned, gbm_lgbm_tuned, temporal_net, temporal_net_tuned]
- id: conclusions
  text_md: |
    ## What I would reuse

    The most useful failure came last. Before extending the forecast to green taxis, I scored the yellow-trained model on a month of green-taxi data, expecting it to carry over. It did not: on March 2024 it missed by 0.309 pickups per zone-hour, against 0.212 for simply repeating yesterday. Retrained on two months of green history, the same recipe missed by 0.180 and beat persistence on every metric, and the served green model now uses that recipe behind the same API. **If you extend a demand model to a new fleet, budget a retraining run on that fleet's own history instead of shipping transferred weights.**

    **Build baselines from timestamps, not from stored features.** My first baseline was an hour stale and made the model look 30.9% better instead of 18.1%. If a baseline is the bar for a target, rebuild it from the clock and check it against the stored feature before you quote a gain.

    **Sort by time before you take "the most recent" anything.** On a table sorted by zone, the last rows are the last zones, and my tuning ran on 79 of 265 zones while every existing test passed. A test that shuffles a small multi-zone panel and checks the split would have caught it on the first day.

    **Keep the awkward buckets.** Mapping the outside-NYC trips to a nearest zone would have hidden the one place the band fails. Keeping them as their own rows is what made that failure visible and gave it a clear response: manual watch.

    **Ship monitoring as code.** The drift check runs on a schedule, fetches new months through the same checksum and data-quality path, and writes its evidence whether or not it alarms. It has scored three months, all within tolerance, so the alarm path has not yet been exercised by a real regression.

    ## Limits

    - **Accuracy target missed.** Against the aligned same-hour-yesterday baseline, the served `gbm_lgbm_tuned` cuts MAE by 18.1% (4.506 vs 5.504 on 584,590 paired rows; paired ΔMAE −0.997, seven-day-block CI [−1.399, −0.525], zone-cluster CI [−1.417, −0.626]), short of the 20% gate fixed before training. The −30.9% in the run ladder is against the stored target−25 h lag and does not count toward the gate.
    - **Last-week gain not established under day blocks.** Against aligned same-hour-last-week (5.107 MAE), the 11.8% reduction has a seven-day-block CI of [−1.321, 0.038], which includes zero; the zone-cluster CI [−0.837, −0.379] excludes it.
    - **Sparse boroughs.** On per-borough MAE, the stored target−25 h lag beats every GBM arm in the Bronx, EWR and Staten Island. Manhattan volume dominates absolute error.
    - **Outside-NYC bucket.** The N/A borough bucket (zone "Outside of NYC") under-covers at 84.7% against the 90% target and goes to manual watch. It is distinct from the demand-sparse conformal tercile.
    - **Conformal offsets are test-derived.** The serving bundle stores the raw quantile p90. The demand-tercile offsets are fit on the first test half and judged on the second, so the adjusted band is an evaluation adjustment, not selection evidence.
    - **Drift evidence is thin.** 2025-01 is the only unseen month: MAE 4.441 (−1.5% vs pinned 4.507) is within the ±15% tolerance, but p90 coverage is 87.7%. 2024-11 and 2024-12 replay test months and verify wiring only.
    - **Validation history.** Before 2026-12, validation split zones rather than time (fixed; earlier selection margins are superseded). The Q4 test cutoff was always a clean date cut.
    - **Weather is association only.** Rain/dry ratios are raw group means with no hour-of-week normalization and no committed per-group sample counts. Causal weather claims and longer-horizon forecasts need a different study contract with a causal identification strategy and a multi-hour evaluation setup.
    - **Scope.** One city, one vehicle class for the headline, one year and one hour ahead. There is no claim for other fleets, cities or horizons; green taxis are served only through their own retrained bundle.
    - **Memory.** The pipeline uses streaming Polars scans within an 8 GB memory budget; peak RSS is not committed.
    - **No like-for-like benchmark.** [Chronos-2](https://arxiv.org/abs/2510.15821) (Ansari et al., 2025) supports zero-shot univariate, multivariate and covariate-informed forecasting, which makes a future same-holdout arm with the weather features a relevant comparison, but no Chronos-2 arm was run here. Published NYC-taxi graph models such as [Forecaster](https://arxiv.org/abs/1909.04019) and [DMVST-VGNN](https://arxiv.org/abs/2007.15189) use different spatial grids and experimental protocols. Without matching this study's 265-zone grid, one-hour horizon, Q4-2024 split and paired-row MAE, their published errors are not comparable, and this lag-and-weather GBM study establishes no ranking against either model family.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/07-open-data-mobility/) holds every supporting artifact.

    ## Exact numbers

    Served model (`gbm_lgbm_tuned`, LightGBM, 15 Optuna trials, quantile-0.9 `p90` twin), Q4-2024 temporal holdout (train < 2024-10-01 ≤ test, `584,855` zone-hours): MAE 4.507, RMSE 14.507, MAPE 60.7%. On 584,590 inner-joined paired rows: MAE 4.506 against aligned same-hour-yesterday 5.504 (−18.1%) and aligned same-hour-last-week 5.107 (−11.8%); corrected MASE 0.859 on the aligned in-sample 24 h scale of 5.243 pickups/hour. Upper band `p90` coverage 0.9095 (90.9%) overall.

    Aligned seasonal baselines (`analysis.aligned_seasonal_naive`):

    | aligned seasonal baseline | MAE | paired rows |
    |---|---:|---:|
    | same hour yesterday (24 h) | 5.504 | 584,590 |
    | same hour last week (168 h) | 5.107 | 584,590 |

    Against aligned 168 h, served `gbm_lgbm_tuned` has `4.506` MAE (`−11.8%`), xGB (XGBoost) has `4.514` MAE (`−11.6%`), and `gbm_tuned` has `4.674` MAE (`−8.5%`); against aligned 24 h, the reductions are `18.1%`, `18.0%`, and `15.1%`.

    The aligned `paired_intervals` block applies the frozen-prediction resampling protocol to the tuned tree models and baselines. Negative ΔMAE favors the challenger.

    | comparison | point ΔMAE | seven-day block 95% CI | zone-cluster 95% CI |
    |---|---:|---:|---:|
    | served `gbm_lgbm_tuned` versus aligned 24 h | −0.997 | [−1.399, −0.525] | [−1.417, −0.626] |
    | xGB versus aligned 24 h | −0.989 | [−1.414, −0.499] | [−1.393, −0.633] |
    | `gbm_tuned` versus aligned 24 h | −0.830 | [−1.227, −0.370] | [−1.213, −0.488] |
    | served `gbm_lgbm_tuned` versus aligned 168 h | −0.600 | [−1.321, 0.038] | [−0.837, −0.379] |
    | xGB versus aligned 168 h | −0.592 | [−1.297, 0.030] | [−0.810, −0.392] |
    | `gbm_tuned` versus aligned 168 h | −0.433 | [−1.163, 0.218] | [−0.632, −0.243] |

    All 24 h intervals exclude zero under both protocols. All 168 h day-block intervals include zero, while their zone-cluster intervals exclude it.

    Run ladder. MAE, RMSE (which weights large misses more heavily) and MAPE are current. The last two columns keep the legacy MASE (target−25 h scale) and ΔMAE against the stored target−25 h lag:

    | run | MAE | RMSE | MAPE | legacy MASE (25 h scale) | ΔMAE vs stored 25 h lag |
    |---|---|---|---|---|---|
    | naive_lag24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 | — |
    | gbm_mean | 4.626 | 15.140 | 61.4% | 0.755 | −29.0% |
    | gbm_tuned | 4.674 | 15.190 | 61.4% | 0.762 | −28.3% |
    | gbm_xgb_tuned | 4.515 | 14.932 | 58.5% | 0.736 | −30.7% |
    | **gbm_lgbm_tuned ← served & best test MAE** | **4.507** | **14.507** | **60.7%** | **0.735** | **−30.9%** |
    | temporal_net | 6.131 | 21.473 | 63.3% | 1.000 | −5.9% |
    | temporal_net_tuned | 6.431 | 26.103 | 63.1% | 1.049 | −1.3% |

    The two TemporalNet deltas above are against the stored 25 h lag only. Both `temporal_net` (`6.131`) and `temporal_net_tuned` (`6.431`) trail aligned 24 h (`5.504` MAE) and aligned 168 h (`5.107`). The model scores use `584,855` rows versus `584,590` inner-joined baseline rows. Relative test MAE: `gbm_lgbm_tuned` is 3.58% below `gbm_tuned`, xGB is `3.4%` below `gbm_tuned`, and `gbm_tuned` is `1.0%` worse than default `gbm_mean` (`4.674` versus `4.626`; no interval was predeclared for that pair).

    Superseded comparison: the predeclared post-freeze intervals against the stored target−25 h lag. These were declared before the baseline was re-aligned; here naive is the stored target−25 h lag, not the corrected 24 h baseline. All four exclude zero under both protocols, and no interval changes serving selection.

    | comparison | point ΔMAE | seven-day block 95% CI | zone-cluster 95% CI |
    |---|---:|---:|---:|
    | `gbm_tuned` versus naive | −1.843 | [−2.304, −1.298] | [−2.456, −1.276] |
    | xGB versus naive | −2.003 | [−2.495, −1.435] | [−2.657, −1.402] |
    | served LightGBM versus naive | −2.011 | [−2.478, −1.460] | [−2.675, −1.392] |
    | xGB versus `gbm_tuned` | −0.159 | [−0.207, −0.109] | [−0.225, −0.103] |

    Band coverage by borough (served `p90`, target 90%): Manhattan `91.5%`, Queens `89.7%`, Brooklyn `88.5%`, Bronx `91.6%`, EWR `95.0%`, Staten Island `99.2%`, Unknown `93.6%`, and N/A (no borough, zone "Outside of NYC") 84.7%.

    Split conformal (`conformal`, second half of the test window): offsets of `−0.01`, `+0.12`, and `+0.17` pickups/hour, fit on the first test half, move sparse, mid and dense coverage from `95.3%`, `88.3%` and `89.6%` to `90.2%`, `89.9%` and `90.3%`. Overall second-half coverage moves from `91.1%` to `90.1%`, while mean band height above the point forecast rises from `7.448` to `7.536` pickups (+0.088). The no-borough bucket remains under `85%` at `84.7%`.

    Per-borough test MAE (`borough_mae`, pickups/hour), served `gbm_lgbm_tuned` versus the stored target−25 h lag: Manhattan 13.71 vs 20.85, Bronx 0.50 vs 0.48, EWR 0.26 vs 0.15, Staten Island 0.18 vs 0.02.

    Permutation importance (`gbm_tuned`, test slice of 200,000 rows): lag-168 adds `3.59` mean `MAE`, lag-1 `3.38`, lag-24 `2.38`, lag-2 `1.19`, and hour of day `1.05`. Weather adds approximately zero to point `MAE`.

    Rain-versus-dry ratios on the test window: N/A (no borough) `0.89`×, Unknown `0.90`×, Queens `0.92`×, Staten Island `0.93`×, Manhattan `0.97`×, Brooklyn `1.01`×, Bronx `1.03`×, and EWR `1.08`×. These are raw group means, not estimated weather effects.

    Drift observatory, served `gbm_lgbm_tuned` against pinned Q4 MAE `4.507`, ±`15%` tolerance, persisted model, no retraining:

    - **2024-11:** replay of a test month; `MAE` `4.908` (`+8.9%`), p90 coverage `91.0%`, 152,110 scored zone-hours.
    - **2024-12:** replay of a test month; `MAE` `4.776` (`+6.0%`), p90 coverage `91.5%`, 152,375 scored zone-hours.
    - **2025-01:** the first genuinely unseen month, fetched live through the checksum machinery (3,475,226 raw rows, 3,330,979 after data-quality checks). `MAE` `4.441` (`−1.5%`), `MAPE` `60.2%`, `34.7%` lower MAE than the stored 25 h lag for the same month, p90 coverage `87.7%`, 152,640 scored zone-hours.

    Superseded drift run (against the previously served `gbm_tuned`, pinned `4.676`): 2024-11 `MAE` `5.059` (`+8.2%`); 2024-12 `5.046` (`+7.9%`); 2025-01 `4.442` (`−5.0%`), `MAPE` `59.6%`, ΔMAE versus the stored 25 h lag `−34.6%`, coverage `87.4%`, about `2.6` points below target. These numbers predate the validation fix and the serving switch.

    Green transfer (2024-03 green window, `197,160` zone-hours): yellow-trained `gbm_tuned` loses average error to persistence (`0.309` versus `0.212`) but wins `RMSE` (`−17%`) and `MAPE` (`−18.9%`); yellow-trained `gbm_mean` scores 0.297. Retrained on green January–February data (`gbm_green_retrained`, 337,080 zone-hours, about `337k`), average error is `0.180` versus `0.212`, `RMSE` is `0.688` versus `1.100`, and `MAPE` is `66.4%` versus 81.8%. The production bundle `gbm_green_served` is fit on all `534,240` curated green zone-hours in the identical three-file contract (mean model, `p90` twin, zone table).

    Serving example: the showcase API returns 216.710 point / 263.405 `p90` for JFK (zone 132) on the bundled example request.

    ## Measured alternatives

    - **Validation ranking (`select_serving_arm`, HPO `best_val_mae`):** `LightGBM` (`gbm_lgbm_tuned`, 15 trials) `4.557`, xGB (15 trials) `4.572`, `gbm_tuned` (30 trials) `4.595`, on time-ordered validation on the last ~20% of the training hours (all 265 zones, `2024-09-15 06:00` to `2024-09-30 23:00`), with a 24-hour gap before it.
    - **Paired validation intervals** (`reports/validation_paired_intervals.json`, 265 zones, 16 one-day blocks, from `seed=42` refits with `refit_val_mae` `4.556` LightGBM, `4.579` xGB, and `4.644` `gbm_tuned`): `gbm_tuned` minus LightGBM is `+0.088` MAE (1-day-block CI `[0.027, 0.144]`, zone CI `[0.010, 0.176]`), so LightGBM beats `gbm_tuned` under both. `gbm_tuned` minus xGB is `+0.065` MAE (1-day-block CI `[−0.008, 0.148]` crosses zero; zone CI `[0.001, 0.127]` excludes zero). The `LightGBM` edge over xGB (`−0.022` MAE) crosses zero under both (`[−0.062, 0.028]` and `[−0.077, 0.025]`).
    - **TemporalNet:** `temporal_net` (`6.131`) and `temporal_net_tuned` (`6.431`, 10 trials) trail every tree arm and aligned 24 h on `MAE`, and also trail the trees on `MAPE`.
    - **Default versus tuned scikit-learn GBM:** `gbm_mean` `4.626` beats `gbm_tuned` `4.674` on test MAE.

    ## Protocol

    - Split: temporal holdout, with train < 2024-10-01 ≤ test and `584,855` scored zone-hours. Each forecast is issued one hour before its target hour begins; `lag_1` is the latest completed hour at issue time. Corrected MASE uses the timestamp-aligned in-sample same-hour-yesterday error of `5.243` pickups/hour. The legacy table and figure instead retain the committed target−25 h scale and are labelled as such.
    - Aligned baselines: target_ts = issue_ts + 1 h; the aligned lag is read from the same-zone row issued at target_ts; metrics use inner-joined rows. The stored lag-24 feature matches the count 25 hours before the target on 578,230 of 578,230 checked rows.
    - Validation: `_temporal_val_split_ts` in `src/mobility/gbm.py` sorts by time and splits on unique timestamps (last ~20% of training hours, 24-hour gap): fit until `2024-09-14 05:00` (393,470 rows), validation `2024-09-15 06:00` to `2024-09-30 23:00` (100,170 rows), 265 zones on both sides. `tests/test_model.py::test_temporal_val_split_ts_multi_zone` checks the split on a shuffled multi-zone panel. Before the fix (commit `20501844`), the zone-sorted tail kept zones 187–265 and every validation row was at or before the last fit timestamp.
    - Tuning: `Optuna` runs on the validation window above, with 30 boosting trials, 10 neural-net trials, and 15 trials per challenger arm, on a cap of the 500,000 most recent rows. Tuning never sees the Q4 test months. The challengers run in a torch-free subprocess because their OpenMP runtime conflicts with torch on macOS.
    - Paired intervals: `2,000` frozen-prediction resamples, seed 42, circular seven-day blocks (92 test days) and 265 whole-zone clusters; challenger-minus-baseline `MAE` deltas in pickups/hour, percentile `95%` intervals. They do not participate in selection or tuning.
    - Band: a quantile-0.9 `GBM` twin is fit with the served recipe and judged by empirical coverage against the `90%` target. Split conformal fits demand-tercile offsets on the first test half (292,295 rows) and reports coverage and mean band height on the second half (292,560 rows).
    - Grid: every panel is reindexed to 265 zones × `8,784` hours with explicit zeros, so lag features are true one-hour steps. Lazy, streaming `Polars` scans operate within the `8 GB` memory budget (peak RSS is not committed).
    - Weather: NOAA GHCN-Daily station USW00094728 (Central Park); a rain day has daily PRCP ≥ 1 mm, broadcast to all 24 hours.
    - Drift: a scheduled observatory scores each published month against the persisted model at a ±`15%` tolerance. A regression opens the response runbook.
    - Examples quoted in this article: demand scale from `reports/figures/hour_borough_heatmap.json` and `zone_demand_map.json`; the Midtown Center and LaGuardia week from `zone_hour_heatmap.json`; per-borough error from `borough_mae.json`; the January 2025 file from `reports/drift/2025-01.json` and `2025-01.dq.json`; green transfer from `reports/green_transfer.json`; the JFK request from `reports/models/serving/meta.json`; the catch-all zones from `reports/models/serving/zones.json`.

    **In plain terms:** Use this forecast for next-hour yellow-taxi staffing in Manhattan and at the airports, keep trips from outside the city on manual watch, and retrain before pointing it at any other fleet. The open question is the band, which slipped below target in the first month the model had never seen.
  figures: []
  metrics_keys: []
key_concepts:
- '**Temporal holdout:** I tune only on a time-ordered slice at the end of the training months, with a one-day gap, and score October to December once, so the headline comes from months no choice was made on.'
- '**Aligned baseline:** the yesterday baseline is rebuilt from timestamps, because the stored lag feature sits 25 hours before the target and made the model look better than it is.'
- '**Serving rule over leaderboard:** the lowest validation score serves, among models with both a mean and an upper-band file, even when another candidate tests better.'
- '**Coverage-calibrated band:** the upper band is judged by how often it contains the real count, overall and group by group, and the outside-NYC bucket that misses is flagged rather than averaged away.'
- '**Retrain, do not transfer:** yellow-trained weights lose to the yesterday rule on green taxis, and the same recipe refit on two months of green history wins on every metric.'
- '**Drift observatory:** a scheduled check scores each new month with the saved model against a ±15% tolerance; replayed months check wiring, and only later months test real drift.'
figure_captions:
  hour_borough_heatmap: Full-year mean pickups per zone by hour and borough. Manhattan peaks at 103.7 pickups/zone-hour at 18:00; the Bronx tops out at 0.73 at 07:00.
  zone_hour_heatmap: Hourly pickups for the 30 zones with the highest volume in the week of 2024-10-07, one row per zone and columns from Monday. Midtown's weekday evening peaks contrast with the airports' afternoon pattern. Hours from Saturday 08:00 onward have no values in this figure.
  zone_demand_map: Full-year mean pickups for the 263 TLC zones with official boundaries. Demand concentrates in Manhattan and at JFK and LaGuardia; the busiest zone, Upper East Side South, averages 213.9 pickups/hour.
  actual_vs_pred_top5: Fourteen test days of actual demand against the tuned scikit-learn GBM (the previously served model) and TemporalNet in the five busiest zones. City-wide, the served LightGBM misses by 4.507 pickups per zone-hour (the plotted GBM by 4.674) against 5.504 for the aligned same hour yesterday and 6.517 for the stored target−25 h lag.
  borough_mae: Test MAE by borough and run, with the stored target−25 h lag in grey. Manhattan's volume drives absolute error; that stored baseline beats every GBM in the Bronx, EWR and Staten Island.
  gbm_vs_nn: Q4 run ladder with timestamp-aligned 24 h and 168 h MAE reference lines. The served LightGBM (teal) removes 11.8% of MAE against aligned same-hour-last-week and 18.1% against same-hour-yesterday (corrected MASE 0.859) and also posts the lowest test MAE (4.507); XGBoost is second at −11.6% and −18.0%. MAPE is secondary because zero and low-demand zone-hours make percentage errors unstable.
  p90_band: City-wide actual demand, GBM mean forecast and p90 upper band over the first 14 test days. Over the full test window, the served LightGBM band covers 90.9% of zone-hours against a 90% target.
  conformal_coverage: 'Left: second-half coverage by calibration-half demand tercile. Right: the overall band-height cost. Overall coverage moves from 91.1% to 90.1%, while mean band height rises from 7.448 to 7.536 pickups (+0.088). Sparse, mid and dense are demand groups, not borough assignments.'
  weather_elasticity: Raw rain-versus-dry pickup ratios on the test window. N/A, Unknown, Queens and Staten Island sit at 0.89–0.93×, Manhattan at 0.97× and EWR at 1.08×; descriptive, not causal.
roadmap:
- status: shipped
  title: Replay the study with one command
  detail: One DVC pipeline rebuilds the 2,327,760-row zone-hour panel.
- status: shipped
  title: Serve the temporal-validation winner
  detail: LightGBM leads both validation (4.557 MAE) and Q4 test (4.507 MAE).
- status: shipped
  title: Measure the upper band's coverage
  detail: Raw p90 covers 90.9% city-wide and 84.7% in no-borough zones.
- status: shipped
  title: Retrain on each taxi service
  detail: Green retraining cuts March MAE from 0.212 to 0.180.
- status: next
  title: Test causal weather and longer horizons
  detail: 'Gate: approve a causal design and multi-hour evaluation contract.'
````

## C. Complete `docs/projects/07-open-data-mobility.md` (ready to port)

````markdown
# 07 · Urban Mobility Demand Intelligence

**Domain:** data engineering + ML · **Data:** NYC TLC yellow-taxi 2024 (41.2M
trips) + NOAA GHCN-Daily weather · **Status:** flagship — complete

> Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC.
>
> **TL;DR:** For fleet planners staging cars an hour ahead across 265 zones, the
> served LightGBM removes 18.1% of the error of the same-hour-yesterday rule,
> short of my 20% target, and gives an upper staffing band that covered 90.9% of
> test zone-hours (84.7% in the outside-NYC bucket).
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility)

At the evening peak, the average Manhattan taxi zone sees more than a hundred
pickups an hour. In the Bronx, the busiest hour of the day averages fewer than
one per zone. A dispatcher staging cars an hour ahead must plan for both, and the
usual rule is simple: expect what happened at this hour yesterday.

I built a forecast to beat that rule in every city taxi zone. It counts each
yellow-taxi pickup by zone and hour, adds Central Park weather, and trains a tree
model (LightGBM) to predict the next hour, plus an upper band to staff to. On
October to December, months no tuning step ever saw, it beats the rule by 18.1%,
short of the 20% I set before training. The band is on target everywhere except
for pickups recorded outside New York City.

The map shows why one city-wide number cannot describe every zone: demand piles
up in Manhattan and at the airports, and most zones barely register.

![Zone-hour pickup demand concentrates in Midtown/Manhattan cores and the JFK/EWR airports — the busiest zone averages 213.9 pickups/hour across the 265-zone grid.](../assets/projects/07-open-data-mobility/zone_demand_map.png){ width="100%" }

## How it works

The pipeline joins 41.2M 2024 NYC yellow-taxi trips with NOAA GHCN-Daily weather
from the Central Park station. Lazy, streaming Polars runs within an 8 GB memory
budget (peak RSS is not committed), and every monthly file passes data-quality
gates before it joins the panel. Weather is daily, so each day's values are
copied to all 24 hours, and a day counts as rainy at 1 mm or more of
precipitation.

The zone table maps trips to 263 zones with official boundaries plus two
catch-alls: borough "Unknown", and borough "N/A" with zone "Outside of NYC". I
keep both as their own rows, because assigning them to the nearest real zone
would invent demand. The panel is then reindexed to a complete grid of 265 zones
× 8,784 hours (2,327,760 rows) with explicit zeros, so every lag feature points at
the hour it names.

Time decides every split. Models train on January to September 2024 and are
scored once on October to December. Tuning and model choice use time-ordered
validation on the last ~20% of the training hours (all 265 zones), with a
24-hour gap before it, so the Q4 test window stays out of model selection. Each
forecast is issued one hour before its target hour begins; `lag_1` is the latest
completed hour at issue time.

The served model is the lowest validation MAE among models whose mean and p90
artifacts both exist. The holdout has no vote.

## Acceptance gates

- Cut MAE at least 20% below same-hour-yesterday on the frozen Q4 holdout.
- Reach 90% p90 coverage within about two percentage points overall, while
  reporting the separate no-borough exception and demand-group coverage.
- Keep the full pipeline under 8 GB RAM and reproducible with one command.
- Select on time-ordered validation (last ~20% of training hours across all 265
  zones, with a 24-hour gap before it) only; a better test score cannot promote
  a challenger after the freeze.

The first gate is not met. Against the correctly aligned same-hour-yesterday
baseline, the served model's reduction is 18.1%. The original comparison used a
stored lag that sits 25 hours before the target, against which the same model
looked 30.9% better; that comparison is kept in the run table and under
Development history, and it does not count toward the gate.

## Key results (temporal holdout Oct–Dec 2024, 584,855 zone-hours)

The forecast beats the dispatcher's rule, but by less than I promised. The served
`gbm_lgbm_tuned` misses by 4.507 pickups per zone-hour, and by 4.506 against
5.504 for aligned same-hour-yesterday on 584,590 paired rows: 18.1% less error,
with a paired ΔMAE of −0.997 (seven-day-block 95% CI [−1.399, −0.525],
zone-cluster CI [−1.417, −0.626]). Corrected MASE is 0.859 using the aligned
in-sample 24 h scale of 5.243 pickups/hour. Three behaviours sit behind that
average.

- **It wins where the volume is.** In Manhattan, per-borough MAE falls from
  20.85 for the stored target−25 h lag to 13.71. In the Bronx, EWR and Staten
  Island, where most hours have no pickups, the stored lag beats every GBM arm:
  on Staten Island it misses by 0.02 pickups/hour against 0.18 for the served
  model.
- **The band holds across the city, except outside it.** The served LightGBM p90
  band covers **90.9%** of outcomes overall against a 90% target. The N/A
  **no-borough** bucket (zone "Outside of NYC") under-covers at 84.7% and goes to
  manual watch; it is flagged separately from the demand-sparse conformal
  tercile, because those are different groupings.
- **It held up on the first unseen month.** January 2025 scored MAE 4.441, −1.5%
  against the pinned 4.507 and within the ±15% tolerance, but its band covered
  87.7% (see Drift observatory).

The comparison with last week is weaker. Against timestamp-aligned
same-hour-last-week (5.107 MAE), the served model removes 11.8% of error, but the
seven-day-block CI `[−1.321, 0.038]` includes zero, while the zone-cluster CI
`[−0.837, −0.379]` excludes it. I do not claim that gain.

The run table keeps current MAE, RMSE and MAPE for every run. Its last two
columns are legacy: MASE on the target−25 h scale and ΔMAE against the stored
target−25 h lag.

| run | MAE | RMSE | MAPE | legacy MASE (25 h scale) | ΔMAE vs stored 25 h lag |
|---|---|---|---|---|---|
| naive lag-24 (stored target−25 h lag) | 6.517 | 23.367 | 89.4% | 1.063 | — |
| GBM mean | 4.626 | 15.140 | 61.4% | 0.755 | −29.0% |
| GBM tuned (30 Optuna trials) | 4.674 | 15.190 | 61.4% | 0.762 | −28.3% |
| GBM xgb tuned (15 trials) | 4.515 | 14.932 | 58.5% | 0.736 | −30.7% |
| **GBM lgbm tuned (15 trials) ← served & best test MAE** | **4.507** | **14.507** | **60.7%** | **0.735** | **−30.9%** |
| TemporalNet (torch, log1p target) | 6.131 | 21.473 | 63.3% | 1.000 | −5.9% |
| TemporalNet tuned (10 trials) | 6.431 | 26.103 | 63.1% | 1.049 | −1.3% |

The TemporalNet ΔMAE values above are only against the stored 25 h lag. Both
TemporalNet arms trail the aligned 24 h baseline (`6.131` and `6.431` vs `5.504`
MAE). This comparison crosses row sets: model scores use 584,855 holdout rows,
while aligned baselines use 584,590 inner-joined rows.

`analysis.aligned_seasonal_naive` adds correctly aligned 24 h and 168 h MAEs of
5.504 and 5.107, respectively, on 584,590 paired rows. Against aligned 168 h,
the served LightGBM reduces MAE by 11.8%, xGB by 11.6%, and `gbm_tuned` by
8.5%; against aligned 24 h, the reductions are 18.1%, 18.0%, and 15.1%.

The aligned `paired_intervals` block applies the frozen-prediction protocol
(2,000 resamples, seed 42, circular seven-day blocks or 265 whole-zone clusters)
to the tuned tree models and baselines. Negative ΔMAE favors the challenger.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| served LightGBM versus aligned 24 h | −0.997 | [−1.399, −0.525] | [−1.417, −0.626] |
| xGB versus aligned 24 h | −0.989 | [−1.414, −0.499] | [−1.393, −0.633] |
| GBM tuned versus aligned 24 h | −0.830 | [−1.227, −0.370] | [−1.213, −0.488] |
| served LightGBM versus aligned 168 h | −0.600 | [−1.321, 0.038] | [−0.837, −0.379] |
| xGB versus aligned 168 h | −0.592 | [−1.297, 0.030] | [−0.810, −0.392] |
| GBM tuned versus aligned 168 h | −0.433 | [−1.163, 0.218] | [−0.632, −0.243] |

All 24 h intervals exclude zero under both protocols. All 168 h day-block
intervals include zero, while their zone-cluster intervals exclude it.

The run ladder shows every model against both aligned baselines; the served
model is also the best on test, though the serving rule would have picked it
regardless.

![Q4 run ladder with timestamp-aligned 24 h and 168 h MAE reference lines. Validation-selected LightGBM (teal) removes 11.8% of forecast error vs aligned same-hour-last-week and 18.1% vs same-hour-yesterday and also posts the lowest Q4 test MAE (4.507).](../assets/projects/07-open-data-mobility/gbm_vs_nn.png){ width="100%" }

Per-borough GBM MAE peaks in Manhattan where volume peaks. Permutation importance
(computed on `gbm_tuned` rather than served `gbm_lgbm_tuned` so the torch-enabled
evaluation process stays separate from LightGBM's OpenMP runtime on macOS; both
arms share the same 11 features) ranks `lag_168` first (3.59 mean MAE increase),
then `lag_1` (3.38) and `lag_24` (2.38); weather adds approximately zero to point
MAE. Split conformal offsets fit on the first test half move second-half coverage
from 91.1% to 90.1% (sparse 95.3% → 90.2%, mid 88.3% → 89.9%, dense 89.6% →
90.3%) for +0.088 pickups of mean band height; the served bundle keeps the raw
quantile band.

The weather chart compares mean pickups in hours on rain days with dry days:
N/A 0.89×, Unknown 0.90×, Queens 0.92×, Staten Island 0.93×, Manhattan 0.97×,
Brooklyn 1.01×, Bronx 1.03× and EWR 1.08×. Per-group sample counts are not
committed. The ratios have no hour-of-week normalization and describe
associations only, not weather effects.

![Raw rain-versus-dry mean-pickup ratios on the test window; these descriptive associations are not causal weather effects](../assets/projects/07-open-data-mobility/weather_elasticity.png){ width="100%" }

## Model selection

Three tree models finished within 0.04 of each other on time-ordered validation
(all 265 zones, `2024-09-15 06:00` to `2024-09-30 23:00`, with a 24-hour gap
after `2024-09-14 05:00`): `gbm_lgbm_tuned` scores **4.557** HPO `best_val_mae`
at 15 trials vs `gbm_xgb_tuned` **4.572** at 15 trials and `gbm_tuned` **4.595**
at 30 trials (used by `select_serving_arm`). Paired validation intervals
(`reports/validation_paired_intervals.json`, 265 zones, 16 one-day blocks,
computed from refits of the frozen `best_params` at `seed=42`: `refit_val_mae`
4.556 LightGBM, 4.579 XGBoost, 4.644 `gbm_tuned`) show `gbm_lgbm_tuned` beats
`gbm_tuned` under both protocols (`gbm_tuned` minus LightGBM ΔMAE +0.088,
1-day-block CI [0.027, 0.144], zone-cluster CI [0.010, 0.176]), while
`gbm_tuned` minus XGBoost (ΔMAE +0.065) crosses zero on 1-day blocks
([−0.008, 0.148]) and excludes zero on zone clusters ([0.001, 0.127]); the
LightGBM edge over XGBoost (ΔMAE −0.022) crosses zero under both
([−0.062, 0.028] and [−0.077, 0.025]). `gbm_lgbm_tuned` also achieves the lowest
Q4 test MAE (`4.507` vs `4.515` for `gbm_xgb_tuned` and `4.674` for
`gbm_tuned`), but the serving rule decides on validation alone. The challengers
run in a torch-free subprocess because their OpenMP runtime conflicts with torch
on macOS.

## Drift observatory

Monitoring is running software, not just a runbook: the scheduled
`.github/workflows/drift-observatory.yml` workflow scores each newly published
TLC month against the persisted serving model with training-identical
features, no retraining (mechanics, exit codes, and response steps:
[project README](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility)
and [drift-response runbook](../runbooks/drift-response.md)). The pinned
baseline derives dynamically from `reports/models/serving/meta.json`
(`gbm_lgbm_tuned`, pinned Q4 MAE `4.507`). Three months scored: 2024-11 at MAE
**4.908** (**+8.9%**, p90 91.0%) and 2024-12 at MAE **4.776** (**+6.0%**, p90
91.5%) from the local snapshot, and the first genuinely unseen month
**2025-01**, fetched live through the checksum machinery (3,330,979 rows after
data-quality checks), at MAE **4.441** vs pinned 4.507 (**−1.5%**, within
tolerance), MAPE 60.2%, ΔMAE vs stored 25 h lag −34.7%, p90 coverage 87.7%
(slight under-cover vs the 90% target). No month has regressed through 2025-01,
so the alarm path remains unwalked only because no scored month exceeded
tolerance. Reports accumulate in `reports/drift/`.

## Cross-service transfer (green taxi)

Yellow-trained weights transfer mixed: they lose green-taxi MAE to green
persistence (0.309 vs 0.212) but win RMSE (−17%) and MAPE (−18.9%). The control
arm settles why — a GBM retrained on green's own two months of history
(`gbm_green_retrained`, 337k zone-hours) beats green persistence on **all
three** metrics (MAE 0.180 vs 0.212, RMSE 0.688 vs 1.100, MAPE 66.4% vs
81.8%): the gap is a service-distribution difference with a measured fix, so
budget a per-service retraining run before extending to a new vehicle class.

Per-service retraining is productionized: the green model is fit on
all **534,240** curated green zone-hours with the measured control recipe
(default GBM family on the service's own history + quantile-0.9 p90 twin) and
persisted as `gbm_green_served` under `reports/models/serving/green/` in the
identical three-file contract, indexed by a typed `services.json` registry
(`yellow` root, `green` subdir). The showcase API forecast endpoint routes it:
`service` is an optional request field (default `"yellow"`, response echoes
the selected service; unknown service → 422), verified by deterministic API
tests against the committed bundles.

## Serving

The served `gbm_lgbm_tuned` pair is persisted per `SERVING.md`; the showcase API
forecast endpoint is verified live (JFK zone 132 → 216.710 point / 263.405 p90),
for both the yellow bundle and the per-service green bundle above.

## Development history

The numbers in this section come from superseded configurations, an earlier
baseline and an earlier served model. Their denominators and baselines differ
from the final results above, so do not combine them with those results.

### The zone-sorted validation split

Before 2026-12, validation split zones rather than time (fixed; earlier selection
margins are superseded). The training table was sorted by `(zone_id, ts)`, and
the "most recent" HPO cap (`tail(500_000)`) therefore kept zones 187–265 only (79
of 265) over the full nine training months; every validation row had a timestamp
at or before the last fit timestamp. The fix (commit `20501844`) sorts by
`(ts, zone_id)` and splits on unique timestamps in `_temporal_val_split_ts`, with
`tests/test_model.py::test_temporal_val_split_ts_multi_zone` checking the split
on a shuffled multi-zone panel. The Q4 test cutoff was always a clean date cut,
so the defect reached the test headline only through tuning and selection. Under
the old split `gbm_tuned` won validation and served; after retuning on the
corrected split, `gbm_lgbm_tuned` won and replaced it under the unchanged
validation-MAE rule.

### The original baseline (stored target−25 h lag)

Four predeclared post-freeze comparisons quantify uncertainty without changing
serving selection. For challenger-minus-baseline MAE, negative values favor the
challenger; 2,000 resamples use circular seven-day blocks or whole-zone clusters.
Here naive is the stored target−25 h lag, not the corrected 24 h baseline.

| Comparison | Point ΔMAE | Seven-day block 95% CI | Zone-cluster 95% CI |
|---|---:|---:|---:|
| GBM tuned versus naive | −1.843 | [−2.304, −1.298] | [−2.456, −1.276] |
| xGB versus naive | −2.003 | [−2.495, −1.435] | [−2.657, −1.402] |
| served LightGBM versus naive | −2.011 | [−2.478, −1.460] | [−2.675, −1.392] |
| xGB versus GBM tuned | −0.159 | [−0.207, −0.109] | [−0.225, −0.103] |

### Drift against the previously served model

Before the serving switch, the observatory pinned `gbm_tuned` at Q4 MAE 4.676:
2024-11 scored 5.059 (+8.2%), 2024-12 scored 5.046 (+7.9%), and 2025-01 scored 4.442
(−5.0%, MAPE 59.6%, ΔMAE vs the stored lag −34.6%, p90 coverage 87.4%). The
current figures are in Drift observatory above.

## Limits

- The served model's 18.1% reduction against aligned same-hour-yesterday
  (paired ΔMAE −0.997, seven-day-block CI [−1.399, −0.525]) does not meet the
  original 20% accuracy gate; the −30.9% in the run table is against the stored
  target−25 h lag.
- Against aligned same-hour-last-week (168 h), the 11.8% MAE reduction sits within seven-day-block bootstrap noise (CI `[−1.321, 0.038]`), though zone-cluster intervals exclude zero (`[−0.837, −0.379]`).
- The stored target−25 h lag beats every GBM arm in the Bronx, EWR and Staten
  Island on per-borough MAE; Manhattan volume dominates absolute error.
- The N/A no-borough bucket (zone "Outside of NYC") under-covers at 84.7% and
  goes to manual watch; it is distinct from the demand-sparse conformal tercile.
- The conformal offsets are fit on the first test half, so the adjusted band is
  an evaluation adjustment, not selection evidence; the serving bundle keeps the
  raw quantile p90.
- 2025-01 is the only unseen drift month (MAE within tolerance, p90 coverage
  87.7%); 2024-11 and 2024-12 replay test months and verify wiring only.
- Before 2026-12, validation split zones rather than time (fixed; see
  Development history).
- Weather evidence is association only: raw rain/dry ratios with no hour-of-week
  normalization. Causal weather claims and longer-horizon forecasts need a
  different study contract.
- Scope is one city, one vehicle class for the headline, one year and one hour
  ahead. Peak RSS is not committed (pipeline targets an 8 GB memory budget).
- [Chronos-2](https://arxiv.org/abs/2510.15821) (Ansari et al., 2025) supports
  zero-shot univariate, multivariate, and covariate-informed forecasting. Its
  covariate support makes a future same-holdout arm with the weather features a
  relevant comparison, but no Chronos-2 arm was run here. Published NYC-taxi
  graph models such as [Forecaster](https://arxiv.org/abs/1909.04019) and
  [DMVST-VGNN](https://arxiv.org/abs/2007.15189) use different spatial grids and
  experimental protocols. Without matching this study's 265-zone grid, one-hour
  horizon, Q4-2024 split, and paired-row MAE, their published errors are not
  comparable. This lag-and-weather GBM study establishes no ranking against
  either model family.

## Where things live

- Code + design: [projects/07-open-data-mobility](https://github.com/amm-ds/portfolio/tree/main/projects/07-open-data-mobility) — pipeline `mobility download|validate|join|features|tune|train-baselines|train-nn|evaluate|aligned-naive|dashboard|dq-report|all`, DVC stages in `dvc.yaml`
- Dataset cards: [NYC TLC](../data-registry/nyc-tlc.md) · [NOAA GHCN](../data-registry/noaa-ghcn.md)

## Data attribution

- **NYC TLC Trip Records** — NYC TLC terms of use; free, anonymous download.
  Monthly yellow-taxi Parquet, snapshot 2026-10-12, checksum-pinned.
- **NOAA GHCN-Daily** (station USW00094728, Central Park) — public domain
  (US Government work).

Both are downloaded by the pipeline itself; nothing raw is committed to git
(DVC tracks the derived data products).
````

## D. Containment edits outside the two files

Exact new `short_version` (270 characters, ≤ 280):

```text
Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC.
```

1. **Root `README.md`**, Projects table row 07 (`README.md:56`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: lazy Polars ETL, zone-demand forecasting, weather elasticity, choropleths |` unchanged.
2. **`docs/projects/index.md`**, row 07 (`docs/projects/index.md:19`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave `<br>Pinned: …` untouched (see A10).
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

The project README (`projects/07-open-data-mobility/README.md`) is the `check_headline_numbers.py` "README.md" surface for 07. It is not edited, and it already carries all nine protected strings.

## E. Self-check, scratch lint and truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | A scene with a contrast, Manhattan's evening peak against a Bronx zone's busiest hour, and then the dispatcher's question. No digits in the first paragraph. The first sentence carries no number. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: the zone-sorted split (failure → time-sorted split → zones 187–265 → served model changed); the serving rule (three trees within 0.04 → fixed rule in code → paired intervals → code); what did not help. `evaluation`: the stale baseline (30.9% → rebuilt from timestamps → 18.1%) and five more threats, each with its control. `conclusions` leads with green transfer as failure → fix → evidence → advice. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: the Jan 2025 file and the "Outside of NYC" zone (the overnight-gap case is labelled "As an illustration"). `eda`: Upper East Side South, Midtown Center on Thu 10 Oct, LaGuardia. `training`: zones 187–265 and the three validation scores. `evaluation`: the stale lag and the demand thirds. `results`: Staten Island, JFK and Jan 2025. `conclusions`: green March 2024. Every source is named in Protocol. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | A scripted per-paragraph count finds exactly two paragraphs over 4: the headline paragraphs in `background` (8 tokens) and `results` (8), which the guide allows. Every other narrative paragraph holds 4 or fewer. |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | Target missed: fully in `results` and Limits, with short mentions in `background` and `objectives` (the contract beat). Last-week gain: fully in `results` and Limits, with a pointer in `evaluation` ("as the results show"). Outside-NYC band: fully in `results` and Limits, with a pointer in `data`. Conformal offsets being test-derived: `evaluation`, where it bites, and Limits. The validation history: `training` and Limits. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | `background`: beats the rule, by less than aimed; band trustworthy except outside the city. `data`: one public table, awkward trips kept in view. `results`: staff to it in Manhattan and the airports, manual watch for outside-NYC. `conclusions`: use, watch, retrain, and the open question about band coverage. All cards have 0 numbers, no intervals and no run codes. |
| 7 | Every number accounted for | **Pass** | E.3: one numeric token and five code spans from the old `story.yaml` are absent, each with a disposition. The docs page loses no numeric token and no code span. All 23 table rows and all 3 image lines are byte-identical. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as a scratch `story.yaml` under `$SCRATCH/proj/07-open-data-mobility/`, outside the repo:

- `uv run python scripts/lint_story_language.py --projects-root $SCRATCH/proj`: **0 errors, 0 warnings.** That includes numeric density (all sections ≤ 4 per 100 prose words), `bold-openers` (0), `plural-voice` (0), `card-numbers` (0 per card) and `long-sentence` (the longest narrative sentence is 44 words, in `data`).
- `portfolio_core.story.load_story` on the scratch copy: **schema valid**, `short_version` 270 characters.
- `roadmap` diffed against the current file: **byte-identical**.
- `check_short_copy.docs_opening_blockquote(...).contains(short_version)` on §C: **passes**.
- Protected strings (`check_headline_numbers.py` `_m07` and `_m07_paired`, surfaces `story.yaml` and the project `README.md`). Counts are given as story / docs:

  | String | Story | Docs |
  |---|---:|---:|
  | `4.507` | 14 | 8 |
  | `5.504` | 9 | 3 |
  | `18.1` | 13 | 8 |
  | `−0.997` | 4 | 3 |
  | `−1.399` | 5 | 3 |
  | `−0.525` | 5 | 3 |
  | `−1.417` | 3 | 2 |
  | `−0.626` | 3 | 2 |
  | `90.9` | 8 | 3 |

  All minus signs are U+2212. The project README is unchanged and already passes (`check_headline_numbers.py --check`: 25 claims, 0 findings on `main`).
- Diagram fences: `07-mobility-pipeline` (background) and `auto-07-open-data-mobility-1` (objectives), both registered. Figures: all 9 caption keys are used exactly once, with at most 3 per section.
- No "we", "our", "us", "the owner" or "the author" in either file. The docs page's only hit is "US Government work" in the attribution.

Not run, because they need the real files in place: `gen_story_short.py --check`, `check_docs.py`, `mkdocs build --strict`, `npm test` / `npm run build`. Those are Kimi's port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`[−-+]?\d[\d,]*(\.\d+)?`) and every backticked span from the current `story.yaml` and the current docs page, then searched for each in the new file, sign-insensitively and then with exact signs.

**`story.yaml`: numeric tokens absent (1).**

| Old token | Disposition |
|---|---|
| `5.11` (old card and background, "5.11 MAE") | Formatting variant: `5.107` is kept in the results table, Limits and Exact numbers |

**`story.yaml`: code spans absent (5); the value is kept in each case.**

| Old span | Disposition |
|---|---|
| `` `265 ×` `` | Formatting variant: "265 zones × `8,784` hours" (Protocol) and "265 zones by 8,784 hours" (`data`) |
| `` `NYC TLC` `` | De-backticked, because it is not code: "NYC Taxi and Limousine Commission" (`data`), "TLC zones" (caption) |
| `` `Parquet` `` | De-backticked and generalised to "monthly files" in `data`. The format is still named on the docs page ("Monthly yellow-taxi Parquet") and in the project README |
| `` `evaluate` `` | Formatting: "the evaluation process" (`training`); `evaluate` is still in the docs "Where things live" command list |

**Docs page:** 0 numeric tokens and 0 code spans absent. All 23 table rows and all 3 image lines are byte-identical, checked by script.

**Claims changed on purpose:**
- the drift record moved to the committed `gbm_lgbm_tuned` values; the old `gbm_tuned` values were relabelled as superseded (A2);
- the docs 2025-01 MAPE went from 59.6% to 60.2% (A2);
- "no-borough zones" or "unmapped zones" became "pickups recorded outside New York City" in prose (A3);
- `zone_hour_heatmap` caption: "run Monday through Sunday" became "columns from Monday", plus the missing-hours note (A6);
- `actual_vs_pred_top5` caption now names the plotted model (A6);
- "flatter airport demand" became "the airports' afternoon pattern", because JFK peaks at 578 on Monday afternoon and is not flat;
- `short_version` dropped "11.8% vs last-week (within 7-day-block noise, CI [−1.321, 0.038])" (still in `results`, Limits and tables) and added "my target was 20%" (OQ3, approved);
- removed: 7 "Next, … (X →)" transitions, 8 or more dictionary sentences, and 5 diagram tours;
- the conclusions headings "Results summary" and "What the experiment taught" became `## What I would reuse`, and `## Measured alternatives` was added.

**Values added from committed artifacts:** see A8.

**Diagram fences:**
- kept `07-mobility-pipeline` (B0.3-refreshed; one stale fact flagged in A5) and `auto-07-open-data-mobility-1` (labels verified);
- removed `auto-07-open-data-mobility-3` (F-07d) and `auto-07-open-data-mobility-2` (redundant, A4).

The spec files stay registered, because `mermaid-to-flow.mjs` does not prune them, so `check_diagram_fences.py` is unaffected.
