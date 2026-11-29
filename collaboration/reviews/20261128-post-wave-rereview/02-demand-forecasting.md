Project: 02 · Demand Forecasting (Walmart M5 full panel, protocol `m5_full_v1`)
Reviewer: Opus, read-only, 2026-11-29, post-wave working tree (uncommitted)
Prior grade (record): 9.0 (fixed-copy re-review 2026-11-28)
Sub-scores: C 8.9 · L 8.8 · R 8.9 · Q 8.8 · S 8.6 · T 8.9 · V 8.9
Axes: Contents 8.85 · Results 8.75 · Technologies 8.85 · Visualizations 8.9
Overall: 8.8 (arithmetic below)

- Contents = (8.9 + 8.8) / 2 = 8.85
- Results = (8.9 + 8.6) / 2 = 8.75
- Technologies = (8.8 + 8.9) / 2 = 8.85
- Visualizations = 8.9
- Overall = (8.85 + 8.75 + 8.85 + 8.9) / 4 = 8.8375, rounded to 8.8

Verdict vs prior: down 0.2. The wave fixed the `llms.txt` value and the wall-clock wording. The re-review then found one claim that the committed data contradicts (the "development" rejection of spike capture) and several copy inconsistencies that the earlier review missed.

## Why each sub-score is below 9.0

- **C 8.9.** The story is complete: background, objectives, data, EDA, training, evaluation, results, limits, and protocol. Two content defects remain. The negative result for spike capture is described wrongly (story.yaml:162). The docs page leaves out both challengers and their rejection, so the shortest public summary hides the negative results.
- **L 8.8.** `scripts/lint_story_language.py` reports 0 errors and 0 warnings for 02. The repo-wide run covered 14 stories: 0 errors, 5 warnings, none of them for 02. The copy still has these problems:
  - Reproducibility is overclaimed: "byte-for-byte on any machine", and "Its statistical solutions are direct. A rerun therefore produces the same bytes."
  - The edge over the best single fit is measured against a noise band built for a different comparison.
  - Internal jargon appears in reader copy: "pass-4 E9 refit".
  - A dataset link is hedged with "if absent", although the file exists.
  - Grammar: "a **extended**".
- **R 8.9.** Headline numbers recompute exactly (see below), the node-bootstrap CI is committed, and the single test origin and the lack of a paired CI for the gap are disclosed. The score is below 9.0 for two reasons. First, the "+0.0204 on development" figure comes from a capped 2,000-series run scored on the same 2016-05-22 test window, not from the committed selection origins. On the committed full-panel selection origins, the routed arm actually beats the champion (mean 0.6388 vs 0.6400; screen 0.6922 vs 0.6938). Second, the README footnote names the wrong node count for the bootstrap.
- **Q 8.8.** Determinism is documented in `evaluation_metadata.json` (n_jobs=1, force_row_wise, seeds) and the code has no hardcoded paths or secrets. The score is below 9.0 for three reasons:
  - The headline run is not a DVC stage. `dvc.yaml` covers only the synthetic track.
  - `m5_full.py` (2,132 lines) and `m5_track.py` (2,342 lines) are monoliths.
  - `metrics.json` was edited by hand after the run. Its `ensemble.rule` string was changed from "wave-30 screen" to "stability screen", but `_meta.git_sha` was not restamped. It now disagrees with `demo_payload.json:226` and with its own line 113.
  - The test suite did not finish within about 25 minutes, so it was stopped (see Tests).
- **S 8.6.** The 0.520 winner figure is verified, and the 19% gap is stated with a source. The comparison still lacks:
  - A neural or foundation arm. The article says so.
  - A hierarchical reconciliation arm (bottom-up only, no MinT/ERM). The article does not mention this.
  - Any statement of where 0.621 would place on the leaderboard.
- **T 8.9.** The stack is well chosen and pinned: nixtla statsforecast/mlforecast/datasetsforecast, LightGBM 4.7.0, a seeded Optuna search on selection origins only, an interactive report, and a demo payload. The gaps are the headline missing from DVC and no model card for the champion. SERVING.md exists but does not describe the M5 blend.
- **V 8.9.** All four figures match the metrics I checked: the bar values, the per-level series names, and the counts of zero days in the sample series. Captions are accurate. The ranking bar chart repeats the results table. No figure shows the nine per-origin selection scores against the floor, although the data is committed (`selection.*.official_wrmsse_per_origin`). That figure would show the across-origin spread that the single test window cannot.

