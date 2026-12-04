# Post-Phase-1 re-review: grades for projects 01–13 and 15

Date: 2026-12-04
Reviewer: Claude Code (read-only). The only files written are the three in this folder.
Rubric: `collaboration/reviews/20261127-grade-review-all/RUBRIC.md` (the rubric the 11/30 and 12/01 rounds used).
Baseline: `collaboration/reviews/20261201-committed-rereview/NN-*.md` and `collaboration/reviews/20261202-execution-plan/OPUS-closeout-review.md`.
Open items: `collaboration/reviews/20261202-execution-plan/plan.md` §3, §5 and §7. Phase 2 (R1–R14, O1–O8) is not approved, and the owner-decision exclusions still apply. All of them are scored as open.

## Tree graded and commit status

- When this review began, HEAD was `2c23aa20` and Phase 1 was uncommitted. **During the review the owner committed it as `f741ea63` ("feat(phase1): close 2026-12-02 plan Phase 1", 2026-12-04 09:53 +0100).** The tree is now clean.
- I checked that the commit matches what I reviewed. `git diff --diff-filter=M 2c23aa20 f741ea63 | shasum -a 256` = `267b5506…7ecd`. That equals the `git diff HEAD` hash I recorded before starting. The 18 evidence files that were untracked are now added. I checked the 03 and 08 artifact hashes against `C-result.md` and `F-result.md`: `65243c25…`, `3d1fe508…`, `dabd58ff…` and `b3a03bee…`.
- **So every score below rests on files committed at `f741ea63`.** The line numbers cited are valid at that commit. I made no git mutation.

## Scoring convention

- Each axis is the plain mean of its two sub-scores, kept unrounded.
- Overall = mean of the four axes, rounded to one decimal, with exact midpoints rounded down. This matches most 12/01 reports (03, 04, 06, 08, 09, 11, 12).
- One project depends on the convention. **04** is 8.8625 → 8.9 this way. If each axis is rounded first, as the 12/01 report for 01 did, 04 becomes 8.85 → 8.8. Every other project gets the same grade under both conventions. See OWNER-QUESTIONS Q1.

## Grades

