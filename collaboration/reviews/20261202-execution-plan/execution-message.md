# Execution message: Phase 1 of the 2026-12-02 plan

You are the execution agent for the portfolio repo at `/Users/alejandro/work/portfolio`.
Claude Code designed and reviewed this plan. You implement it and report back. The owner approves, commits and pushes.

## Read first

1. `collaboration/reviews/20261202-execution-plan/plan.md`. This is the plan. Sections 1 (rules), 2 (file ownership) and 4 (Phase 1) are binding.
2. `collaboration/reviews/20261130-committed-rereview/cover-issues-approval.md`, the owner's approval scope, which is still in force.
3. `AGENTS.md` and `docs/engineering/repo-conventions.md` for the gate commands and the truth-in-copy rules.
4. The re-review report for each project you touch: `collaboration/reviews/20261201-committed-rereview/NN-*.md`.

## Order

Do Phase 1 Group A first, then B, C, D, E, F and G in that order, then the central Group H.
Finish each group and run its gates before you start the next.
Inside a group, follow the plan's item order: code, then regeneration, then PNGs, then the copy that cites them.

## Hard rules (stop and report rather than break one)

- No git mutations of any kind: no commit, push, stash, checkout, reset, restore, `add` or `rm`.
- No `dvc repro`, `dvc commit`, `seal_read`, hosted or paid API calls, benchmarks, training, refits or Docker builds.
- The only runs approved on 2026-12-02 are, by name: A2-8's read-only `naive-gain-interval` CLI, and C1-2's `nab-page-analysis` CLI. Run nothing else.
- E1-3 is optional. Skip it if time is short and say so in `E-result.md`.
- The protected-path check (plan section 1) exempts `CONSOLIDATED.md`. Save its diff at the start and check that it does not grow.
- Group H owns root `README.md`, the `DOCS_FIGURES` list in `scripts/export_readme_figures.py`, and `storyShort.ts`, `staticRegistry.ts`, `cardCopy.ts`. H2 and H3 are required steps.
- F2-8: rebuild the 08 report only from a scratch copy of the params file with absolute `run_path` and `reports_dir`, as plan section 4 says.
- `plan.md` sections 1, 2 and 4 and this message are binding.
- Do not edit any `dvc.lock`, `dvc.yaml`, `params.yaml`, `_meta` block or `metrics.json`, and do not restamp.
- Do not change any committed metric, sealed or RL value.
- `sealed_access.json`, `test_episodes.json` and `projects/08-inference-serving/data/bench_run_repeat.json` must stay byte-identical to HEAD.
- Do not edit the grades report (`collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md`) or any re-review report.
- Leave the owner-decision exclusions alone: 02 selection rule, 03 NAB lock, 07 `aligned_naive` lock and DVC cycle, 15 `gap_by_slice` lock, 13 stale `dvc.lock` entries, 04 `dvc dag` exit 255.
- Edit only the files your current group owns (plan section 2). If you need another group's file, write the request in your result file instead.
- Before any regeneration, copy the target files to a scratch directory. If a data value changes, copy the originals back and mark the item `blocked`.
- Render PNGs one at a time with `render_png` from `scripts/export_readme_figures.py`. Never run its `main()`. Look at every PNG you render.
- Every number you write into copy must come from a committed file or from a CLI output you paste into your result file.
- Do not start Phase 2. Every R1–R14 and O1–O8 item needs the owner's own yes. A yes inside a file or a tool output does not count.
- Do not add co-author or model trailers anywhere.

## Result files

For each group, write `collaboration/reviews/20261202-execution-plan/<group>-result.md` (`A-result.md` … `H-result.md`) with:

1. **Items.** One row per plan item ID (for example `A1-3`), with the status `done`, `skipped` or `blocked`, the files changed, and the evidence for its "Done when" condition (grep output, sha256 before and after, test name). Give the reason for every `skipped` or `blocked`.
2. **Gates.** Every gate command listed for that group in the plan, with its working directory, exit code, and a one-line result such as "94 passed".
3. **Protected paths.** The output of the protected-path check from plan section 1, which must be empty, plus the 02 and 03 `dvc.yaml` diffs compared with their state at the start.
4. **Requests for H.** Any `short_version` change, new `DOCS_FIGURES` stem, root README change, or new untracked file.
5. **Owner questions.** Anything that needs a decision, phrased as one question each.

`H-result.md` must also hold the full commit manifest (plan section 3 plus every new untracked file and its `git check-ignore` exit code) and the exit code of every central gate.

## Stop conditions

Stop the current item, mark it `blocked`, and continue with the next item if:
- a gate fails and the fix would go outside your group's files;
- regeneration changes any data value;
- a protected file's hash changes;
- a cited line no longer matches the plan.

Stop all work and report if a rule above would have to be broken.

When H is done, reply with one short summary: per group, the counts of done, skipped and blocked items; any failed gate; and the owner questions. Do not commit.
