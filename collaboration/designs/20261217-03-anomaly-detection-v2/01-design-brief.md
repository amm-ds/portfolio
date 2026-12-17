# Design brief: 03-anomaly-detection v2 (NAB-native streaming protocol, sealed 46-series read)

Date: 2026-12-17
Designer: Claude Code (Opus 5.5)
Owner: session owner
Status: **approved (2026-12-17)** — aligned with owner-approved master plan (`D1=B`, `D2`, `D6`) and Δ1–Δ10.
Parent plan: `collaboration/designs/20261217-experiment-improvements/01-opus-audit-and-plan.md` §3.1 (approved with D1 = 12 DEV / 46 SEALED, D2 = Phase D included after G1–G6, D6 = local seal commits, no push until closed).
Executable spec: `03-implementation-handoff.md` (same directory).
Rules cited: R1–R12 from the parent plan, §2.

---

## 1. Problem

The NAB headline for `03-anomaly-detection` is the weakest in the portfolio, for three reasons.

**The evidence is thin.**
- The headline uses 12 of NAB's 58 series and scores 17 of 116 labelled windows, on 9 series.
- The headline detector was picked on the same test spans it is scored on. The rank ensemble was "chosen from the NAB test-span sweep", per `projects/03-anomaly-detection/DESIGN.md`.
- 19 of its 35 budgeted pages land outside any labelled window.

**The detectors cannot see what NAB labels.**
- Every detector scores one row of rolling statistics at a time.
- Those statistics are computed over 10 and 60 *samples*, not over spans of time.
- So the detectors see neither seasonality nor shapes, and they cannot tell a level shift from a spike.

**The evaluation is not a stream.**
While re-reading the code for this brief, I found three causality defects the audit did not list:

1. **Ensemble ranks depend on later rows.** The v1 ensemble ranks each member's scores across the whole test vector at once: `nab_sweep.fit_detector` → `_ranks(member(x))` with `x = x[n_train:]`. Each row's fused score therefore depends on rows that come after it. Because the threshold is the 98th percentile of the *training* ranks, exactly 2% of test rows alert. The budget is enforced on the test span's own distribution.
2. **Pages fire at a time only hindsight can know.** `nab_sweep.episode_firing_times` fires each episode at its maximum-score minute, the `argmax` over the run. That needs the whole run to be seen first.
3. **Flat series page on every tick.** The threshold test is `scores >= threshold`. A constant score stream reaches its own quantile on every tick, so a flat series pages once per cooldown, indefinitely.

These do not leak labels, but they are not streaming. The v2 port of the incumbent (C0) fixes all three, so C0 under v2 will **not** reproduce v1's numbers. That must be disclosed (§9).

The operational goal:
- re-measure the incumbent and a family of seasonality- and shape-aware detectors under NAB's own causal streaming rules;
- select only on the 12 series already consumed;
- score once, through a guard, on the 46 series never touched;
- pass pre-registered gates, or publish the miss as a negative result.

## 2. Context and evidence

