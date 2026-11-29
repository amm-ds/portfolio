# Re-review of the fixed copy: 13 model serving, LightGBM native vs ONNX Runtime (2026-11-28, read-only)

Prior record: 9.0. Last independent review: 8.7. Re-review overall: **8.8** (up 0.1). Sub-scores C 9.0 · L 9.0 · R 8.8 · Q 8.9 · S 8.2 · T 9.0 · V 8.7. Axes: Contents 9.0, Results 8.5, Technologies 8.95, Visualizations 8.7. Arithmetic: 35.15 / 4 = 8.79.

## Fix verification
- C3 line order: landed. `figures.py:34` and `:163` sort levels as integers; `test_concurrency_figures_use_increasing_levels` added; x = [1, 4, 16, 64]. Top margin 140 (`figures.py:79`); latency subtitle breaks and is not clipped.
- "291 MB vs 6,466 MB" → "292 MB vs 1,060 MB": landed (`DESIGN.md:80`), matching `docker_slim.json` (292.4) and the full image (1059.66).
- Threading asymmetry stated as unmeasured, no thread-matched rerun: landed (`DESIGN.md:35-37`, `story.yaml:192-196`, `docs/projects/13-model-serving.md:82-86`, `figures.py:194`). Code agrees: `lgbm.py:25` sets `num_threads: 1`; `service/model.py:64` uses default ONNX options.
- Batch cells send all 60 at once: landed (`DESIGN.md:37-39`, `story.yaml:184-186`, docs:67-70); `bench.py:287-288` uses `asyncio.gather` over k=60.
- Earlier round: "scheduling noise" wording gone; slim image in footprint figure via `analysis.docker_slim`, with a test.

## Verified (from `reports/metrics.json`)
p50 c1 native 1.97 ms, ONNX 2.36 ms; native knee 1,012 req/s at c4; ONNX/native p50 1.2–1.8×; native c4→c16 7.1×; batch-128 28.2k and 40.9k rows/s; ONNX repeat ranges match; slim reduction 3.62×.

## Remaining defects (ranked)
1. Image breakdown does not add up: `docs:87-88` and `story.yaml:397-398` give 145 + 983 + 2 = 1,130 MB against a 1,060 MB total. Cause: mixed units in `dockerbuild.py:84-86` and `:93-95` (`docker image inspect` decimal MB vs `du -sm` MiB). Copy fix: say the parts are measured differently and do not sum.
2. No strongest-practical-baseline or SOTA comparison (Treelite, lleaves, Triton FIL, batching servers). The 2 ms p50 is mostly HTTP and JSON overhead, which the article does not say. Copy fix.
3. Threading confound unmeasured. Settling it needs a thread-matched rerun (new run).
4. Footprint PNG subtitle clipped on the right ("…concurrency 16; the 6"). `figures.py:260` and `:271` lack the line-break fix. The footprint bar chart puts parts and total side by side (`figures.py:227-233`). Code plus re-render, no new run.
5. DVC wiring gap: `report.py:61-62` reads `reports/docker_slim.json` and falls back silently to `{"measured": False}`, but `dvc.yaml:60-66` does not list it and no docker-slim stage exists. `stamp_metrics_meta --check` fails for 13 (expected until restamp).
6. Minor: vague latency title "then climbs past 16 (to 132 ms)" (`figures.py:74-75`); data section Flesch 44.4 vs floor 45; slim row base 145 + venv 149 + models 2 ≈ 296 vs 292 MB (same unit issue as item 1).

## SOTA check (searched 2026-11-28)
- lleaves README (undated): compiled tree runtimes at batch 1 (LightGBM ~52 µs, ONNX ~11 µs, Treelite ~28 µs). The project omits Treelite and does not note that per-row compute is negligible against the HTTP path.
- Hummingbird (arXiv 2010.04804): ONNX-ML fastest at batch 1 but flat with batch size; the project's result runs the other way. Not discussed.
- Microsoft LightGBM inferencing benchmark: includes Treelite; no citable numbers retrieved.

## Gates run by reviewer
`pytest projects/13-model-serving`: 37 passed. `ruff check`: exit 0. `mypy` on src: clean. `lint_story_language.py`: exit 0, one warning (item 6). `stamp_metrics_meta --check`: fails (expected).

## Not run
No `dvc repro`, Docker, or benchmark. Image sizes and latencies checked against committed JSON only. No files edited; nothing committed. README.md unchanged (carries 1,060 / 292 MB, no threading caveats).
