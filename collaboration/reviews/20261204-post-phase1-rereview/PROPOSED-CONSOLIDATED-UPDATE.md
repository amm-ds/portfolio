# PROPOSAL: section to append to CONSOLIDATED.md (not applied)

**Status: proposal only.** This text has **not** been pasted into `collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md`. The owner decides whether to apply it, and when. It changes no recorded grade. The **Record** column repeats the values already in CONSOLIDATED.md.

Paste below the existing "Committed-tree re-review scores (2026-11-30)" section. The text between the markers is the exact content to paste.

---8<--- begin paste ---8<---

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

---8<--- end paste ---8<---

## Optional one-line edit to the "Current status" paragraph (also a proposal)

Current text, CONSOLIDATED.md line 61:

> The **Scores** table below is the original 2026-11-27 review and is kept for the record. The current scores are in the last section, **Committed-tree re-review scores (2026-11-30)**: fourteen Opus re-reviews on HEAD `2c23aa20`. Two projects are at 9.0 or above (09 at 9.1, 15 at 9.1). Recorded grades are unchanged and remain the owner's decision. Open fixes: 02's clean-checkout test failure and stale served report; 05's stale committed `metrics.json`; 10's mixed-scale dollar figures; 13's stale DESIGN.md.

Proposed replacement for that line:

> The **Scores** table below is the original 2026-11-27 review and is kept for the record. The current scores are in the last section, **Post-Phase-1 re-review scores (2026-12-04)**: graded on the committed tree at `f741ea63`. Eight projects are at 9.0 or above (03, 06, 07, 08, 09, 11, 12, 15). Recorded grades are unchanged and remain the owner's decision. Open fixes: 05's stale committed `metrics.json` (R1); 10's population-scale grid and figure uncertainty (R8); 13's statistics and reproduction gate (R10, R11); 02's blend-edge interval (R3).

## What this proposal does not do

- It does not change the **Record** column. Whether to lower 05, 10 and 13 from 9.0, or to raise 07, is OWNER-QUESTIONS Q2.
- It does not lift the hold on project 15.
