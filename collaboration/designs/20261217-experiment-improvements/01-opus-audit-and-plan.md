# Experiment improvement wave: audit, triage and sequential plan

Date: 2026-12-17
Designer / reviewer: Claude Code (Opus 5.5)
Executor: Kimi Code (owner runs execution)
Status: **approved by owner (2026-12-17)** — all Opus defaults accepted: D1 = B (12 DEV / 46 SEALED), D2 = include optional TSB-AD check after G1–G6, D3 = skip 02, D4 = keep ALNS v2 headline with PyVRP yardstick, D5 = Feb–Dec 2025 sealed window for 07, D6 = local seal commits (no push until closed & verified), D7 = declared wattage unless owner opts into sudo later. App articles aligned to Storytelling v2 first, then sequential execution `#1 (03)` → `#2 (06)` → `#3 (07)` → `#4 (05)` → `#6 (08, after P14)`.
Scope: the 14 shipped experiments `01`–`13` and `15`. Project `14-llm-finetuning` is out of scope; it is training on the host GPU right now.

Owner request: *"make another pass per experiment to check for improvements and result seeking, for example anomaly detection needs better results … make a general plan, then sequentially one by one develop, validate and review, and dont push until its closed and verified."*

This document is the audit plus the general plan. Each queued project then gets its own design directory, with a brief and a handoff, before any code changes. See §4.

---

## 1. Executive summary and triage matrix

### 1.1 Summary

Four experiments have a real, fixable gap between what they claim and what they could legitimately show. In each, the fix is mostly methodological, and each can run on CPU while Project 14 holds the GPU.

1. **`03-anomaly-detection`** is the weakest headline in the portfolio.
   - It uses 12 of NAB's 58 series and scores only 17 of NAB's 116 labelled windows.
   - The ensemble was picked on the test spans.
   - 19 of its 35 pages are false. 9 of those 19 land on three series that have no test incident, so with a daily cap they are guaranteed misses.
   - The features have no seasonality, and the detectors look at single points, not shapes.
   - The fix has two parts: score all 58 series with NAB's own streaming protocol, and select only on the 12 series already consumed. The 46 series that were never scored then become a sealed set: 85 windows, untouched.
2. **`06-routing-optimization`** runs its ALNS for **120 iterations**, about 1.15 s. That is two orders of magnitude below published ALNS budgets.
   - It has no route-removal operator, so the fleet-first penalty cannot shrink the fleet: +3.66 trucks against +3.73.
   - Its knobs were tuned on 6 of the 56 evaluation instances.
   - The plan adds a route-minimisation stage, a time-based budget, a PyVRP (hybrid genetic search) reference arm, and tuning on instances outside the evaluation set.
3. **`07-open-data-mobility`** missed its own pre-registered 20% gate: it scored 18.1%. The causes are visible in the code.
   - Its 11 features have **no zone identity, no holiday flags and no rolling same-hour profiles**.
   - It trains on January–September and tests on Q4, the holiday quarter.
   - 2025 TLC data now exists, so a fresh sealed window is possible.
4. **`05-ml-pipeline-churn`** serves a model built on **4 of the ~19 Telco columns**, from an XGBoost search whose record was lost. The fix is cheap and CPU-only: a recorded nested search, a CatBoost arm and the full feature set, run under the existing 20-split protocol.

Two more are worth doing with caveats:

- **`02`** could close part of its gap to the M5 winner (0.6211 against about 0.52). Its only scoring window has been read twice, so any new number would be a disclosed third read.
- **`08`** cannot run until Project 14 finishes. Its re-measurement gate failed because the host was loaded, and a quiet host is exactly what it needs.

The other eight stay as they are. Their results are honest, near what their data allows, and further progress would need paid providers, fresh real-world data that does not exist, or a new study rather than an upgrade.

### 1.2 Triage matrix

| # | Project | Current headline (committed) | Primary weakness / limitation | Verdict | Expected impact | Compute |
|---|---|---|---|---|---|---|
| 01 | rag-agent | Sealed F1 0.9302 [0.8876, 0.9655]; 28/28 refusals | Grading uses one model family: the cross-family κ is 0.47, below the 0.60 gate. 8 empty answers. Every question set is consumed | **Tier 3: close as-is** (parked: κ gate) | Low; needs a new sealed set, paid calls and a 35B local judge | Paid API + GPU (blocked) |
| 02 | demand-forecasting | WRMSSE 0.6211 vs 0.8929 floor (−30.4%) | About 0.10 behind the M5 winner. Ties the best single model. The one test window has been read twice. No N-HiTS, foundation-model or reconciliation arm | **Tier 2: targeted** (owner decision: third read) | Medium: about 0.56–0.59 is plausible, with a disclosed reuse of the window | CPU-heavy (hours, high RAM) |
| 03 | anomaly-detection | 35 pages vs 66 at recall 0.604; NAB 51.45 | Ensemble chosen on test spans. 19/35 pages false. 12/58 series, 17 test windows. Point-wise detectors without seasonality. CI lower bound +0.002 | **Tier 1: priority** | **High**: moves from 9 to about 40 scored series, gives a clean sealed read, and should cut false pages | CPU (2–5 h) |
| 04 | nlp-classification | Cascade +0.001 then −0.0011 on replication (tie) | The gate threshold was fit on 89% in-sample rows. Calibration not measured | **Tier 3: close as-is** | Low; the transformer is within the public-checkpoint CI | CPU/MPS + paid (parked) |
| 05 | ml-pipeline-churn | Cost $601 vs $1,035 (−$434 [−$508, −$353]) | 4 of ~19 features. XGBoost search record lost. No CatBoost. A month-to-month rule nearly ties (loses on 4 of 20 splits). Holdout consumed | **Tier 2: targeted** | Medium: could break the tie with the rule and restore HPO provenance | CPU (<30 min) |
| 06 | routing-optimization | 4.23% distance gap, +3.73 trucks | 120 ALNS iterations. No route-removal operator. Fleet-first penalty has no effect. Tuned on 6 evaluation instances. No HGS/PyVRP arm | **Tier 1: priority** | **High**: fleet delta and gap can both fall a lot, plus a placement against an HGS reference | CPU (1–3 h) |
| 07 | open-data-mobility | MAE 4.51 vs 5.50 (−18.1%; gate was 20%) | Gate missed. No zone ID, holiday or rolling-profile features. Q4 test with no holiday signal in training. Conformal offsets fit on test | **Tier 1: priority** | **High**: the gate is likely to pass on a fresh sealed 2025 window | CPU (1–2 h), ~2 GB download |
| 08 | inference-serving | Re-measurement gate STOP (+20.5% drift) | Single host, co-tenant load. Quality check saturated (every cell 1.00). No same-quant cross-runner pair | **Tier 2: targeted** (**blocked until P14 completes**) | Medium: replace a STOP with a reproduced number and a graded quality axis | **GPU/Metal + Ollama** |
| 09 | agentic-workflows | 17/19 pass^5; ties a plain agent | 19 tasks, not sealed. Tie with the baseline | **Tier 3: close as-is** | Low; any progress needs a new sealed task set and paid runs | Paid API |
| 10 | uplift-experimentation | +$2,812 vs random at 25% budget | One 2008 campaign. Learners cannot be ranked | **Tier 3: close as-is** | Low; no fresh randomized data exists | — |
| 11 | data-engineering | Parity check caught 1,658 dropped rows; Polars ×19.2 | 5 repeats, one machine | **Tier 3: close as-is** | Low; a cold-cache extension needs root | — |
| 12 | tabular-ml-lifecycle | MAE 23.8 vs 73.0 floor | Under-forecast bias, holidays as flags only. Test window consumed. 13 depends on this model | **Tier 3: close as-is** (parked: holiday features) | Low–medium; the only test window is consumed and a change cascades into 13 | CPU |
| 13 | model-serving | 1.7 ms native / 1.4 ms ONNX; 292 MB image | One laptop. Profile split not measured | **Tier 3: close as-is** | Low | CPU |
| 15 | dynamic-pricing-rl | PPO −1.86% vs tuned static (negative result) | The simulator's elasticity favours the top price. Sealed sets consumed. Baselines may be under-tuned at grid corners | **Tier 3: close as-is** | Low; pushing PPO to "win" risks result-seeking. Honest negative result | CPU |

