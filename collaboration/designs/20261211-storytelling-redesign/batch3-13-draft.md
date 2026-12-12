# Batch 3 · 13 (`13-model-serving`): Draft v1

Date: 2026-12-12
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` (§4 Batch 3 → 13, §6 F-13a–F-13d), the `01-rag-agent` and `09-agentic-workflows` exemplars, and the committed artifacts under `projects/13-model-serving/` (`reports/metrics.json`, `reports/train_run.json`, `reports/docker_run.json`, `reports/docker_slim.json`, `reports/results.md`, `params.yaml`, `DESIGN.md`, `Dockerfile.slim`, `src/model_serving/service/{app,model,schemas,smoke}.py`, `tests/test_schemas.py`, `tests/test_service.py`), plus project 12's `reports/metrics.json` for the shared facts.

## How to read and mark up this draft

- **§A** lists the fact flags and judgment calls. A1 (every `auto-13-*` fence is stale, not just two) and A2 (four stale facts found in committed copy) matter most.
- **§B** is the complete replacement for `projects/13-model-serving/story.yaml`. `roadmap`, `key_concepts` and `figure_captions` are copied byte for byte.
- **§C** is the complete replacement for `docs/projects/13-model-serving.md`.
- **§D** gives the exact `short_version` for the two containment edits.
- **§E** has the rubric self-check, the scratch lint result and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser, which counts backticked words. "Prose only" leaves out table rows. Density is lint numeric tokens per 100 prose words (cap 4.0).

| Section | Lint words (old) | Lint words (new) | Prose only | Density old → new | Opening move | Real example(s) it carries |
|---|---:|---:|---:|---|---|---|
| `background` | 174 | 217 / 220 cap | 217 | 10.3 → 3.7 | Surprise: the trees take microseconds, the service about 2 ms | The two gates; the headline p50 |
| `objectives` | 186 | 361 | 262 | 5.9 → 0.8 | The naive approach (pickle, route, hand timing) | Target-vs-result table |
| `data` | 194 | 346 | 346 | 4.1 → 3.5 | What the data is (the one question the service answers) | Project 12's 23.76 vs 72.98 floor; the v2 lag/`atemp` fix; the real smoke request body and its 94.2 response; the `atemp = 1.5` 422 |
| `eda` | 203 | 251 | 251 | 9.4 → 3.6 | A finding that changed the plan (a bare 1e-4 gate rejects a correct export) | The 512-row grid; the 2.6e-4 gap vs the 6.8e-3 limit |
| `training` | 216 | 435 | 435 | 1.4 → 1.8 | A failure (the cold first request) | Warm-up code excerpt; compose smoke ordering; 7,200 error-free requests; 6.5 GB → ONNX-only image, six pinned packages, slim smoke |
| `evaluation` | 396 | 288 | 288 | **13.9 → 0.7** | A failure of the measurement itself (unmatched threading) | The earlier unmatched run; 60 batch requests fired at once |
| `results` | 514 | 517 | 395 | 10.3 → 3.5 | Direct answer ("Both gates passed, and the service is fast.") | Headline p50 with spread; the hedged overhead hypothesis; 562 → 1,087 throughput; backend pairing; image sizes |
| `conclusions` | 1,129 | 1,955 (683 visible) | 1,731 | — | A lesson led by its story (the 2.6e-4 gap that a naive gate would fail) | Parity tolerance, thread pinning, image measurement, readiness, profiling |
| **Main thread (7 sections)** | **1,883** | **2,415** | | | | |

- Bold first lines: **0 of 8** (cap 3; the old article had 7).
- `(#sec-…)` links: **0** (old: 7). Figure IDs in prose: **0** (old: 4). "We packaged…" and "We first check…" cards: gone; "we"/"our"/"author": 0.
- Cards: `background`, `eda`, `results`, `conclusions`. Numeric tokens per card: 0, 0, 1, 0.
- Code spans in main-section prose: 5 (`/health` ×1, `/ready` ×4), all endpoint names. 01 has 5.
- Hedged overhead hypothesis (F-13c): the word "likely" appears **once** in `story.yaml`, in `results`. `background` says "it seems"; Limits states the caveat as "a hypothesis" with the external numbers.
- New main thread 2,415 words, 28% longer than the old 1,883 and well under 01's 3,845. The extra length is the failure → fix → evidence beats the plan asked for; `evaluation` got shorter.

## A. Fact flags and judgment calls

**A1. F-13b, widened: all five `auto-13-model-serving-*` fences are stale, so I dropped all five.** The plan flagged `-1` and `-5`. Checking the other three against committed v2 metrics found v1 labels in each:
- `-1` (`objectives`): "gate 1: rebuild served MLP · from committed recipe". The served model is LightGBM.
- `-2` (`data`): "hour → embedding index" (the v1 MLP's embedding input) and "temp, hum, windspeed, weathersit" (v2 prunes `temp` and keeps `atemp`; `metrics.json` `selection.pruned_pairs`).
- `-3` (`eda`): "parity: native vs ONNX · 7.2e-07 max-abs". v2 parity is 2.65e-4 rentals.
- `-4` (`training`): "native: state_dict · + arch json" (PyTorch artifacts). v2 native is a LightGBM pickle.
- `-5` (`conclusions`): "re-derive: 25.4316", "parity: 7.2e-07", "1.6 ms p50 · ~950 req/s knee", "6.5 GB image". All v1.

The spec files stay registered, so `check_diagram_fences.py` is unaffected (01 precedent). Optional code follow-up: regenerate or delete the five `apps/showcase-web/src/diagrams/auto/13-model-serving-*.ts` specs.

**A2. Four stale facts in committed copy, found while checking (new flags; please confirm the numbering).**
- **F-13e: reproduction tolerance.** The old docs TL;DR says "observed MAE diff `0.0` within the `0.05` gate tolerance". `params.yaml` (`reproduction_tolerance: 0.0001`) and `reports/metrics.json` (`reproduction.tolerance: 0.0001`) say **0.0001**. 0.05 was the v1 tolerance (`metrics.json` at `05ad899c^`, `previous_runs.v1.reproduction.tolerance`). Fixed in §B and §C. **Still stale outside scope:** `projects/13-model-serving/README.md:5-6` and `DESIGN.md:13,21`.
- **F-13f: fit time.** The old `training` says fitting "takes `15.3 s`". `reports/train_run.json` and `metrics.json` `analysis.stages.train_runtime_s` say **16.004**. §B moves the stage runtime to Exact numbers as 16.0 s.
- **F-13g: `previous_runs.v1` is gone.** The old story, docs and `README.md:99-100` say the v1 study "is kept under `previous_runs.v1` in `reports/metrics.json`". It was removed in `05ad899c`; it survives only in git history and `DESIGN.md`. §B and §C now say exactly that. `README.md:99-100` needs the same one-line fix.
- **F-13h: footprint breakdown.** The old docs say "145 MB base, 1,031 MB venv, 2 MB model". The full image is 1,030 MB venv and **1.2 MB** model (`docker_run.json`: 1030.35, 1.22); the 2.0 MB model figure belongs to the ONNX-only image (`docker_slim.json`). Fixed in §C; `reports/results.md` already says 1,030 / 1.2.

**A3. Smaller stale items outside scope (follow-ups for Kimi, not blocking).**
- `DESIGN.md:38-42` still describes "median of 3 repeats" and "ONNX uses the runtime default … no thread-matched rerun exists". The committed run is thread-matched with 5 repeats.
- `projects/13-model-serving/portfolio.yaml` `data:` says "Served MLP re-derived from experiment 12's committed recipe".
- `src/model_serving/service/app.py:46` sets the FastAPI title to "model-serving — champion tabular MLP".

**A4. F-13a: verified, no action.** `servingPipeline.ts` (B0.3) now matches committed v2 values: 23.7636, 2.6e-4 inside 6.8e-3, 512 rows, 1.7 / 1.4 ms, 1,060 MB and 292 MB. It is the only fence left in the story.

**A5. F-13c: how the hypothesis is placed.**
- `background`: "Published benchmarks time one LightGBM prediction at tens of microseconds, yet my service takes about 2 ms … The model, it seems, is the cheap part." No cause is named there.
- `results` (the one full statement): "most of my 1.7 ms is likely HTTP handling, JSON parsing and the uvicorn event loop rather than walking the trees. I did not profile the components, so this is an inference from outside numbers, not a measurement."
- Limits: "Where the 2 ms goes is not measured", with the lleaves numbers, "on an i7-4770", and "a hypothesis".
- `conclusions` turns it into the next measurement ("I have not profiled mine").
- The old Limits wording "is mostly HTTP, JSON, and uvicorn event-loop overhead" (unhedged) is gone.

**A6. F-13d: shared facts with project 12.** I used 12's committed values (`projects/12-tabular-ml-lifecycle/reports/metrics.json`): LightGBM test MAE 23.7636, seasonal-naive 72.976 (72.98), gain 49.2, plus the v2 story (timestamp-joined lags, `atemp` kept, and the fix that made the network worse and LightGBM better). Prose rounds to 23.76 / 72.98 / 49.2; 12's current copy rounds to 23.8 / 73.0. They are the same values. If 12's rewrite settles on "73.0", change `data` to "73.0" for identical wording. The seasonal-naive definition ("repeats last week's count for the same hour") matches 12's "against last week's demand".

**A7. Anchors and their sources.**
- **`/predict` request:** the body is `SMOKE_ROW` in `src/model_serving/service/smoke.py`, quoted verbatim in `data` (hour_sin 0 / hour_cos 1 = hour 0; weekday 0 with workingday 0; weathersit 1 = clear). It is a contract-shaped smoke input, not an observed hour. The prose calls it "the body my container smoke test sends", so it is not presented as real data.
- **`/predict` response:** `reports/docker_run.json` `compose_smoke.prediction` = 94.22606658935547, from the full image with `SERVING_BACKEND: onnx` (`docker-compose.yml`). Only the value is committed, so the prose says "a prediction of 94.2 rentals, plus the backend's name and a request id" (the shape comes from `PredictResponse`) and does not print a JSON body.
- **422:** `tests/test_schemas.py::test_atemp_out_of_range_is_422` (`atemp = 1.5` → 422 with `detail`), plus the missing-field, wrong-type (`"hot"`) and `weathersit = 0` tests. These run against the tiny fixture model; the 422 comes from schema validation, so it does not depend on the model. Protocol says so. "the list of failing fields" is `exc.errors()` in `app.py`.
- Alternative I did not use: `metrics.json` `example_row` is a real test-window hour, but no prediction for it is committed.

**A8. Judgment calls.**
- **First sentence:** "When I turned project 12's bike-rental forecaster into a web service, I expected the model to be the slow part." It has no number except the project name. The plan's suggested line ("The trees take microseconds; my service answers in about 2 ms.") puts a number in sentence one and asserts the microseconds as if they were mine; sentence two now carries it, attributed to "published benchmarks".
- **`headline` and `data_note`:** reworded for voice ("experiment 12's" → "project 12's", "torch is gone" → "PyTorch gone"), with the same facts. `headline` keeps "1.7 ms". `limits` is unchanged.
- **The 6.5 GB → 1,060 MB → 292 MB arc:** v1 *also* had a 291 MB ONNX-only image (`previous_runs.v1.serving_headline.docker_slim_total_mb` at `05ad899c^`). So the copy credits the 6.5 GB → 1,060 MB drop to taking PyTorch out of the full image, and presents the 292 MB image as a separate serving-only build. It does not claim the switch to LightGBM produced the 292 MB image. The `results` lead "The container shrank twice" means full image → full image → ONNX-only.
- **Unmatched-threading story:** told in `evaluation` and in conclusions, with no numbers, because no committed artifact keeps that run's values. The source is `DESIGN.md:38-42` (describing the earlier v2 state) and the old copy's "earlier default-thread-pool penalty". The docs keep the old "eliminated the earlier default-thread-pool penalty" sentence word for word in Development history.
- **Docs heading** `## Key results (author run: …)` became `## Key results (my run: …)`. A new `## How the served model is rebuilt and checked` heading groups the rebuild, parity and service paragraphs. `## Development history` was added. No inbound `#anchor` links to this page exist (re-checked).
- **Exact numbers table in `story.yaml`:** byte-identical to the old one. The orphan "The `p99` is the latency that `99%` of requests stay within" sentence is dropped, because the table has no p99 column.

**A9. Values added from committed artifacts** (all listed in the ledger):
- Smoke row and its 94.226 prediction (`smoke.py`, `docker_run.json`), and the ONNX-only smoke prediction 232.84 (`docker_slim.json`).
- Stage runtimes: train 16.0 s, Docker 71.2 s (`metrics.json` `analysis.stages`).
- Served-model details from `metrics.json` `champion`: best iteration 456, 50 trials, validation MAE 31.94, test RMSE 37.10.
- ONNX-only image breakdown: venv 149 MB, model 2.0 MB (`docker_slim.json`). Full-image model 1.2 MB (`docker_run.json`).
- b128 repeat ranges: 27.4k–33.5k native and 45.2k–48.4k ONNX (`serving.*.batch.b128.throughput_rps_{min,max}`).
- From 12's `metrics.json`: 72.98 and 49.2.
- v1 history (`metrics.json` at `05ad899c^`, `previous_runs.v1`, and `DESIGN.md:63`):
  - c1 p50 1.63 ms native and 1.58 ms ONNX;
  - c4 throughput 933 and 970 req/s;
  - ONNX-only image 291 MB;
  - 12.8 GB before the `COPY --chown` fix;
  - v1 tolerance 0.05.
- Code facts:
  - 16 warm-up rows (`model.py`);
  - six pinned packages plus portfolio-core `--no-deps` (`Dockerfile.slim:29-36`);
  - lazy LightGBM import (`model.py:58`);
  - batch of 1 to 1,024 rows (`schemas.py`).
- General fact: float32 keeps "about seven significant digits".

## B. Full `story.yaml`

Complete replacement for `projects/13-model-serving/story.yaml` (ready to port).

````yaml
project_id: 13-model-serving
headline: 'Project 12''s served LightGBM runs as a small FastAPI service with native and ONNX Runtime backends, measured under
  the same seeded load at 1 thread each over 5 repeats: 1.7 ms single-request median native (ONNX 1.4 ms; n = 300 requests
  per cell), peak median ~1,087 req/s at concurrency 4 with no clean knee, 31k–47k rows/s batched, a measured 1,060 MB image
  with PyTorch gone from the serving path, a 292 MB ONNX-only image, and about $0.000005–0.000007 of electricity per 1k
  predictions on a laptop.'
data_note: The served LightGBM is rebuilt from project 12's v2 recipe on the sha256-pinned UCI Bike Sharing hourly data. The
  rebuilt feature table matches project 12's checksum and reproduces its 23.7636 test MAE to the last digit before serving
  begins; the v2 MLP (27.16) was project 12's validation runner-up, not the served model.
limits: 'Single laptop, no GPU, one uvicorn worker, one model: absolute numbers, paired native-vs-ONNX deltas, and curve shapes
  are host-specific observations, not demonstrated transfer; localhost latency has no network term; the wattage behind the
  cost line is a declared assumption, not a measurement.'
short_version: "I turned project 12's bike-demand model (LightGBM, test MAE 23.76) into a FastAPI service. It reproduces exactly, and its ONNX export matches within float32 rounding. One request takes 1.7 ms native, 1.4 ms ONNX; the ONNX-only image is 292 MB, down from 1,060 MB."
sections:
- id: background
  text_md: |
    When I turned project 12's bike-rental forecaster into a web service, I expected the model to be the slow part. Published benchmarks time one LightGBM prediction at tens of microseconds, yet my service takes about 2 ms to answer a single request. The model, it seems, is the cheap part.

    I rebuilt the model from its recipe, exported a copy to ONNX, a portable model format, and served both behind one FastAPI service. Nothing was timed until two gates passed: the rebuild had to reproduce the original test error exactly, and the export had to match the original's predictions.

    ```diagram 13-serving-pipeline
    ```

    Both gates sit before the load test, so every timing describes the chosen model, not a lookalike.

    On one laptop, with each backend pinned to one thread, a single request takes 1.7 ms at the median with native LightGBM (repeat spread 1.63 to 2.03 ms) and 1.4 ms with ONNX. Throughput peaks near 1,087 requests a second, and the ONNX-only container image is 292 MB. These are one machine's numbers (see Limits).

    **In plain terms:** The bike-demand forecaster now runs as a small web service that answers in about two milliseconds. The figures come from one laptop, so treat them as a method to rerun on the target machine, not a capacity promise.
  figures: []
- id: objectives
  text_md: |
    The quick way to serve a model is to pickle it, put it behind a web route and time a few requests by hand. Each step can mislead. The pickle may not be the model that was evaluated, the exported copy may compute a slightly different function, and hand timing blends cold starts, different payloads and lucky runs into one number. So I fixed the checks before measuring anything, and the pipeline stops at the first one that fails.

    **The rebuild must match exactly.** The retrained model has to land within 0.0001 of project 12's committed test error. The recipe is seeded and deterministic, so any larger drift would mean I was serving a different model.

    **The export must compute the same function.** The ONNX copy has to agree with native LightGBM on a fixed grid of probe rows, within a ten-thousandth of a rental plus a small term that grows with the size of the prediction. The exploration section explains why that second term is there.

    **Both backends must face the same load.** Each one gets the same request bytes, one thread, its warm-up requests discarded and five repeats per setting. A latency gap can then come only from the backend, not from the test.

    **Footprint and cost must be measured or carry their assumptions.** I read image sizes from the Docker daemon rather than estimating them from a package list, because a build can drag in far more than the code imports. The electricity cost depends on a wattage I declared, so the wattage sits next to the number.

    | Check | Threshold | Result |
    |---|---|---|
    | Rebuild | test MAE within 0.0001 of project 12's 23.7636 | 23.7636, difference 0.0 |
    | Export parity | max gap ≤ 1e-4 + 1e-5 × largest prediction, on 512 probe rows | 2.6e-4 rentals against a 6.8e-3 limit |
    | Paired load | same bytes, 1 thread each, 20 warm-up requests excluded, median of 5 repeats | 0 errors in 7,200 requests per backend |
    | Container | size measured by the Docker daemon; smoke test against a running container | 1,060 MB full, 292 MB ONNX-only; both smoke tests passed |
    | Cost | electricity only, assumptions declared | 65 W and $0.30 per kWh, declared |
  figures: []
- id: data
  text_md: |
    The service answers one question: how many bikes will be rented in a given hour? Project 12 answered it with a LightGBM model trained on the [UCI Bike Sharing hourly data](https://amm-ds.github.io/portfolio/data-registry/bike-sharing/), two years of Capital Bikeshare rentals with weather and calendar fields. On a final eight-week test window, scored once, the model misses by 23.76 rentals an hour on average, against 72.98 for a seasonal-naive floor that repeats last week's count for the same hour. That gain of 49.2 rentals an hour is why it is the model I serve.

    It is a tree model because of two bugs project 12 found in its own first version. Its count lags were shifted by row position, so they drifted after gaps in the series, and its pruning rule dropped atemp, the more informative of two near-duplicate temperature columns. The fixed recipe joins each lag on its exact timestamp and keeps atemp. That fix made the neural network worse and LightGBM better, so LightGBM became the served model.

    I did not import project 12's code. I re-implemented its small recipe with the same pinned data file, features, seeded tuning study and seed, and the rebuilt feature table matches project 12's checksum before any training starts.

    The request schema is the feature list written as code. It takes the 15 fields the model uses: weather, cyclical encodings of hour, weekday and month, two calendar flags, and the rental counts one hour, one day and one week earlier. As in project 12, atemp is in and temp is out. This is the body my container smoke test sends, a clear midnight hour on a non-working day:

    ```json
    {"row": {"atemp": 0.5, "hum": 0.5, "windspeed": 0.1, "weathersit": 1,
             "hour_sin": 0.0, "hour_cos": 1.0, "weekday_sin": 0.0, "weekday_cos": 1.0,
             "month_sin": 0.0, "month_cos": 1.0, "holiday": 0, "workingday": 0,
             "cnt_lag_1h": 100.0, "cnt_lag_24h": 120.0, "cnt_lag_168h": 110.0}}
    ```

    The ONNX build inside the container answered with a prediction of 94.2 rentals, plus the backend's name and a request id. Change atemp to 1.5, outside the range of the data, and the same endpoint returns HTTP 422 with the list of failing fields before the model sees the row. A missing field, a word where a number belongs, or a weather code of zero gets the same answer.
  figures: []
- id: eda
  text_md: |
    A parity gate of a ten-thousandth of a rental, the obvious choice, would have rejected a correct export.

    To test the export, I built a grid of 512 seeded probe rows that covers every legal value: all four weather codes, the cyclical terms and temperatures across their full ranges, and lag counts up to 800. These are the bounds the request schema enforces, so a request the service accepts sits inside the space the grid tested.

    On that grid the ONNX copy differs from native LightGBM by at most 2.6e-4 rentals. That is above the bare tolerance, and the cause is arithmetic rather than a bug. ONNX stores the tree ensemble in float32, which keeps about seven significant digits, so the rounding error grows with the size of the prediction.

    So the gate adds a float32 term that scales with the largest prediction on the grid. The limit comes to 6.8e-3 rentals, and the measured gap sits about 26 times inside it. At any precision that matters for a rental count, the two backends give the same answer.

    The grid had a second use. Serialised once with a fixed seed and replayed to both backends, it became the benchmark's payload, so every timing in the following sections compares the same bytes.

    **In plain terms:** The portable copy of the model agrees with the original to well under a thousandth of a bike, and the check that proves it still rejects any gap larger than a hundredth of a bike.
  figures: []
- id: training
  text_md: |
    Nothing new is trained here. The work is turning a model file into a service that is safe to send traffic to, and each piece below exists because the simple version fails in a specific way.

    ### Warm the model before taking traffic

    The first request to a freshly started model server is usually its slowest, and a health check that only asks whether the process is alive will route that request anyway. My service separates the two questions. `/health` says the process is up. The app starts accepting requests only after startup has pushed 16 rows through the real backend and confirmed every output is finite, and `/ready` reports that state. A model that loads but returns NaN never becomes ready.

    The compose healthcheck, the smoke test and the benchmark driver all wait for `/ready`, and the benchmark also discards its first 20 requests per setting. On that path the container smoke test passed: the smoke service started only after the API reported healthy, then received its prediction. The excerpt shows the rule, that readiness is set only after real inference succeeds:

    ```python
    def warmup(self, n: int = 16) -> None:
        zeros = np.zeros((n, len(self.numeric_cols)), dtype=np.float64)
        out = self._predict(zeros)
        if not np.all(np.isfinite(out)):
            raise RuntimeError(f"{self.backend} warm-up produced non-finite output")
        self.ready = True

    @asynccontextmanager
    async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
        loader: ModelLoader = app.state.loader
        loader.warmup()
        yield
    ```

    Excerpts from [model.py](https://github.com/amm-ds/portfolio/blob/main/projects/13-model-serving/src/model_serving/service/model.py) and [app.py](https://github.com/amm-ds/portfolio/blob/main/projects/13-model-serving/src/model_serving/service/app.py).

    ### One service, two backends

    Two services for two backends would drift apart in validation, error handling and logging, and then a latency gap could come from any of those. So one FastAPI app takes a backend flag, native or ONNX, and shares everything else: the request schema, the single-row and batch prediction routes, a request id on every response, and error handling. A malformed body gets the 422 shown above, and an unexpected failure returns a structured error with its request id instead of a stack trace. Across the full benchmark, each backend served 7,200 requests without an error, and the tests check that a batch call returns the same values as the same rows sent one at a time.

    ### Ship only what serving needs

    The first version of this project served project 12's earlier neural network, and its image weighed 6.5 GB, mostly PyTorch and its CUDA stack, for a service that runs on a CPU. Serving the tree model took PyTorch out of the serving path. The full image still carries the tuning libraries, because it doubles as the environment that rebuilds the model.

    For serving alone, a second image installs only six pinned packages, ONNX Runtime among them. LightGBM is imported only by the native backend, so the ONNX path never loads it. That image measures 292 MB, 3.6 times smaller than the full one, and its own smoke test passed: ready, then a valid prediction from a running container.
  figures: []
- id: evaluation
  text_md: |
    An earlier run of my paired benchmark was not paired where it mattered. Native LightGBM ran on one thread while ONNX Runtime used its default thread pool, so any gap between them mixed the runtime with its threading. I pinned both to one thread, raised the repeats from three to five and reran everything; every number in this article comes from that rerun. The other ways a laptop benchmark could mislead each have a control.

    **Different payloads.** Both backends replay the same seeded request stream from the probe grid, byte for byte. They run one after the other rather than interleaved, so a slow patch on the laptop could still land on one backend; the repeats are the defence against that.

    **Cold starts and lucky runs.** The driver waits for `/ready` and discards warm-up requests. Each setting runs five times with 300 requests, and I report the median run with the spread across repeats and a bootstrap band.

    **A shared CPU.** The load driver runs on the same laptop as the service, so at high concurrency the two compete for the processor. I did not measure CPU use, so those cells describe this setup rather than the service's capacity.

    **Queueing inside batch timings.** The batch test fires all 60 requests of a setting at once, so per-request latency there includes time spent waiting in line. It measures the explicit batch endpoint; the service never merges separate requests into batches on its own, which is called dynamic batching, and the batch chart does not separate queueing from compute.

    The three charts beside this section are what those controls produced: latency against the number of simultaneous clients, each native setting paired with its ONNX twin, and throughput against batch size.
  figures: [latency_concurrency_lines, batch_throughput_curve, backend_comparison_slope]
- id: results
  text_md: |
    Both gates passed, and the service is fast. The rebuild matched project 12's test error to the last digit, and the ONNX copy stayed far inside its parity limit. With one client and one thread per backend, a single request takes 1.7 ms at the median with native LightGBM (repeat spread 1.63 to 2.03 ms) and 1.4 ms with ONNX. Each setting ran 300 requests, five times over.

    **The model is probably the cheap part.** Published benchmarks of compiled tree runtimes put a single LightGBM prediction at tens of microseconds, on a different processor. Against that, most of my 1.7 ms is likely HTTP handling, JSON parsing and the uvicorn event loop rather than walking the trees. I did not profile the components, so this is an inference from outside numbers, not a measurement.

    **Throughput has no clean knee.** Native throughput rises from 562 requests a second with one client to 1,087 with four, then dips at sixteen clients and partly recovers at sixty-four. Past four clients the driver and the service share one processor, so those cells mix service capacity with contention.

    **Neither backend wins everywhere.** ONNX is faster with one client, and the repeat spreads do not overlap. With four clients the two tie; at sixteen ONNX leads and at sixty-four it trails, both with overlapping spreads. On the batch endpoint ONNX moves about half again as many rows a second as native at the largest batch. These are paired measurements on one host, not a general ranking of the runtimes.

    **The container shrank twice.** The full image measures 1,060 MB, down from 6.5 GB when the service carried PyTorch, and the ONNX-only image is 292 MB. A fresh ONNX process also holds about half the memory of a native one.

    Electricity, at a declared 65 W draw, comes to a few millionths of a dollar per thousand predictions. I left out TLS, authentication, multiple workers or replicas, and GPU serving.

    The table holds the values the verdict rests on. The full grid of percentiles and spreads is in Exact numbers.

    | Measure | Native LightGBM | ONNX Runtime |
    |---|---:|---:|
    | Single-request p50, 1 client [repeat spread] | **1.7 ms** [1.63, 2.03] | **1.4 ms** [1.40, 1.59] |
    | Single-request p95, 1 client | 2.2 ms | 1.9 ms |
    | Throughput at 1 / 4 / 16 / 64 clients (req/s) | 562 → 1,087 → 809 → 884 | 662 → 1,083 → 1,041 → 538 |
    | p50 at 64 clients | 47.8 ms | 80.8 ms |
    | Batch endpoint at size 128 | 30.5k rows/s | 46.9k rows/s |
    | Errors | 0 of 7,200 | 0 of 7,200 |
    | Fresh-process memory (RSS) | 213 MB | 112 MB |
    | Electricity per 1k predictions (16 clients; 65 W, $0.30 per kWh, declared) | ~$0.000007 | ~$0.000005 |
    | Container image | 1,060 MB (both backends) | 292 MB (ONNX only) |

    **In plain terms:** The service answers in under two milliseconds from a 292 MB container, and a thousand predictions cost a tiny fraction of a cent in electricity. Plan capacity from a rerun on the real host, because these numbers come from one laptop.
  figures: [footprint_cost_bars]
- id: conclusions
  text_md: |
    ## What I would reuse

    The parity gap of 2.6e-4 rentals is the lesson I would pass on first. A tolerance of a ten-thousandth of a rental looks rigorous, and it would have failed an export that was correct. **If you gate a model export, size the tolerance for the arithmetic the runtime uses, because an absolute bound alone flags float32 rounding as a bug.** An absolute term plus one that scales with the prediction still catches a wrong export.

    **Pin threads before you compare runtimes.** An earlier comparison let ONNX Runtime choose its own thread pool while LightGBM ran on one thread, so the gap measured configuration as much as the runtime.

    **Measure the image, not the requirements file.** The first image was 6.5 GB of PyTorch and CUDA for a CPU service, which nobody would guess from the code. Measuring every build, and building a serving-only image beside the full one, is what put a 292 MB option on the table.

    **Gate traffic on readiness, not liveness.** A process that is up but has not run the model once should not receive requests. Warming the real backend at startup costs a few rows and removes the cold first request from every caller's experience.

    **Profile the request path before buying a faster model runtime.** If the trees are a small share of each request, a compiled tree runtime cannot move the total much. I have not profiled mine, so this is the next measurement, not a finding.

    ## Limits

    - **One laptop.** No GPU, one uvicorn worker, one model, both backends pinned to 1 thread. Absolute numbers, paired deltas, curve shapes, the non-monotone throughput (peak median 1,087 native / 1,083 ONNX req/s at concurrency 4, no clean single knee) and batch amortization are host-specific observations, not demonstrated transfer. Re-measure with the paired harness on the target deployment before quoting capacity.
    - **Shared CPU, no network.** The load driver runs on the same machine as the service. Localhost latency has no network term, and high-concurrency cells include driver and service contention for the CPU, so they do not isolate pure service capacity. CPU use was not measured.
    - **Where the 2 ms goes is not measured.** External context is not a matched benchmark: the [lleaves README benchmark](https://github.com/siboehm/lleaves#benchmarks) reports batch-1 compute of 52.31 µs for LightGBM, 11.00 µs for ONNX Runtime, 28.03 µs for Treelite and 9.61 µs for lleaves on an i7-4770 (minimum of 20,000 runs). [Treelite](https://treelite.readthedocs.io/en/latest/) and lleaves are compiled-tree alternatives, and [Triton's FIL backend](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/fil_backend/docs/model_config.html) also serves LightGBM on CPU with dynamic batching. None of them was benchmarked here, the request path was not profiled, and the split of my ~2 ms p50 between tree compute and web overhead is a hypothesis.
    - **Sequential, not interleaved.** The backends run one after the other on byte-identical streams. Drift on the host between the two runs would land on one backend; five repeats and their spreads bound it but do not remove it.
    - **Batch cells include queueing.** Each batch cell sends all 60 requests at once, so per-request batch latency includes queueing under saturated load. This tests the explicit batch endpoint only; it does not implement or demonstrate dynamic request batching.
    - **Memory and size are snapshots.** Fresh-process RSS is the steady state after warm-up, not a peak under load, and the image size is the uncompressed on-disk total.
    - **The full image is not minimal.** It still carries train-stage dependencies (the seeded tuning stack) because it doubles as the rebuild environment. The ONNX-only image (`Dockerfile.slim`, 292 MB, smoke-passed) is the minimal runtime; a CPU-only native image remains a separate, unbuilt variant.
    - **Cost is an estimate.** Electricity only, at a declared 65 W and $0.30 per kWh. Project 08 assumes 100 W for LLM load on the same class of laptop; neither wattage is measured. There is no wall meter or amortized hardware. Re-derive the number on your hardware before quoting it.
    - **Not built.** No TLS, authentication, multi-worker or multi-replica serving, or GPU path.

    The charts in the evaluation and results sections and the [full evaluation report](https://amm-ds.github.io/portfolio/projects/13-model-serving/) hold every supporting number.

    ## Exact numbers

    Thread-matched (1 thread per backend), median of 5 repeats with repeat spread / 5-repeat bootstrap band; 300 requests per concurrency level (20 warm-up excluded) and 60 per batch size; zero errors in every cell.

    | cell | native p50 [spread/band] | native p95 [spread/band] | ONNX p50 [spread/band] | ONNX p95 [spread/band] | native req/s | ONNX req/s |
    |---|---|---|---|---|---|---|
    | concurrency 1 | 1.69 ms [1.63, 2.03] | 2.19 ms [2.02, 2.47] | 1.41 ms [1.40, 1.59] | 1.93 ms [1.75, 2.02] | 562 | 662 |
    | concurrency 4 | 3.47 ms [3.42, 3.77] | 4.41 ms [4.01, 5.45] | 3.47 ms [3.28, 3.50] | 4.47 ms [3.97, 4.56] | 1,087 | 1,083 |
    | concurrency 16 | 15.68 ms [12.48, 23.05] | 40.85 ms [36.83, 73.25] | 11.21 ms [9.45, 25.39] | 36.62 ms [24.70, 97.21] | 809 | 1,041 |
    | concurrency 64 | 47.80 ms [43.71, 50.61] | 173.08 ms [167.99, 189.34] | 80.79 ms [30.59, 90.34] | 294.51 ms [63.70, 306.13] | 884 | 538 |
    | batch 1 | 42.0 ms/req | — | 59.4 ms/req | — | 785 rows/s | 511 rows/s |
    | batch 8 | 41.4 ms/req | — | 59.0 ms/req | — | 6,050 rows/s | 3,964 rows/s |
    | batch 32 | 67.0 ms/req | — | 67.9 ms/req | — | 15,215 rows/s | 15,207 rows/s |
    | batch 128 | 187.3 ms/req | — | 83.2 ms/req | — | 30,524 rows/s | 46,858 rows/s |

    - **Headline:** single-request p50 1.7 ms native (1.69 ms) and 1.4 ms ONNX (1.41 ms); p95 2.2 / 1.9 ms; native p95 stays under 4.5 ms through concurrency 4; at 64 clients native / ONNX p50 is 47.8 / 80.8 ms.
    - **Paired ratios (ONNX ÷ native p50):** ×0.83 at c=1 (non-overlapping repeat spreads), ×1.00 at c=4, ×0.71 at c=16 (overlapping spreads), ×1.69 at c=64 (ONNX spread 30.6–90.3 ms).
    - **Batch:** throughput rises 39× native and 92× ONNX from size 1 to 128. At size 128 ONNX is ahead by 54% (46.9k vs 30.5k rows/s; repeat ranges 27.4k–33.5k native and 45.2k–48.4k ONNX do not overlap), so no all-cell tie is claimed.
    - **Reproduction:** derived test MAE equals project 12's committed v2 value to the last digit (`23.76360139335002`, abs diff 0.0, tolerance 0.0001). Served LightGBM: best iteration 456 after a 50-trial seeded Optuna study; validation MAE 31.94, test RMSE 37.10. Project 12's v2 MLP (test MAE 27.16) is the cited validation runner-up, not re-trained here.
    - **Parity:** 2.65e-4 rentals max-abs on the raw prediction over 512 seeded probe rows, opset 15, dynamic batch axis. Gate: 1e-4 + 1e-5 × max(1, max|native|), limit 6.79e-3, about 26× the measured gap. The bare 1e-4 would fail.
    - **Footprint:** fresh-process RSS 213 MB native vs 112 MB ONNX (median of 3 probes). Full image 1,060 MB (base 145 MB, venv 1,030 MB, model 1.2 MB, decimal MB). ONNX-only image 292 MB (venv 149 MB, model 2.0 MB), 3.6× smaller.
    - **Smoke tests:** compose smoke on the full image (ONNX backend) returned prediction 94.22606658935547 for the smoke row; the ONNX-only image's smoke returned 232.84 for its own probe row.
    - **Cost:** ~$6.70e-06 native and ~$5.20e-06 ONNX per 1k predictions at the committed concurrency-16 throughput basis, 65 W and $0.30 per kWh declared.
    - **Stage runtimes:** train 16.0 s (seeded 50-trial study plus final fit), benchmark 31.2 s, Docker build and smoke 71.2 s.

    ## Measured alternatives

    - **ONNX Runtime vs native LightGBM (paired, 1 thread each):** ONNX is faster at one client, ties at four, leads the median at sixteen and trails at sixty-four with overlapping spreads, and leads at batch size 128. Neither is served alone; the full image keeps both behind one flag.
    - **ONNX-only image vs full image:** 292 MB against 1,060 MB. The ONNX-only image fixes `SERVING_BACKEND=onnx`; requesting native fails loudly with an ImportError by design.
    - **Unmatched threading (replaced):** an earlier run of the v2 benchmark pinned native LightGBM to one thread while ONNX Runtime used its default thread pool, with the median of 3 repeats. No numbers from it are quoted; the thread-matched 5-repeat rerun replaced it.
    - **The v1 study (superseded):** before project 12's v2 recipe, this project served project 12's v1 MLP (test MAE 25.4316, reproduction tolerance 0.05), with native PyTorch against ONNX parity of 7.2e-07 in standardized output units. Its full image measured 6.5 GB (12.8 GB before `COPY --chown` replaced a later `chown -R`), and its ONNX-only image 291 MB. Its single-request p50 was 1.63 ms native and 1.58 ms ONNX, with concurrency-4 throughput of 933 and 970 req/s. These numbers come from a different model and are not comparable with the results above.

    ## Protocol

    - **Reproduction:** same sha256-pinned UCI zip, same v2 recipe (timestamp-joined lags, keep-higher-information pruning, `atemp` kept over `temp` at r = 0.987), same seeded Optuna study and final fit, seed 42; scored once on the frozen 8-week test window. The rebuilt feature table must match project 12's dataset checksum.
    - **Parity:** 512-row seeded probe grid over the schema bounds (weather codes 1–4, cyclical terms in [-1, 1], temperatures in [0, 1], lags up to 800); max-abs on the raw prediction plus a float32 relative term; the gate runs before the benchmark or Docker stages may start.
    - **Service:** FastAPI with a pydantic request schema mirroring the 15-field feature contract; `POST /predict`, `POST /predict/batch` (1 to 1,024 rows), `GET /health`, `GET /ready`; startup warms 16 rows through the real backend; request id on every response; structured error envelopes; one `--backend native|onnx` flag.
    - **Benchmark:** both backends run as separate service processes, sequentially and not interleaved, pinned to 1 thread each (`num_threads=1` native; `intra_op_num_threads=1` and `inter_op_num_threads=1` ONNX), on byte-identical seeded request streams (seed 42). 20 warm-up requests excluded; 300 requests per concurrency cell (1/4/16/64); median of 5 repeats with repeat spread and 2,000-resample 5-repeat bootstrap bands; nearest-rank percentiles; batch sizes 1/8/32/128 with 60 requests per size, all sent at once (`bench.py:287-288`); fresh-process RSS probed three times per backend.
    - **Docker:** repo-root build context, frozen uv lockfile, multi-stage build, non-root user (ownership set during `COPY`), model baked in, healthcheck-gated readiness, compose smoke on `/health`, `/ready` and `/predict`. The ONNX-only `Dockerfile.slim` installs six pinned packages plus portfolio-core with `--no-deps`.
    - **Cost:** median-of-repeats throughput at concurrency 16 × declared 65 W system draw × $0.30 per kWh.
    - **Sources for quoted examples:** the smoke request body is `SMOKE_ROW` in `src/model_serving/service/smoke.py`, and its response value is `compose_smoke.prediction` in `reports/docker_run.json`. The 422 cases are `tests/test_schemas.py` (`test_atemp_out_of_range_is_422`, plus the missing-field, wrong-type and weather-code tests); those tests run against a small fixture model, and the status code does not depend on the model. Parity, reproduction, latency, throughput, memory and cost come from `reports/metrics.json`; the ONNX-only image from `reports/docker_slim.json`; stage runtimes from `reports/train_run.json` and `reports/metrics.json`. The unmatched-threading run is described in `DESIGN.md`. The v1 values come from `DESIGN.md` and from `previous_runs.v1` in `reports/metrics.json` as committed before `05ad899c`.

    **In plain terms:** The reusable part is the procedure: rebuild exactly, check the export, warm before traffic, and measure both options under identical load. The open question is where the two milliseconds go, and answering it needs a profiler on the target host.
  figures: []
roadmap:
- status: shipped
  title: Reproduce the served model; gate the export
  detail: Reproduction exact (23.7636); parity max-abs 2.6e-4 rentals vs a 1e-4 + rel gate.
- status: shipped
  title: Pass both backends through load testing
  detail: 7,200 requests per backend (1 thread, 5 repeats) finished with zero errors.
- status: shipped
  title: Serve both backends from one schema
  detail: One flag switches the backend; readiness gates traffic.
- status: shipped
  title: Drop torch from serving; ship the slim variant
  detail: Full image 1,060 MB (was 6.5 GB with torch); slim ONNX image 292 MB.
- status: next
  title: Re-measure on the target deployment host
  detail: 'Gate: paired harness rerun on the target host before capacity quotes.'
key_concepts:
- '**Reproduction gate:** The same pinned data, recipe, and seed must reproduce the served model''s committed test MAE exactly
  before export.'
- '**Parity gate:** The export must match native predictions on a fixed probe grid within an absolute plus relative float32
  tolerance.'
- '**Paired benchmarking:** Both backends receive byte-identical seeded request streams (run sequentially, not interleaved), so payload differences cannot explain latency
  differences.'
- '**Scored-once discipline for serving:** Exclude warm-up, report the median of repeats, keep honest n/a cells, and preserve
  re-derivable records.'
- '**The image is the deliverable:** Measure base, venv, and model sizes in their recorded units, infer framework weight from a slim build,
  set ownership during COPY, and gate traffic on readiness.'
- '**Cost with declared assumptions:** Combine measured throughput with stated wattage and $/kWh. This is an estimate with
  visible inputs, not false precision.'
figure_captions:
  latency_concurrency_lines: Per-request latency versus concurrency for both backends on log-log scales (thread-matched, 1 thread each). Points are medians of 5 repeats, and
    the shaded band shows the repeat minimum and maximum for p95. Single-request p50 is 1.7 ms native and 1.4 ms ONNX; native
    p95 is 2.2 ms. The curves bend where CPU contention is likely; CPU use was not measured.
  batch_throughput_curve: The batch endpoint under saturation. Throughput rises 39× native and 92× ONNX from size 1 to 128; queueing and computation are not separated. At size 128 native reaches 30.5k rows/s and ONNX 46.9k rows/s.
  backend_comparison_slope: Paired p50 latency for each concurrency cell (1 thread each), with native on the left and ONNX on the right. Point labels show the ONNX/native ratio (×0.71–×1.69). ONNX is faster at c=1, ties at c=4, leads median at c=16 (overlapping spreads), and trails median at c=64; batch cells are outside this plot.
  footprint_cost_bars: 'Three measured or declared footprints: fresh-process RSS (213 vs 112 MB), the measured 1,060 MB full image
    beside base, venv, and model sizes in decimal MB, plus the 292 MB ONNX-only slim image, and estimated electricity cost per 1k predictions at
    the committed concurrency-16 basis (65 W, $0.30 per kWh, declared).'
````

## C. Full `docs/projects/13-model-serving.md`

Complete replacement for `docs/projects/13-model-serving.md`.

````markdown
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
````

## D. `short_version` (README & index sync)

Exact new `short_version` (263 characters, ≤ 280). Plain words replace the parity formula ("matches within float32 rounding"). It keeps 1.7 ms and both image sizes.

```text
I turned project 12's bike-demand model (LightGBM, test MAE 23.76) into a FastAPI service. It reproduces exactly, and its ONNX export matches within float32 rounding. One request takes 1.7 ms native, 1.4 ms ONNX; the ONNX-only image is 292 MB, down from 1,060 MB.
```

1. **Root `README.md`**, Projects table row 13 (`README.md:62`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: FastAPI contract schema (422 on malformed), ONNX export behind a 1e-4 + relative-term parity gate, seeded paired httpx load harness (concurrency + batch curves), fresh-process RSS probes, multi-stage Docker build |` unchanged.
2. **`docs/projects/index.md`**, row 13 (`docs/projects/index.md:25`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave `<br>Pinned: …` untouched; every value in it is still accurate (2.65e-4, 1.7 / 1.4 ms, ~1,087 req/s at c=4, 31k–47k rows/s, 1,060 MB, 292 MB, ~$6.70e-06 / ~$5.20e-06, 65 W, $0.30/kWh).
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

The project README (`projects/13-model-serving/README.md`) is the other `check_headline_numbers.py` surface for 13. It is not edited here, and it already carries `1.7` ("p50 1.7 ms native"). If you take the F-13e and F-13g follow-ups, change `README.md:5-6` (0.05 → 0.0001) and `README.md:99-100` (the `previous_runs.v1` pointer) and nothing else.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** | Surprise: "I expected the model to be the slow part." Sentence two gives the microseconds-vs-2 ms gap, attributed to published benchmarks. Sentence three ("The model, it seems, is the cheap part.") tells the reader how to read the rest. There is no number in sentence one except the project name. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training` has three `###` mechanisms: cold first request → warm-up plus `/ready` → compose smoke ordering and the 20 discarded requests; two drifting services → one app and one flag → 7,200 error-free requests per backend and batch = per-row; 6.5 GB PyTorch image → tree model plus ONNX-only build → 292 MB, 3.6×, slim smoke. `eda` is bare tolerance → float32 cause → relative term → 26× inside. `evaluation` starts from the unmatched-threading failure → pinned threads and 5 repeats, then pairs four more threats with controls. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: the smoke request body (quoted), its 94.2 response, and the `atemp = 1.5` 422. `eda`: the 2.6e-4 gap on 512 rows. `training`: the warm-up code and the compose smoke. `evaluation`: the unmatched-threading run and the 60-at-once batch cells. `results`: measured cells. `conclusions`: the 2.6e-4 gap and the 6.5 GB image. Protocol names every source file (A7). |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | Checked by script with the lint's own tokenizer. The only paragraphs over 4 are the two headline paragraphs: `background` (1.7, 1.63, 2.03, 1.4, 1,087, 292) and `results` (12, 1.7, 1.63, 2.03, 1.4, 300). Small counts are spelled out ("four clients", "sixty-four"). |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | Overhead hypothesis: in full in `results` only ("likely" ×1), plus Limits; `background` and the docs opening carry ≤ 5-word pointers. One-host / shared CPU: in full in `evaluation` ("A shared CPU") and Limits, with pointers in `background` ("see Limits") and in the `results` throughput paragraph. Batch queueing: `evaluation` and Limits. Sequential runs: `evaluation` and Limits. Declared wattage: `objectives` and Limits, with one clause in `results`. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | `background`: a method to rerun, not a capacity promise. `eda`: the backends agree, and the check still rejects a real bug. `results`: plan capacity from a rerun on the real host. `conclusions`: the reusable procedure, and the open profiling question. Card numeric tokens: 0 / 0 / 1 / 0. No intervals and no run codes. |
| 7 | Every number accounted for | **Pass** | E.3: 5 numeric tokens and 9 code spans from the old `story.yaml` are absent, each with a disposition. The docs page loses 1 numeric token (a correction) and 0 code spans. All 12 table lines and all 4 image lines are byte-identical. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as a scratch `story.yaml` under `$SCRATCH/proj/13-model-serving/`, outside the repo, with a copy of `portfolio.yaml`:

- `uv run python scripts/lint_story_language.py --projects-root $SCRATCH/proj`: **0 errors, 0 warnings.**
  - Numeric density per section (cap 4.0): background 3.7, objectives 0.8, data 3.5, eda 3.6, training 1.8, evaluation 0.7 (was 13.9), results 3.5.
  - `background` is 217 / 220 words. Longest sentence: 37 words.
  - `bold-openers` 0, `plural-voice` 0, `card-numbers` 0, `formulaic-transition` 0, `figure-id-in-prose` 0, `long-sentence` 0.
- `portfolio_core.story.load_story` on the scratch copy: **schema valid**. `short_version` is **263** characters.
- `roadmap` diffed against the current file: **byte-identical**. `key_concepts` and `figure_captions` are also byte-identical.
- `check_short_copy.docs_opening_blockquote(§C)` contains `short_version`: **True**.
- Protected string (`check_headline_numbers.py` `_m13` = `f"{p50_ms:.1f}"` = `1.7`; surfaces `README.md`, `story.yaml`):
  - The new `story.yaml` carries "1.7 ms" 8 times, including the `results` headline paragraph, the `results` table (`**1.7 ms**`) and Exact numbers.
  - The project README is unchanged and carries it.
- Diagram fences: only `13-serving-pipeline` (`background`, required by `diagramSpecs.test.ts`). It is registered and used once. Five `auto-13-*` fences were removed (A1).
- Figures: the 4 caption keys are each used once (3 in `evaluation`, 1 in `results`), and the assignments are unchanged.
- No "we", "our", "us", "the owner", "the author" or "author run" in either file. No `#sec-` links.

Not run, because they need the real files in place:
- `gen_story_short.py --check`
- `check_short_copy.py --check` (README and index rows)
- `check_headline_numbers.py --check`
- `check_diagram_fences.py`
- `check_docs.py`
- `mkdocs build --strict`
- `npm test` / `npm run build`

Those are the port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`) and every backticked span from the current `story.yaml` (154 numeric, 99 code spans) and the current docs page (114 numeric, 30 code spans), then searched for each one in the new file, sign-insensitively.

**`story.yaml`: numeric tokens absent (5).**

| Old token | Disposition |
|---|---|
| `0.0003` (old `eda` card, "at most 0.0003 rentals") | Formatting variant: 2.6e-4 is in `eda` and `results`, 2.65e-4 in Exact numbers |
| `1,000` (old cards: "about a thousand requests per second", "per 1,000 predictions") | Formatting variant: "per thousand predictions", "1k" in the tables; throughput stays at 1,087 |
| `15.3` (old `training`, fit time) | **Corrected** to 16.0 s in Exact numbers (`train_run.json` `train_runtime_s` 16.004; F-13f) |
| `31,000`, `47,000` (old `evaluation` card) | Formatting variant: 30.5k / 46.9k (Exact numbers), 30,524 / 46,858 (table), and "31k–47k" in `headline` |

**`story.yaml`: code spans absent (9).**

| Old span | Disposition |
|---|---|
| `` `15.3 s` `` | Corrected (above) |
| `` `2.2/1.9 ms` `` | Formatting variant: "p95 2.2 / 1.9 ms" (Exact numbers) and the results table |
| `` `47.8/80.8 ms` `` | Formatting variant: "47.8 / 80.8 ms" (Exact numbers) and the results table |
| `` `p99` ``, `` `99%` `` | Removed, orphan definition: the Exact numbers table has no p99 column. The p99 values stay in `projects/13-model-serving/reports/results.md:14-23` |
| `` `Pydantic` `` | Case variant: "pydantic" in Protocol |
| `` `docker-slim` `` | Moved: the command is documented in `projects/13-model-serving/README.md:66`; the story names `Dockerfile.slim` |
| `` `limit = 1e-4 + 1e-5 × max(1, max|native|)` `` | Formatting variant: "Gate: 1e-4 + 1e-5 × max(1, max\|native\|), limit 6.79e-3" in Exact numbers, and in the `objectives` table |
| `` `timestamp - h` `` | Moved to the docs page (`§C`, rebuild paragraph); the story says "joins each lag on its exact timestamp" |

Note on code spans: as in batches 1–2, numeric values that the old file wrapped in backticks are kept but de-backticked (rule 5), for example `` `23.7636` ``, `` `1.7 ms` ``, `` `2.6e-4` ``, `` `292 MB` ``, `` `6.5 GB` `` and `` `562 → 1,087 → 809 → 884` ``. The search counts them as present because their text survives. The old `objectives` and `data` used `` `MAE` ``, `` `ONNX` ``, `` `LightGBM` `` and `` `Optuna` `` as code spans; they are now plain words.

**Docs page: numeric tokens absent (1). Code spans absent: 0.**

| Old token | Disposition |
|---|---|
| `1,031` ("1,031 MB venv") | **Corrected** to 1,030 MB (`docker_run.json` `venv_mb` 1030.35). In the same sentence, "2 MB model" became 1.2 MB (`models_mb` 1.22; F-13h) |

All 12 table lines (two tables, each with a header, a separator and 4 rows) and all 4 image lines are byte-identical, checked by script. `` `bench.py:287-288` `` moved from Key results prose to Artifacts and reproduction.

**Claims changed on purpose:**
- Reproduction tolerance in the docs: 0.05 → 0.0001 (F-13e). 0.05 now appears only as the v1 tolerance, in Development history and Measured alternatives.
- "kept under `previous_runs.v1` in `reports/metrics.json`" → "in `DESIGN.md` and in the git history of `reports/metrics.json` (`previous_runs.v1`, removed in commit `05ad899c`)" (F-13g).
- Overhead claim: "~2 ms p50 is mostly HTTP, JSON, and uvicorn event-loop overhead" → "most of my 1.7 ms is likely HTTP handling, JSON parsing and the uvicorn event loop … an inference from outside numbers" (F-13c).
- Old training mechanism: "Pydantic validates each request against the feature bounds" plus a diagram tour → one-app, one-flag mechanism and the quoted 422 example.
- Image arc: "Dropping torch from the serving path is what shrinks it" is kept for the full image. The 292 MB image is presented as a separate serving-only build, not as an effect of dropping torch (A8).
- Docs Key results heading: "author run" → "my run". Docs Limits gained the overhead-hypothesis, batch-queueing and full-image bullets to mirror the story. The docs gained `## How the served model is rebuilt and checked` and `## Development history`, and lost the "TL;DR:" label (its content now opens the page in "I").
- Removed:
  - 7 bold openers;
  - 7 "(X →)" `#sec-` transitions;
  - 4 figure IDs in prose;
  - diagram tours in 6 sections ("Follow the serving path in three steps", "The diagram's measurement gate uses four checks", "On the service side of the diagram…");
  - two "We…" cards;
  - three dictionary sentences ("RSS, or resident set size, is…", "TLS encrypts network traffic, authentication checks identity…", "The lockfile fixes package versions…").

  RSS keeps the plain term "fresh-process memory (RSS)" in the table.

**Values added from committed artifacts:** see A9.

**Diagram fences:**
- kept: `13-serving-pipeline` (`background`), verified against `metrics.json` (A4);
- removed: `auto-13-model-serving-1` through `-5` (A1); the specs stay registered.
