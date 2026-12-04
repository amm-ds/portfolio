# Phase 1 closeout re-review (2026-12-02 plan)

Reviewer: Claude Code. Date: 2026-12-03. HEAD `2c23aa20` plus uncommitted edits.

This review is read-only. The only file I created is this one. I ran no git mutation, DVC command, training, benchmark, or hosted call. I checked actual file contents, not the claims in `CLOSE-result.md`. After all my runs, a sha256 of `git status --porcelain --untracked-files=all` and of `git diff HEAD` matched the values taken before them, so my test and gate runs changed nothing in the tree.

## Verdict

**Ready for owner commit.**

- All 8 owner decisions and the three "also fix" items are in the files.
- Protected files are byte-identical to HEAD.
- Every cheap gate I re-ran exits 0.
- The project 13+15 scoped pytest exit 139 is an environment problem that existed before Phase 1, not a Phase 1 regression. The evidence is in section 4.

Two copy leftovers remain outside the closeout's scope (R1, R2 below). Neither blocks the commit.

## 1. Owner decisions and earlier findings

| Item | Status | Evidence (checked by me) |
|---|---|---|
| D1. Owner acceptance of H's out-of-ownership edits | Done | `H-result.md:83` records acceptance of the 02 `story.yaml` and 10 docs edits |
| D2. Project 10 index row | Done | `docs/projects/index.md:22` contains the exact `short_version` from `yaml.safe_load(projects/10-uplift-experimentation/story.yaml)`. `check_short_copy --check` exits 0 |
| D3. `m5_full_payload.py` reverted | Done | `git diff --stat HEAD` on the file is empty. Working-tree sha256 `15fcf471…7359` equals `git show HEAD:… \| shasum`. The scratch copies `m5_full_payload.{original,modified}.py` exist in `artifacts/…/group-close/` |
| D4. `--import-mode=importlib` in scoped commands | Done | Every `pytest` line in `A-` through `G-result.md` has `-o addopts="" --import-mode=importlib`. The only lines without it are the full-suite lines in `H-result.md` and `CLOSE-result.md`, which use `pyproject` addopts that already contain it. The packaging suggestions are withdrawn (`A-result.md:70`, `B-result.md:57`). `plan.md` itself was not amended, which was not required |
| D5. Full pytest with a visible count | Claimed, not re-run | `CLOSE-result.md:28` reports "1578 passed, 1 skipped", which equals the 1579 tests I collected in the first review. I did not re-run it (see section 6) |
| D6. 12 `lightgbm.pkl` local-only | Done | `README.md:92`, `story.yaml:256` and docs `:83` say "the local `lightgbm.pkl`, a gitignored DVC output". "not yet in committed `metrics.json`" is restored at README `:93`, story `:257` and docs `:84`. `git check-ignore -v` confirms the file is ignored (`.gitignore:5 data/*`). The six interval endpoints appear nowhere in `reports/metrics.json` (grep exit 1), so the caveat is true |
| D7. 01 "4 of 84 positives" | Done | `grep "4 of 84"` finds nothing. `story.yaml:170`, `README.md:119` and docs `:85` say "4 of the 84 rows the system treated as answerable" and "actual positive class is 92". The source is the tracked file `reports/final_v3_e2e/f1_summary.json:3-6` (tp 80, fp 4, tn 24, fn 12). `D-result.md:7` cites it |
| D8. `cardCopy.ts` 25 h lag | Done | `cardCopy.ts:59` now reads "beats the stored 25 h lag by **28.3%** (**4.68 vs 6.52 MAE**)" |
| Invalid YAML at 02 `story.yaml:244` | Done | `yaml.safe_load` succeeds for all 14 `projects/*/story.yaml` files. The caption is now single-quoted |
| 10 population-scale dollars removed | Done | Over tracked `*.md`, `*.yaml`, `*.ts`, `*.tsx` and `*.py` outside `collaboration/`, `git grep` for `32\.6k\|\+\$5\.6k\|≈ ?\$0\.60\|~\$0\.60` returns nothing. The remaining copy says "population-scale values were not computed" |
| 08 latency title | Done, data unchanged | I compared trace arrays against `artifacts/…/group-close/latency_concurrency.before.json`. All four traces have identical x, y and error_y. Only the title changed ("rises near-linearly" became "rises … across measured rungs"). I viewed the PNG |
| 09 count labels | Done, data unchanged | Compared against `suite_summary.before.json`: x, y, text and error_x are identical in all four traces. Only `insidetextanchor: start` and a white font colour were added. I viewed the PNG: the labels sit at the bar start, clear of the whiskers |
| Earlier finding 12 (`bench_run_repeat.json`) | Unchanged | sha256 `4afaccb6…0099`, mtime 2026-10-30 |

