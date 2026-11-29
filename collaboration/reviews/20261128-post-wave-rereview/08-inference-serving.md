# Post-wave re-review: 08 LLM Inference & Serving (2026-11-29, read-only)

Project: 08-inference-serving — LLM Inference & Serving
Prior grade (record): 8.8 (owner decision, commit f26bf9d9); last reviewer score 8.5 (re-review-fixed, 2026-11-28)
Sub-scores: C 8.9 · L 8.8 · R 8.6 · Q 8.0 · S 7.9 · T 8.6 · V 8.8
Axes: Contents 8.85 · Results 8.25 · Technologies 8.30 · Visualizations 8.8
Overall: 8.5 — (8.85 + 8.25 + 8.30 + 8.8) / 4 = 34.20 / 4 = 8.55, midpoint rounded down to 8.5
Verdict vs prior: same as the last review (8.5). The wave fixed the STOP verdict in the hero and removed the 12.7% figure from reader copy. Nothing in code or evidence changed, and three copy claims still overstate what the artifacts show.

## Why each sub-score is below 9.0

- **C 8.9:** The structure is complete and the STOP verdict now appears in the hero. Two claims are still loose. "Five setups" does not match the seven model tags in `metrics.json`. The copy also says `report` re-aggregates the percentiles offline, but it only re-renders the precomputed cells.
- **L 8.8:** The language lint passes with no warnings for 08. "Roughly ties mid-tier dense models" is vague and rests on a hypothetical rate card. The latency figure's caption talks about throughput, which that chart does not show.
- **R 8.6:** Every headline number I recomputed matches. However, the result comes from a single run whose re-measurement gate returned STOP, and no cell has a repeat interval. The "local stack wins" cost claim compares against made-up prices.
- **Q 8.0:** 18 tests pass. `quality.py` (509 lines) is still untested and dead for the results. `RequestRecord` has no `concurrency` or `engine` field, so cells can be rebuilt only from record order. No test checks that cells equal `build_cell` applied to the records.
- **S 7.9:** The article has no outside placement. It does not compare against native MLX, vllm-metal, or SiliconBench-style concurrency results, and it does not cite real hosted prices. Real prices contradict the gpt-oss cost framing.
- **T 8.6:** The stack is sound: DVC, pydantic schemas, a fake-server ASGI test, a remeasure gate CLI and `_meta` provenance. Two things hold it back. The gate artifact was assembled by hand, and its run-1 cell record was overwritten.
- **V 8.8:** Both figures are accurate and readable. The docs caption on the latency chart claims a throughput pattern that is not plotted. In that chart the qwen3.6 line sits close to the gpt-oss line, and the lines suggest values at c=3/5/6/7, which were not measured.

## Remaining gaps to 9.0 (ranked)

1. **Cost claim rests on a hypothetical rate card** — `docs/projects/08-inference-serving.md:92-95`, `params.yaml:57-66`.
   - Fix (copy-only): replace "the local stack wins on the MoE arm and roughly ties mid-tier dense models" with a comparison against dated public prices, and name the arm.
   - qwen3.6-35B-A3B hosted output is about $0.89–1.00/1M (Artificial Analysis provider page, checked 2026-11-29). Local is $0.12, so it is cheaper on electricity alone.
   - gpt-oss-20b on OpenRouter is about $0.085–0.14/1M (checked 2026-11-29), which is **cheaper** than the local $0.21. Say so.
   - Keep "electricity only; excludes hardware".
2. **"Re-aggregate offline with `report`" is overstated** — `docs:35-36`, `README.md:47-50`, `story.yaml:28-29,124-125`.
   - `cli.report` → `build_report` reads `run.cells` and never calls `build_cell` on `records`.
   - Fix (new analysis, no run): add a test that splits `data/bench_run.json` records into the 19 cells (40 each, in cell order) and asserts `build_cell(...) == cells`. I did this by hand and all 19 cells match. Then reword the claim to "a test re-derives every cell from the raw records".
   - Also add `concurrency` and `engine` to `RequestRecord` (`src/inference_serving/schemas.py:32-43`) for future runs.
3. **No outside placement** — `docs:47-48`, `story.yaml:319-320`.
   - Fix (copy-only): add one paragraph that places the result in the published work.
   - arXiv 2511.05502: MLX has the highest sustained throughput, while llama.cpp and Ollama have limited batching.
   - vllm-metal v0.28 (vllm.ai blog, 2026-09-22): concurrent serving on Apple Silicon.
   - SiliconBench (NeurIPS 2026 poster): concurrency up to 16.
   - State that the flat or falling throughput through c=8 may be specific to Ollama, and that this run does not test a batching server.
4. **Untested dead module** — `src/inference_serving/quality.py:1-509`, wired at `cli.py:24,113-290`.
   - Fix (no run): either delete `quality.py` and the `quality_subset`, `quality_eval` and `quant_pair` commands, or add fixture tests for its parsing and scoring. Keep the disclosure in step with whichever you choose.
