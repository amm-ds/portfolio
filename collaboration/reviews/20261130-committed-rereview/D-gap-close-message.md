# Message for Gemini: close the Group D gaps (item 7)

Date: 2026-12-01
From: owner (relayed via Claude Code)
To: Gemini (implementation)

Paste this into Gemini's session.

---

Close two gaps in Group D (item 7, Project 10). Do not start Group B until the owner says so.

Rules are unchanged: no commits or pushes, no `dvc repro`, `seal_read`, hosted or paid calls, benchmarks, `dvc.lock` edits, or `_meta` restamps. Do not change committed metric values or `metrics.json`. Stay within Project 10's files, plus `scripts/check_headline_numbers.py` if needed.

1. **Uncertainty bands on the decile, frontier and cost charts.** Item 7 asked for these. The D-result marked them as deferred to an `evaluate` rerun, which is not allowed.
   - First check whether the bands can be computed from committed artifacts (per-decile or per-fraction data already in `reports/`, or the paired bootstrap already in `metrics.json` `analysis.ci`). If so, add them through the figure code, with no refit.
   - If the bands need per-record data that is not committed, do not fake them. Record the gap in `OPEN_QUESTIONS.md` beside the plan, state the limit in the copy, and leave the charts without bands.
   - Either way, say which option you took and why in the result file.

2. **Hardcoded numbers in figure titles.** The three titles in `src/uplift_experimentation/evaluate.py` (around lines 746, 860 and 1045) contain literal values: "$16.1k", "+$2,812", "76%", "20%", "4%". Change them so the numbers come from the committed metrics, or drop the numbers from the titles. Regenerate the figure JSON through the script. Do not hand-edit the JSON. The figure `data` must stay byte-equal, unless item 1 adds bands.

Then:
- Re-run Project 10 pytest with `-o addopts=""`, plus ruff, format and mypy.
- Re-run `scripts/check_headline_numbers.py`, `scripts/check_docs.py` and `scripts/lint_story_language.py`.
- Update `D-result.md` with a new section "Gap close (item 7 bands and titles)": what changed, the source of each band, and the exit codes.
- Report back, with the list of changed files.