| Claim or constraint | Evidence (checked 2026-12-17) | Why it matters |
|---|---|---|
| NAB has 58 series and 116 windows. DEV (the 12 v1 series) holds 31. SEALED (the other 46) holds 85 windows, on 40 series; 6 series have none | `src/anomaly_detection/vendor/nab_combined_windows.json`, sha256 `1e1fbc46…ab6b1`, identical to `data/nab/combined_windows.json`; counted by key | Sets the sealed n. The 6 series without windows (5 × `artificialNoAnomaly` + `realAWSCloudwatch/ec2_cpu_utilization_c6585a`) carry G3, the false-page gate |
| SEALED by family: AWS 13, Tweets 10, artificialWithAnomaly 6, AdExchange 6, artificialNoAnomaly 5, KnownCause 3, Traffic 3 | same file | Covers families v1 never scored |
| NAB's probation is `min(floor(0.15·n), 0.15·5000)` rows, i.e. capped at 750 | `vendor/nab_scorer.py::Sweeper._get_probationary_length` (port of upstream at `ea702d75`) | v2 uses this rule exactly (§4.2), not "the first 15%" |
| Under that rule, **all 31 DEV windows stay evaluable** (0 dropped, 0 straddling); DEV probation runs 169–750 rows | Read-only computation over the 12 local DEV CSVs + labels (DEV is consumed, so this is allowed) | DEV gives 31 windows on 12 series, against v1's 6 validation windows on 5 series (`nab_tune.py`) |
| DEV cadences: 5 min (9 series), 10 min (TravelTime_387), 30 min (nyc_taxi), 1 h (ambient_temperature). The traffic series are irregular: TravelTime_387 has 909 off-cadence gaps out of 2,499 intervals | same computation | Windows, cooldowns and lags must be defined in **time**, not samples. v1's cooldown is in median-step units (`nab_sweep.cooldown_budget`) |
| v1 under its own protocol (12 series, budgeted): ensemble+rolling 35 pages, 13/17 incidents, range-F1 0.533, VUS-PR 0.575 (9 scored). IF+rolling: 66 pages, 0.388. Seasonal-naive: 66 pages, 0.312 | `reports/nab_vus_pr.json → summary` | Development-history numbers. Not comparable with v2 (different protocol and span) |
| Ensemble scores and page times are batch-relative or hindsight (§1) | `src/anomaly_detection/nab_sweep.py` (`fit_detector`, `episode_firing_times`) | The C0 port must fix both, or the R10 test fails |
| The root `.gitignore` ignores `data/`: `git check-ignore` → `.gitignore:15:data/` for `projects/03-anomaly-detection/data/nab_v2_split.json` | `git check-ignore -v` | **A manifest under `data/` cannot be committed.** The seal manifest moves to `projects/03-anomaly-detection/manifests/` (§10, Δ2) |
| `AnomalyConfig` forbids extra keys (`PortfolioBaseModel.model_config = extra="forbid"`) | `libs/portfolio-core/src/portfolio_core/schemas.py:14` | Adding `nab_v2:` to `params.yaml` needs a typed `NabV2Config` field |
| `scripts/check_headline_numbers.py::_m03` / `_m03_nab_official` read `reports/nab_metrics.json` and `reports/nab_official_score.json` | `scripts/check_headline_numbers.py:112-129` | Archiving v1 (R8) must re-point this gate at S6 |
| Workspace environment: Python 3.12.9 arm64, numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, polars 2.0.0. `stumpy`, `numba` and `llvmlite` are not installed. 16 CPUs | `.venv` import check; `uv.lock` | §8 |

## 3. Goals and non-goals

**Goals**
1. **Protocol v2.** All 58 NAB series, NAB-native probation, and causal streaming. Every score at time *t* depends only on readings at or before *t*, and a test proves it (R10).
2. **Clean selection.** Every choice is made on DEV only, with grouped CV to measure how much the selection overfits, and a disclosed count of configurations tried.
3. **One guarded sealed read** of the frozen champion and the pre-declared comparators on the 46 SEALED series. Gates G1–G6 are computed in code.
4. **Better detectors and paging.** Seasonal residuals, subsequence detectors and level-shift detectors (C1–C4), plus paging rules P1–P4 aimed at the documented false-page mechanisms.
5. **An official NAB score under v2,** headline-eligible with a threshold frozen from DEV, plus a disclosed scoreboard-style variant.
6. **Optional Phase D:** an external check of the frozen champion on the 327 non-NAB files of TSB-AD-U-Eva.

**Non-goals**
- Deep or foundation models, GPU or Metal use, and paid providers.
- Changes to the synthetic or NSL-KDD tracks.
- Re-tuning v1, or touching any v1 module before S6.
- A NAB scoreboard submission. Copy must keep saying "not a scoreboard entry".
- Making the share of pages outside windows a gate. It is reported, with an aspirational target of ≤ 33%.

## 4. Architecture

### 4.1 Data flow

```text
S1  nab-v2-seal ──► data/nab_v2/<fam>__<name>.csv (58, gitignored, NAB @ ea702d75)
                └─► manifests/nab_v2_split.json + .sha256   ── owner local commit #1
S2  nab-v2-dev  ──► (refuses unless split committed + hash ok)
                    DEV loader (12 keys only) → nab_stream (causal refits)
                    → ts_detectors (C0..C4, B-IF, B-SN, RANDOM) → paging (P1..P4 / v1-port)
                    → nab_v2_metrics → nab_v2_select (291 configs, 4-fold grouped CV, G0)
                └─► reports/nab_v2/dev_{baselines,selection,cv}.json, dev_run_log.json (append-only)
                └─► reports/nab_v2/champion_manifest.json + .sha256
S3  Opus dev review (GO/NO-GO)                               ── owner local commit #2
S4  nab-v2-sealed ─► guard (split sha, champion sha, both committed, read log)
                    → append "started" → sealed labels (token-gated) → score 46
                └─► sealed_scores.json, sealed_verdict.json (G1–G6), nab_official_v2.json,
                    sealed_read_log.json ("completed")         ── owner local commit #3
S4b nab-v2-tsbad (Phase D, optional, guarded, single read) ─► tsbad_external.json
S5  Opus results review → S6 story/docs/archive v1 → S7 closure → S8 owner push
```

