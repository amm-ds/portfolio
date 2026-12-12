# Batch 3 · 12 (`12-tabular-ml-lifecycle`): Draft v1

Date: 2026-12-12
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§4 Batch 3 → 12; §6 F-12a, F-12b, F-13d), the `01-rag-agent` and `07-open-data-mobility` exemplars, and the committed artifacts under `projects/12-tabular-ml-lifecycle/` (`reports/metrics.json`, `reports/sensitivity_pruning_lags.json`, `reports/evaluation_metadata.json`, `reports/train_runs.json`, `reports/results.md`, `reports/dq_report.md`, `reports/figures/*.json`, `data/feature_selection.json`, `src/tabular_ml_lifecycle/features.py`, `tests/test_sensitivity.py`, `DESIGN.md`, `README.md`), plus `scripts/check_headline_numbers.py` (`_m12`) and `apps/showcase-web/src/diagrams/lifecyclePipeline.ts` (B0.3 v2 version).

## How to read and mark up this draft

- **§A** lists the fact flags and judgment calls. A1 (outside-reference correction), A2 (runtime correction) and A3 (diagram split counts) matter most.
- **§B** is the complete replacement for `projects/12-tabular-ml-lifecycle/story.yaml`. `roadmap` is copied byte for byte.
- **§C** is the complete replacement for `docs/projects/12-tabular-ml-lifecycle.md`.
- **§D** gives the exact `short_version` for the two containment edits.
- **§E** has the rubric self-check, the scratch lint result and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser, which counts backticked words. "Prose only" leaves out table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) it carries |
|---|---:|---:|---|---|
| `background` | 216 / 220 cap | 216 | Failure: the two quiet bugs | The October 2012 hole: "one hour ago" reading a day and a half back |
| `objectives` | 432 | 341 | The naive approach (weak baseline + pick on test) and how it fails | The target-vs-result table |
| `data` | 370 | 329 | What the data is | The 36-hour October 2012 hole; 250 / 43 rows dropped and 28 test lag values filled; windows before and after the rule |
| `eda` | 267 | 267 | Surprise: the chart that looked wrong (season codes one season early) | UCI "spring" = 21 Dec–20 Mar; 8 a.m. and 5–6 p.m. peaks; r = 0.99 temperature pair |
| `training` | 583 | 583 | Failure: "The lag bug was one line long." | The lag excerpt (old branch's own "k steps" comment); MI 0.161 vs 0.153; the ladder; 25.43 → 27.16 and 25.37 → 23.76 |
| `evaluation` | 447 | 341 | A failure of the measurement itself (the floor shared the lag bug) | Floor 83.2 → 73.0, gain 57.8 → 49.2; same-hour-yesterday 64.1 and the 40.3 gain over it |
| `results` | 657 | 592 | Direct answer ("LightGBM wins clearly, against an honest bar.") | 5 p.m. late-December cell (−61); busy-hour bias (+13.7); the 29.5 ablation row never promoted |
| `conclusions` | 1,983 (683 visible, rest collapsed) | — | A lesson led by its story (the one-line bug and the three-hour-gap test) | `test_timestamp_lags_join_on_wall_clock_hours`; the pruning test |
| **Main thread (7 sections)** | **2,972** | | | |

- Old main thread: 2,455 words. New: 2,972 (+21%), about 23% under 01's 3,845. The extra length is the two-bug failure → fix → evidence story in `training` and the threat table in `evaluation`.
- Bold first lines: **0 of 8** (old: 7). `(#sec-…)` links: **0** (old: 7). "We"/"our": **0** (old: "We compare…").
- Inline code spans in main-section prose: **0** (fences and the code excerpt aside). Diagram IDs and figure IDs in prose: **0** (old: `auto-12-tabular-ml-lifecycle-1/-2/-3`, `mi_lollipop`, `ablation_dotplot`, `bootstrap_ci`, `rentals_by_hour_season`, `temp_vs_rentals`, `correlation_heatmap`, `mlp_loss_curves`, `learning_curves`, `model_comparison`, `residual_heatmap`, `residual_vs_fitted`).
- Cards: `background`, `results`, `conclusions` only, each with **0** digits (old: 8 cards, one with 3 digits).
- v1/v2 archaeology: main prose uses "the first run" and "the corrected recipe", never "v1"/"v2". The version story lives in one place per layer: `training` ("Which model the fixes favoured"), the `evaluation` floor paragraph, one Limits bullet, an Exact numbers table, and the docs page's `## Development history`.

## A. Fact flags & notes

**A1. Outside reference corrected: TabPFN-TS (new flag F-12e, non-blocking).** The old copy (story `conclusions`, docs Key results) says TabPFN-TS "reports state-of-the-art covariate-informed forecasting on GIFT-Eval and fev-bench". The current arXiv version (v4, revised 2026-01-26) reports the strongest results on fev-bench's covariate tasks but only competitive univariate results on GIFT-Eval, behind TiRex, Toto-1.0 and Moirai-2; the top-rank GIFT-Eval wording came from v3. New wording on both surfaces: "reports the strongest covariate-informed results on fev-bench and competitive univariate results on GIFT-Eval." TabArena (NeurIPS 2025 D&B) still supports "GBDTs still strong, foundation models leading on small datasets, cross-model ensembles advancing the state of the art", so that sentence is unchanged. Grinsztajn et al. is unchanged. Sources checked 2026-12-12: [TabPFN-TS arXiv 2501.02945](https://arxiv.org/abs/2501.02945), [v4 HTML](https://arxiv.org/html/2501.02945v4), [TabArena arXiv 2506.16791](https://arxiv.org/abs/2506.16791), [TabArena NeurIPS 2025](https://neurips.cc/virtual/2025/poster/121499). The `limits` summary field keeps only the link list, so it needs no change. The project README does not carry the TabPFN-TS claim.

**A2. Evaluate runtime corrected (new flag F-12f, non-blocking).** The old Protocol said "evaluate `18.5 s`". Committed `reports/evaluation_metadata.json` says `runtime.evaluate_s: 14.281`. The new Protocol says `14.3 s`. `train_s` 61.198 matches the old `61.2 s`. No other surface carries 18.5.

**A3. The background diagram's split counts are pre-drop counts (new flag F-12g, recommend a label tweak, non-blocking).** B0.3's `lifecyclePipeline.ts` says "Train 14,523 / validation 1,344 / test 1,344", and `auto-12-tabular-ml-lifecycle-2` says the same. These are the window sizes after the 168-hour warm-up and before the unknown-lag rule (`data/feature_selection.json` `split.n_train` 14,523, `nan_lag_policy` drops 250 train and 43 validation rows). The old story only quoted 14,273 and 1,301, which made the diagram look inconsistent with the prose. The new `data` section reconciles them in a table ("Hours" vs "After the unknown-lag rule"), so no code change is required. Optional label for B0.3 follow-up: "Train 14,523 / validation 1,344 / test 1,344 hours (14,273 / 1,301 / 1,344 after the unknown-lag rule)". Every other `lifecyclePipeline.ts` fact matches `metrics.json` (23.8, 37.1, 73.0, 49.2, [44.4, 54.0], 2,000, r = 0.987, 50 trials), so **F-12a is resolved**.

**A4. Fence decisions.**
- **Kept `12-lifecycle-pipeline`** (`background`, required). Verified against `metrics.json` (A3).
- **Kept `auto-12-tabular-ml-lifecycle-1`** (`objectives`). Labels are version-neutral and true: floor "same hour · last week" → "CI excludes zero?"; "trees + linear (sklearn Pipelines)" → "hand-written PyTorch MLP keeps up?"; both → "residual slices: where still wrong?".
- **Kept `auto-12-tabular-ml-lifecycle-2`** (`data`). Labels true (sha256 gate + twin, 26 DQ checks, split counts per A3, validation for HPO / early stopping / model pick, test scored once). Not redundant with the background spec, which is the whole lifecycle rather than the data path.
- **Dropped `auto-12-tabular-ml-lifecycle-3`** (`evaluation`). It is entirely v1: "MAE(floor) − MAE(served MLP)", "95% CI 52.5 to 63.1", "watch items: positional lags". Guide §9 (01 precedent). The spec file stays registered, so `check_diagram_fences.py` is unaffected. The 52.5 / 63.1 values were never in the old story or docs prose, so the ledger loses nothing.

**A5. F-12b resolved.** New `short_version` (275 characters): no code span, no hard line breaks, leads with the served model and the floor, and ends on the story ("Fixing two lag and pruning bugs is why it, not my neural network, is served."). The "95% CI" is the hourly interval, the primary one.

**A6. F-13d.** The served model is stated as LightGBM at 23.76 test MAE everywhere, and `training` links to project 13 ("why my model-serving API serves LightGBM too"). Project 13's `reports/metrics.json` carries `23.76360139335002` and `family: lightgbm`, so the cross-reference is true today; 13's rewrite should link back.

**A7. Claims verified against committed data, not just copied.**
- "Drifting up to 36 hours after the October 2012 gap": I recomputed positional-shift drift on `data/hour.parquet` (local DVC output) for lags 1, 24 and 168. The maximum is 36.0 hours for all three, and the gap ends at 2012-10-30 13:00, so right after it the positional "one hour ago" reads 37 wall-clock hours back ("a day and a half"). 165 missing hours total. The drift counts per lag are not committed, so the prose quotes only the committed 36.
- UCI season codes: in `hour.parquet`, code 1 ("spring") covers 21 Dec–20 Mar and code 4 ("winter") 23 Sep–20 Dec. `season` is not a model input (`feature_selection.json` `candidates`), which the new `eda` says.
- Peaks (`rentals_by_hour_season.json`): every season peaks at 08h in the morning and 17h in the evening. The full-year means are 461.5 at 17h and 425.5 at 18h, so "5 to 6 p.m." keeps the old "17–18h" claim; the caption says "5 p.m.".
- Residual cells (`residual_heatmap.json`): UCI `spring` 17h −61.2, UCI `winter` 7h +31.8, weather code 3 at 19h −45.2, weather code 2 at 12h +34.5; −61.2 is the deepest red, as the new caption says.
- Test window rows run 2012-11-05 20:00 to 2012-12-31 23:00 (`features_test.parquet`), so "a single stretch of November and December" is accurate.
- The v1 validation tie (`previous_runs.v1.validation_tie_interval`: −0.18, CI [−1.71, +1.21], "the MLP is the served artifact") supports "Before the fixes, the network and LightGBM were level on validation … the protocol served it".
- `sensitivity_pruning_lags.json` flags `significant_95: false` for LightGBM's [−2.98, −0.38] and the floor's [−17.45, −4.04]. That is not a contradiction: `metrics.py:73` defines `significant_95 = lo > 0`, a one-sided "favours the committed run" flag. The new copy says "both shifts exclude zero", which is true of the intervals.

**A8. One old label corrected in passing.** The old `evaluation` called weather code 2 "clear midday hours (w2 at 12h)". In the UCI scheme, code 1 is clear and code 2 is mist/cloud. The repo's dataset card only says "ordinal weather situation", so the new copy avoids naming the codes in prose ("poor weather", "middling weather") and gives the raw codes in Measured alternatives.

**A9. One hypothesis labelled as one.** The late-December over-forecast is explained as "my reading is that it sees a week of absent commuters as an ordinary week. That is a hypothesis, and holiday features are the test." No committed run tests it; the roadmap's `next` item is the test.

**A10. Summary fields.** `headline`, `data_note` and `limits` are optional schema fields that no surface renders (`CaseStudy.tsx`; only 12 and 13 still carry them). I kept all three so the schema footprint does not change. `data_note` is byte-identical. `headline` drops the `` `atemp` `` / `` `previous_runs.v1` `` code spans and states the model switch; it still carries 23.8, 49.2 and 25.43. `limits` drops the v1 sentence (it lives in Limits now). Dropping all three, as 01–11 have, is a fine alternative if you prefer; nothing reads them.

**A11. Code excerpt swapped.** The old `training` excerpt was the MLP checkpoint rule. The new one is the lag join from `features.py:119–127`, because that is the decision the section explains, and the old branch's own comment ("k steps EARLIER") shows the bug. The checkpoint behaviour survives in prose ("restores the best validation epoch rather than the last") and in Measured alternatives (26 epochs run, epoch 16 restored).

**A12. Docs page.** 127 → 167 lines. The 7 table lines (header, separator, 5 candidates) and the 2 PNG lines are byte-identical, each PNG with a one-line lead-in. The blockquote is the new `short_version`; the "Case study source… on GitHub →" line is kept. The opening retells the scene in "I" with no code spans. `**TL;DR:**` becomes the second opening paragraph. A new `## How the pipeline works` heading holds the old untitled pipeline paragraphs. `## Key results` keeps its exact heading text and now opens with the direct answer. The v1→v2 paragraph (old docs:106–112) moves to `## Development history`, which opens with the denominator warning. Limits now mirror the story (4 → 5 bullets; both old bullets' tokens kept). No inbound `#anchor` links point at this page (grep across the repo, excluding `collaboration/`).

**A13. Out of scope, noticed.** The project README still says "v2 fixes two disclosed defects; v1 remains for comparison" and `docs/projects/index.md`'s `Pinned:` tail says "(v1 kept under `previous_runs.v1`)". Both are true; they are left alone. The README is the `check_headline_numbers.py` README surface and already carries `23.8`, `49.2` and `25.43`.

## B. Full `story.yaml`

````yaml
project_id: 12-tabular-ml-lifecycle
headline: The served LightGBM cuts hourly rental forecasting error to 23.8 MAE from 73.0 for the seasonal-naive floor on the
  frozen 8-week test window (gain 49.2; hourly 95% bootstrap CI 44.4-54.0; week-block sensitivity 33.0-63.8, both excluding
  zero). Fixing two lag and pruning bugs moved the served model from the MLP (25.43) to LightGBM.
data_note: Real UCI Bike Sharing hour.csv (17,379 hourly rows, Capital Bikeshare 2011-2012, sha256-pinned) plus a seeded synthetic
  CI twin; time-based split.
limits: Validation made every modeling choice; ablation test scores are post-freeze diagnostics. Hourly errors are serially
  dependent. One city over two years and four seasons. Outside context comes from [Grinsztajn et al. 2022](https://arxiv.org/abs/2207.08815),
  [TabArena](https://arxiv.org/abs/2506.16791), and [TabPFN-TS](https://arxiv.org/abs/2501.02945); no foundation-model
  or cross-model ensemble baseline was run on this series.
short_version: "The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE on a frozen 8-week test window, against 73.0 for repeating last week: a gain of 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why it, not my neural network, is served."
sections:
- id: background
  text_md: |
    My first forecast of hourly bike rentals had two quiet bugs. Its lag features, the counts from an hour, a day and a week earlier, counted rows instead of hours. After a 36-hour hole in the data in October 2012, "one hour ago" read a count from a day and a half earlier. A pruning rule also dropped the better of two near-identical temperature columns.

    I forecast Capital Bikeshare demand in Washington, D.C., against a planner's habit: expect the count from the same hour last week. Fixing both bugs made my neural network worse and the boosted trees (LightGBM) better, so the model I serve changed.

    ```diagram 12-lifecycle-pipeline
    ```

    Every stage replays from one seeded pipeline, and none reads the last eight weeks before they are scored.

    On those eight weeks, scored once, the served LightGBM misses by **23.8** rentals an hour against 73.0 for last week's count. The gain of 49.2 rentals an hour has a 95% interval of 44.4 to 54.0 by hourly resampling; resampling whole days or weeks widens it, but it stays above zero. It is one city over two years.

    **In plain terms:** The tree model cuts the error of repeating last week to about a third, and getting the date arithmetic right decided which model to trust.
  figures: []
- id: objectives
  text_md: |
    The cheapest way to make a forecast look good is to compare it with a rule nobody uses, then keep whichever model scores best on the test weeks. I ruled out both before training anything. The bar is the count from the same hour last week, the seasonal naive floor, because it already carries the daily and weekly rhythm a planner leans on. The model is chosen on a separate validation window that ends where the test weeks begin.

    ```diagram auto-12-tabular-ml-lifecycle-1
    ```

    Both questions in the diagram, whether a model clears the floor and whether the hand-written network keeps up with the trees, lead to the same last check: where the forecast is still wrong.

    **Beat the floor by more than noise.** The score is mean absolute error (MAE), the average miss in rentals per hour. A lower MAE alone is not enough, because a few unusual weeks can flatter any model. The gain over the floor needs a paired bootstrap interval that excludes zero, with both models scored on exactly the same resampled hours.

    **Choose on validation, score the test weeks once.** Hyperparameter search, early stopping and the choice of model all read the eight weeks before the test window. The final eight weeks give each candidate one score. Anything scored on them later, such as the regularization ablation, is a diagnostic and never picks a winner.

    **Make every model earn its place.** The ladder climbs from the floor through a linear model (ridge) and a random forest to tuned LightGBM and a small neural network, a multilayer perceptron (MLP) whose training loop I wrote by hand. A more complex model has to beat the simpler ones on validation, or it adds nothing.

    **Show where it is wrong.** An average hides structure, so the served model's errors are mapped by hour, season and weather. A planner needs to know which hours not to trust.

    **Make it repeatable.** Every run uses one fixed seed, LightGBM runs deterministically on one thread, and the network shuffles with a seeded generator, so a rerun reproduces each score.

    | Target | Threshold | Result on the frozen test window |
    |---|---|---|
    | Gain over the seasonal naive floor | 95% interval excludes zero | 49.2 rentals/hour, hourly interval 44.4 to 54.0; day and week blocks also exclude zero |
    | Model choice | validation only | LightGBM at 31.9 validation MAE, against 35.1 for the MLP |
    | Test window | one score per candidate | 1,344 hours; ablation scores labelled post-freeze diagnostics |
    | Error map | by hour, season and weather | late-December evenings over-forecast; busy hours under-forecast |
    | Repeatability | fixed seed | seed 42 for data, splits, search and every model |
  figures: []
- id: data
  text_md: |
    The data is the University of California, Irvine (UCI) Bike Sharing series: 17,379 hourly rows from Capital Bikeshare in Washington, D.C., across 2011 and 2012. Each row holds the hour's rental count, the calendar and the weather. The download is pinned by checksum, and the [dataset card](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/) records its source and terms. A seeded synthetic twin with the same columns lets the automated tests run the whole pipeline without network access.

    ```diagram auto-12-tabular-ml-lifecycle-2
    ```

    The real file and the twin pass through the same checks before the split, so the tests exercise the exact path the real data takes.

    Two columns had to go first. The counts of casual and registered riders sum exactly to the target, so a model given them would be reading the answer. Both are dropped when the file loads.

    The harder property is that the series has holes. Of the hours in the two years, 165 are missing, most of them early in the first year, plus one 36-hour hole at the end of October 2012 that falls inside the validation window. Twenty-six data-quality checks run before any model and cap missing hours at 2% of rows, so the series passes. A gap check says nothing about what a lag feature does with a gap, though, and that is where the first bug lived.

    The corrected rule is simple. A lag reads the count at exactly its hour, and if that hour is missing, the lag is unknown. Rows with an unknown lag leave the training and validation windows, 250 and 43 rows respectively. The test window keeps every hour, and its 28 unknown lag values are filled with the training median, so every model is scored on identical hours.

    Time decides every split. The final eight weeks are the test window, the eight before them are validation, and everything earlier is training, after a one-week warm-up that gives each row its weekly lag. The table shows each window before and after the unknown-lag rule.

    | Window | Hours | After the unknown-lag rule | Used for |
    |---|---:|---:|---|
    | Training | 14,523 | 14,273 | fitting and feature selection |
    | Validation | 1,344 | 1,301 | tuning, early stopping and model choice |
    | Test | 1,344 | 1,344 (28 lag values filled) | one score per candidate |
  figures: []
- id: eda
  text_md: |
    The first chart I made looked wrong. Average rentals by hour, one panel per season, showed spring as the quietest season and winter peaking almost as high as summer. The dates explain it: the dataset's season codes run one season early. Its "spring" covers 21 December to 20 March, and its "winter" covers 23 September to 20 December.

    The model never uses the season code, because the month already enters as a feature, but the error maps do. Every season name in this article therefore carries the dataset's meaning, and the late-December test days fall under "spring".

    Every panel shows the same commuter shape: a morning peak at 8 a.m. and an evening peak at 5 to 6 p.m. That rhythm is why the hour enters as a point on a circle, so that 11 p.m. sits next to midnight, and why the lags look back exactly one hour, one day and one week.

    Temperature matters, but it cannot stand in for the calendar: at the same temperature, demand differs from one season to the next. Two temperature columns are near-duplicates, though. The measured temperature and the feels-like temperature correlate at r = 0.99, so the pruning rule had to drop one of them, and it dropped the wrong one.

    Scale chose the metric. Counts fall to a handful of rentals in the small hours, where a percentage error explodes, so the headline is MAE in rentals per hour. Percentage error (MAPE) is reported with its denominator floored at one rental, and root mean squared error (RMSE), which punishes large misses more, is secondary.
  figures: [rentals_by_hour_season, temp_vs_rentals, correlation_heatmap]
- id: training
  text_md: |
    The lag bug was one line long. The first version built "the count h hours ago" by shifting the column h rows, which is correct only when no hour is missing, and in this series 165 are. Any row whose look-back window spans a gap reads too far back. After the October 2012 hole the drift reaches 36 hours.

    ### Lags that count hours, not rows

    The fix joins each lag on its timestamp, so a missing hour gives an unknown value instead of borrowing an earlier row. The excerpt shows both versions. The old branch's own comment gives the bug away: it shifts by k steps, and a step is a row, not an hour.

    ```python
    if lag_mode == "timestamp":
        by_ts = out.set_index(TIMESTAMP_COL)[TARGET_COL]  # unique per the DQ gate
        for lag in lag_hours:
            wanted = out[TIMESTAMP_COL] - pd.to_timedelta(lag, unit="h")
            out[f"cnt_lag_{lag}h"] = wanted.map(by_ts)  # NaN for missing hours
    else:
        for lag in lag_hours:
            # shift(k) aligns the count from k steps EARLIER with row t — past only.
            out[f"cnt_lag_{lag}h"] = out[TARGET_COL].shift(lag)
    ```

    Excerpt from [features.py](https://github.com/amm-ds/portfolio/blob/main/projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/features.py).

    ### Keeping the more informative twin

    The second bug was a flipped comparison. Mutual information, a measure of how much a feature reveals about the target, ranks feels-like temperature slightly above measured temperature, 0.161 against 0.153. The rule was meant to keep the higher-scoring member of a correlated pair and dropped it instead. The corrected rule keeps feels-like temperature.

    A second method could not settle the pair. Permutation importance, the rise in validation error when one feature is shuffled, credits measured temperature with about three rentals and feels-like temperature with slightly less than nothing. That is typical of near-duplicates: shuffle one copy and the model still has the other. The two methods agree on what matters most. The week-ago, hour-ago and day-ago counts rank first under both, followed by the hour of day, and fifteen of the sixteen candidate features enter the ladder.

    ### The ladder

    Each rung has to beat the one below it on validation. Repeating last week scores 62.4 there, ridge 56.6 and a random forest 36.2. LightGBM, tuned by a time-boxed Optuna search, reaches 31.9.

    The network is the rung I wrote by hand. It feeds the hour through a small learned embedding beside the standardized numeric features, trains with a Huber loss that softens very large errors, and uses dropout, weight decay and early stopping against overfitting. Early stopping restores the best validation epoch rather than the last: the run stopped ten epochs after its best one and went back to it, at 35.1.

    Training error keeps falling to about 21 while validation error stalls, the gap the regularization controls exist to close. The learning curves cannot answer the opposite question, whether more rows would help, because both models' curves turn non-monotone at the full training set.

    ### Which model the fixes favoured

    Before the fixes, the network and LightGBM were level on validation, separated by a fraction of a rental and well inside the noise. The network led, so the protocol served it, and on the test weeks it scored 25.43.

    Rerun on the corrected recipe with everything else unchanged, the two moved in opposite directions. LightGBM's test error fell from 25.37 to 23.76, and the network's rose from 25.43 to 27.16.

    Paired on the same test hours and resampled by whole days, both shifts exclude zero: the network lost about 1.7 rentals an hour and LightGBM gained about 1.6. I do not have a tested explanation for why the network lost ground.

    On validation the corrected LightGBM now leads 31.9 to 35.1, and the paired interval on that gap excludes zero, so there is no tie to break. That is why LightGBM is the served model, and why my [model-serving API](https://amm-ds.github.io/portfolio/projects/13-model-serving/) serves LightGBM too.
  figures: [mi_lollipop, mlp_loss_curves, learning_curves]
  metrics_keys: [seasonal_naive, ridge, random_forest, lightgbm_hpo, mlp]
- id: evaluation
  text_md: |
    The lag bug also broke the yardstick. The seasonal naive floor is itself a lag, last week's count, so in the first run it read the wrong hours too and scored 83.2 on the test weeks. Rebuilt on timestamps, it scores 73.0. A floor that is too easy to beat inflates every gain, and this one had inflated the headline gain from 49.2 to 57.8.

    **The test weeks could leak into the choice.** Validation makes every choice, and the test weeks give each candidate one score. The regularization ablation was scored on them only after the freeze, and those scores are labelled diagnostics. They never pick a variant.

    **Neighbouring hours are not independent.** A busy evening tends to sit next to other busy evenings, so resampling single hours overstates how much evidence eight weeks hold. The primary interval resamples hours. As a sensitivity check, I also resample whole 24-hour and 168-hour blocks, keeping each day or week intact for both models. The week-block interval rests on only eight blocks, so it is coarse, and none of these intervals measures the uncertainty of choosing the model.

    **The floor might be the weakest naive rule available.** It is. Same-hour-yesterday scores 64.1 on the test weeks and the previous hour 65.5, both better than last week's 73.0.

    Against yesterday, the strongest of the three, LightGBM still gains 40.3 rentals an hour. Every interval on that gain excludes zero, and the widest, by day blocks, runs from 29.7 to 52.3.

    **The comparison is unequal, in one direction.** LightGBM got a 50-trial search capped at four minutes, while the network got one configuration fixed by hand before the run. Part of LightGBM's lead is tuning effort, so this is a verdict on tuned trees against one fixed network, not on deep learning.

    | Way the score could mislead | Control | What it found |
    |---|---|---|
    | A broken yardstick | Rebuild the floor on timestamps | Floor 73.0, not 83.2; gain 49.2, not 57.8 |
    | Test leakage | Validation-only choices; one test score per candidate | LightGBM chosen at 31.9 validation MAE before its test score |
    | Serial dependence | Day-block and week-block resampling beside the hourly interval | All three intervals exclude zero; week block 33.0 to 63.8 |
    | A weak floor | Score two stronger naive rules | Gain over same-hour-yesterday 40.3, day-block interval 29.7 to 52.3 |
    | Unequal tuning | Disclosed, not corrected | 50 trials for LightGBM, one fixed configuration for the network |

    The charts beside this section show each model's single test score against the three naive rules, where the served model's errors cluster by hour, season and weather, and how its misses grow with demand.
  figures: [model_comparison, residual_heatmap, residual_vs_fitted]
- id: results
  text_md: |
    LightGBM wins clearly, against an honest bar. On the final eight weeks, scored once after validation had already chosen it, the served LightGBM misses by **23.8** rentals an hour against 73.0 for the same hour last week. The paired gain is 49.2 rentals an hour, with a 95% interval of 44.4 to 54.0 from hourly resampling. Resampled by whole days the interval is 37.4 to 61.2, and by whole weeks 33.0 to 63.8. All three exclude zero, and the block intervals are the more cautious reading.

    The gain is smaller than the first run's because the corrected floor is harder to beat, not because the model got worse. Four behaviours sit behind the average.

    **It misses most in holiday week.** The worst cell on the error map is 5 p.m. on the late-December days the dataset codes as spring, which the model over-forecasts by 61 rentals on average. Holidays reach the model only as a yes-or-no flag, so my reading is that it sees a week of absent commuters as an ordinary week. That is a hypothesis, and holiday features are the test.

    **It splits by time of day and by weather.** In the rest of the test window, the dataset's "winter", mornings run the other way, under-forecast by up to 32 rentals in the early-morning rush. Evenings in poor weather are over-forecast by up to 45, while some midday hours in middling weather are under-forecast by up to 35.

    **It runs low when demand is high.** Across the test window the average residual, actual minus forecast, is +4.3 rentals, so the model leans low. The lean grows with demand: for forecasts between 300 and 600 rentals, it averages +13.7.

    **A better network exists on paper, and I did not ship it.** The regularization ablation switches dropout, weight decay and early stopping on and off, eight variants in all. With dropout and weight decay both off, the network scored 29.5 on validation, ahead of the served LightGBM's 31.9. It was never a candidate. The network's configuration was fixed before the ablation ran, and promoting a variant found by a search the other models never got would be choosing on a different contest. It needs its own frozen run, which is next on the roadmap. The ablation also shows that the controls interact: early stopping helps when dropout is off and hurts when it is on.

    The network does keep one edge. Its percentage error is lower, 47.7% against 53.3%, which points to relatively better accuracy on quiet hours, while LightGBM wins on average error and on large misses.

    One caveat covers all of this. It is one bike system in one city over two years and four seasons, with holidays as simple flags, and the test weeks are a single stretch of November and December. The intervals measure noise within that stretch, not how the model would do on another fleet, another year or a summer test window. Transfer is plausible and unmeasured.

    The table gives each candidate's validation score, which chose the model, and its single test score.

    | Candidate | Validation MAE | Test MAE | Test RMSE | Test MAPE |
    |---|---:|---:|---:|---:|
    | Seasonal naive floor (same hour last week) | 62.4 | 73.0 | 120.0 | 129.9% |
    | Ridge | 56.6 | 48.7 | 72.2 | 101.1% |
    | Random forest | 36.2 | 26.1 | 42.4 | 62.5% |
    | **LightGBM, tuned (served)** | **31.94** | **23.76** | **37.10** | **53.3%** |
    | MLP, hand-written loop | 35.13 | 27.16 | 40.42 | 47.7% |

    The charts beside this section show the eight ablation variants on validation and each model's change from the first run to the corrected recipe.

    **In plain terms:** Plan with this forecast on ordinary days, and treat holiday weeks and the busiest hours with suspicion, because that is where it misses. The next gain is more likely to come from better holiday features than from a different model.
  figures: [ablation_dotplot, sensitivity_pruning_lags]
- id: conclusions
  text_md: |
    ## What I would reuse

    The bug that changed my served model lived in one line and broke nothing visible. A lag built by shifting rows is correct only on a complete series, and nothing in an ordinary pipeline checks that the series is complete. Here it cost the network its lead and handed the floor an easy score. The test that now guards it builds a series with a three-hour gap and checks that the hour after the gap has no "one hour ago" value. **If you build lag features on real timestamps, join on the timestamp and test the join on a series with a hole in it.**

    **Write the selection rule as a test, not a comment.** The pruning rule said "keep the more informative copy" and the code did the opposite. A test now asserts that the higher-scoring member of the pair survives, which is a check that costs one line.

    **Build the floor from the same code as everything else, and expect it to share your bugs.** The floor is a lag, so the lag bug made it too easy to beat. Rebuilding it moved the headline gain more than switching the served model did.

    **Keep diagnostics out of selection, even when they look better.** The best ablation variant beat the served model on validation and was still not promoted, because no other model got that search. A challenger earns its place in a frozen run of its own.

    **Price the comparison you are actually making.** LightGBM got a tuning search and the network got one configuration. Equal budgets are the fairer test, and the next round gives the network its own search.

    Outside work points the same way. [Grinsztajn et al. (NeurIPS 2022)](https://arxiv.org/abs/2207.08815) find tree-based models state of the art on medium-sized tabular data. [TabArena](https://arxiv.org/abs/2506.16791) finds gradient-boosted trees still strong, foundation models leading on small IID datasets, and cross-model ensembles advancing the state of the art. [TabPFN-TS](https://arxiv.org/abs/2501.02945) reports the strongest covariate-informed results on fev-bench and competitive univariate results on GIFT-Eval. I ran no foundation-model or cross-model ensemble baseline, so the network's loss here is consistent with that evidence and is not a general verdict on deep learning.

    ## Limits

    - Model selection and early stopping used validation only, and the network's configuration was fixed in `params.yaml` before the ablation. Ablation test scores are post-freeze diagnostics, not selection evidence. The margin is a single-window confirmation, not a deployment guarantee.
    - Hourly errors are serially dependent. The day-block (37.4 to 61.2) and week-block (33.0 to 63.8, 8 blocks) intervals are wider than the hourly one; they are sensitivity analyses on the same test window, not independent confirmations, and none measures model-selection variance.
    - The first run had two defects: its lags shifted by position and drifted up to 36 hours after the October 2012 gap, and its pruning rule dropped `atemp`, the more informative temperature column. Both are fixed. The corrected MLP is worse than the first run's (27.16 vs 25.43) and the corrected LightGBM better (23.76 vs 25.37). The first run's floor scored 83.2, so its 57.8 gain is not comparable with 49.2.
    - The seasonal naive floor is the weakest of three naive rules. Against same-hour-yesterday (64.1), LightGBM's gain is 40.3 rentals/hour, with every interval excluding zero.
    - LightGBM received a 50-trial, 240-second Optuna search; the MLP used one hand-fixed configuration. Part of the validation gap (31.9 vs 35.1) is tuning effort.
    - `MAPE` denominators are floored at 1 rental. Near-zero hours keep `MAPE` high for every candidate, so read `MAE` first.
    - One city over two years and four seasons, with holidays as binary flags. Mean residual is +4.3, so under-forecast bias and the late-December holiday week remain open. Transfer to other fleets or regimes is plausible, not measured.
    - The best ablation row (dropout off, weight decay off) beats the served LightGBM on validation (29.5 vs 31.9) but was never a selection candidate; promoting it requires its own frozen-protocol run.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/12-tabular-ml-lifecycle/) and the interval histograms beside this section hold every supporting number.

    ## Exact numbers

    Test window: the final 8 weeks of the 2011-2012 hourly series (`1,344` rows), one score per candidate. MAE and RMSE in rentals/hour. Validation-selected model: `lightgbm_hpo`, best validation MAE `31.939`.

    Served-model-vs-floor MAE gap: `49.21` rentals/hour over `2,000` paired resamples per method. Hourly 95% CI [44.43, 53.99]; 24-hour block [37.37, 61.16]; 168-hour block [33.00, 63.84] (`8` blocks). Every interval excludes zero.

    The MLP-LightGBM validation difference is decisive, not a tie: paired bootstrap on validation MAE (MLP − LightGBM) gives +3.19 with 95% CI [+1.79, +4.54] (`2,000` seeded resamples, `metrics.json:validation_tie_interval`). The interval excludes zero in LightGBM's favour, so LightGBM is the served artifact.

    Naive rules on the test window (`analysis.naive_baselines`):

    | naive rule | test MAE | LightGBM gain | hourly 95% CI | day-block 95% CI | week-block 95% CI |
    |---|---:|---:|---|---|---|
    | previous hour (lag 1 h) | 65.5 | — | — | — | — |
    | same hour yesterday (lag 24 h) | 64.1 | 40.30 | [35.99, 44.80] | [29.70, 52.29] | [33.04, 47.09] |
    | same hour last week (lag 168 h, the floor) | 73.0 | 49.21 | [44.43, 53.99] | [37.37, 61.16] | [33.00, 63.84] |

    The lag-24 h intervals use `2,000` resamples each, seeds 46/47/48, and the week interval uses 8 blocks (`analysis.naive_baselines.gain_vs_lag_24h_ci`).

    First run against the corrected recipe (`previous_runs.v1` in `reports/metrics.json`; paired deltas from `reports/sensitivity_pruning_lags.json`). The first run used positional lags and dropped the higher-MI member of the `temp`/`atemp` pair (`params_v1.yaml`). Negative change favours the corrected recipe.

    | candidate | first run test MAE | corrected test MAE | paired change | 24-hour block 95% CI |
    |---|---:|---:|---:|---|
    | seasonal naive floor | 83.20 | 72.98 | −10.22 | [−17.45, −4.04] |
    | ridge | 51.09 | 48.68 | −2.41 | [−6.04, +1.17] |
    | random forest | 26.32 | 26.13 | −0.18 | [−2.39, +2.11] |
    | LightGBM | 25.37 | 23.76 | −1.61 | [−2.98, −0.38] |
    | MLP (served in the first run) | 25.43 | 27.16 | +1.73 | [+0.64, +2.77] |

    The MLP's worsening also holds under hourly ([+0.96, +2.53]) and week-block ([+0.58, +2.91]) resampling. In the first run, the validation difference (MLP − LightGBM) was −0.18 with 95% CI [−1.71, +1.21], so the two were tied and the validation leader, the MLP, was served. The first run's floor gap was 57.8 rentals/hour. The sensitivity run re-derived the first run's MLP test MAE exactly (`25.43163`, absolute difference `0.0`).

    ## Measured alternatives

    - **Regularization ablation** (`analysis.ablation_post_freeze_diagnostics`, 2x2x2; the configuration fixed in `params.yaml` before the ablation is marked shipped). Test scores are post-freeze diagnostics and select nothing.

      | dropout | weight decay | early stopping | val MAE | epochs run | post-freeze test MAE |
      |---|---|---|---:|---:|---:|
      | on | on | on | 35.13 (shipped) | 26 | 27.16 |
      | on | on | off | 32.81 | 150 | 24.69 |
      | on | off | on | 35.21 | 26 | 27.17 |
      | on | off | off | 33.36 | 150 | 24.79 |
      | off | on | on | 29.64 | 47 | 23.57 |
      | off | on | off | 32.57 | 150 | 25.44 |
      | off | off | on | 29.52 | 47 | 23.44 |
      | off | off | off | 33.15 | 150 | 26.13 |

      With dropout on, turning early stopping off improves validation MAE from 35.13 to 32.81 with weight decay and from 35.21 to 33.36 without it. The best row (`29.52`) is about 5.6 validation rentals below the shipped configuration. Two dropout-off rows (`29.52`, `29.64`) sit below the served LightGBM's `31.94`; their `23.4` and `23.6` test scores do not make them the served model.
    - **MLP configuration** (`params.yaml`): 8-dimensional hour embedding beside standardized numeric features, hidden layers `64→32`, AdamW at learning rate `1e-3`, batches of `256`, dropout 0.2, weight decay 1e-4, Huber loss in standardized-target space, early stopping with patience `10`, an epoch cap of `150` and best-state restore. The candidate run executed `26` epochs and restored epoch `16`.
    - **LightGBM HPO:** `Optuna`, `50` trials or `240 s`, whichever comes first, on validation MAE with median pruning.
    - **Feature selection** (`data/feature_selection.json`): training-window MI `cnt_lag_168h` 1.00, `cnt_lag_1h` 0.88, `cnt_lag_24h` 0.78 nats, then `hour_cos` 0.33 and `hour_sin` 0.33; `atemp` `0.161` and `temp` `0.153`, with r = 0.987. Validation permutation MAE increase on a ridge probe: `cnt_lag_168h` 80.7, `cnt_lag_1h` 56.4, `cnt_lag_24h` 24.2, `hour_sin` 2.79, `temp` `2.75`, `weathersit` 2.42, `atemp` `−0.08` (`analysis.permutation_val_mae_increase`). Fifteen of 16 candidates are selected.
    - **Head-to-head on the test window:** LightGBM leads the MLP on MAE (23.8 vs 27.2) and RMSE (37.1 vs 40.4); the MLP holds the better MAPE (47.7% vs 53.3%).
    - **Residual cells** (`residual_heatmap`, served model, actual minus forecast): UCI `spring` at 17h −61.2; UCI `winter` at 7h +31.8; weather code 3 at 19h −45.2; weather code 2 at 12h +34.5. Mean residual +4.3 and median +1.4 overall; mean +13.7 for fitted values `300–600`.
    - **Loss curves** (`reports/train_runs.json`): training MAE falls from 44.3 at epoch 1 to about 21; validation MAE bottoms at 35.1 at epoch 16.

    ## Protocol

    - **Split:** the final 8 weeks (`1,344` rows) receive one score per candidate. The previous 8 weeks are validation for HPO, early stopping and model selection, and the shipped ablation configuration is fixed in `params.yaml` before the ablation. Training uses everything earlier: `14,523` rows after the 168-row lag warm-up, `14,273` after the complete-case drop of `250` unknown-lag rows. Validation drops `43` rows to `1,301`. Training never reads test. Post-freeze evaluation refits the deterministic ablation variants to record test diagnostics.
    - **Lags:** past-only, joined on `timestamp - h`. A missing reference hour gives `NaN`; `NaN`-lag rows leave the fitting windows, and the test window keeps every row, with `28` lag cells (and `20` floor points) median-imputed from training. The first run shifted positionally (`shift(h)`), which drifts up to 36 hours after the gap on 2012-10-29/30.
    - **Data quality:** the UCI zip is SHA-256-gated, and `26` DQ checks pass before fitting. The 165 real missing hours are bounded by a `2%` gate (75 non-hourly steps against a budget of 347). Most gaps are in early 2011; the 36-hour gap on 2012-10-29/30 lies inside validation. `casual` and `registered` are dropped at load because they sum to the target.
    - **Judging:** MAE in rentals/hour is primary, RMSE secondary, and MAPE is floored at 1 rental. The seasonal naive floor is the comparator.
    - **Uncertainty:** `2,000` paired hourly resamples produce the primary CI; paired non-overlapping 24-hour and 168-hour block resamples provide serial-dependence sensitivity in `bootstrap_ci`. All use the same test window and do not measure selection variance.
    - **Synthetic twin:** the same-schema, seeded generator supports CI evidence only and never substitutes for real-data results.
    - **Compute:** seed 42 throughout; train stage `61.2 s` plus evaluate `14.3 s` on a recorded 16-core arm64 host, with torch pinned to one thread. Evaluation includes the eight deterministic post-freeze ablation refits. Lineage uses `_meta.git_sha` in `reports/metrics.json`.
    - **Examples quoted in this article:** season dates and hourly peaks from `reports/figures/rentals_by_hour_season.json` and the dataset's `season` codes; missing hours and the October 2012 gap from `data/feature_selection.json` (`leakage_policy`, `nan_lag_policy`); the lag excerpt from `src/tabular_ml_lifecycle/features.py`; the three-hour-gap test from `tests/test_sensitivity.py::test_timestamp_lags_join_on_wall_clock_hours` and the pruning test from `test_variant_pruning_keeps_the_higher_mi_member`; MI and permutation scores from `data/feature_selection.json`; the ladder and loss curves from `reports/train_runs.json`; residual cells from `reports/figures/residual_heatmap.json` and `residual_vs_fitted.json`; the first-run comparison from `reports/sensitivity_pruning_lags.json`.

    **In plain terms:** Keep LightGBM as the forecast to beat, and hold any challenger, including the better network variant, to the same frozen test window and the same rules. The open questions are holiday weeks and other cities.
  figures: [bootstrap_ci]
roadmap:
- status: shipped
  title: Build the leakage-safe training pipeline
  detail: Frozen test window; 26 DQ gates; sha256-pinned source; CI twin.
- status: shipped
  title: Serve the validation-selected LightGBM
  detail: Served LightGBM records 23.8 test MAE versus the floor's 73.0.
- status: shipped
  title: Fix the v1 pruning and lag defects (v2)
  detail: 'atemp kept, timestamp lags; v1 kept under previous_runs.v1.'
- status: shipped
  title: Bound the floor gap with block bootstraps
  detail: Hourly, day-block, and week-block 95% CIs all exclude zero.
- status: next
  title: Test holiday features and the ablation MLP variant
  detail: 'Gate: validation MAE ≤31.9 and reduced late-December residual.'
key_concepts:
- '**Seasonal-naive floor:** predict the count at the same hour last week. Every candidate must beat this simple baseline,
  with an interval on the gain.'
- '**Frozen test window:** each candidate receives one final-window score. Every modeling choice uses validation; ablation
  test scores are post-freeze diagnostics.'
- '**Date-aware lags:** each lag joins on its timestamp minus h hours. A missing reference hour yields an unknown value instead
  of silently borrowing an earlier row, which is what the first run''s positional shift did.'
- '**Feature-selection record:** mutual information and a ridge permutation probe inform selection; for the near-duplicate
  temperature pair, the rule keeps the member with higher mutual information, feels-like temperature (the first run dropped it).'
- '**Hand-written training loop:** the PyTorch MLP exposes seeded initialization, Huber loss, early stopping, and per-epoch
  evidence of overfitting.'
- '**Paired block bootstrap:** resample the same intact day/week blocks for both models to test sensitivity to hourly serial
  dependence.'
figure_captions:
  rentals_by_hour_season: Mean rentals by hour, one panel per season. Every season has a morning peak at 8 a.m. and an evening
    peak at 5 p.m. The dataset's season codes run one season early, which is why its "spring" (21 December to 20 March) is the
    lowest panel and its "winter" (23 September to 20 December) peaks near summer.
  temp_vs_rentals: Rentals against temperature, coloured by season. Ridership rises with temperature within a season, but the
    same temperature can mean different demand in different seasons, so temperature cannot stand in for the calendar.
  correlation_heatmap: Correlations among the numeric features and rentals. Measured and feels-like temperature (temp and atemp)
    are near-duplicates (r = 0.99), so pruning keeps one of them, atemp, the member with higher mutual information.
  mi_lollipop: 'Two views of the 16 candidate features. Left: mutual information with rentals on the training window; longer stems
    carry more information. Right: rise in validation MAE when each feature is shuffled. Grey marks the pruned field. Shuffling
    cannot separate the two temperature columns, so mutual information decides and atemp stays.'
  mlp_loss_curves: Train and validation MAE per epoch for the hand-written PyTorch MLP, with the restored best epoch marked.
    Training error falls to about 21 while validation stalls, the gap the regularization controls target.
  learning_curves: Validation MAE against the share of training rows used, for tuned LightGBM and the MLP. Both curves turn
    non-monotone at the full training set, so they do not show a row-count ceiling or an early-stopping benefit.
  model_comparison: One frozen test MAE per candidate, with dashed lines for three naive rules (previous hour, same hour yesterday,
    same hour last week). Same hour yesterday is the strongest naive rule. The served model is the validation leader; the test
    scores chose nothing.
  residual_heatmap: Served-model mean residuals (actual minus forecast, in rentals) by hour x season and hour x weather code on
    the frozen test window, on one diverging scale centred at zero. Red means over-forecast and blue means under-forecast. The
    deepest red is 5 p.m. on the late-December days the dataset codes as spring.
  residual_vs_fitted: Residual against fitted value on the test window. The spread widens as predicted demand rises; mean residual
    is +4.3 overall and +13.7 for forecasts of 300–600, so the model runs low on busy hours.
  ablation_dotplot: The MLP's regularization ablation (2x2x2), switching dropout, weight decay and early stopping, on validation
    MAE, with teal marking the configuration fixed in advance. The lowest point, dropout and weight decay off, is 29.5. Variant
    test scores are post-freeze diagnostics and choose nothing.
  bootstrap_ci: Three histograms of 2,000 paired resamples each — single hours, 24-hour blocks, and 168-hour blocks (8 blocks)
    — for the served model's MAE gain over the seasonal-naive floor on the frozen test window. The 95% CIs are [44.4, 54.0],
    [37.4, 61.2], and [33.0, 63.8]. Wider block intervals show serial-dependence sensitivity, not model-selection variance.
  sensitivity_pruning_lags: Change in test MAE per candidate from the first run to the corrected recipe (timestamp lags, atemp
    kept), with paired 24-hour block-bootstrap 95% CIs. Left of zero favours the corrected recipe. LightGBM improves by 1.6
    [−3.0 to −0.4] while the MLP worsens by 1.7 [+0.6 to +2.8]; the corrected recipe is the committed run.
````

## C. Full `docs/projects/12-tabular-ml-lifecycle.md`

````markdown
# 12 · Tabular ML & Deep Learning Lifecycle

**Domain:** classical ML + deep learning ·
**Data:** UCI Bike Sharing, Capital Bikeshare hourly (17,379 rows, real, sha256-pinned) + seeded synthetic CI twin ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/)

> The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE
> on a frozen 8-week test window, against 73.0 for repeating last week: a gain of
> 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why
> it, not my neural network, is served.

My first forecast of hourly bike rentals had two quiet bugs. Its lag features,
the counts from an hour, a day and a week earlier, counted rows instead of
hours. The series has missing hours, so after a 36-hour hole in October 2012
the feature called "one hour ago" read a count from a day and a half earlier. A
pruning rule meant to keep the more informative of two near-identical
temperature columns dropped it instead.

I built the forecast for Capital Bikeshare in Washington, D.C., from public
data, and its job is to beat the rule a planner would use by habit: expect the
count from the same hour last week. Fixing both bugs made my hand-written
neural network worse and the tuned boosted trees (LightGBM) better, so the
model I serve changed. The lifecycle around it is the other deliverable: a
pinned download, 26 data-quality checks, a written feature-selection contract,
a seeded five-model ladder, and a test window no choice touches.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/12-tabular-ml-lifecycle)

The chart shows each candidate's single test score against three naive rules,
and that the served model is the validation leader rather than a test-score pick.

![The scored-once test window: one MAE per candidate with dashed lag 1 h, 24 h, and 168 h references — lag 24 h is the strongest naive baseline and the served LightGBM is the validation leader.](../assets/projects/12-tabular-ml-lifecycle/model_comparison.png){ width="100%" }

## How the pipeline works

Every stage follows one contract. The raw UCI zip passes a sha256 gate, then
26 data-quality checks (nulls, ranges, grid gaps) before any model is fit. The
`casual` and `registered` columns sum to the target, so I drop both at load:
keeping them would be target leakage. The series has 165 missing hours (~1%),
most of them in early 2011, plus a 36-hour gap on 2012-10-29/30 inside
validation. Lag features join on the exact wall-clock hour (`timestamp - h`)
and are NaN when that hour is missing. NaN-lag rows leave training and
validation, and the frozen test window keeps every row, with those few lag
cells median-imputed from training. The split is time-based throughout: the
final 8 weeks (1,344 rows) are the scored-once test window, the 8 weeks before
are validation (1,301 rows), and everything earlier, 14,273 rows after the lag
warm-up and the complete-case drop, is training.

Feature selection runs on evidence, not habit. Mutual information on the
training window ranks the three past-count lags first (MI 1.00 / 0.88 / 0.78
nats), and validation permutation importance gives them the same order.
Permutation does not arbitrate the near-duplicate temperature pair (`temp`
2.75 versus `atemp` −0.08), so the higher-MI rule keeps `atemp` at |r| = 0.987.
Fifteen features survive into a fully seeded ladder: seasonal naive, ridge,
random forest, LightGBM under a time-budgeted Optuna study (50 trials, 240 s),
and a PyTorch MLP with an hour embedding, Huber loss in standardized-y space,
and early stopping. Loss curves, learning curves, and a 2x2x2 regularization
ablation are committed as overfitting evidence.

## Key results (real run: UCI Bike Sharing, 17,379 rows → 1,344-row scored-once test window)

LightGBM wins clearly, against an honest bar. Validation chose it at 31.9 MAE
against the MLP's 35.1, and on the test window it misses by 23.8 rentals an
hour against 73.0 for the same hour last week. Four behaviours sit behind that
average: it misses most on late-December evenings, which it over-forecasts;
it splits by time of day and weather; it runs low on the busiest hours; and a
network variant from the ablation beats it on validation but was never a
candidate. MAE in rentals per hour is the metric, with RMSE secondary and MAPE
floored at 1 rental (near-zero hours at 4h keep MAPE high for everyone; read
MAE first). Every candidate's one test score:

| candidate | val MAE | test MAE | test RMSE | test MAPE % |
|---|---|---|---|---|
| seasonal naive (floor) | 62.4 | 73.0 | 120.0 | 129.9 |
| ridge | 56.6 | 48.7 | 72.2 | 101.1 |
| random forest | 36.2 | 26.1 | 42.4 | 62.5 |
| LightGBM (Optuna HPO) ← served | 31.9 | 23.8 | 37.1 | 53.3 |
| tabular MLP (PyTorch) | 35.1 | 27.2 | 40.4 | 47.7 |

Served LightGBM vs floor: +49.2 rentals/hour point estimate over 2,000 paired
bootstrap resamples. The hourly 95% CI is [44.4, 54.0]; day-block and
week-block sensitivity intervals are [37.4, 61.2] and [33.0, 63.8]. The
168-hour interval rests on 8 blocks. All exclude zero, and the wider block
intervals expose serial dependence rather than providing independent
confirmation.

The seasonal-naive floor is the weakest of three naive baselines: persistence
(lag 1 h) scores 65.5 test MAE and same-hour-yesterday (lag 24 h) scores 64.1,
versus 73.0 for lag 168 h (`analysis.naive_baselines`). Against the strongest,
lag 24 h, LightGBM's point gain is 40.30 rentals/hour with hourly paired-bootstrap
95% CI [35.99, 44.80], day-block CI [29.70, 52.29], and week-block CI
[33.04, 47.09] (2,000 resamples each, seeds 46/47/48; the week interval uses
8 blocks; persisted in committed `reports/metrics.json` under
`analysis.naive_baselines.gain_vs_lag_24h_ci`).

The ladder is honest about its tuning budgets. LightGBM received 50 Optuna
trials (or 240 s) while the MLP used one hand-fixed configuration
(`params.yaml`), so validation picking LightGBM (31.9 vs the MLP's 35.1; paired
validation interval +3.2 [CI +1.8, +4.5]) partly reflects tuning effort. The
ablation shows that early stopping helps when dropout is off and hurts when
dropout is on: with dropout on, turning it off improves validation MAE from
35.13 to 32.81 with weight decay and from 35.21 to 33.36 without it. Two
dropout-off rows reach 29.52 and 29.64 validation MAE, both below the served
LightGBM's 31.94, and stay post-freeze diagnostics. An equal-budget MLP HPO or
a frozen-protocol run of the best ablation variant is the next-round remedy.

The residual slices say where the remaining error lives. Late-December
evenings, which the dataset codes as "spring" because its season codes run one
season early, are over-forecast by up to 61 rentals at 17h; "winter" mornings
are under-forecast by up to 32 at 7h. Mean residual is +4.3 rentals, rising to
+13.7 for forecasts of 300–600, so the model runs low on busy hours. Holidays
enter only as binary flags, which makes calendar-event features the next test.

For outside context, [Grinsztajn et al. (NeurIPS 2022)](https://arxiv.org/abs/2207.08815)
find tree-based models state of the art on medium-sized tabular data.
[TabArena](https://arxiv.org/abs/2506.16791) finds GBDTs still strong,
foundation models leading on small IID datasets, and cross-model ensembles
advancing the state of the art. [TabPFN-TS](https://arxiv.org/abs/2501.02945)
reports the strongest covariate-informed results on fev-bench and competitive
univariate results on GIFT-Eval. I ran no foundation-model or cross-model
ensemble baseline, so these references frame the method choice rather than
supply a comparable score. The hand-written MLP losing to tuned LightGBM is
consistent with that evidence, not a general verdict on deep learning.

The histograms show the gain over the floor under all three resampling schemes;
every interval clears zero, and the block intervals are the more cautious reading.

![Three histograms of 2,000 paired resamples each: hourly rows, 24-hour blocks, and 168-hour blocks. All three 95% intervals exclude zero; the wider block intervals show serial-dependence sensitivity on the same test window.](../assets/projects/12-tabular-ml-lifecycle/bootstrap_ci.png){ width="100%" }

## Development history

The numbers in this section come from the superseded first run (v1). They use
a different recipe and a different floor, so do not combine them with the
final results above.

The first run had two defects, both now fixed. The v1 pruning rule dropped
`atemp` (the higher-information member of the `temp`/`atemp` pair), and v1 lags
shifted positionally across the missing hours, drifting up to 36 hours after
the October 2012 gap. The corrected MLP is worse (27.16 vs 25.43); the
corrected LightGBM is better (23.76 vs 25.37) and is now the served model. In
v1 the two were tied on validation (MLP − LightGBM −0.18, 95% CI [−1.71,
+1.21]), so the validation leader, the MLP, was served. The v1 floor read
positional lags too and scored 83.2, so its 57.8 gain is not comparable with
the current 49.2. The v1 run is preserved under `previous_runs.v1` in
`reports/metrics.json`, and the paired v1→v2 comparison with block-bootstrap
CIs stays in `reports/sensitivity_pruning_lags.json`. Paired on the same test
hours with 24-hour blocks, the MLP's change is +1.73 [+0.64, +2.77] and
LightGBM's is −1.61 [−2.98, −0.38].

## Limits

- Single-city, two-year UCI Bike Sharing dataset (`17,379` rows, `1,344`-row scored-once test window); transfer to other cities or demand regimes is unmeasured. Holidays are binary flags, and the late-December over-forecast and under-forecast bias (mean residual +4.3) remain open.
- Model selection and early stopping used validation only; ablation test scores are post-freeze diagnostics, not selection evidence. Day-block and week-block intervals are sensitivity analyses on the same test window, not independent confirmations.
- The seasonal-naive floor is the weakest of three naive rules. Day-block (`[29.70, 52.29]`) and week-block (`[33.04, 47.09]`) intervals against `lag_24` are persisted in `reports/metrics.json` (`analysis.naive_baselines.gain_vs_lag_24h_ci`); the week interval uses 8 blocks.
- LightGBM got a 50-trial search and the MLP one hand-fixed configuration, so part of the validation gap is tuning effort. The best ablation row (29.5 validation MAE) beats the served LightGBM (31.9) but was never a candidate and needs its own frozen-protocol run.
- MAPE denominators are floored at 1 rental; read MAE first.

## Artifacts and reproduction

The full protocol (time-based split, judging rules, 2,000 paired bootstrap
resamples of the per-row MAE delta), versions and hardware live in
`reports/evaluation_metadata.json`; per-candidate tables and figures in
`reports/`. A seeded synthetic twin regenerates the same schema offline
and runs the whole path in CI without touching the network.
````

## D. `short_version` (README & index sync)

Exact new `short_version` (275 characters, ≤ 280; no code span, no line breaks):

```text
The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE on a frozen 8-week test window, against 73.0 for repeating last week: a gain of 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why it, not my neural network, is served.
```

1. **Root `README.md`**, Projects table row 12 (`README.md:61`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: sklearn Pipelines ladder, seeded Optuna HPO (50 trials, 240 s budget), hand-written PyTorch MLP (hour embedding, Huber, early stopping), three-lens feature selection, paired bootstrap CIs |` unchanged.
2. **`docs/projects/index.md`**, row 12 (`docs/projects/index.md:24`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave `<br>Pinned: …` untouched. It is still accurate: 23.8, 73.0, +49.2, 44.4-54.0, `atemp` kept, timestamp lags.
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

The project README (`projects/12-tabular-ml-lifecycle/README.md`) is the `check_headline_numbers.py` "README.md" surface for 12. It is not edited and already carries `23.8` (l. 72), `49.2` (l. 81) and `25.43` (l. 97).

Optional code follow-up, separate from the prose port: the split-count label in `apps/showcase-web/src/diagrams/lifecyclePipeline.ts` (A3).

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** | Opens on a failure ("two quiet bugs"), with the concrete drift ("a day and a half earlier") in sentence three and the payoff ("so the model I serve changed") in paragraph two. The first sentence has no number. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: lag bug (shift by rows → timestamp join → excerpt with the old "k steps" comment → paired test deltas); pruning bug (flipped comparison → keep higher MI → 0.161 vs 0.153 → permutation cannot arbitrate); network (overfitting gap → dropout, weight decay, early stopping → restored best epoch at 35.1). `evaluation`: broken yardstick → rebuilt floor → 83.2 vs 73.0; serial dependence → blocks; weak floor → yesterday rule → 40.3 [29.7, 52.3]; unequal tuning → disclosed. `data`: holes → unknown-lag rule → 250 / 43 / 28. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: the October 2012 hole and the row counts. `eda`: the season-code dates and the peaks. `training`: the `features.py` excerpt and the MI pair. `evaluation`: the floor's 83.2 → 73.0. `results`: the 5 p.m. late-December cell, the 300–600 band, the 29.5 ablation row. `conclusions`: the three-hour-gap test. Protocol names every source file. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | Checked per paragraph by script (lint tokens) and by hand (spelled counts are under 4 everywhere). Only the two headline paragraphs exceed 4: `background` (23.8, 73.0, 49.2, 95%, 44.4, 54.0) and `results` (23.8, 73.0, 49.2, 95%, 44.4, 54.0, 37.4, 61.2, 33.0, 63.8). |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | One city and transfer: fully in `results`, a five-word mention in `background` ("It is one city over two years."), Limits. Serial dependence: `evaluation`, Limits. Floor change: fully in `evaluation`, a one-sentence pointer in `results`, Limits. Unequal tuning: `evaluation`, the lesson in `conclusions`, Limits. Ablation row: `results`, Limits. MAPE floor: `eda`, Limits. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | `background`: about a third of the error, and the date arithmetic decided the model. `results`: plan with it on ordinary days, distrust holiday weeks and peaks, the next gain is from holiday features. `conclusions`: keep LightGBM as the bar, hold challengers to the same frozen window, name the open questions. No digits, intervals or run codes in any card. |
| 7 | Every number accounted for | **Pass** | E.3: 8 numeric tokens and 8 code spans from the old `story.yaml` are absent, each with a disposition. The docs page loses 0 numeric tokens and 0 code spans. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as a scratch `story.yaml` under `$SCRATCH/proj/12-tabular-ml-lifecycle/` (outside the repo, with a copy of `portfolio.yaml`):

- `uv run python scripts/lint_story_language.py --projects-root $SCRATCH/proj`: **0 errors, 0 warnings.** The current committed file produces 10 warnings: card-numbers, numeric-density ×4, figure-id-in-prose ×3, long-sentence ×2.
- Numeric density (lint tokens per 100 narrative words, cap 4.0): background 3.7, objectives 0.0, data 3.0, eda 3.4, training 3.4, evaluation 3.8, results 3.9. Longest main-section sentence: 36 words (`eda`). `bold-openers` 0, `plural-voice` 0, `card-numbers` 0, `formulaic-transition` 0, `figure-id-in-prose` 0.
- `portfolio_core.story.load_story` on the scratch copy: **schema valid**, 8 sections, 12 caption keys (all with a rendered figure), `short_version` **275** characters.
- `roadmap` diffed against the current file: **byte-identical**.
- `check_short_copy.docs_opening_blockquote(§C, "12-tabular-ml-lifecycle").contains(short_version)`: **True**.
- Protected strings (`check_headline_numbers.py` `_m12`, surfaces `story.yaml` and the project `README.md`): `23.8` ×6, `49.2` ×10, `25.43` ×6 in the new `story.yaml`. The project README is unchanged and carries all three.
- Diagram fences: `12-lifecycle-pipeline` (`background`), `auto-12-tabular-ml-lifecycle-1` (`objectives`), `-2` (`data`), each used once; `-3` dropped (A4). Figure assignments and `metrics_keys` are unchanged, with at most 3 figures per section.
- Docs: the 7 table lines and 2 image lines are byte-identical (diffed by script). Neither file contains "we", "our", "us", "the owner" or "author".

Not run, because they need the real files in place: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check` (README and index rows), `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, `npm test` / `npm run build`. Those are the port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`, ignoring sign and trailing commas) and every backticked span from the current `story.yaml` and the current docs page, then searched for each one in the new file.

**`story.yaml`: numeric tokens absent (8).**

| Old token | Disposition |
|---|---|
| `0` | Only in the old MLP checkpoint excerpt (`patience_left <= 0`), replaced by the lag excerpt (A11) |
| `08` | Formatting variant: `08h` became "8 a.m." (`eda`, caption) |
| `18` | Formatting variant: "17-18h" became "5 to 6 p.m." (`eda`) |
| `73` | Formatting variant: the old card's "from 73 to 24 bikes". `73.0` is kept throughout, and the card now says "about a third" |
| `1.8`, `3.2`, `4.5` | Formatting variant: the rounded validation tie "+3.2 [CI +1.8, +4.5]" is kept at full precision, +3.19 [+1.79, +4.54], in Exact numbers. The rounded form stays on the docs page |
| `18.5` | Claim corrected to `14.3 s` from `reports/evaluation_metadata.json` (A2) |

**`story.yaml`: code spans absent (8).**

| Old span | Disposition |
|---|---|
| `` `+1.8` ``, `` `+3.2` `` | As above (full-precision variant in Exact numbers) |
| `` `08h` `` | As above ("8 a.m.") |
| `` `18.5 s` `` | Corrected (A2) |
| `` `RandomForest` `` | Formatting variant: the class-name list in the old opener became plain "random forest" |
| `` `−49.2` `` | Sign variant: the gain is stated as 49.2 throughout |
| `` `analysis.ablation_post_freeze_diagnostics[*].epochs_run` `` | Formatting variant: `analysis.ablation_post_freeze_diagnostics` is cited, and the epochs are a column in the Measured alternatives ablation table |
| `` `auto-12-tabular-ml-lifecycle-3` `` | Stale v1 fence removed (A4) |

Numeric values that the old file wrapped in backticks are kept but de-backticked in narrative prose (rule 5). The collapsed sections keep backticks on identifiers and some counts.

**Docs page: numeric tokens absent: 0. Code spans absent: 0.** All 7 table lines and both image lines are byte-identical.

**Claims changed on purpose:**
- TabPFN-TS wording (A1), and the evaluate runtime, 18.5 s → 14.3 s (A2).
- Weather code 2 is no longer called "clear" (A8).
- The late-December explanation is now an explicit hypothesis (A9).
- `short_version` is rewritten (A5). The `headline` and `limits` summary fields lose their v1 archaeology and code spans (A10).
- Removed: 7 bold openers, 7 "(X →)" transitions, diagram and figure tours in every section, about 8 dictionary sentences ("A residual is…", "Overfitting means…", "The correlation coefficient r measures…", "Hyperparameters are settings…"), "We compare…", and the "lineage uses `_meta.git_sha`" sentence in `results` (moved to Protocol).
- Conclusions: "What the experiment taught" became `## What I would reuse`, with lessons written as advice. `## Measured alternatives` is new, and the candidate table moved from Exact numbers to `results`.
- Docs: the TL;DR is folded into the opening, and `## How the pipeline works` and `## Development history` are new. Limits mirror the story.

**Values added from committed artifacts** (new to the story or docs, not new measurements):
- Window sizes before the unknown-lag rule (14,523 / 1,344 / 1,344), dropped rows (250 / 43) and imputed test lag cells (28), from `data/feature_selection.json` (`split`, `nan_lag_policy`). The 20 imputed floor points come from `sensitivity_pruning_lags.json`.
- The first-run table: ridge 51.09, random forest 26.32, floor 83.20, and the paired changes with 24-hour block CIs for all five candidates; the MLP's hourly [+0.96, +2.53] and week-block [+0.58, +2.91] intervals; the reproduction check `25.43163` / `0.0` (`sensitivity_pruning_lags.json`).
- The first-run validation tie, −0.18 [−1.71, +1.21] (`previous_runs.v1.validation_tie_interval`).
- The ablation table with every variant's validation MAE, epochs and post-freeze test MAE, including 35.21, 32.57, 33.15, 24.69, 24.79, 25.44 and 26.13 (`analysis.ablation_post_freeze_diagnostics`).
- Permutation scores `cnt_lag_168h` 80.7, `cnt_lag_1h` 56.4, `cnt_lag_24h` 24.2, `hour_sin` 2.79 and `weathersit` 2.42, and MI 0.33 for the hour pair (`feature_selection.json`).
- Residual cells at one decimal (−61.2, +31.8, −45.2, +34.5) with their weather codes (`residual_heatmap.json`).
- Loss-curve endpoints, 44.3 → about 21, and the validation best of 35.1 at epoch 16 (`train_runs.json`).
- The DQ grid budget, 75 non-hourly steps against 347 (`reports/dq_report.md`).
- The test window as "November and December" (`features_test.parquet`, A7).
- Docs: the first-run tie interval, floor 83.2, gain 57.8 and the paired deltas in `## Development history`; residual slices (61, 32, +4.3, +13.7, 300–600) in Key results.

**Diagram fences:**
- Kept `12-lifecycle-pipeline` (F-12a resolved; optional label tweak in A3), `auto-12-tabular-ml-lifecycle-1` and `auto-12-tabular-ml-lifecycle-2`, with labels verified against committed artifacts.
- Removed `auto-12-tabular-ml-lifecycle-3`, which is stale v1 (A4). The spec stays registered.
