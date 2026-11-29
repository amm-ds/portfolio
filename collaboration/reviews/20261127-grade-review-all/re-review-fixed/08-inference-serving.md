# Re-review of the fixed copy: 08 LLM inference and serving (2026-11-28, read-only)

Prior record: 8.8. Pre-correction review: 8.4. Last re-review: 8.3. Re-review overall: **8.5** (up from 8.3). Sub-scores C 8.8 · L 8.7 · R 8.5 · Q 8.0 · S 7.8 · T 8.6 · V 8.8. Axes: Contents 8.75, Results 8.15, Technologies 8.30, Visualizations 8.8. Arithmetic: 34.00 / 4 = 8.50.

## Fix verification
1. STOP verdict on public docs and README: landed (`docs/projects/08-inference-serving.md:38-48`, `README.md:64-69`, `story.yaml:311-319`).
2. OLLAMA_NUM_PARALLEL note: landed (`docs:44`, `README:73`, `story:331`).
3. Tokenizer caveat: landed (`docs:46`, `README:75`, `story:330`).
4. GSM8K unused: landed (`docs:46-47`, `README:77`, `story:333`).
5. 12.7% attributed to the gate file's verdict_reason: landed (`docs:40`, `README:66`, `story:313`). The number itself is not derivable (see gap 3).
6. Grade mention removed from reader copy: landed.
7. "real traffic" reworded to eight synthetic prompts: landed (`docs:23-24`).
8. "roughly 8x" replaced with the actual ratios: landed (`docs:102-105`), and they check out against `metrics.json`.

## Remaining gaps
1. The hero and short summary still say "760 requests, zero failures" with no mention of the STOP verdict (`story.yaml:2`, `docs:6-14`, `storyShort.ts:18`, `README.md:57`, `docs/projects/index.md:20`). Copy fix.
2. `docs:102` says p95 "grows ~linearly with concurrency on every arm", but the c=8/c=1 ratios run 5.5× to 9.6×. Copy fix: "roughly in proportion (5.5–9.6×)".
3. The 12.7% cannot be derived from the committed numbers. Relative to the mean it is 12.8%; relative to run 2 it is 13.7%; relative to run 1 it is 12.1%. State the basis or use 12.8%. Copy fix (`docs:40`, `README:66`, `story:313`).
4. `src/inference_serving/quality.py` (509 lines) has no tests and feeds no result. Remove it or test it (analysis only, no new run).
5. No outside comparison. The article does not place its harness against per-token latency, throughput under a latency target, or native MLX and vLLM-on-Metal runners. Copy for the placement; a new run is needed to close the gap.
6. The date mismatch (gate file "2026-11-16 run" vs raw `started_at` 2026-10-15) is noted only in `story.yaml:317-319`. Add it to docs and README. Copy fix.

## Verified (recomputed from committed files)
- c=8/c=1 p95 ratios: gpt-oss 5.5×, qwen3:32b 6.2×, gemma4 MLX 6.4×, qwen3.6 9.6×.
- 760 requests (19 cells × 40), zero failures, schema and quality rates 1.0.
- Cost: $0.12 per 1M tokens matches.
- MoE vs dense throughput: ~7× matches.
- Engine panel: 2.94× throughput; p95 2.47 s vs 7.12 s.
- Mean output length 34–45 tokens.
- Gate file: drift +20.5% and +6.01%, verdict STOP, Ollama 0.40.4 → 0.40.17.

## Contradicted
- The 12.7% figure (gap 3).
- "~linearly" (gap 2).

## SOTA check (one search, 2026-11-28; pages not opened, points from search results)
- arXiv 2511.05502: native MLX highest sustained throughput; both trail vLLM on NVIDIA. The project has no native MLX or MLC arm.
- arXiv 2601.19139: native MLX 21–87% above llama.cpp; the project's 2.9× result is confounded by quantization, and the article states this.
- arXiv 2609.19169 (SiliconBench): throughput still rising at c=16; the project's throughput is flat or falling through c=8 and the article does not ask whether that is Ollama-specific.
- Standard methodology reports sustained throughput under latency targets and per-token time; the project reports neither.

## Gates run by reviewer
- `uv run --frozen pytest` in project 08: 18 passed.
- `lint_story_language.py`: exit 0, no warnings for project 08.

## Not run
No benchmark, `dvc repro`, or hosted calls. The STOP result was checked from the hand-assembled gate file only. No files edited; nothing committed.
