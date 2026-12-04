# Grade re-review — 13-model-serving (working tree, 2026-12-01 round)

- Date: 2026-12-01
- Tree: HEAD 2c23aa20 plus uncommitted edits to `projects/13-model-serving/README.md`, `projects/13-model-serving/DESIGN.md` and `docs/projects/13-model-serving.md` (43 lines added, 34 removed). No code, params, metrics or figure files changed.
- Mode: read-only; no `dvc repro`, no benchmarks, no Docker builds, no hosted calls
- Prior review: `collaboration/reviews/20261130-committed-rereview/13-model-serving.md` (8.4)

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 9.0, L 9.0 | **9.0** | DESIGN.md §1–2 and §5 now describe v2 LightGBM with the committed parity numbers, and v1 evidence is labelled. Two small stale lines remain (see gap 4). |
| Results | R 9.0, S 8.0 | **8.5** | "Bit for bit" is replaced by the observed `abs_diff 0.0` with the 0.05 tolerance stated, and the frame-checksum match is disclosed as not asserted. The gate is still loose and the statistics are still thin. |
| Technologies | Q 8.5, T 9.0 | **8.75** | 43 tests, ruff, mypy and the docs checks pass. Still no test ties prose numbers to metrics. |
| Visualizations | V 8.0 | **8.0** | README figure links now point to committed Plotly JSON, so they resolve. But raw JSON does not render as a figure on GitHub, only 2 of 4 PNGs are exported, and the footprint panel still mixes MB and MiB. |

**Overall: 8.6** (mean 8.5625)

## Prior gaps: status

| # | prior gap | status |
|---|---|---|
| 1 | DESIGN.md stale on core gates (MLP loop, 25.4316, native torch, 7.2e-07, unlabelled 6.2 GB) | **Closed.** `DESIGN.md:9-16` now says LightGBM v2, 23.7636, `abs_diff 0.0` within 0.05. `DESIGN.md:21-31` gives 2.65e-4 against 6.79e-3 and says the relative term is what passes. `DESIGN.md:61-65` labels the chown evidence as v1. |
| 2 | Reproduction gate looser than "bit-for-bit" | **Partly closed.** The copy no longer overclaims (`README.md:5-7`, `docs/projects/13-model-serving.md:23-25`, `DESIGN.md:14-16` disclose the tolerance and that the sha is not auto-asserted). Still open: tolerance 0.05 (`params.yaml:26`), no sha assertion, `_meta.data_contract_sha256` is `null`. `story.yaml:7` "to the last digit" is true of the observed run but sits close to a gating claim. |
| 3 | README figure links broken | **Partly closed.** `README.md:132-139` links the four committed `reports/figures/*.json` files (all four are tracked). Still only `latency_concurrency_lines.png` and `footprint_cost_bars.png` under `docs/assets/projects/13-model-serving/`. |
| 4 | Mixed units explained, not fixed | **Open.** `DESIGN.md:66-70` now says future measurements will use decimal MB, but the committed record and figure are unchanged. |
| 5 | No prose-to-metrics test | **Open.** |
| 6 | Thin statistics (no CI, p99 at n=300, non-monotone knee) | **Open.** |

## Gaps to 9.0 (ranked)

1. **Reproduction gate is still loose and the sha is not gated (Results R).**
   - `params.yaml:26` and `src/model_serving/config.py:109` set the tolerance to 0.05. The committed `abs_diff` is 0.0, but a drift of 0.04 would pass.
   - `src/model_serving/artifacts.py:198` computes the frame sha but never compares it to 12's `data/dataset_contract.json` `checksum_sha256`. I checked the match by hand: both are 42adb7aa…4b89. `metrics.json` `_meta.data_contract_sha256` is still `null`.
   - The copy now discloses both points, so this costs less than before.
   - Fix: tighten the tolerance to about 1e-9, assert the sha in the train stage, and stamp it into `_meta`.
2. **Statistical care is thin (Results S).** Unchanged from the prior review.
   - No bootstrap or CI on p50/p95.
   - p99 at n=300 is reported at the same precision as p50.
   - The "knee at c=4" is read from four non-monotone points (452 → 1012 → 468 → 606 req/s native).
   - The thread-matched rerun is Part B and is not counted.
3. **Figures (Visualizations).**
   - The JSON links resolve, but a reader on GitHub sees a Plotly spec, not a chart.
   - `backend_comparison_slope` and `batch_throughput_curve` have no PNG export.
   - The footprint panel still plots image-inspect MB beside `du -sm` MiB (`src/model_serving/dockerbuild.py:105-106`).
   - Fix: export all four PNGs and link those from the README. Measure the components in bytes so the bars add up.
4. **Residual stale v1 wording (Contents C, minor).**
   - `src/model_serving/service/__init__.py:1-5` still reads "service for the champion MLP" and "`native` (torch, the persisted state_dict + architecture json)". The v2 native backend is LightGBM, and torch is not a dependency (`pyproject.toml`).
   - `DESIGN.md:85-86` says the slim image "already removes torch; the full image retains both backends". That implies the full image carries torch, but it does not. The difference is lightgbm, not torch.
5. **No test ties prose to metrics (Technologies Q).** `grep` over `tests/` finds no reads of README, docs or `story.yaml`. Mirror project 02's `test_readme_numbers.py`.

## Verified claims (against committed artifacts)

| claim | artifact value | status |
|---|---|---|
| Reproduction 23.7636, observed diff 0.0 within 0.05 | `metrics.json` `reproduction` abs_diff 0.0; `params.yaml:26` 0.05 | ✓ |
| Frame checksum matches 12's contract | `reports/train_run.json:71` frame_sha256 = `projects/12-tabular-ml-lifecycle/data/dataset_contract.json:7` checksum_sha256 (42adb7aa…4b89) | ✓ (by hand; disclosed as not auto-asserted) |
| Parity 2.65e-4 vs limit 6.79e-3, ~26× inside, opset 15, 512 rows; fails bare 1e-4 | `parity` 2.646e-4 / 6.791e-3; 2.65e-4 > 1e-4 | ✓ |
| v1 MLP 25.4316; v1 parity 7.2e-07; v1 image 12.8 / 6.5 GB | labelled v1 in `DESIGN.md`; `previous_runs.v1` | ✓ |
| Full image 1,060 MB, slim 292 MB | `docker` / `docker_slim.json` 1059.66 / 292.42 | ✓ |
| Four figure JSON files exist and are tracked | `git ls-files reports/figures` lists all four | ✓ |
| All other headline numbers (latency, throughput, batch, RSS, cost) | unchanged since the 2026-11-30 review, which checked them | ✓ (not re-derived) |

## Gate/tests run

| command (cwd) | exit |
|---|---|
| `uv run pytest -q -o addopts=""` (projects/13-model-serving) | 0 (43 passed, 10 warnings) |
| `uv run ruff check projects/13-model-serving` (repo root) | 0 |
| `uv run mypy projects/13-model-serving/src` (repo root) | 0 (16 files) |
| `uv run python scripts/check_docs.py` | 0 |
| `uv run python scripts/check_short_copy.py --check` | 0 |

Excluded per scope: 13 `dvc.lock` stale entries (owner decision) and the 13 thread-matched rerun (Part B). Nothing was rebuilt, benchmarked or written apart from this file.
