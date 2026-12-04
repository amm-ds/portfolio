# Close message: Phase 1 of the 2026-12-02 plan

Date: 2026-12-02
From: owner (relayed via Claude Code)
To: Gemini (execution)

Paste this into Gemini's session.

---

Phase 1 is accepted with the fixes below. Close the round. Do not start Phase 2. Do not commit, push or run any git mutation. The owner commits and pushes after your gates pass.

Read first: `collaboration/reviews/20261202-execution-plan/OPUS-review.md`, which is the review of your work. Its findings and the owner decisions below are binding.

Rules unchanged: no `dvc repro`, `dvc commit`, `seal_read`, hosted or paid calls, benchmarks, refits, Docker builds, `dvc.lock`, `_meta`, `metrics.json` or `params.yaml` edits, and no restamp. Protected files stay byte-identical to HEAD. Do not add co-author or model trailers.

## Owner decisions

1. Accept Group H's two out-of-ownership edits (`projects/02-demand-forecasting/story.yaml`, `docs/projects/10-uplift-experimentation.md`) as they are. Record in `H-result.md` that the owner accepted them.
2. Update the project 10 row in `docs/projects/index.md` to the new `short_version`, so `check_short_copy.py --check` exits 0.
3. Revert the working-tree change to the `m5_full_payload.py` source, so the source matches the committed `demo_payload.json`. Restore the file from your scratch backup taken before the edit, and check its sha256 against the backup. Record the before and after hashes in `A-result.md`.
4. Add `--import-mode=importlib` to every scoped pytest gate command you list, after `-o addopts=""`. Record the exact command in your result files.
5. Run the full `uv run pytest -q` and record its visible count line. Do not report exit 0 without it.
6. Fix the project 12 copy that cites `lightgbm.pkl` as committed. That file is gitignored. Find the sentence with `grep -rn "lightgbm.pkl"` in project 12 copy, and state it as local-only.
7. Fix the project 01 copy "4 of 84 positives". 84 is the predicted-positive count. The positive class is 92. Use the correct figure from a committed file, and quote the file in `A-result.md` or `D-result.md`.
8. Fix `apps/showcase-web/src/lib/cardCopy.ts:59`. It says "same-hour-yesterday" for a value now labelled as a 25-hour lag. Make the wording match the F1-2 relabel.

## Also fix

- `projects/…/story.yaml:244` caption is invalid YAML. Fix it so a strict YAML parse succeeds, then rerun the generators.
- Project 10's population-scale dollar figures (about $32.6k, +$5.6k, about $0.60) are derived and appear in no committed file. Either cite the derivation in a committed file or remove those figures from copy. Owner preference: remove them.
- Opus flagged the 09 suite-summary count labels as hidden under whiskers and the 08 latency title "near-linearly" over a curved line. Fix the title wording only. Do not change data.

## Gates to re-run and record (exit code, one-line result each)

- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy libs projects apps`
- `uv run pytest -q` (full, with count)
- `uv run python scripts/check_short_copy.py --check` (must exit 0)
- `uv run python scripts/check_headline_numbers.py --check`
- `uv run python scripts/check_docs.py`
- `uv run python scripts/lint_story_language.py`
- `uv run python scripts/gen_story_short.py --check`, `gen_static_registry.py --check`, `gen_route_manifest.py --check`, `stamp_metrics_meta.py --check`, `check_demo_contract.py`
- `uv run mkdocs build --strict`
- `git diff --check`
- `cd apps/showcase-web && npm test && npm run lint && npm run build`
- Protected-path check: `git diff --stat HEAD` over the protected globs must show only the 02 and 03 `dvc.yaml` files. Their sha256 must match the baselines in `H-result.md`.

## Output

Write `collaboration/reviews/20261202-execution-plan/CLOSE-result.md` with:

1. A table of each fix above: status, files changed, evidence.
2. The gate table with exit codes and the visible pytest count.
3. The protected-path output and the 02 and 03 `dvc.yaml` sha256.
4. The final list of every changed or new file, and the `git check-ignore` exit code for each new untracked file.
5. Anything you could not finish, one line each.

Then reply with one short summary: fixes done or blocked, gate exit codes, and "ready for owner commit". Do not commit.
