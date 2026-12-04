# Group B result — Projects 13 + 15 (committed-tree re-review)

Date: 2026-12-01 · Scope: `cover-issues-plan.md` Group B (Items 8, 15) · Base: working tree on `main` (`2c23aa20`, including prior `B-keep-result.md` record).
Hard constraints honored: no commits, no pushes, no `dvc.lock` edits, no `_meta` restamps, no `dvc repro`, no `seal_read`, no hosted/paid calls, no benchmarks, no Docker builds, no edits to committed `metrics.json`, `sealed_access.json`, `test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, or `CONSOLIDATED.md`. Owner-decision exclusions (13 stale `dvc.lock` entries, 15 `gap_by_slice` lock) untouched.

---

## Per-item outcomes

### Item 8 (Project 13): Stale `DESIGN.md` (v1 MLP), "bit-for-bit" softening, dead README HTML figure links
- **Status:** **done**
- **Old → New:**
  - `projects/13-model-serving/DESIGN.md:7-32`: updated §1–2 from v1 MLP (`25.43163249606178`, `"native torch"`, `7.2e-07`, `"the absolute term dominates"`) to the committed v2 LightGBM run (`23.7636`, observed `abs_diff = 0.0` inside `reproduction_tolerance = 0.05`; ONNX Runtime vs native LightGBM opset 15, measured `2.65e-4` against limit `6.79e-3`, passing on the `1e-5 × output scale` relative term — not the bare `1e-4` alone — because outputs are in hourly rentals; notes that the prepared-frame checksum is computed in `artifacts.py` and matches 12's contract by inspection, not asserted automatically in the train stage).
  - `projects/13-model-serving/DESIGN.md:61-65`: explicitly labeled the `6.2 GB` venv / `12.8 GB vs 6.5 GB` `COPY --chown` evidence as v1 MLP/torch image evidence, alongside v2's `1,060 MB` full / `292 MB` slim images.
  - `projects/13-model-serving/README.md:4-9` & `docs/projects/13-model-serving.md:22-30`: softened `"bit-for-bit"` / `"bit for bit"` to `"re-derived from its committed v2 recipe (observed MAE diff 0.0 within the 0.05 gate tolerance; frame checksum matches project 12's contract)"`; updated docs GitHub link from `"interactive figures"` to `"figure specs"`.
  - `projects/13-model-serving/README.md:132-140`: replaced all 4 dead gitignored `reports/figures/*.html` links with committed `reports/figures/*.json` specs.
- **Evidence:** Project 13 pytest `43 passed, 10 warnings in 1.33 s`, `ruff check` / `ruff format --check` / `mypy src` exit `0`.

### Item 15 (Project 15): Fluid upper bound "ceiling" qualification, Ren → Jiang citation fix, `gap_by_slice` PNG & docs embed, benchmark-gap limit in docs
- **Status:** **done**
- **Old → New:**
  - **UB ceiling-in-expectation qualification:** updated `projects/15-dynamic-pricing-rl/README.md:74-77`, `projects/15-dynamic-pricing-rl/story.yaml:34, 168`, and `docs/projects/15-dynamic-pricing-rl.md:91-96` to state that `UB` bounds **expected** profit rather than individual stochastic episodes (`B1` exceeds `UB` on `350` of `1,000` stochastic test episodes), so bound share is meaningful only as a ratio of means.
  - **SOTA citation fix (`projects/15-dynamic-pricing-rl/story.yaml:165`):** `"Ren et al., 2024"` → `"Jiang et al., 2024"` for `arXiv:2403.00318`.
  - **`gap_by_slice` docs export & embed:** added `"gap_by_slice"` to `scripts/export_readme_figures.py:65-71`, exported `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png` via `render_png` (visually verified clean), and embedded it in `docs/projects/15-dynamic-pricing-rl.md:89`.
  - **No matched external benchmark limit in docs (`docs/projects/15-dynamic-pricing-rl.md:114-119`):** added the benchmark-gap limit citing Nomura et al. (2025) and Jiang et al. (2024).
- **Evidence:** Project 15 pytest `41 passed, 2 warnings in 11.20 s`, `ruff check` / `ruff format --check` / `mypy src` exit `0`; `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png` visually inspected.

---

## Gate exit codes

| Gate | Exit | Result |
|---|---|---|
| Project 13 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (27 files formatted, 16 source files clean) |
| Project 13 `uv run pytest -q -o addopts=""` | `0` | 43 passed, 10 warnings in 1.33 s |
| Project 15 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (30 files formatted, 18 source files clean) |
| Project 15 `uv run pytest -q -o addopts=""` | `0` | 41 passed, 2 warnings in 11.20 s |
| `uv run ruff check scripts/export_readme_figures.py` / `ruff format --check` | `0` | All checks passed |
| `uv run python scripts/check_docs.py` | `0` | OK |
| `uv run python scripts/check_headline_numbers.py` | `0` | 24 claims checked, 0 findings |
| `uv run python scripts/lint_story_language.py` | `0` | 14 stories — 0 errors, 0 warnings |
| `git diff --check` | `0` | clean |
| Protected files (`dvc.lock`, `13/15 metrics.json`, `sealed_access.json`, `test_episodes.json`, `08/bench_run_repeat.json`) | `0` | 0 modified files (byte-identical) |

## Files touched by Group B

### Edited in this pass (2026-12-01)
- **Project 13:** `projects/13-model-serving/DESIGN.md`, `projects/13-model-serving/README.md`, `docs/projects/13-model-serving.md`.
- **Project 15:** `projects/15-dynamic-pricing-rl/README.md`, `projects/15-dynamic-pricing-rl/story.yaml`, `docs/projects/15-dynamic-pricing-rl.md`, new `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png`.
- **Scripts & review:** `scripts/export_readme_figures.py`, `collaboration/reviews/20261130-committed-rereview/B-result.md`.

### Pre-existing uncommitted working-tree changes in Group B scope
- None (per `B-keep-result.md`, no Project 13 or Project 15 files were modified in the 2026-11-28 keep-closing pass).
