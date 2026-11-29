# Project review rubric (2026-11-27)

Read-only review. Do not edit, stage, commit, or run any git mutation. Do not send anything outside the sandbox. Return your report as your final message; do not write files.

## Scale

Score each sub-score 0–10. 9.0 means the item is strong. 9.5–10 means strong with no material gap, reproducible, honest about limits, and checked against current published work. Use the full range; do not default to 9.

## Sub-scores

1. **Content (C):** Does the article answer a clear question, show the method, data, and decisions, and map each claim to evidence? Is the structure complete (background, objectives, data, EDA, method, results, limits, reproduce)?
2. **Language (L):** Plain, precise English for a non-specialist lead; technical terms defined on first use; no overclaims; no vague sentences; claims match the evidence. Run `scripts/lint_story_language.py` and report its result.
3. **Results (R):** Are the headline numbers traceable to committed metrics? Are uncertainty (intervals, seeds, splits), baselines, and negative results reported honestly? Recompute at least two headline numbers from the committed files and say whether they match.
4. **Code (Q):** Structure, tests (run the project's test suite if quick, else state why not), typing, reproducibility (params, DVC, pinned inputs), no hardcoded paths or secrets, no dead code. Report the test count and exit code if run.
5. **SOTA gap (S):** Compare the method and the result with the current state of the art or the strongest practical baseline for the task. Use WebSearch to verify each comparison you cite, and give the URL and date. State the gap in plain terms: what the project does not match, and whether the article says so. Do not invent benchmark numbers.
6. **Technologies (T):** Choice and use of tools, libraries, and practices (for example, model cards, code excerpts, serving checks, CI gates). Best practice for this kind of project.
7. **Visualizations (V):** Do the figures and diagrams support the claims? Are captions accurate? Does any chart repeat a table or hide the key result?

## Grade axes used in the record

The grade table keeps four axes. Map the sub-scores as follows:

- Contents = mean(C, L)
- Results = mean(R, S)
- Technologies = mean(Q, T)
- Visualizations = V

Overall = mean of the four axes, rounded to one decimal. Show the arithmetic.

## Report format (under 900 words)

```
Project: <id and title>
Prior grade (record): <value>
Sub-scores: C _ · L _ · R _ · Q _ · S _ · T _ · V _
Axes: Contents _ · Results _ · Technologies _ · Visualizations _
Overall: _ (arithmetic shown)
Verdict vs prior: up / same / down, one line why.

Top gaps to 9.5 (ranked by impact, max 6):
1. <gap> — file:line — fix type: copy-only | new analysis (no new run) | new run (cost/risk) | out of reach
...

Verified claims: list the claims you recomputed and whether they matched.
Unverified or contradicted claims: list with file:line.
SOTA check: 2–4 comparisons with URLs and dates, and the gap each one shows.
Tests/gates run: command and exit code.
Stop conditions hit: anything you could not check and why.
```
