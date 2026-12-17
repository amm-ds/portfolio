# Review response: 03-anomaly-detection v2, S3 dev and leakage review

Date: 2026-12-17
Reviewer: Claude Code (Opus 5.5), designer of record for `01-design-brief.md` and `03-implementation-handoff.md`
Implementation: working tree on `main` @ `995c6917` (S1 seal committed). The S2 code, tests and `reports/nab_v2/*` are uncommitted. DEV `run_index` 2 produced champion `c1if_k3|b0.01|p2of3|soff|c12`, and `OPEN_QUESTIONS.md` stopped the run on R12.
Status: **GO (S3 re-check, 2026-12-17; see `## S3 Re-check` at the end)**. The original S3 verdict below was NO-GO; it is superseded by the re-check.

Sealed blindness during this review:
- I read no SEALED CSV and no SEALED label window.
- I did not run `nab-v2-sealed`. `sealed_read_log.json` does not exist.
- I read only the 12 DEV CSVs, and only by key from `DEV_KEYS`.
- I wrote no code and made no git mutations. All probes are in the session scratchpad.

---

## Verdict

**NO-GO. The current champion manifest must not be committed.** The S2 implementation is mostly faithful and well isolated. Three defects block the freeze, and all three can be fixed on DEV, with the sealed read still untouched:

1. **Causality defect in the champion's own scorer family (R10 fails on real NAB data).** Polars `rolling_mean_by` / `rolling_std_by` with `closed="right"` put every row that shares a timestamp into the same window. So the first row of a duplicate-timestamp block sees the rows after it.
   - This affects `c1if_k3` (the champion), `c1if_k5`, `c4_e1` and `c4_e2`.
   - It hits 3 DEV series, including a 12-row block at `2014-03-09 03:00`.
   - The SEALED AWS and KnownCause series probably have the same DST artefacts.
   - The R10 suite missed it because every fixture has strictly increasing timestamps.
2. **C0 handicap bug (Q1).** The LOF reference set in `V1EnsemblePort.fit` is computed with each training point as its own neighbour. That calibration bug inflates C0's false pages. A gated comparator cannot carry a bug in its disfavour.
3. **The selection rule does not match the gates (Q2).** The rule ignores G5. The selected champion already misses the DEV point analogue of G5 by a wide margin, so a single sealed read would almost certainly end in `negative_result` for a reason knowable today. I am issuing a pre-sealed revision below.

After the three fixes, re-run DEV as `run_index 3` and return for a short S3 re-check (§6). The R12 ΔF waiver is pre-granted under explicit conditions (§3.1), so no new `OPEN_QUESTIONS.md` cycle is needed if those hold.

---

## 1. Leakage and causality audit

### 1.1 R10 coverage

| Check | Evidence | Result |
|---|---|---|
| Scorer R10 cases | `pytest --collect-only tests/test_nab_stream.py` collects 96 `test_future_perturbation_bit_identity[...]` cases (16 ids × 3 cuts × 2 kinds) | ✔ |
| Paging R10 cases | 75 `test_paging_future_perturbation_bit_identity[...]` cases (24 grid + v1-port, × 3 cuts) | ✔ |
| Skips | I re-ran the 8 v2 test files under the thread env and `nice -n 10`: **244 passed, 0 skipped, 0 xfailed** (59 s) | ✔ |
| Meta-test strength | `test_perturbation_tests_not_skipped` checks constants (`== 96`), not the collected count. `-rs` covers the gap | nit |
| **Duplicate-timestamp R10** | Not covered. The only duplicate test (`test_duplicate_timestamps_handled_without_fanout`) checks array shapes only | **✘ gap: see 1.3** |

### 1.2 Row-wise scoring and fit isolation

- `run_stream` (`nab_stream.py:180-216`) fits each segment on `[max(0, r_k − 20000), r_k)` after dropping non-finite rows. It scores only `[r_k, r_{k+1})`. Probation rows get in-sample scores from segment 0, and they are never paged or scored for metrics.
- Every fitted object maps rows independently: `test_rowwise_scoring` passes.
- `SubPCA` uses explicit contractions instead of BLAS GEMM, which removes batch-size dependence. That is correct.
- `left_matrix_profile` matches brute force on real DEV data, not only on the n = 300 fixture. I checked 60 random rows each on `speed_6005` (m = 72), `ec2_cpu_utilization_24ae8d` (m = 72) and `ambient_temperature` (m = 8). The largest absolute error was ≤ 7.5e-14. The code contains no FFT.
- `seasonal_residual`:
  - lag lookup by `searchsorted`, with `idx < row`;
  - 24 h fallback median over `values[lo:t]`;
  - 7-day MAD over `r[lo:t]`.

  All three are strictly past by index. They stay correct with duplicates.
- `paging.compute_rolling_thresholds` takes its reference from `ts < u ≤ ts[t]`, so it is strictly past by timestamp. I probed all 24 paging configs with a 12-row duplicate block at the cut: **0 / 24 failures**.
- `page_v1_port` uses a static τ per segment from the fit reference, with strict `>`. It pages at the first row of each episode, with a cooldown by timestamp. This matches handoff §2.6.

### 1.3 DST and duplicate-timestamp fix: **R10 violation in `SeasonalIF.features`** (blocker B1)

**DEV evidence** (DEV CSVs only):

