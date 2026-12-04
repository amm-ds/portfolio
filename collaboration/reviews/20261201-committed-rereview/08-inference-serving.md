# Committed-tree re-review: 08 LLM Inference & Serving

Date: 2026-12-01 (read-only, HEAD 2c23aa20 plus uncommitted edits from the 2026-12-01 cover-issues round)
Project: `projects/08-inference-serving`, `docs/projects/08-inference-serving.md`
Previous reviewer score: 8.7 (committed-tree re-review, 2026-11-30)

Working-tree changes reviewed: `README.md`, `story.yaml`, `src/inference_serving/bench.py` (new `bootstrap_run_latencies`), `tests/test_bench_math.py` (2 new tests), docs page, and the new untracked (not ignored) `reports/latency_bootstrap.json`.

## Scores

| axis | sub-scores | axis score | reason |
|---|---|---|---|
| Contents | C 9.0 · L 9.0 | **9.0** | Host-state claims are now attributed to the author and marked unrecorded in README, docs, and story. The test description matches what the test does. Small leftovers: the story's plain-terms line still says "On a 128 GB MacBook" without the qualifier, and the root README still says "quantization frontier". |
| Results | R 8.9 · S 8.6 | **8.75** | The headline latency now has a per-cell bootstrap interval (0.81 s [0.77, 1.01]), and a test reproduces the artifact exactly. Throughput, ratios, and $ are bounded by the gate drift, and the gpt-oss trend is reworded as flat within drift. But the gate is still STOP, the drift was one-sided (+6.0% to +20.5%) yet is written as "±20%", and with n=40 the p95 upper bound equals the sample maximum. The copy does not say so. |
| Technologies | Q 8.9 · T 8.9 | **8.9** | There are now 21 offline tests, and project coverage is 80%. `report.py` went from 31% to 94% and `figures.py` from 50% to 92%. A new test builds the report into `tmp_path`, and the README figure links point to committed JSON specs. `cli.py` is still at 0%. |
| Visualizations | V 8.8 | **8.8** | No change. The latency chart still uses a linear x-axis (`dtick: 1`) through unmeasured rungs, with p50–p99 whiskers around p95. The docs still embed 2 of the 4 figures and leave out `toks_per_s`. |

**Overall: 8.9** = (9.0 + 8.75 + 8.9 + 8.8) / 4 = 35.45 / 4 = 8.8625, which rounds to 8.9. This is not a midpoint.

Verdict vs prior: up from 8.7 to 8.9. Status of the prior gaps:
- Gap 1 (no uncertainty): **closed**, except for the one-sided-drift wording and the coarse n=40 p95 bound.
- Gap 2 (host-state claims): **closed** in reader-facing copy. One plain-terms line is still unqualified (`story.yaml:63`), and `remeasure_gate.json:9` still says "committed 2026-11-16 run, quiet machine". That file is not reader-facing.
- Gap 3 (circular rebuild wording): **closed**. README, docs, and story now say wall time comes from the stored cell.
- Gap 4 (broken README figure links): **closed**. The links point to the committed `.json` specs, and the docs link now says "figure specs".
- Gap 5 (report/CLI untested): **mostly closed**. Report and figures are covered, and committed `metrics.json` cells are asserted equal to `bench_run.json` cells. `cli.py` is still at 0%. The test also does not assert that `report.html` is written or that the built `metrics.json` equals the committed one.
- Gap 6 (latency chart encoding): **open**.
- Gap 7 (minor overclaims): **open**. "Quantization frontier" is still in root `README.md:57`, and the 12.7% in `verdict_reason` is still unexplained.

## Gaps to 9.0 (ranked)

1. **Latency chart encoding and missing throughput figure (V).**
   - `reports/figures/latency_concurrency.json` still uses a linear x-axis with `dtick: 1`, so lines run through c = 3, 5, 6, 7.
   - Whiskers span p50–p99 around a p95 marker.
   - The docs page embeds only `latency_concurrency` and `engine_panel` (`docs:79,89`). `toks_per_s`, the figure behind "7×" and "flat or declining", is not shown.
   - Fix: categorical or log2 x-axis with markers only (or small multiples), and embed the `toks_per_s` PNG.

