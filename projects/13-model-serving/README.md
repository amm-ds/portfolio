# Model API Serving & Docker Deployment

**Working showcase.** The portfolio's model-serving case study: experiment 12's
served LightGBM (23.7636 test MAE on UCI Bike Sharing hourly, v2 recipe)
re-derived from its committed recipe (observed MAE diff `0.0` within the `0.05`
reproduction gate; frame checksum matches project 12's contract), exported to
ONNX under a hard parity gate, served behind a small FastAPI service with
interchangeable native/ONNX backends, load-tested by a hand-written async
harness, and baked into a measured multi-stage Docker image.

- Problem: what does serving a selected tabular model actually look like —
  latency percentiles, throughput, batch curves, memory, image size, cost?
- Design: [DESIGN.md](DESIGN.md)
- Story: [story.yaml](story.yaml) (served at `/projects/13-model-serving/story`)

## Pipeline

```bash
uv run python -m model_serving.cli train       # re-derive served model + ONNX export + gates
uv run python -m model_serving.cli benchmark   # paired load-test, both backends
uv run python -m model_serving.cli docker      # image build, size, compose smoke
uv run python -m model_serving.cli report      # metrics.json + figures + report.html
# or: uv run dvc repro
```

DVC: `train → benchmark → docker → report` (`dvc.yaml`). `benchmark` starts
the real service as a subprocess per backend; `docker` needs the daemon
(it records an honest not-measured note when absent).

## Service

```bash
uv run python -m model_serving.cli serve --backend onnx --port 8137
curl -s -X POST http://127.0.0.1:8137/predict -H 'Content-Type: application/json' \
  -d '{"row": {"atemp": 0.5, "hum": 0.6, "windspeed": 0.1, "weathersit": 1,
       "hour_sin": 0.5, "hour_cos": 0.5, "weekday_sin": 0.0, "weekday_cos": 1.0,
       "month_sin": 0.2, "month_cos": 0.9, "holiday": 0, "workingday": 1,
       "cnt_lag_1h": 120.0, "cnt_lag_24h": 150.0, "cnt_lag_168h": 140.0}}'
```

- `POST /predict` — one contract row; `POST /predict/batch` — up to 1024 rows.
- `GET /health` (process alive), `GET /ready` (backend warmed; 503 before).
- Every response carries a `request_id`; malformed payloads get the standard
  422 shape; unexpected failures get a structured error envelope.
- The request schema mirrors experiment 12's v2 feature contract exactly: the
  15 selected numerics, with `atemp` present and `temp` pruned (the v2 rule
  keeps the higher-MI member of the pair, r = 0.987). Raw hour is not a model
  input — the cyclical encodings carry it.

## Docker

```bash
docker build -f projects/13-model-serving/Dockerfile -t portfolio-model-serving:13 .
docker run --rm -p 8137:8000 -e SERVING_BACKEND=onnx portfolio-model-serving:13
docker compose -f projects/13-model-serving/docker-compose.yml up --build --wait api
docker compose -f projects/13-model-serving/docker-compose.yml run --rm smoke
```

Multi-stage: frozen `uv sync` into a self-contained venv at its final path,
slim runtime base, model baked in, non-root user, healthcheck-gated readiness.
The build context is the repository root (uv workspace); the root
.dockerignore keeps data/, .venv, and caches out. The docker stage stages
`data/models/` into `image/serving/` because every `data/` path is excluded
from the context.

The separate `docker-slim` command builds and smoke-tests the ONNX-only
`Dockerfile.slim` image. Its committed measurement is 292 MB versus 1,060 MB
for the full two-backend image; the slim image fixes `SERVING_BACKEND=onnx`
and records its readiness/prediction smoke in `reports/docker_slim.json`.

## Benchmark design

- Real subprocess service per backend, thread-matched (1 thread each: LightGBM `num_threads=1`, ONNX Runtime `intra_op_num_threads=1` and `inter_op_num_threads=1`); readiness gated on `/ready`.
- Warm-up requests excluded; median of 5 repeats per cell with repeat spread `[min, max]` and 2,000-resample 5-repeat bootstrap bands.
- Concurrency sweep 1/4/16/64 at 300 requests/cell; batch sizes 1/8/32/128.
- Both backends consume byte-identical seeded request streams (the parity
  probe grid; backends run sequentially, not interleaved) — the comparison is paired.
- Fresh-process RSS probed per backend; nearest-rank percentiles.

## Results

Author run, one laptop (no GPU, one uvicorn worker, thread-matched 1 thread per
backend, 5 repeats): the reproduction gate is exact (**23.7636 vs 23.7636**,
experiment 12's committed v2 LightGBM MAE) and the ONNX parity max-abs is
**2.65e-4 rentals** on 512 seeded probe rows (tolerance 1e-4 plus a float32
relative term, limit 6.79e-3; the measured gap is above the bare 1e-4 and would
fail without the term). Single-request **p50 1.7 ms native** (5-repeat spread / bootstrap
band `[1.63, 2.03]` ms; p95 **2.2 ms** `[2.02, 2.47]`) vs **1.4 ms ONNX** (`[1.40,
1.59]` ms; p95 **1.9 ms** `[1.75, 2.02]`; n = **300** requests per cell,
nearest-rank). Under thread matching, ONNX is faster at c=1 (`×0.83`), ties at
c=4 (`3.5 ms` both, `1,087` vs `1,083 req/s`), leads median at c=16 (`11.2` vs
`15.7 ms`, overlapping spreads), and trails median at c=64 (`80.8` vs `47.8 ms`,
wide ONNX spread `[30.6, 90.3]` ms). Native throughput is non-monotone across
concurrency (`562 → 1,087 → 809 → 884 req/s`, peak median at c=4, no clean
single knee) with zero errors in every measured cell; the explicit batch
endpoint reaches **30.5k rows/s native** and **46.9k rows/s ONNX** at size 128.
The full image measures **1,060 MB** (torch is out of the serving path — the v1
MLP image was 6.5 GB); the smoke-passed ONNX-only slim image is **292 MB**. The
v1 study (served MLP, 25.4316) is kept under `previous_runs.v1` in
`reports/metrics.json`. Full record in `reports/metrics.json` and
`reports/docker_slim.json`.

## Limits

Numbers, curve shapes, and paired deltas come from one machine with no GPU and
a single worker — the paired harness is the reusable asset, not demonstrated
transfer of those observations. The full image still carries the train-stage
HPO stack because it doubles as the re-derivation environment; the per-prediction
electricity cost is a declared-assumption estimate (65 W, $0.30/kWh), not a
metered bill.

## Tests

Offline, synthetic data only, deterministic; no network, no daemon:

```bash
uv run pytest
```

Parity gate (native vs ONNX on the probe grid), schema 422s, batch == per-row,
harness statistics against fixtures, training-path determinism, and
lint-level Dockerfile/compose contract checks.

## Common errors

| symptom | cause | fix |
|---|---|---|
| `docker compose ... up --build` cannot connect / `cli serve` dies on bind | the Docker daemon is down, or port 8137 is already taken | start the daemon (`open -a Docker` on macOS); free the port (`lsof -nP -iTCP:8137 -sTCP:LISTEN`) or move the service — `serve --port 8138` and `docker run -p 8138:8000`; `cli docker`/`benchmark` record an honest not-measured note when no daemon answers |

## Cost

API cost is $0 (local). The report adds an amortized-electricity estimate —
measured throughput at the committed concurrency-16 basis (`~$6.70e-06` native,
`~$5.20e-06` ONNX per 1k predictions), declared 65 W system draw and $0.30 per
kWh. Throughput is non-monotone across concurrency (peak median at c=4);
assumptions sit next to the number, same framing as experiment 08.

## Figures

See the [rendered documentation page](../../docs/projects/13-model-serving.md).
PNG exports are primary; committed Plotly JSON specs remain secondary links.

| figure | rendered PNG | JSON spec |
|---|---|---|
| backend comparison slope | [PNG](../../docs/assets/projects/13-model-serving/backend_comparison_slope.png) | [JSON](reports/figures/backend_comparison_slope.json) |
| batch throughput curve | [PNG](../../docs/assets/projects/13-model-serving/batch_throughput_curve.png) | [JSON](reports/figures/batch_throughput_curve.json) |
| footprint cost bars | [PNG](../../docs/assets/projects/13-model-serving/footprint_cost_bars.png) | [JSON](reports/figures/footprint_cost_bars.json) |
| latency concurrency lines | [PNG](../../docs/assets/projects/13-model-serving/latency_concurrency_lines.png) | [JSON](reports/figures/latency_concurrency_lines.json) |
