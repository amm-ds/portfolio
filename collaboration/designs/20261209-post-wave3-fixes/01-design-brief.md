# Design brief: post-Wave-3 fixes (12/09 re-review)

Date: 2026-12-09
Designer: Claude Code
Status: approved (owner, 2026-12-09): D1 = Option A; D2, D3 and D5 yes; D4 owner action
Source review: `collaboration/reviews/20261209-post-wave3-rereview/` (`GRADES.md`, `OWNER-QUESTIONS.md`, `GATES.md`)
Graded tree: `484c4aca` (main = origin/main, 0/0, clean)

## Problem

The 12/09 re-review found one real code defect (F1, project 07) and six smaller defects (F2–F7). It also found open plan items that keep six projects below 9.0. 7 of 14 projects are at or above 9.0. The aim of this round is to fix every defect found, and to set out the cheapest credible route to 9.0 for each project below it.

## What deeper investigation added (beyond 12/09 GRADES.md)

All of these were reproduced read-only on the local `data/features/train.parquet` at `484c4aca`.

1. **F1 is worse than "validation is the last zones".** On real data:
   - `train.parquet` has 1,698,120 rows and 265 zones, sorted by `(zone_id, ts)`.
   - `train.tail(500_000)` (the HPO cap, logged as "most-recent slice") keeps **zones 187–265 only (79 of 265)**, over the full time range 2024-01-08 → 2024-09-30. HPO for all three GBM arms and the NN was therefore tuned on 30% of the zones, picked by zone id.
   - The HPO validation block has 16 zones over 2024-01-08 → 2024-09-30. **99,995 of 99,995 validation rows have a timestamp at or before the last fit timestamp.** One zone is split across fit and validation.
   - NN early stopping (`model.py:257`, uncapped train) validates on the last **53 zones** over the same nine months.
   - The existing test `tests/test_model.py:68` (`test_temporal_val_split_has_embargo`) checks only index order on `n=1000` integers. It passes and gives false confidence.
   - `_bounded_train` / `fit_arm_pair` `tail(max_train_rows=2_000_000)` has the same latent bug. It does not fire today, because 1.70M < 2M, so the final refits use all zones.
2. **F1 does reach the test headline, through the hyperparameters.** The 12/09 note "the Q4 test headline isn't affected" holds for the split itself: the test set is a clean date cutoff. But the served model's hyperparameters, its early-stopping point and the serving choice all come from the defective split. After a fix, the tuned models will be refit with different parameters, and **4.68 MAE, −8.4% and −15.0% may move**. The copy must be regenerated from the new `metrics.json`, not kept.
3. **Additional F1 copy defects.**
   - `story.yaml:30`: "a time gap separates model tuning from the test months". There is no gap. Train ends 2024-09-30 23:00, and test starts 2024-10-01 00:00. The 24-step "embargo" was meant to sit between fit and validation, and in practice it is 24 rows of one zone.
   - Docs `:180`: "carry no validation bootstrap CI". This is stale, because R6 committed `validation_paired_intervals.json`. That file is itself invalid under F1.
   - The generated diagram `apps/showcase-web/src/diagrams/auto/07-open-data-mobility-1.ts:19` reads "embargoed validation · all tuning here". It is generated from `story.yaml` by `scripts/mermaid-to-flow.mjs`.
4. **F2 root cause is still unknown.** The replay re-ran S3 and got 88/92 and 0.8913. The promotion run has 87/92 and 0.8804. The likely cause is a non-deterministic rerank or index rebuild between runs, but the copy must not guess. The fix is wording, plus one sentence that states the difference.
5. **F6.** The 4,201 added lines are exactly `analysis.cost_delta_ci.deltas` (2,000) and `analysis.cost_delta_ci_logreg.deltas` (2,000).
6. **F7.** The four scripts are `projects/01-rag-agent/scripts/retrieval_mcnemar.py`, `projects/04-nlp-classification/src/nlp_classification/sota_reference.py`, `projects/06-routing-optimization/src/routing_optimization/multiseed.py` and `projects/07-open-data-mobility/scripts/val_paired_intervals.py`. None appears in any `dvc.yaml`, and none is imported by any test.

## F1 design (the only non-trivial change)

**Recommended: Option A. Split on time, then re-run.**

