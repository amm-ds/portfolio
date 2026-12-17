# Execution note — S2 (Revised per S3 Review `04-review-dev.md`): NAB v2 DEV implementation, tests, and selection

Date: 2026-12-17
Stage: S2 (`nab-v2-dev`, post-B1/B2/R-S3-1 re-run, ready for S3 re-check)
Handoff: `collaboration/designs/20261217-03-anomaly-detection-v2/03-implementation-handoff.md` §6 (S2) & §6.5 (R-S3-1)
Review addressed: `collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-dev.md`

## S3 blockers, majors, minor, and suggestions resolved

- **B1 (causality on duplicate timestamps):** `SeasonalIF.features` (`ts_detectors.py`) now rolls Polars `rolling_mean_by` / `rolling_std_by` over a strictly increasing tie-broken key `key_ts = ts_ns + dup_rank` (+1 ns per duplicate in stream order). Added `kind="dup_block"` (12-row duplicate block at cut + shift) to `tests/test_nab_stream.py`, expanding R10 scorer coverage from 96 to **144 cases** (plus 75 paging cases), with `test_perturbation_tests_not_skipped` verifying collected counts.
- **B2 (C0 LOF reference calibration):** `V1EnsemblePort.fit` (`ts_detectors.py`) now uses leave-self-out `-lof_model.negative_outlier_factor_` as `ref_lof`. Added `test_v1port_lof_reference_is_leave_self_out`.
- **B3 / R1 / R3 (`R-S3-1`):** Appended §6.5 to `03-implementation-handoff.md`. Implemented DEV admissibility filtering (`FP <= FP(C0)`, `recall >= recall(C0) - 0.05`, `VUS >= VUS(C0) - 0.02`) in `select()` and `grouped_cv()`; extended `g0()` with all 5 conjuncts (`f_gt_c0`, `fp_le_c0`, `recall_ge_margin`, `vus_ge_margin`, `precision_gt_random`); added in-code `c0_with_champion_paging`, `b_if_with_champion_paging`, and `random_band_champion_paging` to `dev_baselines.json`; added `dev_runs_started` to `run_count_disclosure`; recorded `rule_revision`, `r12_flags`, and `r12_waiver` in `champion_manifest.json`; added `test_selection_admissibility_filters_before_ranking` and `test_g0_extended_conjuncts`.
- **R2 (combined process-tree RSS):** Sampled summed RSS of the full process tree every 2 s (`ps -axo pid=,ppid=,rss=`). At `--n-jobs 8` (`run_index 3`), peak tree RSS was `5,922.1 MiB` (> 4 GiB cap), so we immediately re-ran at `--n-jobs 4` (`run_index 4`), achieving **`4,047.4 MiB` (`3.95 GiB < 4 GiB`)** with bit-identical results. S4 sealed read will also use `--n-jobs 4`.
- **Hardening suggestions applied:**
  1. `nab_v2_sealed.py::verify_preconditions` refuses manifests where `selection.g0.pass` is not `True` (tested in `test_nab_v2_sealed_guard.py`).
  2. `test_label_file_access_is_confined` now forbids `_read_label_file` outside `nab_corpus.py` and inspects `ast.ImportFrom` aliases.
  3. `dvc.yaml` `nab_v2_dev` deps now include `nab.py`, `model.py`, `range_pr.py`, and `nab_vus.py`.

## Gate results (post-B1/B2/R-S3-1)

- `uv run ruff check .`: `All checks passed!`
- `uv run ruff format --check .`: `1306 files already formatted`
- `uv run mypy --exclude '/data/' libs projects apps`: `Success: no issues found in 323 source files`
- `uv run python scripts/check_docs.py`: `check-docs: OK`
- 8 v2 test suites (`tests/test_nab_corpus.py` .. `tests/test_cli.py`): **`295 passed, 0 skipped`** in `72.05s` (144 scorer R10 + 75 paging R10 cases collected and passed).
- Full Project 03 test suite (`pytest -q -rs` with coverage): **`413 passed, 0 skipped`**, total coverage **`85.69%`** (vs 60% gate) in `155.37s`.

## DEV run history (`dev_run_log.json`, append-only)

