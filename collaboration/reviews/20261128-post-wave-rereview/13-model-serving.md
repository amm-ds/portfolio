# Post-wave re-review: 13 model serving, LightGBM native vs ONNX Runtime (2026-11-29, read-only)

Project: 13-model-serving. Working tree reviewed after the wave, with changes not yet committed.
Prior grade: 8.8 (re-review 2026-11-28). Record: 9.0.

Sub-scores: C 8.9 · L 8.8 · R 8.8 · Q 8.5 · S 8.2 · T 9.0 · V 8.8
Axes: Contents 8.85 · Results 8.5 · Technologies 8.75 · Visualizations 8.8
Overall: (8.85 + 8.5 + 8.75 + 8.8) / 4 = 34.9 / 4 = 8.725, rounded down at the midpoint to **8.7**.
Verdict vs prior: down 0.1. The wave fixed the figures. The drop comes from a gap the last review missed: `dvc.lock` is still the v1 (MLP) lock. Report artifacts that the build should regenerate are also stale.

## Wave fixes checked
- `figures.py:34` and `:163` now sort levels, and a test covers it. The latency PNG shows x = 1, 4, 16, 64. The subtitle wraps onto three lines and is not clipped.
- The footprint figure works. Its subtitle has three explicit line breaks and is not clipped in the PNG. The ONNX-only slim bar (292 MB) is present. The axis reads "mixed MB/MiB". The note says the parts do not sum to the total.
- `dockerbuild.py:96-102` changes `du -sm` (MiB) to `du -sk` × 1024 / 1e6, which gives decimal MB. `tests/test_dockerbuild.py` covers the change. `image_size_mb` is already decimal. The change is correct for future runs.
- DESIGN.md now gives 292 vs 1,060 MB and explains the mixed units. The threading caveat and the batch-saturation caveat appear in DESIGN, story and docs.

## Why each sub-score is below 9.0
- **C 8.9:** The data and image text still presents 145 + 983 + 2 MB as a breakdown of 1,060 MB, which the figure now says does not add up. There is no SOTA or baseline section.
- **L 8.8:** It says throughput is "roughly linear" when native batch-128 throughput is 66× batch-1 for 128× the rows. It says "Native leads every concurrency cell" when the c=1 repeat ranges overlap. The docs caption states CPU saturation as fact. The data section's Flesch score is 44.4, below the floor of 45.
- **R 8.8:** All headline numbers recompute exactly. The c=1 lead is within repeat noise but is reported as a lead. `results.md` shows the image parts as a sum.
- **Q 8.5:** `dvc.lock` is the 2026-11-04 v1 lock (`champion_expected_test_mae: 25.43`, `onnx_opset: 17`). `dvc status` reports train, benchmark, docker and report as changed, including their outputs. `report.html` was not regenerated. The figure code hardcodes "MiB", which will be wrong after the next docker run. The report stage does not depend on `docker_slim.json`. `stamp --check` fails.
- **S 8.2:** There is no comparison with compiled tree runtimes (Treelite, lleaves) or tree servers (Triton FIL). The article also does not say that the 2 ms p50 is mostly HTTP, JSON and event-loop overhead, not model compute.
- **V 8.8:** The latency chart uses a linear y-axis and a log x-axis with cluttered minor tick labels. The key 2–4 ms result sits flat near zero. The title "climbs past 16 (to 132 ms)" is vague and mixes backends. The footprint chart puts slim's total next to full's parts, with no bar for full's total.