- Add one helper in `projects/07-open-data-mobility/src/mobility/model.py`:
  - `_time_ordered(frame) -> frame` sorts by `["ts", "zone_id"]`.
  - `_temporal_val_split_ts(ts, *, val_frac=0.2, gap_hours=24) -> (fit_idx, val_idx)` splits on **timestamps**:
    - `val_from` is the first timestamp at or after the `1 - val_frac` quantile of unique timestamps;
    - fit is `ts < val_from - gap_hours`;
    - val is `ts >= val_from`.

  The split is then correct whatever the row order. The "most-recent slice" cap becomes `_time_ordered(train).tail(max_rows)`, which is now truly the most recent hours across all zones. About 500k / 265 ≈ 79 days.
- Route every call site through it: `tune._hpo_window`, `tune` NN path (`:127-128`), `arms._hpo_window`, `arms.fit_arm_pair` (`:156-157`), `model._bounded_train`, `model._nn_data`, and `model.py:257`. Delete `_temporal_val_split` (index-based), or reduce it to a thin wrapper so that no index split on zone-sorted data remains.
- `_val_window_bounds` / `arms` bounds: report the real `fit_until = max(ts[fit])` and `val_from = min(ts[val])`, not `ts[val_idx[0] - 25]`.
- `portfolio_core.timecv.TimeSeriesCV` is not changed. Add one docstring line saying it assumes time-ordered rows. Other projects use it, and changing it is out of scope.
- **Selection rule is unchanged and pre-registered:** the lowest `best_val_mae`, with ties keeping the incumbent (`serving.select_serving_arm`). Whatever arm wins is served, and the copy reports the outcome even if the arm changes or the headline gets worse.

Alternatives considered:

| Option | Cost | Risk | Grade effect on 07 |
|---|---|---|---|
| A. Time split + re-run tune → arms → nn → evaluate → downstream (recommended) | Local CPU. HPO with 30+15 Optuna trials per arm. Hours, not days. | The headline and serving arm may change. Every 07 copy site must be regenerated. | Back to about 9.0–9.1: L and R recover, and validation intervals become meaningful |
| B. Copy-only retraction ("cross-zone holdout on zones 187–265, contemporaneous") | Small | Leaves HPO tuned on 30% of zones and a leaky selection. Honest but weak. | About 8.8–8.9 |
| C. Index split after sorting by ts, with gap = 24 × 265 rows | Same as A | Fragile: it depends on a dense zone × hour grid, and silently breaks if zones are missing. | Same as A, worse T |

## Decisions needed (owner)

These map to `OWNER-QUESTIONS.md` Q4–Q9. The handoff marks every step that depends on one of them.

- **D1 = Q5.** Approve F1 Option A, including the re-run and the possible headline or serving change. If not approved, Option B instead.
- **D2 = Q6, Q7, Q8.** Copy and figure fixes F2, F3, F5. Recommended yes. No runs needed, apart from the 13 figure re-render.
- **D3 = Q9.** Hygiene F6 and F7. Recommended yes. F6 needs a 05 `evaluate` re-run, which is cheap. F7 means tests plus provenance fields, and needs no new DVC stages except for 07's interval script, which re-runs under D1 anyway.
- **D4 = Q4.** F4, the lock vs `_meta` restamp. Recommended (b): run `dvc commit -f` on the restamped stages inside the owner's restamp step, so the lock matches the committed bytes. Kimi does not do this; it touches git-adjacent state the owner controls.
- **D5. Grade-lift runs, each a separate yes.**
  - 13 R10: thread-matched rerun with repeats.
  - 05: rebuild the PNG figures.
  - 04: two figure fixes.
  - 10: V and T items.
  - 03 R7: VUS-PR and a univariate baseline.
  - 02 R3: a paired interval on the 0.0009 blend edge.

  Ordered by grade gain per hour in the handoff.

## Success criteria

- No public claim says "embargoed" or "temporal" about a split that is not. A test fails if any 07 validation row's timestamp is not later than the last fit timestamp + 24 h on a multi-zone fixture.
- F2, F3 and F5 copy matches the committed JSON, and the headline checks pass.
- Every new Phase 2 script has at least one test, and the HF checkpoint is pinned with the resolved commit recorded.
- All repo gates are green, and project suite counts go up wherever scripts gained tests.
- Projected grades after D1–D3 are in the handoff, and Claude re-grades after execution.
