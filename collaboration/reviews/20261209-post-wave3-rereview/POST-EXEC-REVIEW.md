# Review response and regrade: post-Wave-3 fixes (WP1, WP2, WP3, WP5)

Date: 2026-12-09
Reviewer: Claude Code (read-only on implementation)
Implementation: working tree on top of `484c4aca` (main = origin/main, 0/0). 116 tracked files modified plus 16 untracked. Nothing is committed yet.
Handoff: `collaboration/designs/20261209-post-wave3-fixes/03-implementation-handoff.md`
Executor report: `EXEC-result.md` (this folder)
Status: **approved with follow-ups.** The F1 fix is correct. Four new defects are small and listed below. None blocks a commit, but F8 should land before the next drift run.

## Verdict

The handoff was executed faithfully and honestly.

**F1 (project 07).** The fix is correct.
- One timestamp-based split helper (`mobility/gbm.py`) is used at every call site.
- Each `tail` cap is applied after sorting by `(ts, zone_id)`.
- The multi-zone tests were shown failing on `484c4aca` and now pass.
- The full re-run kept trial counts, search spaces, seeds and the selection rule unchanged.
- The new validation window is 265 zones, 2024-09-15 onward, with a 25 h gap.
- The served arm changed from `gbm_tuned` to `gbm_lgbm_tuned`. The copy says so, and adds the one-line correction note.
- The headline improved, from 4.676 to 4.507 MAE (−18.1% / −11.8% against the aligned naive baselines). That is not why the grade rises. It rises because the selection now rests on a valid split.

**WP2, WP3 and WP5** match their pre-stated plans. Null results are reported plainly:
- 03: the VUS-PR difference against IsolationForest spans zero.
- 13: the c=16 and c=64 latency spreads overlap.
- 02: the store-edge interval is paused, because it would need a refit.

The deeper review found four new defects. Three are in 07 and relate to F1: the drift monitor (F8), the roadmap copy (F9) and the validation CI (F10). The fourth (F11) is a 05 figure.

## Gates I re-ran on the working tree

| Gate | Result |
|---|---|
| `ruff check .` | pass |
| `ruff format --check .` | 1,213 files formatted. One file failed first: my own handoff `.md`, because ruff formats Python code blocks in Markdown and the block was missing a blank line. I reformatted it. The executor's narrower command (`libs projects apps scripts`) did not cover `collaboration/`. |
| `mypy libs projects apps` | 287 files, 0 issues |
| `lint_story_language`, `check_docs`, `check_demo_contract`, `check_diagram_fences` | pass (71 fences, 77 specs) |
| `check_headline_numbers --check` | 24 claims, 0 findings |
| `check_short_copy --check`, `gen_static_registry/story_short/route_manifest --check` | current |
| `stamp_metrics_meta --check` | **fails as expected**: 05, 07, 10 and 13 `metrics.json` have no `_meta` until the owner restamps (WP4) |
| pytest | 01: 191 + 1 skipped · 03: 131 · 04: 96 · 05: 70 · 06: 178 · 07: 73 · 10: 73 · 13: 44 · portfolio-core + showcase-api: 235 |

Not re-run by me:
- 02 suite (218, according to the executor; about 6 minutes);
- `npm` test, lint and build;
- `mkdocs build --strict`.

The executor reports all three green. The generated TS files pass their `--check` gates.

PNGs I viewed:
- 07 `gbm_vs_nn`;
- 13 `backend_comparison_slope`;
- 04 `confusion_matrix_selected`;
- 05 `fairness_slices`.

## Required changes (follow-up round, small)