| Series | Duplicate structure after `sort(maintain_order=True)` |
|---|---|
| `ec2_disk_write_bytes_1ef3de` | 11 consecutive duplicate pairs: a 12-row block at `2014-03-09 03:00` (the spring-forward hour collapsed) |
| `ec2_request_latency_system_failure` | the same 12-row block at `2014-03-09 03:00` |
| `machine_temperature_system_failure` | the file goes back in time once (`02:55 → 02:00`, a repeated hour). The stable sort interleaves it into 12 duplicate pairs |
| `occupancy_t4013` | 1 duplicate pair |

**Polars behaviour** (polars 2.0.0, synthetic data): with `ts = [00:00, 00:05, 00:05, 00:10, 00:15]`, the 1 h `rolling_mean_by(closed="right")` at row 1 equals `mean(z[0:3])`. When `z[2]` changes from 3 to 300, row 1 changes from 2.0 to 101.0. So **row i reads row i + 1 whenever the two share a timestamp.**

**R10 probe.** I used the `make_series` fixture with a 12-row block at `ts[800]`, then scaled `x[801:]` by 10:

| Scorer | R10 bit-identity on `scores[:801]` |
|---|---|
| `c1if_k3`, `c1if_k5`, `c4_e1`, `c4_e2` | **fail; first differing row = 800** |
| the other 12 ids (`c1z_*`, `c2*`, `c3_*`, `c0_v1port`, `b_if`, `b_sn`, `random`) | pass |

The look-ahead reaches at most 11 rows (55 min), and only inside duplicate blocks. On DEV that is about 24 rows out of about 70k, so it cannot explain ΔF = +0.33. It is still a real breach of the brief §4.2 contract: "features at row *t* use readings ≤ *t*", where row order is the stream order. It also lands in the champion's scorer and would carry into SEALED.

**Ruling on the rest of the DST fix:**
- `maintain_order=True` is correct and deterministic.
- Accepting non-decreasing timestamps is correct.
- Taking the median of positive diffs only is correct.
- The positional NaN pad in `_v1_rolling_features` is correct. `build_series_features` uses row-count windows, and `drop_nulls` removes only the `max(windows) − 1` warm-up prefix.
- Interleaving the repeated hour in `machine_temperature` is acceptable under timestamp-order semantics. Disclose it in the S6 limits.

**Required fix (B1).** In `SeasonalIF.features`, compute the time windows on a tie-broken key:
- `dup_rank = np.arange(n) − np.searchsorted(ts_ns, ts_ns, side="left")`;
- `key_ns = ts_ns + dup_rank`, cast to `Datetime("ns")`;
- roll by `key_ns` instead of `timestamp`.

The key stays sorted, because distinct NAB timestamps are ≥ 1 min apart and offsets are ≤ 11 ns. Row *i* then sees earlier rows of its block but not later ones. Window edges move by nanoseconds only.

A pure-NumPy index window also satisfies the contract: lower bound `searchsorted(ts, ts[t] − w, "right")`, upper bound row *t*. Either fix is accepted.

**Required test (B1).** Add a duplicate-block variant to the R10 matrix: `kind="dup_block"`, a 12-row duplicate block starting at the cut row plus the `shift` perturbation. That adds 16 × 3 = 48 cases, so update the meta-test to 144. Make the meta-test count collected items, not constants, if that is cheap.

### 1.4 Loader and AST isolation

- `load_dev_frame` / `load_dev_labels` reject non-DEV keys and check manifest roles against `DEV_KEYS`.
- `SealedReadToken` raises `TypeError` unless it gets the module sentinel. `_issue_token` requires `guard_state`.
- `load_sealed_*` check the token type and SEALED membership.
- The AST test confines `combined_windows`, `fetch_labels`, `load_official_windows`, `_issue_token` and `load_sealed_*`.
- `test_run_dev_never_touches_sealed_loader` passes. `nab_v2_select.py` does not import `nab_v2_sealed`. ✔

Hardening nits (not blocking):
- The AST test does not forbid `_read_label_file` outside `nab_corpus.py`.
- It matches call names only, so an aliased `ImportFrom` (`import load_sealed_frame as f`) would get past it.
- Add both checks.

### 1.5 `nab_v2_sealed.py` guard and G1–G6

**Guard.**
- `verify_preconditions` checks, in order: split hash; champion manifest exists and its sha matches the sidecar; all four files tracked and clean; `scoring_core_sha256` equal; split sha equal; no prior `started` event unless a non-empty reason is given. All of this runs before the `started` append, and the `started` append comes before `_issue_token` and any sealed load.
- The read log is hash-chained (`prev_sha256` / `event_sha256`) and verified on every append.
- A crash after `started` counts as a read.
- Matches handoff §2.9. ✔

**G1.**
- Uses `last_commit_utc(split)` against the first DEV `started` event. Current values: `10:47:26Z` vs `11:04:31Z`, so it passes as of today.
- Checks the champion commit against the read `started` event, and that exactly one read started.
- Using the *last* commit is stricter than the brief, which is correct.

**G2–G6.** Rules match the brief:
- G2: `delta > 0 and ci95[0] > 0`;
- G3: `delta ≤ 0 and ci95[1] ≤ 0` over all 46;
- G4: `ci95[0] ≥ −0.05`;
- G5: `ci95[0] ≥ −0.02` over keys with VUS;
- G6: `>` the p97.5 of 16 RANDOM draws under the champion's paging.

`test_gate_rules_boundaries` pins the equality cases. ✔

