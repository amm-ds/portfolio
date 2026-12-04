# Group C result — projects 03 and 04

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| C1-1 | done | 03 `README.md`, `story.yaml` background body, docs results table | All three headline sites place PR-AUC 0.527 beside the ≈0.23 test-span prevalence floor. `short_version` was not changed. |
| C1-2 | done | `cli.py`, `tests/test_cli.py` | `nab-page-analysis` now calls `write_ensemble_bootstrap()` and the CLI test requires `analysis → figure → bootstrap`. Focused tests: 10 passed. The one approved run completed; all three output hashes matched preflight exactly: `dabd58ff…324c`, `65243c25…391d`, `3d1fe508…5373`. No `dvc.yaml` edit. |
| C1-3 | done | 03 `README.md`, `story.yaml`, docs Artifacts | All surfaces add +0.194 [+0.002, +0.377] over nine scored series and state that the lower bound nearly touches zero. Values match `nab_ensemble_bootstrap.json`. |
| C2-4 | done | 04 `README.md`, `story.yaml`, docs page, `DESIGN.md` | Unsupported ECE-cut claims removed. ECE is defined without a gain claim; DESIGN labels the old values local-only with no committed pair and no public claim. Grep for all banned phrases returned no match on README/story/docs. |
| C2-5 | done | 04 `README.md`, docs page | Public copy now uses selected 25/250 and full-data 14/250. Grep for `24/250|15/250` returned no match; the prose `24 → 15 → 14` residue was also corrected. |
| C2-6 | done | `story.yaml` protocol, plain terms, key concepts | Describes the full-data transformer softmax gate; TF-IDF remains a separate baseline. `Keyword-first router` is gone. |
| C2-7 | done | `tests/test_evaluate.py` | Clean-checkout fallback now executes `assert summary_path.exists(), "committed HPO seed summary is required on clean checkouts"`; focused test file passed and full suite passed. |
| C2-8 | done | docs lead and selected-cascade paragraph | Lead says the decision flips even though divergence is within 0.003 tolerance. AURC sentence cites 0.0068 [0.0037, 0.0106], matching `reports/risk_coverage/metrics.json`. |

## Gates

| command (repo root) | exit | result |
|---|---:|---|
| `uv run ruff check projects/03-anomaly-detection projects/04-nlp-classification` | 0 | All checks passed. |
| `uv run ruff format --check projects/03-anomaly-detection projects/04-nlp-classification` | 0 | 77 files already formatted. |
| `uv run mypy projects/03-anomaly-detection/src projects/04-nlp-classification/src` | 0 | Success: no issues in 35 source files. |
| combined closeout command `uv run pytest projects/03-anomaly-detection projects/04-nlp-classification -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 220 passed, 3 warnings in 44.00 s; importlib resolved all former basename collisions. |
| `uv run pytest projects/03-anomaly-detection -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 126 passed in 15.69 s. |
| `uv run pytest projects/04-nlp-classification -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 94 passed, 3 warnings in 24.74 s. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear. Baseline diff hashes are unchanged:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

The approved NAB run left all three report artifacts byte-identical to their preflight backups.

## Requests for H

None: no `short_version`, figure-stem, root README, generated registry, or new untracked deliverable changes.

## Closeout resolution

Scoped pytest commands now use `--import-mode=importlib`; the earlier basename collisions are resolved without changing test layout.
