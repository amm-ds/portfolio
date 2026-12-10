# 13 · Model API Serving & Docker Deployment

**Domain:** model serving & deployment ·
**Data:** served LightGBM re-derived from experiment 12's committed v2 recipe (UCI Bike Sharing hourly, sha256-pinned) ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/)

> Project 12's v2 LightGBM (23.7636 test MAE) serves via one FastAPI schema,
> native or ONNX, behind a 1e-4-plus-float32-term parity gate (2.6e-4).
> 1-thread, 5 repeats: 1.7 ms native (1.4 ms ONNX), peak 1,087 req/s, 31k-47k
> rows/s; 1,060 MB / 292 MB.
>
> The gate as it is: 1e-4 rentals plus a float32 term of 1e-5 times the
> largest prediction, limit 6.79e-3. The measured max-abs is 2.6e-4, above the
> bare 1e-4, and would fail without the term.

**TL;DR:** teams asking what serving a selected tabular model actually
looks like — latency percentiles, a throughput knee, batch curves, memory,
image size, and a cost line with its assumptions written down. Three gates
stand before any benchmark number is trusted: the served artifact must be
the selected model (re-derived from the committed v2 recipe; observed MAE diff
`0.0` within the `0.05` gate tolerance, frame checksum matches project 12's
contract), the export must compute the same function as the native model
(parity gate), and the measurement must be paired, warmed, and seeded. The
reusable asset is the protocol; absolute numbers, curve shapes, and paired
deltas are all host-specific observations to re-measure on the target
deployment.

[Case study source and figure specs on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving)

![Per-request latency vs concurrency for both backends on log-log scales — thread-matched (1 thread each), median of 5 repeats; single-request p50 is 1.7 ms native and 1.4 ms ONNX, and the curve bends where shared-CPU saturation is likely, though CPU use was not measured.](../assets/projects/13-model-serving/latency_concurrency_lines.png){ width="100%" }

The study does not import experiment 12 — workspace members are siblings,
not deps — it re-implements the tiny recipe: the same pinned zip, the same
cyclical features and date-aware lags joined on `timestamp - h`, the same
selection rule (15 features, `atemp` kept over `temp` at r = 0.987), the
same seeded Optuna study and final fit, the same seed 42. The re-derived
frame checksum matches experiment 12's dataset contract and the model lands
on the same test MAE digit for digit (23.7636) before anything is exported.
The v2 MLP (27.16) is the cited validation runner-up, not the served model.
The ONNX export (opset 15, dynamic batch) then faces a hard parity gate:
512 seeded probe rows across the legal feature envelope, native vs ONNX
Runtime within 1e-4 max-abs plus a float32 relative term on the raw
prediction — measured at 2.65e-4 rentals, about 26× inside the limit but
above the bare 1e-4, which it would fail without the relative term.

One small FastAPI service serves either backend behind a `--backend
native|onnx` flag — a pydantic request schema mirroring the feature
contract (malformed payloads get the standard 422), `/predict` and
`/predict/batch`, `/health` and `/ready` (readiness flips only after
warm-up rows flow through), a request id on every response, and structured
error envelopes. The hand-written async driver load-tests both backends as
real subprocesses on byte-identical seeded request streams.

## Key results (author run: one laptop, no GPU, one uvicorn worker, thread-matched 1 thread, seed 42)

Median of 5 repeats per cell with repeat spread / 2,000-resample bootstrap 95%
CIs; warm-up excluded; zero errors in every cell. Both backends are pinned to 1
thread (`num_threads=1` native; `intra_op_num_threads=1` and
`inter_op_num_threads=1` ONNX). Latency percentiles, concurrency sweep at 300
requests per cell:

| concurrency | native p50 ms [spread/CI] | native p95 ms [spread/CI] | onnx p50 ms [spread/CI] | onnx p95 ms [spread/CI] | native req/s | onnx req/s |
|---|---|---|---|---|---|---|
| 1 | 1.69 [1.63, 2.03] | 2.19 [2.02, 2.47] | 1.41 [1.40, 1.59] | 1.93 [1.75, 2.02] | 562 | 662 |
| 4 | 3.47 [3.42, 3.77] | 4.41 [4.01, 5.45] | 3.47 [3.28, 3.50] | 4.47 [3.97, 4.56] | 1,087 | 1,083 |
| 16 | 15.68 [12.48, 23.05] | 40.85 [36.83, 73.25] | 11.21 [9.45, 25.39] | 36.62 [24.70, 97.21] | 809 | 1,041 |
| 64 | 47.80 [43.71, 50.61] | 173.08 [167.99, 189.34] | 80.79 [30.59, 90.34] | 294.51 [63.70, 306.13] | 884 | 538 |