**Hardening nit.** `verify_preconditions` does not refuse a manifest whose `selection.g0.pass` is false. Add that check: it is one line, and it would back up the human S3 gate.

### 1.6 Timestamp-derived constants (disclose, no change)

`ctx.step_s`, and the `step_ns` used in paging and the NAB (b) ECDF, are medians over the **whole** series' timestamps. They depend on future *timestamps*, never on future values. The sampling cadence is structural metadata, already recorded as `median_step_s` in the seal manifest. R10, which perturbs values, holds. Accept this, and state it in the S6 limits ("cadence treated as known metadata").

---

## 2. Selection and CV audit

### 2.1 Grid, trace and artifacts

- `dev_selection.json` records `configs_evaluated = 291` and `grid.size = 288`. The 24 paging ids are in nested order, with 12 scorers × 24 plus 3 comparators at v1-port.
- Trace:
  - `Fmax = 0.5027`;
  - near-tie set = {champion} only. The runner-up `c1if_k5` at 0.4925 is 0.0002 outside the 0.01 band;
  - `after_fp = after_vus = champion`.
- The rule as implemented equals the pre-registered rule. ✔
- The `run_count_disclosure` field reads `dev_runs_completed = 1`, but two runs *started*: run 1 crashed in `build_context`. Record `dev_runs_started` as well. The story must disclose both.

### 2.2 Grouped CV

- The 4 folds of 3 series are assigned from the sha256 order. Each fold selects on 9 series and scores on the held-out 3.
- `in = 0.5087`, `out = 0.3623`, `optimism = +0.1465`. The sign is honest, and R12's reverse-optimism trigger does not fire.
- Each fold picks a different scorer (`c1if_k3`, `c1z_k3`, `c1if_k5`, `c2c_subif_q4`). With 12 series, **the selection is unstable**. Disclose this; it is not a gate.
- The champion's F is carried by sparse paging. Five of the 12 series have exactly one or two pages and 0 false pages, which gives F = 0.67 or 0.80 per series. Per-series F is therefore very granular, and that is where the 0.15 optimism comes from.

### 2.3 Unfit segment `speed_7578|c2b_mp_q2`

Probation is 169 rows, m = 144, and the exclusion zone is ⌈144/4⌉ = 36. The first finite matrix-profile row is 179, so segment 0 has 0 finite fit rows. Its 113 rows score NaN, which never pages and is min-filled for VUS. This is handled per handoff §2.4 ("a segment cannot fit… rows score NaN, recorded"), not brief §4.2 as `OPEN_QUESTIONS.md` says. **Correct behaviour, not a bug.**

### 2.4 Why C2b (matrix profile) scored low: **real, not a bug**

- The best configs are `c2b_mp_q2` F = 0.125 and `c2b_mp_q4` F = 0.066.
- VUS-PR is 0.155–0.167, the lowest of any scorer. Because VUS is threshold-free, the weakness is in the score itself, not in paging.
- The implementation is exact on real DEV data (§1.2).
- The cause is the z-normalised shape distance:
  - Median nearest-neighbour distance is 0.73–0.78 × √(2m) on `ec2_cpu_utilization_24ae8d` and `speed_6005`. Most windows have no close past match, so the profile is close to saturated everywhere and discords do not stand out.
  - z-normalisation discards amplitude and offset, and amplifies quantisation. `ec2_cpu_24ae8d` has only 29 distinct values. NAB's AWS, KnownCause and Traffic anomalies are mostly amplitude spikes and level shifts.
  - With the 24 h fallback period, m is 8 (`ambient`) or 12 (`nyc_taxi`) readings. Windows that short are dominated by noise once z-normalised.
- Report this as a finding: "z-normalised discord is the wrong invariance for NAB's amplitude-type anomalies". Do not tune it: that would be a grid change.

---

## 3. R12 stop trigger and `OPEN_QUESTIONS.md` rulings

### 3.1 R12 `dev_delta_F = 0.3312 > 0.30`

**Diagnosis accepted.** R12 exists to catch leakage. The audit above found one leak (B1). It is bounded to duplicate-timestamp blocks, about 24 DEV rows, and cannot produce +0.33. The decomposition in `OPEN_QUESTIONS.md` is the pre-declared C0+P diagnostic:
- C0 scores through the champion's paging rise from F = 0.1715 to 0.4569;
- so about 86% of ΔF is the paging layer, and +0.046 is the detector.

That is the mechanism the brief targets (RC4, RC5, RC7). It is plausible, because v1-port paging under the full NAB span is capped by its cooldown at 3.6 false pages per week.

**Pre-granted waiver for `run_index 3`.** The ΔF > 0.30 flag is waived for the re-run, without a new `OPEN_QUESTIONS.md` cycle, **if and only if all of these hold**:
1. B1, B2 and B3 are in. The full suite passes with the 48 new duplicate-block R10 cases (144 scorer + 75 paging), with 0 skips.
2. `r12_flags` contains no flag other than `dev_delta_F=…`.
3. `dev_baselines.json` carries the C0+P diagnostic **computed in code** (R3 below), and `F(C0+P) − F(C0) ≥ 0.5 × ΔF`.
4. CV `optimism_mean ≥ 0`, computed under the revised rule.

If all four hold, replace the §7.2 assertion `sel["r12_flags"] == []` for this run with `set(sel["r12_flags"]) <= {flag starting with "dev_delta_F="}` plus checks 3 and 4. Record the waiver in `EXEC-S2.md`. If any condition fails, stop and write `OPEN_QUESTIONS.md` as usual.

