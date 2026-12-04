# LLM Inference & Serving

**Working showcase.** The portfolio's LLM inference & serving benchmark: an
async load driver measures the real serving stack (local Ollama,
ADR-0004 — no redundant gateway, see [DESIGN.md](DESIGN.md)) across models,
quantizations, runners (llama.cpp vs MLX on Apple Silicon), and concurrency
levels, on a fixed structured-output task with validated schemas.

- Problem: what do latency percentiles, throughput, structured-output
  reliability, and cost per token actually look like on a local serving stack?
- Design: [DESIGN.md](DESIGN.md)
- Story: [story.yaml](story.yaml) (served at `/projects/08-inference-serving/story`)

## Benchmark design

- **Fixed task**: every request must return a validated pydantic `Answer`
  (one-sentence answer + confidence in [0,1] + citation) over 8 fixed prompts,
  `temperature 0`, bounded output tokens (`max_tokens`), reasoning disabled
  (`reasoning_effort: none`; gpt-oss needs `low` — per-model override).
- **Cells**: (model, concurrency) with concurrency 1/2/4/8 via asyncio
  semaphore, 5 repeats of the prompt suite per cell, cooldown between cells.
  Metrics per cell: p50/p95/p99 latency (nearest-rank), TTFT, aggregate +
  per-request output tok/s, schema-valid rate, keyword quality rate, failures.
- **Engines**: llama.cpp (GGUF) vs MLX (safetensors). This Ollama build
  auto-selects the runner from the artifact — verified via `/api/ps` `runner`
  (no `OLLAMA_RUNNER` env exists here; MLX comes from `-mlx` tags). No MLX
  build exists for qwen3.6 — recorded as a data point, not forced.
- **Models**: qwen3.6:35b-a3b-q4_K_M (MoE), gemma4:31b (dense, MLX),
  gpt-oss:20b (MXFP4); `--full` adds qwen3:32b (dense baseline),
  gemma4:31b-it-q8_0 / -qat (quality-vs-quant on the same runner) and
  gemma4:31b-it-q8_0 vs gemma4:31b-mlx (engine panel; quant confounded).

## CLI

```bash
uv run python -m inference_serving.cli prepare   # materialize data/prompts.json
uv run python -m inference_serving.cli bench      # bounded run (<45 min target)
uv run python -m inference_serving.cli bench --full  # all arms
uv run python -m inference_serving.cli report     # offline figures + report.html
# or the full DVC pipeline:
uv run dvc repro
```

`bench` needs a live Ollama with the models pulled; `report` is offline.
DVC: `prepare → bench (--full) → report` (`dvc.yaml`).

The raw full-grid record behind the committed aggregates is versioned at
`data/bench_run.json` (760 requests, 2026-10-15; narrow ignore exception,
force-added like the 02 sidecar). An offline test re-derives every published
cell from those records; `report` re-renders the precomputed cells without
re-aggregating them.

## Results

Author run, one laptop (Apple Silicon): 19 cells / 760 requests / 0 failures.
**MLX ≈ 2.9× GGUF tok/s** on the same model family (MLX quantization unrecorded); a 4-bit mixture-of-experts model
records 0.81 s p95 latency (0.63 s median) at about $0.12 per 1M output tokens
(electricity only: measured 67.7 aggregate output tok/s on that cell, declared
100 W system draw at $0.30/kWh — the
assumptions behind the figure, not a metered bill). Project 13 assumes 65 W for a lighter CPU load on the same class of laptop; neither wattage is measured. Aggregates in `reports/metrics.json`; the re-aggregable
record in `data/bench_run.json`.

## Limits

The hand-assembled `reports/remeasure_gate.json` records **STOP**. Run 1 drifted
+20.5%, beyond the ±10% tolerance; run 2 passed at +6.0%. The host moved from
Ollama 0.40.4 to 0.40.17 and carried sustained co-tenant load; per E10, the rest
of the grid was not run. The committed results are therefore not a successfully
reproduced result on that host. The gate file labels the committed run
2026-11-16, but the raw record's `started_at` is 2026-10-15; the latter is the
run date.

Numbers are hardware-specific — one machine, one Ollama build — so the
reusable asset is the harness for re-measuring any stack on target hardware,
not the constants. `OLLAMA_NUM_PARALLEL` was not recorded, so the server-side
parallel-request setting cannot be reconstructed. Output tok/s is not
like-for-like across tokenizers. The schema and keyword checks tie at 1.00 on
this bounded task; they do not establish broader quality or prove quantization
is harmless. The untested, unused GSM8K quality-eval and quant-pair path was
removed; it produced none of these results. No MLX build exists for qwen3.6
(recorded as a data point, not forced).

## Tests

Offline only: percentile/tok-s math from fixture records, a raw-record check
over all 19 committed cells (re-derives latency percentiles, token totals, and
rates from the 760 raw records; cell wall time is taken from the stored cell),
per-cell latency bootstrap verification (`reports/latency_bootstrap.json`),
offline report build parity against `reports/metrics.json`, output validation,
config/params round-trip, and a fake-server integration test (stub ASGI
mimicking Ollama's streaming endpoint via httpx ASGITransport) covering the
full request→SSE-parse→aggregate→BenchRun path.

```bash
uv run pytest projects/08-inference-serving/tests
```

## Common errors

| symptom | cause | fix |
|---|---|---|
| `bench` fails with a connection error or "model not found" | it drives a live Ollama — the daemon must run and the cell models must be pulled | start Ollama, then `ollama pull qwen3.6:35b-a3b-q4_K_M`, `ollama pull gemma4:31b`, `ollama pull gpt-oss:20b` (`--full` adds the remaining arms); `report` stays offline |

## Cost

API cost is $0 (local). The report adds an amortized-electricity estimate
(measured tok/s, declared 100 W / $0.30-per-kWh assumptions). The docs compare
it with dated, linked hosted prices; no hypothetical cloud rate card remains.

## Figures

Headline set (committed Plotly JSON specs):

| figure | file |
|---|---|
| engine panel | [reports/figures/engine_panel.json](reports/figures/engine_panel.json) |
| latency concurrency | [reports/figures/latency_concurrency.json](reports/figures/latency_concurrency.json) |
| toks per s | [reports/figures/toks_per_s.json](reports/figures/toks_per_s.json) |

Detail — quality (saturated smoke check; ties at 1.00; does not establish quality):

| figure | file |
|---|---|
| quality quant | [reports/figures/quality_quant.json](reports/figures/quality_quant.json) |