## Remaining gaps and the exact fix to reach 9.0

1. **story.yaml:162, contradicted claim (Results, Content).** Replace "rejected twice: on development (`+0.0204` `WRMSSE`) and on the test window" with: "rejected on the test window (`+0.0025`, CI `[0.0018, 0.0031]`, about `3.9` times the noise band). An earlier capped run of 2,000 series on the same window also regressed (`+0.0204`). On the nine committed selection origins the routed arm was marginally better (screen `0.6922` vs `0.6938`), so selection alone would not have rejected it." Fix type: copy-only.
2. **README.md:104-106, wrong node count.** Change "node bootstrap over the 42,840 hierarchy nodes" to "node bootstrap over the 41,957 valid hierarchy nodes", to match `headline_interval.json` `n_valid_nodes`. Copy-only.
3. **README.md:85-86 and :245-247; story.yaml:125 and :214, reproducibility overclaim.** Replace "reproduces the artifacts byte-for-byte" / "regenerate byte-for-byte on any machine" / "Its statistical solutions are direct. A rerun therefore produces the same bytes" / "a rerun reproduces the output". Use: "with the pinned package versions and single-threaded LightGBM, a re-run reproduced the committed member and blend scores to under 1e-6 (`evaluation_metadata.json` `e9_blend_refit.reproduction`); cross-platform bit identity is not tested." Copy-only.
4. **metrics.json:50 vs :113 and demo_payload.json:226, hand-edited generated artifact.** Either revert the `ensemble.rule` edit in `metrics.json` so the artifact matches its generating commit, or apply the same wording at metrics.json:113 and demo_payload.json:226 and restamp `_meta` in line with `docs/engineering/repo-conventions.md`. Copy-only plus a restamp.
5. **docs/projects/02-demand-forecasting.md:59-61, pooling claim without its caveat.** Add after "(0.6219–0.6459 vs 0.6601)": "the pooled arms are direct and the global arm recursive, so this does not isolate pooling as the cause". This matches README:119-122 and story.yaml:96. Copy-only.
6. **docs/projects/02-demand-forecasting.md:71-76, negative results missing from the docs page.** Add one bullet: "Two erratic-series challengers were rejected: spike-capture routing on the test window (+0.0025 WRMSSE, CI [0.0018, 0.0031]; a disclosed second use of the window) and a Huber arm stopped at the first selection origin (0.8683 vs 0.7409)." Copy-only.
7. **story.yaml:160, mismatched yardstick.** Drop "about `1.3` times the routed arm's `0.000644` noise band". That band belongs to the routed-vs-champion comparison. Replace it with "a `0.0009` gap with no paired interval". Alternatively, compute the paired node bootstrap for blend vs `lgbm_pool_store` from the committed per-node values (new analysis, no new run). Copy-only, or new analysis.
8. **docs/projects/02-demand-forecasting.md:100, hedge.** Delete "— if absent, see PROVENANCE.md"; `docs/data-registry/m5-nixtla-mirror.md` exists. Copy-only.
9. **README.md:110 and story.yaml:174, stale history in reader copy.** Move the 0.6161 / "pass-4 E9 refit" history to DESIGN.md's changelog. Keep at most one sentence in the README. Copy-only.
10. **README.md:228, grammar.** Change "a **extended**" to "an **extended**". Copy-only.
11. **README.md:96, formatting.** Unbold `lgbm_pool_store`'s stability 0.0549. It is not the best value; `lgbm` has 0.0347. Copy-only.
12. **SOTA, README.md:149-151 and story.yaml:189.** Add "no hierarchical reconciliation (MinT/ERM) arm; forecasts aggregate bottom-up only" to the stated limits. To score above 9.0 on S, add a reconciliation or N-HiTS arm. Copy-only for 9.0; new run (high cost) for more.
13. **V, new figure.** Add the nine-origin per-origin WRMSSE line chart (blend vs floor vs best single) from the committed `selection.*.official_wrmsse_per_origin`. New analysis, no new run.
14. **Q/T, dvc.yaml.** Add an `evaluate_m5_full` stage with `frozen: true`, the pinned deps, and outputs, so the headline lineage is recorded in DVC without forcing a re-run. Config only, no run.

