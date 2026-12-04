# Group B result — projects 13 and 15

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| B1-1 | done | `src/model_serving/service/__init__.py` | Docstring now describes v2 native LightGBM and ONNX. Grep for `MLP|torch` returned no match. |
| B1-2 | done | `projects/13-model-serving/DESIGN.md` | Slim image is ONNX-only; the full image adds lightgbm for the paired harness, with no full-image torch claim. |
| B1-3 | done | new `projects/13-model-serving/tests/test_readme_numbers.py`; exact parity limit aligned in 13 README/docs | Assertions derive MAE, parity values, and image sizes from committed JSONs. Project 13 suite: 44 passed. |
| B1-4 | done | two new docs PNGs, 13 docs page, 13 README figure table | `backend_comparison_slope.png` and `batch_throughput_curve.png` rendered one at a time via imported `render_png` and both were viewed. Both are embedded with alt text; README links PNGs, JSON specs, and docs. `check_docs.py` passed. |
| B2-5 | done | `scripts/check_headline_numbers.py` | Project 15 docs page added to claim surfaces. Headline gate: 24 claims, 0 findings. |
| B2-6 | done | 15 `story.yaml`, `README.md`, docs page | Verified `train.best_b2` = behind 20%, ahead 5%; params grid bounds are 5–20%. All three surfaces disclose the grid corner and possible under-tuning. |
| B2-7 | done | `figures.py`, regenerated report/figures, re-rendered `gap_by_slice.png` | Range is `[-0.025, 0.005]`; labels contain `|ε|`; PNG viewed. All non-slice figure data arrays unchanged. Slice numeric arrays unchanged; only intended y-category strings changed from `|epsilon|` to `|ε|`. Protected metrics/test/sealed/slice hashes unchanged. |
| B2-8 | done | 15 `README.md`, `story.yaml`, docs page, `DESIGN.md` | UB rows renamed `UB — expected-profit bound`; other uses reworded. Case-insensitive grep for `ceiling` returns only the explicitly retained `story.yaml:168` per-episode qualification. |

## Gates

| command (repo root) | exit | result |
|---|---:|---|
| `uv run ruff check projects/13-model-serving projects/15-dynamic-pricing-rl scripts/check_headline_numbers.py` | 0 | All checks passed. |
| `uv run ruff format --check` on the same paths | 0 | 66 files already formatted. |
| `uv run mypy projects/13-model-serving/src projects/15-dynamic-pricing-rl/src` | 0 | Success: no issues in 34 source files. |
| combined closeout command `uv run pytest projects/13-model-serving projects/15-dynamic-pricing-rl scripts/tests -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 139 | Three closeout attempts passed collection then hit a native torch convolution segfault at 61% in project 15 `test_ppo.py`. Earlier separate suites below passed, and the required full central run passed all 1,578 tests plus 1 skip (`CLOSE-result.md`). |
| `uv run pytest projects/13-model-serving -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 44 passed, 10 warnings in 0.95 s. |
| `uv run pytest projects/15-dynamic-pricing-rl -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 41 passed, 2 warnings in 9.33 s. |
| `uv run pytest scripts/tests -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 32 passed in 0.25 s. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear in the full protected-path output. Baseline diff hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

Project 15 protected hashes:

- `sealed_access.json`: `ea508183322badca910712e8cda521253dae05515bd0d65f21df5b4f24894be2`, identical to HEAD.
- `test_episodes.json`: `1f1d3a49dda0c32c7c123780a54f2b130065b57f0b79c5b032f25bc198a0675a`, identical to HEAD.
- `metrics.json`: `e25f0dd7cd32ad291e4c491025f3af2e678d5bff084d891d5de2bd318e6713de`, unchanged from preflight.
- `gap_by_slice.json`: `b53ba1db49242bcad1d5e62d9f4b5ce388748a282fabcecf31f8d3817c9d3f0a`, unchanged from preflight.

## Requests for H

- Add `backend_comparison_slope` and `batch_throughput_curve` to project 13's `DOCS_FIGURES` stems; both are embedded in the docs page.
- New untracked deliverables for the owner manifest:
  - `projects/13-model-serving/tests/test_readme_numbers.py`
  - `docs/assets/projects/13-model-serving/backend_comparison_slope.png`
  - `docs/assets/projects/13-model-serving/batch_throughput_curve.png`
- No `short_version`, root README, or static-registry request.

## Closeout resolution

Scoped pytest commands now use `--import-mode=importlib`; no test-directory packaging change is needed.
