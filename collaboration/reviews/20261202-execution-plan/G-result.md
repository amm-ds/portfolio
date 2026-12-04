# Group G result — projects 09 and 05

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| G1-1 | done | live-confirmation README | Restored `LLM_SUITE_COST_LIMIT_USD=5` as an override of the $2.00 default and cited `run.log:1` and `:256`; both log lines were read and confirm $5.0. |
| G1-2 | done | both provenance READMEs | Offline 2026-11-29 relabel disclosed. Current full grading sha256 is `73d1933a6cb16398cf691e0e928ba11df647c96db3fee9e33b50d97dce3ede9f`; `d3a6fbed…c793` remains explicitly as recorded with the run. `default label`, `byte-identical`, and `byte-untouched` are gone. |
| G1-3 | done | `run_repeats.sh`, repeats README | Both state that labels came from the 2026-11-29 offline re-grade. Grep of every repeat `run.log` found no `--run-label`. |
| G1-4 | done | 09 docs (three sites), `DESIGN.md` | Read-only `git show 8f118ec1:…/reports/metrics.json` verified 47 calls, exact_set_rate 0.533, and extra calls note_store 4, search_documents 2, calculator 2. All cited surfaces name that commit/path; inaccurate `not committed`/`no committed artifact` wording is gone. |
| G1-5 | done | `figures.py`, `tests/test_figures.py`, regenerated suite JSON/HTML and PNG | Bars show rates with Wilson 95% whiskers and passed/total text; held-out intervals come from committed `detail.heldout.pass_rate_intervals` when n/passed match. Title includes latency 12/19 (7 misses). Closeout start-anchored white count labels inside bars, away from whiskers; all traces/labels values stayed identical and the new PNG was viewed. Figure-only rebuild, metrics unchanged. |
| G2-6 | done | 05 docs and story | Both include 0.829 logistic in a 0.829–0.839 range, published logistic 0.845 (Table 17), one split versus 10-split means, and drop `at` from `at or just below`. |
| G2-7 | done | 05 README | Model-minus-rule convention throughout: median −$23, range −$67 to +$28, negative favors model. |
| G2-8 | done | 05 story captions and docs text | Both describe contact-everyone switching to contact-nobody above t=0.275 and name the PR trace `naive majority (base rate)` as drawn. No figure rebuild or metrics edit. |
| G2-9 | done | 05 README figure table | Bootstrap and business-cost rows link committed PNGs plus JSON; all other rows explicitly `spec only`; docs page linked. |
| G2-10 | done | 05 README | $2,523 explicitly comes from gitignored `data/operating_policy.json` and is not committed. |

## Gates

| command | exit | result |
|---|---:|---|
| `uv run pytest projects/05-ml-pipeline-churn projects/09-agentic-workflows -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 177 passed, 1 warning in 40.27 s. |
| `uv run ruff check projects/05-ml-pipeline-churn projects/09-agentic-workflows` | 0 | All checks passed after helper extraction for complexity. |
| `uv run ruff format --check projects/05-ml-pipeline-churn projects/09-agentic-workflows` | 0 | 56 files already formatted. |
| `uv run mypy projects/05-ml-pipeline-churn/src projects/09-agentic-workflows/src` | 0 | Success: no issues in 24 source files. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear. Baseline diff hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

`git diff --exit-code -- projects/09-agentic-workflows/reports/metrics.json` exited 0 after the figure rebuild.

## Requests for H

None: no `short_version`, root README, generated registry, new `DOCS_FIGURES` stem, or new untracked deliverable.

## Owner questions

None.
