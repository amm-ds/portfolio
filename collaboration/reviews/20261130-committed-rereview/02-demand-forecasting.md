# 02 · Demand Forecasting — committed-tree grade re-review

- **Date:** 2026-11-30
- **Tree:** HEAD `2c23aa20` (read via `git archive HEAD` into a scratch export; the working tree has uncommitted edits to README/DESIGN/story/figures/tests for this project, which were **not** graded)
- **Scope:** `projects/02-demand-forecasting/`, `docs/projects/02-demand-forecasting.md`, served report `reports_m5_full/report.html`
- **Exclusion applied:** the selection-rule label disagreement between `metrics.json` and `demo_payload.json` is an owner decision and is not counted.

## Scores

| axis | sub-scores | axis score | one-line reason |
|---|---|---|---|
| Contents | C 8.5 · L 8.0 | **8.2** | README/docs/story are clear, well caveated, and match the artifacts. But the served `report.html` still says "2 selection origins" and "winning ballpark", which contradicts the README's no-leaderboard-equivalence stance. |
| Results | R 8.5 · S 8.0 | **8.2** | Every headline number in README/docs/story matches `metrics.json` exactly, and the E9 refit reproduced at Δ=0. However, the catalog parquet that the demo and figure trace back to is gitignored, and the served report's curves come from the superseded blend. There is no paired interval for ensemble vs floor or vs best single, although the paired-bootstrap code already exists. |
| Technologies | Q 8.5 · T 8.5 | **8.5** | mypy is clean, there are ~40 M5-full tests including hand-computed WRMSSE and weight tests, and there are leakage guards. One test that claims to use "committed artifacts" fails on a clean checkout. The headline is outside DVC, and `m5_full.py` and `m5_track.py` are each over 2k lines. |
| Visualizations | V 7.5 | **7.5** | Four themed figures with takeaway subtitles whose numbers match the artifacts. Three of the four have no axis titles, the champion bar has no interval although `headline_interval.json` exists, and the served report embeds stale catalog curves. |
| **Overall** | mean(8.2, 8.2, 8.5, 7.5) = 8.10 | **8.1** | |

## Gaps to 9.0 (ranked)

1. **The served report contradicts the presented story and shows superseded curves (Contents L, Results R, Viz).**
   - `reports_m5_full/report.html:31`: the "honest comparison" box says the ensemble is "in the winning ballpark on the competition's own metric". It compares −30.4% vs the seasonal-naive floor against the winner's −22.4% vs the best benchmark, which is not like for like. It also says weights were chosen on "only **2 selection origins**". The committed protocol uses 9 (`metrics.json` `origins.selection`). README:117-120 and docs:53-58 explicitly disclaim leaderboard equivalence and say the project is about 19% worse than the winner.
   - Source of the stale copy: `src/demand_forecasting/m5_full_report.py:171,200,203` (hardcoded strings).
   - `report.html:37`, "Figure: wave-32 catalog curves": the `convex_ensemble` curve for FOODS_3_090_CA_1 starts 50.17, 44.98, 45.52…, while the committed `demo_payload.json` curve for the same series starts 53.05, 47.26, 43.61…. The report was last committed in `ebb889cf` (2026-11-26 14:12), before the E9 refit `51997c87` (23:39). So it still shows the superseded 0.6161 blend.
   - This page is what the showcase API serves first: `apps/showcase-api/src/showcase_api/main.py:662`, and docs:89-90.
   - No drift test covers `report.html` copy. `tests/test_readme_numbers.py` checks README/story only.
2. **The catalog parquet is cited as a committed artifact but is gitignored, and a test depends on it.**
   - Root `.gitignore:29` (`*.parquet`) excludes `reports_m5_full/catalog_forecasts.parquet`.
   - Yet docs:94 lists it under Artifacts, README:193-196 calls it "the catalog pair", and `demo_payload.json:346` gives it as the source of every shipped curve.
   - `tests/test_m5_full_refit.py:242-247` (`test_sample_series_figure_reproduces_from_committed_artifacts`) reads it and fails on a clean checkout with FileNotFoundError (see Gate/tests below).
   - Fix: commit the 120 KB parquet with a negation rule, or skip-guard the test and stop calling the file committed.
