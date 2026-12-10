Kimi — execute the approved handoff `collaboration/designs/20261209-post-wave3-fixes/03-implementation-handoff.md`. The owner approved it on 2026-12-09.

Read first:
- `03-implementation-handoff.md`, the whole file. It is the contract.
- `01-design-brief.md`, for why F1 matters.
- `collaboration/reviews/20261209-post-wave3-rereview/GRADES.md`, findings F1–F7 and the F1 addendum.

Scope: WP1, WP2, WP3 and WP5. WP4 is the owner's step. Do not touch it.

Order:
1. WP1 steps 1.1–1.6 in project 07: the time-ordered helper, all 7 call sites, and the multi-zone tests. Show the new tests **failing on the old code and passing on the new**.
2. Start the WP1 re-run (step 1.7). It is the long one. Use the wall time to do WP2 and WP3.
3. WP1 steps 1.8–1.9: rewrite the 07 copy from the **new** artifacts only, then regenerate the generated surfaces.
4. WP5 items 5.1 → 5.6, in table order. Before each run, write the metric and comparison you will report in `EXEC-result.md`.

Non-negotiables:
- No git mutations. No hand edits to `dvc.lock`, `_meta`, registries, `storyShort.ts` or diagram TS.
- Do not touch the protected files: the 01 sealed sets, 04 `llm_cascade.json`, the 15 sealed files, and 02 `groups.ensemble.rule`.
- No paid or hosted calls. The free HF metadata lookup in WP3 step 3.2 is allowed.
- 07 selection rule, Optuna trial counts, search spaces and seeds stay unchanged. If the headline gets worse or the served arm changes, report it plainly and put it in the copy as it is.
- Never type a number into copy unless it is in a committed or regenerated artifact.
- If one 07 arm takes more than 3× its previous HPO wall time, stop and report. Do not cut trials.
- Anything outside the handoff goes in `collaboration/designs/20261209-post-wave3-fixes/OPEN_QUESTIONS.md`, and you pause that item.

Done means:
- Every acceptance box in the handoff is ticked, with evidence.
- All touched gates are green: the full list is in "Commands and gates".
- `collaboration/reviews/20261209-post-wave3-rereview/EXEC-result.md` is written. It must include:
  - the old → new 07 `best_val_mae` per arm, served arm, test MAE and naive gains, and the validation window;
  - per WP: files, commands and results;
  - the `metrics.json` files that need an owner restamp and `dvc commit`;
  - anything skipped, and why.

Claude re-grades all 14 projects after your report.