| Project | C | L | R | S | Q | T | V | Contents | Results | Tech | Viz | Overall | 12/01 | Change | Reason for change |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 8.9 | 8.9 | 8.6 | 8.7 | 8.9 | 8.8 | 8.95 | 8.75 | 8.80 | 8.8 | **8.8** (8.825) | 8.7 | +0.1 | (1) C: precision is now defined correctly: 4 of 84 predicted positives, 92 actual (`story.yaml:170`, `README.md:119`, docs `:85`). (2) V: the ladder is retitled with overlapping intervals (`figures.py:582`), the FN bar is relabelled (`:625`), and the rerun has Wilson whiskers (`rerun_comparison.json` error_y). |
| 02 Demand | 9.1 | 8.8 | 9.0 | 8.5 | 9.0 | 8.5 | 8.8 | 8.95 | 8.75 | 8.75 | 8.8 | **8.8** (8.8125) | 8.6 | +0.2 | (1) L/C: the limit lines no longer deny the paired interval (`README.md:153`, docs `:80`), the report heading is fixed (`m5_full_report.py:419`; `report.html` has 0 "wave-32 catalog curves"), and the techniques are tagged by track (`portfolio.yaml:7-10`). (2) V: the whisker is explained (`m5_full_candidate_ranking.json` subtitle; `story.yaml:244`), the subtitle now reads "best single on test", and `xaxis2` is themed. |
| 03 Anomaly | 9.2 | 9.1 | 9.2 | 8.7 | 9.1 | 9.0 | 9.0 | 9.15 | 8.95 | 9.05 | 9.0 | **9.0** (9.0375) | 9.0 (8.975) | 0.0 (+0.06 raw) | (1) C/S: the ≈0.23 prevalence floor now sits at all three headline sites (`README.md:61-62`, `story.yaml:7`, docs `:35`). The nine-series interval +0.194 [+0.002, +0.377] is disclosed (`README.md:119`, `story.yaml:161`, docs `:101`) and matches `nab_ensemble_bootstrap.json`. (2) Q/R: the bootstrap now has a CLI producer (`cli.py:230-236`). |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.6 | 8.9 | 8.7 | 8.8 | 9.05 | 8.80 | 8.80 | 8.8 | **8.9** (8.8625) | 8.7 | +0.2 | (1) C/R: the copy no longer contradicts itself. ECE and calibration claims are retracted everywhere (docs `:112-113`, `README.md:324-325`, `story.yaml:154-160`), the unsourced 24/250 and 15/250 points are gone, and the keyword-first router is gone. (2) S/L: AURC 0.0068 [0.0037, 0.0106] is cited (docs `:63`, matching `risk_coverage/metrics.json`), and the lead now states the flip (docs `:8`). |
| 05 Churn | 9.1 | 9.0 | 8.0 | 8.6 | 8.5 | 8.5 | 8.2 | 9.05 | 8.30 | 8.50 | 8.2 | **8.5** (8.5125) | 8.4 | +0.1 | (1) S/C: the external placement now includes the published logistic 0.845, single-split vs 10-split means, and the 0.829 arm (docs `:53`, `story.yaml:234`). (2) V: README links the committed PNGs (`README.md` figure table), and the captions describe the contact-everyone jump and the PR trace as drawn (docs `:49-50`, `story.yaml:405-409`). |
| 06 Routing | 9.2 | 9.3 | 9.1 | 8.8 | 9.1 | 9.0 | 8.9 | 9.25 | 8.95 | 9.05 | 8.9 | **9.0** (9.0375) | 9.0 (8.9875) | 0.0 (+0.05 raw) | (1) L: the retracted small-case optimality wording is gone from the diagram (`06-routing-optimization-4.ts:31`), the story and `DESIGN.md:53`. (2) C: the story frontier bullet carries the headline caveat (`story.yaml:272-273`). |
| 07 Mobility | 9.1 | 9.1 | 9.0 | 8.7 | 9.1 | 8.9 | 9.1 | 9.10 | 8.85 | 9.00 | 9.1 | **9.0** (9.0125) | 8.9 | +0.1 | (1) L/V: validation margins are attributed per challenger and 3.174 is gone (docs `:43-48`). The top-5 subtitle states the full-holdout window, and the transfer title restores the MAPE win with one precision. The weather wording and sample-count note are fixed (docs `:112-113`). The 25 h label is fixed in `mobilityPipeline.ts:60`. (2) Q: tests now pin the sign convention and the relabel (`tests/test_transfer.py:27-29,77-78`). |
| 08 Serving | 9.1 | 9.1 | 8.9 | 8.8 | 9.1 | 8.9 | 9.1 | 9.10 | 8.85 | 9.00 | 9.1 | **9.0** (9.0125) | 8.9 | +0.1 | (1) S/L: drift is stated as one-sided, with the coarse n=40 p95 and the ratio assumption (`story.yaml:132-135`, docs `:42-46`). Plain terms carry the qualifier (`story.yaml:63`), and "quantization frontier" is gone from root `README.md:57`. (2) V/Q: categorical x-axis (`figures.py:67,126`), `toks_per_s` embedded (docs `:83`), and a CLI test (`tests/test_bench_math.py:167`). |
| 09 Agentic | 9.2 | 9.3 | 9.2 | 8.9 | 9.3 | 9.3 | 9.2 | 9.25 | 9.05 | 9.30 | 9.2 | **9.2** (9.20) | 9.1 | +0.1 | (1) L/T: the suite cap is restored (`live_confirmation_20261119/README.md:20`), the hash and relabel are disclosed (`:31`), the driver note is in `run_repeats.sh:37`, and the pre-pass source is cited (docs `:43,66,121`; `DESIGN.md:191`). (2) V: `suite_summary` plots rates with Wilson whiskers, and the title names latency 12/19. |
| 10 Uplift | 9.0 | 9.1 | 8.4 | 8.5 | 8.9 | 8.5 | 8.6 | 9.05 | 8.45 | 8.70 | 8.6 | **8.7** (8.70) | 8.6 | +0.1 | (1) C/L/R: every two-arm dollar figure in the story is labelled sample-scale, and the derived population figures are removed (`story.yaml:3,15,21,47,280,289`). "Peaks" and "maximizes" are gone from the frontier title. (2) Q: the figure-title and whisker tests read from `metrics.json` (`tests/test_figure_titles.py:69`). |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1 | 9.1 | 9.10 | 9.10 | 9.15 | 9.1 | **9.1** (9.1125) | 9.0 | +0.1 | (1) L/S: the story tally now reads "Clearly fastest", 2/10 with 8 within noise (`story.yaml:207`), and the caption says load plus query (`:441`). (2) Q/V: the tie logic is data-driven and tested (`figures.py:113-117`, `tests/test_report.py:16`), and the right speedup axis is titled. |
| 12 Tabular | 9.1 | 9.1 | 9.1 | 9.1 | 9.1 | 9.0 | 9.1 | 9.10 | 9.10 | 9.05 | 9.1 | **9.1** (9.0875) | 9.0 | +0.1 | (1) S/Q: the day-block [29.70, 52.29] and week-block [33.04, 47.09] intervals come from the extended CLI (`stages.py:477`; `tests/test_stages.py:80-92`) and are cited with a not-in-`metrics.json` caveat (`README.md:89-93`, `story.yaml:253-257`, docs `:81-84`). (2) L: the ablation now reads "23.4 and 23.6" (`story.yaml:365`). |
| 13 Serving | 9.1 | 9.0 | 9.0 | 8.0 | 8.8 | 9.0 | 8.4 | 9.05 | 8.50 | 8.90 | 8.4 | **8.7** (8.7125) | 8.6 | +0.1 | (1) Q/C: there is a prose-to-metrics test (`tests/test_readme_numbers.py:19-40`), and the stale v1 docstring and DESIGN text are fixed (`service/__init__.py:1-6`, `DESIGN.md:85-86`). (2) V: all four PNGs exist and are linked (`README.md` §Figures, docs `:69,83`). Capped by clipped subtitles on both new PNGs. |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.45 | 9.30 | 9.15 | 9.3 | **9.3** (9.30) | 9.2 | +0.1 | (1) L: "ceiling" survives only in the kept qualifier (`story.yaml:168`), and the B2 grid corner is disclosed (`README.md:42`, `story.yaml:75`, docs `:43`). (2) Q/V: the headline gate now covers docs (`scripts/check_headline_numbers.py:310`), and the slice range is tightened with `|ε|` labels (`figures.py:271`; PNG viewed). |