### 1.3 Why the Tier 3 projects close as they are

- **01**: The only open gate is cross-family κ ≥ 0.60. Passing it needs the 35B local judge (GPU), paid `kimi-for-coding` calls and a newly sealed set. Every set that exists is consumed. Park it for a later wave after P14.
- **04**: The decision is already a documented tie. The 89% in-sample τ fit is disclosed. Fixing it needs a held-out confidence set disjoint from the full-data training rows; that means retraining (MPS) plus paid LLM review. The expected effect is within ±0.002 macro-F1, so it is not worth a wave.
- **09 and 10**: The limits are about the data or task set (19 unsealed tasks; one 2008 campaign), not modelling. No legitimate upgrade exists without new data or paid runs.
- **11 and 13**: These are engineering benchmarks with correctly scoped claims. Their next steps (cold cache, target host) are about the environment, not results.
- **12**: The roadmap item ("holiday features + MLP variant, gate validation MAE ≤ 31.9") cannot test its motivating goal, the late-December residual. That goal sits in the 8-week test window (5 Nov to 31 Dec 2012), which has been read. Validation (September–October) contains no late-December period. Any change to the served model also forces Project 13 to re-run reproduction, parity and load tests. Park it unless the owner wants a disclosed second read.
- **15**: The negative result is the finding. Changing the simulator until PPO wins would be result-seeking. A legitimate study ("reference-price memory") is a new pre-registered experiment on fresh sealed sets, not an upgrade. One honest point for a future study: the B1 and B2 baselines may be under-tuned at grid edges. Fixing that would make the baseline **stronger**, not PPO's result better.

---

## 2. Anti-leakage and scientific integrity rules for this wave

These rules apply to every Tier 1 and Tier 2 item. Each handoff must cite them by number.

**R1. Never re-select on a consumed split.**
- A split counts as consumed once any number from it has been read: a headline, a diagnostic, an ablation or a figure.
- A consumed split may be used for development, selection and debugging. It may never again carry an unqualified headline.
- Consumed splits for this wave:
  - 03: the 30% test spans of the 12 headline series.
  - 07: Q4 2024, plus 2025-01, which was used as the drift month.
  - 05: the 1,409-row holdout.
  - 02: the 2016-05-22 evaluation window.
  - 06: the 56 Solomon instances, which tuning already touched.
  - 12: the 8-week test window.

**R2. Fresh sealed splits are defined and hashed before any development run.** Each sealed split is a committed manifest:
- the exact series, instances or date ranges;
- the sha256 of the source files;
- the rule that produced the list;
- `sealed_at_utc`.

It is committed in its own commit before any candidate code runs, as Project 01 did with `golden_sealed_v2_58`.

**R3. Read the sealed split once, through a guard.**
- Sealed scoring goes through one CLI entry point. Before it reads any label, it checks:
  - the champion manifest (detector, features and every hyperparameter, with its sha256);
  - the sealed manifest hash;
  - an append-only `reports/<track>/sealed_read_log.json`.
- A second read fails loudly unless `--disclosed-reread "<reason>"` is passed. Any re-read is printed in the story's `## Protocol`.

**R4. Pre-register the acceptance gates.**
- Gates are written in the handoff before the development run:
  - the primary metric;
  - the comparator;
  - the interval method;
  - the non-inferiority margins.
- Gate outcomes are computed in code and written to the artifact as `pass`/`fail`.
- A gate failure is published as a negative result. It never triggers a sealed re-run.

**R5. Pre-declare the comparators.** Baselines scored on the sealed split are fixed in the champion manifest: the incumbent, a naive floor and a random band. Scoring a pre-declared comparator is not selection. Adding a comparator after the sealed read is a disclosed post-hoc diagnostic.

**R6. Legitimate ways to improve.** All of these are allowed on development or tuning data:
- more benchmark coverage (full NAB 58, the TSB-AD Eval subset, Gehring–Homberger);
- stronger feature sets (holidays, seasonal decomposition, zone identity, rolling profiles);
- new model families (subsequence detectors, CatBoost, hybrid genetic search);
- exact or state-of-the-art reference solvers (PyVRP);
- larger search budgets with recorded HPO;
- moving selection from test to train-only or development data.

**R7. Banned:**
- tuning on test spans;
- picking among several sealed reads;
- dropping series or windows after seeing results;
- changing a metric definition after the sealed read;
- quoting the better of two seeds;
- calling a consumed-split number "held-out".

**R8. Keep superseded runs visible.**
- Superseded artifacts are moved to `reports/archive/<protocol_id>/`, never deleted.
- Moves use `git mv` by the owner, or a copy plus a pointer file if git mutation is not authorised.
- The story's `## Exact numbers` keeps the superseded headline in a "Development history" table, per `docs/engineering/storytelling-guide.md` §5.
- `metrics.json` gets `previous_runs.<protocol_id>`, as Project 12 already does with `previous_runs.v1`.

**R9. Report intervals and counts with every claim.**
- Series-, instance- or block-level paired bootstrap: 2,000 resamples, seed 42.
- The resampling unit must match the dependence structure (series for 03, instances for 06, day blocks and zone clusters for 07, splits for 05).
- Report n, the number of seeds or runs, and the CI with every headline.

