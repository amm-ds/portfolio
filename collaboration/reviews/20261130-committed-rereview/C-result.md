# Group C result — Projects 03 + 04 (committed-tree re-review)

Date: 2026-12-01 · Scope: `cover-issues-plan.md` Group C (Items 3, 17, 18) · Base: working tree on `main` (`2c23aa20`, including prior `C-keep-result.md` edits).
Hard constraints honored: no commits, no pushes, no `dvc.lock` edits, no `_meta` restamps, no `dvc repro`, no `seal_read`, no hosted/paid calls, no benchmarks, no edits to committed `metrics.json`, `nab_sweep.json`, `llm_cascade.json`, `sealed_access.json`, `test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, or `CONSOLIDATED.md`. Owner-decision exclusions (03 NAB stage lock, 04 `dvc dag` overlap exit 255) untouched.

---

## Per-item outcomes

### Item 3 (Project 04 — BLOCKING): `tests/test_evaluate.py:185` reads gitignored `reports/hpo_seeds.json`
- **Status:** **done**
- **Old → New:**
  - `projects/04-nlp-classification/tests/test_evaluate.py:185-193`: unconditionally read gitignored `reports/hpo_seeds.json` (failing with `FileNotFoundError` on a clean checkout) → reads `reports/hpo_seeds.json` when present locally, and falls back to the new committed `reports/hpo_selection_summary.json` (`hpo_seeds.std`), so the seed-noise assertion still runs and passes on a clean checkout.
- **Evidence:** Project 04 pytest `94 passed in 25.64s`.

### Item 17 (Project 03): Paired series bootstrap for ensemble claim, ensemble figure, dead README HTML links, NAB prevalence floor
- **Status:** **done**
- **Old → New:**
  - **Paired series bootstrap (`src/anomaly_detection/nab_page_analysis.py:118-221`, new `reports/nab_ensemble_bootstrap.json`):** deterministic paired series-level nonparametric bootstrap (`2,000` resamples, seed `42`) over `streams.budgeted` in committed `reports/nab_sweep.json` (`ensemble+rolling` minus `isolation_forest+rolling`):
    - `delta_pages_12_series`: **`-31` pages** (`66 → 35`), 95% CI **`[-72, -5]`** (excludes zero).
    - `delta_range_f1_12_series`: **`+0.146`** (`0.388 → 0.533`), 95% CI **`[+0.009, +0.291]`** (excludes zero).
    - `delta_range_f1_9_scored_series`: **`+0.194`** (`0.517 → 0.711`), 95% CI **`[+0.002, +0.377]`** (excludes zero).
    - Verified by new `test_committed_ensemble_bootstrap_reproduces` in `tests/test_nab_page_analysis.py`.
    - Cited in `projects/03-anomaly-detection/README.md:114-119`, `story.yaml:161`, and `docs/projects/03-anomaly-detection.md:99`.
  - **Ensemble figure:** `reports/figures/nab_page_shares.json` already present in working tree from `C-keep-result.md`.
  - **Dead README HTML links & missing figure entries (`projects/03-anomaly-detection/README.md:187-202`):** replaced all 6 gitignored `reports/figures/*.html` links with committed `reports/figures/*.json` specs, and added `nab_page_shares.json` and `nab_tune_surface.json`. Updated `docs/projects/03-anomaly-detection.md:99-104` to list `nab_ensemble_bootstrap.json`, `nab_page_analysis.json`, and `nab_refinement.json`, and point to committed Plotly JSON specs.
  - **NAB prevalence floor:** added `"against a test-span prevalence floor of ≈0.23"` next to `PR-AUC 0.527` in `story.yaml:157` and `docs/projects/03-anomaly-detection.md:99`.
- **Evidence:** Project 03 pytest `126 passed in 16.11s`, `ruff check` / `ruff format --check` / `mypy` exit `0`.

### Item 18 (Project 04): Unbacked `24→15→14` DESIGN.md citation, HPO CI / seed std / ECE/T sources, dead README HTML links
- **Status:** **done**
- **Old → New:**
  - **Committed HPO selection + seed summary (`reports/hpo_selection_summary.json`, non-gitignored):** preserves the exact bounded HPO selection paired bootstrap (`delta_f1_macro = 0.007312`, 95% CI `[-0.004785, +0.020433]`, `inconclusive: true`) and 3-seed HPO summary (`mean = 0.891034`, `std = 0.004242`) from local `selection.json` / `hpo_seeds.json` without editing `.gitignore` or running new training.
  - **`story.yaml:406-412`:** replaced the unbacked `24/250 → 15/250 → 14/250` `DESIGN.md` citation with the committed confusion-matrix comparison: bounded tuned `25/250` (`reports/figures/confusion_matrix_selected.json`) → full-data 120k `14/250` (`reports/figures/confusion_matrix_full_data.json`).
  - **`story.yaml:331`:** explicitly labeled `ECE 0.0360 → 0.0227` as prose-recorded in `DESIGN.md` (no standalone committed calibration JSON).
  - **`projects/04-nlp-classification/README.md:426-439`:** replaced all 7 gitignored `reports/figures/*.html` links with committed `reports/figures/*.json` specs and added `confusion_matrix_full_data.json` and `llm_cascade_comparison.json`.
- **Evidence:** Project 04 pytest `94 passed in 25.64s`, `ruff check` / `ruff format --check` / `mypy` exit `0`.

---

## Gate exit codes

| Gate | Exit | Result |
|---|---|---|
| Project 03 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (41 files formatted, 21 source files clean) |
| Project 03 `uv run pytest -q -o addopts=""` | `0` | 126 passed, 1 warning in 16.11 s |
| Project 04 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (29 files formatted, 14 source files clean) |
| Project 04 `uv run pytest -q -o addopts=""` | `0` | 94 passed, 3 warnings in 25.64 s |
| `uv run python scripts/lint_story_language.py` | `0` | 14 stories — 0 errors, 0 warnings |
| `uv run python scripts/check_headline_numbers.py` | `0` | 24 claims checked, 0 findings |
| `uv run python scripts/check_docs.py` | `0` | OK |
| `git diff --check` | `0` | clean |
| Protected files (`dvc.lock`, `03/04 metrics.json`, `nab_sweep.json`, `llm_cascade.json`, `sealed_access.json`, `test_episodes.json`, `08/bench_run_repeat.json`) | `0` | 0 modified files (byte-identical) |

## Files touched by Group C

### Edited in this pass (2026-12-01)
- **Project 03:** `README.md`, `story.yaml`, `src/anomaly_detection/nab_page_analysis.py`, `tests/test_nab_page_analysis.py`, new `reports/nab_ensemble_bootstrap.json`, `docs/projects/03-anomaly-detection.md`.
- **Project 04:** `README.md`, `story.yaml`, `tests/test_evaluate.py`, new `reports/hpo_selection_summary.json`.
- **Review:** `collaboration/reviews/20261130-committed-rereview/C-result.md`.

### Pre-existing uncommitted working-tree changes in Group C scope (from 2026-11-28 `C-keep-result.md`, predating this pass)
- **Project 03:** `dvc.yaml` (5 NAB stage declarations, no lock edits), `src/anomaly_detection/cli.py`, `tests/test_cli.py`, `reports/figures/nab_page_shares.json`.
- **Project 04:** `src/nlp_classification/{cli.py,llm_cascade.py}`, `tests/test_llm_cascade.py`, `reports/figures/confusion_matrix_full_data.json`, `docs/projects/04-nlp-classification.md`, `docs/assets/projects/04-nlp-classification/{confusion_matrix_full_data,llm_cascade_comparison,scale_ladder}.png`.

---

## Gap close (ECE, T)

- **Why option 2 (remove unbacked figures from copy):** Neither `T = 0.927` nor `ECE 0.0360 → 0.0227` exists in any committed JSON or logits artifact (deriving them would require running PyTorch inference on `distilbert_tuned.pt`, which is disallowed).
- **Files changed (Project 04 only; Project 03 `dvc.yaml` untouched):**
  - `projects/04-nlp-classification/story.yaml:154-160, 210-213, 331-334, 448-451`: removed `0.0360`, `0.0227`, `T=0.927`, and the `"prose-recorded in DESIGN.md"` label; stated that post-hoc temperature scaling is implemented (`calibrate.py`), that neither fitted `T` nor before/after test ECE is recorded in committed artifacts (so no calibration gain is claimed), and that the cascade gate uses raw softmax probabilities.
  - `projects/04-nlp-classification/README.md:258-266`: removed `T = 0.927` and the calibration-gain claim; stated that neither fitted `T` nor test ECE is recorded in committed artifacts and pointed HPO seeds to committed `reports/hpo_selection_summary.json`.
- **Verification (all exit `0`):**
  - `cd projects/04-nlp-classification && uv run pytest -q -o addopts=""`: `94 passed, 3 warnings in 26.09 s` (exit `0`)
  - `uv run ruff check src tests` / `uv run ruff format --check src tests` / `uv run mypy src` (Project 04): exit `0` (`29 files formatted`, `14 source files clean`)
  - `uv run python scripts/check_headline_numbers.py`: exit `0` (`24 claims checked, 0 findings`)
  - `uv run python scripts/check_docs.py`: exit `0` (`check-docs: OK`)
  - `uv run python scripts/lint_story_language.py`: exit `0` (`14 stories — 0 errors, 0 warnings`)
  - `git diff --check`: exit `0`
  - `grep -rnE "0\.0360|0\.0227|0\.927|prose-recorded"` across `projects/04-nlp-classification/{story.yaml,README.md}` and `docs/projects/04-nlp-classification.md`: `0` matches.