Items 1 to 11 are copy-only and should lift C, L and R to about 9.1 and Q to about 9.0, which gives an overall of about 9.0. Items 12 to 14 are needed to pass 9.0 on S and V.

## Verified claims (recomputed from `reports_m5_full/`)

- Blend test WRMSSE 0.62105 and floor 0.89290 give a cut of 1 − 0.62105/0.89290 = 30.45%, reported as −30.4%. Match.
- The "vs floor" column for every arm matches: ETS 20.6, lgbm 26.1, Tweedie 27.5, storecat 30.3, store 30.35 → 30.3, dept 27.7. Match.
- Official WRMSSE equals the mean of the 12 per-level scores for all 8 candidates. Internally consistent.
- Node-bootstrap CI [0.5588, 0.6974]: 41,957 nodes, 2,000 resamples, reproduction delta 0.0. Match.
- Per-level figures, all matching:
  - Total level falls from 0.5600 to 0.3143, a 43.9% cut.
  - Item-store has the largest absolute gap, 0.341; the next largest are state_item at 0.310 and item at 0.282.
  - Store level is 0.461 vs 0.718.
  - Item×store learned candidates span 1.041–1.074.
- Per-class and zero-day figures, all matching:
  - Intermittent series: 27,736 of 30,490 (91.0%).
  - Zero-day accuracy: 66.6% (floor) vs 57.2% (blend).
  - Selection-origin cut vs floor ranges from 23.6% to 41.6%.
- Routed arm vs champion on test, all matching:
  - Delta +0.002488, which is 3.86 times the 0.000644 noise band.
  - CI [0.00178, 0.00307].
  - Huber arm 0.8683 vs 0.7409 (`erratic_challenger.json`).
- The test origin 2016-05-22 scores 2016-05-23..2016-06-19, which is the official M5 evaluation window. Match.
- Runtime is 1,348,530.6 s of summed compute. Match. `llms.txt:21` now shows 0.6211. Match.

## Unverified or contradicted claims

- story.yaml:162 "+0.0204 on development": contradicted. This figure is from a capped 2,000-series run scored on the test window (DESIGN.md:763-768). On the committed selection origins the routed arm is better.
- README.md:105 "over the 42,840 hierarchy nodes": contradicted. The bootstrap used 41,957 valid nodes.
- README.md:86 and :247, "byte-for-byte on any machine": not verified. Only score reproduction to under 1e-6 is recorded.

## SOTA check

- Nixtla datasetsforecast M5 page (https://nixtlaverse.nixtla.io/datasetsforecast/m5.html.md, fetched 2026-11-29): the test-set WRMSSE is 0.520 for YJ_STU (1st) and 0.528 for Matthias (2nd). The project's 0.621 is 19.4% worse, and the article states this gap correctly.
- Nasios & Vogklis, "Blending gradient boosted trees and neural networks…", arXiv:2310.13029, 19 Oct 2023 (https://arxiv.org/html/2310.13029v1, fetched 2026-11-29): a GBT+NN blend scores 0.552 and finished in the gold-medal range. The project has no neural arm, which it discloses. This is the main method gap.
- Makridakis, Spiliotis & Assimakopoulos, IJF 38(4) 2022 (https://ideas.repec.org/a/eee/intfor/v38y2022i4p1482-1491.html and the results paper via https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf, searched 2026-11-29): the winner used an equal-weighted ensemble of multiple direct and recursive LightGBM models. The project mixes direct and recursive LightGBM arms, which is the same family. The remaining gap is feature depth and tuning, not method class. I could not extract the PDF's benchmark table, so I compared no official benchmark numbers.

## Tests and gates run

- `uv run python scripts/lint_story_language.py`: exit 0. Repo-wide: 14 stories, 0 errors, 5 warnings, none for 02.
- `uv run pytest projects/02-demand-forecasting -q -p no:cacheprovider`: stopped after about 25 minutes without finishing, so I have no test count or exit code. Kimi reports the suite green, but I did not verify that.

## Stop conditions hit

- The test suite was too slow for this review window.
- The M5 results PDF could not be parsed (no pdftotext or pypdf available), so I cited no official benchmark table values.
- Per the hard constraints, I ran no dvc repro, seal_read, hosted or paid calls, or benchmarks.