### Summary

| Project | 11/30 (committed `2c23aa20`) | 12/01 (working tree) | 12/04 (committed `f741ea63`) | At or above 9.0 |
|---|---|---|---|---|
| 01 | 8.6 | 8.7 | 8.8 | no |
| 02 | 8.1 | 8.6 | 8.8 | no |
| 03 | 8.7 | 9.0 | 9.0 | yes (thin, 9.04) |
| 04 | 8.5 | 8.7 | 8.9 | no |
| 05 | 8.3 | 8.4 | 8.5 | no |
| 06 | 8.9 | 9.0 | 9.0 | yes (thin, 9.04) |
| 07 | 8.8 | 8.9 | 9.0 | yes (thin, 9.01) |
| 08 | 8.7 | 8.9 | 9.0 | yes (thin, 9.01) |
| 09 | 9.1 | 9.1 | 9.2 | yes |
| 10 | 8.3 | 8.6 | 8.7 | no |
| 11 | 8.9 | 9.0 | 9.1 | yes |
| 12 | 8.9 | 9.0 | 9.1 | yes |
| 13 | 8.4 | 8.6 | 8.7 | no |
| 15 | 9.1 | 9.2 | 9.3 | yes |

8 of 14 are at or above 9.0. At 12/01 the count was 6 on the working tree, and 2 on the committed tree. Four of the eight (03, 06, 07, 08) clear 9.0 by 0.05 or less.

## What blocks 9.0, per project below it

All of these are open. None is scored as closed.

