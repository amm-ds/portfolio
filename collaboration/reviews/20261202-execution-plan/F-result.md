# Group F result — projects 07 and 08

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| F1-1 | done | 07 `README.md`, docs page | Validation margins split correctly: GBM 3.165 at 30 trials; LightGBM 3.173 and XGBoost 3.182 at 15 each. Tuning/default remains test-side within-noise wording. `3.174` is gone from public surfaces. |
| F1-2 | done | `evaluate.py`, offline rebuilt `actual_vs_pred_top5` JSON/HTML | Subtitle is `Full Q4 holdout: served GBM MAE 4.68 vs stored 25 h lag 6.52; panels show the first 14 days`. Traces unchanged; metrics sha256 stayed `9fa2a173…6aa9`. |
| F1-3 | done | `transfer.py`, offline rebuilt `green_transfer` JSON/HTML | Title includes MAPE 66.7% vs 81.8%, MAE +40%, RMSE −17%, retrained MAE −15%; all delta percentages use zero decimals. Traces unchanged. |
| F1-4 | done | `tests/test_transfer.py` | Tests pin `negative = lower error`, +40%, −17%, MAPE values, stored-lag x[0], grey `#64748b`, and served teal. Sign flips and color/label regressions now fail. Focused tests passed. |
| F1-5 | done | 07 docs page and story | Public wording uses hours on rain days; per-group counts explicitly not committed. `rainy-hour` is gone from public copy. |
| F2-6 | done | 08 `story.yaml` plain terms | `On a 128 GB MacBook (author-reported, host state unrecorded)` qualifier added. Root README request routed to H. |
| F2-7 | done | 08 story and docs | Drift is `+6% to +20% (one-sided)`; n=40 p95 upper-bound-equals-maximum coarseness disclosed; 2.9×/+53% ratio bounds assume similar drift on both cells. `±20%` is gone. |
| F2-8 | done | `figures.py`, scratch-only report build, figure JSON/HTML copies, two PNGs, docs embed | Latency and throughput use categorical concurrency axes; no numeric interpolation through c=3/5/6/7. Closeout changed only the latency title to neutral `across measured rungs` wording; traces stayed identical and the new PNG was viewed. Real params/metrics were not used as outputs. Protected hashes matched preflight; throughput embedded. |
| F2-9 | done | `tests/test_bench_math.py` | Typer CliRunner invokes `report --config <tmp params>` and asserts report.html plus exact generated payload equality with committed metrics excluding only centrally stamped `_meta`. Full project suite: 22 passed; `cli.py` coverage 42%, total 85.59%. |

## Gates

| command | exit | result |
|---|---:|---|
| `uv run pytest projects/07-open-data-mobility projects/08-inference-serving -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 93 passed in 31.22 s. |
| `uv run pytest projects/08-inference-serving -q -o addopts="" --import-mode=importlib -p no:cacheprovider --cov=inference_serving --cov-report=term-missing` | 0 | 22 passed; total coverage 85.59%, CLI 42%. A focused-subset coverage invocation had failed the 80% total floor at 64.66% despite 13 passing tests; the full-suite gate above is the valid result. |
| `uv run ruff check projects/07-open-data-mobility projects/08-inference-serving` | 0 | All checks passed after scoped test import/wrapping fixes. |
| `uv run ruff format --check projects/07-open-data-mobility projects/08-inference-serving` | 0 | 54 files already formatted. |
| `uv run mypy projects/07-open-data-mobility/src projects/08-inference-serving/src` | 0 | Success: no issues in 26 source files. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

Only the two documented pre-existing `dvc.yaml` diffs appear. Baseline diff hashes remained:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

Project 08 protected hashes: `bench_run.json b2dc26fa…a348`, repeat `4afaccb6…0099`, metrics `d1c32ba8…9bb8`, latency bootstrap `b3a03bee…3332`, remeasure gate `9d149dda…6969`.

## Requests for H

- Root `README.md`: replace `quantization frontier` with one-Q8_0-versus-QAT-pair wording.
- Add `toks_per_s` to project 08 `DOCS_FIGURES`; it is embedded in the docs page.
- Add new untracked `docs/assets/projects/08-inference-serving/toks_per_s.png` to the owner commit manifest.

## Owner questions

None.
