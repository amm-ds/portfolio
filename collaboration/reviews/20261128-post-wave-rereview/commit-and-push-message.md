# Message for Kimi (orchestrator): commit and push the post-wave work

Date: 2026-11-29
From: owner (relayed via Claude Code)
To: Kimi Code (orchestrator)

Paste this into Kimi's session.

---

Owner asks you to commit and push the post-wave re-review work on branch `wave8-articles-truthfulness-2026-11-25`. Gates already passed in the fresh run recorded in `collaboration/reviews/20261127-grade-review-all/phase-corrections-gates.md`. Use that file and `collaboration/reviews/20261128-post-wave-rereview/00-consolidated-result.md` as the basis for the commit messages.

1. **Check the tree first.** Run `git status`. Stage only files from this wave (the remaining-fixes handoff, the corrections, groups A–H, the post-wave gap plan, and the owner-approval and review documents). Report any changed file you cannot attribute to the wave, and leave it unstaged.

2. **Do not stage:** `dvc.lock` files (they must stay byte-identical to HEAD), `sealed_access.json`, `test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, `_meta` blocks, gitignored or raw data, or anything under `reports/` that is gitignored.

3. **Payload commit.** Commit the code, copy, figure, and metric changes, with no `_meta` edits. Use a conventional-commit subject such as `feat(post-wave): fix copy, figures, and tests from re-review`, with a body that lists the groups A–H and cites the consolidated result file.

4. **Restamp, then separate commit.** Run `uv run python scripts/stamp_metrics_meta.py` for the changed artifacts (02, 03, 07, 12, 13, 15). Run `--check` and confirm exit 0. Commit the `_meta` restamp separately, with the subject `chore(metrics): restamp _meta provenance after post-wave payload`.

5. **DVC.** `dvc commit` is owner-only and is not part of this push. Do not run `dvc repro`. Record in the commit body that the project 07 `aligned_naive` stage, project 12 and 13 locks, and project 15 gap-by-slice lock are unresolved.

6. **Push.** Push the branch to `origin`. Do not force-push, and do not merge or open a PR unless the owner asks.

7. **Commit trailers.** Do not add a model co-author line (no `Co-Authored-By: Claude ...` or similar). The owner's memory says to omit these.

8. **Report back:** the commit hashes, the list of files that were not staged and why, the `--check` exit code after the restamp, and the output of `git status` after the push.

Open items that remain after the push, for the owner: the `dvc dag` blocker in project 04 (exit 255), the live `/health` sha mismatch against HEAD, and the grade-rule and Part B decisions.