**01 RAG (8.8)**
- S 8.6 ceiling: one same-family judge, a set read four times, and a rerun that did not reproduce. Needs R9 (owner decision).
- Q 8.7: `dvc.lock:123` still records `reports/figures` as one directory output. `dvc.yaml:61-62` still gives `failure_taxonomy.*` to `evaluate_retrieval` (O7, not approved).
- R: no paired test for R0→S3 (R12, not approved).
- L residual, copy-only and in Phase 1 scope but missed:
  - `story.yaml:210` "the hybrid lifts recall@5 0.924 → 0.946".
  - `story.yaml:291` (retrieval_ladder caption) "S3 lifts final_v3 recall@5".
  - Both contradict the corrected "Wilson intervals overlap" wording.
- Even with L, Q and V at 9.0, the overall reaches about 8.9 while S stays at 8.6.

**02 Demand (8.8)**
- S 8.5: the 0.0009 blend-over-store edge has no interval (R3, refit not approved).
- T 8.5: `evaluate_m5_full` is frozen, has no lock entry and no `cache: false` (O2). `m5_full.py` (2,132 lines) and `m5_track.py` (2,342 lines) are oversized.
- L: `demo_payload.json:346` `curve_provenance` still says "wave-32 catalog run: every candidate fit at the test origin". It is shown in the Forecast workbench (`apps/showcase-web/src/demos/forecast-workbench/payload.ts`). A1-4 was reverted because regeneration also changed `groups.ensemble.rule`, which is the owner-excluded selection rule.
- L: `evaluation_metadata.json:5` `provenance_ref` is still the broken path (O1). The writer is fixed at `m5_full.py:1627`.

**04 NLP (8.9; 8.8 under the round-first convention)**
- S 8.6: the committed +0.001 fresh delta has no paired interval. The DistilBERT reference is self-reported (R13, not approved).
- T 8.7: headline training sits outside DVC, `dvc dag` exits 255 (owner exclusion), and `cli.py:329` uses a hard-coded `parents[4]` path.
- R/L minor: `reports/llm_cascade.json:5` `routing_fit` still reads "validation only" (a protected report; not edited).
- V 8.8: unchanged. The cascade 0–1 panel and the confusion-matrix orientation remain.

**05 Churn (8.5)**
- R 8.0: `reports/metrics.json` md5 `34ac1fe7…` vs `dvc.lock:244` `30ab4cbe…`, and `report.html` is stale. Needs R1.
- S 8.6: no retained interval against a logistic comparator (R1), permutation importance (R4) and served-policy fairness (R14) are open.
- Q 8.5: NaN in `reports/models/serving/meta.json` and the `naive_majority` key (O4).
- V 8.2: the figures themselves are unchanged. Only the captions now describe the defects, and 6 of 8 README rows are "spec only".
- New copy defect (Phase 1): docs `:53` and `story.yaml:234` read "has ROC-AUC 0.829–0.839 (including the 0.829 logistic arm), or just below published IBM Telco results". Dropping "at" left "or just below" without its first half.

**10 Uplift (8.7)**
- R 8.4: the two-arm dollars, break-even 0.2999 and grid are still mixed-scale in `metrics.json`. The copy now labels them sample-scale, but the population-scale grid is not computed. The MDE is not persisted (R8).
- V 8.6: the deciles and cost sweep have no uncertainty (R8).
- T 8.5: `revenue_per_conversion` 114.0 is hard-coded (`params.yaml:13`) and reused for three-arm results. The "measured 116.36" cited at 12/01 is not in any committed `reports/*.json` (I grepped; D2-5 is blocked). The X-learner still estimates propensity.

**13 Serving (8.7)**
- S 8.0: no CI on p50/p95, p99 at n=300, and a knee read from non-monotone points. The thread-matched rerun is R10.
- R/Q: `params.yaml:26` reproduction tolerance is 0.05, the frame sha is not asserted, and `metrics.json` `_meta.data_contract_sha256` is `null` (R11).
- V 8.4:
  - Footprint panel units are still mixed (R11).
  - Both new PNGs clip their subtitles at the right edge: `backend_comparison_slope.png` ends "ONNX uses the rur…" and `batch_throughput_curve.png` ends "…native 66x and ONNX 1…".
  - The batch subtitle says latency "stays comparatively flat", while native p50 goes from about 0.065 s to 0.21 s at batch 128 on the same figure.

## Thin 9.0s: what keeps them at risk