| Severity | Finding | Evidence | Required resolution |
|---|---|---|---|
| major | **F8 — 07: drift monitor is pinned to a model that is no longer served.** The served bundle is now `gbm_lgbm_tuned` (`reports/models/serving/meta.json`, `services.json`). | `src/mobility/drift.py:63` hard-codes `PINNED_RUN = "gbm_tuned"`. `load_pinned_metrics` compares against `gbm_tuned`'s test MAE, but `score_month` predicts with the served bundle (`:247`). The next drift run would score LightGBM against the HistGBM baseline, and `:289` would label it "gbm_tuned (serving)". The committed `reports/drift/2024-11…2025-01` reports and the README / docs drift table ("versus pinned 4.676") describe the old model. Only `story.yaml:344` says so. | Derive the pinned run from the serving bundle (`meta["train_runs"][0]`) and fail loudly if `metrics.json` lacks it. Add a test that the pinned run equals the served run. Re-score 2024-11, 2024-12 and 2025-01: the cleaned months are local under `data/drift/cleaned/`. Regenerate the drift table in README and docs from the new reports. |
| major | **F10 — 07: validation block CIs rest on 3 blocks.** | `validation_paired_intervals.json`: `n_seven_day_blocks: 3`. A bootstrap over 3 units has at most 10 distinct resamples, so `[0.069, 0.166]` is not a credible 95% interval. It is cited at `README.md:91-94`, `:102-112` and `story.yaml:185`. The zone-cluster CIs (265 clusters) are fine. | Use 1-day blocks (about 15) for validation and record `block_days` and `n_blocks`. Otherwise drop the block CI for validation and cite only the zone-cluster CI. Also dedupe the JSON (`comparisons` and `comparisons_negative_favors_first` hold the same data, and `n_zones` duplicates `n_zones_val`). Note that its `val_mae` comes from a refit (`gbm_tuned` 4.644), not the HPO `best_val_mae` (4.595). Label which is which in the JSON and the copy. |
| minor | **F9 — 07: stale roadmap and coverage copy.** | `story.yaml:546` still reads "XGBoost tests 4.1% lower; validation picks gbm_tuned (0.008–0.017 MAE, no CI)". It is rendered on the site roadmap. `story.yaml:549` says "Raw p90 covers 90.8%", but `analysis.p90_coverage` is now 0.9095. The "validation winner, not the test leader" framing no longer holds: LightGBM leads both. | Rewrite the two roadmap details from the current artifacts, then regenerate the short copy and registry. |
| minor | **F11 — 05: fairness figure shows the raw model, not the served policy.** | `fairness_slices.png` subtitle: "raw model at t = 0.225, not the served policy". `analysis.slices_calibrated` (served isotonic policy, R14) exists but is not plotted. The two-year contract bars are empty, with no "0 / n=9" label. | Plot the served-policy slices from `analysis.slices_calibrated`, or add them as a second trace. Label zero-height bars with their counts. |
| nit | 07 permutation importance is computed on `gbm_tuned`, not the served arm | `gbm_feature_importance.json` title; `story.yaml:346-349` | Switch to the served arm, or say why the non-served arm is shown. |
| nit | 13: "95% CI" is a bootstrap over 5 repeat medians | `bench.py` `median_cell`: 2,000 resamples of 5 values | Call it a "5-repeat bootstrap band" in copy and JSON, or report `[min, max]` only. Backends run in sequence, not interleaved. Say so next to "paired". Add a unit test for `median_cell`'s band (the 13 suite count did not rise). |
| nit | 03: "Published VUS-PR" is our own reimplementation | `range_pr.py`. There is no cross-check against the reference `vus` / TSB-UAD code. | Say "VUS-PR (Paparrizos et al. 2022 definition, reimplemented)". Optionally add one test fixture checked against the reference implementation. |
| nit | 07 `params.yaml`: `drift.month: '2025-01'` became unquoted `2025-01` | the params writer reserialised it | Re-quote it. YAML 1.1 loaders read it as a string today, but the quoted form is the safe one. |

## Suggestions and owner decisions

