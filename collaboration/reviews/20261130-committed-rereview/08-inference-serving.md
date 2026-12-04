# Committed-tree re-review: 08 LLM Inference & Serving

Date: 2026-11-30 (read-only, HEAD 2c23aa20)
Project: `projects/08-inference-serving`, `docs/projects/08-inference-serving.md`
Previous reviewer score: 8.5 (post-wave re-review, 2026-11-29)

## Scores

| axis | sub-scores | axis score | reason |
|---|---|---|---|
| Contents | C 9.0 · L 8.8 | **8.9** | The story is complete and consistent across README, docs, and story. STOP, confounds, saturation, and unrecorded `OLLAMA_NUM_PARALLEL` are disclosed. But "quiet machine" and "128 GB" are stated as fact with no committed record behind them. |
| Results | R 8.7 · S 8.0 | **8.35** | Every headline number matches the committed JSON, and a test rebuilds all 19 cells. But tok/s takes wall time from the stored cell, the gate returned STOP, and no headline has an interval, even though the gate shows 6–20% run-to-run drift. |
| Technologies | Q 8.5 · T 8.7 | **8.6** | 19 offline tests pass, the dead quality module is gone, and the fake-server ASGI test is good. But `cli.py` has 0% coverage and `report.py` 31%, and the README figure links point to gitignored HTML. |
| Visualizations | V 8.8 | **8.8** | Four accurate figures with titles that state the takeaway. The latency chart uses a linear concurrency axis whose lines run through unmeasured rungs, and its p50–p99 whiskers sit around p95. The docs page embeds only 2 of the 4 figures. |

**Overall: 8.7** = (8.9 + 8.35 + 8.6 + 8.8) / 4 = 34.65 / 4 = 8.6625, which rounds to 8.7. This is not a midpoint, so the round-down rule does not apply.

Verdict vs prior: up from 8.5 to 8.7. All six ranked gaps from the 2026-11-29 review are closed:
- the cost copy now uses dated hosted prices;
- a raw-record rebuild test exists;
- outside placement was added;
- `quality.py` was removed;
- "seven setups" is now the count;
- the caption and gate date were fixed.

## Gaps to 9.0 (ranked)

1. **No uncertainty on any headline number, although the gate measured large run-to-run drift (S).**
   - The gate file records run-to-run drift of +6.0% to +20.5% on the headline cell (`reports/remeasure_gate.json:17-26`). Even so, these numbers are given as point values:
     - $0.12/1M and 67.7 tok/s (`docs/projects/08-inference-serving.md:9,14,102`);
     - 2.9× and +53% (`story.yaml:170,265`);
     - the "flat or slightly rising" gpt-oss trend, 36.8 → 40.0 = +8.6% (`story.yaml:188-190`, `docs:114-117`).
   - The gpt-oss trend is smaller than the measured drift, so the copy should not call it a trend.
   - Fix (offline, no new run): a per-cell bootstrap over the 40 committed request latencies in `data/bench_run.json` for p50/p95. State in one sentence that the gate's ±20% drift bounds tok/s and the $ figure (≈ $0.10–0.12). Reword the gpt-oss "slightly rising" as "flat within run-to-run drift".

2. **Host-state claims have no committed record (L).** The copy says the committed run was on a "quiet" machine with "128 GB" of memory:
   - `story.yaml:23,40,48,246,288,355-356`;
   - `docs/projects/08-inference-serving.md:27`.
   - Neither fact appears in `data/bench_run.json`: its `platform` is only `macOS-26.5-arm64-i386-64bit`, and it has no load or memory field. The only other source is the hand-written `remeasure_gate.json:9` ("quiet machine"), which also carries the wrong date (2026-11-16).
   - The gate later found heavy co-tenant load on the same host, so "quiet" is a claim that matters.
   - Fix (copy-only): say "the author reports a quiet machine; load and memory were not recorded". Optionally record `sysctl hw.memsize` and load average in `BenchRun` for future runs.

3. **"Exact rebuild of all 19 cells" is partly circular for throughput (R/Q).**
   - `tests/test_bench_math.py:114-121` passes `wall_time_s=expected.wall_time_s` from the stored cell. So `agg_tok_per_s`, which drives 67.7 tok/s, $0.12, 2.9×, 53%, and 7×, is not re-derived from the records.
   - The legacy records also lack `engine` and `concurrency`, so the test maps records to cells by position (`:108-113`).
   - The copy says otherwise: `README.md:85-86` ("exact rebuild of all 19 committed cells"), `docs:35-36`, `story.yaml:28-29,124-125`.
   - Fix (copy-only): "re-derives latency percentiles, token totals and rates from the raw records; cell wall time is taken from the stored cell".

4. **README figure links are broken on GitHub (T/V).**
   - `projects/08-inference-serving/README.md:113-121` links `reports/figures/*.html`, but `reports/.gitignore:3` ignores `/figures/*.html`. Only the `.json` specs are committed.
   - `docs/projects/08-inference-serving.md:18` promises "interactive figures on GitHub".
   - Fix: link the showcase story route or the committed `.json`, or commit the HTML under the existing narrow-exception rule; reword the docs link.

