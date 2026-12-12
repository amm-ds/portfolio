# 13 · Model API Serving & Docker Deployment

**Domain:** model serving & deployment ·
**Data:** served LightGBM re-derived from experiment 12's committed v2 recipe (UCI Bike Sharing hourly, sha256-pinned) ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/)

> I turned project 12's bike-demand model (LightGBM, test MAE 23.76) into a FastAPI service. It reproduces exactly, and its ONNX export matches within float32 rounding. One request takes 1.7 ms native, 1.4 ms ONNX; the ONNX-only image is 292 MB, down from 1,060 MB.
>
> The gate as it is: 1e-4 rentals plus a float32 term of 1e-5 times the
> largest prediction, limit 6.79e-3. The measured max-abs is 2.6e-4, above the
> bare 1e-4, and would fail without the term.

[Case study source and figure specs on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/13-model-serving)

When I turned project 12's bike-rental forecaster into a web service, I
expected the model to be the slow part. Published benchmarks time one LightGBM
prediction at tens of microseconds, yet my service takes about 2 ms to answer a
single request. The model, it seems, is the cheap part (not profiled, see
Limits).

I rebuilt the model from its recipe, exported a copy to ONNX, a portable model
format, and served both behind one FastAPI service. Nothing was timed until two
gates passed: the rebuild had to reproduce the original test error exactly, and
the export had to match the original's predictions. Then a paired, warmed,
seeded load test measured both backends on the same request bytes. The reusable
asset is that procedure; the absolute numbers, curve shapes and paired deltas
are one laptop's observations, to re-measure on the target deployment.

The latency chart is the headline: both backends answer a single request in
under 2 ms, and latency climbs with concurrency once the driver and the service
share the processor.

![Per-request latency vs concurrency for both backends on log-log scales — thread-matched (1 thread each), median of 5 repeats; single-request p50 is 1.7 ms native and 1.4 ms ONNX, and the curve bends where shared-CPU saturation is likely, though CPU use was not measured.](../assets/projects/13-model-serving/latency_concurrency_lines.png){ width="100%" }

## How the served model is rebuilt and checked

The study does not import experiment 12, because workspace members are
siblings, not dependencies. It re-implements the small recipe instead: the same
pinned zip, the same cyclical features and date-aware lags joined on
`timestamp - h`, the same selection rule (15 features, `atemp` kept over `temp`
at r = 0.987), the same seeded Optuna study and final fit, and the same seed 42.
The rebuilt frame checksum matches experiment 12's dataset contract, and the
model lands on the same test MAE digit for digit (23.7636, observed difference
0.0 within the 0.0001 reproduction tolerance) before anything is exported. That
is 49.2 rentals an hour better than the 72.98 seasonal-naive floor. Project 12
chose this model after fixing two bugs in its first version, position-shifted
lags and a pruning rule that dropped `atemp`; the v2 MLP (27.16) is the cited
validation runner-up, not the served model.

The ONNX export (opset 15, dynamic batch) then faces a hard parity gate: 512
seeded probe rows across the legal feature envelope, native vs ONNX Runtime
within 1e-4 max-abs plus a float32 relative term on the raw prediction. The
measured gap is 2.65e-4 rentals, about 26× inside the limit but above the bare
1e-4, which it would fail without the relative term. ONNX keeps the tree
ensemble in float32, so rounding grows with the size of the prediction.

One small FastAPI service serves either backend behind a `--backend
native|onnx` flag: a pydantic request schema mirroring the feature contract,
`/predict` and `/predict/batch`, `/health` and `/ready` (readiness flips only
after warm-up rows flow through), a request id on every response, and
structured error envelopes. The container smoke test sends a clear midnight
hour on a non-working day (100 rentals in the previous hour) and the ONNX
backend answers 94.2 rentals. A body with `atemp` set to 1.5, a missing field,
a wrong type or a weather code of 0 gets the standard 422 with the failing
fields. The hand-written async driver load-tests both backends as real
subprocesses on byte-identical seeded request streams.

## Key results (my run: one laptop, no GPU, one uvicorn worker, thread-matched 1 thread, seed 42)

Both gates passed, and the service is fast. With one client, a single request
takes 1.7 ms at the median with native LightGBM (repeat spread 1.63 to
2.03 ms) and 1.4 ms with ONNX. Published compiled-tree benchmarks put a single
LightGBM prediction at tens of microseconds on a different processor, so most
of the 1.7 ms is likely HTTP, JSON and event-loop overhead; the components were
not profiled. Throughput peaks near 1,087 requests a second with four clients
and has no clean knee, neither backend wins everywhere, and the ONNX-only image
is 292 MB.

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

The paired chart shows that neither backend wins everywhere: ONNX is faster at
one client, ties at four, and the higher-concurrency gaps sit inside wide,
overlapping spreads.

![Native LightGBM versus ONNX p50 latency slopes at each measured concurrency (thread-matched, 1 thread each); point labels show ONNX/native p50 ratio.](../assets/projects/13-model-serving/backend_comparison_slope.png){ width="100%" }

Explicit batch endpoint, rows/s at sizes 1/8/32/128. Each cell sends all 60
requests at once, so per-request latency includes queueing under that saturated
load. The figure does not separate queueing from computation or test dynamic
request batching:

| batch size | native rows/s | onnx rows/s |
|---|---|---|
| 1 | 785 | 511 |
| 8 | 6,050 | 3,964 |
| 32 | 15,215 | 15,207 |
| 128 | 30,524 | 46,858 |

The batch chart shows throughput rising with batch size for both backends,
with ONNX ahead at the largest batch.

