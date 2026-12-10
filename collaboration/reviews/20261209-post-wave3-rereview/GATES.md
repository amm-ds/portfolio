# Gate results at `484c4aca` (2026-12-09)

Repo gates ran in this worktree. The test suites and mypy ran in the main checkout's complete venv (`/Users/alejandro/work/portfolio`), which is clean at the same commit `484c4aca`. The worktree venv could not sync offline. mypy ran with `--cache-dir=/dev/null`, and pytest with `-p no:cacheprovider`. `git status --porcelain` in the main checkout was empty afterwards.

| Gate | Result |
|---|---|
| `lint_story_language.py` | 14 stories, 0 errors, 0 warnings |
| `check_headline_numbers.py --check` | 24 claims, 0 findings |
| `check_docs.py` | OK |
| `check_short_copy.py --check` | 42 surfaces, single-sourced |
| `check_demo_contract.py` | OK |
| `gen_static_registry.py --check`, `gen_story_short.py --check`, `gen_route_manifest.py --check` | current (28 routes) |
| `stamp_metrics_meta.py --check` | OK, 17 artifacts |
| `ruff check .` / `ruff format --check .` | pass / 1,199 files formatted |
| `mypy libs projects apps` | no issues, 286 files |
| pytest `libs/portfolio-core` | 132 passed |

Project suites, run with `OMP_NUM_THREADS=1 pytest projects/NN -q -o addopts="" --import-mode=importlib -p no:cacheprovider`:

| Project | Result | Same count as 12/04 |
|---|---|---|
| 01 | 189 passed, 1 skipped | yes |
| 03 | 126 passed | yes |
| 04 | 94 passed | yes |
| 05 | 69 passed | yes |
| 06 | 176 passed | yes |
| 07 | 71 passed | yes |
| 09 | 108 passed | yes |
| 10 | 72 passed | yes |
| 12 | 44 passed | yes |
| 13 | 44 passed | yes |

The counts are unchanged in every project that Phase 2 or Wave 3 touched. This confirms F7: the new McNemar, SOTA-reference, multi-seed and validation-interval code added no tests. No test would catch F1, because no test asserts that validation timestamps come after fit timestamps on real feature order.

Not run: the suites for 02, 08, 11 and 15; `npm`; and `mkdocs build --strict`. See GRADES.md, "Not verified".
