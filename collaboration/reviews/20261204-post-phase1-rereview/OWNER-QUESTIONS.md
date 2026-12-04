# Owner questions: post-Phase-1 re-review (2026-12-04)

One question per decision. None of these is acted on. The Phase 2 numbers (R*, O*) refer to `collaboration/reviews/20261202-execution-plan/plan.md` §5.

## Grading record

**Q1. Rounding convention.** Should the overall be computed from unrounded axis means, or from axes rounded first (midpoints down)?
- This review uses unrounded axis means, as most 12/01 reports did.
- Only project 04 changes: 8.9 unrounded, or 8.8 if axes are rounded first.

**Q2. Applying the scores.** Should `PROPOSED-CONSOLIDATED-UPDATE.md` be appended to CONSOLIDATED.md? And should the Record column move to the 12/04 committed-tree scores?
- 05, 10 and 13 would go down from 9.0.
- 07 would go up from 8.2 to 9.0.
- 01, 02, 04, 11 and 12 would also change.

**Q3. Project 15 hold.** Should the 9.0 hold on project 15 be lifted now? It has scored above 9.0 on four consecutive reviews: 9.1, 9.1, 9.2, and 9.3 today.

**Q4. Thin 9.0s.** Should 03, 06, 07 and 08 count as 9.0 for the orchestrator rule? Each clears 9.0 by 0.05 or less: 9.04, 9.04, 9.01 and 9.01.

## Copy fixes outside approved scope (each needs a yes; none needs a run)

**Q5. Project 01 "lifts".** Should `projects/01-rag-agent/story.yaml:210` ("the hybrid lifts recall@5") and `:291` (the retrieval_ladder caption, "S3 lifts") be reworded to the "85→87 of 92; Wilson intervals overlap" form? Phase 1 D1-2 fixed this phrase in the docs and in `figures.py`, but not in these two story lines.

**Q6. Project 05 placement sentence.** Should `docs/projects/05-ml-pipeline-churn.md:53` and `projects/05-ml-pipeline-churn/story.yaml:234` be reworded? Today they read "has ROC-AUC 0.829–0.839 …, or just below published …". The "or" is left over from removing "at". A fix would be "…0.829–0.839 …, just below published …".

**Q7. Project 13 PNG subtitles.** Should `backend_comparison_slope.png` and `batch_throughput_curve.png` be re-rendered with wrapped subtitles? Both clip at the right edge.

**Q8. Project 13 batch subtitle claim.** Should "per-request latency stays comparatively flat" in the batch figure subtitle be reworded? Native p50 roughly triples from batch 32 to batch 128 in the same figure.

## Phase 2 items that block 9.0 (each needs its own yes; unchanged from plan §5)

**Q9. 05.** Approve R1? R1 is the `evaluate` rerun plus lock and restamp. It is the single largest blocker for 05, holding R at 8.0.

**Q10. 13.** Approve R11? R11 tightens the reproduction tolerance, asserts the frame sha, and re-measures the footprint in bytes. It needs a Docker build and a train-stage run.

**Q11. 10.** Approve R8? R8 adds decile and cost-sweep uncertainty, persists the MDE, fixes the X-learner propensity, and measures revenue per conversion per frame. It changes `metrics.json`.

**Q12. 02.** Approve R3? R3 is the `lgbm_pool_store@1940` refit, about 4–5 CPU-hours. It gives the blend-over-store edge an interval.

**Q13. 01.** Approve R12? R12 is a retrieval-only rerun with per-question hits, which allows a McNemar test. R9 (a new sealed set and a cross-family judge) is the only route past the S ceiling. Approve either, both, or neither?

**Q14. 04.** Approve R13? R13 is a local DistilBERT pass over the 7,600-row test set. It would replace the self-reported reference.

## Owner-yes edits without runs (plan §5)

**Q15. 02 demo provenance.** Should the demo-payload `curve_provenance` string be corrected without regenerating the payload? It is shown in the Forecast workbench. Phase 1 A1-4 was reverted because regeneration also changed `groups.ensemble.rule`, the excluded selection rule. The only other route is to wait for the selection-rule decision.

**Q16. 10 revenue per conversion.** The 12/01 review cited a measured 116.36. No committed `projects/10-uplift-experimentation/reports/*.json` contains it; `D-result.md` D2-5 is blocked. Should a committed source be produced (part of R8), or should the 116.36 claim be dropped from the review record?

**Q17. O1–O8.** Approve any of O1 to O8, by number? O3 (03 outs), O5 (08 gate wording) and O7 (01 lock) each hold up a thin or sub-9.0 project.

## Process

**Q18. Commit timing.** The Phase 1 commit `f741ea63` landed while this review was running. I checked that its tracked diff equals the working tree I reviewed (hash match), so no re-review is needed. Should future re-reviews wait for an explicit "committed" signal before they start?
