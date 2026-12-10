# 13 — Model API Serving & Docker Deployment (served LightGBM, UCI Bike Sharing)

## Protocol

Served-model re-derivation: experiment 12's committed v2 recipe (same sha256-pinned UCI hour.csv, same v2 feature contract — timestamp lags, keep-higher-MI pruning —, same seeded LightGBM HPO + final fit, seed 42), scored once on the frozen 8-week test window; reproduction gate |ΔMAE| ≤ params reproduction_tolerance. Serving: native LightGBM vs ONNX Runtime behind one FastAPI service, warmed at startup; parity gate on a seeded probe grid (max-abs on the raw prediction, plus a float32 relative term) before any serving stage may run. Benchmark: real subprocess service per backend (thread-matched: 1 thread native LightGBM and 1 intra/inter-op thread ONNX Runtime), warm-up excluded, ~300 requests per concurrency cell (1/4/16/64), median of 5 repeats with repeat spread and 2,000-resample 5-repeat bootstrap bands, batch sizes 1/8/32/128, fresh-process RSS probes, byte-identical seeded payload streams (backends run sequentially, not interleaved). Docker: multi-stage build from the repo-root context, model baked in, image size + layer breakdown measured with the daemon, compose smoke against /health /ready /predict.

## Served model + gates

- Reproduction: derived test MAE 23.7636 vs committed 23.7636 (|Δ| = 0).
- Parity: max-abs 0.000265 rentals on 512 probe rows (tolerance 0.0001 + rel term, limit 0.00679, opset 15).

## Concurrency sweep

| backend | concurrency | p50 s | p95 s | p99 s | throughput req/s | errors |
|---|---|---|---|---|---|---|
| native | 1 | 0.0017 | 0.0022 | 0.0025 | 562.3 | 0/300 |
| native | 4 | 0.0035 | 0.0044 | 0.0055 | 1086.6 | 0/300 |
| native | 16 | 0.0157 | 0.0409 | 0.0631 | 808.6 | 0/300 |
| native | 64 | 0.0478 | 0.1731 | 0.2627 | 884.2 | 0/300 |
| onnx | 1 | 0.0014 | 0.0019 | 0.0023 | 661.9 | 0/300 |
| onnx | 4 | 0.0035 | 0.0045 | 0.0050 | 1082.9 | 0/300 |
| onnx | 16 | 0.0112 | 0.0366 | 0.0624 | 1040.7 | 0/300 |
| onnx | 64 | 0.0808 | 0.2945 | 0.3817 | 538.3 | 0/300 |

## Batch curve

| backend | batch size | p50 s/request | throughput rows/s | errors |
|---|---|---|---|---|
| native | 1 | 0.0420 | 784.6 | 0/60 |
| native | 8 | 0.0414 | 6050.0 | 0/60 |
| native | 32 | 0.0669 | 15215.4 | 0/60 |
| native | 128 | 0.1873 | 30523.6 | 0/60 |
| onnx | 1 | 0.0594 | 511.4 | 0/60 |
| onnx | 8 | 0.0590 | 3963.8 | 0/60 |
| onnx | 32 | 0.0679 | 15206.9 | 0/60 |
| onnx | 128 | 0.0831 | 46857.5 | 0/60 |

## Footprint + cost

| item | native | onnx |
|---|---|---|
| fresh-process RSS (MB, median of probes) | 213 | 112 |
| cost per 1k predictions (USD, declared 65 W / $0.30 per kWh) | 0.000007 | 0.000005 |
| docker image total (MB, measured) | 1060 | base 145 MB; venv 1030 MB; model 1.2 MB (all decimal MB) |

## Docker

Image `portfolio-model-serving:13` total 1060 MB (base 145 MB; venv 1030 MB; model 1.2 MB (all decimal MB)); compose smoke passed: True. ONNX-only slim image `portfolio-model-serving:13-slim` total 292 MB; readiness/prediction smoke passed: True.

## Limits

- Single laptop, no GPU, one uvicorn worker, one model: absolute numbers, paired native-vs-ONNX deltas, and curve shapes are host-specific observations, not demonstrated transfer; re-measure with the paired harness.
- The load driver runs on the same machine as the service — localhost latency has no network term, and the CPU is shared between driver and service under high concurrency.
- Fresh-process RSS is the steady state after warm-up, not a peak under load; the image size is the uncompressed on-disk total.
- Cost per 1k predictions uses measured throughput with a declared 65 W system draw (no wall meter) and $0.30 per kWh — an assumption, stated next to the number, not a measurement.

Figures: `reports/figures/` (JSON + HTML). Full record: `reports/metrics.json`, `reports/evaluation_metadata.json`, `reports/train_run.json`, `data/bench_run.json`, `reports/docker_run.json`.
