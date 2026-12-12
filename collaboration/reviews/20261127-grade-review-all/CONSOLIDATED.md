# Grade update, all 14 projects (2026-11-27)

**Status: approved and applied by the owner, 2026-11-27.**
- Rounding rule: midpoints round down (04 = 8.6, consistent with the reviewer). Applied to every project.
- Project 15 stays held at 9.0 in the record until the Opus re-review confirms it. Its 9.1 is not recorded.
- Copy and evidence corrections are assigned in `collaboration/designs/20261127-grade-review-corrections/03-implementation-handoff.md`.

Independent Opus review per project, read-only, against `RUBRIC.md`. Each review recomputed headline numbers from committed files, checked copy against artifacts, and searched current literature (dates in each review). Nothing was edited in this round. Overall = mean of the four record axes (Contents, Results, Technologies, Visualizations), each the mean of its sub-scores.

Rounding: the overall shown is the reviewer's, rounded half-up unless stated. Two cases sit on a midpoint (04: 8.65; 15: 9.06). **Owner to choose one rule for all projects before the record changes.**

## Post-correction status (2026-11-27)

The correction round (`corrections-result.md`) changed copy, evidence labels, and
some analysis keys. It did not re-run any reviewer. The scores below are the
pre-correction reviewer scores. They are **not** re-graded. Each project needs
an Opus re-check of the corrected copy before its grade can change.

Corrections that change a reported number or claim (for the re-check):
- **07:** headline 28.3% → 15.0% vs aligned same-hour-yesterday (MASE 0.892). The corrected gain fails the original 20% accuracy gate, which is disclosed. Site copy updated (`docs/index.md`, `docs/llms.txt`, `docs/projects/index.md`).
- **08:** re-measure STOP disclosed; 8.8 is one-host only.
- **12:** the false early-stopping claim is removed.
- **01:** refusals 24/28 → 11/28 stated; "30/30" now carries the seven audit corrections.
- **04:** the cascade adoption gates are stated; the replication reversal is disclosed.
- **15:** the analysis moved to its own stage. The DVC lock has no entry for it yet, and that is an open question.
- **11:** parity is not checked in the real run. Copy unchanged, so the parity gap remains.

Grade record status: unchanged. Project 15 stays held at 9.0 (owner hold).

### Opus re-review of the corrected copy (2026-11-27, read-only)

Each project was re-reviewed against RUBRIC.md on the working tree. Scores are the re-review overall (mean of the four axes, rounded). Record grades are not changed by this table; the owner decides when to apply it.

| Project | Pre-correction | Re-review | Change | Main reason |
|---|---|---|---|---|
| 01 RAG | 8.5 | 8.5 | same | A copy line still says the 24/28 refusal result "holds steady"; the rerun gave 11/28 |
| 02 Demand | 8.9 | 9.0 | up | M5-winner gap now stated with a checked number; a repro comment says UCI is covered when dvc.yaml is synthetic only |
| 03 Anomaly | 8.6 | 8.6 | same | Short version says "9 series, 1,609 alerts" (1,609 is the total over 12 series); threshold-on-test caveat missing from docs |
| 04 NLP | 8.6 | 8.7 | up | Adoption gates and replication reversal now match code and rows; interval attributed to the wrong run |
| 05 Churn | 8.9 | 8.9 | same | README says selection re-runs under xgboost; the CLI runs it only for `auto` |
| 06 Routing | 8.8 | 8.8 | same | "Within 4.23% … on all 56" is a mean (worst is 19.48%) |
| 07 Mobility | 8.2 | 8.2 | same | 15.0% is against the aligned 24 h baseline; against the aligned 168 h baseline it is 8.4%, which the page does not state |
| 08 Serving | 8.4 | 8.3 | down | STOP verdict missing from public docs; "12.7%" disagreement not derivable from committed numbers |
| 09 Agentic | 9.0 | 9.0 | same | Docs say "all 12 hosted held-out tasks" (10 exist); broken "Repeat stability below" link |
| 10 Uplift | 8.9 | 8.8 | down | "3–4× hot" wrong for planning magnitudes (about 1.4–2.0×) in MODEL_CARD and README |
| 11 Data eng | 8.8 | 8.7 | down | Parity copy describes a cross-engine gate that the code does not have |
| 12 Tabular | 8.8 | 8.8 | same | Permutation importance sign bug (features.py ~231–235) makes the "orders lag_24 and lag_168 differently" claim false |
| 13 Serving | 8.7 | 8.5 | down | Hero latency chart draws lines in dict-key order (figures.py:34), zigzagging |
| 15 RL | 9.1 | 9.1 | same | Record held at 9.0; "statistically tied" should read "not distinguishable from zero"; README omits gap_by_slice.json |

Code defects found (not copy):
- 12: permutation sign in `features.py` ~231–235 (stored values have the wrong sign).
- 13: latency figure line order in `figures.py:34`.
- 03: `nab_page_analysis.py` rewrites `nab_sweep.json` with no DVC stage; re-running `cli nab-sweep` drops the analysis key.
- 15: `analyse_gap_by_slice` has no `dvc.lock` entry (open question).

Copy defects to fix before commit: the items listed per project above.

## Current status (2026-11-30)

