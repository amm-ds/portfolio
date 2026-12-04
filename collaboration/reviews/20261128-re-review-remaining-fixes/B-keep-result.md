# Group B keep-closing result — project 13 only

Scope: the eight ranked gaps in `collaboration/reviews/20261128-post-wave-rereview/keep-closing-gaps-plan.md`, checked against the current tree. Project 15 was excluded as instructed. Summary: **6 skipped (closed in wave), 0 fixed now, 2 blocked (owner-only decisions)**.

## Per-item result

1. **Blocked (owner decision; intentionally untouched) — stale `dvc.lock`.** The lock still records the old `champion_expected_test_mae: 25.43163249606178` and `onnx_opset: 17` at `projects/13-model-serving/dvc.lock:18,37`. No lock or `_meta` edit was made and no DVC mutation was run. SHA-256 remains `ffb16abf00e7911fab40cb9560f213643c5d9c38e6341b7163a8dbad86f0347b`, matching the prior group-B result.
2. **Skipped (closed in wave) — additive image-breakdown wording.** `projects/13-model-serving/story.yaml:222-224` now says the 145 MB base, 983 MiB venv, and 2 MiB model use different units and do not sum to the 1,060 MB total; `:228-232` describes the slim image and its 149 MiB venv separately. The concept text at `:396-397` and caption at `:408-410` refer to recorded/mixed units rather than an additive split. `docs/projects/13-model-serving.md:88-90,97` has the same non-additive wording.
3. **Skipped (closed in wave) — stale generated reports / false sum.** `src/model_serving/report.py:214-224` centralizes `_image_parts`, and both the footprint table (`:239-243`) and Docker prose (`:311-316`) use it. Generated `reports/results.md:44,48` and `reports/report.html:33` contain `base 145 MB; venv 983 MiB; model 2.0 MiB (mixed units, not additive)`. The generated report includes the current footprint and latency figures at `report.html:37-38`; searches found no `scheduling noise`, old `venv is the weight`, or `145 + 983` text. Nothing was regenerated in this pass because the outputs are current.
4. **Skipped (closed in wave) — latent unit bug and missing report dependency.** `src/model_serving/dockerbuild.py:91-109` converts `du -sk` to decimal MB and emits `size_unit: MB`. Legacy versus decimal-MB branches are implemented in `src/model_serving/figures.py:213-215,282-294` and `src/model_serving/report.py:214-224`, with coverage in `tests/test_dockerbuild.py:31-34`, `tests/test_figures.py:69-78`, and `tests/test_report.py:14-28`. `dvc.yaml:67` includes `reports/docker_slim.json` in report deps.
5. **Skipped (closed in wave) — missing SOTA/baseline context.** `projects/13-model-serving/story.yaml:305-314` now cites the lleaves README's LightGBM/ONNX Runtime/Treelite/lleaves batch-1 measurements, names Treelite/lleaves and Triton FIL CPU serving with dynamic batching, and states that the ~2 ms p50 is mostly HTTP/JSON/uvicorn overhead. It explicitly says the components were not profiled and none of the external alternatives was benchmarked locally.
6. **Skipped (closed in wave) — overclaims and data-section readability.** `story.yaml:178-185` gives measured 66×/107× batch growth rather than claiming linearity; `:187-195` limits the native lead to medians, discloses the c=1 repeat-range overlap, and says ONNX leads the three largest batch cells; `:209` labels CPU contention as unmeasured. Captions at `:401-407` preserve those caveats. `docs/projects/13-model-serving.md:31,79-86` says saturation/contention is likely and CPU use was not measured. The shortened data section is at `story.yaml:61-85`; `lint_story_language.py` reported no project-13 warning.
7. **Skipped (closed in wave) — latency chart readability.** `src/model_serving/figures.py:70-87` uses a native-specific p95 title, sorted x levels with explicit ticks, and a log y-axis with millisecond labels. `tests/test_figures.py:89-96` asserts the title, `[1, 4, 16, 64]` ticks, and log y-axis. The current owned `docs/assets/projects/13-model-serving/latency_concurrency_lines.png` was visually inspected: the title is unclipped, x ticks are 1/4/16/64, and the 2–5 ms region is legible. No figure changes were needed.
8. **Blocked (Part B new run; not started) — thread-matched rerun.** `story.yaml:192-195` still accurately discloses the threading asymmetry and states that no thread-matched rerun exists. No benchmark or other new run was performed.

## Gates and exit codes

Run from `projects/13-model-serving` unless noted:

- `uv run pytest -q -o addopts=""` → **0**, **43 passed**, 10 warnings in 1.56 s.
- `uv run ruff check src tests` → **0**, all checks passed.
- `uv run ruff format --check src tests` → **0**, 27 files already formatted.
- `uv run mypy src` → **0**, no issues in 16 source files.
- Repo root: `uv run python scripts/check_figure_axes.py` → **0**, 161 figures, one existing over-wide-window warning for project 04's `llm_cascade_comparison.json` (outside this group's ownership).
- Repo root: `uv run python scripts/check_figure_budget.py` → **0**, no figures over the 500 KiB warning line.
- Additional readability verification from repo root: `uv run python scripts/lint_story_language.py` → **0**, 14 stories, zero errors and one warning for project 03 only.
- `git diff --name-only -- '**/dvc.lock'` → **0**, no paths.

## Changes and constraints

- No project source, copy, metric, generated report, figure, PNG, or lock changes were necessary in this pass. The only file written is `collaboration/reviews/20261128-re-review-remaining-fixes/B-keep-result.md`.
- No `OPEN_QUESTIONS.md` was created: items 1 and 8 were already explicitly assigned to the owner/Part B and were skipped without attempting the prohibited work.
- No git mutations, `dvc repro`, DVC lock edits, `_meta` restamps, seal reads, hosted/paid calls, benchmarks, central generators, or grades-report edits. No protected metric/sealed/RL artifacts or project 08 files were touched.