## 2. Protected files

- `git diff --stat HEAD -- '*dvc.lock' '*dvc.yaml' '*params.yaml' '*metrics.json' '*sealed_access.json' '*test_episodes.json' '*bench_run_repeat.json'` lists only `projects/02-demand-forecasting/dvc.yaml` (+17/−1) and `projects/03-anomaly-detection/dvc.yaml` (+42).
- Their diff sha256 values are `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59` (02) and `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa` (03). Both match `H-result.md:39-40`.
- `CONSOLIDATED.md`: `--numstat` gives 36/0. The diff sha256 is `a0b0a899…e18a`, the same as in the first review, and the file's mtime is still Nov 30 11:49.
- No untracked file matches any protected name.

## 3. Gates I re-ran

| Command | Exit | Result |
|---|---:|---|
| `uv run python scripts/check_short_copy.py --check` | 0 | single-sourced, 42 surfaces across 14 stories |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings |
| `uv run python scripts/check_docs.py` | 0 | OK |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings |
| `uv run python scripts/gen_story_short.py --check` | 0 | current |
| `uv run python scripts/gen_static_registry.py --check` | 0 | current |
| `uv run python scripts/gen_route_manifest.py --check` | 0 | 28 routes current |
| `uv run python scripts/stamp_metrics_meta.py --check` | 0 | 17 valid `_meta` |
| `uv run python scripts/check_demo_contract.py` | 0 | OK |
| `git diff --check` | 0 | clean |
| `uv run ruff check --no-cache .` / `ruff format --check --no-cache .` | 0 / 0 | the format check reports 1188 files formatted; CLOSE recorded 1187. The difference is trivial and probably comes from the scratch `.py` copies under `artifacts/` |
| Focused Phase 1 tests: `uv run pytest -o addopts="" --import-mode=importlib -p no:cacheprovider -q` on 02 `test_readme_numbers.py`, 13 `test_readme_numbers.py`, 11 `test_report.py`, 07 `test_transfer.py`, 10 `test_figure_titles.py`, 09 `test_figures.py`, 03 `test_cli.py`, 08 `test_bench_math.py`, 04 `test_evaluate.py` | 0 | 54 passed in 9.1 s |

`CLOSE-result.md` does not list nine focused test files by name. I used the nine files from the first review.

## 4. Project 13+15 scoped pytest exit 139: an environment crash that predates Phase 1

What I reproduced:

- `projects/15-dynamic-pricing-rl/tests/test_ppo.py` alone: exit 0, 2 passed.
- `projects/13-model-serving` together with `test_ppo.py`: exit 139. The stack ends in `torch/nn/modules/conv.py:380 _conv_forward`.
- The same command with Phase 1's only new 13 test (`--ignore=…/test_readme_numbers.py`) excluded: still 139.
- Bisect: each of the 11 project 13 test files, paired alone with `test_ppo.py`, gives 139. This includes `test_config.py`, which Phase 1 did not touch. The trigger is therefore the shared `tests/conftest.py`, which imports the LightGBM, ONNX and sklearn stack at collection. Its last commit is `96b25cbb` (Nov 26), and Phase 1 did not modify it.
- `OMP_NUM_THREADS=1` with the same pair: exit 0, 5 passed.
- The venv ships three OpenMP runtimes: `torch/lib/libomp.dylib`, `sklearn/.dylibs/libomp.dylib` and `faiss/.dylibs/libomp.dylib`. A crash that disappears when OpenMP is single-threaded points to a native conflict between these runtimes, not to repository code.

What Phase 1 changed in that import path:

- `git diff --stat HEAD` for `projects/13`: `DESIGN.md`, `README.md`, and a docstring-only edit to `src/model_serving/service/__init__.py`.
- For `projects/15`: copy, figure HTML/JSON, and `src/dynamic_pricing/figures.py`, where the `|ε|` labels and a fixed x range changed. `test_ppo.py` does not import `figures.py`; it imports `calibrate`, `env` and `ppo`, which are unchanged.
- `libs/`, `pyproject.toml`, `uv.lock`, the 13 conftest and every project 15 test file are unchanged.