`dev_runs_started = 4`, `dev_runs_completed = 3`, `configs_per_run = 291`:
1. `run_index: 1` (`started` only): failed in `build_context` on real NAB DST duplicate timestamps before any scoring.
2. `run_index: 2` (`--n-jobs 8`, pre-R-S3-1): completed in `376.9s`; halted at S3 review (`04-review-dev.md` NO-GO).
3. `run_index: 3` (`--n-jobs 8`, post-B1/B2/R-S3-1): completed in `255.8s` (`260.85s` wall), champion `c2c_subif_q4|b0.01|p2of3|s0.995|c12`, `r12=[]`, `G0=True`; peak combined tree RSS `5,922.1 MiB` (12 procs) > 4 GiB → triggered R2 rerun at `--n-jobs 4`.
4. `run_index: 4` (`--n-jobs 4`, final): completed in `314.7s` (`318.05s` wall, 151 RSS samples); **peak combined tree RSS = `4,047.4 MiB` (`3.95 GiB < 4 GiB`, 8 procs)**; identical champion and metrics.
   - `uptime` before: `load averages: 28.01 51.43 37.93`; after: `16.64 51.19 44.54` (Project 14 active on Metal, 0 disruption).
   - Thread env recorded in `dev_run_log.json`: `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `POLARS_MAX_THREADS=2`.
   - `ocsvm_fit_rows_max`: `5000` (all segments `<= 5,000`).

## DEV results summary under R-S3-1 (`run_index 4`, 12 series, 31 kept windows)

| Arm / Config | Mean `F` | Precision | Recall | `FP/wk` | Pages | Detected | Mean `VUS-PR` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Champion** `c2c_subif_q4\|b0.01\|p2of3\|s0.995\|c12` | **0.4714** | 0.4382 | 0.6819 | **0.759** | 85 | 19/31 | **0.3558** |
| Comparator `c0_v1port\|v1port` | 0.1741 | 0.1031 | 0.6806 | 3.578 | 238 | 21/31 | 0.3409 |
| Comparator `b_if\|v1port` | 0.2853 | 0.2020 | 0.7639 | 2.712 | 187 | 23/31 | 0.3512 |
| Comparator `b_sn\|v1port` | 0.2268 | 0.1449 | 0.6750 | 3.285 | 152 | 18/31 | 0.2109 |
| Diagnostic `c0_with_champion_paging` (in code) | 0.5585 | 0.4931 | 0.8236 | 0.733 | 95 | 25/31 | 0.3409 |
| Diagnostic `b_if_with_champion_paging` (in code) | 0.5132 | 0.4049 | 0.8514 | 1.049 | 101 | 25/31 | 0.3512 |

- **Admissible set (`selection_trace`):** 24 configs across 2 scorers (`c2c_subif_q4`, `c4_e2`).
  - Near-tie set (`Fmax = 0.4714`): `c2c_subif_q4|b0.01|p2of3|s0.995|c12` (`F=0.4714`, `FP/wk=0.759`) and `c2c_subif_q4|b0.02|p2of3|s0.995|c12` (`F=0.4694`, `FP/wk=0.768`).
  - Winner by min `FP/wk`: `c2c_subif_q4|b0.01|p2of3|s0.995|c12`.
- **4-fold grouped CV under R-S3-1:** `in_sample_F_mean = 0.4832`, `held_out_F_mean = 0.4571`, **`optimism_mean = 0.0261`**, `family_selection_counts = {'c1if_k5': 1, 'c2c_subif_q4': 3}`:
  - Fold 0 (`n_adm=35`): `c2c_subif_q4|b0.01|p2of3|s0.995|c12` (`in=0.4619`, `out=0.5000`)
  - Fold 1 (`n_adm=36`): `c1if_k5|b0.01|p2of3|soff|c12` (`in=0.5112`, `out=0.4365`)
  - Fold 2 (`n_adm=37`): `c2c_subif_q4|b0.01|p2of3|s0.995|c12` (`in=0.4688`, `out=0.4793`)
  - Fold 3 (`n_adm=47`): `c2c_subif_q4|b0.01|p2of3|s0.995|c12` (`in=0.4910`, `out=0.4127`)
- **RANDOM band under champion paging:** `seeds=[42, 57]`, `p2_5=0.0000`, `p97_5=0.1569`.
- **Extended G0:** `pass = True` (all 5 conjuncts `True`: `f_gt_c0`, `fp_le_c0`, `recall_ge_margin`, `vus_ge_margin`, `precision_gt_random`).
- **R12 flags:** **`[]` (empty — zero flags triggered; `ΔF = 0.2973 <= 0.30`; waiver not even needed).**

## §7.2 Artifact assertions & SHA-256 (uncommitted, pre-S3 re-check)

All §7.2 assertions passed cleanly (`configs_evaluated == 291`, `grid.size == 288`, `g0.pass == True`, `r12_flags == []`, `champion_manifest.sha256` matches, `split_manifest_sha256` matches, `sealed_read_log.json` absent):

- `projects/03-anomaly-detection/reports/nab_v2/dev_baselines.json` (`44,662` B): `94a027f926fdd3ae6d07db00bda3723678428f41d2c7d419da92e3ee91889d04`
- `projects/03-anomaly-detection/reports/nab_v2/dev_selection.json` (`1,191,217` B): `389aeccc01bbfe82f5ad31e401e5f96455f80d9fb8e21b5bd535927b3b1817ec`
- `projects/03-anomaly-detection/reports/nab_v2/dev_cv.json` (`4,244` B): `01a3d5cd86b6b63a43795838e9f9b5796bb46918fc7be4045fffe729a59aa9cc`
- `projects/03-anomaly-detection/reports/nab_v2/dev_run_log.json` (`4,163` B): `91e2d6b74cfab5863d7563a30091d97b6c95628d90274d35f39a6ac53c289254`
- `projects/03-anomaly-detection/reports/nab_v2/champion_manifest.json` (`3,898` B): `afa3dcdba1feabbd2b040649bfb1451402cf462e0c7f51579d85fe9a6a9eb2dd`
- `projects/03-anomaly-detection/reports/nab_v2/champion_manifest.sha256` (`89` B): `f0a8f7d82bd4f02e9af2a78536993bbecca97317f2f8e9abc4561d1028a93309`
- `sealed_read_log.json`: **does not exist** (0 sealed reads).