5. **"Five setups" count is ambiguous** — `docs:7`, `story.yaml:2,47-48,166-169`, `storyShort.ts:18`, `cardCopy.ts:28`, `docs/projects/index.md:20`.
   - The grid has 7 model tags. The `story.yaml:166-169` list leaves out `gemma4:31b-mlx` and merges Q8_0 and QAT into one setup.
   - Fix (copy-only): say "seven model builds (five model families/configurations)", or list the five explicitly once.
6. **Latency caption describes data that is not plotted; gate date mismatch only in story** — `docs:61`, `docs:39-48`, `README.md:64-68`.
   - Fix the caption (copy-only) to: "p95 rises roughly linearly with concurrency on every arm (c=8/c=1 ratio 5.5–9.6×); whiskers span p50–p99." Move the throughput sentence to the text.
   - Add the story's note (`story.yaml:316-318`) to the docs and README: the gate file labels the committed run 2026-11-16, but the raw `started_at` is 2026-10-15.
   - Minor: `params.yaml:37` says "Q8_0 vs 4-bit". Align it to "unrecorded MLX quantization", as `DESIGN.md:61` does.

Out of reach without a funded run: a quiet-window re-measurement to clear STOP, a same-quant cross-runner pair, and repeat intervals per cell.

## Verified claims (recomputed from committed files)

- 19 cells × 40 = 760 records, 0 errors, 760/760 schema-valid and keyword-OK (`data/bench_run.json`). `metrics.json` cells equal `bench_run.json` cells exactly.
- All 19 cells re-derived from the raw records (nearest-rank p50/p95, total tokens, agg tok/s = tokens / wall time): exact match.
- qwen3.6 at c=1: p95 0.81 s, p50 0.63 s, 67.73 tok/s. Electricity cost 0.1 kW × (1e6 / 67.73 / 3600) h × $0.30 = $0.123. gpt-oss $0.21, gemma4 $0.45, qwen3:32b $0.83, Q8_0 $1.30: all match.
- c=8/c=1 p95 ratios: 5.5× (gpt-oss), 6.2× (qwen3:32b), 6.4× (gemma4), 9.6× (qwen3.6). Match.
- MoE vs dense 67.7 / 9.6 = 7.05× (~7×). Engine panel 18.79 / 6.43 = 2.92×, p95 2.47 vs 7.12 s. QAT vs Q8_0 9.83 / 6.43 = +53%. qwen3.6 throughput drop c=1→8 = 25.8% (~26%). n=40 p99 = max. All match.
- Gate file: +20.5% and +6.01% drift, STOP, Ollama 0.40.4 → 0.40.17. Matches the copy.

## Unverified or contradicted

- `docs:93-94` "local stack wins on the MoE arm": true for qwen3.6 against real prices, false for gpt-oss (also MoE) against real OpenRouter prices.
- `docs:35-36`, `README.md:49-50`: `report` does not re-aggregate (see gap 2).
- `docs:27` "128 GB unified memory" and `story.yaml:23` "quiet machine": not recorded in any committed artifact (the platform string has no RAM; there is no load record for the original run).
- `remeasure_gate.json` `verdict_reason` "12.7%": still not derivable (12.1–13.7% depending on the base). It is now confined to the artifact.

## SOTA check (WebSearch, 2026-11-29)

- arXiv 2511.05502 (https://arxiv.org/abs/2511.05502): MLX gives the highest sustained throughput; Ollama trails, and llama.cpp and Ollama have limited batching. The project has no native MLX-LM, MLC or batching arm and does not cite this.
- vllm-metal v0.28 (https://vllm.ai/blog/2026-09-22-vllm-metal-v0-28-0): concurrent serving now exists on Apple Silicon. The project's flat throughput is not compared with a batching server.
- SiliconBench (https://neurips.cc/virtual/2026/poster/139658): measures c=1/8/16 across ten Apple Silicon stacks. The project stops at c=8 on one stack.
- Prices: OpenRouter gpt-oss-20b (https://openrouter.ai/openai/gpt-oss-20b/pricing) about $0.085–0.14/1M output. Artificial Analysis qwen3.6-35B-A3B providers (https://artificialanalysis.ai/models/qwen3-6-35b-a3b/providers) about $0.89–1.00/1M. These are search snippets; the pages were not opened.

## Tests and gates run

- `uv run --frozen pytest` (project 08): 18 passed, exit 0.
- `uv run --frozen python scripts/lint_story_language.py`: exit 0, 0 errors, no warnings for 08.

## Stop conditions

No benchmark, `dvc repro`, seal_read, or hosted call was run. `data/bench_run_repeat.json` was not opened. No files were edited apart from this report. No git mutations.
