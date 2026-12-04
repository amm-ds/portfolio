# Continuation report for Gemini: committed-tree re-review issues

Date: 2026-12-01
From: Claude Code (designer and reviewer)
To: Gemini (implementation and verification, replacing Kimi Code as orchestrator)
Status: handoff. Nothing has been implemented yet. The plan is awaiting owner approval.

Paste this into Gemini's session, along with the approval line once the owner gives it.

---

## 1. Why this report exists

The agent architecture is now Claude and Gemini only. Kimi Code is no longer available, so the work it was assigned has no owner. Gemini takes over the implementation lane. Claude keeps the design and review lane, as CLAUDE.md requires.

Kimi's last recorded state (from the owner's pasted log) claimed groups A, B and C were running. The disk does not support that claim. There is no `cover-issues-approval`, and none of `A-result.md`, `B-result.md`, `C-result.md`, or `cover-issues-result.md` exists in `collaboration/reviews/20261130-committed-rereview/`. Gemini must treat every item as not started, and re-check each one against the current tree before editing.

## 2. Source documents (read in this order)

1. `collaboration/reviews/20261130-committed-rereview/cover-issues-message.md`: the 18-item working set and the rules. This is the authority for scope.
2. `collaboration/reviews/20261130-committed-rereview/cover-issues-plan.md`: the grouping by file ownership (groups A–H) and the owner-decision exclusions. Pending owner approval.
3. `collaboration/reviews/20261130-committed-rereview/NN-*.md`: the 14 per-project re-review reports, which carry the detail for each item.
4. `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`: known blockers, including the `dvc dag` exit 255.
5. `AGENTS.md`, `docs/engineering/repo-conventions.md`, and `docs/engineering/code-quality-guidelines.md`: repo gates and the review bar.

## 3. Hard constraints (from the owner)

- No commits and no pushes. The owner commits and pushes. No co-author trailers on any commit.
- No `dvc repro`, no `seal_read`, no hosted or paid calls, no benchmarks.
- No `dvc.lock` edits and no `_meta` restamps. Those are owner decisions.
- Do not change committed metric, sealed, or RL values. `sealed_access.json` and `test_episodes.json` must stay byte-identical to HEAD.
- Leave `projects/08-inference-serving/data/bench_run_repeat.json` alone.
- Do not edit the grades report (`collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md`). The owner re-reviews afterwards.
- Anything that needs a new run, a new benchmark, or a metric change goes to `OPEN_QUESTIONS.md` beside the plan, and is skipped in the edits.

## 4. Owner-decision exclusions (list in the plan, do not act)

- 02: selection-rule disagreement (`metrics.json:50` vs `:113` and `demo_payload.json:226`).
- 03: NAB stage lock.
- 07: `aligned_naive` lock and the `evaluate` → `aligned_naive` DVC cycle (`dvc.yaml:109-129`).
- 15: `gap_by_slice` lock.
- 13: stale `dvc.lock` entries.
- The `dvc dag` exit 255 from project 04's output overlap.
- Live `/health` sha mismatch against HEAD (for the owner).

## 5. Work groups and file ownership

No two groups may edit the same file. Central-only generators (`gen_story_short`, `gen_static_registry`, diagram generators) run only at close-out.

| Group | Projects | Owns (shared files) | Items |
|---|---|---|---|
| A | 02 + 12 | root `README.md` | 1, 4, 5, 14 |
| B | 13 + 15 | — | 8, 15 |
| C | 03 + 04 | — | 3, 17, 18 |
| D | 01 + 10 | — | 7, 16 |
| E | 06 + 11 | `docs/index.md`, `docs/projects/index.md`, `cardCopy.ts`, `engineBenchmark.ts` | 9, 13 |
| F | 07 | — | 10 |
| G | 08 + 05 | `docs/llms.txt` | 2, 6, 11 |
| H | 09 | — | 12 |

Item numbers refer to `cover-issues-message.md`. Blocking items (fix first): 1 (02, parquet listing or test dependency), 2 (05, `metrics.json` analysis block), 3 (04, `test_evaluate.py:185` reading a gitignored file).

Group H (09) has no item in the message's working set beyond item 12. Its scope is the provenance READMEs and the `DESIGN.md:191` versus project doc conflict.

## 6. Procedure for Gemini

1. **Wait for approval.** Do not edit anything until the owner gives an explicit go. Write `cover-issues-plan.md` updates only if they are needed to fix a gap in the plan.
2. **Re-check each item against the current tree.** Many items may already be closed by earlier waves. Fix only what is still open. Record each item as done, skipped (with reason), or blocked.
3. **Edit within your group's file ownership only.** If you need a file owned by another group, stop and note it in the result file.
4. **Write one result file per group** in this folder: `A-result.md`, `B-result.md`, and so on. Each lists old → new text, the evidence, and the gate exit codes for the projects it touched.
5. **Central close-out** (after all groups): regenerate `storyShort.ts`, `staticRegistry.ts`, and the diagram outputs through their scripts. Run the full gate list below.
6. **Write `cover-issues-result.md`** in this folder. It merges the per-group results, lists every changed file, states that no metric keys changed, and lists the artifacts that fail `stamp_metrics_meta --check`. That failure is expected, because the owner restamps after committing.

## 7. Gates to run and record

Central (every run):

- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run mypy libs projects apps`
- `uv run python scripts/lint_story_language.py`
- `uv run python scripts/check_headline_numbers.py`
- `uv run python scripts/check_docs.py`
- `uv run python scripts/check_short_copy.py --check`
- `uv run python scripts/gen_static_registry.py --check`
- `uv run python scripts/gen_story_short.py --check`
- `uv run python scripts/stamp_metrics_meta.py --check` (expected to exit 1 on the changed artifacts; the owner restamps)
- `uv run mkdocs build --strict`
- `git diff --check`
- `apps/showcase-web`: `npm test`, `npm run lint`, `npm run build`

Per touched project: run the project's pytest with `-o addopts=""` from the project directory.

Known flake: `App.test.tsx` routing and `ChurnSandbox.test.tsx` pointer events can fail under concurrent load. Both pass in isolation, and the full suite passed 771/771 on a quiet run. Re-run once and report both results. Do not hide a failure.

Record the exit codes in `collaboration/reviews/20261127-grade-review-all/phase-corrections-gates.md` under a new "committed-rereview" heading. Do not edit the grades report.

## 8. Review checkpoints for Claude

Claude will review each group's result file and diff against the item it claims to close, using `collaboration/templates/04-review-response.md`. Claude will not edit implementation files. Review will check:

- The fix matches the item's wording in `cover-issues-message.md`, not a broader rewrite.
- No committed metric, sealed, or RL value changed.
- `sealed_access.json`, `test_episodes.json`, and all `dvc.lock` files are byte-identical to HEAD.
- No `_meta` block was edited.

## 9. Open items for the owner after close-out

- Approve the cover-issues plan, or send changes.
- Owner decisions listed in section 4.
- Grade rule wording and the recorded 05, 06, and 13 scores at 9.0 (02 is recorded at 8.9).
- Commit and push, once the owner asks. Restamp `_meta` in a separate commit.