### 4.2 Streaming protocol v2 (applies to every detector, DEV and SEALED alike)

- **Probation.** Rows `[0, p)` with `p = min(floor(0.15·n), 750)`, the NAB rule. Nothing pages during probation, and no probation row is scored for metrics.
- **Windows.** Each label window `[s, e]` is handled by one rule:
  - dropped if `e < ts[p]`;
  - clipped to `[ts[p], e]` if it straddles `ts[p]`;
  - kept otherwise.

  This matches the vendored NAB scorer, which keeps a straddling window's post-probation rows. The counts are frozen in the seal manifest. On DEV: 31 kept, 0 clipped, 0 dropped.
- **Refits.** Refit points are `r_0 = p`, then `r_k = p + k·ceil(0.10·n)` while `r_k < n`. That is about 9 per series. Segment *k* scores rows `[r_k, r_{k+1})` with a model fit on rows `[max(0, r_k − 20,000), r_k)`.
  - OneClassSVM fits on a seeded uniform subsample of at most **5,000** of those rows.
  - Seeds are fixed at 42, so identical past data gives an identical model.
- **Features and scorers are row-wise.** Features at row *t* use readings `≤ t` only, computed once per series with trailing windows. A fitted scorer maps each row independently: no batch ranking and no cross-row normalisation. This makes the R10 bit-identity test meaningful.
- **Period.** One period `P` per series, detected once on the probation span from the candidates {24 h, 168 h} converted to readings by median step.
  - It needs at least 2 full periods in probation and a sample ACF ≥ 0.2 at that lag. The higher ACF wins.
  - Otherwise `P` = 24 h in readings, recorded as `period_detected=false`.
  - Subsequence length `m ∈ {P/4, P/2}`, rounded and clamped to [8, 256] readings.
- **Ties.** `above_t = s_t > τ_t` (strict) for every detector, comparators included. This is a protocol fix that applies to all arms equally.
- **NaN scores.** A NaN never pages. For VUS-PR it is replaced by the series' minimum finite scored value.

### 4.3 Candidate detectors (selection candidates, DEV only)

All share the `StreamScorer` interface in the handoff (§2 there).

| ID | Scorer | Exact definition | Fixes (v1 root cause) |
|---|---|---|---|
| **C1-z** (k ∈ {3, 5}) | Seasonal-profile robust z | `r_t = x_t − median{x(t − jP_time) : j = 1..k, available}`. Each lag is looked up by timestamp, taking the latest reading within ±0.5 median step. With no lag available, fall back to the past-only 24 h rolling median.<br>`scale_t = max(1.4826·MAD(r over [t−7 d, t)), floor)`, where `floor = 0.001·(p99 − p1 of probation values) + 1e-12`.<br>Score `|z_t| = |r_t| / scale_t` | RC1 (no seasonality), RC6 (sample-count windows) |
| **C1-IF** (k ∈ {3, 5}) | IsolationForest on C1 features | Seven time-windowed features: `z_t`, the trailing mean of `z` over 1 h / 6 h / 24 h, and the trailing std (ddof 0) of `z` over 1 h / 6 h / 24 h. IF with 200 trees, seed 42, `n_jobs=1` | RC1, RC6 |
| **C2a** (m = P/4) | Sub-PCA | Windows of length *m* ending at *t*, standardised by the fit span's scalar mean and std. PCA (`svd_solver="full"`) keeps the fewest components reaching ≥ 90% explained variance, at most 10, on ≤ 5,000 seeded fit windows. Score = mean squared reconstruction error | RC2 (point-wise only) |
| **C2b** (m ∈ {P/4, P/2}) | Causal left matrix-profile discord | `score_t = min_j d(T_t, T_j)` over `j ∈ [max(m−1, t − 10,000), t − ceil(m/4)]`. `d` is z-normalised Euclidean distance, with stumpy's constant rule: 0 when both windows are constant, √m when exactly one is (σ < 1e-7). Exact NumPy, no FFT (§8) | RC2 |
| **C2c** (m = P/4) | Subsequence IsolationForest | Same windows as C2a. Features: PAA with 16 segments (or *m* if *m* < 16), plus window mean and std. IF with 200 trees, seed 42 | RC2 |
| **C3** (κ ∈ {0.5, 1.0}) | Two-sided CUSUM on the C1 residual | `z_c = clip(z_t(k=5), −10, 10)`<br>`S⁺_t = max(0, S⁺_{t−1} + z_c − κ)`, `S⁻_t = max(0, S⁻_{t−1} − z_c − κ)`<br>Score `max(S⁺, S⁻)`. Self-limits because the C1 profile re-centres after *k* periods. Page-Hinkley is the same one-sided family and is not gridded separately (Δ5) | RC3 (drift and level shift: ambient, machine_temperature) |
| **C4-E1** | Rank ensemble v2 | Mean of **ECDF** member scores: `u = (#{R < s} + 0.5·#{R = s}) / |R|` against each member's own fit-window score set `R`, so it is row-wise and causal. Members: C1-IF(k=5), C2b(P/4), C3(κ=0.5) | Keeps the one mechanism that worked; fixes the batch-relative ranks |
| **C4-E2** | Rank ensemble v2 | E1 + C2a(P/4) + `if_v1roll` (v1 IsolationForest on rolling features) | Checks whether the v1 family still earns a place |