2. **Uncertainty wording is slightly loose (S).**
   - Docs `:41-44` and `story.yaml:131-133` call the drift "±20%". The gate measured +6.0% and +20.5%, both in the same direction, so the bound is one-sided. The $0.10–$0.12 range is already one-sided, so only the "±" is wrong.
   - The bootstrap p95 upper bound for qwen3.6 c=1 (1.0078 s) equals the cell maximum, which is also its p99. With n=40, the bootstrap p95 interval is coarse, and the copy does not mention this.
   - Applying the drift band to the 2.9× and +53% ratios is an assumption. Those are ratios of two cells, not single-cell rates.
   - Fix (copy-only): "+6% to +20% drift (one-sided)". Add one clause noting that the n=40 p95 bound is coarse. Say "assuming similar drift on both cells" for the ratios.

3. **CLI untested (Q).**
   - `cli.py` has 0% coverage (lines 11-149).
   - The new report test does not check that `report.html` is written or that the built `metrics.json` equals the committed file.
   - Fix: one Typer `CliRunner` test of `report` against the committed run into `tmp_path`, asserting `report.html` and `metrics.json` parity.

4. **Residual unqualified claims (L).**
   - `story.yaml:63` "On a 128 GB MacBook" (plain-terms) has no "author-reported" qualifier.
   - Root `README.md:57` says "quantization frontier", but there is one Q8_0-vs-QAT pair and the quality check is saturated.
   - `reports/remeasure_gate.json:9` says "committed 2026-11-16 run, quiet machine", while `bench_run.json` is dated 2026-10-15. Its `verdict_reason` "12.7%" does not state its formula (81.64/71.80 = 13.7%; gap over the mean = 12.8%).

Excluded per owner decision: the quiet-window re-measurement to clear STOP (Part B new run). Also not counted: a same-quant cross-runner pair (no such registry build exists).

## Verified claims (recomputed from committed or working-tree files)

- `bootstrap_run_latencies(run, n_boot=2000, seed=42)` reproduces `reports/latency_bootstrap.json` exactly (the test passes). It has 19 cells.
- Headline qwen3.6 c=1: p95 0.8114 s, CI [0.7730, 1.0078]; p50 0.6315 s, CI [0.6058, 0.6769]. These match the docs and story values "0.81 s [0.77, 1.01]" and "0.63 s [0.61, 0.68]".
- Electricity at +20.5% drift: 67.73 × 1.205 = 81.6 tok/s → $0.102/1M. At the committed rate it is $0.123/1M, so "≈ $0.10–$0.12" holds.
- The bootstrap maps records to cells by position, the same as the existing rebuild test. That is valid because the offset ends at 760.
- The README figure links resolve to committed `reports/figures/*.json`.
- The cell, cost, ratio, and gate recomputations from the 2026-11-30 review are unchanged and still hold. `bench_run.json`, `metrics.json`, and the figure JSONs were not modified.

## Gate/tests run

| command | exit code | result |
|---|---|---|
| `uv run pytest projects/08-inference-serving/tests -q -o addopts="" -p no:cacheprovider --cov=inference_serving --cov-report=term-missing` | 0 | 21 passed; project coverage 80.23% (bench 86%, cli 0%, config 95%, figures 92%, report 94%, schemas 100%) |
| read-only `python3` check of `reports/figures/latency_concurrency.json` x-axis; `git check-ignore` on `reports/latency_bootstrap.json` | 0 / 1 | x-axis linear `dtick: 1`; bootstrap file is not ignored (untracked, needs to be committed) |

No `dvc repro`, `seal_read`, benchmarks, hosted API calls, or git mutations were run. `data/bench_run_repeat.json` was not touched.

SCORE 8.9