### 3.2 Question 1: LOF reference in `V1EnsemblePort.fit`

**Ruling: (a). This is a real bug. Fix it.** Set `ref_lof = -lof_model.negative_outlier_factor_`, re-run as `run_index 3`, and re-check.

Evidence and reasoning:
- **The bias is real.** On `ec2_cpu_utilization_24ae8d` segment 0 I reproduced it: `kneighbors(f_fit)` returns the point itself at distance 0 for 100% of fit rows.
  - With self-included scores, the reference q98 is 4.267 and segment-0 exceedance is 4.70%.
  - With the leave-self-out scores (`-negative_outlier_factor_`), q98 is 5.927 and exceedance is 2.72%.
  - The test rows are scored correctly, with 20 true neighbours. So the ECDF compares test scores against a reference set computed under a different neighbour definition, and the scores are not exchangeable.
- **Fidelity to v1 does not justify keeping it.** v1's `nab_sweep.run_series` does compute `ref_scores = scorer(x[:n_train])` with the same self-neighbour LOF. But v1's *ensemble* ranks each member within its own batch (`_ranks`), which removes any per-member scale shift. **The bug had no effect in v1's C0 and only took effect when Δ6 replaced batch ranks with ECDF against the fit reference.** Keeping it would not reproduce v1; it would add a handicap v1 never had.
- **The contract already says so.** `FittedScorer.reference` is "in-sample scores on the fit rows". For a `novelty=False` LOF, sklearn defines that in-sample score as `negative_outlier_factor_`.
- **The fix helps the comparator.** A comparator fix that makes G2 and G3 harder is the only direction a reviewer can approve without integrity risk. The story should state: "C0's LOF reference was corrected pre-sealed; the fix favours C0."
- **Scope:** only the `ref_lof` line changes. Test rows keep `_lof_test_scores` (brief §4.4). Probation in-sample scores, `fitted(f_prob)`, stay self-included. They feed only the P1 reference of the C0+P diagnostic and no metric. Note that in the docstring; no change is needed.
- **Required test:** `test_v1port_lof_reference_is_leave_self_out`. On a fixture, check that `fitted.lof_ref_sorted == np.sort(-lof.negative_outlier_factor_)` for the same fit rows.
- This is a bug fix under handoff §6 step 13, not a rule change. It changes the scoring-core sha, which is fine before the freeze.

### 3.3 Question 2: champion VUS-PR versus G5

**Ruling: (b). Issue a pre-sealed DEV revision (handoff revision R-S3-1, below). Leave G1–G6 untouched.**

Reasoning:
- **G5 failure is predictable from DEV.** On DEV, `c1if_k3 − C0` VUS-PR = −0.0568: SD 0.0825 across series, below C0 on 9 of 12 series, DEV SE ≈ 0.024. On about 40 sealed series the bootstrap half-width is about 0.026. G5 needs `ci95[0] ≥ −0.02`, which means a sealed point estimate of roughly +0.006 or more. That is about 2.6 DEV standard errors above the DEV estimate. Freezing `c1if_k3` would spend the only read on an `all_pass = false` that DEV already predicts.
- **The cause is a design omission, my own.** The selection objective (F, then FP, with VUS only as a third tie-breaker) did not reflect one of the six pre-registered gates. Δ7 created G0 precisely "to avoid spending the only sealed read on a champion that does not beat C0 on DEV". That rationale applies equally to the gate analogues G0 left out.
- **The process allows it.** Handoff §6 step 13 provides for "a handoff revision from Claude" for rule changes after a completed DEV run. Brief §4.6 states that iterating on DEV is legitimate because DEV is consumed. The sealed set has had 0 reads, so the sealed test stays clean for whatever is frozen.
- **Rejected alternatives:**
  - relaxing or dropping G5: moves a sealed goalpost; not allowed;
  - picking `c2c_subif_q4` by name: config shopping;
  - adding a buffer above the gate margin: an arbitrary new constant.
- **Transparency.** On today's DEV numbers, the revised rule leaves 24 admissible configs from two scorers (`c2c_subif_q4`, `c4_e2`) and would select `c2c_subif_q4|b0.01|p2of3|s0.995|c12` (F = 0.4714, FP/wk = 0.759, VUS = 0.3558). I know this before issuing the revision. It is justified by aligning selection with the gates, not by which config wins. The re-run CV measures the optimism of the revised rule, and the story must disclose the revision, its date, its reason, and that the reviewer knew the likely winner. After B2, C0's VUS will shift, so the admissible set is recomputed by code. Nobody chooses it by hand.

#### Handoff revision R-S3-1 (binding for `run_index 3`, append to `03-implementation-handoff.md` as §6.5)

1. **Admissibility, before ranking (`nab_v2_select.select`).**
   - A candidate config `c` is *admissible* on a key set K if, with `C0 = c0_v1port|v1port` aggregated over K:
     - `FP(c) ≤ FP(C0)` (G3 point analogue);
     - `recall(c) ≥ recall(C0) − 0.05` (G4 analogue);
     - `VUS(c) ≥ VUS(C0) − 0.02` (G5 analogue).
   - Apply the existing rule (near-tie 0.01 → min FP/week → max VUS-PR → grid index) to admissible configs only. `Fmax` is taken over the admissible set.
   - If no config is admissible, the champion is `None`, G0 fails, and there is no sealed read (existing rule).
   - Margins are the pre-registered gate margins, applied to DEV point estimates. No CI on n = 12.