5. **Report and CLI paths have no tests (Q).** With `--cov=inference_serving`:
   - `cli.py` 0% (lines 11-149);
   - `report.py` 31% (18-29, 52-118);
   - `figures.py` 50%.
   - Nothing tests that `reports/metrics.json` cells equal `bench_run.json` cells. I checked by hand and they match.
   - Fix: one offline test that runs `build_report` into `tmp_path` from the committed `bench_run.json` and asserts that the `metrics.json` cells equal the run cells, and that the 4 figure JSONs plus `report.html` are written.

6. **Latency chart encoding (V).**
   - In `reports/figures/latency_concurrency.json` (and the docs PNG), x is linear 1–8, so lines run through the unmeasured c = 3, 5, 6 and 7. The alt text admits this (`docs:72`), but the chart still draws it.
   - At low concurrency the qwen3.6 and gpt-oss lines overlap.
   - Whiskers that span p50–p99 around a p95 marker are non-standard.
   - The docs page embeds `latency_concurrency` and `engine_panel` but not `toks_per_s`, which is the figure behind the "7×" and the flat-throughput claim (`docs:114-121`).
   - Fix: categorical or log2 x-axis with markers only, or small multiples. Embed the `toks_per_s` PNG.

7. **Minor overclaims and inconsistencies (L).**
   - Root `README.md:57` stack cell says "quantization frontier". There is one Q8_0-vs-QAT pair, and the quality check is saturated, so "frontier" overstates it.
   - The `remeasure_gate.json` `verdict_reason` says "disagree with each other by 12.7%". From the file's own values: 81.64 / 71.80 is 13.7%, the pp gap is 14.5, and the gap over the mean is 12.8%. It is not reader-facing, but it should state its formula.

Excluded per owner decision: the quiet-window re-measurement to clear STOP (Part B new run). Also not counted: a same-quant cross-runner pair (no such registry build exists).

## Verified claims (recomputed from committed files)

- `data/bench_run.json`: `started_at` 2026-10-15, Ollama 0.40.4, `full: true`, 19 cells, 760 records, 0 failures, schema-valid and quality 1.00 in every cell. Each cell in `reports/metrics.json` equals the matching `bench_run.json` cell exactly; `metrics.json` `ollama_version` is 0.40.4.
- qwen3.6 c=1: p50 0.6315, p95 0.8114, p99 1.0078 s, 67.73 tok/s. c=8: p95 7.7998 s, 50.24 tok/s. The drop from c=1 to c=8 is 25.8% (~26%).
- Electricity at 100 W and $0.30/kWh, at each arm's best tok/s: qwen3.6 $0.123, gpt-oss $0.208 (c=8, 39.96 tok/s), gemma4 $0.450, qwen3:32b $0.833, gemma4 q8_0 $1.295. All match the docs (`docs:101-103`).
- c=8/c=1 p95 ratios: gpt-oss 5.5×, qwen3:32b 6.2×, gemma4 MLX 6.4×, qwen3.6 9.6×. All match.
- Engine panel: 18.79 / 6.43 = 2.92× (2.9×), p95 2.47 vs 7.12 s. QAT vs Q8_0: 9.83 / 6.43 = +52.8% (53%). MoE vs dense qwen3:32b at c=1: 67.73 / 9.56 = 7.08× (~7×). p95 ratio qwen3:32b / qwen3.6 = 6.2× (story "about 6×").
- Mean output length by cell: 1373/40 = 34.3 to 1810/40 = 45.25 tokens (story "34–45"). With n=40, nearest-rank p99 is the maximum observation; the story says so.
- Gate: 81.64 / 67.73 = +20.5%, 71.80 / 67.73 = +6.01%, tolerance 10%, STOP, Ollama 0.40.4 → 0.40.17. The copy discloses the date mismatch.
- Figure JSON traces equal the committed cell values (latency p95, TTFT, agg tok/s, engine panel bars). The figure titles state the takeaway and match the numbers.
- `story.yaml:360` diagram fence is indented, but `apps/showcase-web/src/lib/markdown.tsx:188` (`/^\s*```/`) accepts leading whitespace, so it renders.
- Not checked offline: the hosted prices ($0.40/1M LiteLLM for Qwen3.6-35B-A3B, $0.085/1M OpenRouter for gpt-oss-20b, both dated 2026-11-29) and the three outside-placement citations.

## Gate/tests run

| command | exit code | result |
|---|---|---|
| `uv run pytest projects/08-inference-serving/tests -q` | 1 | 19 passed; exit 1 only because the repo-wide `--cov=libs` `fail_under=80` gate trips when one project's tests run alone (60.05% of libs). This is not a project failure. |
| `uv run pytest projects/08-inference-serving/tests -q -p no:cacheprovider --no-cov` | 0 | 19 passed |
| `uv run pytest projects/08-inference-serving/tests -q --cov=inference_serving --cov-report=term` | 1 | 19 passed; project coverage 63% (cli 0%, report 31%, figures 50%, bench 85%, config 95%, schemas 100%); exit 1 from the same global `fail_under` |
| read-only `python3` checks over `data/bench_run.json`, `reports/metrics.json`, `reports/remeasure_gate.json`, `reports/figures/*.json` | 0 | the recomputations above |

No `dvc repro`, `seal_read`, benchmarks, hosted API calls, or git mutations were run. `data/bench_run_repeat.json` was not touched.