**R10. Leakage tests are code, not prose.** Every new feature or detector that touches time gets a unit test. Perturbing data after time *t* must leave all features and scores at or before *t* bit-identical. This is the "future-perturbation" test.

**R11. Check external claims online.** Any statement of state of the art or external placement in story copy needs a source checked during the wave and cited in the review file. This follows the owner's standing rule.

**R12. Stop on surprise.** If a development result looks too good, Kimi stops and writes `OPEN_QUESTIONS.md` before the sealed read. Examples: a gain above twice the pre-registered target, or a near-perfect detector. Claude runs a leakage review first.

---

## 3. Deep-dive improvement plans

### 3.1 `03-anomaly-detection`: Tier 1, queue #1

#### Current state and diagnosis

**Evidence base (from code and artifacts):**
- `nab.py::NAB_SERIES` pins 12 of NAB's 58 series. `combined_windows.json` has 58 series and 116 windows.
- The 12 series hold **31 windows**. The 70/30 split (`evaluate_series`: `n_train = int(feat.height * config.train_frac)`) leaves **17 windows** in test, on 9 series. The other 14 sit in training spans.
- Three series have no test window:
  - `ec2_cpu_utilization_53ea38`
  - `ec2_disk_write_bytes_1ef3de`
  - `TravelTime_387`
- The **46 other series (85 windows, 40 series with at least one window) have never been scored**. Grepping `reports/`, `reports/figures/` and `src/` (excluding `vendor/`) finds no reference to `realTweets`, `realAdExchange`, `artificialWithAnomaly` or the remaining AWS series.

**Why the ensemble was picked on test spans:**
- `nab_sweep.py` scores all four detectors on the 30% test spans at the frozen (2%, 24 h) point.
- The ensemble was then adopted because it won that sweep (DESIGN.md: "Chosen from the NAB test-span sweep").
- The only train-side evidence is `nab_tune`'s inner 80/20 split of the training span: **6 windows on 5 series**. That is too thin to select on, and tuned IsolationForest actually wins there (0.318 against 0.288).
- So no train-only selection artifact exists, and the paired lower bound of +0.002 is the honest consequence.

**Where the 19 false pages come from** (`reports/nab_sweep.json`, ensemble + rolling, budgeted):

| Series | Pages | Outside windows | Mechanism |
|---|---:|---:|---|
| ec2_cpu_utilization_53ea38 (no test window) | 4 | 4 | Quiet in test. Any page is false, and the 24 h cap allows one a day |
| ec2_disk_write_bytes_1ef3de (no test window) | 4 | 4 | Same; bursty disk writes look like spikes |
| TravelTime_387 (no test window) | 1 | 1 | Same |
| ambient_temperature_system_failure | 7 | 4 | Slow drift at 1-hour cadence. Train-quantile threshold does not bound the test rate (508 raw alerts) |
| ec2_cpu_utilization_24ae8d | 3 | 2 | Unlabelled CPU bursts |
| machine_temperature_system_failure | 5 | 2 | Pre-failure oscillation outside the roughly 47 h windows |
| nyc_taxi | 5 | 2 | Daily and weekly cycle peaks scored as novel. No seasonal features |
| **Total** | **35** | **19** | |

**Root causes in the code:**

1. *No seasonality.*
   - `build_series_features` uses `value`, `rolling_mean` and `rolling_std` over **10 and 60 samples**, not time spans.
   - A 60-sample window is 5 h at 5-minute cadence but 60 h at hourly cadence (ambient). The context is inconsistent across series and never spans a full daily or weekly cycle.
   - Hour-of-week calibration was tried and failed on conformal granularity: 40-minute contexts and a minimum p of about 0.049 (DESIGN.md). It did not fail because seasonality is irrelevant.
2. *Point-wise detectors.*
   - IsolationForest, LOF and OCSVM score each timestamp's feature vector on its own.
   - NAB anomalies are mostly shape, level-shift or regime anomalies. TSB-AD's main finding is that simpler and statistical methods, including subsequence ones, often beat complex neural ones ([Liu & Paparrizos, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)). None of the current detectors is subsequence-aware.
3. *Threshold reference is contaminated and static.*
   - The 2% quantile is taken over training scores, which include 14 labelled windows.
   - It never adapts, so level shifts flood alerts.
   - The adaptive rule that was tried was calibrated on synthetic data and fired on 31 of 120 real chunks.
4. *Paging layer.*
   - The cooldown is 24 h whatever the cadence.
   - Nothing requires persistence: one tick above threshold pages.
   - Nothing requires a minimum severity relative to the series' own history.
   - A quiet series therefore produces about one false page a day almost by construction.
5. *Thin sample.*
   - 17 windows on 9 series make every CI wide; range precision at 2% is [0.230, 0.811].
   - Wide NAB windows let random alerts reach 0.885 recall.

#### Concrete technical plan

**Phase A: protocol v2, NAB-native (no new detectors yet)**

- **Corpus:** all 58 NAB series.
  - Add `src/anomaly_detection/nab_corpus.py` with the full family/series/sha256 table. Hashes are computed once at fetch time and committed. Reuse `fetch_series`.
  - Extend `docs/data-registry` (the NAB card) to 58 series.
