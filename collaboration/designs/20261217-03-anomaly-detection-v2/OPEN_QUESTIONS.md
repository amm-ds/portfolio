# Open Questions — S2 Stop before S3 Review (`03-anomaly-detection v2`)

Date: 2026-12-17
Status: **Stopped per §0 rule 3 / §6.4 before champion commit; awaiting S3 Opus review.**
Sealed status: **0 sealed reads** (`sealed_read_log.json` does not exist; SEALED 46 series remain completely unread).

## 1. R12 stop trigger fired: `dev_delta_F = 0.3312 > 0.30`

`nab-v2-dev` completed cleanly with `G0 = True`, `champion = c1if_k3|b0.01|p2of3|soff|c12` (`F = 0.5027`, `FP/wk = 0.472`, `VUS = 0.2841`) vs `c0_v1port|v1port` (`F = 0.1715`, `FP/wk = 3.648`, `VUS = 0.3408`), giving `ΔF = +0.3312` (> 0.30 R12 surprise threshold).

### Root-cause diagnosis (pure DEV, zero leakage)

1. **No leakage:** All 96 R10 bit-identity tests + 75 paging perturbation tests + 13 sealed-guard/AST tests passed with 0 skips. `c1if_k3` absolute DEV `F = 0.5027` is realistic (far below 0.90), and CV shows honest positive optimism (`in=0.5087`, `out=0.3623`, `optimism=+0.1465`).
2. **Primary mechanism (~+0.285 of the +0.331 ΔF): v1-port static paging collapses under NAB's full 85–97% scored span.**
   - Putting `c0_v1port`'s exact same scores through the champion's causal P1–P4 paging (`C0 + champ_paging`) raises `C0` from `F = 0.1715 → 0.4569` (`FP/wk = 3.648 → 1.529`, `det = 21/31 → 28/31`).
   - Switching detector from `C0` to `c1if_k3` under the same paging adds `+0.0458` F1 (`0.4569 → 0.5027`) and cuts `FP/wk` by 69% (`1.529 → 0.472`).
3. **Secondary mechanism (potential bug in `V1EnsemblePort.fit`):**
   - In `V1EnsemblePort.fit` (`ts_detectors.py:626`), LOF's fit-window reference scores are computed via `_lof_test_scores(lof_model, f_fit)` (matching v1 `nab_sweep.py`).
   - Because `lof_model.kneighbors(f_fit)` includes each training point itself at distance `0.0`, `ref_lof` is systematically shifted down compared to out-of-sample `_lof_test_scores(lof_model, f_seg)` (on `ec2_cpu_utilization_24ae8d` seg 0: `fit_q98 = 4.27` vs `-negative_outlier_factor_ = 5.93`, inflating seg 0 exceedance from `2.72%` to `4.70%`).
   - This makes `c0_v1port` fire MORE false pages (`243` total, `FP/wk = 3.648`, `F = 0.1715`) than single-model `b_if` (`187` pages, `FP/wk = 2.712`, `F = 0.2853`) under static `v1-port` thresholding.
   - Note: using `-lof_model.negative_outlier_factor_` for `ref_lof` (leave-one-out training LOF, which is how sklearn defines training LOF!) would remove the self-neighbor downward bias on `C0`'s static threshold while keeping `c0_v1port` strictly causal and faithful to LOF's training distribution.

## 2. Secondary observation for S3: Champion DEV VUS-PR vs Gate G5

- The selected champion `c1if_k3|b0.01|p2of3|soff|c12` has DEV `VUS-PR = 0.2841`, which is **−0.0567 lower** than `c0_v1port` (`0.3408`) and `b_if` (`0.3512`).
- Gate G5 on SEALED requires `Δ VUS-PR CI95[0] >= −0.02`.
- By contrast, `c2c_subif_q4|b0.01|p2of3|s0.995|c12` achieves DEV `F = 0.4714` and `VUS-PR = 0.3558` (+0.0150 over `c0_v1port`), and `c4_e2|b0.01|p2of3|soff|c12` achieves `F = 0.4502` and `VUS-PR = 0.3379` (−0.0029 vs `c0_v1port`).
- Because the selection rule ranks solely on `F` (with `VUS-PR` only a 3rd-level tie-breaker inside `Fmax - 0.01`), a detector with higher `F` (`c1if_k3`) beat higher-VUS detectors (`c2c_subif_q4`, `c4_e2`).

## 3. DST duplicate timestamps fix (disclosed bug fix)

- 4 of the 12 DEV NAB series (`ec2_disk_write_bytes_1ef3de`, `ec2_request_latency_system_failure`, `machine_temperature_system_failure`, `occupancy_t4013`) contain duplicate timestamps (US DST transitions / duplicate 5-min blocks).
- `dev_run_log.json` records `run_index: 1` (failed during `build_context` before any scoring) and `run_index: 2` (completed after allowing non-decreasing timestamps + positional NaN padding in `_v1_rolling_features`).

## Questions for Opus S3 Review

1. **R12 waiver vs `V1EnsemblePort` LOF reference fix:** Should we (a) fix `V1EnsemblePort.fit` to use `-lof_model.negative_outlier_factor_` as `ref_lof` (a real self-neighbor calibration bug that artificially depressed `C0` below `B-IF`), re-run `nab-v2-dev` (logged as `run_index: 3`), and re-check R12; or (b) keep `_lof_test_scores(lof_model, f_fit)` for exact v1 `nab_sweep.py` fidelity and waive R12 `dev_delta_F > 0.30` given the paging-mechanism diagnosis?
2. **G5 VUS-PR risk on DEV:** Because SEALED has not been touched, should we (a) proceed to S4 with the pre-registered DEV selection rule as-is (honest test of whether `c1if_k3` passes or fails G5 on SEALED), OR (b) issue a pre-sealed handoff revision (e.g. adding a DEV-side G0 VUS non-inferiority check `champion_VUS >= c0_VUS - 0.02`, or keeping the rule untouched)?
3. **S3 Verdict:** `GO` (with or without the LOF fix) or `NO-GO` (revision required before S4)?