- **03 (9.04):** S 8.7 needs VUS-PR and a strong univariate baseline (R7). `dvc.yaml` `nab_page_analysis` outs still omit the bootstrap and figure (O3). NAB artifacts have no `_meta`.
- **06 (9.04):** the per-instance vehicle/distance figure was skipped (E1-3, optional). The 5-seed ALNS run (R5) is not approved.
- **07 (9.01):** there is no validation-noise estimate behind the serving choice (R6). The DVC cycle is excluded.
- **08 (9.01):**
  - The gate is still STOP.
  - `remeasure_gate.json:9` "quiet machine" and the unexplained 12.7% at `:47` are open (O5).
  - The tracked `report.html` still embeds the old "near-linearly" title and `dtick: 1` axis. It is a DVC output.

## Verified this round

- All 14 `story.yaml` files: `lint_story_language` exit 0 (0 errors, 0 warnings). `check_headline_numbers --check` exit 0 (24 claims, 0 findings). `check_docs` exit 0. `check_short_copy --check` passed (42 surfaces).
- Project suites, run with `OMP_NUM_THREADS=1 uv run --offline pytest projects/NN -q -o addopts="" --import-mode=importlib -p no:cacheprovider`. All exited 0:

  | Project | Result |
  |---|---|
  | 01 | 189 passed, 1 skipped |
  | 03 | 126 passed |
  | 04 | 94 passed |
  | 05 | 69 passed |
  | 06 | 176 passed |
  | 07 | 71 passed |
  | 08 | 22 passed |
  | 09 | 108 passed |
  | 10 | 72 passed |
  | 11 | 50 passed |
  | 12 | 44 passed |
  | 13 | 44 passed |
  | 15 | 41 passed |

- Recomputed or read directly from committed files:
  - **01:** figure JSON titles and labels, and the rerun Wilson whiskers. The 24/28 interval is +2.40/−4.82, which is asymmetric as Wilson should be.
  - **03:** `nab_ensemble_bootstrap.json` values (12- and 9-series). They match all three copy sites.
  - **04:** `risk_coverage/metrics.json` AURC 0.006772 [0.003667, 0.010626]. It matches docs `:63`.
  - **05:** `metrics.json` md5 still differs from the lock.
  - **07:** figure titles. `test_transfer.py` asserts are present.
  - **08:** latency x-axis `type: category`. `toks_per_s` is embedded.
  - **09:** grading-file sha256 starts `73d1933a`, the same as the README. The suite-summary rates are 15/15, 13/13, 18/19, 12/19 and 5/6.
  - **10:** no 116.36 in committed reports. `revenue_per_conversion` is 114.0.
  - **12:** `metrics.json` has no `gain_vs_lag_24h_ci`, so the caveat in the copy is true.
  - **13:** `_meta.data_contract_sha256` is null. Tolerance is 0.05.
  - **15:** a ceiling grep returns only `story.yaml:168`. The docs surface is in the gate.
- PNGs viewed: 01 `retrieval_ladder`, 13 `backend_comparison_slope` and `batch_throughput_curve`, 15 `gap_by_slice`.
- Online check (2026-12-04): arXiv:2611.12942 exists, v2 dated 14 Nov 2026. The abstract page does not show Table 17. The logistic 0.845 value rests on the 12/01 reviewer's fetch of the HTML table, which I did not repeat.

## Not verified

- The project 02 suite (about 350 s) was not re-run. I rely on `A-result.md` (218 passed) and the `CLOSE-result.md` full suite (1,578 passed, 1 skipped).
- ruff, mypy, `mkdocs build --strict` and the `npm` test, lint and build steps were not re-run, because they write caches or build output. I rely on `CLOSE-result.md`.
- The project 12 `naive-gain-interval` CLI was not run. It needs the gitignored `lightgbm.pkl` and is a run not approved for this review. The day and week values rest on the CLI output in `A-result.md` and the independent 12/01 in-memory recompute. Both agree.
- I did not view most PNGs: the 02 figures, 04 PNGs, 05, 07, 08, 09, 10 and 11. I graded their JSON specs.
- I did not repeat the web searches for SOTA comparisons. No S change this round rests on a new external citation.