The **Scores** table below is the original 2026-11-27 review and is kept for the record. The current scores are in the last section, **Storytelling redesign regrade at `14cab20f` (live `f384f1a`, 2026-12-12)**: 14 of 14 at or above 9.0, mean 9.14 (unrounded 9.139), with no thin round-ups remaining. The paragraph that follows describes the 2026-11-30 state and is kept for history. Seven projects are at 9.0 or above (03, 06, 08, 09, 11, 12, 15). 07 dropped to 8.8 on a newly found validation-split defect (F1). Recorded grades are unchanged and remain the owner's decision. Open fixes: 07's non-temporal validation split (F1); 01 and 10 copy (F2, F3); 13's thread-matched rerun (R10); 02's blend-edge interval (R3); 05's figures.

## Scores

| Project | Record before | Review overall | Direction | Axes (Contents / Results / Tech / Viz) | Main reason |
|---|---|---|---|---|---|
| 01 RAG agent | 8.8 | 8.5 | down | 8.70 / 8.15 / 8.35 / 8.8 | Refusals collapsed in the replication (24/28 → 11/28), not disclosed; "30/30 blind" headline omits seven post-review label corrections |
| 02 Demand forecasting | 9.0 | 8.9 | down | 9.15 / 8.75 / 8.95 / 8.9 | No number for the gap to the M5 winner (≈0.520 WRMSSE vs 0.621); a dvc repro command that doesn't rebuild the headline |
| 03 Anomaly detection | 9.0 | 8.6 | down | 8.90 / 7.80 / 9.15 / 8.5 | Precision defined wrongly in copy; "half of pages false" is 1 − macro precision, not a page share; no benchmark context |
| 04 NLP classification | 9.0 | 8.6 (8.65) | down | 8.75 / 8.05 / 9.0 / 8.8 | Cascade gate uses test and fresh labels, but copy says neither tunes the router; replication reverses the selection |
| 05 Churn pipeline | 9.0 | 8.9 | down | 9.15 / 8.6 / 9.1 / 8.9 | Docs claim a 25-trial Optuna search the record shows never ran; untraceable logistic CI; simple contract rule omitted |
| 06 Routing | 9.0 | 8.8 | down | 8.9 / 8.4 / 9.05 / 8.8 | No strong VRPTW baseline (PyVRP/HGS, OR-Tools GLS); "best-known by 10 s" ignores extra trucks; certificates in prose only |
| 07 Mobility | 9.0 | 8.2 | down | 8.55 / 7.25 / 8.85 / 8.3 | "Same hour yesterday" baseline is really a 25 h lag; true gain ≈15%, not 28%; no external comparison |
| 08 Inference serving | 8.8 | 8.4 | down | 8.8 / 8.15 / 8.0 / 8.8 | Re-measure gate returned STOP; article reports only "an uncommitted repeat"; ~500 lines of untested quality code |
| 09 Agentic workflows | 9.0 | 9.0 | same | 9.1 / 8.75 / 9.2 / 8.9 | Repeat-stability claim has no committed records; "within budget" headline misreads two budget misses; no single-prompt baseline |
| 10 Uplift | 9.0 | 8.9 | down | 9.0 / 8.75 / 9.0 / 8.9 | "2× too wide" understates measured miscalibration (≈3–4×); no S-learner or literature placement; wrong metric paths |
| 11 Data engineering | 9.0 | 8.8 | down | 8.9 / 8.45 / 8.85 / 9.0 | Parity gate "before timing" possibly not enforced across engines (reviewer's reading, not yet traced); pandas handicapped by column pruning |
| 12 Tabular lifecycle | 9.0 | 8.8 | down | 8.85 / 8.5 / 9.05 / 8.8 | "Every early-stopping-off row worsens validation MAE" is false (confirmed: dropout-on pairs improve); seasonal-naive floor is the weakest naive |
| 13 Model serving | 9.0 | 8.7 | down | 8.95 / 8.5 / 8.9 / 8.6 | Missing slim image in footprint figure; "noise" wording contradicts figure; unequal threading in the native vs ONNX comparison |
| 15 Dynamic pricing RL | 9.0 (held) | 9.1 | up | 9.25 / 9.0 / 9.1 / 8.9 | New gap-by-slice analysis; DVC lock stale for metrics.json (confirmed); slices not labelled post hoc |

## Summary

- Mean of the 14 reviewed overalls: about 8.7. Only project 09 holds at 9.0; project 15 reaches 9.1 but is held at 9.0 in the record.
- **Nobody reached 9.5.** The main shortfall across the set is copy that claims more than the committed evidence supports.
- The record's current table (12 of 14 at 9.0 or above) does not survive this review.

## Priority corrections (highest first)

Items that change a reported result, or that a reader would be misled by:

1. **07: baseline mislabel.** The headline gain is overstated (≈28% → ≈15% against true same-hour-yesterday). Needs a corrected analysis and a restated headline. Reviewer's arithmetic on the 25 h offset not yet independently traced.
2. **08: STOP not reported.** The committed gate verdict is STOP (+20.5% drift); the article omits it. Verified in `reports/remeasure_gate.json`.
3. **12: false early-stopping claim.** Verified in `analysis.ablation_post_freeze_diagnostics`: with dropout on, early stopping off improves validation MAE. Live copy in ~6 places.
4. **01: refusal collapse and label corrections.** Verified: `owner_sample_validated.json` records seven corrections after audit; the headline omits them.
5. **04: cascade gate contradicts copy.** Verified in `llm_cascade.py:353-359`: the test and fresh sets decide adoption, but copy says they don't.
6. **03: precision and false-page wording.** Metric definition and share figures don't match the code or counts.
7. **05: phantom Optuna search.** Docs claim a 25-trial search; record shows zero trials. Confirmed.
8. **06: anytime claim without vehicles.** "Best-known by 10 s" omits the extra trucks.
9. **11: parity gate scope.** Needs tracing before any correction.
10. **13: footprint figure and threading asymmetry.** Needs a rerun to settle the threading question.
11. **15: stale DVC lock.** Confirmed. Fix with a separate analysis output and an updated lock.

## Open decisions for the owner

- **Rounding rule.** Two midpoint cases (04 at 8.65, 15 at 9.06).
- **Whether to lower the record now.** The current 9.0 entries rest on agent self-assessment. Independent review is consistently lower.
- **Which runs to fund.** Several reviews recommend new runs (07 Chronos-2 arm, 06 PyVRP arm, 10 S-learner, 09 baseline agent, 13 threading check, 01 fresh held-out set). Each has a cost estimate in its review.
- **Deploy state.** Live `/health` still reported `f26bf9d9` when last checked, not `afe67bc8`. Not resolved.

## Not done in this round

- No article, code, or grade was changed.
- No pipeline or paid run was executed; all checks were read-only recomputations.
- Figures were checked from their JSON and captions, not rendered.

## Fixed-copy re-review and record status (updated 2026-11-29)

Source: `re-review-fixed/SUMMARY.md` (fourteen read-only Opus re-reviews, 2026-11-28, on the working tree after the fix wave). Overall = mean of four axes, rounded (midpoints down). The **Record** column is the grade currently recorded in the portfolio; the owner has not yet decided whether to lower it.

| Project | Record | Re-review (fixed copy) | Main remaining reason |
|---|---|---|---|
| 01 RAG | 8.5 | 8.6 | Headline F1 0.9091 shown without rerun caveat; no published comparison; dvc.yaml output overlap |
| 02 Demand | 8.9 | 9.0 | `llms.txt` stale 0.6161; "multi-day run" implies a wall-clock duration; no neural arm |
| 03 Anomaly | 8.6 | 8.7 | Stale `nab_sweep.json` block; no comparison with current detectors |
| 04 NLP | 8.6 | 8.7 | `story.yaml` still attributes the interval to the committed gain; fresh-split numbers only in gitignored files |
| 05 Churn | 9.0 | 8.9 | Headline compares only against the weakest baseline; no literature placement |
| 06 Routing | 9.0 | 8.8 | No strong VRPTW baseline; `llms.txt` and landing card still say "within 4.2%" |
| 07 Mobility | 8.2 | 8.3 | xGB 168 h gain should be 12.2% (not 12.1%); aligned analysis has no pipeline stage |
| 08 Serving | 8.8 | 8.5 | Hero "zero failures" without STOP; 12.7% not derivable; no outside comparison |
| 09 Agentic | 9.0 | 9.0 | "Sealed" wording; no single-prompt baseline; τ-bench comparison missing |
| 10 Uplift | 9.0 | 8.9 | No literature placement; dangling "interval below" reference |
| 11 Data eng | 8.8 | 8.8 | Hero diagram shows a pre-timing gate; "pandas 2.x" remains; no public anchor |
| 12 Tabular | 8.8 | 8.8 | `data/feature_selection.json` had negated values; no SOTA framing |
| 13 Serving | 9.0 | 8.8 | Image breakdown does not sum; footprint subtitle clipped; threading unmeasured |
| 15 RL | 9.0 (held) | 9.1 | Stage has no `dvc.lock` entry; restamp conflicts with the lock |

**Count against the owner's rule ("send the orchestrator message when covered and graded 9 or more"):** at 9.0 or above, 3 of 14 (02, 09, 15). Below 9.0, 11 of 14.

**Since the re-review (2026-11-28 remaining-fixes wave):** the copy and code fixes listed in each re-review were applied (`collaboration/reviews/20261128-re-review-remaining-fixes/00-consolidated-result.md`). Nothing was committed. The fixed-copy scores above have **not** been re-reviewed against the post-wave tree, so they describe the state before that wave. A test-fixture correction in `ForecastWorkbench.test.tsx` (0.6161 → 0.6211) followed, and Kimi reports the suite green.

**Open decisions:**
- Whether "graded 9 or more" means these re-review scores or the recorded grades.
- Whether to lower the recorded grades to the re-review scores now.
- Project 15: restamp vs `dvc.lock` conflict, and the missing lock entry for `analyse_gap_by_slice`.
- Project 07: confirm the 12.2% correction (applied in the wave; the record entry still needs the owner's sign-off).
- Live `/health` deploy sha vs HEAD: unresolved.

No grade in the **Record** column has been changed by this update.

## Post-wave re-review scores (updated 2026-11-29)

Source: `../20261128-post-wave-rereview/SUMMARY.md` (fourteen read-only Opus re-reviews on the working tree after the 2026-11-28 remaining-fixes wave and the gap-plan work). Overall = mean of four axes, midpoints rounded down. The **Record** column above is unchanged: the owner has not yet decided whether to lower recorded grades.

| Project | Record | Post-wave re-review | Change vs fixed-copy re-review | At 9.0? |
|---|---|---|---|---|
| 01 RAG | 8.5 | 8.4 | 8.6 → 8.4 | no |
| 02 Demand | 8.9 | 8.8 | 9.0 → 8.8 | no |
| 03 Anomaly | 8.6 | 8.6 | 8.7 → 8.6 | no |
| 04 NLP | 8.6 | 8.4 | 8.7 → 8.4 | no |
| 05 Churn | 9.0 | 8.7 | 8.9 → 8.7 | no |
| 06 Routing | 9.0 | 8.8 | 8.8 → 8.8 | no |
| 07 Mobility | 8.2 | 8.4 | 8.3 → 8.4 | no |
| 08 Serving | 8.8 | 8.5 | 8.5 → 8.5 | no |
| 09 Agentic | 9.0 | 9.0 | 9.0 → 9.0 | yes |
| 10 Uplift | 9.0 | 8.9 | 8.9 → 8.9 | no |
| 11 Data eng | 8.8 | 8.6 | 8.8 → 8.6 | no |
| 12 Tabular | 8.8 | 8.7 | 8.8 → 8.7 | no |
| 13 Serving | 9.0 | 8.7 | 8.8 → 8.7 | no |
| 15 RL | 9.0 (held) | 9.0 | 9.1 → 9.0 | yes |

**Count against the owner's rule:** at 9.0 or above, 2 of 14 (09, 15). The rule "send the orchestrator message when covered and graded 9 or more" is not met, so the orchestrator push message was not sent. Projects 05, 06, and 13 are recorded at 9.0 but score below it after the post-wave re-review, and project 02 (recorded 8.9, fixed-copy 9.0) now scores 8.8. The owner needs to decide on these.

**Caveats:**
- Project 10's score is from its single re-review; its agent's final report reached the same 8.9.
- The post-wave scores describe the uncommitted working tree after the gap work. Nothing is committed or pushed.
- Open decisions unchanged: what "graded 9 or more" means (re-review or recorded grade), whether to lower the recorded grades, project 15's restamp-vs-lock conflict, and the live `/health` sha mismatch.

## Committed-tree re-review scores (2026-11-30)

Source: `../20261130-committed-rereview/` (fourteen read-only Opus re-reviews on the committed tree at HEAD 2c23aa20, with the four owner-decision items and the dvc dag overlap excluded as new gaps). Overall = mean of four axes, midpoints round down. The **Record** column above is unchanged.

| Project | Record | Post-wave (working tree) | Committed-tree re-review | At 9.0? |
|---|---|---|---|---|
| 01 RAG | 8.5 | 8.4 | 8.6 | no |
| 02 Demand | 8.9 | 8.8 | 8.1 | no |
| 03 Anomaly | 8.6 | 8.6 | 8.7 | no |
| 04 NLP | 8.6 | 8.4 | 8.5 | no |
| 05 Churn | 9.0 | 8.7 | 8.3 | no |
| 06 Routing | 9.0 | 8.8 | 8.9 | no |
| 07 Mobility | 8.2 | 8.4 | 8.8 | no |
| 08 Serving | 8.8 | 8.5 | 8.7 | no |
| 09 Agentic | 9.0 | 9.0 | 9.1 | yes |
| 10 Uplift | 9.0 | 8.9 | 8.3 | no |
| 11 Data eng | 8.8 | 8.6 | 8.9 | no |
| 12 Tabular | 8.8 | 8.7 | 8.9 | no |
| 13 Serving | 9.0 | 8.7 | 8.4 | no |
| 15 RL | 9.0 (held) | 9.0 | 9.1 | yes |

**Count against the owner's rule:** at 9.0 or above, 2 of 14 (09, 15). The same two as post-wave. The rule "send the orchestrator message when covered and graded 9 or more" is still not met.

**Concerns the committed-tree pass surfaced (not yet acted on):**
- 02: the served `report.html` is stale and contradicts the README; `catalog_forecasts.parquet` is gitignored yet listed as committed, so `test_m5_full_refit.py:242` fails on a clean checkout (212 passed, 1 skipped, 1 failed).
- 05: committed `reports/metrics.json` lacks the `analysis` block, so the `sensitivity` and `demo_payload` commands fail on the committed tree.
- 10: two-arm dollar figures mix scales (treated-only conversions against all-row send cost); the $0.01 verdict holds, the break-even and gain figures do not.
- 13: DESIGN.md still describes the v1 MLP; the "bit-for-bit" claim is not enforced by the gate.
- 07: the evaluate → aligned_naive DVC cycle (`dvc.yaml:109-129`) is separate from the excluded lock entry.

**Recorded grades are still the owner's call.** Projects 05, 06, and 13 are recorded at 9.0 and score below it now; project 02 is recorded at 8.9 and scores 8.1.

## Post-Phase-1 re-review scores (2026-12-04)

Sources:
- `../20261201-committed-rereview/`: fourteen working-tree re-reviews after the 2026-12-01 cover-issues round.
- `../20261204-post-phase1-rereview/GRADES.md`: re-scored after Phase 1 of `../20261202-execution-plan/plan.md`, on the committed tree at `f741ea63`.

Method:
- Overall = mean of the four axes, using unrounded axis means. Exact midpoints round down.
- Owner-decision exclusions and unapproved Phase 2 items (R1–R14, O1–O8) are scored as open.

The **Record** column is unchanged.

| Project | Record | 11/30 committed | 12/01 working tree | 12/04 committed (`f741ea63`) | At 9.0? |
|---|---|---|---|---|---|
| 01 RAG | 8.5 | 8.6 | 8.7 | 8.8 | no |
| 02 Demand | 8.9 | 8.1 | 8.6 | 8.8 | no |
| 03 Anomaly | 8.6 | 8.7 | 9.0 | 9.0 | yes (thin) |
| 04 NLP | 8.6 | 8.5 | 8.7 | 8.9 | no |
| 05 Churn | 9.0 | 8.3 | 8.4 | 8.5 | no |
| 06 Routing | 9.0 | 8.9 | 9.0 | 9.0 | yes (thin) |
| 07 Mobility | 8.2 | 8.8 | 8.9 | 9.0 | yes (thin) |
| 08 Serving | 8.8 | 8.7 | 8.9 | 9.0 | yes (thin) |
| 09 Agentic | 9.0 | 9.1 | 9.1 | 9.2 | yes |
| 10 Uplift | 9.0 | 8.3 | 8.6 | 8.7 | no |
| 11 Data eng | 8.8 | 8.9 | 9.0 | 9.1 | yes |
| 12 Tabular | 8.8 | 8.9 | 9.0 | 9.1 | yes |
| 13 Serving | 9.0 | 8.4 | 8.6 | 8.7 | no |
| 15 RL | 9.0 (held) | 9.1 | 9.2 | 9.3 | yes |

**Count against the owner's rule:** 8 of 14 are at 9.0 or above on the committed tree (03, 06, 07, 08, 09, 11, 12, 15). Four of them (03, 06, 07, 08) clear 9.0 by 0.05 or less. The rule "send the orchestrator message when covered and graded 9 or more" is still not met.

**Main remaining reason, per project below 9.0:**
- **01:** S ceiling (one judge family, a set read four times, a rerun that did not reproduce; R9). The DVC lock and `failure_taxonomy` ownership are still stale (O7). Two "lifts" lines survive in `story.yaml` (:210, :291).
- **02:** The 0.0009 blend-over-store edge has no interval (R3). The demo `curve_provenance` is stale because A1-4 was reverted. The `evaluate_m5_full` stage is a placeholder (O2).
- **04:** The committed +0.001 delta has no interval. The SOTA reference is self-reported (R13). Headline training sits outside DVC.
- **05:** The canonical `metrics.json` and `report.html` disagree with `dvc.lock` (R1). The figures are not rebuilt. A garbled "or just below" placement sentence was introduced (docs :53, `story.yaml:234`).
- **10:** The two-arm dollars are sample-scale, with no population-scale grid. Deciles and the cost sweep have no uncertainty (R8). The 116.36 value has no committed source.
- **13:** Thin statistics (no CI; p99 at n=300). The 0.05 tolerance and the unasserted sha (R11). Both new PNGs clip their subtitles.

**Recorded grades are still the owner's call.** Of the five projects recorded at 9.0 (05, 06, 09, 10, 13; 15 is held at 9.0), three (05, 10, 13) score below it on the committed tree. Project 02 is recorded at 8.9 and scores 8.8. Project 07 is recorded at 8.2 and now scores 9.0.

## Post-Phase-2 / Wave-3 re-review scores (2026-12-09)

Source: `../20261209-post-wave3-rereview/GRADES.md`, graded on `484c4aca`. That commit is on `main` and equals `origin/main`, so the graded tree is clean and pushed. Method unchanged. The **Record** column is unchanged.

| Project | Record | 12/04 (`f741ea63`) | 12/09 (`484c4aca`) | At 9.0? |
|---|---|---|---|---|
| 01 RAG | 8.5 | 8.8 | 8.9 | no |
| 02 Demand | 8.9 | 8.8 | 8.8 | no |
| 03 Anomaly | 8.6 | 9.0 | 9.0 | yes (thin) |
| 04 NLP | 8.6 | 8.9 | 8.9 | no |
| 05 Churn | 9.0 | 8.5 | 8.7 | no |
| 06 Routing | 9.0 | 9.0 | 9.1 | yes |
| 07 Mobility | 8.2 | 9.0 | 8.8 | no |
| 08 Serving | 8.8 | 9.0 | 9.0 | yes (thin) |
| 09 Agentic | 9.0 | 9.2 | 9.2 | yes |
| 10 Uplift | 9.0 | 8.7 | 8.9 | no |
| 11 Data eng | 8.8 | 9.1 | 9.1 | yes |
| 12 Tabular | 8.8 | 9.1 | 9.1 | yes |
| 13 Serving | 9.0 | 8.7 | 8.9 | no |
| 15 RL | 9.0 (held) | 9.3 | 9.3 | yes |

**Count:** 7 of 14 at 9.0 or above. Phase 2 closed R1, R4, R5, R8, R11, R12, R13, R14, O1, O3, O5 and O7. R6 was delivered on an invalid split.

**New findings:**
- **F1 (07):** the "embargoed temporal" validation is an index split on zone-major rows, so it is effectively a zone holdout.
- **F2 (01):** the McNemar replay (88/92) is spliced into "85 → 87" copy.
- **F3 (10):** the README MDE contradicts the stored key.
- **F4 (all):** the `_meta` restamp makes every `metrics.json` differ from `dvc.lock`.
- **F5 (13):** the slope title hides that ONNX is slower.
- **F6, F7:** hygiene.


## Post-execution regrade (2026-12-09, working tree on `484c4aca`, not yet committed)

Source: `../20261209-post-wave3-rereview/POST-EXEC-REVIEW.md`. The F1 fix in 07 is correct, and the served arm is now `gbm_lgbm_tuned`.

| Project | 12/09 | Post-exec | At 9.0? |
|---|---|---|---|
| 01 | 8.9 | 8.9 | no (R9) |
| 02 | 8.8 | 8.9 | no (OQ-1 refit) |
| 03 | 9.0 | 9.1 | yes |
| 04 | 8.9 | 9.0 | yes (thin, 8.99) |
| 05 | 8.7 | 8.9 | no (F11 fairness figure) |
| 06 | 9.1 | 9.1 | yes |
| 07 | 8.8 | 9.0 | yes (thin, 8.99; F8–F10 open) |
| 08 / 09 / 11 / 12 / 15 | 9.0 / 9.2 / 9.1 / 9.1 / 9.3 | same | yes |
| 10 | 8.9 | 9.0 | yes (thin, 8.96) |
| 13 | 8.9 | 9.0 | yes (thin, 8.99) |

11 of 14 are at or above 9.0. Open: F8 (07 drift monitor pinned to the unserved `gbm_tuned`), F10 (07 validation block CI on 3 blocks), F9 (07 stale roadmap), F11 (05 fairness figure), OQ-1, OQ-2, and the WP4 restamp.

## Follow-up round regrade (2026-12-10)

See `20261209-post-wave3-rereview/POST-EXEC-REVIEW.md`, section "Follow-up round review".
- F8–F11, OQ-1 and OQ-2 are fixed. The 02 store edge is a near-tie: −0.00087 [−0.00615, +0.00361], from an exact refit.
- Grades are unchanged after rounding (11 of 14 at or above 9.0; mean 9.04), but 04, 07 and 13 now clear 9.0 without rounding up.
- One new copy finding, F12: the validation CIs on the 07 docs page are stale. Fixing it lifts 07 to 9.1 and the mean to 9.05.

## Committed-tree regrade at `a2719cdb` (2026-12-11)

Source: `../20261209-post-wave3-rereview/POST-EXEC-REVIEW.md`, last section.
- Graded on `a2719cdb`, which is `main` = `origin/main`, clean, and live (`/health` sha `a2719cdb`).
- Method unchanged.
- The **Record** column is unchanged; recording the grades is the owner's call.

| Project | C | L | R | S | Q | T | V | Unrounded | 12/10 (working tree) | **a2719cdb** | At 9.0? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.1 | 9.0 | 8.7 | 8.9 | 8.9 | 8.8 | 8.900 | 8.9 | **8.9** | no (R9) |
| 02 Demand | 9.1 | 9.1 | 9.0 | 8.9 | 9.1 | 8.8 | 9.0 | 9.000 | 8.9 | **9.0** | yes (exact) |
| 03 Anomaly | 9.2 | 9.2 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | 9.100 | 9.1 | **9.1** | yes |
| 04 NLP | 9.0 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.000 | 9.0 | **9.0** | yes (exact) |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.0125 | 8.9 | **9.0** | yes |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.1 | 9.0 | 8.9 | 9.0625 | 9.1 | **9.1** | yes |
| 07 Mobility | 9.1 | 9.1 | 9.1 | 9.0 | 9.1 | 9.1 | 9.1 | 9.0875 | 9.0 | **9.1** | yes |
| 08 Serving | 9.1 | 9.2 | 8.9 | 8.8 | 9.1 | 8.9 | 9.2 | 9.050 | 9.0 | **9.0** | yes (midpoint, rounded down) |
| 09 Agentic | 9.2 | 9.3 | 9.2 | 8.9 | 9.3 | 9.3 | 9.2 | 9.200 | 9.2 | **9.2** | yes |
| 10 Uplift | 9.0 | 9.1 | 8.9 | 8.8 | 8.9 | 9.0 | 9.0 | 8.9625 | 9.0 | **9.0** | yes (round-up) |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1 | 9.1 | 9.1125 | 9.1 | **9.1** | yes |
| 12 Tabular | 9.1 | 9.2 | 9.1 | 9.1 | 9.2 | 9.0 | 9.1 | 9.1125 | 9.1 | **9.1** | yes |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.9 | 9.1 | 9.0 | 9.0 | 9.025 | 9.0 | **9.0** | yes |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.300 | 9.3 | **9.3** | yes |

**Count: 13 of 14 at or above 9.0, up from 11.** 02 and 05 crossed; 07 moved to 9.1. The mean of the rounded overalls is 9.06.

What changed:
- 02: V 8.8 → 9.0 (five M5 PNGs viewed and embedded) and T 8.7 → 8.8 (`evaluate_m5_full` locked).
- 05: V 8.9 → 9.0 and T 8.6 → 9.0 (full lock, 0 stale stages).
- 07: L 8.9 → 9.1 (F12) and T 9.0 → 9.1 (serving deps, locks).

Still open:
- 01 R9.
- 02 N1–N3: whisker caps, a subplot title, the whole-package DVC deps, and oversized modules.
- DVC lock staleness in 01, 02, 03, 04, 06, 08, 09, 10, 11, 12, 13 and 15.
- VPS maintenance.

Next round: `collaboration/designs/20261211-kimi-paid-and-cleanup/03-implementation-handoff.md`. It has a $13.00 Kimi budget (01 R9, 09 baseline arm, 04 full-test cascade, plus a reserve) and zero-cost cleanup work packages.

## Kimi paid round and cleanup regrade at `42aa702b` (live `003c0612`, 2026-12-11)

Source: `collaboration/designs/20261211-kimi-paid-and-cleanup/POST-EXEC-REVIEW.md`.
- Graded on `42aa702b`, which is `main` = `origin/main`, clean. Live `/health` reports sha `003c0612…`.
- Method unchanged.
- The **Record** column is unchanged; recording the grades is the owner's call.
- **Verdict: approved with nits.** One ops fix is required: the image-retention cron line in `deploy/MAINTENANCE.md` does not parse under `/bin/sh` (F1).
- **Spend:** $2.032805 of the $13.00 ledger cap (04 $0.037022, 09 $0.603036, 01 $1.392747). The $3.00 reserve is untouched.
- **Paid results, each read once, with the gate wording on every surface:**
  - 01 `final_v5`: F1 0.9302 [0.8876, 0.9655] replicates 0.9091 (G1 pass). The cross-family κ is 0.47, so G2 missed and the single-family caveat stays.
  - 09: the graph is not distinguishable from a plain tool-calling agent on 19 tasks (+0.053 [−0.032, +0.158]) at 1.53× the cost.
  - 04: the full-test cascade is not distinguishable at n = 6,600 (+0.0018 [−0.0003, +0.0042]).
- **Independent checks:**
  - I reproduced the 04 and 09 intervals exactly from the committed rows.
  - The 01 seal holds: C6 precedes C7, the sha256 matches in three places, and the run manifest records C6.
  - Root `dvc status` shows only the 10 documented known-stale stages (it was 64 before the round). No git-tracked out is cached.
  - All gates are green.
  - pytest: 01 192, 02 218, 04 97, 09 112.

| Project | C | L | R | S | Q | T | V | Unrounded | a2719cdb | **42aa702b** | At 9.0? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 8.9 | 8.9875 | 8.9 | **9.0** | yes (round-up) |
| 02 Demand | 9.1 | 9.1 | 9.0 | 8.9 | 9.1 | 8.9 | 9.1 | 9.0375 | 9.0 | **9.0** | yes |
| 03 Anomaly | 9.2 | 9.2 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | 9.100 | 9.1 | **9.1** | yes |
| 04 NLP | 9.0 | 9.1 | 9.1 | 9.0 | 9.0 | 9.1 | 9.0 | 9.0375 | 9.0 | **9.0** | yes |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.0125 | 9.0 | **9.0** | yes |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.1 | 9.1 | 8.9 | 9.075 | 9.1 | **9.1** | yes |
| 07 Mobility | 9.1 | 9.1 | 9.1 | 9.0 | 9.1 | 9.1 | 9.1 | 9.0875 | 9.1 | **9.1** | yes |
| 08 Serving | 9.1 | 9.2 | 8.9 | 8.8 | 9.1 | 9.0 | 9.2 | 9.0625 | 9.0 | **9.1** | yes |
| 09 Agentic | 9.2 | 9.3 | 9.3 | 9.1 | 9.3 | 9.2 | 9.2 | 9.225 | 9.2 | **9.2** | yes |
| 10 Uplift | 9.0 | 9.1 | 8.9 | 8.8 | 8.9 | 9.1 | 9.0 | 8.975 | 9.0 | **9.0** | yes (round-up) |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.2 | 9.1 | 9.125 | 9.1 | **9.1** | yes (midpoint, rounded down) |
| 12 Tabular | 9.1 | 9.2 | 9.1 | 9.1 | 9.2 | 9.0 | 9.1 | 9.1125 | 9.1 | **9.1** | yes |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.9 | 9.1 | 9.1 | 9.0 | 9.0375 | 9.0 | **9.0** | yes |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.300 | 9.3 | **9.3** | yes |

**Count: 14 of 14 at or above 9.0, up from 13.** 01 crossed and 08 rose to 9.1. The mean of the rounded overalls is 9.06 → **9.08** (unrounded 9.084).

What changed:
- 01: S 8.7 → 9.0 (fresh sealed read that replicates; the judge-family cap remains). R 9.0 → 9.1. T 8.9 → 9.0 (locks). V 8.8 → 8.9.
- 02: V 9.0 → 9.1 (N1 and N2 fixed). T 8.8 → 8.9 (split, N3, figures stage; held below 9.0 by the `evaluate`/`serving` drift).
- 04: R and S +0.1 (powered paired null), T +0.1 (0 stale).
- 09: S 8.9 → 9.1 (baseline arm), R +0.1, T −0.1 (`evaluate` cannot reproduce `metrics.json`).
- 06, 08, 10, 11, 13: T +0.1 each (0 stale stages).

Still open:
- **F1 (required, ops):** quote the `<none>` case pattern in the retention cron, then verify `crontab -l` on the host before 2026-12-14 04:32.
- **N1:** 01 builder deviations to disclose; OQ-P1-1 to close; a G3 set-construction caveat.
- **N2:** 04's 6,600 rows include the 1,000-row fresh holdout. On the 5,600 untouched rows the result is still a null: +0.0020 [−0.0006, +0.0047].
- **N4:** `evaluate`/`calibrate` stages in 03, 09, 12 and 15 cannot reproduce their committed artifacts (15 `calibrate` would overwrite sealed splits).
- **N5:** there is no off-host disk alert.
- **OQ-DVC-3:** the telco-churn registry checksum.
- Thin margins: 01 (8.9875) and 10 (8.975) are round-ups.

## Storytelling redesign regrade at `14cab20f` (live `f384f1a`, 2026-12-12)

Source: `collaboration/designs/20261211-storytelling-redesign/POST-STORYTELLING-REGRADE.md`.
- Graded on `14cab20f`, `main` = `origin/main`, clean. Live `/health` reports sha `f384f1a0…` (`ready: true`).
- Method and rounding rule unchanged (7 sub-scores → 4 axes, midpoints round down).
- **Verdict: approved, zero blocking findings.**
- **F1 (retention cron `<none>` quote fix):** closed in `deploy/MAINTENANCE.md` (`37215c6a`) and verified on Hetzner `amm` `crontab -l`.
- **Gates:** all 6 repo gates green (`lint_story_language.py`: 0 errors, 7 advisory warnings across all 14 stories, down from 191; `check_headline_numbers.py`: 25/25; `check_short_copy.py`: 42/42; `check_diagram_fences.py`: 48 fences, 0 unresolved; `check_docs.py`; `check_demo_contract.py`), plus `stamp_metrics_meta --check`, `ruff`, `mypy`, `13-model-serving` tests (45/45), and `apps/showcase-web` (56/56 test files / 771/771 tests, `eslint`, Vite build).

| Project | C | L | R | S | Q | T | V | Unrounded | 42aa702b | **14cab20f** | Δ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01 RAG | 9.1 | 9.3 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0500 | 9.0 | **9.0** | 0 |
| 02 Demand | 9.2 | 9.3 | 9.0 | 8.9 | 9.1 | 8.9 | 9.1 | 9.0750 | 9.0 | **9.1** | +0.1 |
| 03 Anomaly | 9.3 | 9.3 | 9.2 | 8.9 | 9.2 | 9.1 | 9.1 | 9.1500 | 9.1 | **9.1** | 0 |
| 04 NLP | 9.1 | 9.2 | 9.1 | 9.0 | 9.0 | 9.1 | 9.1 | 9.0875 | 9.0 | **9.1** | +0.1 |
| 05 Churn | 9.2 | 9.3 | 9.1 | 8.9 | 9.0 | 9.0 | 9.1 | 9.0875 | 9.0 | **9.1** | +0.1 |
| 06 Routing | 9.3 | 9.4 | 9.1 | 9.0 | 9.1 | 9.1 | 9.0 | 9.1250 | 9.1 | **9.1** | 0 |
| 07 Mobility | 9.2 | 9.3 | 9.2 | 9.0 | 9.1 | 9.1 | 9.2 | 9.1625 | 9.1 | **9.2** | +0.1 |
| 08 Serving | 9.2 | 9.3 | 8.9 | 8.8 | 9.1 | 9.0 | 9.2 | 9.0875 | 9.1 | **9.1** | 0 |
| 09 Agentic | 9.3 | 9.4 | 9.3 | 9.1 | 9.3 | 9.2 | 9.2 | 9.2500 | 9.2 | **9.2** | 0 |
| 10 Uplift | 9.2 | 9.3 | 9.0 | 8.8 | 8.9 | 9.1 | 9.1 | 9.0625 | 9.0 | **9.1** | +0.1 |
| 11 Data eng | 9.2 | 9.3 | 9.2 | 9.0 | 9.2 | 9.2 | 9.2 | 9.1875 | 9.1 | **9.2** | +0.1 |
| 12 Tabular | 9.2 | 9.3 | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.1625 | 9.1 | **9.2** | +0.1 |
| 13 Serving | 9.2 | 9.2 | 9.2 | 8.9 | 9.1 | 9.1 | 9.2 | 9.1375 | 9.0 | **9.1** | +0.1 |
| 15 RL | 9.5 | 9.6 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.3250 | 9.3 | **9.3** | 0 |

**Count: 14 of 14 at or above 9.0, with zero thin round-ups remaining.** `01` rose `8.9875 → 9.0500` (rounds down to `9.0` on the midpoint rule) and `10` rose `8.975 → 9.0625` (`9.1`). Mean of rounded overalls: `9.08 →` **`9.14`** (unrounded `9.084 → 9.139`). Eight projects rose `+0.1` (`02, 04, 05, 07, 10, 11, 12, 13`), six held, none dropped.

What moved:
- **C & L:** prose rewrite across all 14 case studies (code spans down from 103–323 to 3–17; zero bold openers, `#sec-` transitions, or plural/third-person voice).
- **V:** refreshed background diagram specs (`03, 05, 06, 07, 08, 10, 11, 12, 13`) and dropped stale auto-generated fences (`71 → 48`).
- **R:** factual corrections in `05` (served fairness slices in Limits), `07` (aligned headline & drift), `10` (committed X-learner row & population-scale sweep), and `13` (`0.05 → 0.0001` tolerance).
- **S, Q, T:** unchanged (no experiments, models, or pipelines changed in this round).
