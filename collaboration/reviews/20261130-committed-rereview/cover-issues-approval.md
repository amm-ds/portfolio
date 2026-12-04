# Owner approval: cover-issues plan

Date: 2026-12-01
Approved by: owner (in chat, via Claude Code)
Approved document: `collaboration/reviews/20261130-committed-rereview/cover-issues-plan.md`
Governing scope: `collaboration/reviews/20261130-committed-rereview/cover-issues-message.md`
Continuation handoff: `collaboration/reviews/20261130-committed-rereview/gemini-continuation-report.md`

## Approval scope

- Implementation may proceed under groups A–H as assigned in the plan. Each group edits only the files it owns.
- Items needing a new run, a new benchmark, or a metric change go to `OPEN_QUESTIONS.md` beside the plan and are skipped in the edits.
- Owner-decision exclusions stay unacted: 02 selection rule, 03 NAB lock, 07 `aligned_naive` lock and DVC cycle, 15 `gap_by_slice` lock, 13 `dvc.lock` stale entries, the `dvc dag` exit 255 in project 04.

## Unchanged rules

- No commits or pushes. The owner commits and pushes. No co-author trailers.
- No `dvc repro`, `seal_read`, hosted or paid calls, or benchmarks.
- No `dvc.lock` edits and no `_meta` restamps.
- No changes to committed metric, sealed, or RL values. `sealed_access.json` and `test_episodes.json` stay byte-identical to HEAD.
- `projects/08-inference-serving/data/bench_run_repeat.json` stays untouched.
- No edits to the grades report.

## Not yet approved

- Any commit, push, or restamp. These need separate owner requests.