- **Streaming protocol (NAB rules):**
  - Each series' first **15%** is a probationary period. Windows overlapping it are dropped, as NAB's own rules do ([NAB repo](https://github.com/numenta/NAB)).
  - The remaining 85% is scored **causally**: fit on the probationary span, then refit on an expanding window at fixed refit points (every 10% of the series).
  - A score at time *t* depends only on data at or before *t*. The R10 future-perturbation test enforces this.
  - New module: `nab_stream.py`.
- **Development/sealed split at series level** (open decision D1, recommended option B):
  - **DEV = the 12 consumed series, over their full post-probation span.** That is about 28–31 windows, depending on probation overlap.
  - **SEALED = the 46 series never scored** (85 windows, 40 series with windows).
  - The manifest is `data/nab_v2_split.json` plus its sha256, committed first (R2).
  - The narrative is simple: "selected on the 12 series I had already used; scored once on the 46 I never touched."
- **Baselines re-run under v2 on DEV:**
  - C0: frozen v1 ensemble + rolling at (2%, 24 h).
  - IsolationForest + rolling.
  - Seasonal-naive residual with a 24 h lag.
  - A 16-seed random band.

  This tells us how much of any later change comes from the protocol rather than the method.

**Phase B: candidate methods (DEV only)**

New module `ts_detectors.py`. Every candidate shares one scorer interface, `fit(past) -> score(stream)`.

| ID | Candidate | What it fixes |
|---|---|---|
| C1 | **Seasonal-profile residual features.** Detect the dominant period on the probationary span (ACF peak among {1 day, 1 week} at the series cadence). Take a robust residual: the value minus the past-only median at the same phase over the last *k* periods. Scale it by a rolling MAD. Rolling windows are defined **in time** (1 h, 6 h, 24 h), not samples | nyc_taxi and traffic cycle peaks; cadence inconsistency |
| C2 | **Subsequence detectors** (TSB-AD statistical families): (a) Sub-PCA reconstruction error over sliding windows of period length; (b) causal **left matrix-profile discord distance** with `stumpy` (`stump(...)` left profile, or `stumpi` streaming); (c) subsequence IsolationForest | Shape and regime anomalies that point-wise detectors miss |
| C3 | **Change-point / level-shift score:** two-sided CUSUM or Page-Hinkley on the C1 residual, with drift parameters set on DEV | ambient_temperature drift; machine_temperature pre-failure |
| C4 | **Rank ensemble v2:** the existing `_ranks` mean over the members chosen on DEV (C1-IF, C2, C3, and the existing families if they still earn a place) | Keeps the one mechanism that already worked |

Post-processing, tuned on DEV only, in new module `paging.py`:

| ID | Rule | What it fixes |
|---|---|---|
| P1 | **Past-only rolling quantile threshold.** Use the quantile of the last *W* days of scores, trimmed at the top *x*% to resist contamination, instead of a frozen training quantile | Ambient's 508-alert flood; contaminated reference |
| P2 | **Persistence gate:** page only if *k* of the last *n* readings exceed the threshold, or the episode lasts at least *d* minutes | Single-tick spikes on quiet AWS series |
| P3 | **Severity floor:** the episode's peak score must exceed the past-only q99.x of the series' own scores | Low-amplitude pages on quiet series |
| P4 | **Cadence-aware cooldown:** grid {6, 12, 24, 48} h, as now, but chosen on DEV | Recall lost to the cap (3 incidents lost now) |

**Selection procedure (DEV only):**
- Use grouped cross-validation by series (4 folds over the 12 DEV series) to estimate how much the selection itself overfits.
- Objective: mean budgeted range-F1 over DEV series.
- Tie-breakers, in order: fewer false pages per series-week, then higher VUS-PR.
- The grid is bounded (at most about 300 configurations). Its exact size goes in the handoff, and the number of configurations tried is disclosed (Lyu-style run-count disclosure, already the project's convention).

**Phase C: sealed read, once**
- `nab_v2_sealed.py`, guarded by R3, scores:
  - the **champion**;
  - the pre-declared comparators: C0, IsolationForest, seasonal-naive and the random band.
- Scoring covers all 46 SEALED series.
- Also computed:
  - The official **NAB score** under two settings:
    - (a) **threshold frozen from DEV**, which is headline-eligible;
    - (b) the scorer's own threshold optimisation, which is closest to NAB-scoreboard practice and is disclosed as test-tuned.
  - Score (b) is on the full 58-series corpus, which makes it more comparable to the published table (Numenta HTM: 70.1 standard, 63.1 low-FP, 74.3 low-FN) ([NAB repo](https://github.com/numenta/NAB)). Copy must still say "not a scoreboard entry": the detector was refit causally and the run is not the official harness.

**Phase D (optional, owner decision D2): external check on TSB-AD-U**
- Score the frozen champion, with **no re-selection**, on the non-NAB files of `TSB-AD-U-Eva`.
- Use TSB-AD's own VUS-PR implementation: the `TSB-AD` package, Apache-2.0, latest 1.5 ([PyPI](https://pypi.org/project/TSB-AD/)). Vendor only its metric module, to avoid its torch dependency stack.
- TSB-AD's curated NAB subset (28 series) overlaps our corpus and is **excluded** to avoid double counting.
- The current leaderboard is ranked by average VUS-PR ([TSB-AD leaderboard](https://thedatumorg.github.io/TSB-AD/), updated 2026-10-20). Its per-method values did not render when fetched, so Kimi must record the exact rows quoted, with a fetch date, at execution time (R11).

**Files**

New:
- `nab_corpus.py`, `nab_stream.py`, `ts_detectors.py`, `paging.py`, `nab_v2_select.py`, `nab_v2_sealed.py`;
- tests: `tests/test_nab_stream.py` (future-perturbation), `test_ts_detectors.py`, `test_paging.py`, `test_nab_v2_sealed_guard.py`.

Edited:
- `cli.py` (new commands `nab-v2-dev`, `nab-v2-sealed`);
- `dvc.yaml` (two stages; mark the sealed stage `frozen: true` after its run);
- `params.yaml` (a `nab_v2:` block);
- `pyproject.toml` (`stumpy`);
- the NAB data-registry card.

Reused: `match_events`, `range_f1`, `range_pr.py`, `nab_vus.py`, `nab_official.py`, `episode_firing_times`, `cooldown_budget`.

Archived (R8): the v1 artifacts `nab_metrics.json`, `nab_sweep.json`, `nab_tune.json`, `nab_refinement.json`, `nab_vus_pr.json`, `nab_ensemble_bootstrap.json` and `nab_page_analysis.json` move to `reports/archive/nab_v1/`. Figures that are still cited keep working through updated paths.

#### Evaluation and anti-leakage contract

- **Selection:** DEV only (12 consumed series), grouped CV by series. The SEALED labels file is never loaded by `nab-v2-dev`. A test asserts that the DEV CLI raises if a sealed series key reaches the label loader.
- **Champion freeze:** `reports/nab_v2/champion_manifest.json` records:
  - the detector and its members;
  - the feature recipe;
  - every hyperparameter;
  - the paging rules;
  - code sha and seeds.

  It is committed **before** the sealed read.
- **Intervals:**
  - series-level paired bootstrap (2,000, seed 42) for Δ against C0 and against seasonal-naive;
  - a window-cluster bootstrap as sensitivity;
  - Wilcoxon signed-rank across series as a secondary check.
- **Pre-registered gates** on SEALED, champion vs C0 under the identical v2 protocol:
  - **G1 integrity:** the sealed manifest was committed before the first DEV run, the champion manifest before the sealed read, and the read log shows exactly one read.
  - **G2 primary:** Δ budgeted range-F1 > 0, with the 95% CI lower bound > 0.
  - **G3 false pages:** Δ false pages per series-week ≤ 0, with the CI upper bound ≤ 0.
  - **G4 coverage:** non-inferior range recall, with a Δ lower bound ≥ −0.05.
  - **G5 ranking:** VUS-PR non-inferior, with a Δ lower bound ≥ −0.02.
  - **G6 skill floor:** budgeted range precision above the 97.5th percentile of the random band.

  The headline claims improvement only if G1–G6 all pass. If G2 or G3 fails, the story reports the v2 protocol result for C0 and the champion as a negative result. That alone still upgrades the evidence: about 40 sealed series and selection that is clean.
- **Reported, not gated:** the share of pages outside windows (today 19/35 = 54%). The aspirational target is at most 33%. It is deliberately not a gate, to avoid creating an incentive to game it.

#### Compute and dependencies

- **CPU only.** NAB is about 366k points in total. Per series: periodic refits (about 9 per series) × 4–6 candidates × a grid of 300 or fewer configurations on 12 DEV series.
- Estimate: **2–4 h** wall-clock with `n_jobs` capped at 8, to leave headroom for P14's host processes. The sealed read takes under 20 min.
- OCSVM is O(n²). Cap its fit at 5,000 past rows (seeded subsample) and say so.
- New package: **`stumpy`** (BSD-3, depends on `numba`). Kimi checks for a Python 3.12 macOS-arm64 wheel at lock time and stops if none exists. Optional: vendored TSB-AD metric code (Apache-2.0) for Phase D. RAM under 4 GB.

---

### 3.2 `06-routing-optimization`: Tier 1, queue #2

#### Current state and diagnosis

- **Headline (`reports/metrics.json → summary`):**
  - ALNS: mean gap 4.2322%, 10.96 vehicles, +3.73 against best-known, 1.15 s.
  - Fleet-first twin: 4.2993% and +3.66.
  - Hinted CP-SAT returns the ALNS plan unchanged.
- **Budget too small:** `config.py: alns_max_iterations = 120`. The classic ALNS for VRPTW (Pisinger & Ropke 2007) runs about 25k iterations. 120 iterations of single-thread Python is a warm start, not a search.
- **No route elimination:**
  - The destroy operators are random, worst and Shaw, with a **fixed q = 10** (`alns_destroy_q`). The repair operator is regret-2.
  - No operator ever removes a whole route.
  - So the vehicle penalty (10,000 per truck) can only take effect if regret insertion happens to empty a route. It almost never does, which is why fleet-first barely moves (3.73 → 3.66).
  - The SINTEF table ranks by vehicles first, so this is the dominant loss: "on 5 days it drives less than the published plan and still loses".
- **No time-window-aware local search after repair:** there is no 2-opt*, relocate, swap or exchange between routes inside ALNS. `two_opt` is a separate arm.
- **In-sample tuning:** `default_alns_hpo_instances = ["C101", "C104", "R104", "R108", "RC104", "RC105"]`. These are 6 of the 56 evaluation instances.
- **The fleet cap is not validated:** some baseline arms use 27–31 trucks against the 25-vehicle cap. This is already disclosed.

#### Concrete technical plan

1. **ALNS v2** (`solver.py`, new operators):
   - **Route-removal destroy:** remove the shortest or smallest route entirely, plus Shaw neighbours.
   - **Adaptive q**, drawn uniformly from [0.1n, 0.4n].
   - A local search after repair: **2-opt\***, inter-route relocate and swap, with time-window feasibility checks in O(1) via forward/backward slack.
   - A **two-phase lexicographic objective**:
     - Phase 1 minimises routes with a route-minimisation heuristic: eject one route, reinsert its customers with penalised time-warp, ejection-pool style (Nagata & Bräysy 2009).
     - Phase 2 minimises distance at a fixed fleet.
   - A **wall-clock budget** (`time_limit_s` already exists): report at 10 s and 60 s per instance.
2. **Validator:** enforce `n_vehicles ≤ instance fleet` (25). Plans that exceed it are marked infeasible in scoring. Old baseline rows are re-reported under the corrected validator and the change is disclosed.
3. **PyVRP reference arm** (`pyvrp_solver.py`):
   - PyVRP **0.14.1** (MIT; wheels for Python 3.11–3.15 and macOS arm64; [PyPI](https://pypi.org/project/pyvrp/)). It implements the HGS family that ranked first in the 2021 DIMACS VRPTW challenge ([Wouda et al., IJOC](https://arxiv.org/abs/2403.13795)). PyVRP's own benchmark page reports a 0.65% mean VRPTW gap for v0.14.0 over 10 seeds; the instance set behind that figure is unconfirmed ([PyVRP benchmarks](https://pyvrp.org/stable/setup/benchmarks.html)).
   - Same time budgets (10 s and 60 s) and 5 seeds.
   - Vehicles-first comes from a large fixed per-vehicle cost. Kimi verifies the `fixed_cost` API at execution time; the docs read during this audit did not show the parameter.
   - **Distances:** PyVRP uses integer distances. Scale the Euclidean distances by 1,000 and round. Then **re-score every PyVRP plan with the project's own float validator**, so the comparison with SINTEF's double-precision best-known distances stays like-for-like.
4. **Tuning moved out of the evaluation set:** tune ALNS v2 knobs on **Gehring–Homberger 200-customer** instances (pinned and hashed; one per family class, so 6 instances). The 56 Solomon instances become evaluation only. This also starts the roadmap's "next" item.
5. Keep CP-SAT as it is (hinted and unhinted arms); there is nothing to add.

#### Evaluation contract

- The instances are deterministic and public, so the "sealed" element is **process**: knobs frozen from GH-200 tuning in a committed manifest before any Solomon run of v2.
- **Seeds:** 5 (42–46). Report mean ± sd and the instance-level paired bootstrap of Δ (vehicles, gap) against v1 ALNS and against PyVRP.
- **Primary metric (lexicographic, SINTEF rule):**
  - (i) mean vehicle delta against best-known;
  - (ii) mean distance gap;
  - (iii) count of instances that match best-known fleet *and* are within 1% distance.
- **Pre-registered gates for ALNS v2 at 60 s:**
  - G1 mean vehicle delta ≤ +1.0 (now +3.73);
  - G2 mean distance gap ≤ 3.0% (now 4.23%);
  - G3 zero fleet-cap violations;
  - G4 no family worse than v1 on vehicles.
- PyVRP is a reference arm with **no gate**, reported whatever happens. The story's frame is "how far my solver is from an HGS reference, and where the gap comes from".

#### Compute and dependencies

- CPU only. Per seed: 56 instances × 2 budgets × (ALNS v2 + PyVRP). For each solver, budgets sum to (10 + 60) s × 56 ≈ 65 min. That gives about **2.2 h per seed for both solvers** single-thread.
- Run 4 processes in parallel (seeds) to get about **3 h total**. Tuning on GH-200: about 1 h.
- New package: `pyvrp==0.14.1` (and `vrplib` if used for reading). No GPU.

---

### 3.3 `07-open-data-mobility`: Tier 1, queue #3

#### Current state and diagnosis

- **Headline:** served `gbm_lgbm_tuned` (`HistGradientBoostingRegressor`, `gbm.py`). MAE 4.506 against 5.504 for aligned same-hour-yesterday, which is −18.1%. The gate fixed before training was −20%.
- Against same-hour-last-week (5.107), the day-block CI includes zero.
- **Features** (`features.py::FEATURE_COLUMNS`, 11 columns): `lag_1, lag_2, lag_24, lag_168, hour, day_of_week, month, prcp_mm, tmax_c, tmin_c, snow_mm`.
  - **No zone identity.** The model cannot learn per-zone levels except through lags.
  - **No holiday or special-day flags.** The test quarter is Q4 (Thanksgiving, Christmas, New Year's Eve).
  - **No rolling profiles:** no mean of the same hour over the last 4 weeks, no mean of the last 3 h.
  - **No borough or zone aggregates.**
- **The training span never saw Q4:** training runs January to September 2024, then the 2024-10-01 cutoff. Holiday-season dynamics are out of distribution, and `month` cannot extrapolate.
- **Sparse boroughs:** the stored lag beats every GBM arm in the Bronx, EWR and Staten Island. This is a classic symptom of a model without zone context that is dominated by Manhattan's loss.
- **Conformal offsets** are fit on the first test half and judged on the second, so the band is test-derived (disclosed).

#### Concrete technical plan

1. **Features v2** (`features.py`; leakage-tested under R10):
   - `zone_id` as a native categorical. It has 265 levels, more than HGB's 255-category limit, so use LightGBM's `categorical_feature`, or HGB with the borough plus a zone-frequency ordinal (Kimi checks).
   - `borough`.
   - Holiday and special-day flags from a pinned US federal and NYC calendar (`holidays` package or a committed CSV), plus days-to-holiday.
   - Rolling profiles: mean of the same hour over the last 4 weeks (`lag_168k`, k = 1..4); mean of the last 3 h and the last 24 h.
   - `lag_23`, `lag_25`, `lag_167`, `lag_169`.
   - Zone-hour-of-week historical mean, computed **only from rows before each fold's cutoff**.
2. **Model family:** compare HGB (current) and LightGBM with Tweedie or Poisson objectives (counts), and add a CatBoost arm only if cheap. Selection uses validation MAE.
3. **Fresh time split (R1/R2):**
   - **Train:** 2024-01 to 2024-12.
   - **Validation:** 2024-10 to 2024-12. This is consumed, which is fine for selection; use an early-stopping fold inside the training window for the final refit.
   - **Sealed test:** **2025-02 to 2025-12** (11 months, fresh). 2025-01 is excluded because the drift check already read it.
   - Download, pin and hash the 2025 TLC yellow parquet months and NOAA GHCN-Daily USW00094728 for 2025 first, and commit the sealed manifest before any run.
4. **Conformal v2:** fit Mondrian (by demand tercile and borough) split-conformal offsets on the **validation** quarter. Score coverage on the sealed window. This removes the "test-derived offsets" limit.
5. **Comparators, pre-declared:**
   - aligned same-hour-yesterday;
   - aligned same-hour-last-week;
   - the v1 served model **retrained on the same 2024 training span** (feature set v1), which isolates the feature gain from the extra training months;
   - a seasonal-profile naive (4-week same-hour mean).

#### Evaluation contract

- **Gates (sealed, scored once):**
  - **G1 (original pre-registered gate, kept unchanged):** MAE reduction against aligned same-hour-yesterday ≥ 20%, with the seven-day-block CI excluding zero.
  - **G2:** paired ΔMAE against aligned same-hour-last-week < 0, with **both** the day-block and zone-cluster CIs excluding zero. This repairs the current limit.
  - **G3:** ΔMAE against v1-retrained < 0 (day-block CI). This attributes the gain to features.
  - **G4:** Mondrian p90 coverage within [88%, 92%] overall, with no borough below 85%.
- **Reported:** per-borough MAE, especially whether GBM v2 beats the lag in the Bronx, EWR and Staten Island; a holiday-day slice; and the 2025 Thanksgiving and Christmas weeks.
- **Intervals:** seven-day-block and zone-cluster paired bootstrap (2,000, seed 42), as now.

#### Compute and dependencies

- CPU. Downloading 11 months of TLC parquet (about 50–70 MB each) and NOAA data comes to about 1 GB.
- The panel is 265 × 8,760 × 2 years ≈ 4.6M rows, streamed with Polars. Peak RSS stays under 8 GB, the existing budget.
- Training with HPO (30 trials, capped rows): **1–2 h**. Packages: `lightgbm` if not already in this project (check the workspace), `holidays` (MIT) or a committed calendar CSV.
- Downstream: the forecast demo payload for 07 must be regenerated (`check_demo_contract.py`).

---

### 3.4 `05-ml-pipeline-churn`: Tier 2, queue #4

#### Current state and diagnosis

- **Served model:** XGBoost (`params.yaml: model_params`) on **4 features**: `tenure_months`, `monthly_charges`, `contract` and `internet_service` (`model.py::SCHEMES["telco"]`).
  - About 15 predictive Telco columns are unused, among them `PaymentMethod`, `PaperlessBilling`, `TechSupport`, `OnlineSecurity`, `TotalCharges`, `SeniorCitizen` (used as a slice only) and `Dependents`.
  - `selected_model` ROC-AUC is 0.839 on the holdout.
- **HPO provenance lost:** the story says "the selection artifact records zero trials and no search score".
- **A month-to-month-only rule nearly matches:** served-minus-rule median −$23 per split, range −$67 to +$28. The model loses on 4 of 20 splits. This weakens the case for a model at all.
- **The 1,409-row holdout is consumed.** The 20-split protocol (`repeated_splits.py`) already re-selects the threshold out-of-fold on each split.

#### Plan

1. Scheme `telco_full`: every non-ID column, with categoricals one-hot encoded for XGBoost and native for CatBoost. `TotalCharges` needs blank-string coercion and a missingness flag; this is a known Telco quirk.
2. A **recorded** Optuna search, nested inside each training split (inner 3-fold OOF cost objective, 50 trials, seed 42), with every trial persisted to `reports/hpo_trials.json`. This restores provenance.
3. Arms:
   - XGBoost-4 (current);
   - XGBoost-full;
   - **CatBoost-full**;
   - logistic regression-full (an interpretable floor);
   - the month-to-month rule.
4. Evaluation: **20 new seeded splits (seeds 1000–1019, pre-registered)**, with the threshold re-selected out-of-fold and isotonic calibration applied as now. Framing: "repeated-split evaluation on a consumed population", not "sealed".

#### Contract and gates

- Report the paired per-split Δcost between the selected arm and XGBoost-4, and between the selected arm and the rule (median and 95% split range).
- The arm is selected by **mean inner-OOF cost**, never by split-test cost.
- **G1:** median Δcost against XGBoost-4 < 0, and at most 4 of 20 splits worse.
- **G2:** the selected arm's Δcost against the month-to-month rule has a 95% split range that excludes zero. Today it is −$67 to +$28, so it does not.
- **G3:** one-year and two-year contract recall no worse than served.
- If G1 fails, keep the served model and publish the provenance fix and the arm table as a negative result.

#### Compute

CPU, under 30 min. New package: `catboost` (Apache-2.0). Kimi verifies a Python 3.12 arm64 wheel at lock time. The demo payload (churn sandbox) is regenerated only if the served model changes.

---

### 3.5 `02-demand-forecasting`: Tier 2, queue #5 (owner decision D3)

#### Current state and diagnosis

- **Headline:** blend WRMSSE 0.6211 [0.5588, 0.6974] on the single 2016-05-22 window.
  - Its edge over the best single model is −0.00087 [−0.00615, +0.00361].
  - The window was read a second time by the spike-capture gate.
- **Gap to the M5 winner:** about 0.520 under a different protocol (per the story's Nixtla citation).
- **Arms** (`m5_full_constants.py::POOL_CANDIDATES`):
  - `lgbm`, `lgbm_tweedie`, `lgbm_pool_store`, `lgbm_pool_storecat`, `lgbm_pool_dept`, `auto_ets`;
  - the features are mlforecast lags 1/7/14/21/28 plus rolling means and stds, with events and prices encoded.
- **What strong M5 solutions had that this lacks** (from the competition's published write-ups; Kimi re-verifies sources under R11):
  - per-store or store×dept **direct 28-day non-recursive** models (here the pooled arms are direct and the global arm is recursive, which the Limits note as confounded);
  - **price momentum or relative-price** features;
  - **rolling means of 7/14/30/60/180 days lagged by 28**;
  - item release age;
  - SNAP × state;
  - multiple seeds averaged, and Tweedie variance power tuned.
- No hierarchical reconciliation arm exists.

#### Plan

- Add `lgbm_store_dept_direct28_v2`: 70 store×dept models, direct, Tweedie with power tuned over {1.1, 1.2, 1.3, 1.5}, the feature set above, and a 3-seed average.
- Optional: an MinT-shrink reconciliation arm via `hierarchicalforecast` (Nixtla, Apache-2.0, already in the same family as `datasetsforecast`).
- **All selection happens on the nine existing selection cutoffs.**

#### Contract

- **G0 (pre-test gate):** on the nine selection cutoffs, the mean WRMSSE improves on the current blend by ≥ 0.02, *and* the new arm wins on at least 7 of 9 cutoffs. If G0 fails, stop: **no test read**, publish as a selection-only negative result.
- If G0 passes, the test window is read **once more** (the third read, under R3 with `--disclosed-reread`). The story says plainly that the window has been read three times and that the result is not an untouched test.
- An alternative the owner may prefer: report the v2 arm on selection cutoffs only, and never touch the test window again.

#### Compute

- **CPU-heavy:** about 58M rows. Estimate 70 models × 10 origins × 3 seeds ≈ 2,100 LightGBM fits.
- That is **4–8 h** at 8–10 cores. Peak RAM is about 30–50 GB.
- Run it last among the CPU items, or after P14 completes, to avoid memory pressure on a host running P14 at about 9 GB. No new packages beyond the optional `hierarchicalforecast`.

---

### 3.6 `08-inference-serving`: Tier 2, queue #6 (blocked until P14 completes)

#### Current state and diagnosis

- `reports/remeasure_gate.json` = **STOP**.
  - Run 1 drifted +20.5% against the ±10% tolerance.
  - Run 2 drifted +6.0%.
  - The host carried co-tenant load (load averages of about 17, 14 and 13) after an Ollama upgrade from 0.40.4 to 0.40.17.
- The quality check is **saturated**: all cells score 1.00, outputs are 34–45 tokens, and the keyword check accepts any single keyword.
- `OLLAMA_NUM_PARALLEL` and host load were never recorded.
- There is no same-quant cross-runner pair.

#### Plan (after P14 releases the GPU and RAM)

1. **Quiet-host protocol:**
   - Record `uptime` load averages, `vm_stat` and `powermetrics`, if the owner authorises sudo (otherwise declare it absent).
   - Record the Ollama version, `OLLAMA_NUM_PARALLEL`, and `ollama ps` before each cell.
   - Abort a cell if the 1-minute load average is above 2.0.
2. **Re-run the remeasure gate**, first on the single gate cell, then the full grid if the gate passes (E10 rule unchanged).
3. **A graded quality axis.** Replace the saturated keyword check with a deterministic, non-saturating task: a fixed 200-item arithmetic or structured-extraction set with exact-match grading, pinned and hashed, with a code-verifiable answer key. Report accuracy with a Wilson CI per cell.
4. **Engine isolation:** one same-quant pair (for example Q4_K_M GGUF on llama.cpp and Ollama, or an MLX 4-bit model on `mlx-lm` against a GGUF Q4). Only if suitable builds exist; record the attempt otherwise.

#### Contract

- **G1:** the gate cell drifts by at most ±10% across 2 runs on the quiet host.
- **G2:** no cell scores 100% on the graded task (proof that the check is not saturated).
- Headline latency and cost numbers are replaced only if G1 passes.
- Keep the October run as `previous_runs.2026-10-15`.

#### Compute

**GPU/Metal + Ollama + about 20–60 GB of unified memory.** About 3–6 h. **Blocked until Project 14's R2 → R3 → R4 finish.** No new Python packages; `mlx-lm` only if the MLX pair is attempted.

---

## 4. Sequential execution roadmap

### 4.1 Queue

| Order | Project | Tier | Compute | Can start | Rough wall-clock (develop → close) |
|---|---|---|---|---|---|
| **#1** | 03-anomaly-detection | 1 | CPU | **Now** (alongside P14) | 2–3 sessions |
| **#2** | 06-routing-optimization | 1 | CPU | After #1 closes | 1–2 sessions |
| **#3** | 07-open-data-mobility | 1 | CPU + download | After #2 closes | 1–2 sessions |
| **#4** | 05-ml-pipeline-churn | 2 | CPU (light) | After #3 closes | 1 session |
| **#5** | 02-demand-forecasting | 2 | CPU-heavy | After #4 **and** owner decision D3; ideally after P14 | 2 sessions |
| **#6** | 08-inference-serving | 2 | **GPU** | **Blocked until P14 completes** | 1–2 sessions |
| Parked | 01 (κ gate), 04 (calibration), 12 (holiday features) | 3 | GPU/paid | Next wave, owner choice | — |

If P14 finishes early, #6 can run in the gap between any two CPU items. Its develop loop is independent. The rule against concurrent story edits still holds: one experiment is open at a time.

### 4.2 Per-experiment loop (identical for every item)

Each item gets its own directory: `collaboration/designs/2026121X-NN-<short-title>/`.

| Step | Owner of step | Output | Stop/go gate |
|---|---|---|---|
| **S0. Design** | Claude | `01-design-brief.md` + `03-implementation-handoff.md`, both derived from §3 of this file. They include the R2 manifests to create, the R4 gates verbatim, and the files and commands | **Owner approval** (status → `approved`) |
| **S1. Seal** | Kimi | The sealed manifest + sha256 written and **committed locally by the owner** (no push) before any candidate runs | The manifest hash is in the git log before the first development artifact's timestamp |
| **S2. Develop** | Kimi | Code, tests (R10 future-perturbation, R3 guard), development-split runs, `reports/<track>/dev_*.json`, execution note | All touched gates green (`AGENTS.md` gate list) |
| **S3. Development review (Opus)** | Claude | `collaboration/reviews/<dir>/04-review-dev.md`: leakage audit, selection audit, R12 surprise check, champion-manifest check | **Go/no-go for the sealed read.** A no-go returns to S2 and does not count as a read |
| **S4. Sealed read** | Kimi | One guarded run, `sealed_read_log.json`, gate verdicts computed in code | Read log shows exactly 1 |
| **S5. Results review (Opus)** | Claude | `04-review-results.md`: gate outcomes, interval sanity, truth-in-copy plan, which claims change | Pass → S6. Fail → S6 as a negative-result story. **Never back to S4** |
| **S6. Story + docs** | Kimi drafts; Claude reviews | `story.yaml` (Storytelling v2), `docs/projects/NN-*.md`, `portfolio.yaml` if the headline changes, archived v1 artifacts (R8), regenerated generated files | `lint_story_language.py`, `check_docs.py`, `check_short_copy.py --check`, `gen_story_short.py --check`, `gen_static_registry.py --check`, `gen_route_manifest.py --check`, `check_demo_contract.py`, `mkdocs build --strict`, plus the project's `pytest`, `ruff` and `mypy` |
| **S7. Closure review (Opus)** | Claude | `04-review-closure.md`: every number in copy traced to a committed artifact, every limit updated, superseded numbers moved to `## Exact numbers` | **Closed and verified** |
| **S8. Push** | Owner | Commit(s) and **push only now**. One logical PR per experiment | Then the next item's S0 |

**Notes on the loop:**
- **Local commits before push.** S1 needs a local commit as tamper evidence for the seal. The owner makes it; agents do not mutate git (CLAUDE.md). Nothing is pushed until S7 closes, which honours "dont push until its closed and verified".
- **Story timing.** `story.yaml` and `docs/projects/*.md` are edited **only at S6**, after the sealed verdict, so copy never runs ahead of evidence.
- **Branching.** One local branch per experiment (`exp-wave-03`, …), created by the owner. Each is rebased on `main` after the previous experiment's push.
- **Abort rule.** If S2 shows the design is wrong (for example `stumpy` has no wheel, or the PyVRP API differs), Kimi writes `OPEN_QUESTIONS.md`. Claude revises the handoff, and the owner re-approves. The seal is untouched, because nothing read it.

---

## 5. Open decisions for the owner (before #1 starts)

| ID | Decision | Options | Recommendation |
|---|---|---|---|
| **D1** | 03 development/sealed split | A: DEV = 12 consumed series + 12 drawn by seeded hash, SEALED = 34. B: DEV = the 12 consumed, SEALED = the 46 untouched | **B.** Cleanest story, and the largest sealed set (85 windows). 12 full-span DEV series give about 28–31 windows, roughly 5× today's validation |
| **D2** | 03 Phase D (TSB-AD-U external check) | Include / defer | **Include as optional, after G1–G6.** It answers the "No external comparison" limit. Adds a large download and about 1 h of CPU |
| **D3** | 02 third read of the M5 test window | Allow a disclosed third read if G0 passes / selection cutoffs only / skip 02 | **Selection cutoffs only, or skip.** A third read of one window weakens the claim more than a 0.02–0.05 WRMSSE gain strengthens it |
| **D4** | 06 headline framing if PyVRP is far ahead | Keep ALNS as the headline with PyVRP as the reference / make PyVRP the headline | **Keep ALNS as the headline.** The portfolio shows the author's own solver. PyVRP is the measuring stick |
| **D5** | 07 sealed window length | 2025-02 to 2025-12 / 2025-02 to 2025-06 | **Feb–Dec 2025.** It covers a full holiday season, the actual failure mode |
| **D6** | Local commits for seal evidence (S1) | Owner commits locally / record hashes in the design file only | **Owner commits locally.** Only a commit timestamp makes the pre-registration verifiable |
| **D7** | Sudo for `powermetrics` in 08 | Yes / no | Owner's call. Without it, the power figure stays declared, not measured |

---

## 6. Sources checked for this audit (2026-12-17)

- TSB-AD (NeurIPS 2024 D&B):
  - [paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf). Finding: simpler and statistical methods often outperform neural ones.
  - [leaderboard](https://thedatumorg.github.io/TSB-AD/): ranked by average VUS-PR, last updated 2026-10-20. Per-method values did not render when fetched and must be recorded at execution.
  - [repo](https://github.com/TheDatumOrg/TSB-AD): 40 detectors; NAB has 58 collected and 28 curated series; `File_List/TSB-AD-U-Tuning.csv` has 48 rows.
  - [PyPI](https://pypi.org/project/TSB-AD/): v1.5, Apache-2.0.
- NAB: [repo](https://github.com/numenta/NAB). 15% probationary period; windows overlapping it are dropped; Standard, Low-FP and Low-FN profiles; HTM 70.1 / 63.1 / 74.3.
- PyVRP:
  - [PyPI](https://pypi.org/project/pyvrp/): 0.14.1 (2026-10-16), MIT, Python ≥ 3.11, macOS arm64 wheels.
  - [paper](https://arxiv.org/abs/2403.13795): first in DIMACS 2021 VRPTW.
  - [benchmarks](https://pyvrp.org/stable/setup/benchmarks.html): VRPTW mean gap 0.65% for v0.14.0 over 10 seeds; instance set not confirmed.
- Unverified in this audit and flagged for R11 at execution time:
  - the exact current top-10 TSB-AD-U methods;
  - PyVRP's `fixed_cost` API name;
  - Solomon distance rounding in `vrplib`;
  - published M5 winning-solution feature details;
  - wheel availability for `stumpy`/`numba` and `catboost` on Python 3.12 arm64.