That makes 12 scorers: C1-z ×2, C1-IF ×2, C2a ×1, C2b ×2, C2c ×1, C3 ×2, C4 ×2.

### 4.4 Pre-declared comparators (fixed, never selected)

| ID | Definition | Paging |
|---|---|---|
| **C0** | Port of the v1 incumbent: IF (300 trees) + LOF (k = 20, `novelty=False`, `_lof_test_scores`) + OCSVM (ν = 0.02, RBF, ≤ 5,000 fit rows) on `nab.build_series_features(windows=[10, 60], "rolling")`, fused by **mean ECDF**, refit under §4.2 | **v1-port:** static `τ = quantile_0.98` of in-sample fused fit scores per segment; episodes = runs of `s > τ`; page at the **first** reading; 24 h cooldown by timestamp |
| **B-IF** | IsolationForest (300 trees) on v1 rolling features | v1-port |
| **B-SN** | Seasonal-naive: `x_t − x(t − 24 h)` by timestamp lookup, scored as `|r − med|/MAD` with fit-window median and MAD | v1-port |
| **RANDOM** | i.i.d. U(0, 1) scores, seeds 42–57 (16) | the champion's paging (for G6) |
| **C0+P** (diagnostic) | C0 scores | the champion's paging. Separates the detector's gain from the paging gain. Reported, not gated |

### 4.5 Paging rules (`paging.py`)

These run causally, in a single forward pass per series.

