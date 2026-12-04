# Grade re-review — 13-model-serving (committed tree)

- Date: 2026-11-30
- Tree: HEAD 2c23aa20 (project files and docs page clean vs HEAD; `git status` empty for them)
- Mode: read-only; no `dvc repro`, no benchmarks, no Docker builds, no hosted calls

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 8.5, L 9.0 | **8.75** | README/docs/story are clear and limit-heavy, but DESIGN.md §1–2 still describes the v1 MLP/torch study as the served model. |
| Results | R 8.5, S 8.0 | **8.25** | Every headline number matches `reports/metrics.json` to rounding; the "bit-for-bit" and frame-checksum claims are measured but not enforced by the gate. |
| Technologies | Q 8.5, T 9.0 | **8.75** | 43 tests, ruff and mypy all pass, and the FastAPI/ONNX/uv/multi-stage-Docker/DVC stack fits well; no test ties prose numbers to metrics. |
| Visualizations | V 8.0 | **8.0** | Four findings-titled figures with log axes and repeat bands, but the footprint panel plots mixed MB/MiB units and the README figure links point to uncommitted HTML. |

**Overall: 8.4** (mean 8.4375, rounded down)

## Gaps to 9.0 (ranked)

1. **DESIGN.md is stale on the core gates (Contents, Results).**
   - `DESIGN.md:9` says the path ends in an "MLP loop".
   - `DESIGN.md:12` gives 25.43163249606178 as the reproduced MAE. That is the v1 value; the served v2 value is 23.7636.
   - `DESIGN.md:19-26` says the parity check is against "native torch", reports a measured deviation of 7.2e-07, and says "the absolute term dominates" on O(1) outputs. On the committed run (`metrics.json` `parity`) the gap is 2.65e-4 against a limit of 6.79e-3. The relative term is what lets it pass, and outputs are in rentals, not O(1).
   - `DESIGN.md:57-58` cites the v1 6.2 GB venv and 12.8 GB/6.5 GB build sizes with no "v1" label.
   - Fix: rewrite §1–2 for v2 LightGBM and label the venv/chown evidence as v1.
2. **The reproduction gate is looser than the "bit-for-bit" claim (Results R).**
   - `README.md:5` and `docs/projects/13-model-serving.md:23` claim "bit for bit".
   - The gate tolerance is 0.05 MAE (`params.yaml:26`, `src/model_serving/config.py:109`). The committed `abs_diff` is 0.0, but the gate would pass a 0.04 drift.
   - The frame-sha256 match with 12's `data/dataset_contract.json` (42adb7aa…, verified by hand) is computed at `src/model_serving/artifacts.py:198` but never compared, and `metrics.json` `_meta.data_contract_sha256` is `null`.
   - Fix: tighten the tolerance to about 1e-9 (or state it in the prose), assert the frame sha against 12's contract, and stamp the sha into `_meta`.
3. **README figure links are broken on GitHub (Visualizations).**
   - `README.md:135-138` links `reports/figures/*.html`, but `.gitignore` (`/reports/figures/*.html`) and `reports/.gitignore` exclude those files, so all four links are 404 on the committed tree.
   - Only 2 of the 4 PNGs exist under `docs/assets/projects/13-model-serving/`.
   - Fix: link the committed JSON or export PNGs for all four figures.
4. **Mixed units are explained instead of fixed (Visualizations, Results).**
   - The footprint panel and the copy (`story.yaml:222-223`, `src/model_serving/figures.py:284`, `DESIGN.md:60-62`) disclose that image-inspect MB and `du -sm` MiB are mixed and "do not sum".
   - `src/model_serving/dockerbuild.py:105-106` could measure in bytes and convert once. That would make the bar chart additive.
5. **No test ties prose to metrics (Technologies Q).**
   - No test reads README, docs or `story.yaml` (`grep` over `tests/` finds none). Every headline number (2.0 ms, ~1,012 req/s, 28.2k/40.9k rows/s, 1,060/292 MB, 2.65e-4) is maintained by hand.
   - Project 02 has `test_readme_numbers.py`; mirror it here.