2. **`select()` signature.** Add `comparator_rows` (C0's per-series rows) so that admissibility uses C0 aggregated over the same `keys`. `grouped_cv` passes C0 rows and applies admissibility to each fold's train keys.
3. **G0 extended.** `pass = F > F_C0 ∧ FP ≤ FP_C0 ∧ recall ≥ recall_C0 − 0.05 ∧ VUS ≥ VUS_C0 − 0.02 ∧ precision > p97.5(RANDOM under the champion's paging)` (G6 analogue). Record each conjunct.
4. **RANDOM under candidate paging.** Implement handoff §2.8 step 5 as written: RANDOM seeds 42–57 through the champion's paging config at least. Cache τ per (seed, budget, severity). Write it to `dev_baselines.json → random_band_champion_paging {draws, p97_5}`.
5. **C0+P diagnostic in code.** Write `dev_baselines.json → c0_with_champion_paging {aggregate, per_series}`, and the same for `b_if_with_champion_paging`. Reported, not gated.
6. **Artifacts.**
   - `selection_trace` gains `admissible: [ids]` and `admissibility_rule`.
   - `dev_selection.json → run_count_disclosure` gains `dev_runs_started`.
   - The champion manifest's `selection.rule` becomes `"admissible (DEV point analogues of G3/G4/G5 vs C0) -> near-tie 0.01 -> min false pages/series-week -> max VUS-PR -> grid index"`.
   - Add `selection.rule_revision: "R-S3-1, collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-dev.md"`.
   - Add `selection.r12_flags` and `selection.r12_waiver` (text of §3.1, or `null`).
7. **Tests.**
   - `test_selection_admissibility_filters_before_ranking`: a hand table where the max-F config fails the VUS analogue.
   - `test_g0_extended_conjuncts`: each conjunct fails in isolation.
   - Update `test_selection_rule_near_tie_then_fp_then_vus_then_index` and `test_champion_manifest_schema_and_sha` for the new fields.
8. **Unchanged:** the grid (288 + 3), all constants, P1–P4, G1–G6, the sealed module's gate code, and R12 thresholds.

---

## 4. Champion manifest and CPU guard audit

**Champion manifest** (current file, void after the re-run):

| Check | Value | Result |
|---|---|---|
| Schema keys vs handoff §3.4 | all present | ✔ |
| sha256 vs sidecar | `4c830ed8…50c7e9` both | ✔ |
| `scoring_core_sha256` vs current tree | `aa58a925…3563e`, recomputed now: equal | ✔ |
| `split_manifest_sha256` | `04f07362…258586` = committed split, and `shasum -c` OK | ✔ |
| `git_head_at_freeze` | `995c6917` (S1). S2 code was uncommitted, and the core sha pins its content | ✔ (expected) |
| R12 or waiver recorded | absent | add per R-S3-1 §6 |

**CPU guard:**

| Guard | Evidence | Result |
|---|---|---|
| `n_jobs ≤ 8` | `NabV2Config.n_jobs le=8`; CLI `_validate_n_jobs`; `run_nab_v2_dev` / `run_nab_v2_sealed` re-check; `test_n_jobs_cap`; run log `n_jobs: 8` | ✔ |
| Inner threads | `joblib.parallel_config(backend="loky", inner_max_num_threads=1)`; every IF/LOF `n_jobs=1` | ✔ |
| OCSVM fit rows ≤ 5000 | `ocsvm_max_fit_rows le=5000`; per-series max recorded; overall max = 5000 (ambient, machine_temperature, nyc_taxi). SubPCA uses the same cap | ✔ |
| Thread env | recorded in `dev_run_log.json` (`OMP/OPENBLAS/MKL/VECLIB=1`, `POLARS=2`); `nice -n 10` per `EXEC-S2.md` | ✔ |
| Runtime | 376.9 s against a 1 h estimate | ✔ |
| **Peak RSS < 4 GB** | `dev_run_log.peak_rss_mb = 397.8` is `RUSAGE_SELF`, the **parent only**. The `/usr/bin/time -l` figure of 1,430 MB is the largest *single* process. **Combined RSS across the 8 loky workers was not measured**, so the EXEC claim "well below 4 GB cap" is unproven. A bound of 8 × 1.43 GB exceeds it | **✘ evidence gap (R2)** |
| No torch or Metal | none of the v2 modules imports either | ✔ |

---

## Required changes

| Severity | Finding | Evidence | Required resolution |
|---|---|---|---|
| blocker (B1) | `SeasonalIF.features` reads up to 11 future rows inside duplicate-timestamp blocks (champion family; also `c1if_k5`, `c4_e1`, `c4_e2`) | §1.3: Polars probe; R10 probe fails at row 800 for 4 ids; DEV duplicate blocks on 3 series | Tie-broken rolling key or index windows (§1.3), plus 48 duplicate-block R10 cases (meta-test → 144) |
| blocker (B2) | `V1EnsemblePort.fit` LOF reference includes each point as its own neighbour, so C0's threshold is mis-calibrated against it | §3.2: q98 4.267 vs 5.927; exceedance 4.70% vs 2.72% | `ref_lof = -lof_model.negative_outlier_factor_`, plus `test_v1port_lof_reference_is_leave_self_out` |
| blocker (B3) | The selection rule does not reflect G5; the champion misses the DEV G5 analogue by −0.057 | §3.3 | Implement handoff revision R-S3-1 (§3.3) |
| major (R1) | The R12 waiver needs the decomposition in a committed artifact | `C0 + champ_paging` was computed ad hoc | R-S3-1 items 4–5 (C0+P and the RANDOM band under champion paging, computed in code) |
| major (R2) | Combined memory across workers is unmeasured | §4 | During `run_index 3`, sample the summed RSS of the process tree (for example `ps -o rss= -g <pgid>` every 2 s) and record the maximum in `EXEC-S2.md`. If it exceeds 4 GB, rerun with `--n-jobs 4` |
| minor (R3) | `run_count_disclosure` omits the crashed run | §2.1 | Add `dev_runs_started` (R-S3-1 item 6) |

## Suggestions

| Suggestion | Reason | Owner decision needed |
|---|---|---|
| `verify_preconditions` refuses when `champion_manifest.selection.g0.pass` is not true | Code backstop for the human S3 gate | no |
| AST test also forbids `_read_label_file` outside `nab_corpus.py` and checks `ImportFrom` aliases | Closes two bypasses | no |
| Add `model.py`, `nab.py`, `range_pr.py` and `nab_vus.py` to `nab_v2_dev` DVC deps | Mirror `SCORING_CORE`, since C0 depends on `model.py` / `nab.py` | no |
| S6 limits: cadence treated as known metadata (§1.6); `machine_temperature` repeated hour interleaved by the stable sort (§1.3); selection instability across folds (§2.2); C2b invariance finding (§2.4) | Truth in copy | no |

## Verification checked

- [x] Scope matches the handoff, except for B1–B3 above.
- [x] Tests cover the behaviour change: 244 v2 tests pass with 0 skips. The duplicate-timestamp R10 gap is listed under B1.
- [x] Generated artifacts are source-derived: the core sha matches the tree, and the artifact shas match `EXEC-S2.md`.
- [n/a] Public copy: no copy changed before S6.
- [x] Touched gates are green. I did not re-run ruff, mypy or `check_docs`; I relied on `EXEC-S2.md` for them.

## Closure

- **Verdict: NO-GO.** Do not commit the current `champion_manifest.json` / `.sha256`. Owner commit #2 is deferred.
- **Next step:**
  1. Kimi implements B1, B2 and R-S3-1, with their tests.
  2. Run the full §7.1 gates.
  3. Run `nab-v2-dev --n-jobs 8` as `run_index 3`, under the thread env and `nice -n 10`, with combined-RSS sampling.
  4. Update `EXEC-S2.md`, including the waiver evaluation from §3.1.
  5. Return for a short S3 re-check. That re-check covers only the §7.2 assertions as amended in §3.1, the B1/B2 tests, the admissible set and champion, the CV under the revised rule, and combined RSS. It will then issue GO or NO-GO.
- **Remaining risks:**
  - With 12 DEV series, selection is noisy (optimism 0.15, four different fold winners).
  - Even under R-S3-1, G5 passing on SEALED is not assured. The DEV admissibility check is necessary, not sufficient.
  - A sealed failure is published as a negative result (R4, R7). It is never re-run.
- **Sealed status at the end of this review:** 0 reads. `sealed_read_log.json` is absent.

---

## S3 Re-check

Date: 2026-12-17
Reviewer: Claude Code (Opus 5.5)
Implementation under review: working tree on `main` @ `995c6917`, uncommitted S2 code after B1/B2/R-S3-1, DEV `run_index 4` (`--n-jobs 4`). Evidence: `EXEC-S2.md`, handoff §6.5.
Scope: as set in §Closure above. Not a full re-review.

Sealed blindness during this re-check:
- I read no SEALED CSV and no SEALED label window.
- I did not run `nab-v2-sealed`. `sealed_read_log.json` does not exist.
- I did not start a DEV run (`dev_run_log.json` is unchanged).
- I wrote no code and made no git mutations. Probes are in the session scratchpad.

### Verdict: **GO**

This authorizes:
1. Owner Commit #2: the champion freeze, with the S2 code exactly as it is now.
2. Exactly one S4 sealed read, at `--n-jobs 4`, under the conditions in §R.6.

Every blocker, major and minor from the original review is resolved and verified below. The §7.2 assertions pass as written; the R12 waiver was not needed. I make one pre-sealed forecast (§R.5): **G4 is likely to fail on SEALED, and G5 is borderline.** This is a power limit of the pre-registered gates, not a selection defect: no config in the 288-config grid avoids it. It is recorded now so the outcome cannot be explained after the fact.

### R.1 B1: duplicate-timestamp causality. **Resolved**

- `ts_detectors.py:376-385`: `SeasonalIF.features` rolls on `key_ts = ts_ns + dup_rank`, with `dup_rank = arange(n) − searchsorted(ts_ns, ts_ns, "left")`. `ctx.ts` is `datetime64[ns]` (`nab_stream.py:92`), so adding the offset in ns is unit-correct. This is the fix specified in §1.3.
- `tests/test_nab_stream.py`: `PERTURB_KINDS` includes `dup_block` (a 12-row block at the cut, plus `×10` on rows after the cut). Collection gives **144** scorer cases, 48 of them `dup_block`, and **75** paging cases. `test_perturbation_tests_not_skipped` now counts collected items. ✔
- **Mutation check (mine):** I reinstated the pre-fix `rolling_*_by("timestamp")` with a pytest plugin and re-ran only the `dup_block` cases. Result: **12 failed, 36 passed**. The 12 failures are exactly `c1if_k3`, `c1if_k5`, `c4_e1` and `c4_e2` × 3 cuts. The new cases detect the original defect, and they pass on the fixed code.
- Nit (no action needed before the freeze): the `SeriesContext.ts` comment at `nab_stream.py:21` still says "strictly increasing". It should say non-decreasing.

### R.2 B2: C0 LOF reference. **Resolved**

- `ts_detectors.py:640`: `ref_lof = -lof_model.negative_outlier_factor_`. The test path is unchanged, and the docstring states the probation caveat.
- `test_v1port_lof_reference_is_leave_self_out` asserts that `lof_ref_sorted == sort(-negative_outlier_factor_)` on the same fit rows. ✔
- Effect on DEV C0: F 0.1715 → 0.1741, FP/wk 3.648 → 3.578, VUS 0.3408 → 0.3409. The fix helps C0, which is the direction required.

### R.3 B3 / R-S3-1 / R1 / R3 and the hardening items. **Resolved**

| Item | Evidence | Result |
|---|---|---|
| Admissibility before ranking | `nab_v2_select.py:178-256`: `_is_admissible` uses the G3/G4/G5 point analogues with ε = 1e-12, and `Fmax` is taken over the admissible set. I recomputed it from `aggregates`: **24 admissible** {`c2c_subif_q4`, `c4_e2`}, the same set as the trace | ✔ |
| Same rule in CV | `grouped_cv` passes `comparator_rows` to `select` on each fold's train keys, and records `n_admissible` per fold | ✔ |
| Extended G0 | 5 conjuncts, each recorded. `test_g0_extended_conjuncts` covers them | ✔ |
| RANDOM band under champion paging | `random_band_champion_paging`: seeds 42–57, 16 draws, p97.5 = 0.1569 | ✔ |
| C0+P and B-IF+P in code | `dev_baselines.json`: aggregate and 12 per-series entries each | ✔ |
| Disclosures | `run_count_disclosure = {started: 4, completed: 3}`; `selection_trace.{admissible, admissibility_rule}`; manifest `selection.{rule, rule_revision, r12_flags: [], r12_waiver: null}` | ✔ |
| Guard: `g0.pass` | `nab_v2_sealed.py:184` refuses the read, and a test covers it | ✔ (nit: truthiness check, not `is True`) |
| AST confinement | `_read_label_file` is now forbidden outside `nab_corpus.py`. `ImportFrom` checks `alias.name`, so `import … as f` is caught | ✔ |
| DVC deps | `nab.py`, `model.py`, `range_pr.py` and `nab_vus.py` added | ✔ (nit: `nab_sweep.py` is in `SCORING_CORE` but not in deps) |

### R.4 Artifacts, selection and CV (`run_index 4`)

**§7.2 assertions:** I ran the §7.2 block verbatim and it passes. Additional checks:
- `scoring_core_sha256` recomputed from the tree is `60eeb850…89565c`, equal to the manifest and to the `started` events for runs 3 and 4.
- The three `dev_artifacts` shas in the manifest match the files on disk.
- The six artifact shas match `EXEC-S2.md`.
- `split_manifest_sha256` is `04f07362…258586`.
- `sealed_read_log.json` is absent.

**Test suites:** I re-ran the 8 v2 suites under the thread env and `nice -n 10`: **295 passed, 0 skipped** (89.7 s). I did not re-run ruff, mypy, `check_docs` or the full project suite; for those I relied on `EXEC-S2.md` (413 passed, coverage 85.69%).

| Check | Value | Result |
|---|---|---|
| `configs_evaluated` / `grid.size` | 291 / 288 | ✔ |
| Champion | `c2c_subif_q4\|b0.01\|p2of3\|s0.995\|c12`: F 0.4714, FP/wk 0.759, recall 0.6819, VUS 0.3558 | ✔ |
| Trace | near-tie {b0.01, b0.02}, then min FP picks b0.01. `after_vus` is a singleton | ✔ |
| G0 | pass. F 0.471 > 0.174; FP 0.759 ≤ 3.578; recall 0.682 ≥ 0.631; VUS 0.356 ≥ 0.321; precision 0.438 > 0.157 | ✔ |
| R12 | `[]`. ΔF = 0.2973 ≤ 0.30, so the §3.1 waiver is not used | ✔ |
| CV under R-S3-1 | in 0.4832, out 0.4571, optimism **+0.0261** (≥ 0). Fold winners: `c2c_subif_q4` ×3, `c1if_k5` ×1 | ✔ |

- **Admissibility excludes the two highest-F configs.** `c1if_k3` (F 0.503) and `c1if_k5` (F 0.493) are excluded on the VUS analogue, at −0.057 and −0.038. That is the intended effect of R-S3-1. The B1 fix itself left `c1if_k3` at F = 0.5027, consistent with the bound in §1.3.
- **Run 3 → run 4 identity.** The run-3 files were overwritten, so I cannot check byte identity from the retained artifacts. I accept it on structural grounds: per-job seeds are fixed, so the result does not depend on the worker, and `dev_run_log` records the same champion for both runs.

**R2: combined RSS.**
- Run 3 at `--n-jobs 8`: 5,922.1 MiB summed over the process tree. That is over the cap, so the rerun was correct.
- Run 4 at `--n-jobs 4`: 4,047.4 MiB (3.95 GiB).
- **Ruling:** the brief says "RAM under 4 GB". I read that as 4 GiB of summed process-tree RSS. Summed RSS counts shared library pages once per process, so it overstates physical use, and run 4 passes on that basis.
- **Caveats:** the margin is 49 MiB. The raw samples were not kept; only the peak in `EXEC-S2.md` exists. For S4, see §R.6.

### R.5 Pre-sealed forecast for S4 (recorded before the read)

**Method.** I took the champion's per-series Δ vs C0 on DEV (n = 12), assumed sealed series have the same spread, and projected 95% half-widths for n ≈ 40 (`N_w`; n = 46 for G3). This is a crude projection: n = 12, and the sealed mix differs. It is recorded only so the S5 review can compare against it.

| Gate | DEV mean Δ | DEV SD | Projected lower or upper bound | Forecast |
|---|---:|---:|---:|---|
| G2 range-F1 | +0.297 | 0.346 | lower ≈ +0.19 | likely pass |
| G3 FP/wk | −2.82 | 1.53 | upper ≈ −2.4 | likely pass |
| **G4 range recall** | **+0.001** | **0.487** | **lower ≈ −0.15 (gate ≥ −0.05)** | **likely fail** |
| G5 VUS-PR | +0.015 | 0.116 | lower ≈ −0.021 (gate ≥ −0.02) | borderline |
| G6 precision | 0.438 vs DEV p97.5 0.157 | — | — | likely pass |

- **Why this does not reopen selection.** Under this projection, **no config in the 288-config grid** clears G2, the G3 point analogue, G4 and G5 together. Per-series recall is very coarse (a series has 1–3 windows), and C0's 3.6 pages a week buys it a high but erratic recall. The G4 failure is a power limit of the pre-registered gate at n ≈ 40, not a selection error. Re-selecting cannot fix it, and changing G4 would move a sealed goalpost. This is different from Q2, where the champion failed a gate analogue at its point estimate and an admissible alternative existed.
- **What it means for the outcome.** The rules stand: the headline claims improvement only if G1–G6 all pass, and no gate failure triggers a re-run.
- **The verdict label is too coarse.** `sealed_verdict.json` labels every non-all-pass outcome `headline_claim = "negative_result"`. The brief reserves "negative result" (R4) for a G2 or G3 failure. S6 must therefore report each gate's result. For the forecast case (G2 and G3 pass, G4 fails) the honest copy is: "fewer false pages and higher range-F1 than v1 on sealed series; recall non-inferiority was not established, so no improvement headline." This needs no code change: the per-gate results are in the verdict file.
- **Main truth-in-copy finding for S6: the paging layer carries the gain.** `c0_with_champion_paging` reaches F = 0.5585 on DEV, above the champion's 0.4714, with FP/wk 0.733 and recall 0.824. So on DEV, C0's own scores under the new paging beat the champion detector. C0+P was a pre-registered diagnostic, not a candidate, so it cannot be selected now. The story must say plainly that the gain comes from causal budgeted paging (P1–P4), not from the detector change. The sealed C0+P arm, which `nab_v2_sealed.py` already computes, is the evidence for that claim.

### R.6 Conditions for Commit #2 and S4

**Commit #2 (owner):**
- Commit the S2 tree exactly as it stands. Any edit to a `SCORING_CORE` file changes `scoring_core_sha256`, the guard then refuses the read, and the manifest would have to be regenerated through a disclosed DEV run.
- After the commit, check two things:
  - `git status --porcelain projects/03-anomaly-detection` is empty.
  - `scoring_core_sha256` recomputed at HEAD equals `60eeb850…89565c`.
- Leave out `Co-Authored-By` model trailers (owner rule).

**S4 (Kimi, after Commit #2):**
1. **Clean tree.** Run from a clean tree at the Commit #2 HEAD. `nab_v2_sealed.py` is outside `SCORING_CORE`, so the guard does not detect edits to gate code; the clean-tree check is the control.
2. **Settings.** `--n-jobs 4`, the same thread env, `nice -n 10`, and `uptime` before and after.
3. **RSS.** Keep the tree-RSS sampler on and save the peak and the sample count in `EXEC-S4.md`. An overshoot is disclosed. It is never a reason to stop or re-run, because a started read counts.
4. **One read.** Never pass `--disclosed-reread`.
5. **After the read.** Copy the §R.5 forecast table into `EXEC-S4.md` next to the actual results, for S5.

**Nits deferred to S6** (none affects the freeze):
- the stale "strictly increasing" comment;
- the `g0.pass` check by truthiness;
- `nab_sweep.py` missing from the DVC deps;
- `grouped_cv` scores a fold with no admissible config as F = 0/0 (it did not occur).

**Disclosures that carry into S6**, in addition to the §Suggestions list above:
- R-S3-1: its date and reason, and that the reviewer knew the likely winner (§3.3);
- 4 DEV runs started, 3 completed;
- run 3 was over the RSS cap at `--n-jobs 8` and was rerun at `--n-jobs 4`;
- the B2 fix, which favours C0;
- the §R.5 forecast and the finding that paging carries the gain.

**Sealed status at the end of this re-check:** 0 reads. `sealed_read_log.json` is absent.