![Batch throughput and per-request p50 latency for native LightGBM and ONNX at batch sizes 1, 8, 32, and 128.](../assets/projects/13-model-serving/batch_throughput_curve.png){ width="100%" }

Native median throughput peaks near 1,087 req/s at concurrency 4 and is
non-monotone across concurrency (`562 → 1,087 → 809 → 884 req/s`, no clean
single knee); past c=4 the co-located driver likely contends for the same CPU
and repeat spreads widen, so high-concurrency cells include contention, not pure
service capacity; CPU use was not measured. With both backends pinned to 1
thread, ONNX beats native at c=1 (`1.41` vs `1.69 ms`, non-overlapping
spreads), ties at c=4 (`3.47` vs `3.47 ms`), leads median at c=16 (`11.21` vs
`15.68 ms`, overlapping spreads), and trails median at c=64 (`80.79` vs
`47.80 ms`, overlapping spread `[30.59, 90.34]` ms). The backend gaps are
host-specific measurements, not a universal capability ranking.

The footprint is measured, not estimated: fresh-process RSS 213 vs 112 MB
(native vs ONNX), and a 1,060 MB full image (decimal MB: 145 MB base,
1,030 MB venv, 1.2 MB model). PyTorch is out of the serving path entirely;
the v1 MLP image measured 6.5 GB with its torch and CUDA stack (see
Development history). The ONNX-only image is 292 MB, 3.6× smaller, and passes
its readiness and prediction smoke. Electricity uses the committed
concurrency-16 throughput basis: `~$6.70e-06` native and `~$5.20e-06` ONNX per
1k predictions at a declared 65 W and $0.30 per kWh. The wattage is an
assumption, not a measurement.

The footprint chart sets the three costs side by side: memory per process, image
size by component, and electricity per thousand predictions.

![Three honest footprints: fresh-process RSS, the measured 1,060 MB full image beside base, venv and model sizes in decimal MB, the 292 MB ONNX-only slim image, and electricity cost per 1k predictions at the committed concurrency-16 basis.](../assets/projects/13-model-serving/footprint_cost_bars.png){ width="100%" }

## Limits

- Benchmarks ran on one local laptop (single uvicorn worker, no GPU, both backends pinned to 1 thread); throughput is non-monotone across concurrency (peak median at c=4, no clean single knee) and high-concurrency repeat spreads are wide under co-located driver/service contention. Localhost latency has no network term, and CPU use was not measured.
- Latency cells report median, min–max repeat spread, and 2,000-resample 5-repeat bootstrap bands across 5 repeats (`n = 300` requests per cell; backends run sequentially on byte-identical streams, not interleaved); electricity cost uses a declared 65 W / $0.30 per kWh assumption rather than a wall meter.
- Where the ~2 ms goes is not measured: the external compiled-tree numbers (the [lleaves README benchmark](https://github.com/siboehm/lleaves#benchmarks), on a different CPU) are context, not a matched benchmark, and the split between tree compute and web overhead is a hypothesis.
- Batch cells send all 60 requests at once, so batch latency includes queueing; the service has no dynamic request batching.
- Fresh-process RSS is the steady state after warm-up, not a peak under load; the image size is the uncompressed on-disk total. The full image keeps the training stack because it doubles as the rebuild environment.
- Not built: TLS, authentication, multi-worker or multi-replica serving, GPU serving.

## Development history

The numbers in this section come from superseded runs: an earlier served model
and an earlier benchmark configuration. Their models, threading and repeat
counts differ from the final results above, so do not combine them with those
results.

- **The v1 study (served MLP).** Before project 12 fixed its lag and pruning
  bugs, this project served project 12's v1 MLP (test MAE 25.4316, reproduced
  within a 0.05 tolerance), with native PyTorch against ONNX parity of 7.2e-07
  in standardized output units. Its full image measured 6.5 GB with the torch
  and CUDA stack (12.8 GB before `COPY --chown` replaced a later `chown -R`), and
  its ONNX-only image 291 MB. Single-request p50 was 1.63 ms native and
  1.58 ms ONNX, with concurrency-4 throughput of 933 and 970 req/s. The v1
  record is in `DESIGN.md` and in the git history of `reports/metrics.json`
  (`previous_runs.v1`, removed in commit `05ad899c`).
- **Unmatched threading.** An earlier run of the v2 benchmark pinned native
  LightGBM to one thread while ONNX Runtime used its default thread pool, with
  the median of 3 repeats. Pinning ONNX Runtime to 1 thread
  (`intra_op_num_threads=1`, `inter_op_num_threads=1`) eliminated the earlier
  default-thread-pool penalty on ONNX; the thread-matched 5-repeat rerun
  replaced that run, and none of its numbers are quoted here.

## Artifacts and reproduction

The full protocol (reproduction gate, 512-row parity probe grid, thread-matched
paired benchmark with warm-up excluded and median-of-5 repeats, fresh-process
RSS probes, multi-stage Docker build with healthcheck-gated readiness),
versions and hardware live in `reports/evaluation_metadata.json`;
per-cell tables and figures in `reports/`. The batch cells' send-all-at-once
behaviour is in `bench.py:287-288`. The smoke request is `SMOKE_ROW` in
`src/model_serving/service/smoke.py`, and its response is recorded in
`reports/docker_run.json`; the 422 cases are in `tests/test_schemas.py`. The
measured ONNX-only slim image is 292 MB (3.6× smaller than the full image) and
passes its readiness/prediction smoke, recorded in `reports/docker_slim.json`;
the full image retains both backends. Deliberately skipped: TLS/auth,
multi-worker serving, GPU serving.