Conclusion: this is not a regression. I could not run the pair at HEAD itself, because that needs a checkout or worktree (a git mutation). The bisect and the `OMP_NUM_THREADS=1` result are strong substitute evidence. Why the full suite passes in one process and this pair does not is still unexplained. A different collection or import order across 14 projects is the likely reason, but I did not test it.

## 5. Numeric spot checks against committed files

| Copy | Number | Committed source (tracked) |
|---|---|---|
| 01 `story.yaml:170` | TP 80, FP 4, precision 0.9524, accuracy 86.7% [0.7944, 0.9162] | `projects/01-rag-agent/reports/final_v3_e2e/f1_summary.json:3,4,7,10,12` |
| 10 index row and `story.yaml:3` | +$2,812, CI [+$718, +$4,767], 42,613 customers | `projects/10-uplift-experimentation/reports/metrics.json:97,99-100,444` (2812.34; 717.58, 4766.66; n_rows 42613) |
| 10 `story.yaml:47,280` | mail-everyone $16,103 at $0.01 | same file `:125` (`profit_mail_everyone` 16103.22) |
| 07 `cardCopy.ts:59` | 28.3%, 4.68 vs 6.52 | `projects/07-open-data-mobility/reports/metrics.json:229` (`gbm_tuned.mae_reduction_pct` 28.25), `:264` (4.6763), `:276` (`naive_lag24` 6.5175) |
| 07 `story.yaml:15` | aligned same-hour-yesterday 5.504; 15.0% | same file `:158` (5.5038); 1 − 4.6760/5.5038 = 0.1504 |
| 02 `story.yaml:244` caption | 0.6211 / 0.6219 / 0.8929 | `projects/02-demand-forecasting/reports_m5_full/metrics.json:496,562,628` |
| 08 latency title | 0.81 s → 7.80 s | `projects/08-inference-serving/reports/metrics.json:22,73` |

All of these match.

## 6. Claims I could not verify

- **Full `uv run pytest -q -v` with "1578 passed, 1 skipped".** Not re-run (about 15 minutes). The total equals my earlier collection count of 1579, which makes it plausible.
- **`mypy`, `mkdocs build --strict`, `npm test`/`lint`/`build`.** Not re-run, because they write caches, `site/` and `dist/`.
- **"Three attempts" of the exit-139 run.** I reproduced the crash myself, but not the count of attempts.
- **The A1-4 "before" hash `a626e39a…`.** It is consistent with `m5_full_payload.modified.py` in the scratch folder. I did not hash that copy, and only the "after" hash matters for the commit.

## Remaining issues (non-blocking)

- **R1 (low, copy-truth, outside closeout scope).** `apps/showcase-web/src/diagrams/mobilityPipeline.ts:60` still says "−28.3% vs same-hour-yesterday". That is the same mislabel D8 fixed in `cardCopy.ts`. The file was last committed in `169e8b8c` (Nov 5) and Phase 1 did not touch it.
- **R2 (low, copy).** 08 `story.yaml:10` (the `latency_concurrency` caption) and `:250` still say "near-linear". The data supports the phrase: 0.81, 1.82, 3.86 and 7.80 s is about 0.97·c. The figure now uses a categorical axis, though, where the series draws as a convex curve. The closeout fixed only the title, as instructed.
- **R3 (informational).** The tracked `projects/08-inference-serving/reports/report.html` still embeds the old "near-linearly" title and `dtick: 1` axis. It is a DVC output (`dvc.lock:67`), so updating it needs a `dvc repro`. Leaving it alone was correct under the rules.
- **R4 (informational).** After this review the untracked count rises from 85 to 86 (this file). It is not gitignored.

## Owner decisions

1. Should `mobilityPipeline.ts:60` be relabelled from "same-hour-yesterday" to "the stored 25 h lag", to match `cardCopy.ts:59`, before or after this commit?
2. Should the 08 `latency_concurrency` caption (`story.yaml:10`, `:250`) drop "near-linear" to match the new title, or keep it because the numbers are linear in c?
3. Should the scoped pytest gate for projects 13 and 15 set `OMP_NUM_THREADS=1` or run 15 in its own process, so the exit 139 stops appearing in future rounds?
