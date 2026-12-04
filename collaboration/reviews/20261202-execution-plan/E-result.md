# Group E result — projects 06 and 11

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| E1-1 | done | `mermaid-to-flow.mjs`, hand-kept auto 06 diagram, 06 `story.yaml`, `DESIGN.md` | Diagram reads `exact solver: · hinted cross-check, UNKNOWN on 56/56`; local-evidence clause removed; DESIGN matches the no-proof limit. Grep returns only the historical DESIGN changelog line. |
| E1-2 | done | 06 `story.yaml` frontier bullet | Added that the 10 s distance-only gap is not a better headline than the 120-iteration budget (~1.1 s, 4.23%, vehicle deltas tracked). |
| E1-3 | skipped | none | Optional owner-marked stretch item; skipped to keep the remaining required groups and central gates on track. No figure or registry request. |
| E2-4 | done | 11 `story.yaml` | Table now says Clearly fastest: Polars 2/10 (`read_csv`, `partitioned_read`), DuckDB 0/10, with 8 within noise. Results bullet matches. Old `9 / 10` and `wins 9 of 10` phrases are gone; values match committed `results.md`. |
| E2-5 | done | 11 `story.yaml` dot-plot caption | Caption now says `end-to-end from-files workflow (load plus query)`; old loading-cost phrase is gone. |
| E2-6 | done | `figures.py`, new `tests/test_report.py` | Clear/overlap labels derive from ordered engines. Synthetic test uses DuckDB as the clear winner and a Polars/DuckDB tie, covering both `headline_table` and figure tally. Focused tests: 4 passed; regenerated committed subtitle unchanged. |
| E2-7 | done | `figures.py`, offline rebuilt report/figures, re-rendered `speedup_overview.png` | Left/right titles are `x faster than pandas` / `x faster than sqlite`. All figure data arrays unchanged; `results.md` sha256 `6bfe2334…67eed` before and after. PNG viewed. |
| E2-8 | done | 11 `README.md` | Limits paragraph reflowed; no line exceeds 100 chars. |

## Gates

| command | exit | result |
|---|---:|---|
| `uv run pytest projects/06-routing-optimization projects/11-data-engineering -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 226 passed in 87.14 s. |
| `uv run ruff check projects/06-routing-optimization projects/11-data-engineering` | 0 | All checks passed. |
| `uv run ruff format --check projects/06-routing-optimization projects/11-data-engineering` | 0 | 52 files already formatted. |
| `uv run mypy projects/06-routing-optimization/src projects/11-data-engineering/src` | 0 | Success: no issues in 27 source files. |
| `cd apps/showcase-web && npm test` | 0 | 56 files, 771 tests passed; existing act/ErrorBoundary stderr only. |
| `cd apps/showcase-web && npm run lint` | 0 | ESLint completed with no errors. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |
| `uv run python scripts/check_diagram_fences.py` | 0 | 71 fences, 77 registered specs, 0 unresolved. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear. Baseline diff hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

No protected metric, lock, params, sealed, or benchmark file changed.

## Requests for H

- Add new untracked `projects/11-data-engineering/tests/test_report.py` to the owner commit manifest.
- No `short_version`, `DOCS_FIGURES`, static-registry, or root README request. E1-3 was skipped.

## Owner questions

None.