| Item | Recommendation |
|---|---|
| OQ-1 (02 `lgbm_pool_store@1940` refit, about 4–5 CPU-h) | Approve it if you want 02 at 9.0. It is the only remaining S cap there. |
| OQ-2 (04 `dvc.yaml` overlapping outs block monorepo `dvc`) | A real defect that pre-dates this round, and it blocks WP4's `dvc commit`. List `evaluate`'s figure files individually instead of the `reports/figures` directory. One small design fix; Kimi can do it. |
| WP4 | Restamp 05, 07, 10 and 13 after OQ-2, then `dvc commit -f`. |
| Commit split | Suggested: (1) 07 F1 code + re-run + copy; (2) WP2/WP3 copy, hygiene and tests; (3) WP5 per project. Then the `_meta` restamp. |

## Regrade (working tree on `484c4aca`, before the owner restamp)

Convention unchanged from 12/09: axis = mean of its two sub-scores; overall = mean of the four axes, rounded to one decimal, with exact midpoints rounded down.

| Project | C | L | R | S | Q | T | V | Overall | 12/09 | Change | Why |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.1 | 9.0 | 8.7 | 8.9 | 8.9 | 8.8 | **8.9** (8.90) | 8.9 | 0 | F2 fixed (L). McNemar test added (Q). R9 still caps S. |
| 02 Demand | 9.1 | 9.0 | 9.0 | 8.6 | 9.0 | 8.6 | 8.8 | **8.9** (8.8625) | 8.8 | +0.1 | Two cached-member paired intervals (S). O2 `cache: false` (T). The store edge waits on OQ-1. |
| 03 Anomaly | 9.2 | 9.1 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | **9.1** (9.0875) | 9.0 | +0.1 | R7 closed. VUS-PR, a seasonal-naive baseline and a random band, with paired CIs. The tie with IsolationForest is reported. A DVC stage and 5 tests were added. "Published" wording nit. |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.9 | 9.0 | 8.9 | 9.0 | **9.0** (8.9875) | 8.9 | +0.1 | Confusion-matrix orientation is labelled and the cascade panel annotated (V, viewed). The HF revision is pinned and recorded (T). New tests (Q). |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 8.6 | 8.6 | **8.9** (8.8625) | 8.7 | +0.2 | F6 fixed with metrics unchanged (Q). All 8 PNGs rendered and linked. Contact-everyone and PR-floor defects fixed at source (V). Capped at 8.6 by F11. |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.2 | 9.0 | 8.9 | **9.1** (9.075) | 9.1 | 0 | Multi-seed tests and input hashes (Q). |
| 07 Mobility | 9.1 | 8.9 | 9.1 | 8.8 | 8.9 | 8.9 | 9.1 | **9.0** (8.9875) | 8.8 | +0.2 | F1 fixed correctly and re-run, with the arm change disclosed (R, L). Held back by F8 (Q), F10 (S) and F9 (L). With those fixed: about 9.1–9.2. |
| 08 Serving | — | — | — | — | — | — | — | **9.0** | 9.0 | 0 | Untouched |
| 09 Agentic | — | — | — | — | — | — | — | **9.2** | 9.2 | 0 | Untouched |
| 10 Uplift | 9.0 | 9.1 | 8.9 | 8.8 | 8.9 | 9.0 | 9.0 | **9.0** (8.9625) | 8.9 | +0.1 | F3 fixed. Stale "no CI" notes removed (L). Three-arm results use the measured $116.36, with two-arm bit-identical (T). The CIs are drawn (V, per the executor). |
| 11 Data eng | — | — | — | — | — | — | — | **9.1** | 9.1 | 0 | Untouched |
| 12 Tabular | — | — | — | — | — | — | — | **9.1** | 9.1 | 0 | Untouched |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.7 | 9.0 | 9.0 | 9.0 | **9.0** (8.9875) | 8.9 | +0.2 | R10 closed: thread-matched, 5 repeats. The ONNX-faster cells are reported, and the non-monotone throughput is caveated (S). F5: the title is data-driven and states the direction (V, viewed). The band is still not a true CI (nit). |
| 15 RL | — | — | — | — | — | — | — | **9.3** | 9.3 | 0 | Untouched |

**Result: 11 of 14 at or above 9.0, up from 7.** The ones below are 01 (8.9, R9), 02 (8.9, OQ-1) and 05 (8.9, F11). Mean of the rounded overalls: 9.00 → 9.04.

