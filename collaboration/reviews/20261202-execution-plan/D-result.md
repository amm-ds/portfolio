# Group D result — projects 01 and 10

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| D1-1 | done | 01 `story.yaml`, docs page, three README locations | `refusal precision` and `4 of 84 positives` are gone. Closeout wording distinguishes 84 predicted positives from 92 actual positives. Source: `reports/final_v3_e2e/f1_summary.json` (`tp=80`, `fp=4`, `fn=12`), so TP+FP=84 and TP+FN=92. |
| D1-2 | done | `figures.py`, five regenerated RAG figure pairs, three docs PNGs plus root README ladder PNG, docs caption, story measured-alternatives wording | Ladder title is `0.924 → 0.946 (85→87 of 92); Wilson intervals overlap`; labels are inside bars clear of whiskers; FN is `not correct`; rerun refusals 24/28 and 11/28 carry Wilson whiskers. All numeric x/y arrays unchanged; only the intended FN category label changed and only rerun gained error bars. All four rendered PNGs were viewed. `lifts` grep on source/docs returned no match. |
| D2-3 | done | 10 `story.yaml`, `README.md`, `DESIGN.md`, docs page, including `short_version` | All sample-scale caveats remain. Owner-directed closeout removed all derived population-scale dollar equivalents; public copy now says only that population-scale values/grid were not computed. Short version is 236 chars; roadmap detail 72 chars; language lint passes. |
| D2-4 | done | `evaluate.py`, regenerated `profit_frontier` and recommended-arm figure pairs, re-rendered `profit_frontier.png`, story caption | `peaks at`/`maximizes` removed. Curve and whisker arrays matched the originals. PNG inspection exposed dollar-sign MathJax clipping, so the Plotly title now uses plain `USD`; the second PNG was viewed and is clean. |
| D2-5 | blocked | no copy changed | A recursive read of committed `reports/metrics.json` found no scalar in [116, 117] and no 116.36 value. The plan's required confirmation therefore failed; the $114/116.36 note was not added. |
| D2-6 | done | 10 `story.yaml` Limits | Prospective-validation bullet now contains only that topic; the CI/omission discussion is a separate bullet. |
| D2-7 | done | `tests/test_figure_titles.py` | Tests cover `qini_curves`, `profit_frontier`, `recommended_arm_distribution`, and star whisker endpoints read from `analysis.ci.policies`. Focused test file: 2 passed. |

## Gates

| command (repo root) | exit | result |
|---|---:|---|
| `uv run pytest projects/01-rag-agent projects/10-uplift-experimentation -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 261 passed, 1 skipped, 1 warning in 24.40 s. |
| `uv run ruff check projects/01-rag-agent projects/10-uplift-experimentation` | 1, then 0 | First run found one 101-char title line; after splitting the adjacent f-strings without changing the title, all checks passed. |
| `uv run ruff format --check projects/01-rag-agent projects/10-uplift-experimentation` | 0 | 107 files already formatted. |
| `uv run mypy projects/01-rag-agent/src projects/10-uplift-experimentation/src` | 0 | Success: no issues in 37 source files. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear. Diff hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

No metrics, params, lock, sealed, test-episode, or benchmark file changed.

## Requests for H

- Project 10 `short_version` changed: regenerate `storyShort.ts`, update hand-kept `cardCopy.ts` if its wording depends on the old scale-free statement, and update the root README project row.
- No new `DOCS_FIGURES` stem or new untracked file; all rendered PNG paths already existed.

## Owner questions

1. D2-5 is blocked because 116.36 is absent from committed `reports/metrics.json`. Should the owner provide a committed source for that measured three-arm revenue-per-conversion value, or leave the note out?
