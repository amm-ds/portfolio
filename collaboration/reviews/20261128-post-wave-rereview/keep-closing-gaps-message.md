# Message for Kimi (orchestrator): keep closing the gap to 9.0

Date: 2026-11-29
From: owner (relayed via Claude Code)
To: Kimi Code (orchestrator)

Paste this into Kimi's session.

---

Keep closing the gap to 9.0. Only 09 and 15 are at 9.0 after the post-wave re-review (`collaboration/reviews/20261128-post-wave-rereview/SUMMARY.md`). Work the remaining gaps for the other 12 projects.

Sources, in order of authority:
1. The "Gaps to 9.0 (ranked)" section in each `collaboration/reviews/20261128-post-wave-rereview/NN-*.md` report.
2. `collaboration/reviews/20261127-grade-review-all/gaps-to-9.md`, for the per-project gap table.
3. `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`, for blockers.

Rules (unchanged from the approved gap plan, `kimi-gap-plan.md`):
- No commits or pushes until the owner asks. The commit-and-push request is a separate message.
- No `dvc repro`, `seal_read`, hosted or paid calls, benchmarks, `dvc.lock` edits, or `_meta` restamps.
- Do not change committed metric, sealed, or RL values. `sealed_access.json` and `test_episodes.json` stay byte-identical.
- Leave `projects/08-inference-serving/data/bench_run_repeat.json` alone.
- Part B items stay with the owner. These are new runs and DVC or provenance lock decisions: 04 τ refit, 06 PyVRP or HGS arm, 07 Chronos-2 arm, 08 quiet-window re-measure, 09 single-prompt baseline, 10 S-learner arm, 12 TabPFN-TS run, and 13 thread-matched rerun. Do not start any of them.
- If a gap needs a new run, a lock change, or a metric change, write it to `OPEN_QUESTIONS.md` and skip it.

Procedure:
1. For each project below 9.0, list the remaining gaps from its post-wave report. Skip any already closed in the post-wave gap work, and say which ones you skipped and why.
2. Group the work by file ownership, with no two groups editing the same file, as in the approved plan.
3. Write the plan to `collaboration/reviews/20261128-post-wave-rereview/keep-closing-gaps-plan.md`. Wait for owner approval before editing.
4. After approval, do the copy and small code fixes. Run the gates for every touched project and the central gates.
5. Report back per item: done, skipped, or blocked, with the gate exit codes. Do not edit the grades report; I will re-review the projects afterwards.

Report the gate exit codes and the list of files changed.