Four projects sit at 8.9875 and round up to 9.0: 04, 07, 10 and 13. Their margin is thin. The follow-up items that protect it:
- 07: F8, F9 and F10. Together they bring it to about 9.15.
- 13: the CI wording nit and a `median_cell` test.
- 10 and 04: no action needed.

## Verification checklist

- [x] Scope matches the handoff. Extras, all small and justified: the `arms.py` idempotent column join, the `conformal.py` dynamic subtitle, and the `mermaid-to-flow.mjs` label override. The last edits a generator's override table, not generated output.
- [x] Tests cover the behaviour change. 07's multi-zone tests were shown failing before the fix and passing after. Each Phase 2 script gained a test.
- [x] Generated artifacts are source-derived. All `--check` gates pass.
- [~] Public copy is evidence-backed, except for F8 (drift table), F9 (roadmap) and F10 (3-block CI).
- [x] Touched gates are green. `_meta` fails by design until the WP4 restamp.

## Closure

- Required findings resolved: F1–F7 and R3 (partly), R7 and R10. O2 is closed.
- Remaining risks: F8 (the drift workflow mislabels the model on its next run), F10, the OQ-2 DVC overlap, and the `_meta` restamp.
- Recommended next step: one short Kimi round for F8–F11 and the nits (no HPO re-run; the drift re-score is minutes). Then the owner does OQ-2 and WP4, and commits.

---

# Follow-up round review and regrade (2026-12-10)

Executor report: `EXEC-result.md`, section "Follow-up round (2026-12-09)".
Status: **approved, with one copy fix (F12) before commit.**

## What I checked

| Item | Result |
|---|---|
| 0. OQ-1 (02) refit | Real refit: `lgbm_pool_store@1940.parquet` was written 2026-12-09 19:51. Reproduction is exact (`0.621917276827625`, delta 0.0). The reproduction gate is now coded in `compute_paired_vs_floor_interval`: it raises `RefitReproductionError` above 5e-4. The interval is `−0.00087 [−0.00615, +0.00361]`, seed 3646, and spans zero. All three copy surfaces call it a near-tie. `metrics.json` and `demo_payload.json` have zero diff. The fit took 8.90 CPU-h, over the 8 CPU-h stop rule; the executor disclosed this and the job finished. My 4–5 CPU-h estimate was too low. |
| 1. F8 (07 drift) | Fixed. `pinned_run_name()` reads `meta.json` `train_runs[0]`, and a missing run raises `KeyError`. There are two new tests. All three re-scored month reports say `serving_run: gbm_lgbm_tuned`. I checked the ratios against the pin of 4.5069: +8.89%, +5.97% and −1.47%. The README and docs drift tables are updated. |
| 2. F10 (07 validation CI) | Fixed. Validation now uses 1-day blocks (16 blocks), and the HPO and refit `val_mae` values are labelled separately. The weaker result is reported plainly: `gbm_tuned − xgb` now crosses zero on 1-day blocks. Nit: `n_zones_val` still appears twice, at top level and inside `val_window`. |
| 3. F9 (07 roadmap, params) | Fixed. |
| 4. F11 (05 figure) | Fixed. I viewed the PNG: it shows the served isotonic policy against raw, and the title is data-driven. Nit: the "0 / n=9" label touches the served-precision bar, and raw recall and raw cost share one grey. |
| 5. Nits | 13: `*_bootstrap_band` keys and wording, the sequential-run caveat, and a `median_cell` test, all done. 03: the wording is done, and the numbers are identical. 07: the importance choice is explained in the copy, which was an allowed option. |
| 6. OQ-2 (04 DVC) | Fixed. `uv run dvc status` exits 0 from the repo root. |

Gates I re-ran, all green:
- `ruff check` and `ruff format --check .` (1,215 files);
- `check_headline_numbers`, `check_short_copy`, `check_docs` and `lint_story_language`;
- the three `gen_* --check` gates;
- `dvc status`;
- pytest: 02 218 · 03 131 · 05 70 · 07 75 · 13 45.