3. **No paired uncertainty for the two comparisons the story leans on (Results S).**
   - README:106-110 and story:186 disclose that the −30.4% vs-floor gap has no paired interval. Story:160 says the same of the 0.0009 edge over the best single.
   - The paired node bootstrap already exists and was used for the erratic gate (`metrics.json` `erratic_refinement.wrmsse_delta_bootstrap_routed_vs_champion`, n_boot 2000, seed 3343). Running it for blend−floor and blend−`lgbm_pool_store` is a cheap, read-only computation on cached forecasts.
   - The ensemble's edge over the best single is likely inside noise. Stating that with a CI would lift S.
   - Per-origin dispersion across the 9 selection origins (23.6%–41.6% vs floor) is quoted (story:186) but not shown as an interval.
4. **Demo comparison curves mix forecasting strategies without saying so on presented surfaces (Results R, Contents L).**
   - `reports_m5_full/catalog_meta.json:14` says `"pooled_strategy": "recursive"`, while the headline run is `direct` (`metrics.json` `pooled_strategy`). The `carried_over_note` (`catalog_meta.json:704`) admits that non-refit columns, including `lgbm_pool_store` and therefore one edge of the member-envelope band, come from the wave-32 recursive pooled fits.
   - README:193-196 says "every candidate re-fit at the test origin", and the story/figure captions (story:243) present the band as the blend members' envelope with no strategy caveat.
   - `demo_payload.json:346` still says "the wave-32 catalog run".
5. **Figure hygiene (Viz).**
   - `m5_full_candidate_ranking`, `m5_full_per_level_wrmsse`, and `m5_full_sample_series` have empty x and y axis titles (`m5_full_figures.py:138-166`; per-level builder `m5_full_report.py:271`). The y-axis should read "official WRMSSE (lower is better)" or "units/day".
   - The champion bar has no error bar, although `headline_interval.json` gives [0.5588, 0.6974].
   - In the sample-series figure, the third subplot's axes (`xaxis3`/`yaxis3`) miss the theme tick colours.
   - In the pooling panel, the bias y-axis title reads "mean(forecast - actual) / mean(actual)" while the values are ×100 (%) (`m5_full_figures.py:209`).
6. **Smaller truth-in-copy items.**
   - README:28-29 says "the committed, checksum-pinned … **full panel**". Only the sha256 pins and the 600-series subset are committed (`data_m5/`); the full panel lives in gitignored `raw/` (PROVENANCE.md "Retrieved … into `raw/`").
   - `evaluation_metadata.json` `provenance_ref` points to `data_m5/raw/PROVENANCE.md`, which does not exist in git. The real file is `data_m5/PROVENANCE.md` (source: `m5_full.py:1627`). The same broken path is printed in `report.html:38`.
   - docs:19 "Everything is reproducible … and deterministic" is stronger than README:86-88 ("cross-platform bit identity is not tested").
   - `portfolio.yaml:7-10` lists techniques PyTorch / Optuna / conformal bands / MinT. Those live only in the synthetic/UCI tracks. The presented M5 surface explicitly has *no* calibrated band.
   - README:112 is a single 90-word run-on change-log paragraph inside the results section.
   - README:234 says "a **extended**".
7. **Tooling.** `dvc.yaml` covers only the synthetic track (README:220 says so). The M5 headline, report, figures, and payload are CLI-only with no DVC stage or lock, so `dvc status` cannot show headline drift. The two largest modules (`m5_full.py` 2,132 lines, `m5_track.py` 2,342 lines) would benefit from splitting.

## Verified claims

All values below were recomputed from committed JSON at HEAD.

- **Test WRMSSE** (`metrics.json` `test.*.official_wrmsse`):

  | candidate | WRMSSE |
  |---|---|
  | convex_ensemble | 0.62105 |
  | lgbm_pool_store | 0.62192 |
  | lgbm_pool_storecat | 0.62252 |
  | lgbm_pool_dept | 0.64586 |
  | lgbm_tweedie | 0.64733 |
  | lgbm | 0.66012 |
  | auto_ets | 0.70929 |
  | seasonal_naive | 0.89290 |

  Vs floor: −30.45 / −30.35 / −30.28 / −27.67 / −27.50 / −26.07 / −20.56%. README/docs/story tables match.
