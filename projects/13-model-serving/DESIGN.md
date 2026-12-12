# DESIGN — Model API Serving & Docker Deployment

Decisions behind experiment 13, in the order the pipeline makes them.

## 1. Vendor the recipe; never import the sibling

Workspace members are siblings, not dependencies: `13-model-serving` must not
`import tabular_ml_lifecycle`. The served-model path (data → features → selection
→ LightGBM v2) is re-implemented inside this package from experiment 12's
committed params and feature contract, same seed. The payoff is a reproduction
gate rather than a hope: same pinned zip (sha256), same recipe, same seed
reproduce 12's committed v2 test MAE (**23.7636**, observed `abs_diff = 0.0`
inside `reproduction_tolerance = 0.0001`; v1 MLP was 25.4316), and the
prepared-frame checksum matches 12's committed dataset contract (computed in
`artifacts.py` and verified against 12's contract; not asserted automatically
by the train stage).

## 2. Two gates before anything serves

- **Reproduction gate** — derived test MAE within `reproduction_tolerance`
  (`0.0001` in `params.yaml`) of 12's committed value (`23.7636`), raised in the
  train stage.
- **Parity gate** — ONNX Runtime vs native LightGBM on a 512-row seeded probe
  grid (opset 15), max-abs on the predicted hourly rental count. The tolerance
  is absolute (`1e-4`) **plus a relative float32 term** (`1e-5 × output scale`):
  tree-threshold and float32 rounding noise scale with output magnitude, so a
  purely absolute gate misfires on rental-scale outputs. On the committed v2
  LightGBM run (`metrics.json` `parity`), the measured max-abs gap is
  `2.65e-4` against a combined limit of `6.79e-3` (~26× inside the gate); it
  fails the bare `1e-4` term alone and passes on the relative term. (On the
  superseded v1 normalized-output MLP, native torch vs ONNX measured `7.2e-07`.)

## 3. One service, two backends, paired by construction

A single FastAPI app whose only backend switch is `--backend native|onnx`
(env-driven in the container). The benchmark feeds both backends
**byte-identical request streams** derived from the same seeded probe grid as
the parity gate — latency deltas attribute to the backend, not the load.
Percentiles are nearest-rank; cells report the median of 5 repeats with
warm-up excluded (experiment 08's discipline), plus `[min, max]` repeat spread
and 2,000-resample bootstrap bands. Both backends are thread-matched to 1 thread
each (LightGBM `num_threads=1`, ONNX Runtime `intra_op_num_threads=1` and
`inter_op_num_threads=1`). Each batch cell sends all 60
requests at once (`bench.py:287-288`), so batch latency includes queueing under
that saturated load rather than isolated computation.

## 4. The harness starts the real service

`benchmark` spawns `python -m model_serving.cli serve` as a subprocess per
backend and gates on `/ready` — no in-process ASGI shortcuts, so the measured
latency includes uvicorn, pydantic validation, and the loader. RSS is probed
from fresh processes via `ps` after warm-up. The price is process-churn time;
the alternative (in-process TestClient) would measure nothing real.

## 5. Docker: repo-root context, venv at its final path, ownership at COPY

- Build context is the repository root because the uv workspace + `uv.lock`
  live there; the root `.dockerignore` excludes `**/data`, so the docker stage
  stages `data/models/` into `image/serving/` and the Dockerfile copies that.
- The venv is created **at its final path** (`/app/.venv`): venv console
  scripts embed absolute shebangs, so build-at-staging + copy breaks them.
- Ownership is set with `COPY --chown`, not a later `chown -R`: on the v1
  MLP/torch image, a post-copy `chown` duplicated the 6.2 GB venv into a new
  layer and doubled the image (v1 measured: 12.8 GB vs 6.5 GB after the fix —
  kept as v1 evidence for why the directive matters; the v2 LightGBM full image
  is 1,060 MB and the ONNX-only slim image is 292 MB).
- The committed size record mixes units: Docker `image inspect` supplies decimal
  MB for the base (`145 MB`) and full total (`1,060 MB`), while `du -sm`
  supplies MiB for the venv (`983 MiB`) and model (`2 MiB`). On that mixed-unit
  display basis the rounded parts sum to `1,130`, not the full total; they are
  not an additive breakdown. Future measurements use decimal MB throughout.
- When the daemon is absent the stage records `measured: false` and which
  numbers are missing; it never invents a size.

## 6. Honest cost framing, same as 08

Cost per 1k predictions = measured throughput at the committed concurrency-16
basis × declared 65 W draw × $0.30/kWh. This cost basis is distinct from the
observed throughput knee near concurrency 4. The wattage is an assumption
(no wall meter) and says so next to the number.

## Deliberately not built (skipped parts)

- TLS/auth, multi-worker/multi-replica, GPU serving — out of scope for one
  laptop study.
- A native-LightGBM slim image — the shipped slim image is ONNX-only; the full
  image adds lightgbm for the paired native/ONNX harness.
- Showcase-API integration — Agent C wave (the project-local service is the
  deliverable here).

The separate ONNX-only `Dockerfile.slim` is built and smoke-tested by
`docker-slim`: 292 MB versus 1,060 MB for the full image, with the record in
`reports/docker_slim.json`.