`stamp_metrics_meta --check` fails as expected, because 05, 07, 10 and 13 have no `_meta` until the owner restamps. I did not re-run `npm` or `mkdocs`; the executor reports both green.

## New finding

| Severity | Finding | Required resolution |
|---|---|---|
| major (copy) | **F12 — 07 docs page still carries the old validation CIs.** `docs/projects/07-open-data-mobility.md:52-58` still says "3 seven-day blocks" and gives `[0.069, 0.166]`, `[0.023, 0.377]` and `[−0.056, 0.211]`. It also claims that both challengers beat `gbm_tuned` "under both protocols". That is no longer true: `gbm_tuned − xgb` crosses zero on 1-day blocks. README.md:89-98 and story.yaml:184-189 are correct. `check_headline_numbers` does not cover this paragraph. | Replace the docs paragraph with the README.md:89-98 wording, then re-run `mkdocs build --strict` and `check_docs`. This is a copy-only change of a few minutes. The owner can do it, or Kimi can in one line. |

## Regrade (working tree, before restamp)

| Project | C | L | R | S | Q | T | V | Overall | Previous | Why |
|---|---|---|---|---|---|---|---|---|---|---|
| 02 Demand | 9.1 | 9.1 | 9.0 | 8.9 | 9.1 | 8.7 | 8.8 | **8.9** (8.9375) | 8.9 | OQ-1 closed with an exact refit, and the near-tie is reported honestly (S, L). The reproduction gate is now in code (Q, T). V still caps it. |
| 03 Anomaly | 9.2 | 9.2 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | **9.1** (9.1) | 9.1 | The wording nit is fixed (L). |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | **9.0** (9.0) | 9.0 | The OQ-2 DVC overlap is fixed (T). It is no longer a round-up. |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 8.6 | 8.9 | **8.9** (8.9375) | 8.9 | F11 is fixed (V 8.6 → 8.9). T is still capped by earlier items. |
| 07 Mobility | 9.1 | 8.9 | 9.1 | 9.0 | 9.1 | 9.0 | 9.1 | **9.0** (9.05, midpoint rounds down) | 9.0 | F8, F9 and F10 are fixed (Q, S, T). F12 holds L at 8.9. **With F12 fixed, L goes to 9.1 and the overall to 9.1 (9.075).** |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.9 | 9.1 | 9.0 | 9.0 | **9.0** (9.025) | 9.0 | The band is labelled honestly, the sequential-run caveat is added (S), and the new test (Q). It is no longer a round-up. |

The other projects are unchanged: 01 8.9, 06 9.1, 08 9.0, 09 9.2, 10 9.0, 11 9.1, 12 9.1, 15 9.3.

**Result: 11 of 14 projects are at or above 9.0. The mean of the rounded overalls stays 9.04; with F12 fixed, 07 reaches 9.1 and the mean 9.05.** None of the 9.0s is a round-up any more except 10, at 8.9625. The three still at 8.9 are 01 (R9), 02 (V and T) and 05 (T).

## Closure

- F8–F11, OQ-1 and OQ-2 are resolved. F12 is open; it is copy-only.
- Owner steps, in order:
  1. F12 docs paragraph.
  2. `stamp_metrics_meta.py` for 05, 07, 10 and 13, then `dvc commit -f` on those stages.
  3. `stamp_metrics_meta --check` green.
  4. Commit.

---

# Committed-tree re-review and regrade at `a2719cdb` (2026-12-11)

Tree: `a2719cdb` = `main` = `origin/main`, clean. Live `/health` reports `a2719cdb084c…`, `ready: true` (checked 2026-12-11).
Commits reviewed: `c74cc702` (Track 1: 07/10/05 DVC + 05/07 nits) and `a2719cdb` (Track 2: 02 M5 figures, 02/05 locks, deploy log). F12 landed earlier in `20501844`.
Status: **approved.** No blocking findings. Three small new nits (N1–N3) and the DVC-lock backlog go into `collaboration/designs/20261211-kimi-paid-and-cleanup/03-implementation-handoff.md`.