- **Bottom WAPE, bias, stability:** all eight rows of README:97-104 match `test.*.bottom_wape`, `test.*.bias`, and `selection.*.stability`.
- **Ensemble:** members storecat/store/dept, weights 0.95/0.00/0.05 (`metrics.json` `ensemble`). The selection screen gives storecat 0.6939, store 0.7073, dept 0.7278 as the top three of six. Blend screen = 0.69375.
- **Blend vs best single:** gap 0.000865 (story's "0.0009", "under 0.001").
- **Per-level, total:** 0.3143 vs 0.5600, a 43.9% cut. The item_store absolute gap is 0.3414, the largest. Store level is 0.461 vs 0.718.
- **Per-level, item grain:** learned candidates at item_store fall in 1.041–1.074. AutoETS item is 1.150, and the floor is 1.38–1.39.
- **Zero-day accuracy:** 0.5724 blend vs 0.6663 floor.
- **Classes:** 2,754 dense and 27,736 intermittent (91.0%), with thresholds 1.32/0.49.
- **Panel** (`evaluation_metadata.json`): 30,490 series, 1,969 days, 47,649,940 rows, zero share 0.5945. Origins: 10 weekly (9 selection + 2016-05-22 test), h=28, min train 1,096. Summed runtime is 1,348,530.613 s.
- **Headline interval** (`headline_interval.json`): CI95 [0.55878, 0.69736], n_valid_nodes 41,957, n_boot 2000, point matches `metrics.json` (|Δ| 5e-8).
- **E9 refit reproduction** (`evaluation_metadata.json` `e9_blend_refit.reproduction`): storecat, dept, and blend all reproduce with abs_delta 0.0.
- **Erratic challenger:** routed test 0.62354 vs 0.62105 (+0.002488), paired CI [0.00178, 0.00307], noise tol 0.000644 (3.9×). Its selection screen was 0.6922 vs the champion's 0.6938, so it was "marginally better" on selection as claimed.
- **Huber challenger** (`erratic_challenger.json`): 0.8683 vs 0.7409 at origin 2016-03-20, `screen_passed: false`.
- **Selection-origin blend vs floor:** 23.6%–41.6% reduction across all 9 origins, matching story:186.
- **Nixtla comparison:** 0.6211 / 0.520 = 1.194, matching "roughly 19% worse".
- **Figure JSON values:** the candidate ranking, per-level, and pooling-panel bars equal `metrics.json` values. The pooling-panel title "66.6% vs 57.2%, bias +2.2%" matches.
- **Sample-series annotations:** the three series and their ADI labels are present.
- **Links:** `docs/data-registry/m5-nixtla-mirror.md` and `docs/runbooks/drift-response.md` exist at HEAD.
- **Story code snippet:** `_screen` / `_blend_wrmsse_per_origin` are consistent with the forecast-level blend described.

## Gate/tests run

All commands were run against a `git archive HEAD` export in the session scratchpad, with `PYTHONPATH=<export>/src` so the committed source (not the dirty working tree) was imported.

| command | exit | result |
|---|---|---|
| `python -m pytest -q -x -n auto` (project tests) | 1 (pytest; wrapper reported 0) | 137 passed, 1 skipped, **1 failed**: `test_m5_full_refit.py::test_sample_series_figure_reproduces_from_committed_artifacts`, FileNotFoundError on the gitignored `reports_m5_full/catalog_forecasts.parquet` |
| `python -m pytest -q -n auto` (full, no `-x`) | 1 | 212 passed, 1 skipped, **1 failed**: the same test, for the same reason (the only failure; on a clean checkout it would fail the same way unless CI provides the parquet) |
| `mypy --config-file pyproject.toml src` | 0 | Success: no issues found in 34 source files |
| `ruff format --check` (src, tests) | 0 | 64 files already formatted |
| `ruff check` (export, src+tests) | 1 | 33 I001 + E402, all caused by import-sorting first-party detection outside the repo root. In-repo `uv run --frozen ruff check projects/02-demand-forecasting/src` gave 0, "All checks passed" (note: the in-repo src differs from HEAD only in `cli.py` and `m5_full_figures.py`). |
| read-only Python/JSON recomputation of all headline numbers | 0 | all matched, see Verified claims |

Not run, per the rules: `dvc repro`, `evaluate-m5-full`, `seal_read`, any hosted or paid API, benchmarks.