6. **Statistical care is thin for the claims made (Results S).**
   - Median-of-3 with min–max ranges is reported, but there are no CIs or bootstrap on p50/p95.
   - p99 at n=300 nearest-rank is the third-largest sample, yet it is tabulated at the same precision as p50 (`reports/results.md:14-23`, `story.yaml:334-337`).
   - The "knee at c=4" is read from 4 points that are not monotone (452 → 1012 → 468 → 606 req/s native).
   - The cost basis is c=16, not the knee (disclosed).
   - Fix: add a bootstrap CI per cell, or drop p99 from the headline tables.
   - Not counted as a gap: the thread-matched rerun (Part B, excluded).

## Verified claims (against committed artifacts)

| claim | artifact value | status |
|---|---|---|
| Reproduction 23.7636 vs 23.7636 | `metrics.json` `reproduction`: derived = expected = 23.76360139335002, abs_diff 0.0; 12's `reports/metrics.json` `lightgbm_hpo.mae` = 23.76360139335002 | ✓ |
| v2 MLP runner-up 27.16 | 12 `metrics.json` `mlp.mae` = 27.1612 | ✓ |
| Parity 2.65e-4, limit 6.8e-3, ~26× inside, 512 rows, opset 15 | `parity`: 2.646e-4, limit 6.791e-3 (ratio 25.7), n_probe 512, opset 15, passed | ✓ |
| Native p50 c=1 2.0 ms, p95 2.9 ms; ONNX 2.4 ms, repeat range 1.5–3.5 | 1.968 / 2.879 ms; ONNX 2.358 ms, min 1.49, max 3.51 | ✓ |
| Native c=1 range 2.0–2.2 ms | 1.96–2.22 ms | ✓ |
| Concurrency table (p50 3.7/6.9, 26.5/35.6, 68.6/125.5; req/s 452/237, 1012/528, 468/317, 606/332) | all match `serving.*.concurrency` | ✓ |
| ONNX/native p50 ratio 1.2×–1.8× ("at most 84%") | 1.20, 1.84, 1.35, 1.83 | ✓ |
| Batch rows/s 429/382, 3975/4432, 13645/19209, 28223/40872; 66× / 107× | matches `serving.*.batch`; 65.8× / 107.0× | ✓ |
| Zero errors in every cell, n = 300 / 60 | `error_rate_max` 0.0 everywhere; n_requests 300 / 60 | ✓ |
| RSS 213 vs 113 MB | median 212.94 / 112.58 | ✓ |
| Full image 1,060 MB, slim 292 MB, 3.6×, slim smoke passed | 1059.66 / 292.42, reduction_x 3.62, smoke.passed true (`docker_slim.json`) | ✓ |
| Components 145 MB / 983 MiB / 2 MiB, slim venv 149 MiB | `docker` and `docker_slim` blocks | ✓ |
| Cost $1.16e-05 / $1.71e-05 per 1k at c=16, 65 W, $0.30/kWh | recomputed 65 W / 468.3 rps → 1.157e-05 | ✓ |
| v1 image 6.5 GB, v1 MAE 25.4316 | `previous_runs.v1.serving_headline.docker_total_mb` 6466.5; v1 champion 25.4316 | ✓ |
| 15 features, temp pruned at r = 0.987 | `selection` | ✓ |
| Frame checksum matches 12's dataset contract | `train_run.json` frame_sha256 42adb7aa… found in `projects/12-tabular-ml-lifecycle/data/dataset_contract.json` | ✓ (not gated; see gap 2) |
| Native pinned to one thread | `src/model_serving/lgbm.py:25` `num_threads: 1`; ONNX session has default options (`service/model.py:64`) | ✓ (disclosed) |
| Batch cells send all 60 requests at once | `bench.py` `asyncio.gather` over k requests | ✓ |

## Gate/tests run

| command (cwd) | exit |
|---|---|
| `uv run pytest -q` (projects/13-model-serving) | 0 (43 tests collected, all passed; 10 sklearn feature-name warnings) |
| `uv run ruff check projects/13-model-serving` (repo root) | 0 |
| `uv run mypy projects/13-model-serving/src` (repo root) | 0 (16 files, no issues) |
| `uv run python scripts/check_docs.py` | 0 |
| `uv run python scripts/check_short_copy.py --check` | 0 (an earlier run exited 2 because zsh passed the flag as part of the script name; that was my invocation error) |
| `uv run python scripts/check_demo_contract.py` | 0 |

Read-only inspection used `python3 -c` over the committed JSON and grep. Nothing was rebuilt, benchmarked or written apart from this file.