## Remaining gaps to 9.0 (ranked)
1. **Stale `dvc.lock`.** In `projects/13-model-serving/dvc.lock:18` and `:37`, `dvc status` shows every stage changed. Fix: the owner runs `dvc commit` in the project (no rerun) so the lock records the v2 params, deps and outputs. Then confirm `dvc status` is clean except for intended changes. Then run `stamp_metrics_meta.py` after the commit.
2. **Image breakdown still read as additive.** Locations: `story.yaml:223-224`, `story.yaml:229` ("149 MB venv"), `docs/projects/13-model-serving.md:87-88`, `story.yaml:385` and caption `story.yaml:397-399` ("split into base, venv, and model"). Fix (copy only): "The full image measures 1,060 MB. Its parts were measured with different tools and units (base 145 MB; venv 983 MiB; model 2 MiB), so they do not sum to the total." Change the caption to "beside base, venv and model sizes measured in mixed units".
3. **Generated reports are stale or show a false sum.** `reports/report.html` still holds the old footprint figure ("the venv is the weight", no slim bar) and the "scheduling noise" slope text. `report.py:229` and `:303` print "base 145 + venv 983 + model 2.0". Fix: change both strings to "base X MB; venv Y; model Z (mixed units, not additive)". Then rerun only `python -m model_serving.cli report`. This needs no benchmark and no docker.
4. **Latent unit bug.** `figures.py:263` and `:274-277` hardcode "MiB" and "parts do not sum". Once `dockerbuild.py`'s decimal-MB fix runs, this text will be wrong. Fix: have `image_footprint` write `"size_unit": "MB"`. In `figures.py` and `report.py`, use the mixed-unit wording only when that key is absent, which is the case for the committed v1 record. Add a test for each branch. Also add `reports/docker_slim.json` to the `report` deps at `dvc.yaml:58-66`, because `report.py:61-62` reads it.
5. **No SOTA or baseline section.** Fix (copy only): add a paragraph to the results or limits section of `story.yaml`. It should say that compiled tree runtimes report single-row compute in tens of microseconds, for example the lleaves README benchmark: LightGBM about 52 µs, ONNX Runtime 11 µs, Treelite 28 µs, lleaves 9.6 µs on an i7-4770. The project's 2 ms p50 is therefore dominated by HTTP, JSON and the uvicorn event loop, so the backend gap here is not a model-compute ranking. The paragraph should also name Triton's FIL backend, which offers CPU tree serving with dynamic batching, as the production alternative not tested here.
6. **Overclaims in the copy.**
   - At `story.yaml:182-183`, "Throughput grows roughly linearly" should become "Throughput rises with batch size (native 66×, ONNX 107× from size 1 to 128)".
   - At `story.yaml:190` and `:396`, "Native leads every concurrency cell" should become "Native leads every cell on the median; at c=1 the ONNX repeat range (1.5–3.5 ms) overlaps native (2.0–2.2 ms)".
   - At `story.yaml:191`, "ONNX leads the two largest batch cells" should become "the three largest", since b8 is 4,432 vs 3,975.
   - At `docs/projects/13-model-serving.md:31`, "the curve bends where one shared CPU saturates" should become "likely saturates (a hypothesis; CPU use was not measured)".
   - The `story.yaml:61-66` data section needs shorter sentences to clear Flesch 45.
7. **Latency chart readability.** At `figures.py:81`, set `tickvals=[1,4,16,64]` and use a log y-axis (or add a p50 inset), so the 2–4 ms cells are visible. At `figures.py:74-75`, change the title to state one backend, for example "Native p95 stays under 5 ms to c=4, then reaches 74 ms at c=16". Re-render the PNG from the committed metrics.
8. **Out of reach without a new run:** a thread-matched rerun to measure the threading confound. The owner would need to fund it.

## Claims verified against committed metrics
All of these match: native p50 at c=1 of 1.97 ms and ONNX 2.36 ms; native knee 1,012 req/s at c=4; ONNX/native p50 ratio 1.20–1.84×; native c4→c16 rise of 7.1×; batch-128 throughput of 28,223 and 40,872 rows/s, a 1.448× spread (the "45%"); cost of 1.157e-5 and 1.709e-5 USD (65 W, 468 and 317 req/s, $0.30/kWh, recomputed); 4,320 requests per backend (4 × 3 × 300 + 4 × 3 × 60); parity 2.65e-4 against a limit of 6.79e-3 (25.7×, "about 26×"); slim reduction 1059.66 / 292.42 = 3.62×.

## Unverified or contradicted
- `story.yaml:223` and `docs:88`: "983 MB venv" is MiB, and the parts do not sum. Contradicted by `docker_run.json` and by the figure.
- `story.yaml:191` "two largest batch cells": ONNX also leads b8.
- `reports/report.html` and `results.md:44,48`: out of date or presented as an additive sum.

## SOTA check (searched 2026-11-29)
- lleaves README and PyPI page, https://github.com/siboehm/lleaves and https://pypi.org/project/lleaves/ (undated author benchmark): single-row compute is 10–50 µs. The project omits compiled runtimes and does not say that model compute is about 1–2% of its 2 ms p50.
- Microsoft LightGBM inferencing benchmark, https://microsoft.github.io/lightgbm-benchmark/results/inferencing/, compares LightGBM, ONNX and Treelite. The project does not cite it.
- Triton FIL backend docs, https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/fil_backend/docs/model_config.html: CPU instances, LightGBM text format, dynamic batching, single-precision note. The project names the absence of dynamic batching but not Triton FIL as the practical baseline.

## Tests and gates run
- `uv run --python 3.12.9 pytest projects/13-model-serving -q`: 39 passed, exit 0.
- `ruff check` and `ruff format --check`: clean.
- `mypy projects/13-model-serving/src`: no issues.
- `scripts/lint_story_language.py`: exit 0, with 0 errors and one warning for 13 (data section Flesch 44.4).
- `scripts/stamp_metrics_meta.py --check`: fails for 13, as expected until the owner restamps.
- `dvc status` (read-only): all four stages changed, because the lock is from v1.

## Stop conditions
No dvc repro, docker, benchmark, seal_read, or hosted or paid calls were run. Image sizes were checked against committed JSON only. No project files were edited. This report is the only file written.