![Native LightGBM versus ONNX p50 latency slopes at each measured concurrency (thread-matched, 1 thread each); point labels show ONNX/native p50 ratio.](../assets/projects/13-model-serving/backend_comparison_slope.png){ width="100%" }

Explicit batch endpoint, rows/s at sizes 1/8/32/128. Each cell sends all 60
requests at once (`bench.py:287-288`), so per-request latency includes queueing
under that saturated load. The figure does not separate queueing from
computation or test dynamic request batching:

| batch size | native rows/s | onnx rows/s |
|---|---|---|
| 1 | 785 | 511 |
| 8 | 6,050 | 3,964 |
| 32 | 15,215 | 15,207 |
| 128 | 30,524 | 46,858 |

![Batch throughput and per-request p50 latency for native LightGBM and ONNX at batch sizes 1, 8, 32, and 128.](../assets/projects/13-model-serving/batch_throughput_curve.png){ width="100%" }

Native median throughput peaks near 1,087 req/s at concurrency 4 and is
non-monotone across concurrency (`562 → 1,087 → 809 → 884 req/s`, no clean
single knee); past c=4 the co-located driver likely contends for the same CPU
and repeat spreads widen — high-concurrency cells include contention, not pure
service capacity; CPU use was not measured. Pinning ONNX Runtime to 1 thread
(`intra_op_num_threads=1`, `inter_op_num_threads=1`) eliminates the earlier
default-thread-pool penalty: ONNX now beats native at c=1 (`1.41` vs `1.69 ms`,
non-overlapping spreads), ties at c=4 (`3.47` vs `3.47 ms`), leads median at
c=16 (`11.21` vs `15.68 ms`, overlapping spreads), and trails median at c=64
(`80.79` vs `47.80 ms`, overlapping spread `[30.59, 90.34]` ms). The backend
gaps are host-specific measurements, not a universal capability ranking. The
footprint story is measured, not estimated: fresh-process RSS 213 vs 112 MB
(native vs ONNX), and a 1,060 MB full image (all components measured in decimal
MB: 145 MB base, 1,031 MB venv, 2 MB model). Torch is out of the serving path
entirely; the v1 MLP image measured 6.5 GB with its torch and CUDA stack.
Electricity uses the committed concurrency-16 throughput basis: `~$6.70e-06`
native and `~$5.20e-06` ONNX per 1k predictions at a declared 65 W and $0.30
per kWh. The wattage is an assumption, not a measurement.

![Three honest footprints: fresh-process RSS, the measured 1,060 MB full image beside base, venv and model sizes in decimal MB, the 292 MB ONNX-only slim image, and electricity cost per 1k predictions at the committed concurrency-16 basis.](../assets/projects/13-model-serving/footprint_cost_bars.png){ width="100%" }

## Limits

- Benchmarks ran on one local laptop (single uvicorn worker, no GPU, both backends pinned to 1 thread); throughput is non-monotone across concurrency (peak median at c=4, no clean single knee) and high-concurrency repeat spreads are wide under co-located driver/service contention.
- Latency cells report median, min–max repeat spread, and 2,000-resample 5-repeat bootstrap bands across 5 repeats (`n = 300` requests per cell; backends run sequentially on byte-identical streams, not interleaved); electricity cost uses a declared 65 W / $0.30 per kWh assumption rather than a wall meter.

## Artifacts and reproduction

The full protocol (reproduction gate, 512-row parity probe grid, thread-matched
paired benchmark with warm-up excluded and median-of-5 repeats, fresh-process
RSS probes, multi-stage Docker build with healthcheck-gated readiness),
versions and hardware live in `reports/evaluation_metadata.json`;
per-cell tables and figures in `reports/`. The measured ONNX-only slim image
is 292 MB (3.6× smaller than the full image) and passes its
readiness/prediction smoke; the full image retains both backends. The v1
study (served MLP, 25.4316) is kept under `previous_runs.v1` in
`reports/metrics.json`. Deliberately skipped: TLS/auth, multi-worker
serving, GPU serving.
