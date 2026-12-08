# 08 · LLM Inference & Serving

**Domain:** LLM Systems · **Data:** fixed 8-prompt structured-output
benchmark (synthetic task, no download) · **Status:** working showcase on
the standard platform

> One laptop, seven LLM serving setups, 760 requests, zero failures; the
> re-measurement gate returned STOP. The 4-bit MoE records 0.81 s p95 latency
> (0.63 s median) at about $0.12 per 1M output tokens (electricity only).
> Reuse the harness to re-measure target hardware.
>
> Anyone deciding between local and cloud LLM serving usually gets vendor
> rate cards, not measurements of the stack they would actually run.
> Headline: on this laptop the 4-bit MoE is the fastest setup at ~$0.12 per 1M output tokens
> with single-digit-second p95 through concurrency 8 — measured on the real
> endpoint, 760 requests, zero failures; the re-measurement gate returned STOP.
>
> [Case study source and figure specs on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving)

Every project in this portfolio serves LLMs through one local Ollama
endpoint (ADR-0004 — no redundant gateway, see the project's DESIGN.md), and
this benchmark is where that stack gets measured. An async load driver exercises models, quantizations,
runners, and concurrency levels on a fixed structured-output task with
validated schemas. The measurements describe eight synthetic prompts, not
production traffic.

## Key results (real run, Ollama 0.40.4, Apple-Silicon Mac; author-reported 128 GB, unrecorded in JSON)

Full run: 19 cells, **760 requests, zero failures, schema-valid rate 1.00 and
keyword-quality 1.00 in every cell** (8 fixed prompts x 5 repeats per cell,
`temperature 0`, `max_tokens 128`, reasoning disabled). One caveat before
reading on: these numbers are a single **author run** on one machine — host
memory and load were not recorded in `data/bench_run.json`. The raw full-grid
record is committed at
[`data/bench_run.json`](https://github.com/amm-ds/portfolio/blob/main/projects/08-inference-serving/data/bench_run.json)
(760 requests, 2026-10-15). An offline test re-derives latency percentiles,
token totals, and rates for all 19 published cells from those raw records (cell
wall time is taken from the stored cell); `report` only re-renders the cells
already stored in the run. A per-cell bootstrap over the 40 committed request
latencies (`reports/latency_bootstrap.json`, 2,000 resamples, seed 42) bounds
the headline qwen3.6 c=1 p95 at **0.81 s [0.77, 1.01]** (p50 0.63 s [0.61,
0.68]), while the re-measurement gate's +6.0% to +20.5% (+6% to +20%, one-sided)
run-to-run drift bounds aggregate throughput (67.7 tok/s) and the electricity
figure (≈ $0.10–$0.12/1M). With n=40, the p95 bootstrap upper bound equals the
cell maximum, so it is coarse. The 2.9× and +53% ratio bounds assume similar
drift on both cells. Regenerate on your hardware with
`bench --full && report` and compare cell-for-cell.

**Re-measurement verdict: STOP.** The hand-assembled
`reports/remeasure_gate.json` records run 1 at +20.5% drift, beyond the ±10%
tolerance, and run 2 at +6.0%. The host moved from Ollama 0.40.4 to 0.40.17 and
carried sustained co-tenant load; per E10, the rest of the grid was not run. The
committed results are therefore not a successfully reproduced result on that
host. The gate file labels the committed run 2026-11-16, but the raw record's
`started_at` is 2026-10-15; the latter is the run date.
`OLLAMA_NUM_PARALLEL` was not recorded, so the server-side parallel-request
setting cannot be reconstructed. Output tok/s is not like-for-like across
tokenizers. The untested, unused GSM8K quality-eval and quant-pair path was
removed; it produced none of these results.

For outside placement, [Shrivastava et al. (arXiv:2511.05502)](https://arxiv.org/abs/2511.05502)
report the highest sustained throughput for MLX among five Apple-Silicon
runtimes under their settings, with Ollama behind. [vllm-metal v0.28](https://vllm.ai/blog/2026-09-22-vllm-metal-v0-28-0)
adds scheduled concurrent serving on Apple Silicon, while [SiliconBench](https://neurips.cc/virtual/2026/poster/139658)
evaluates nine engines through concurrency 16 with speed, memory, and fidelity
checks. Their hardware, models, and tasks differ, so they are context rather
than a like-for-like baseline. The flat or falling throughput here may be
Ollama-specific; this run does not test a batching server.

Each cell shows p95 latency in seconds / aggregate output tok/s for that
model at the given concurrency; the bold row is the fastest arm at every
concurrency — this is a cross-model grid, not a run ladder, so no Δ column.

| model | runner | c=1 | c=4 | c=8 |
|---|---|---|---|---|
| **qwen3.6:35b-a3b-q4_K_M (MoE) ← best** | **llamacpp** | **0.81 s / 67.7** | **3.86 s / 52.3** | **7.80 s / 50.2** |
| gpt-oss:20b (MXFP4) | llamacpp | 1.64 s / 36.8 | 4.80 s / 39.5 | 9.04 s / 40.0 |
| gemma4:31b (dense) | mlx | 2.52 s / 17.6 | 8.28 s / 18.4 | 16.06 s / 18.5 |
| qwen3:32b (dense, --full) | llamacpp | 5.06 s / 9.6 | 16.31 s / 9.6 | 31.27 s / 9.4 |

![p95 rises roughly linearly with concurrency on every arm (c=8/c=1 ratio 5.5–9.6×); whiskers span p50–p99. Lines connect measured rungs and do not add measurements between them.](../assets/projects/08-inference-serving/latency_concurrency.png){ width="100%" }

![Mean time to first token and aggregate output throughput for the primary models at measured concurrency rungs 1, 2, 4, and 8.](../assets/projects/08-inference-serving/toks_per_s.png){ width="100%" }

Engine panel (gemma4:31b family, concurrency 1): **MLX (unrecorded quantization) beats GGUF Q8_0
on llama.cpp 2.9x on tok/s** (18.8 vs 6.4) with p95 2.47 s vs 7.12 s — but
quant is confounded (the registry has no same-quant cross-runner pair), so
this reads as engine+packaging, not a pure runner race. In plain words: the
two engines were tested on differently compressed model files, so the
number bundles the engine with the file format — it identifies the best
combination, not which engine is intrinsically faster.

![MLX (unrecorded quantization) beats GGUF Q8_0 on llama.cpp by 2.9x on tok/s (18.8 vs 6.4) with p95 2.47 s vs 7.12 s at concurrency 1.](../assets/projects/08-inference-serving/engine_panel.png){ width="100%" }

Quality-vs-quant (same llama.cpp runner, concurrency 1): **QAT-int4 holds
1.00 schema-valid and 1.00 keyword quality while running 53% faster than
Q8_0** (9.8 vs 6.4 tok/s). The speed gap is measured; the quality result is a
bounded schema/keyword tie, not evidence that quantization never hurts
quality on other tasks.

| dimension | setup |
|---|---|
| task | fixed structured output: validated pydantic `Answer` (one sentence + confidence + citation) over 8 fixed prompts |
| harness | asyncio + httpx streaming against Ollama `/v1/chat/completions`, `json_schema` response_format, semaphore concurrency 1/2/4/8, 5 repeats/cell, cooldown between cells |
| metrics | nearest-rank p50/p95/p99, TTFT, aggregate + per-request tok/s, schema-valid rate, keyword quality rate, failures |
| engines | llama.cpp (GGUF) vs MLX (safetensors) — auto-selected by Ollama 0.40.4 from the artifact, verified via `/api/ps` `runner` (no override env on this build) |
| models | qwen3.6:35b-a3b-q4_K_M, gemma4:31b, gpt-oss:20b; `--full` adds qwen3:32b, gemma4:31b-it-q8_0 / -qat / -mlx |

## Cost

API cost is **$0** (local inference). Amortized electricity at the measured
best tok/s (declared assumptions: 100 W system draw, $0.30/kWh): qwen3.6 MoE
**$0.12 per 1M output tokens**; gpt-oss:20b $0.21; gemma4:31b $0.45;
qwen3:32b $0.83; gemma4:31b-it-q8_0 $1.30. Dated hosted output prices checked
2026-11-29 start at **$0.40/1M** for Qwen3.6-35B-A3B in the [LiteLLM provider
catalog](https://models.litellm.ai/models/qwen3.6-35b-a3b) and **$0.085/1M**
for gpt-oss-20b on [OpenRouter](https://openrouter.ai/openai/gpt-oss-20b/pricing).
The local qwen3.6 arm is therefore cheaper on electricity alone, but hosted
gpt-oss-20b is cheaper than its local $0.21 estimate. These are output-token
prices, not matched-task benchmarks; the local figures exclude hardware and
input tokens.

## What the numbers say

- **Aggregate throughput does not rise with concurrency here**: tok/s is flat
  (gemma4, gpt-oss, qwen3:32b) or declining (qwen3.6: 67.7 -> 50.2) as
  concurrency rises. This run does not isolate memory bandwidth, batching, or
  another cause.
- **p95 grows ~linearly with concurrency** on every arm: the c=8/c=1 p95
  ratios are 5.5× (gpt-oss), 6.2× (qwen3:32b), 6.4× (gemma4 MLX), and 9.6×
  (qwen3.6 MoE). Single-user p95 is the honest interactive SLO; the serving
  layer's job is keeping that slope shallow.
- **MoE vs dense at similar total size**: qwen3.6's 3B-active MoE serves
  ~7x the tok/s of dense qwen3:32b.
- **Reasoning defaults are a serving concern**: qwen3.6 defaults to thinking
  mode, which silently burned the entire 128-token budget (0 valid answers);
  `reasoning_effort: none` (per-model override, `low` for gpt-oss) makes the
  decode bounded and took schema-valid rate to 1.00.

## Architecture

The bench harness pipeline moves one fixed prompt suite through an async
load driver into the Ollama endpoint, validates every answer into the
`Answer` schema, aggregates per-cell metrics, and renders report plus
figures:

```mermaid
graph LR
    S[prompt suite] --> D[async load driver]
    D -->|concurrency 1-8| E[Ollama endpoint]
    E -->|llama.cpp / MLX| A[validated Answer schema]
    A --> M[cell metrics]
    M -->|p50, p95, tok/s| R[report + figures]
```

- **Benchmark harness** (`src/inference_serving/bench.py`) — async load
  driver over Ollama's OpenAI-compatible endpoint; fixed prompt suite;
  per-(model, engine, concurrency) cells with semaphore concurrency;
  runner auto-detection via `/api/ps`; `json_schema` response_format with a
  one-shot fallback to instruction-based JSON (surfaced as a run note).
- **Aggregation** (`build_cell`, pure) — nearest-rank percentiles, aggregate
  and per-request tok/s, schema-valid/quality rates, failures; unit-tested
  from fixture records.
- **Report** (`report.py` + `figures.py`) — themed plotly figures with
  takeaways (latency-vs-concurrency, tok/s bars, quality-vs-quant, engine
  panel), headline + cost tables, `metrics.json`, `report.html` — all offline
  from `data/bench_run.json`.
- **Config** (`BenchConfig` mirrors `params.yaml`, ADR-0002) — models, arms,
  concurrency levels, cost assumptions; bounded default vs `--full` cell plan.

## Where things live

- Code + design: [projects/08-inference-serving](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving) —
  CLI `prepare | bench [--full] | report`, DVC stages in `dvc.yaml`
- Options & rationale: [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving/DESIGN.md)

## Limits

- All measurements come from one local Apple-Silicon host (`Ollama 0.40.4`); the committed re-measure gate returned `STOP` (+20.5% one-sided p95 drift), so absolute latencies are single-host snapshots rather than portable SLAs.
- Quality checks (`json_schema` + keyword checklists) saturate at 100% across arms and act as a correctness guardrail rather than a broad capability benchmark.

## Reproduce

```bash
cd projects/08-inference-serving
ollama pull qwen3.6:35b-a3b-q4_K_M gemma4:31b gpt-oss:20b   # bench arms
ollama pull qwen3:32b gemma4:31b-it-q8_0 gemma4:31b-it-qat gemma4:31b-mlx  # --full arms
uv run python -m inference_serving.cli prepare
uv run python -m inference_serving.cli bench      # bounded (<45 min)
uv run python -m inference_serving.cli bench --full
uv run python -m inference_serving.cli report     # offline → reports/
```

Tests are fully offline (fixture math + fake-server ASGI integration):
`uv run pytest projects/08-inference-serving/tests`
