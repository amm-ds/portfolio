# Post-storytelling regrade: all 14 case studies

Date: 2026-12-12
Reviewer: Claude Code (independent review sub-agent; design and review lane)
Tree reviewed: `14cab20f` = `main`, clean. Range `42aa702b..14cab20f` (14 commits).
Live: `https://alejandromerida.dev/health` reports sha `f384f1a0f737bbe874f1e9f56c808a2466de0734`, `ready: true` (checked 2026-12-12). HTTP 200 on `/`, `/projects`, `/projects/01-rag-agent`, `/projects/10-uplift-experimentation` and `/projects/13-model-serving`. `14cab20f` (README/DESIGN/manifest sync) is not yet deployed; it changes one string in the live registry (`staticRegistry.ts`, 13's `data` line).
Method: read-only, per `collaboration/reviews/20261127-grade-review-all/RUBRIC.md`. No paid calls, no git mutations, no `dvc repro`, no edits outside this file. `CONSOLIDATED.md` is untouched; recording grades is the owner's call.

## Verdict

**APPROVED. No required fix. 14 of 14 projects at or above 9.0. Mean of the rounded overalls 9.08 → 9.14 (unrounded 9.084 → 9.139).**

This round changed prose, not methods, so the grade moves are mostly in Contents (C, L) and Visualizations (V). Results (R) went up in four places, each because a stale or wrong claim was corrected. S, Q and T are unchanged everywhere: no method, metric, test or pipeline changed.

- **What the round fixed.** The structural failures named in the rollout plan are gone in every article. Main-thread code spans dropped from 103–323 per story to 3–17. Bold openers went from 2–8 to 0, and "Next, we…" section links from 6–7 to 0. "we", "our", "the owner" and "author-reported" no longer appear in any `story.yaml` or docs page. Lint advisories fell to 7, with 0 errors. There were 91 at the plan's baseline, and 191 once the new advisory checks landed, per the deploy #2 log.
- **Truth in copy held.** My truth-ledger check found no regressions. I extracted every numeric token of three or more digits from each old `story.yaml` and docs page and searched for it across the new story, docs, README and DESIGN. Across 2,272 distinct numeric tokens in the old surfaces, 19 of the multi-digit ones are missing. Every one is a rounding or sign variant, a deliberate drop of a value already in the README, or a correction (details under Independent verification).
- **Factual fixes landed.** All five blocking diagram flags are closed, and so are F-03a/b, F-04a, F-05a, F-06a, F-07b, F-08a/c, F-09a/b/c, F-11a, F-12a/b and F-13a/b. `14cab20f` corrects four more stale facts that had survived earlier regrades: 10's X-learner row and its population-scale disclosure, 13's reproduction-gate tolerance and a `previous_runs.v1` block that does not exist, and the MLP labels in 13's manifest and app title.
- **Thin margins.** 01 now sits at 9.05 unrounded. That is a midpoint that rounds down to 9.0, so it is still the thinnest project, but it is no longer below 9.0 before rounding. 10 rose from 8.975 to 9.0625. Neither one depends on a round-up any more.

## Commit sequence

| Commit | Content | Checked |
|---|---|---|
| `37215c6a` | F1: quote `<none>` in the retention cron | Closed in repo (see F1) |
| `5134db8a` | Record the Opus post-exec review | — |
| `5ee9d55b`, `3d122b58` | Lint advisories, code-span budgets, calibrated budgets, voice/opener/card checks | Gate green, 7 advisories |
| `31fb55d5` | Pilot 01 rewrite | Graded |
| `1077e816` | `storytelling-guide.md` and the rollout plan | Read |
| `22a008cd` | Refresh 5 stale background diagram specs (07, 08, 11, 12, 13) | Labels checked against `reports/*.json` |
| `9ec43f09` | Un-backtick `_m02_origins`; re-point `_m07` to served `gbm_lgbm_tuned` | `check_headline_numbers` 25/0 |
| `ed2b9a58` | Batch 1: 02, 07, 09 | Graded |
| `eae3d596` | Deploy #1 log (`ed2b9a5`) | Read |
| `867b6869` | Batch 2: 03, 04, 05, 06, 15, plus `churnCycle`, `solverLadder`, `detectionPipeline` | Graded |
| `f384f1a0` | Batch 3: 08, 10, 11, 12, 13, plus `upliftJudging`, `servingBenchmark` | Graded |
| `85757c1c` | Deploy #2 log (`f384f1a`) | Live sha matches |
| `14cab20f` | README/DESIGN/manifest sync for 08, 10, 13 | Every changed value checked against metrics |

## Independent verification

### Gates (run at `14cab20f`)

| Gate | Result |
|---|---|
| `lint_story_language.py` | exit 0; 14 stories, **0 errors, 7 warnings** (listed below) |
| `check_headline_numbers.py --check` | exit 0; 25 claims, 0 findings, no unknown drift |
| `check_short_copy.py --check` | exit 0; 42 surfaces across 14 stories, single-sourced |
| `check_diagram_fences.py` | exit 0; **48 fences** (was 71), 77 registered specs, 0 unresolved |
| `check_docs.py` | exit 0, OK |
| `check_demo_contract.py` | exit 0, OK (02 and 05 payloads; static registry current) |
| `gen_story_short` / `gen_route_manifest` / `gen_static_registry --check` | current (28 routes) |
| `stamp_metrics_meta.py --check` | 17 artifacts valid |
| `ruff check .` / `ruff format --check .` | pass / 1,249 files formatted |
| pytest, 13 only (`app.py` changed in `14cab20f`) | **45 passed**, exit 0 |

The fence count dropped by 23 because stale `auto-*` fences were removed, following the 01 precedent. 13 went from 6 fences to 1, and 01, 07 and 10 each dropped 2 or 3. 04's duplicate `auto-04-…-3` now appears only once (F-04a).

**The 7 lint warnings, read and judged:**

| Warning | Judgment |
|---|---|
| 04 `background` density 5.0, `results` 5.1 | Justified in part. Guide §3 lets the two headline paragraphs go past 4 numbers, but the density measure is section-wide. 04 compares two models on two test sets with intervals, so its density is inherent. Acceptable. |
| 09 `background` 4.1, `results` 5.0 | Justified. These are the headline paragraphs, and the plain-agent comparison adds a second set of paired numbers. |
| 08 `results` 4.7 | Borderline. The load ladder (p95 at 8 in flight: 7.80, 9.04 and 31.27 s) could move to the table. Non-blocking. |
| 01 `data`, 09 `data`: one sentence over 45 words each | Nit. |

### Truth-ledger check (my own script, old surfaces vs new)

For each project I compared the numeric tokens in `42aa702b`'s `story.yaml` and docs page with those in the new story, docs, README and DESIGN. 01, 02, 03, 05, 08, 09 and 15 lose no tokens. The 19 missing tokens in the other projects all have a disposition:

- **04 `95.3`/`95.4`:** percent forms of the 0.9529/0.9539 macro-F1, which are still present. *Formatting variant.*
- **06 `19.5`** (worst-day gap, old card text): the per-instance worst gap is in `metrics.json` and the README tables; it was dropped from the card under the `card-numbers` rule. *Acceptable.*
- **07 `5.11`:** the 168 h aligned-naive MAE (5.1068) still appears in the table as `5.107`. *Formatting variant.*
- **10 `−0.08`/`−0.12`/`−0.52`/`−0.95`:** sign-convention variants. The unsigned 0.08%, 0.52%, 0.12% and 0.95% are in `story.yaml:25,92` and README:44-48. `33.1`/`104.7`: now `[33.10, 104.69]` at `story.yaml:244`. *Formatting variants.*
- **11 `0.00001`:** restated as `1e-5`. *Formatting variant.*
- **12 `−49.2`:** `49.2` is present. `18.5`: **corrected** to `14.3 s`, which matches `reports/evaluation_metadata.json:runtime.evaluate_s = 14.281`. The old value was stale.
- **13 `0.0003`** (old card): the parity max-abs `2.65e-4` is still present. `1,031` (MB venv), `15.3 s` (train time), and `31,000`/`47,000` (rounded batch rows/s, now `30.5k`/`46.9k` in README): all were card or prose roundings, and the README keeps the exact values. *Acceptable.*

**No committed caveat was lost.**

### Spot-checks against committed metrics

| Item | Source | Result |
|---|---|---|
| 02 headline 30.4% | `reports_m5_full/metrics.json:test` official WRMSSE 0.62105 vs 0.89290 | 1 − 0.62105/0.89290 = 30.45%. **Match.** The 0.621/0.520 ratio gives "roughly 19% worse" than the M5 winner reference. **Match.** |
| 10 headline +$2,812, CI [+$718, +$4,767] | `metrics.json` T-learner 6838.15 − random 4025.80; CI [717.58, 4766.66] | **Match.** +70% = 2812/4026. |
| 10 cost sweep: "trim a tenth at 20¢", "top quarter beats full mail above ~30¢", "$1,618 vs −$4,777 at 50¢" | `analysis.cost_sensitivity.rows`, `breakeven_cost_per_email = 0.29989` | **Match** for all three. |
| 10 X-learner (`14cab20f`) 5.70 [−5.71, 17.32], $4,554 [$2,203, $7,297], +$529 | `x_learner.qini_coefficient 5.697`, `analysis.ci.policies.x_learner`, `profit_delta_vs_random 528.57` | **Match.** The old README values (5.90 [−5.45, 17.48]) were stale. |
| 10 population-scale disclosure (`14cab20f`) ×2.0, break-even $0.5998 | `analysis.cost_sensitivity.population_scale.breakeven_cost_per_email = 0.59977` | **Match.** The old README wrongly said the population-scale values "were not computed". |
| 13 reproduction gate `0.0001` (`14cab20f`) | `reports/metrics.json:reproduction.tolerance = 0.0001` | **Match.** The old README said `0.05`. |
| 13 "v1 kept under `previous_runs.v1`" removed (`14cab20f`) | `metrics.json` top-level keys contain no `previous_runs` | The removal is **correct**. |
| 13 diagram parity "2.6e-4 (inside 6.8e-3 limit)", 512 rows | `parity.max_abs_rentals 2.646e-4`, `parity.limit 6.79e-3`, `n_probe 512` | **Match** |
| 13 "tens of microseconds" external claim | lleaves README: LightGBM 52.31 µs, lleaves 9.61 µs at batch 1 on an i7-4770 | **Match**, and cited in Limits (`story.yaml:182`) |
| 12 diagram: LightGBM 23.8 / 37.1 RMSE, floor 73.0, gain 49.2, CI [44.4, 54.0], 1,344 rows | README:65-82 (metrics are DVC outs, the documented exception) | **Match** |
| 07 diagram: `gbm_lgbm_tuned` 4.507, −18.1% vs 5.504, p90 90.9%, N/A 84.7% | `metrics.json` `gbm_lgbm_tuned.mae 4.5069`, aligned 24 h 5.5038, `p90_coverage 0.9095`, `N/A 0.8469` | **Match** |
| 07 diagram permutation importance 3.59 / 3.38 / 2.38 | `figures/gbm_feature_importance.json` title "gbm_tuned on a test slice" | Values **match**, but they come from the superseded model and the diagram node does not say so (see N-S1). The story and README disclose it. |
| 06 diagram "−0.13 points over untuned" | `summary.two_opt.mean_gap_pct 13.7535` − `two_opt_tuned 13.6272` = 0.126 | **Match.** The old −0.45 was wrong. |
| 03 "≈0.23 floor for a random ranking" (F-03b) | `nab_metrics.json` per-series `point_prevalence`, mean over the 9 scored series = 0.2313 | **Traced.** Pointwise random PR-AUC equals prevalence. F-03b is resolved. |
| 03 F-03a: 0.5271 pointwise PR-AUC vs 0.5274 range precision | `story.yaml:21,138,153,252,269` | Each value is named with its own metric, and the "coincidence" is stated outright. **Resolved.** |
| 05 F-05a: stale Limits bullet about fairness on the raw model | `story.yaml:196,223,257` | Rewritten as a failure → fix beat ("slice the policy you serve"). Served isotonic slices are reported. **Resolved.** |
| 09 F-09a: "$0.603036 cloud-equivalent" | `docs:83` "spend, both arms, was $0.603036" | Reworded as ledger spend. **Resolved.** |
| 09 F-09b/N6: 16/19 vs 17/19 | `story.yaml:2,21,174,258,260` | The two runs are labelled separately, and the short version now names the plain-agent result. **Resolved.** |
| Voice | grep of all `story.yaml` and docs pages for we/our/the owner/the author/author-reported | 0 hits. The 08 roadmap voice fix (allowed by OQ4) is the only `roadmap` change in the repo. |
| `roadmap` byte-identity | parsed `roadmap` of all 14 stories, old vs new | Identical except 08 (approved) |

I read the main thread of 01, 08, 10 and 13 in full, and the background/results/conclusions of 04 and 09. All of them follow the failure → fix → example → evidence rhythm. They open with a scene or a paradox instead of a restated title ("Ask my assistant who invented the printing press in Mainz…"; "At one cent per email, mailing every customer beats any model I built"; "Before I published this benchmark, I ran its headline measurement again, and it did not hold"; "I expected the model to be the slow part"). Each states its caveat once where it bites, then again in Limits.

### F1 (`deploy/MAINTENANCE.md` `<none>` quote)

**Closed in the repo.** `37215c6a` changes `*:<none>)` to `*":<none>")` at `MAINTENANCE.md:36`. The extracted command parses under `dash -n` (exit 0), `sh -n` (exit 0) and `bash -n` (exit 0).

**Not evidenced on the host.** Neither deploy log records `crontab -l` for `amm` or a dry run. Both deploys pruned images by hand, so retention has not been exercised in production yet. I have no host access. Before Monday 2026-12-14, 04:32, the owner should append one line with the `crontab -l` output and an `sh -n` of the installed line to `DEPLOYMENT-REPORT.md` (see O1).

## Grade table

Convention unchanged from `42aa702b`:

- Contents = mean(C, L); Results = mean(R, S); Technologies = mean(Q, T); Visualizations = V.
- Overall = mean of the four axes, one decimal; an exact midpoint rounds down.

| Project | C | L | R | S | Q | T | V | Unrounded | 42aa702b | **14cab20f** | Delta |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.1 | 9.3 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0500 | 9.0 | **9.0** | 0 (midpoint, rounded down; was a round-up from 8.9875) |
| 02 Demand | 9.2 | 9.3 | 9.0 | 8.9 | 9.1 | 8.9 | 9.1 | 9.0750 | 9.0 | **9.1** | **+0.1** |
| 03 Anomaly | 9.3 | 9.3 | 9.2 | 8.9 | 9.2 | 9.1 | 9.1 | 9.1500 | 9.1 | **9.1** | 0 (midpoint, rounded down) |
| 04 NLP | 9.1 | 9.2 | 9.1 | 9.0 | 9.0 | 9.1 | 9.1 | 9.0875 | 9.0 | **9.1** | **+0.1** |
| 05 Churn | 9.2 | 9.3 | 9.1 | 8.9 | 9.0 | 9.0 | 9.1 | 9.0875 | 9.0 | **9.1** | **+0.1** |
| 06 Routing | 9.3 | 9.4 | 9.1 | 9.0 | 9.1 | 9.1 | 9.0 | 9.1250 | 9.1 | **9.1** | 0 (midpoint, rounded down) |
| 07 Mobility | 9.2 | 9.3 | 9.2 | 9.0 | 9.1 | 9.1 | 9.2 | 9.1625 | 9.1 | **9.2** | **+0.1** |
| 08 Serving | 9.2 | 9.3 | 8.9 | 8.8 | 9.1 | 9.0 | 9.2 | 9.0875 | 9.1 | **9.1** | 0 |
| 09 Agentic | 9.3 | 9.4 | 9.3 | 9.1 | 9.3 | 9.2 | 9.2 | 9.2500 | 9.2 | **9.2** | 0 (midpoint, rounded down) |
| 10 Uplift | 9.2 | 9.3 | 9.0 | 8.8 | 8.9 | 9.1 | 9.1 | 9.0625 | 9.0 | **9.1** | **+0.1** (was a round-up from 8.975) |
| 11 Data eng | 9.2 | 9.3 | 9.2 | 9.0 | 9.2 | 9.2 | 9.2 | 9.1875 | 9.1 | **9.2** | **+0.1** |
| 12 Tabular | 9.2 | 9.3 | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1625 | 9.1 | **9.2** | **+0.1** |
| 13 Serving | 9.2 | 9.2 | 9.2 | 8.9 | 9.1 | 9.1 | 9.2 | 9.1375 | 9.0 | **9.1** | **+0.1** |
| 15 RL | 9.5 | 9.6 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.3250 | 9.3 | **9.3** | 0 (midpoint, rounded down) |

**Count: 14 of 14 at or above 9.0 (unchanged). 8 projects rose by 0.1, 6 held, none fell.**

- Mean of the rounded overalls: 127.1 / 14 = 9.08 → **127.9 / 14 = 9.14**.
- Mean of the unrounded overalls: 9.084 → **9.139** (+0.055).
- Lowest unrounded: 01 9.0500, 10 9.0625, 02 9.0750. No project relies on a round-up from below 9.0.

Arithmetic for the two thin projects:

- **01:** Contents (9.1 + 9.3)/2 = 9.20; Results (9.1 + 9.0)/2 = 9.05; Technologies (8.9 + 9.0)/2 = 8.95; V 9.0. (9.20 + 9.05 + 8.95 + 9.0)/4 = 36.20/4 = 9.05, an exact midpoint, so it rounds down to 9.0.
- **10:** Contents 9.25; Results (9.0 + 8.8)/2 = 8.90; Technologies (8.9 + 9.1)/2 = 9.00; V 9.1. 36.25/4 = 9.0625, which rounds to 9.1.

## What moved and why

How I calibrated:
- **L +0.2** when the article's named failure mode (staccato, dictionary sentences, headline-stuffing, metric soup, slogans, "we") is gone and the lint is clean. **+0.1** where density advisories remain (04, 09, 08) or the prior L was already at 9.5 (15).
- **C +0.1** for the failure → fix → example → evidence restructure with worked examples from committed artifacts. **+0.2** where the old article buried its most important finding (10).
- **V** moves only where a diagram or fence was factually wrong and is now right, or where stale fences were removed.
- **R** moves only where a wrong or stale number was corrected on a public surface.

| Project | What moved and why |
|---|---|
| **01** | C +0.1: the Mainz scene opening, three behaviours each with a real trace (Mainz, Czech/Mojave, Griffon/Magellan), and the single-family caveat cut from 11 mentions to 5. Held at +0.1 because the G3 set-construction caveat (prior N1) is still missing. L +0.2: this is the exemplar the guide is built from, with one long-sentence advisory. V +0.1: three stale `auto-*` fences dropped (5 → 2). A6 is still open: the failure-taxonomy, verify-funnel and final-outcome charts plot the earlier set, but their captions label it honestly. R, S, Q and T are unchanged. **Unrounded 8.9875 → 9.05: no longer a round-up from below.** |
| **02** | C +0.1: the near-tie surprise is now told, with the zero-weight best single model and the spanning interval. So is the honest challenger story (a second use of the test window), and zero-day accuracy sits beside the aggregate. L +0.2: the staccato and dictionary sentences are gone, and the run and figure IDs are out of prose (17 code spans, from 146). V unchanged at 9.1: two stale fences dropped, but V was already credited for N1/N2. T stays held by the OQ-DVC-1 drift. |
| **03** | C +0.1: told as "the detector was graded on readings, not pages". F-03a's two 0.527 values are named and the coincidence stated, and F-03b's ≈0.23 floor traces to point prevalence (0.231). L +0.1 to 9.3: metric soup cleared (323 → 5 code spans). V +0.1: `detectionPipeline` corrected three factual errors (residual features were missing, "minutes" should be "samples", "tuned" should be "untuned defaults on NAB"). |
| **04** | C +0.1: the "decision flipped on a rerun" framing is honest and earns the reader's attention, the τ = 0.6 gate caveat is stated once, and figure lead-ins name the bounded model (F-04b/c). L +0.1: headline-stuffing reduced, but `background` and `results` still carry density advisories. V +0.1: the duplicate background/evaluation fence is fixed (F-04a). R held at 9.1: prior N2 (the 6,600 rows include the 1,000-row fresh holdout; on the 5,600 the interval still spans zero) is still undisclosed. Line 62 implies it but never says it. |
| **05** | C +0.1 and L +0.2: the number-dense results are now told as the cost of each policy (729 flagged, 333 of 374 caught, $601), with no figure tours. R +0.1: the stale Limits bullet (F-05a) said fairness numbers described the raw model while `results` reported served isotonic slices. It is now rewritten as a failure → fix beat and is accurate. V +0.1: `churnCycle` swapped the unverified synthetic-twin t* claim for the frozen-on-OOF fact. |
| **06** | C +0.1 and L +0.1 (already 9.3): figure tours and "our" removed. "52 of 56 against the other ladder solvers" and "5 of 56 against the published reference" are labelled as separate comparisons (F-06a). V +0.1: `solverLadder` had a wrong number (−0.45 points; the committed value is −0.126) and an overclaim ("produces nothing" → "no feasible plan within the 10 s budget"). Both are fixed. |
| **07** | C +0.1 and L +0.2: dictionary sentences and diagram tours replaced by mechanisms. The neural net "did not earn its place", and the importance caveat is stated in prose. R +0.1: the headline checker and every surface now guard the served `gbm_lgbm_tuned` against aligned baselines instead of the superseded `gbm_tuned` against a stored 25 h lag (F-07b). V +0.1: the background diagram no longer shows the superseded model or the unsourced "1.8 GB RAM" (F-07a). One labelling nit remains (N-S1). |
| **08** | C +0.1: it opens on the failed re-measure gate (STOP), the most honest possible framing, and says clearly that "fastest cannot mean best" and that the 2.9× runner gap compares packages, not runners. L +0.1: the "author-reported" voice is gone from story, roadmap (OQ4) and README (`14cab20f`), but a `results` density advisory remains. V held at 9.2: "five setups" became "seven". That was a real error, but V was already high. R and S are unchanged; the result is still a single unreproduced run. |
| **09** | C +0.1 and L +0.1: the headline-stuffed background is broken into paragraphs, and the plain-agent result is in the short version (N6 closed). F-09a ledger wording and F-09b run labels are fixed. Two density advisories and one long sentence keep L at +0.1. 9.25 is a midpoint, so it rounds down to 9.2. |
| **10** | C +0.2: the old article buried its two best findings. One is that mail-everyone wins at 1¢. The other is that the channel plan's predicted +$6,150 reversed to −$2,962 on observed outcomes. Both now lead their sections, a rules table records pass and fail before the results, and the decile check (2.25× too optimistic) is told as its own beat. L +0.2: 211 → 3 code spans, 0 advisories. R +0.1: `14cab20f` corrects the stale X-learner row in the README (5.90 → 5.70, and its CIs) and the false README sentence saying population-scale values "were not computed" (they were: ×2.0, $0.5998). V +0.1: `upliftJudging` said the response model had the "lowest budget profit". That was false, since the X-learner's $4,554 is lower. It also carried stale X-learner numbers. Both are fixed. **Unrounded 8.975 → 9.0625: no longer a round-up.** |
| **11** | C +0.1 and L +0.2: dictionary sentences and diagram tours removed. V +0.1: `engineBenchmark` overclaimed "fastest on 9 of 10" and now reads "lowest median on 9 of 10; clearly ahead on 2, overlapping within noise on 8" (F-11a), which matches the story. |
| **12** | C +0.1 and L +0.1 (already 9.2): diagram IDs and the v1 history are out of prose, and the `short_version` code span and line breaks are fixed (F-12b). V +0.1: the background diagram was entirely v1: served MLP 25.4, floor 83.2, gain 57.8, `atemp` pruned. It now reflects the v2 LightGBM (23.8, 73.0, 49.2, [44.4, 54.0], `atemp` kept). The evaluate runtime was also corrected from 18.5 s to 14.3 s. R held: that correction is minor. |
| **13** | C +0.1 and L +0.2 (from 9.0, the lowest L): the slogan openers are gone, and the article is built on the "model is the cheap part" inference, hedged and cited (F-13c). R +0.1: `14cab20f` fixes three wrong public claims (reproduction tolerance 0.05 → 0.0001, a nonexistent `previous_runs.v1`, and "Served MLP" in `portfolio.yaml` and the FastAPI title). V +0.2: the background diagram was entirely v1 (MLP, 25.4316, 7.2e-07, 6.5 GB, ~950 req/s), and five stale `auto-*` fences carried v1 values (F-13a/b). The page now has one accurate diagram. Tests: 45 passed. |
| **15** | C +0.1 and L +0.1 (from 9.5): "we" ×12 and figure IDs removed, and the protected ASCII `-1.86` is kept (F-15a). 9.325 rounds to 9.3. |

**Why S, Q and T did not move.** No method, baseline, test or pipeline changed this round, so I re-ran no SOTA search for score changes. I did re-check two external claims that the rewrite moved into prose:
- **13 "tens of microseconds" (confirmed).** The lleaves README reports LightGBM at 52.31 µs and lleaves at 9.61 µs per single row on an i7-4770 ([lleaves](https://www.github.com/siboehm/lleaves), [PyPI](https://pypi.org/project/lleaves/), checked 2026-12-12).
- **02 "M5 winner about 0.520" (not confirmed today).** I could not confirm the value from search snippets. The [M5 results paper](https://econpapers.repec.org/RePEc:eee:intfor:v:38:y:2022:i:4:p:1346-1364) and the [compiled M5 methods repo](https://github.com/umitkaanusta/m5-methods) are the primary sources. The claim cites Nixtla, is unchanged from earlier graded rounds, and claims no leaderboard standing, so it does not affect S. The owner may want to re-confirm it against the paper's table at the next SOTA pass.

## Findings

### Required

None.

### New non-blocking nits from this round

| ID | Project | Finding | Fix type |
|---|---|---|---|
| N-S1 | 07 (V) | `mobilityPipeline.ts:52` quotes permutation importances (3.59 / 3.38 / 2.38) that were computed on the superseded `gbm_tuned`, in a diagram whose model node is the served LightGBM. Story `story.yaml:130,279` and README:150-153 disclose this; the diagram does not. | Copy-only: append "(on `gbm_tuned`, same 11 features)". |
| N-S2 | 04, 06, 08, 10, 15 (C) | These docs pages have no `## Development history`. Guide §8.5 puts superseded runs there. 04 (committed vs rerun cascade decision) and 10 (the X-learner with a fitted propensity, now replaced by 0.5) both have a superseded state that is mentioned in prose. | Copy-only: add a short section where a superseded state exists. Skip it where none does. |
| N-S3 | 08 (L) | The `results` density advisory is 4.7. The load-ladder p95s could move into the table. | Copy-only, optional |
| N-S4 | deploy | `14cab20f` is not deployed. Live 13 still shows "Served MLP" in its registry `data` line. | Next deploy |

### Carried forward (unchanged by this round; out of its scope)

| ID | Status |
|---|---|
| O1 / F1 host check | The repo fix is closed. The host `crontab -l` and `sh -n` evidence is **not recorded**. Record it in `DEPLOYMENT-REPORT.md` before 2026-12-14 04:32. |
| Prior N1 (01) | Still open. `OPEN_QUESTIONS.md` OQ-P1-1 still reads "Decision needed from owner". Only two of the six `build_final_v5.py` deviations are disclosed. There is no G3 set-construction caveat: v5's unanswerables used a stricter absent-term rule, so 28/28 vs 11/28 partly reflects how the set was built. This is what holds 01 C at 9.1. |
| Prior N2 (04) | Still open. No "5,600" disclosure (+0.0020 [−0.0006, +0.0047]) on any surface. This holds 04 R at 9.1. |
| Prior N3 (01) | Partly addressed: the short version now gives κ 0.47 and "single-family". The cross-family F1 of 0.82 is still not in the short version. |
| Prior N4 (03, 09, 12, 15) | `evaluate`/`calibrate` stages cannot reproduce their committed artifacts, and 15 `calibrate` would overwrite sealed splits. Unchanged; this caps T. |
| Prior N5 | No off-host disk alert. Unchanged. |
| Prior N7 (02) | `m5_report.py` is 857 lines. Unchanged. |
| 01 A6 | The results charts plot the earlier (v3) set. Captions are honest, but this caps 01 V at 9.0. |
| OQ-DVC-3 | The `telco-churn` registry checksum. Owner decision. |

## Are 01 and 10 still thin round-ups?

**No, for both.**

- **01:** 8.9875 → **9.05**. That is an exact midpoint, so it rounds *down* to 9.0. It still has the least headroom of the 14, but it no longer needs rounding to reach 9.0. Each 0.1 lost on one sub-score costs 0.0125 overall. Losing one would take it to 9.0375, and losing two to 9.025; both still round to 9.0. After four losses it would sit at exactly 9.0, and any further loss would leave it relying on a round-up again. To raise it, the cheapest moves are:
  - close prior N1 (copy-only: the six deviations and the G3 set-construction caveat), which is likely C +0.1;
  - fix A6 by re-plotting the three results charts on `final_v5` (zero-cost figure work), which is likely V +0.1.
- **10:** 8.975 → **9.0625**. This is now a genuine 9.1. It has two sub-scores below 9.0 (S 8.8, Q 8.9), but it is above 9.0 before rounding. Losing 0.1 on any one sub-score gives 9.05, a midpoint that rounds down to 9.0, so it stays at or above 9.0.

## Summary for the owner

- The storytelling round is complete, live at `f384f1a`, and cleaned up at `14cab20f`. All gates are green. The truth-ledger check shows no lost numbers or caveats, and it surfaced three corrections the round made (12 runtime, 10 X-learner and population-scale, 13 tolerance).
- **Grades:** 14 of 14 at or above 9.0. Rounded mean 9.08 → **9.14**, unrounded 9.084 → **9.139**. Eight projects rose by 0.1, and none fell.
- **Before Monday 04:32:** record the F1 host `crontab -l` check.
- **Next zero-cost round:** prior N1 and A6 for 01, prior N2 for 04, N-S1 to N-S4, and the N4 pipeline hygiene. Deploy `14cab20f`.
- Whether to record these grades in `CONSOLIDATED.md` is the owner's call.