## What I checked

| Item | Result |
|---|---|
| 07 F12 | Fixed. `docs/projects/07-open-data-mobility.md:52-63` now cites 16 one-day blocks, the HPO vs refit `val_mae` split, and says `gbm_tuned − xgb` crosses zero on 1-day blocks. It matches README and `story.yaml`. |
| 07 `serving.deps` | Fixed. All three arms' `hpo_*.json` and the six `*_tuned.joblib` files are deps (`dvc.yaml:144-157`). |
| 07 `cache: false` + lock | `figures`, `metrics.json`, `serving`, `report.html` are `cache: false`. Root `dvc status`: **0 stale stages** for 07. |
| 07 `n_zones_val` dedupe | Fixed. It is only in `val_window`, and the test asserts that the top-level key is absent. The numbers are unchanged; only `elapsed_s` moved. |
| 05 `fairness_slices.png` | **Viewed.** The vertical `0 / n=9` label sits in the raw-recall slot and no longer touches the served-precision bar. Raw cost is `#a78bfa`, distinct from raw-recall grey. The title is data-driven ("catches 2/9 … raw missed all 9"). |
| 05 lock | Full `dvc.lock` with `cache: false` on `serving` and `demo_payload`. **0 stale stages.** No git-tracked out is cached. `metrics.json` is 246 lines (F6 holds). |
| 02 M5 PNGs | **All five viewed** under `docs/assets/projects/02-demand-forecasting/`. They are embedded in `docs/projects/02-demand-forecasting.md:88-98` and linked from `README.md:197-207`. Ranking: the duplicate legend is gone (`showlegend=False`), the blend label sits above the whisker, and the subtitle wraps. Sample series: the x ticks are rotated, the takeaway wraps, and the margins clear the titles. Pooling panel: the x-titles clear the tilted ticks. Per-level and origins charts are clean. |
| 02 `evaluate_m5_full` lock | Recorded. The lock's out md5s equal the committed `reports_m5_full/metrics.json` (`3bce63c2…`) and `evaluation_metadata.json` (`1c3dc496…`). The stage stays `frozen: true`. O2 is closed. |
| 10 `demo_payload` | `cache: false`, and it is locked. `prepare` and `train` are still stale (see the handoff). |

Gates I re-ran on `a2719cdb`:
- ruff check;
- ruff format (1,215 files);
- `lint_story_language`, `check_docs`, `check_short_copy`, `check_demo_contract` and `check_diagram_fences`;
- `gen_static_registry`, `gen_story_short` and `gen_route_manifest --check`;
- `check_headline_numbers` (24 claims, 0 findings);
- `stamp_metrics_meta --check` (17 artifacts).

All green. pytest: 05 70 · 07 75 · 10 73 · 02 figure and payload tests 11, all passed. I did not re-run the full 02 suite, `npm` or `mkdocs`.

## New nits (none blocking)

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| N1 | nit (V, 02) | `m5_full_candidate_ranking.png` draws a zero-length whisker cap on every non-blend bar, because `error_y.array` uses `0.0`, which still renders the 5-px cap. That visually contradicts "other bars have none". | Use `None` (or NaN) for the non-blend entries in `array` and `arrayminus`, then re-export the PNG. |
| N2 | nit (V, 02) | Sample-series subplot titles repeat ADI ("ADI 105.9, rank 0 · … (ADI 105.86)"), and the x-axis mixes `d-55…d0` offsets with dates. | Drop the second ADI. Optionally label the history ticks as dates too. |
| N3 | minor (T, 02) | (a) Every UCI stage depends on the whole `src/demand_forecasting` directory, so the M5-only figure edit made all 6 UCI stages stale. (b) The `evaluate` and `serving` outs are git-tracked but cached. (c) The M5 figure JSON and HTML are built by `build-figures-m5-full`, which has no DVC stage. (d) `m5_track.py` (2,342 lines) and `m5_full.py` (2,132 lines) are still oversized. | See WP-C1 and WP-C2 in the handoff. |

