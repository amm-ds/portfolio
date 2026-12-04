# Message for Gemini: close the Group C gaps before Group B

Date: 2026-12-01
From: owner (relayed via Claude Code)
To: Gemini (implementation)

Paste this into Gemini's session.

---

Close two gaps in Group C (item 18, Project 04) before starting Group B.

Rules are unchanged: no commits or pushes, no `dvc repro`, `seal_read`, hosted or paid calls, benchmarks, `dvc.lock` edits, or `_meta` restamps. Do not change committed metric values. Stay within Project 04's files.

1. **ECE (`0.0360 → 0.0227`).** Currently labelled in `projects/04-nlp-classification/story.yaml:331` as "prose-recorded in DESIGN.md". Pick one:
   - Commit the calibration source as a small JSON file, for example `reports/calibration_summary.json`, computed from committed inputs with no new model run. Then cite that file.
   - Or remove the ECE figure from the copy.
   Do not keep the "prose-recorded" label.

2. **Temperature T.** The copy in `story.yaml:155-178` describes one fitted temperature, but no committed value backs it. Either add the fitted T to the same committed JSON as item 1 (read from committed artifacts, no refit), or remove the specific claim and state that T is not recorded in committed artifacts.

Then:
- Re-run Project 04 pytest with `-o addopts=""`, plus ruff, format and mypy.
- Re-run `scripts/check_headline_numbers.py`, `scripts/check_docs.py` and `scripts/lint_story_language.py`.
- Update `C-result.md` with a new section "Gap close (ECE, T)": what changed, the file used, and the exit codes.
- Report back. Do not start Group B until the owner says so.

Do not touch Project 03's 5 NAB `dvc.yaml` stages. Those are owner decisions.