| ID | Rule | Grid | Fixes |
|---|---|---|---|
| **P1** | Past-only rolling trimmed quantile. At update instants spaced `max(1 h, step)` apart:<br>`τ = Q_{1−b}(S \ top ⌈0.005·|S|⌉)`<br>where `S` = all scores, probation in-sample scores included, with timestamps in `[u − 14 d, u)`. With fewer than `max(24, 1 day of readings)` past scores, use all past scores. `τ` is piecewise constant between updates | b ∈ {0.01, 0.02}; W = 14 d and trim = 0.5% fixed | RC4: a static, contaminated training quantile (ambient's 508-alert flood) |
| **P2** | Persistence: a reading is a *candidate* only if at least k of the last n readings, itself included, are above τ | (k, n) ∈ {(1, 1) = off, (2, 3)} | RC5: single-tick spikes on quiet AWS series |
| **P3** | Severity floor. An episode (a maximal run of consecutive candidate readings) pages only once its running peak score is `> σ`, where `σ` = untrimmed past-only `Q_0.995` of the same reference set `S` | {off, 0.995} | RC5: low-amplitude pages |
| **P4** | Cooldown by **timestamp**: a page is suppressed if it falls within C hours of the last *emitted* page. At most one page per episode, emitted at the **first** reading where P2 and P3 are both satisfied | C ∈ {12, 24, 48} h | RC5/RC7: fixed 24 h cooldown in median-step units, and hindsight firing |

That makes 2 × 2 × 2 × 3 = **24 paging configs**.

### 4.6 Bounded DEV grid and selection (≤ 300)

- **Candidates:** 12 scorers × 24 paging = **288**. With 3 comparators (C0, B-IF, B-SN) at v1-port paging, **291 configurations are evaluated in total**, and that count is disclosed.
  - The RANDOM band is a no-skill reference, not a configuration.
  - The grid is fixed in code (`nab_v2_select.GRID`) and recorded in `dev_selection.json`.
- **Objective:** `F(c)` = mean budgeted range-F1 over the 12 DEV series. All 12 have windows.
- **Rule:**
  - Let `Fmax = max F`. The near-tie set is every config with `F(c) ≥ Fmax − 0.01`.
  - Within that set, pick the config with the **fewest mean false pages per series-week**.
  - Remaining ties go to the higher mean VUS-PR, then the lower grid index.
- **Grouped CV:** 4 folds of 3 series each. Folds are assigned by sorting the DEV keys on `sha256(key)` and taking index mod 4.
  - For each fold, the rule above selects on the 9 training series and the result is scored on the 3 held-out series.
  - Reported: the in-sample best, the held-out score, `optimism = mean(in − out)`, and how often each family is selected.
  - Reported, not gated.
- **G0 (pre-sealed go/no-go on DEV, new):** the champion's DEV `F` is greater than C0's DEV `F` under v2, **and** its DEV false pages per series-week are ≤ C0's.
  - If G0 fails, there is **no sealed read**. The sealed set stays unread, and S3 decides between a redesign (DEV is consumed, so iterating on it is legitimate) and closing with a DEV-only negative note.
- **R12 surprise triggers** (any one stops before S4 and opens `OPEN_QUESTIONS.md`):
  - the champion's DEV `F` ≥ 0.90;
  - the champion's DEV mean VUS-PR ≥ 0.85;
  - DEV ΔF against C0 > 0.30 (twice the +0.15 planning target, which is not a gate);
  - the CV held-out mean `F` exceeds the in-sample selected mean by more than 0.05;
  - any R10 test skipped or xfailed.

## 5. Sealed read, gates and reporting

The sealed read scores the champion, C0, B-IF, B-SN, RANDOM (16 seeds) and the C0+P diagnostic on all 46 SEALED series, once, through `nab-v2-sealed` (R3).

**Per-series metrics** (paged stream, lead 0, reusing `nab.match_events` and `nab.range_f1`):
- budgeted range precision, recall and F1;
- false pages = pages outside every kept window;
- `false_pages_per_series_week = false_pages / (scored span in days / 7)`;
- VUS-PR on the scored span (`range_pr.vus_pr`, max_buffer 100, step 2, 250 thresholds; only for series with a kept window).

**Aggregation:**
- F1, precision, recall and VUS-PR are means over series with at least one kept window (`N_w`, frozen in the seal manifest; at most 40).
- False pages per series-week is the mean over all 46.

**Intervals (R9):**
- Series-level paired percentile bootstrap: 2,000 resamples, seed 42, 95%. This reuses `nab_vus.paired_series_bootstrap`.
- Sensitivity, reported but not gated:
  - a family-stratified series bootstrap;
  - Wilcoxon signed-rank on per-series Δ (`scipy.stats.wilcoxon`, two-sided, `zero_method="wilcox"`);
  - a window-level bootstrap of Δ detection for recall.

### Pre-registered gates on SEALED

Champion vs C0, identical v2 protocol. The text is verbatim from the parent plan; the operational form computed in code is in brackets.

- **G1 integrity:** the sealed manifest was committed before the first DEV run, the champion manifest before the sealed read, and the read log shows exactly one read.
  [`git log` commit time of `manifests/nab_v2_split.json` < first `started_utc` in `dev_run_log.json`; commit time of `champion_manifest.json` < the read's `started_utc`; count of `started` events in `sealed_read_log.json` == 1.]
- **G2 primary:** Δ budgeted range-F1 > 0, with the 95% CI lower bound > 0.
  [n = N_w; `delta > 0 and ci95[0] > 0`.]
- **G3 false pages:** Δ false pages per series-week ≤ 0, with the CI upper bound ≤ 0.
  [n = 46; `delta <= 0 and ci95[1] <= 0`.]
- **G4 coverage:** non-inferior range recall, with a Δ lower bound ≥ −0.05.
  [n = N_w; `ci95[0] >= -0.05`.]
- **G5 ranking:** VUS-PR non-inferior, with a Δ lower bound ≥ −0.02.
  [n = N_w; `ci95[0] >= -0.02`.]
- **G6 skill floor:** budgeted range precision above the 97.5th percentile of the random band.
  [Champion macro precision over N_w > `np.percentile(16 RANDOM macro precisions, 97.5)`.]

**Outcome rules:**
- The headline claims improvement **only if G1–G6 all pass**.
- If G2 or G3 fails, the story reports the v2 results for C0 and the champion as a negative result (R4).
- A failed gate never triggers a re-run (R7).
- The share of pages outside windows is reported, not gated.

**Official NAB score v2** (`nab_official_v2.json`, vendored scorer, all three profiles, null → 0 and perfect → 100 sanity gates):
- **(a) Headline-eligible:** the 46 SEALED series with frozen DEV paging. The detector score is 1.0 at each page timestamp and 0.0 elsewhere. The threshold is fixed at 1.0. NAB-native probation (`probation_percent = 0.15`). Unclipped label windows.
- **(b) Disclosed, test-tuned:** all 58 series. The score is the causal ECDF of `s_t` against the series' past 14 d of scores, and 0.0 in probation. The threshold is set by `optimize_threshold` per profile. This is the setting closest to the published scoreboard (HTM 70.1 / 63.1 / 74.3, to be re-verified under R11 at S6), but it is still "not a scoreboard entry".
- Both variants are computed for the champion, C0, B-IF and B-SN.

## 6. Phase D (optional, D2): TSB-AD-U-Eva, non-NAB external check

Checked online 2026-12-17:

| Item | Value |
|---|---|
| Upstream commit | `TheDatumOrg/TSB-AD` main @ `303dffbfc11612995b17b06633f8c9d0ea0e38e5` (2026-10-20) |
| Eval file list | `Datasets/File_List/TSB-AD-U-Eva.csv`: 350 files, 23 `_NAB_`, **327 non-NAB** |
| Data | `https://www.thedatum.org/datasets/TSB-AD-U.zip` (72,900,868 bytes, Last-Modified 2026-05-10) |
| Upstream benchmark script | `benchmark_exp/Run_Detector_U.py`: `slidingWindow = find_length_rank(data[:,0], rank=1)`; train prefix = filename token `tr_<n>`; metrics via `get_metrics(output, label, slidingWindow=slidingWindow)` |
| Metric module | `TSB_AD/evaluation/basic_metrics.py` imports only sklearn, numpy, math and copy, so it can be vendored without torch. `TSB_AD/utils/slidingWindows.py` needs `statsmodels.acf` and `scipy.signal.argrelextrema`, both already in `uv.lock`. License: Apache-2.0 |

**Spec:**
- Run the frozen champion, with **no re-selection**, plus C0 on the 327 files.
- Fit span = the `tr_` prefix, then the §4.2 refits.
- There are no timestamps. One detected period `P* = find_length_rank(train prefix)` maps to 24 h, and every hour-defined constant scales by `P*/24` readings per hour (minimum 1). This mapping is pre-declared.
- Paging is unused, because VUS-PR is threshold-free.
- Output covers the whole series: in-sample scores for the train prefix, streamed scores after it, mirroring upstream. VUS-PR uses the **vendored** TSB-AD metric.
- A file that raises is scored as a constant-score detector, never dropped.
- Report:
  - mean VUS-PR for the champion and C0, with a paired bootstrap of Δ (2,000 resamples, seed 42);
  - per-dataset means;
  - quoted leaderboard rows with their URL and fetch date (R11).

  The copy caveat: the leaderboard averages the full 350-file Eva set with tuned methods, so this is indicative only.
- **No gate. One read,** with its own guard and log. Runs only after `sealed_verdict.json` exists, whatever it says.

## 7. Root-cause mapping, v1 → v2

| # | v1 root cause (evidence) | v2 remedy | Verified by |
|---|---|---|---|
| RC0 | 12/58 series, 17 test windows; ensemble chosen on test spans (DESIGN.md, `nab_sweep.py`) | 58-series corpus; DEV = 12 consumed (31 windows); SEALED = 46 untouched (85 windows); single guarded read | G1, guard tests, seal manifest |
| RC0b | 70/30 split leaves 3 series with no test window, so every page there is false by construction | NAB probation (≤ 750 rows); all 12 DEV series keep all windows. Series with no windows exist only in SEALED, by NAB design, and are scored for false pages | seal manifest counts; G3 |
| RC1 | No seasonality: features are value plus rolling mean/std over 10/60 samples (`nab.build_series_features`) | C1 seasonal-profile residual, C3 on top of it | DEV per-series rows (nyc_taxi, traffic) |
| RC2 | Point-wise detectors only (IF, LOF, OCSVM per row) | C2a/b/c subsequence detectors | DEV selection table |
| RC3 | Level shift and drift flood alerts (ambient: 508 raw alerts) | C3 CUSUM; P1 adaptive threshold | DEV per-series pages |
| RC4 | Threshold = static 2% quantile of training scores, which include labelled windows | P1 rolling trimmed past-only quantile | `test_paging.py` |
| RC5 | One tick pages; no severity floor; quiet series ≈ 1 false page per day | P2 persistence, P3 severity | G3 |
| RC6 | Context is set in samples: 60 samples = 5 h at 5 min but 60 h at 1 h | Time-defined windows (1 h, 6 h, 24 h, 7 d, 14 d) | `test_ts_detectors.py` with irregular timestamps |
| RC7 | Cooldown in median-step units (wrong on irregular traffic series); fixed 24 h | P4 cooldown by timestamp, chosen from {12, 24, 48} h on DEV | `test_paging.py` |
| RC8 (new) | Ensemble ranks are batch-relative over the test span, so the 2% budget is enforced on the test distribution | ECDF against the member's fit-window scores (row-wise) | R10 bit-identity test |
| RC9 (new) | Episode fires at its argmax minute (hindsight) | Page at the first qualifying reading | R10 test on pages |
| RC10 (new) | `>=` threshold ties make flat series page forever | Strict `>` for all arms | `test_paging.py` constant-series test |
| RC11 | Thin sample: CI lower bound +0.002, precision CI [0.230, 0.811] | n ≈ 40 sealed series; series-level paired bootstrap | `sealed_verdict.json` |
| RC12 | Official NAB score on 9 partial series, with the 70% train span standing in for probation | NAB-native probation; (a) frozen on SEALED, (b) optimised on 58 | `nab_official_v2.json` sanity gates |
| RC13 | Labels for every series sit in one vendored file | DEV loader returns DEV keys only; sealed loader needs a guard token; a static test forbids other label access | `test_nab_v2_sealed_guard.py` |

## 8. Wheel and dependency findings, with the fallback

Checked read-only on PyPI on 2026-12-17. Nothing was installed or locked.

| Package | Latest | Python 3.12 macOS arm64 | Constraint |
|---|---|---|---|
| `stumpy` | 1.14.1 (2026-02-08), BSD-3 | pure Python (`py3-none-any`) | requires `numba>=0.61.2`, `scipy>=1.10`, `numpy>=1.24` |
| `numba` | 0.68.1 (2026-10-27), BSD | `cp312-macosx_12_0_arm64` wheel ✔ | **`numpy<2.6`**, `llvmlite>=0.50,<0.51` |
| `llvmlite` | 0.50.0 (2026-09-29) | `cp312-macosx_12_0_arm64` wheel ✔ | — |
| scipy / scikit-learn / statsmodels | 1.18.1 / 1.9.1 / 0.15.0 | already installed and locked | scipy and statsmodels are not yet declared by project 03 |

**Decision (Δ3): do not add `stumpy` or `numba`.**
- The wheels exist, so it would install cleanly today. But the workspace shares one `uv.lock`, and numba's `numpy<2.6` cap would freeze numpy for all 14 projects. numba's JIT threads would also need their own cap (`NUMBA_NUM_THREADS`) to protect P14.
- An exact pure-NumPy left matrix profile is cheap at NAB scale:
  - O(n·H·m) with H = 10,000, computed as block GEMM of `sliding_window_view` windows;
  - per-window mean and std computed directly, not with cumsum, to avoid catastrophic cancellation on large-offset series;
  - stumpy's constant-subsequence rule.
- The largest series (22,695 rows, m ≤ 256) costs well under a minute per *m* on one core.
- **FFT/MASS is forbidden in the production path.** A whole-array FFT makes past outputs depend on future samples in the last bits, which breaks the R10 bit-identity test.
- The correctness oracle is a brute-force O(n²m) left profile on n = 300 in tests.
- If the owner later wants `stumpy` as a cross-check, it goes in a separate approved change.

**Declared dependencies to add:**
- `scipy>=1.10` (Wilcoxon, `argrelextrema`);
- `statsmodels>=0.14` (Phase D only: vendored `find_length_rank`).

Both are already resolved in `uv.lock`, so `uv lock` only adds edges. `threadpoolctl` and `joblib` arrive with scikit-learn and are used, not declared.

## 9. Constraints

- **Repository:** follow `AGENTS.md` gates, `docs/engineering/repo-conventions.md` (truth in copy, generated artifacts) and `docs/engineering/code-quality-guidelines.md`. Agents run no git mutations; the owner makes local commits #1–#3 and pushes only at S8 (D6).
- **CPU guard for Project 14,** which is running GPU training on this host:
  - `n_jobs ≤ 8`, validated by `NabV2Config` (`le=8`);
  - joblib `loky` with `inner_max_num_threads=1`; sklearn `n_jobs=1` inside workers;
  - `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `POLARS_MAX_THREADS` set to 1 or 2 on the command line;
  - commands run under `nice -n 10`;
  - OneClassSVM fit ≤ **5,000** rows (`le=5000`); RAM under 4 GB; no torch, Metal or GPU imports anywhere.
- **Expected wall-clock:** DEV ≤ 1 h; sealed ≤ 30 min; Phase D ≤ 2 h. If any step exceeds 2× its estimate, stop and write `OPEN_QUESTIONS.md`.
- **Disclosure:** C0 under v2 is a causal port. Its numbers differ from v1 by design (RC8–RC10). v1 numbers stay in "Development history" (R8).

## 10. Deviations from the parent plan (owner please confirm)

| Δ | Parent plan | This brief | Reason |
|---|---|---|---|
| Δ1 | "First 15% probation; windows overlapping it dropped" | `min(floor(0.15n), 750)`; straddling windows clipped; windows ending inside probation dropped | Exactly NAB's rule and the vendored scorer's behaviour; on DEV the difference is nil (31/31 kept) |
| Δ2 | `data/nab_v2_split.json` | `manifests/nab_v2_split.json` + `manifests/nab_v2_split.sha256` | `data/` is gitignored at the repo root, so the seal could not be committed |
| Δ3 | `pyproject.toml` gains `stumpy` | No stumpy or numba; exact NumPy left matrix profile | Workspace-wide numpy cap; JIT threading vs P14; exactness for R10 |
| Δ4 | P4 grid {6, 12, 24, 48} h | {12, 24, 48} h | Keeps the grid at ≤ 300 (288). A 6 h cooldown quadruples the page cap, against the G3 aim |
| Δ5 | "CUSUM or Page-Hinkley" | CUSUM, κ ∈ {0.5, 1.0} | Page-Hinkley is the same family; spending grid budget on both adds nothing |
| Δ6 | C0 = "frozen v1 ensemble + rolling at (2%, 24 h)" | A causal port: ECDF fusion, first-reading page, strict `>` | RC8–RC10. A literal port would fail R10 |
| Δ7 | — | G0 DEV go/no-go before the sealed read | Avoids spending the only sealed read on a champion that does not beat C0 on DEV |
| Δ8 | — | `dev_run_log.json` (append-only) | G1 needs a durable "first DEV run" timestamp; DEV artifacts are overwritten between iterations |
| Δ9 | Sealed DVC stage frozen "after its run" | `frozen: true` from creation; the read log is **not** a DVC output | `dvc repro` must never trigger a sealed read, and DVC deletes outputs before running a stage, which would erase the append-only log |
| Δ10 | — | `nab-v2-tsbad` + `manifests/tsbad_u_eva.json` for Phase D | A guarded single read for the external check |

## 11. Options considered

| Option | Strength | Cost or risk | Verdict |
|---|---|---|---|
| A. Re-tune v1 detectors on more series | Cheap | Does not fix RC1–RC10; still batch-relative | Rejected |
| B. v2 protocol + C0 only (no new detectors) | Clean evidence upgrade | Leaves RC1–RC3 open, so false pages persist | Kept as the floor: the C0 rows in every artifact |
| **C. v2 protocol + C1–C4 + P1–P4, bounded grid, one sealed read** | Addresses every listed mechanism with bounded selection | 2–4 h CPU; more code | **Recommended** |
| D. Add deep or foundation detectors (TSB-AD neural families) | Leaderboard parity | GPU contention with P14; TSB-AD finds statistical methods competitive; torch dependency | Rejected for this wave |

## 12. Acceptance criteria (design level)

- [ ] The seal manifest is committed (local commit #1) before any `nab-v2-dev` run. `dev_run_log.json` proves the order.
- [ ] Every scorer and paging rule passes the R10 bit-identity test at three cut points under two perturbation types.
- [ ] `nab-v2-dev` evaluates exactly 291 configs and writes the selection trace, CV and G0. The champion manifest is committed (local commit #2) only after the S3 GO.
- [ ] `nab-v2-sealed` runs once. `sealed_verdict.json` carries G1–G6 as `pass`/`fail` computed in code. A second run without `--disclosed-reread` fails.
- [ ] The story follows the gate outcome (improvement or negative result), with v1 kept in Development history and v1 artifacts archived per R8.

## 13. Rollback and failure behaviour

**Failure modes:**
- `stumpy` absence is moot (Δ3).
- The NAB commit's CSV hashes differ from the v1 pins: S1 stops.
- R10 fails: S2 stops.
- G0 fails: no sealed read.
- An R12 trigger: `OPEN_QUESTIONS.md`.
- Gates fail: negative-result story.
- The sealed run crashes mid-read: it **counts as the read**. A rerun needs `--disclosed-reread "<reason>"`, which the story discloses.

**Observability:** the append-only `dev_run_log.json` and `sealed_read_log.json`, per-series runtime and RSS in the artifacts, and the host thread settings recorded in every artifact.

**Rollback:** v2 is additive (new modules, CLI commands and `reports/nab_v2/`). Before S6, v1 artifacts and copy are untouched. After S6, the owner can revert the local commits. Nothing is pushed before S7.

## 14. Open questions for the owner

1. Confirm Δ1–Δ10, Δ2 and Δ3 in particular.
2. Confirm that local commits #1 (seal), #2 (champion) and #3 (sealed results) go on a local branch `exp-wave-03`.