## Regrade at `a2719cdb`

Convention unchanged: axis = mean of its two sub-scores; overall = mean of four axes, one decimal, exact midpoints round down. Rows marked "carried" have no change since their last graded state.

| Project | C | L | R | S | Q | T | V | Unrounded | Overall | 12/10 | Change | Why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.1 | 9.0 | 8.7 | 8.9 | 8.9 | 8.8 | 8.900 | **8.9** | 8.9 | 0 | carried. R9 caps S. |
| 02 Demand | 9.1 | 9.1 | 9.0 | 8.9 | 9.1 | 8.8 | 9.0 | 9.000 | **9.0** | 8.9 | **+0.1** | V 8.8 → 9.0: five M5 PNGs rendered, viewed, embedded and legible (N1 and N2 are nits). T 8.7 → 8.8: `evaluate_m5_full` locked and the exporter wired. N3 holds T below 9.0. |
| 03 Anomaly | 9.2 | 9.2 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | 9.100 | **9.1** | 9.1 | 0 | carried |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.000 | **9.0** | 9.0 | 0 | carried |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.0125 | **9.0** | 8.9 | **+0.1** | V 8.9 → 9.0: both F11 follow-up nits fixed (viewed). T 8.6 → 9.0: full lock, 0 stale stages, no cached git-tracked outs. That was the last T cap from the 12/04 list. |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.1 | 9.0 | 8.9 | 9.0625 | **9.1** | 9.1 | 0 | carried |
| 07 Mobility | 9.1 | 9.1 | 9.1 | 9.0 | 9.1 | 9.1 | 9.1 | 9.0875 | **9.1** | 9.0 | **+0.1** | L 8.9 → 9.1: F12 is fixed in docs. T 9.0 → 9.1: serving deps cover all three arms, `cache: false`, 0 stale stages, and the duplicate key is removed. |
| 08 Serving | 9.1 | 9.2 | 8.9 | 8.8 | 9.1 | 8.9 | 9.2 | 9.050 | **9.0** | 9.0 | 0 | carried. A midpoint, rounded down. |
| 09 Agentic | 9.2 | 9.3 | 9.2 | 8.9 | 9.3 | 9.3 | 9.2 | 9.200 | **9.2** | 9.2 | 0 | carried |
| 10 Uplift | 9.0 | 9.1 | 8.9 | 8.8 | 8.9 | 9.0 | 9.0 | 8.9625 | **9.0** | 9.0 | 0 | `demo_payload` locked. `prepare` and `train` are still stale, so T stays 9.0. Still a round-up. |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1 | 9.1 | 9.1125 | **9.1** | 9.1 | 0 | carried |
| 12 Tabular | 9.1 | 9.2 | 9.1 | 9.1 | 9.2 | 9.0 | 9.1 | 9.1125 | **9.1** | 9.1 | 0 | carried |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.9 | 9.1 | 9.0 | 9.0 | 9.025 | **9.0** | 9.0 | 0 | carried |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.300 | **9.3** | 9.3 | 0 | carried. 5 of 6 stages have no lock entry (WP-C1). |

**Result: 13 of 14 projects are at or above 9.0. 02 and 05 crossed, and 07 rose to 9.1.** Only 01 is below, at 8.90 (R9).
- Mean of the rounded overalls: 9.05 → **9.06**.
- Thin margins:
  - 02 at exactly 9.000;
  - 05 at 9.0125;
  - 10 at 8.9625, a round-up;
  - 04 at 9.000;
  - 13 at 9.025.
- Any T or V regression on 02 drops it back to 8.9. Fixing N1 and N3 is what protects it.

**01's path to 9.0:** R9 alone (S 8.7 → 9.1) gives 8.95, which rounds down to 8.9. 01 also needs T at 9.0 (its WP-C1 lock cleanup, 8.9625 → 9.0) or V at 9.0. Both are in the handoff.
