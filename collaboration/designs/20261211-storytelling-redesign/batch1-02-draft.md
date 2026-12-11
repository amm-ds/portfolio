# Batch 1 · Project 02 (`02-demand-forecasting`): Draft v1

Date: 2026-12-11
Designer: Claude Code (editorial owner)
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`; `02-rollout-plan.md` §3, §4 (Batch 1 → 02), §6 (F-02a/b/c); exemplar `projects/01-rag-agent/story.yaml`; base commit `9ec43f09`

## How to read and mark up this draft

- **§A** lists the fact and judgment calls. A1 and A6 are the ones that need a yes or no.
- **§B** is the complete replacement for `projects/02-demand-forecasting/story.yaml`. `roadmap` is copied byte-identical (diffed), so the block is the full file.
- **§C** is the complete replacement for `docs/projects/02-demand-forecasting.md`.
- **§D** gives the `short_version` containment edits.
- **§E** is the rubric self-check, the scratch gate results and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser (backticked words counted). "Prose only" leaves out table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) |
|---|---:|---:|---|---|
| `background` | 216 / 220 cap | 216 | Paradox: the floor beats the model on zero-sale days | — (scene) |
| `objectives` | 381 | 295 | The naive approach (score all on the final window, ship the winner) | — (contract) |
| `data` | 369 | 334 | What the panel is | `FOODS_3_090_CA_3` (best seller, 3,454 units), `HOUSEHOLD_1_336_CA_3` (ADI ≈ 106, 4 selling days of 56) |
| `eda` | 337 | 337 | The finding that shaped the project (91% intermittent) | The three sample-figure series incl. `HOUSEHOLD_1_110_TX_2` |
| `training` | 573 | 573 | A failure (one global model, worst of five LightGBM fits) | Global model as the steadiest arm that still missed the top three by < 0.001; zero weight for the per-store model |
| `evaluation` | 389 | 389 | A claim ("A forecast can look good for reasons…"), then six threats | Nixtla M5 winner anchor (≈ 0.520 vs 0.621) |
| `results` | 948 | 756 | Direct answer ("beat the floor clearly, and almost all of that came from one model") | Best seller 17% under-forecast; intermittent series flat 0.3–0.5/day; spike-capture and Huber challengers |
| `conclusions` | 1,716 (659 visible) | 1,619 | A lesson led by its story (spike capture spent the window) | Five transferable lessons |
| **Main thread (7 sections)** | **3,213** | **2,900** | | |

Old article: 1,746 main-thread words. At about 250 words per minute the 2,900 prose words read in under 12 minutes, inside the guide's 12–15 minute promise. Bold openers: 0 of 8 (cap 3). `(#sec-…)` links: 0 (was 7). "we"/"our": 0 (was 8). Cards: `background`, `eda`, `results`, `conclusions`. Code spans in main-section prose: 3 (the three series IDs, each once). Run codes in main prose: 0.

## A. Fact and judgment calls

**A1. F-02b checked: blend curves are safe to quote; the envelope is not (needs a yes on one Limits sentence).** `catalog_meta.json` `series_universe.pooled_strategy: "recursive"` labels the original catalog run. The later `e9_blend_refit` block refit the two **positive-weight** members (`lgbm_pool_storecat`, `lgbm_pool_dept`) under the committed direct config, with reproduction delta 0.0 for both members and the blend (0.6210518262820993), and `self_check.ensemble_blend_max_abs_drift` is 0.0. So the **blend** curve in the sample-series figure is the scored blend, and I quote it: the best seller's 28-day blend total 2,854.7 against 3,454 actual, and the intermittent series' flat 0.31–0.51 units a day (below 0.5 on 20 of its 21 zero days). The **envelope band**, however, is the per-day min/max of all three members, and `e9_blend_refit.carried_over_note` says the zero-weight `lgbm_pool_store` column carries over from the earlier recursive catalog run. I quote no envelope values. The story's Limits now say so: "the zero-weight member and the other comparison curves carry over from an earlier catalogue run with recursive pooled fits". The docs page already disclosed the carry-over in Artifacts, so this is not a new fact, but it is new in the story. Say no and I will keep only "not a calibrated prediction interval".

**A2. F-02c told as the surprise.** The results section tells it as its own behaviour: the per-store model (0.6219) got weight 0.00, the paired interval [−0.00615, +0.00361] spans zero, and the 0.95 member (0.6225) is beaten by an interval that excludes zero. The next paragraph says why this is not a selection error (per-store averaged 0.652 against 0.640 on the cutoffs). Conclusions turn it into the lesson "a stability screen guards against lucky cutoffs, not near-ties".

**A3. F-02a is resolved by B0.4a.** `_m02_origins` now expects `23.6% to 41.6%` without backticks. The string appears in results prose, Limits and Exact numbers, all as plain text.

**A4. Diagram fences: 4 kept, 2 dropped (neither stale).** I fact-checked every node label against `metrics.json`; all are correct.
- Kept: `02-m5-pipeline` (background, required by `diagramSpecs.test.ts`), `auto-02-demand-forecasting-2` (moved from `data` to `objectives`, where its "choose on past, score once" is the contract), `auto-02-demand-forecasting-3` (training, the screen), `auto-02-demand-forecasting-4` (evaluation, the metric path).
- Dropped: `-1` (objectives), because its candidate list repeats the pipeline's "8 candidates" node and `-3`. Also `-5` (conclusions), a yes/no tree that sat inside Limits and adds nothing the text does not say. No test requires either fence and no spec is deleted. Say keep, and I will put `-1` back in `training` above the pooled-models subsection.

**A5. One figure moved.** `m5_full_per_level_wrmsse` moves from `evaluation` to `results`, where the "gain is largest at the top" behaviour lives. `results` now has 3 figures, the renderer's maximum. `evaluation` has none.

**A6. Two new, mildly unflattering observations from committed artifacts (needs a yes).**
- The best seller is **under**-forecast by about a sixth (blend 2,854.7 vs 3,454 units), while the panel runs +2.2% over. Source: `figures/m5_full_sample_series.json`. I use it in `results` because it is the honest view of one series.
- In the per-level table, the zero-weight per-store model **beats** the blend at total (0.298 vs 0.314), state, store, category and item×store. This appears in the Exact numbers per-level table only, not in prose. It is consistent with the near-tie, but a reader may notice it.

Say no to either and I will drop it. Neither is a new experiment.

**A7. Two sentences are interpretation, and labelled or generic.**
- `eda`: "My reading of what follows is that a model fitted across many series hedges on the quiet ones…". The 0.31–0.51 curve supports it, but the mechanism is not measured, which is why it is labelled.
- `data`: "demand moves with paydays, holidays and seasons" is general domain knowledge, offered as the reason for weekly spacing. It is not a measured claim. Cut it if you prefer.

**A8. `short_version`.** This is the plan's proposal verbatim, 243 characters. It keeps all four README-protected values (`0.6211`, `30.4`, `0.5588`, `0.6974`).

**A9. Docs page structure.**
- All 10 table rows and all 5 PNG lines are byte-identical (checked by script).
- I added a two-paragraph opening scene in "I" before `## What it shows` and kept that heading, which has no inbound anchors.
- `## Key results` now leads with the direct answer and three behaviours, then the table.
- Each figure has a one-line lead-in.
- A new `## Development history` holds the full-panel and capped spike-capture runs, the Huber stop and the earlier 0.6161 blend, under a warning about denominators.
- `## Limits` grows from 2 bullets to 7 to mirror the story. The 2 original bullets are kept byte-identical.

## B. Complete `projects/02-demand-forecasting/story.yaml` (ready to port)

Replace the whole file with this block. `roadmap` is unchanged and copied verbatim, so the block is the full file.

````yaml
project_id: 02-demand-forecasting
short_version: "Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win."
sections:
- id: background
  text_md: |
    On a day when an item sells nothing, repeating last week's sales is right more often than my model is. In Walmart's M5 data most items sell nothing on most days, and a rule that copies last week's zeros forward is hard to beat on exactly those days.

    I built a forecaster for every item in every store of that panel, four weeks ahead, and scored it the way the competition did: errors roll up from single shelf items to the company total and are weighted by revenue (WRMSSE). Nine earlier cutoffs chose a blend of pooled LightGBM models before the final four weeks were scored.

    ```diagram 02-m5-pipeline
    ```

    The final window enters only after the blend is frozen, so the headline reads data the choice never saw.

    On that window the blend scores **0.6211** (95% interval 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. The caveat is the one the opening promised: on zero-sale days the simple rule is right 66.6% of the time, the blend 57.2%.

    **In plain terms:** Against the rule a store would use without a model, this forecaster removes about a third of the error across the whole business. For items that rarely sell, the simple rule should stay in the loop.
  figures: []
- id: objectives
  text_md: |
    The tempting way to run this comparison is to fit every model, score them all on the last four weeks, and ship the winner. With eight candidates and one window, that picks whichever model happened to suit those four weeks, and the score it reports is no longer a test. So before fitting anything I split the job in two: earlier cutoffs choose, and the final window only grades.

    ```diagram auto-02-demand-forecasting-2
    ```

    Every choice in the diagram is made on dates before the scored window, which is what lets the headline count as one read.

    **Beat the rule a planner already has.** The floor repeats each item's last seven days of sales forward. It costs nothing and already captures the weekly rhythm of a supermarket, so a model that cannot beat it across the whole hierarchy has no place in a replenishment system.

    **Prefer a steady model to a lucky one.** A model that is excellent on six cutoffs and poor on three is riskier to ship than one that is good on all nine. So candidates are ranked by their average error across the cutoffs plus one standard deviation of it. A wide swing costs as much as a worse average.

    **Use only what was known at the time.** Every feature is shifted within its own series, so a forecast made at a cutoff sees nothing from after it.

    **Report where the floor still wins.** The official score weights items by revenue, so thousands of cheap, quiet items barely move it. Accuracy on zero-sale days is reported beside it so that weakness cannot hide in the average.

    I kept to this split for the headline. After it was fixed, I read the final window once more to judge a challenger, and the results say what that cost.

    | Target | Why this bar | Result |
    |---|---|---|
    | Beat the seasonal-naive floor across all 12 levels | The rule a planner uses with no model | 0.6211 against 0.8929 official WRMSSE |
    | Use only information available before each forecast | A forecast cannot see its own future | Lags, rolling features and dated cutoffs |
    | Separate selection from the headline | One window cannot both choose and grade | 9 selection cutoffs plus 1 scored window |
    | Report where the floor still wins | Revenue weights hide quiet items | Zero-day accuracy: 66.6% floor, 57.2% blend |
  figures: []
- id: data
  text_md: |
    The panel is Walmart's M5 accuracy data: daily unit sales for 3,049 products in 10 stores across California, Texas and Wisconsin, over more than five years. Each product in each store is one series, 30,490 in all, and every model here forecasts all of them.

    Two series from the same California store show the range. The panel's best seller over the scored window, `FOODS_3_090_CA_3`, sold 3,454 units in those 28 days, well over a hundred a day. The panel's most intermittent series, `HOUSEHOLD_1_336_CA_3`, had gone about 106 days between sales on average, and in the eight weeks before the final cutoff it sold on just four days. Most series sit far closer to the second than the first, and well over half of all series-days are zero.

    The hard part of the data is its shape, not its size. Those series roll up through 12 levels, from item-in-store to item, department, category, store and state, up to a single company total, which makes 42,840 nodes to forecast at once. Each level carries equal total weight, and inside a level each node is weighted by its revenue over the previous four weeks. A miss on the company total therefore counts as much as all 30,490 item-store misses together.

    The cutoffs are weekly. Nine of them, from March to mid-May 2016, each leave at least three years of history and ask for the next four weeks; they choose the models and the blend weights. The tenth, on 22 May 2016, starts the literal M5 competition window, and only the frozen blend is read there. Weekly spacing matters because demand moves with paydays, holidays and seasons, and nine cutoffs spread over two months show whether a model is steady or just right once.

    The source is the Nixtla mirror of the competition archive, pinned by checksum, so a changed byte forces a rebuild rather than a quietly different score. The [dataset card](https://amm-ds.github.io/portfolio/data-registry/m5-nixtla-mirror/) and [Makridakis et al., IJF 2022](https://doi.org/10.1016/j.ijforecast.2021.11.013) describe the original competition.

    | Panel property | Value |
    |---|---|
    | Bottom series (item × store) | 30,490 |
    | Days | 1,969 (2011-01-29 to 2016-06-19) |
    | Rows | 47,649,940 |
    | Zero-demand share | 59.5% |
    | Hierarchy | 12 levels, 42,840 nodes |
    | Stores / categories / departments | 10 / 3 / 7 |
  figures: []
- id: eda
  text_md: |
    The finding that shaped the project was how few series sell regularly. I classified every series by how long it usually goes between sales and how much its sales swing when they happen (the Syntetos-Boylan rule). On history up to the last selection cutoff, 27,736 of the 30,490 series, about 91%, are intermittent. Only 2,754 sell often enough to count as dense.

    That number changed what I measured and what I fitted. Revenue weighting means a cheap item that sells twice a month barely moves the official score, so a model could do badly on most of the panel and still score well. Zero-day accuracy became a reported check beside the headline, not an afterthought. On the modelling side, it is why the candidates include a variant trained with a loss built for sparse counts with many zeros (Tweedie),.

    The three series in the chart beside this section make the classes concrete. The best seller from the data section rises and falls with a clear weekly shape and never hits zero in the eight weeks shown, yet the rule still counts it as erratic because its daily sales swing so widely. The intermittent series is a flat line at zero broken by single sales. A mid-volume household item in a Texas store, `HOUSEHOLD_1_110_TX_2`, is the smooth case, selling around fifteen units a day with no long gaps.

    Those three shapes ask different things of one model. My reading of what follows is that a model fitted across many series hedges on the quiet ones, predicting a fraction of a unit every day rather than committing to zero. Whenever that hedge reaches half a unit on a day that ends at zero, it counts as a miss. That is where the floor's quiet-day advantage comes from, and it never fully went away.

    **In plain terms:** Nine in ten of these products sell only now and then, so a single error score cannot tell the whole story. Quiet days needed their own check from the start.
  figures: [m5_full_sample_series]
- id: training
  text_md: |
    My first plan was one global LightGBM model across all 30,490 series. One model has to serve a product that sells a hundred units a day and one that sells every few months, using the same trees, and it scored worst of the five LightGBM fits on the test window.

    ### Pooled models per group

    The fix I tested was pooling: fit separate models for groups of related series, so a store's or a department's patterns are not averaged away by the whole panel. I fitted three versions: one model for each of the 10 stores, one for each of the 30 store-and-category cells, and one for each of the 7 departments. All three beat the global model on the test window, the best by about 0.04 in official score.

    That gap does not prove pooling is the cause, and I want to be exact about why. The pooled models are direct: they fit one model for each day ahead. The global model is recursive: it forecasts tomorrow, then feeds that forecast back in to predict the day after. The comparison changes grouping and strategy at once. It also reverses an earlier result on a 600-series subset of dense, top-volume items, where pooling left each group too little data, which is why I state the pooling result at full scale only.

    Two other candidates round out the field. A Tweedie variant of the global model, trained for sparse counts, landed between the global model and the pooled ones. Per-series AutoETS, a classical statistical method fitted to each series alone, was the weakest learned model but still well ahead of the floor.

    ### A screen that punishes lucky cutoffs

    A blend chosen by average error alone would favour whichever models happened to suit the nine cutoffs. The screen ranks each of the six eligible candidates by its mean error across the cutoffs plus one standard deviation, keeps the best three, then searches blend weights in steps of 0.05 to minimise the same screen for the blend itself.

    The global model shows how the screen behaves. It was the steadiest of the six by a wide margin, with the smallest swing across cutoffs, but its average was too high, and the per-department model edged it out of the top three by under 0.001 on the screen. Steadiness earns credit; it does not buy a place on its own.

    The weight search then gave 0.95 to the store-and-category model, 0.05 to the per-department model, and nothing to the per-store model, because adding it never lowered the blend's screen. On the nine cutoffs the blend's screen beat its main member's by less than 0.001, so this was always going to be a blend that mostly is one model.

    ```diagram auto-02-demand-forecasting-3
    ```

    The screen in the diagram reads only the nine selection cutoffs, and the weights it produces are the ones the final window scores.

    The selection code combines forecasts before scoring them, so the blend is scored through the full hierarchy like any other candidate rather than by averaging member scores:

    ```python
    def _screen(vals: np.ndarray) -> float:
        vals = np.asarray(vals, dtype=float)
        return float(np.mean(vals) + ENSEMBLE_STABILITY_LAMBDA * np.std(vals))

    def _blend_wrmsse_per_origin(
        member_preds: list[np.ndarray],
        weights_w: np.ndarray,
        origin_ctx: dict[int, dict[str, Any]],
    ) -> np.ndarray:
        out = np.empty(len(origin_ctx))
        for k, o in enumerate(origin_ctx):
            combo = np.zeros_like(member_preds[0][k])
            for wi, p in zip(weights_w, member_preds, strict=True):
                combo += wi * p[k]
            out[k] = origin_ctx[o]["wrmsse_fn"](combo)
        return out
    ```

    Excerpt from [m5_full.py](https://github.com/amm-ds/portfolio/blob/main/projects/02-demand-forecasting/src/demand_forecasting/m5_full.py). Fixed seeds, a fixed group order, pinned packages and single-threaded LightGBM let a re-run reproduce every member and blend score to under one millionth; I have not tested bit identity across platforms.

    The chart beside this section shows what learning costs on quiet days: every LightGBM model over-forecasts slightly, and every learned model loses zero-sale days to the floor.
  figures: [m5_full_pooling_panel]
- id: evaluation
  text_md: |
    A forecast can look good for reasons that have nothing to do with forecasting. Before trusting the score, I listed the ways it could flatter the model and put a control against each.

    **The metric could reward the wrong items.** A plain average error treats a pack of gum like the best seller. The official M5 score scales each node's error by how much that node normally moves from day to day, so a volatile series is not punished just for being volatile, then weights by revenue and gives each level equal total weight. Every candidate, the floor included, passes through the same 42,840 nodes and the same weights.

    ```diagram auto-02-demand-forecasting-4
    ```

    Because the aggregation and weights are identical for every candidate, the ranking compares models, not scoring choices.

    **The average could hide the quiet days.** Beside the official score I report zero-day accuracy, where a forecast below half a unit on a day that sells nothing counts as correct, plus signed bias and the error at the item-store level alone. These are the checks that showed the floor's advantage, which the official score alone would have hidden.

    **One window could be lucky.** A single four-week window is one draw from a seasonal year. The nine selection cutoffs show how the blend behaves across two months, and the stability screen penalises a model whose score swings between them. They are support, not independent tests, because they chose the model.

    **The interval could be read as more than it is.** The interval around the headline resamples the hierarchy nodes of the one scored window. It says how much the score depends on which nodes happen to be in the panel, not how it would vary from month to month. For comparisons between models I used paired intervals over the same nodes, which is the fair way to ask whether one model beats another.

    **The comparison could flatter the result.** The M5 winner used the same final window under a different training protocol, and [Nixtla's M5 evaluation](https://nixtlaverse.nixtla.io/datasetsforecast/m5.html.md) reports about 0.520 for it against 0.621 here, roughly 19% worse for this project. I claim no leaderboard standing; the supported comparison is against the floor on identical inputs.

    **A score could be mistaken for savings.** Stockouts, promotions and returns sit outside the model, so nothing here measures money saved or safety stock avoided.
  figures: []
- id: results
  text_md: |
    The blend beat the floor clearly, and almost all of that came from one model. On the competition window, scored once after the blend was frozen, it reaches official WRMSSE **0.6211** (95% node-bootstrap interval 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. The paired interval on that gap runs from a 27.6% to a 33.6% cut, so the win over the floor is not in doubt.

    The test result also lands where the selection cutoffs pointed. The blend beat the floor at all nine of them, by 23.6% to 41.6%, and the test cut sits inside that range. Those cutoffs chose the model, so this is consistency, not independent confirmation.

    **The gain is largest at the top of the hierarchy.** At the company total the blend's error is 44% below the floor's. At the item-store leaves the cut is about a quarter in relative terms but the largest in absolute terms, and every learned model lands within a few hundredths of the others there. Single items in single stores stay noisy for everyone.

    The best seller from the data section shows what that looks like on one series. The blend follows its weekly rise and fall closely, but its forecasts for the 28 days add up to about 2,850 units against 3,454 sold, roughly a sixth short. The panel as a whole runs slightly the other way, about 2% over.

    **The best single model on the test window got zero weight.** The per-store model, the one the weight search dropped, scored 0.6219, behind the blend by under 0.001. The paired interval on that gap runs from 0.0062 in the blend's favour to 0.0036 against it, so the two are tied.

    The dropped model even has slightly lower bottom-level error and bias. The member that carries 0.95 of the weight scored 0.6225, and against that member the blend's small edge does hold up.

    Nothing went wrong in the selection. On the nine cutoffs the per-store model averaged clearly worse than the store-and-category model, and the screen followed that evidence. The test window reversed the order of two near-identical models, which no screen can prevent.

    **On quiet days, the floor still wins.** On days with zero sales, repeating last week is right 66.6% of the time against 57.2% for the blend, and every learned candidate trails the floor. Revenue weights keep this out of the official score, which is why it is reported beside it, and it is the caveat to carry with the headline.

    The intermittent series from the data section shows the blend's side of the trade. It predicts a flat 0.3 to 0.5 units every day of the window. That scores nearly all of its zero days as correct, but it never commits to a sale on the seven days that did sell, the busiest of them five units.

    **One challenger looked better until the final window.** The goal was to catch the spikes in erratic series, which sell regularly but swing widely. I built an arm that up-weights each series' busiest days and routed 674 of them to it, a choice made on the selection cutoffs alone. There it looked marginally better than the champion.

    The adoption gate then scored it on the final window: a regression of 0.0025 in official score, with an interval of 0.0018 to 0.0031, about four times the noise band. I rejected it, and the champion did not change. That check was a second use of the scored window after the headline was fixed. I report it because the window is no longer untouched, even though it only confirmed the result. A later Huber-loss challenger never got that far: it lost badly on the first selection cutoff and was stopped there.

    The whole committed evaluation logged about 375 hours of summed compute across all fits, which is not wall-clock time.

    The tables give every candidate on the scored window and the paired differences behind the claims above. The charts rank the candidates, break the score down by hierarchy level, and plot the nine selection cutoffs.

    | Candidate | Official WRMSSE | vs floor | Bottom WAPE | Bias | Zero-day accuracy |
    |---|---:|---:|---:|---:|---:|
    | Blend (`convex_ensemble`) | **0.6211** | **−30.4%** | 0.7623 | +0.0222 | 57.2% |
    | Per store (`lgbm_pool_store`, weight 0.00) | 0.6219 | −30.3% | 0.7617 | +0.0177 | 57.8% |
    | Per store × category (`lgbm_pool_storecat`, weight 0.95) | 0.6225 | −30.3% | 0.7626 | +0.0228 | 57.2% |
    | Per department (`lgbm_pool_dept`, weight 0.05) | 0.6459 | −27.7% | 0.7615 | +0.0116 | 57.4% |
    | Tweedie global (`lgbm_tweedie`) | 0.6473 | −27.5% | 0.7642 | +0.0122 | 56.6% |
    | Global, recursive (`lgbm`) | 0.6601 | −26.1% | 0.7626 | +0.0041 | 58.1% |
    | AutoETS (`auto_ets`) | 0.7093 | −20.6% | 0.7710 | −0.0063 | 60.9% |
    | Floor (`seasonal_naive`) | 0.8929 | — | 0.9159 | −0.0120 | 66.6% |

    | Paired difference, blend minus … (41,957 nodes, 2,000 resamples) | Point | 95% interval | Reading |
    |---|---:|---:|---|
    | Floor | −0.2718 | [−0.3000, −0.2461] | Clear win (relative −33.6% to −27.6%) |
    | Per department | −0.02481 | [−0.04428, −0.00938] | Small, real edge |
    | Per store × category (0.95 member) | −0.00147 | [−0.00208, −0.00084] | Tiny, real edge |
    | Per store (zero weight) | −0.00087 | [−0.00615, +0.00361] | Spans zero: a near-tie |

    **In plain terms:** The blend is a safe default for forecasting this hierarchy, because it beats the simple rule at every level by a wide margin. It does not beat the best single pooled model by any margin I can measure, and for items that rarely sell the simple rule is still the better guess.
  figures: [m5_full_candidate_ranking, m5_full_per_level_wrmsse, m5_full_selection_origins]
- id: conclusions
  text_md: |
    ## What I would reuse

    The spike-capture challenger taught the most expensive lesson. On the nine selection cutoffs it beat the champion's screen, narrowly, so selection alone would have shipped it. Only the final window showed it regressing beyond noise, and reading that window to find out spent the one clean test I had. **If you add a challenger after the headline is fixed, gate it on cutoffs before the test window, or accept that checking it spends the window.** The later Huber challenger followed that rule and was stopped on the first selection cutoff, at no cost to the test.

    **Report zero-day accuracy beside the aggregate.** When most series are intermittent, a revenue-weighted score can improve while the model gets worse on most of the catalogue. Here the floor wins quiet days by about nine points, and only the separate check shows it.

    **A stability screen guards against lucky cutoffs, not near-ties.** The screen picked a sound blend, and the test window still preferred a model it had dropped, by under 0.001. If two candidates sit that close, report the paired interval against the best single model and call it a tie when it spans zero.

    **Change one thing at a time when comparing model families.** The pooled models beat the global one, but they also switched from recursive to direct forecasting, so I cannot credit pooling alone. On a 600-series subset the result ran the other way. A structural claim needs a controlled comparison at the scale where it will be used.

    **Pin everything that can drift.** A checksum on the data, pinned packages, fixed seeds and single-threaded fitting made a full re-run reproduce every score to under one millionth. That is what let the demo serve exactly the blend that was scored.

    ## Limits

    - **One scored window.** Members and weights were chosen on nine selection cutoffs, and the headline comes from a single 28-day window. Its node-bootstrap interval [0.5588, 0.6974] (41,957 valid nodes, 2,000 resamples) covers which nodes are in the panel, not variation across months. On the nine selection cutoffs the blend beat the floor every time, by 23.6% to 41.6%; those cutoffs are not independent tests.
    - **Near-tie with the best single model.** The blend's edge over the zero-weight per-store model is −0.00087 with paired 95% interval [−0.00615, +0.00361] (seed 3646), spanning zero. Against the floor the paired gap is −0.2718 [−0.3000, −0.2461].
    - **Second use of the test window.** The spike-capture adoption gate read the scored window after the headline was fixed: +0.0025 WRMSSE, interval [0.0018, 0.0031]. The champion did not change, but the window is no longer untouched.
    - **Quiet days.** On zero-actual days the floor is right 66.6% of the time against 57.2% for the blend. Scaling to the full hierarchy does not solve intermittent demand.
    - **Pooling is not isolated.** Pooled arms are direct and the global arm is recursive, so their gap mixes grouping with forecasting strategy. A 600-series subset of dense, top-volume items measured the opposite.
    - **Demo band.** The demo and sample-series band is the per-day minimum and maximum of the blend members, not a calibrated prediction interval with measured coverage. The two weighted members were refit under the scored configuration; the zero-weight member and the other comparison curves carry over from an earlier catalogue run with recursive pooled fits.
    - **Not benchmarked.** N-HiTS, TFT and Chronos-class foundation models are not tested. There is no hierarchical reconciliation arm (MinT or ERM); forecasts aggregate bottom-up only.
    - **No external rank.** Nixtla reports the M5 winner at about 0.520 against 0.621 here, under a different training protocol. No leaderboard equivalence is claimed.
    - **No savings claim.** Stockouts, promotions and returns are unmodelled, so no savings or safety-stock claim follows.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/02-demand-forecasting/) holds every supporting chart, and the [live demo](https://amm-ds.github.io/portfolio/demos/forecast-workbench/) serves the scored 0.6211 blend on 48 catalogue series. Earlier blend history is recorded in DESIGN.md.

    ## Exact numbers

    Scored window (origin 2016-05-22, days 2016-05-23 to 2016-06-19): blend official WRMSSE 0.6211 (0.62105) against seasonal-naive 0.8929, −30.4%; node-bootstrap level 95% CI [0.5588, 0.6974] over 41,957 valid nodes (2,000 resamples, seed 3543, `headline_interval.json`). Paired node bootstraps over the same nodes (`paired_intervals.json`): blend minus floor −0.2718 [−0.3000, −0.2461], relative −30.4% [−33.6%, −27.6%] (seed 3643); minus `lgbm_pool_storecat` −0.00147 [−0.00208, −0.00084] (seed 3644); minus `lgbm_pool_dept` −0.02481 [−0.04428, −0.00938] (seed 3645); minus `lgbm_pool_store` −0.00087 [−0.00615, +0.00361] (seed 3646, spanning zero, a near-tie).

    Ensemble: `lgbm_pool_storecat × 0.95 + lgbm_pool_store × 0.00 + lgbm_pool_dept × 0.05`, the best three of six eligible candidates by mean + 1.0 × population standard deviation of per-cutoff official WRMSSE over nine cutoffs; a 0.05 simplex grid minimises the same screen. Selection screens: `lgbm_pool_storecat` 0.6939 (mean 0.6400, spread 0.0540), `lgbm_pool_store` 0.7073, `lgbm_pool_dept` 0.7278, `lgbm` 0.7287 (spread 0.0347, the smallest), `lgbm_tweedie` 0.7603, `auto_ets` 0.8042; blend 0.6938. Spread (population standard deviation over the nine cutoffs): blend 0.0538, `lgbm_pool_store` 0.0549, `lgbm_pool_storecat` 0.0540, `lgbm_pool_dept` 0.0470, `lgbm_tweedie` 0.0555, `lgbm` 0.0347, `auto_ets` 0.0525, `seasonal_naive` 0.0577 (screen 1.0196). Blend-vs-floor reduction on the nine selection cutoffs: 23.6% to 41.6%.

    Official WRMSSE by hierarchy level on the scored window:

    | Level | Blend | Per store (best single) | Floor |
    |---|---:|---:|---:|
    | Total | 0.314 | 0.298 | 0.560 |
    | State | 0.406 | 0.396 | 0.673 |
    | Store | 0.461 | 0.456 | 0.718 |
    | Category | 0.366 | 0.365 | 0.623 |
    | Department | 0.461 | 0.475 | 0.708 |
    | State × category | 0.482 | 0.484 | 0.760 |
    | State × department | 0.565 | 0.577 | 0.829 |
    | Store × category | 0.541 | 0.542 | 0.801 |
    | Store × department | 0.636 | 0.643 | 0.888 |
    | Item | 1.110 | 1.115 | 1.392 |
    | State × item | 1.070 | 1.071 | 1.380 |
    | Item × store | 1.042 | 1.041 | 1.383 |

    Total has the largest relative cut against the floor (43.9%, an absolute gap of 0.246); item × store has the largest absolute gap (about 0.341). At the three item-grain levels learned candidates score 1.04 to 1.15 (AutoETS 1.15 at item level) and the floor 1.38 to 1.39. Zero-day accuracy: floor 66.6%, blend 57.2%; blend bias +2.2% of mean actual sales.

    Spike-capture challenger (`erratic_refinement` in `metrics.json`): peak arm up-weights each series' top-decile demand days (weight 3.0 chosen on the selection screen, 0.6792 vs 0.6844 for 2.0); 674 of 2,288 erratic dense series (ADI < 1.32, CV² ≥ 0.49) routed to it on selection cutoffs only. Selection screen 0.6922 (routed) vs 0.6938 (champion). Scored window: routed 0.6235 vs 0.6211, +0.0025 (0.00249) [0.0018, 0.0031] (paired bootstrap seed 3343, [0.00178, 0.00307]), noise band 0.00064, about 3.9 times over; erratic win rate vs floor 82.5% vs 82.6% (1,887 vs 1,890 of 2,288). Gate rejected; champion kept. Huber challenger (`erratic_challenger.json`): 0.8683 vs 0.7409 for the champion at the first selection cutoff (2016-03-20); stopped there. An earlier capped run (2,000 series, recursive) also regressed: +0.0204 against a noise band of about ±0.0106.

    Compute: `evaluation_metadata.json` records 1,348,530.6 seconds of summed runtime across candidates and cutoffs; no supported single-machine wall-clock duration is committed. Reproduction: a refit of the two weighted members at the scored cutoff matched member and blend scores to under `1e-6` (`evaluation_metadata.json` `e9_blend_refit.reproduction`, absolute delta 0.0).

    Worked-example series (`catalog_meta.json`, `figures/m5_full_sample_series.json`): `FOODS_3_090_CA_3`, volume rank 0, 3,454 units in the scored window, erratic (ADI 1.23, CV² 0.68), blend total 2,854.7; `HOUSEHOLD_1_336_CA_3`, intermittency rank 0, ADI 105.86, 4 selling days of 56 before the cutoff, 18 units on 7 of 28 scored days, blend 0.31 to 0.51 units a day (below 0.5 on 20 of its 21 zero days, at most 0.47 on selling days); `HOUSEHOLD_1_110_TX_2`, volume rank 260, smooth (ADI 1.10), 408 units in the scored window.

    ## Protocol

    - Panel (`m5_full_v1`): 30,490 bottom series × 1,969 days, 47,649,940 rows, 59.5% zero days; 12 hierarchy levels and 42,840 revenue-weighted nodes. Source: Nixtla `datasetsforecast` mirror, pinned by `SHA-256` in `data_m5/`.
    - Cutoffs: 10 weekly origins with 7-day spacing. Nine from 2016-03-20 through 2016-05-15 select; 2016-05-22 starts the 28-day scored window. Minimum training history is 1,096 days.
    - Candidates: eight in total, five of them LightGBM. The global arm (`lgbm`) is recursive; the pooled arms (10 store, 30 store × category and 7 department groups) are direct, one model per horizon day. `lgbm_tweedie`, `auto_ets`, `seasonal_naive` (the last seven days repeated) and `convex_ensemble` complete the set.
    - Features: lags 1/7/14/21/28; rolling means over 7/28/56/84 days; rolling standard deviations over 7/28 days at lag 1 and 7 days at lag 7; an expanding mean; calendar fields, price, events and SNAP food-assistance flags. Tuned settings use seed 42; LightGBM runs single-threaded with fixed group order.
    - Metrics: official hierarchical WRMSSE (per-node RMSSE against train-window day-to-day variation, weights from revenue over the preceding 28 days, equal total per level), bottom WAPE, signed bias, stability (population standard deviation over the nine cutoffs), per-level WRMSSE, and zero-day accuracy (a forecast below 0.5 on a zero-actual day is correct). Syntetos-Boylan thresholds 1.32 (ADI) and 0.49 (CV²) identify 2,754 dense and 27,736 intermittent series on history to the last selection cutoff.
    - Intervals: seeded node bootstraps over the 41,957 valid nodes of the scored window, 2,000 resamples, percentile 2.5/97.5; paired versions resample (weight, RMSSE, RMSSE) triples together.
    - Files: `reports_m5_full/metrics.json`, `evaluation_metadata.json`, `headline_interval.json`, `paired_intervals.json`, `erratic_challenger.json`; worked examples from `catalog_meta.json` and `figures/m5_full_sample_series.json`. The demo catalog is 48 series (24 top-volume, 24 hardest-intermittent); its `catalog_forecasts.parquet` is local-only.

    **In plain terms:** For a hierarchy like Walmart's, a screened blend of pooled models is a sound replacement for repeating last week's sales everywhere except the quietest shelves. The open work is a challenger that beats it on the selection cutoffs without giving back quiet-day accuracy, tested before the final window is read.
  figures: []
key_concepts:
- "**Official hierarchical WRMSSE:** The competition score rolls every forecast up through 12 levels, scales each node's error by how much it normally moves, and weights nodes by revenue with equal total weight per level."
- "**Seasonal-naive floor:** Repeating each series' last seven days of sales forward. It costs nothing, captures the weekly rhythm, and still wins most zero-sale days."
- "**Pooled models:** One LightGBM model per store, per store-and-category cell or per department. They beat the single global model here, but they also forecast directly rather than recursively, so pooling alone is not proven to be the cause."
- "**Stability screen:** Candidates are ranked by mean error across nine past cutoffs plus one standard deviation, so a model that is steady beats one that was right once."
- "**Intermittent demand:** A series that sells only now and then. About nine in ten series here are intermittent, which is why zero-day accuracy is reported beside the headline."
- "**Test-window disclosure:** The headline comes from one scored read of the final window. A later challenger check read it again; that second use is reported, and the champion did not change."
roadmap:
- status: shipped
  title: Pin the full M5 panel
  detail: 30,490 series checksum-pinned; 9 selection origins plus 1 test origin.
- status: shipped
  title: Screen one compact convex blend
  detail: Best three of six arms; 0.95/0.00/0.05 leaves two active fits.
- status: shipped
  title: Score the champion on test
  detail: Official test WRMSSE 0.6211; later challenger gate disclosed.
- status: shipped
  title: Publish the spike-capture negative result
  detail: Erratic routing rejected by the adoption gate; the champion stands.
- status: next
  title: Gate a new erratic challenger
  detail: 'Gate: beat 0.7409 on origin 1 with no zero-day accuracy loss.'
figure_captions:
  m5_full_candidate_ranking: "All 8 candidates ranked by official hierarchical WRMSSE on the competition window across 42,840 revenue-weighted nodes; lower is better. The blend leads at 0.6211, the best single pooled model scores 0.6219, and repeating last week's sales scores 0.8929. Whisker: node-bootstrap 95% interval of the blend's score; other bars have none."
  m5_full_sample_series: "Three catalogue series at the 2016-05-22 cutoff: the panel's best seller, its most intermittent series and a smooth mid-volume item, each with 56 days of history, the 28 actual days and the scored 0.6211 blend. The shaded band is the per-day minimum and maximum of the blend members, not a calibrated interval."
  m5_full_per_level_wrmsse: "Official WRMSSE at each of the 12 hierarchy levels for the blend, the floor and the best single model. Each level carries equal total weight. The company total has the largest relative cut against the floor (43.9%); item-in-store has the largest absolute gap (about 0.341)."
  m5_full_pooling_panel: "All eight candidates on the scored window. Left: signed bias as a percentage of mean actual sales, where positive means over-forecasting. Right: accuracy on zero-sale days, where a forecast below 0.5 counts as correct. The floor leads at 66.6% against 57.2% for the blend."
  m5_full_selection_origins: "Official WRMSSE at each of the nine selection cutoffs for the blend, the best single model on test and the floor. These cutoffs chose the model, so they are selection evidence, not independent tests."
````

## C. Complete `docs/projects/02-demand-forecasting.md` (ready to port)

````markdown
# 02 · Demand Forecasting

**Domain:** time-series forecasting · **Data:** Walmart M5 accuracy track at
full scale (30,490 daily store-item series) · **Status:** working showcase on
the standard platform (flagships: [01](01-rag-agent.md), [07](07-open-data-mobility.md))

> Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting)

On a day when an item sells nothing, repeating last week's sales is right more
often than my model is. In Walmart's M5 data most items sell nothing on most
days, and a rule that copies last week's zeros forward is hard to beat on
exactly those days.

I built a forecaster for every item in every store of that panel, four weeks
ahead, and scored it the way the competition did: errors roll up from single
shelf items to the company total and are weighted by revenue. Nine earlier
cutoffs chose a blend of pooled LightGBM models before the final four weeks
were scored once. The blend removes about a third of the simple rule's error
across the whole hierarchy, ties the best single pooled model, and still loses
quiet days to the simple rule.

## What it shows

Production-depth demand forecasting measured with the official M5 metric. I
compared global and multi-level pooled LightGBM fits (per store, per
store×category, and per department), a Tweedie-loss variant for skewed
intermittent demand, per-series AutoETS, and a seasonal-naive floor, combined
them with a stability-screened convex ensemble, and scored every candidate
through the full 12-level, 42,840-node hierarchy with revenue weights.
Reproducible under pinned packages from sha-pinned data (cross-platform bit
identity is not tested); the committed 10-origin evaluation logs 1,348,530.6
seconds of summed compute, not wall-clock time.

## Protocol (`m5_full_v1`, committed `reports_m5_full/`)

The full bottom-level panel (30,490 series × 1,969 days, 2011-01-29..2016-06-19,
zero share 59.5%) is evaluated over 10 weekly rolling origins (7-day spacing,
min 1,096 days of history), forecasting 28 days. The first nine origins select
the ensemble (stability screen: mean + 1.0 × population std of per-origin
official WRMSSE); the last origin — the literal M5 competition window
(2016-05-23..2016-06-19) — is scored once. The machine-readable record is
`reports_m5_full/evaluation_metadata.json`; hierarchy nodes derive from the
panel's own item/department/category/store/state structure (42,840 nodes), and
level weights are the preceding 28 days' revenue — the official scheme.

## Key results — official hierarchical WRMSSE on the competition window

The blend beats the floor clearly, and almost all of that comes from one model.
Scored once on the competition window, it reaches 0.6211 against the
seasonal-naive floor's 0.8929, a −30.4% change on the same full hierarchy; the
paired interval on that gap is −0.2718 [−0.3000, −0.2461]. The internal
baseline is the supported comparison. Three behaviours sit behind the number.

- **The hierarchy is the hard part.** The ensemble's biggest edge sits at the
  aggregate levels (total 0.314 vs floor 0.560; store level 0.461 vs 0.718).
  At the item×store leaves every learned candidate lands at 1.041–1.074 while
  the floor scores 1.383: intermittent leaves stay noisy for everyone. The
  wider 1.04–1.15 range across item-grain levels is driven by AutoETS's 1.15 at
  item level, not by the item×store candidates.
- **The best single model got zero weight.** The per-store fit scores 0.6219
  and carries weight 0.00. The blend's −0.00087 [−0.00615, +0.00361] edge over
  it spans zero, a near-tie; the 0.95-weight member scores 0.6225, and the
  blend's edge over that member holds.
- **Quiet days still favour the floor.** 91% of the panel is intermittent
  (27,736 of 30,490 series by ADI/CV²). On zero-actual days the naive floor
  still wins (66.6% vs 57.2% accuracy); full scale prices that in instead of
  solving it.

One protocol exception travels with the headline: a later spike-capture
adoption gate read the competition window a second time. It rejected the
challenger and the champion did not change (see Development history).

Lower is better; weights are revenue-based across all 42,840 nodes.

| candidate | official WRMSSE | vs floor |
|---|---|---|
| seasonal_naive (floor) | 0.8929 | — |
| auto_ets | 0.7093 | −20.6% |
| lgbm (global) | 0.6601 | −26.1% |
| lgbm_tweedie | 0.6473 | −27.5% |
| lgbm_pool_storecat | 0.6225 | −30.3% |
| lgbm_pool_store | 0.6219 | −30.3% |
| lgbm_pool_dept | 0.6459 | −27.7% |
| **convex_ensemble (champion)** | **0.6211** | **−30.4%** |

Ensemble composition (selection screen, test never consulted): lgbm_pool_storecat
× 0.95 + lgbm_pool_store × 0.00 + lgbm_pool_dept × 0.05.

- **Pooled direct fits beat the recursive global fit at full scale.** All three
  pooled fits beat the single global model (0.6219–0.6459 vs 0.6601) in this
  committed run. Because the pooled arms are direct and the global arm
  recursive, this does not isolate pooling as the cause; the 600-series subset
  measured the opposite, which is why I state the conclusion at full scale
  only.
- **The external anchor keeps the result humble.** The M5 winner used the same
  final window but a different training protocol;
  [Nixtla's M5 evaluation](https://nixtlaverse.nixtla.io/datasetsforecast/m5.html.md)
  reports about 0.520 WRMSSE against 0.621 here, roughly 19% worse for this
  project. No leaderboard equivalence is claimed.

## Figures

Every candidate on the scored window, with the only interval on the blend's level.

![Official WRMSSE on the competition window, ranked across all 8 candidates and 42,840 hierarchy nodes. Whisker shows the seeded node-bootstrap 95% CI of the blend level [0.5588, 0.6974]; other bars have none.](../assets/projects/02-demand-forecasting/m5_full_candidate_ranking.png){ width="100%" }

The blend beats the floor at every one of the 12 levels, by most at the top.

![Per-level official WRMSSE on the competition window comparing the convex ensemble, seasonal-naive floor, and best single pooled fit across all 12 hierarchy levels.](../assets/projects/02-demand-forecasting/m5_full_per_level_wrmsse.png){ width="100%" }

Every learned model loses zero-sale days to the floor, and the LightGBM models over-forecast slightly.

![Signed bias and zero-day accuracy across all 8 candidates on the 30,490 bottom series: the seasonal-naive floor wins zero-actual days (66.6% vs 57.2%) while the blend over-forecasts slightly (+2.2% bias).](../assets/projects/02-demand-forecasting/m5_full_pooling_panel.png){ width="100%" }

The blend beat the floor at all nine selection cutoffs, which chose it and are not independent tests.

![Official WRMSSE across the nine rolling selection origins (selection data, not independent tests) for the blend, best single on test, and seasonal-naive floor.](../assets/projects/02-demand-forecasting/m5_full_selection_origins.png){ width="100%" }

The best seller, the most intermittent series and a smooth mid-volume item, each against the scored blend.

![Three catalog series at origin 2016-05-22 (top-units, hardest intermittent, and mid-volume): 56-day history, 28-day actuals, and the committed 0.6211 blend with its member envelope (not a calibrated prediction interval).](../assets/projects/02-demand-forecasting/m5_full_sample_series.png){ width="100%" }

## Artifacts

- Metrics + protocol: `reports_m5_full/metrics.json` · `evaluation_metadata.json`
- Headline node-bootstrap interval: `reports_m5_full/headline_interval.json`
- Paired blend-vs-floor and blend-vs-member node-bootstrap intervals: `reports_m5_full/paired_intervals.json` (blend vs `seasonal_naive` −0.2718 [−0.3000, −0.2461]; blend vs `lgbm_pool_storecat` −0.00147 [−0.00208, −0.00084]; blend vs `lgbm_pool_dept` −0.02481 [−0.04428, −0.00938]; blend vs `lgbm_pool_store` −0.00087 [−0.00615, +0.00361], seed 3646, spanning zero — a near-tie; 41,957 valid nodes, 2,000 resamples)
- Full evaluation report (embedded interactive figures):
  `reports_m5_full/report.html` — also served by the showcase API at
  `/projects/02-demand-forecasting/report`
- Interactive figure payloads: `reports_m5_full/figures/`
- Live-demo payload: `reports_m5_full/demo_payload.json` (schema v4,
  forecast-workbench)
- Demo catalog: committed `reports_m5_full/catalog_meta.json` (48 series — 24
  top-volume + 24 hardest-intermittent, balanced across store/category cells);
  the backing `reports_m5_full/catalog_forecasts.parquet` is local-only and
  gitignored (`*.parquet`), and non-refit demo columns carry over from earlier
  recursive pooled fits per `catalog_meta.json`
- Data: full panel sha-pinned in `data_m5/` (PROVENANCE.md, Nixtla
  `datasetsforecast` mirror); story: `story.yaml`

## Development history

The numbers in this section come from challengers and earlier runs with
different windows, series counts or protocols. Do not combine them with the
final results above.

- **Spike-capture routing (rejected, full panel).** An arm that up-weights each
  series' busiest days was routed to 674 of the 2,288 erratic series on the
  selection origins only, where it looked marginally better (screen 0.6922 vs
  0.6938). The adoption gate then read the competition window: +0.0025
  WRMSSE, CI [0.0018, 0.0031], a disclosed second use of the window. The gate
  rejected it and the champion stands.
- **Spike-capture routing (rejected, capped window).** An earlier capped run of
  2,000 series on the same window, with recursive pooled fits, also regressed
  (+0.0204).
- **Huber challenger (stopped at selection).** A Huber-loss arm for erratic
  series was stopped at the first selection origin (0.8683 vs 0.7409) and
  never reached the competition window. Neither challenger replaced the
  champion.
- **Earlier blend.** An earlier 0.6161 blend chosen on two selection origins
  served the demo before the two weighted members were refit; DESIGN.md
  records that history.

## Limits

- The headline level carries a seeded node-bootstrap interval [0.5588, 0.6974] over the 41,957 valid nodes (2,000 resamples) of one scored window; members and weights use nine selection origins, which are not independent tests.
- The −0.00087 WRMSSE edge of the `convex_ensemble` over `lgbm_pool_store` has paired node-bootstrap 95% CI `[−0.00615, +0.00361]` (seed 3646, spanning zero — a near-tie; the `-0.2718` edge over `seasonal_naive` has CI `[-0.3000, -0.2461]`).
- The spike-capture adoption gate was a second use of the competition window (+0.0025 WRMSSE, CI [0.0018, 0.0031]); the champion did not change.
- On zero-actual days the floor still wins, 66.6% versus 57.2% accuracy.
- Pooled arms are direct and the global arm recursive, so the pooling result does not isolate pooling; the 600-series subset measured the opposite.
- The demo envelope is member spread, not a calibrated interval. Neural global models (N-HiTS/TFT/foundation) are not benchmarked; the M5 headline has no hierarchical reconciliation (MinT/ERM) arm and aggregates forecasts bottom-up only; stockouts, promotions, and returns remain unmodeled, so no savings claim follows.
- `reports_m5_full/catalog_forecasts.parquet` is local-only and gitignored (`*.parquet`); the Forecast workbench serves the committed 48-series `demo_payload.json` catalog subset rather than all 30,490 panel series.

## Links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting/README.md) —
  design summary, final numbers, reproduce commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting/DESIGN.md) —
  requirements, options considered, protocol decisions, changelog
- Dataset card: [Walmart M5 (Nixtla mirror)](../data-registry/m5-nixtla-mirror.md)
- Drift response runbook: [drift-response.md](../runbooks/drift-response.md)
- Source: `projects/02-demand-forecasting/src/demand_forecasting/`
````

## D. Containment edits outside the two files

New `short_version` (243 characters):

```text
Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win.
```

1. **Root `README.md`**, Projects row 02 (`README.md:51`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: …` and the rest of the row.
2. **`docs/projects/index.md`**, row 02 (`docs/projects/index.md:14`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave the `<br>Pinned: …` tail untouched; it carries the protected `ensemble official WRMSSE 0.6211`.
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

## E. Self-check, scratch gates and truth ledger

### E.1 Rubric (guide § 10.1)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | `background` opens on the paradox from the plan: the simple rule beats the model on zero-sale days. The first sentence has no number. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: the global model fails (worst of five LightGBM fits), pooling is the fix, evidence about 0.04, then the honest confound. The screen: lucky cutoffs are the failure, mean + 1 SD is the fix, the global and department arms are the example, and blend vs member (< 0.001) is the evidence. `evaluation`: six threats, each with its control. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: `FOODS_3_090_CA_3`, `HOUSEHOLD_1_336_CA_3`. `eda`: the same two plus `HOUSEHOLD_1_110_TX_2`. `training`: screen values for the global and department arms. `evaluation`: the Nixtla anchor. `results`: both series curves and both challengers. `conclusions`: spike capture and Huber. Protocol names `catalog_meta.json`, `figures/m5_full_sample_series.json`, `metrics.json`, `erratic_challenger.json`. The 01-style "As an illustration" label is not needed, because every example is real. |
| 4 | ≤ 4 numbers per narrative paragraph | **Pass** | A scripted count (series-ID digits excluded) finds two paragraphs over 4, both headline-with-CI paragraphs (background 8, results 8), as § 3 allows. |
| 5 | Each caveat once, fully, where it bites | **Pass** | Quiet days: full in `results`, in Limits. Background states it once as the headline caveat, and `eda`/`objectives` explain why it is measured. Near-tie: `results` + Limits. Second use of the window: `results` + Limits, with a one-line pointer in `objectives`. Pooling confound: `training` + Limits. Interval scope: `evaluation` + Limits. |
| 6 | Each card adds a consequence | **Pass** | Background: "about a third", and keep the simple rule for rare sellers (0 numbers). EDA: quiet days need their own check. Results: safe default, no measurable edge over the best single model. Conclusions: replace the rule except on the quietest shelves, and the open work. No intervals or run codes. Background and results cards have 0 digits, conclusions 0, eda 0. |
| 7 | Every number accounted for | **Pass** | See E.3. |

### E.2 Scratch gate results

Scratch copy: the §B file at `<scratch>/projects/02-demand-forecasting/story.yaml`, outside the repo.

- `uv run python scripts/lint_story_language.py --projects-root <scratch>/projects`: **0 errors, 0 warnings.** Earlier iterations raised a background cap error (230 words) and density advisories in `data`, `results` and `background`, plus one parenthetical warning in `training`. All were fixed by trimming, not by moving numbers out of the story.
- `portfolio_core.story.load_story` on the scratch copy: schema valid, 8 sections, `short_version` 243 characters.
- Protected strings in the scratch `story.yaml`: `0.6211` ×11, `30.4` ×12, `0.5588` ×5, `0.6974` ×5, `23.6% to 41.6%` ×3.
- `roadmap` block diffed against the current file: identical.
- `check_short_copy.docs_opening_blockquote(...).contains(short_version)` on §C: **True**.
- Docs table rows (10) and image lines (5) present byte-identical: confirmed by script.
- Diagram fences kept (`02-m5-pipeline`, `auto-02-demand-forecasting-2/3/4`) are all registered, each is used once, and `02-m5-pipeline` stays in `background`.
- "we", "our", "the owner" and "the author": 0 in both files. No figure IDs in prose (lint clean). No `(#sec-…)` links.

Not run, because they need the real files in place: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_docs.py`, `mkdocs build --strict`, `npm test` and `npm run build`. Those are Kimi's port gates.

### E.3 Truth ledger (guide § 10.2)

Method: extract every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`) and every backticked span from the current `story.yaml` and docs page, then search the new file for each one.

**Docs page:** 0 numeric misses and 0 backtick misses.

**`story.yaml` numeric misses (14), all formatting or fence variants:**

| Old token(s) | Disposition |
|---|---|
| `-0.2718`, `-0.3000`, `-0.2461`, `-0.00147`, `-0.00208`, `-0.00084`, `-0.02481`, `-0.04428`, `-0.00938`, `-0.00087`, `-0.00615`, `-27.6`, `-33.6` (ASCII hyphen, old Limits) | Formatting variant: the same values with U+2212 are in Limits, Exact numbers and the paired-difference table. 02 has no ASCII-sensitive protected string. |
| `-5` | From the fence id `auto-02-demand-forecasting-5`, which was dropped (A4). Not a value. |

**`story.yaml` backtick misses:** the 10 ASCII-minus spans above (formatting variants), and `95/5`. That phrase ("a 95/5 blend") was replaced by the explicit weights 0.95 / 0.00 / 0.05, which appear in prose, the table and Exact numbers.

**Claims changed on purpose:**
- "Next, we … ([X →](#sec-…))" ×7 and all "we": removed.
- Figure IDs in prose (`m5_full_sample_series`, `m5_full_pooling_panel`, `m5_full_per_level_wrmsse`, `m5_full_candidate_ranking`, `m5_full_selection_origins`): removed. They stay as `figures:` and caption keys.
- "Select three pooled members, although the winning weights leave only two active": now told as the zero-weight surprise (A2).
- The old EDA line "the mid-volume example is smooth with no zero days" was true only for the 56+28 days shown. Its ADI of 1.10 implies zero days in full history, so the new text says "around fifteen units a day with no long gaps".

**Values added from committed artifacts (new to the story, not new measurements):**
- Series IDs, volumes, ADI and blend curves from `catalog_meta.json` and `figures/m5_full_sample_series.json` (A1, A6).
- Selection screens and spreads for all six pool arms (`metrics.json` `ensemble.selection_screen`).
- The full 12-level per-level table for blend, per-store and floor (`metrics.json` `test.*.per_level_wrmsse`).
- Zero-day accuracy for all 8 candidates.
- The headline bootstrap seed 3543 (`headline_interval.json`).
- Spike capture: 674 routed, weight 3.0 (0.6792 vs 0.6844), win rate 1,887 vs 1,890 of 2,288, seed 3343 (`metrics.json` `erratic_refinement`).
- The capped-run noise band ±0.0106 (DESIGN.md 0.18.0 entry).
- 3,049 products (`hierarchy.level_node_counts.item`).
- "about 375 hours" (1,348,530.6 s ÷ 3,600, rounded).

**Diagram fences:** kept 4 and dropped 2 (A4).
