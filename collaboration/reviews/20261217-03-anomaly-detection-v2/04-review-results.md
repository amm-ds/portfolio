# Review response: 03-anomaly-detection v2, S5 results review

Date: 2026-12-17
Reviewer: Claude Code (Opus 5.5), designer of record for `01-design-brief.md`, `03-implementation-handoff.md` and `04-review-dev.md`
Implementation: `main` @ `41444706` (clean tree). The five owner commits are `995c6917` (seal), `84116d01` (champion freeze), `11130ff7` (sealed read), `cc9ace67` (Phase D prep) and `41444706` (Phase D read). Evidence: `EXEC-S4.md`, `EXEC-S4b.md`, and the committed artifacts under `projects/03-anomaly-detection/{manifests,reports/nab_v2}/`.
Status: **approved. PROCEED TO S6** (mixed-outcome story, framed as set out in §5).

Constraints I kept during this review:
- I did not run `nab-v2-sealed` or `nab-v2-tsbad`. No import path I used calls a sealed loader.
- I made no git mutations. I edited no file except this one.
- My recomputations read only committed JSON artifacts (`sealed_scores.json`, `sealed_verdict.json`, `nab_official_v2.json`, `tsbad_external.json`).
- One mechanism probe (§3.3) streamed the champion, C0 and B-IF scorers over the **12 DEV series only**, through `load_dev_frame` and `load_dev_labels`. DEV was already consumed (brief §4.6).
- One descriptive stratification (§4.2) read the public TSB-AD-U label columns from the already-downloaded `data/tsbad/files`. Nothing was re-scored.
- Probe scripts are in the session scratchpad and are not part of the repository.

---

## Verdict

The sealed read and the Phase D read are **valid, single and untampered**.
- Both hash chains verify with the project's own `_verify_read_log_chain`.
- Each log holds exactly one `started` and one `completed` event.
- Commit order is seal → first DEV run → champion freeze → sealed read → Phase D read, and every step is in order.
- `scoring_core_sha256` recomputed at HEAD is `60eeb850…89565c`. That equals the champion manifest and both read logs.
- Every number in `EXEC-S4.md` and `EXEC-S4b.md` matches its artifact.

The outcome is **mixed**:
- **Operational gates pass:** G2 range-F1, G3 false pages and G6 skill floor.
- **Non-inferiority gates fail:** G4 range recall and G5 VUS-PR.
- **`all_pass = false`.** By rule, no improvement headline is allowed.

My §R.5 pre-sealed forecast got the direction of every gate right, G5 included (its "borderline" resolved as a fail).

The key mechanism finding from S3 holds on SEALED:
- About 82% of the range-F1 gain comes from causal P1–P4 paging applied to C0's own scores.
- The detector's increment over C0+P (+0.045) has a post-hoc interval that spans zero.
- The external TSB-AD-U-Eva check favours C0 (Δ VUS-PR −0.041 [−0.066, −0.016]).

The honest story is therefore "**fewer, better pages from a causal paging layer; no evidence of a better detector**". It is not "improvement", and it is not a bare "negative result" (§5.1).

S6 can proceed, subject to one handoff amendment (§5.6, S6-A1). The archive step in handoff S6 step 1 would edit three `SCORING_CORE` files: `nab.py`, `nab_sweep.py` and `nab_vus.py`. That would break the frozen `scoring_core_sha256`. The amendment keeps them byte-frozen.

---

## 1. Integrity and read-log audit (G1, R3)

### 1.1 Hash chains and read counts

| Log | Events | `prev_sha256` chain | `event_sha256` recomputed | `started` count | `disclosed_reread_reason` |
|---|---|---|---|---|---|
| `sealed_read_log.json` | started, completed (`read_index` 1) | genesis → `e8fc2319…` | both match (`nab_v2_sealed._event_digest`) | **1** | `null` |
| `tsbad_read_log.json` | started, completed (`read_index` 1) | genesis → `921ca596…` | both match | **1** | n/a |

- Sealed `completed.artifacts` shas equal the files on disk: `sealed_scores` `d35e5e4b…`, `sealed_verdict` `e906140a…` and `nab_official_v2` `24d5de92…`.
- The Phase D `completed` sha equals `tsbad_external.json` (`7551400f…`).
- `tsbad_manifest_sha256` (`8609e832…`) equals `manifests/tsbad_u_eva.json` and its `.sha256` file.
- `split_manifest_sha256` `04f07362…` equals the manifest and its `.sha256` file.
- `champion_manifest_sha256` `afa3dcdb…` equals the manifest and its `.sha256` file.
- `dvc.lock` md5s for every `nab_v2_dev` and `nab_v2_sealed` output match the files.

### 1.2 Timestamp ordering (UTC)

| Step | Time | Source |
|---|---|---|
| Split sealed / committed (#1) | 10:46:46 / **10:47:26** | manifest `sealed_at_utc` / `git log 995c6917` |
| First DEV run started | **11:04:31** | `dev_run_log.json` run 1 |
| Champion committed (#2) | **11:54:04** | `git log 84116d01` = G1 `champion_commit_utc` |
| Sealed read started / completed | **11:54:16** / 12:00:50 | read log; `git_head = 84116d01` |
| Sealed results committed (#3) | 12:01:47 | `git log 11130ff7` |
| TSB-AD manifest prepared / committed (#4) | 12:04:44 / **12:04:54** | manifest `prepared_at_utc` / `git log cc9ace67` |
| Phase D read started / completed | **12:05:06** / 13:14:12 | read log; `git_head = cc9ace67` |
| Phase D results committed (#5) | 13:14:50 | `git log 41444706` |

Every artifact has exactly one commit, so nothing was amended after commit. None of the five commits carries a model trailer. The Phase D guard preconditions held: the verdict was committed, the core sha matched, and the log was empty.

### 1.3 Scoring-core stability

- `scoring_core_sha256(HEAD)`, recomputed with the project's own function and config, is `60eeb85028b0…89565c`. That equals the manifest, the sealed `started` event, the Phase D `started` event, and DEV runs 3 and 4.
- Between `84116d01` and HEAD, `git diff` touches only `cli.py`, `nab_v2_tsbad.py` and `vendor/tsb_ad/*`. None is in `SCORING_CORE`.

### 1.4 Resources

| Read | `n_jobs` | Runtime (log) | Peak tree RSS (EXEC) | Cap | Stop rule |
|---|---:|---:|---:|---|---|
| S4 sealed | 4 | 393.9 s | 2,463.0 MiB (190 samples) | 4 GiB | sealed ≤ 1 h ✔ |
| S4b Phase D | 4 | 4,146.0 s | 3,202.0 MiB (1,946 samples) | 4 GiB | Phase D ≤ 4 h ✔ |

- The runtimes match `runtime_s` in the read logs.
- I cannot re-verify the RSS peaks, because the raw samples were not committed (the same caveat as S3 §R.4). Both are recorded and below the cap, so I accept them.
- `--n-jobs 4` follows §R.6, not the handoff's original `8`. That is correct.

**G1 / R3: PASS. No finding.**

---

## 2. Gate outcomes, interval sanity and the forecast

### 2.1 `EXEC-S4.md` against `sealed_verdict.json`

I recomputed every aggregate from the per-series rows in `sealed_scores.json`. I also recomputed the G2–G5 paired bootstraps with an independent `default_rng(42)` resampler over 2,000 draws. Every value reproduces to 4 decimals, the CIs included.

| Gate | Champion | C0 | Δ [95% CI] | Rule | Pass | EXEC-S4 |
|---|---:|---:|---|---|---|---|
| G1 | — | — | order ✔, 1 read | — | **✔** | ✔ |
| G2 range-F1 (n = 40) | 0.4654 | 0.2069 | +0.2585 [+0.1667, +0.3510] | Δ > 0 ∧ lo > 0 | **✔** | ✔ |
| G3 false pages per series-week (n = 46) | 1.0165 | 3.8013 | −2.7848 [−3.1768, −2.3558] | Δ ≤ 0 ∧ hi ≤ 0 | **✔** | ✔ |
| G4 range recall (n = 40) | 0.6450 | 0.8075 | −0.1625 [−0.2938, −0.0313] | lo ≥ −0.05 | **✗** | ✔ |
| G5 VUS-PR (n = 40) | 0.3396 | 0.3241 | +0.0155 [−0.0288, +0.0637] | lo ≥ −0.02 | **✗** | ✔ |
| G6 range precision | 0.4343 | — | RANDOM p97.5 0.1787 (mean 0.0464, 16 draws) | > p97.5 | **✔** | ✔ |

- `all_pass = false` and `headline_claim = "negative_result"` are consistent with the code rule.
- **Copy-formatting note:** C0 recall `0.80749…` prints as **`0.807`** under Python `f"{x:.3f}"`, not `0.808`. All copy must use the formatter's output (§5.3).

### 2.2 Interval sanity

- **Coherent CIs.**
  - G2 and G3 are far from their boundaries. The family-stratified bootstrap barely moves them: G2 [+0.1673, +0.3450], G3 [−3.0985, −2.4605].
  - Wilcoxon agrees: range-F1 p = 3.6e-5 with 31 of 40 series improving; false pages p = 6.3e-9 with 43 of 46 improving.
  - The sealed result does not hinge on a few series.
- **G4 fails robustly.**
  - 15 series lose recall, 5 gain and 20 tie; the median Δ is 0.
  - The window-level bootstrap, which is more granular, gives −0.1882 [−0.3059, −0.0706].
  - Wilcoxon p = 0.022.
  - The failure is not an artefact of coarse per-series recall.
- **G5 fails by 0.009 on the lower bound, and the point estimate overstates the gain.**
  - The mean Δ is +0.0155, but the median per-series Δ is **−0.0198**.
  - 18 series improve and 22 get worse; Wilcoxon p = 0.95.
  - The mean is carried by five large gains: `cpu_utilization_asg_misconfiguration` +0.417, `art_daily_flatmiddle` +0.375, `iio_us-east-1_i-a2eb1cd9_NetworkIn` +0.322, `art_daily_jumpsdown` +0.238 and `TravelTime_451` +0.208.
  - Copy must say "**ranking unchanged**", never "VUS-PR improved".
- **G6.** The 16-draw RANDOM band has one outlier draw (0.223). The p97.5 of 0.179 is the interpolated value between the top two draws, as the rule specifies. The champion's 0.434 clears both of them.

### 2.3 Forecast (`04-review-dev.md` §R.5) against the outcome

| Gate | Forecast Δ / bound | Actual Δ / bound | Forecast verdict | Actual | Comment |
|---|---|---|---|---|---|
| G2 | +0.297 / lo ≈ +0.19 | +0.259 / lo +0.167 | likely pass | pass | Point estimate 13% lower; the bound held |
| G3 | −2.82 / hi ≈ −2.4 | −2.78 / hi −2.36 | likely pass | pass | Almost exact |
| G4 | **+0.001** / lo ≈ −0.15 | **−0.163** / lo −0.294 | likely fail | fail | **Verdict right, point estimate wrong by −0.16** (§2.4) |
| G5 | +0.015 / lo ≈ −0.021 | +0.016 / lo −0.029 | borderline | fail | Point exact. Sealed per-series SD is larger than on DEV, so the interval is wider |
| G6 | 0.438 vs 0.157 | 0.434 vs 0.179 | likely pass | pass | Almost exact |

The forecast was well calibrated except for the G4 point estimate. The reason is that DEV contained **no Tweets, AdExchange or artificial series**: handoff §11 flagged this transfer risk, along with the P2 persistence risk on Tweets.

### 2.4 Why G2, G3 and G6 pass and G4 and G5 fail

- **G3 and G2 come from the paging layer.** C0 pages 678 times on the sealed series, and 592 of those pages fall outside every window (87.3%). Under the v1-port static paging, a 2% train quantile and a 24 h cooldown give about one page a day on every noisy series. The champion pages 196 times (134 outside, 68.4%).
  - Precision rises 0.124 → 0.434, and F1 follows.
  - The outside-window share of 68.4% still misses the brief's aspirational ≤ 33% (reported, not gated).
- **G4 is a recall-for-quiet trade concentrated in one family.**
  - Eight of the 15 series that lose recall are **realTweets**.
  - On Tweets, C0 detects **32 of 33** windows with 297 pages (255 false). C0+P detects 26 of 33 with 93 pages. The champion detects 21 of 33 with 54 pages.
  - So the Tweets loss is split: part paging (32 → 26, mainly P2 2-of-3 persistence and P4 cooldown) and part detector (26 → 21).
  - AdExchange shows the same pattern: 12/14 for C0, 7/14 for C0+P, 10/14 for the champion. There the detector recovers some of what paging cost.
  - Every arm on the same causal paging loses recall against C0. C0+P has 17 series down and 1 up, Δ −0.211 [−0.328, −0.106]. That is why no paging config in the grid could have passed G4 (§R.5 "power limit").
- **G5 is a detector-only comparison** (VUS-PR is threshold-free, so paging is irrelevant). SubIF ranks windows no better than the v1-port ensemble on NAB. Phase D (§4) confirms this from outside NAB.

### 2.5 Per-family breakdown

The EXEC-S4 table matches the verdict's `per_family` to the printed precision. Points that copy must not hide:

| Family (n, n with windows) | Read |
|---|---|
| `realAWSCloudwatch` (13, 12) | The clearest win: F 0.567 vs 0.239, false pages per week 0.78 vs 4.30. Recall holds at 12 of 23 windows against 13 of 23. The ranking is **worse** (VUS 0.347 vs 0.386), and the three worst VUS losses are AWS series |
| `artificialWithAnomaly` (6, 6) | Champion F 0.472 at C0's recall (5/6). C0+P loses 2 windows here, so the detector matters in this family |
| `realTweets` (10, 10) | The F gain (0.484 vs 0.201) is bought with recall (21 vs 32 of 33 windows). This is the G4 story |
| `realKnownCause` (3, 3) | **The champion is worse than C0 on F (0.044 vs 0.137)**. It detects 1 of 5 windows against 3 of 5, missing both `rogue_agent_key_*` series. n = 3, but it must appear in Limits |
| `artificialNoAnomaly` (5, 0) | Only false pages count here. The champion fires 27 against C0's 45 and C0+P's 16, so the detector change adds false pages on clean signals. The plain example: **10 pages in 11.9 days on `art_daily_no_noise`, a noise-free periodic series with no anomaly** (C0 12, C0+P 11) |
| `realAdExchange`, `realTraffic` | F up and false pages down. Recall is lower on AdExchange (10 vs 12 of 14) and equal on Traffic (3 of 4) |

---

## 3. Mechanism decomposition and NAB official v2

### 3.1 C0 → C0+P → champion on SEALED

| Arm (SEALED) | F | Precision | Recall | False pages per week | Pages (outside) | Windows detected | VUS-PR |
|---|---:|---:|---:|---:|---:|---:|---:|
| C0 (`c0_v1port`) | 0.2069 | 0.1237 | 0.8075 | 3.801 | 678 (592) | 68/85 | 0.3241 |
| C0+P (C0 scores, champion paging) | 0.4201 | 0.3811 | 0.5962 | **0.760** | 184 (124) | 51/85 | 0.3241 |
| Champion | **0.4654** | **0.4343** | 0.6450 | 1.017 | 196 (134) | 52/85 | **0.3396** |

**Decomposition.**
- ΔF (champion − C0) = +0.2585. The paging part (C0+P − C0) is **+0.2132, 82.5%**, and the detector part (champion − C0+P) is **+0.0453, 17.5%**.
- Precision splits almost identically (82.9% / 17.1%).
- **False pages per week go the other way.** C0+P is quieter than the champion (0.760 vs 1.017), so the detector swap gives back +0.26 false pages per week.

**My post-hoc paired bootstraps** (from `sealed_scores.json`; 2,000 draws, seed 42; reported, not gated):

| Contrast | ΔF | Δrecall | Δprecision | Δ false pages per week |
|---|---|---|---|---|
| C0+P − C0 | +0.213 [+0.132, +0.293] | −0.211 [−0.328, −0.106] | +0.257 [+0.171, +0.349] | −3.04 [−3.49, −2.56] |
| Champion − C0+P | +0.045 [**−0.037**, +0.125] | +0.049 [**−0.065**, +0.171] | +0.053 [**−0.043**, +0.143] | +0.26 [**−0.02**, +0.58] |

**DEV against SEALED.**
- On DEV, C0+P beat the champion: F 0.5585 vs 0.4714, recall 0.824 vs 0.682.
- On SEALED the order flips: 0.4201 vs 0.4654.
- The champion − C0+P interval spans zero on every metric, so neither ordering is established. Read the flip as noise around a small detector effect, not as the detector "winning on sealed".
- Copy may say "**the causal paging layer carries most of the gain; the new detector's extra contribution is not distinguishable from zero**".
- Copy may not say "the new detector improves range-F1".
- C0+P was a pre-registered diagnostic, not a candidate. It cannot be promoted after the read.

### 3.2 NAB official v2, variant (a): headline-eligible, frozen pages

| Arm | Standard | Reward low FP | Reward low FN | TP rows | FP rows |
|---|---:|---:|---:|---:|---:|
| **Champion** | **48.46** | **40.13** | 52.70 | 62 | 134 |
| C0 | 38.98 | 1.90 | 52.65 | 86 | 592 |
| B-IF | 47.45 | 21.20 | 58.30 | 81 | 418 |
| B-SN | 36.70 | −3.49 | 52.31 | 103 | 645 |

- The sanity gates hold for both variants: null 0.0 and perfect 100.0 on all three profiles.
- **Reading.** Variant (a) scores the pages themselves at a fixed threshold of 1.0. The NAB scorer charges every false page (`A_FP`) and credits the first page in each window.
  - **Standard and low-FP:** the champion's 458 fewer false pages dominate, giving +9.5 and +38.2 over C0.
  - **Low-FN:** a missed window costs twice as much. The champion's 24 fewer detected-window rows cancel the false-page saving, giving 52.70 vs 52.65, effectively a tie.
  - **B-IF has the best low-FN score (58.30).** Copy must not imply the champion leads on every profile.
- **Not comparable with the scoreboard.** Variant (a) covers 46 series, pages from a DEV-frozen paging rule, and NAB-native probation. The published scoreboard covers 58 series with per-detector optimized thresholds. It is "not a scoreboard entry", and copy keeps saying so.

### 3.3 Variant (b): why the champion collapses to 0.00 / 0.00 / 19.40

**What variant (b) does** (`nab_v2_sealed._causal_14d_ecdf_scores` and `_score_nab_variant`):
- Takes each arm's raw stream score `s_t` on all 58 series.
- Maps it to a midrank ECDF against the past 14 days of scores, refreshed hourly.
- Lets NAB's `optimize_threshold` pick a threshold per profile.
- **It applies no paging and no deduplication.** NAB counts every row at or above the threshold as a detection: the first row in a window earns the TP credit, and every row outside a window is a sigmoid-weighted FP.

**What the artifact shows:**
- **Standard and low-FP:** the optimizer chose `threshold = 1.1`. That is above the ECDF's maximum of 1.0, so the champion **never fires**: TP 0, FP 0, raw = null raw = −116. The normalised score is exactly 0.00, meaning the null detector beat every threshold the champion's scores allow.
- **Low-FN:** a missed window costs −2, so firing pays. The optimizer chose 1.0, giving 1,408 TP rows and 1,243 FP rows, raw −164.5, score 19.40.
- For comparison, C0 at 0.99854 gives 762 TP and 608 FP rows (standard 35.04). B-IF at 1.0 gives 444 TP and 313 FP rows (standard 42.98).

**Mechanism, from my DEV-only probe (12 DEV series; no sealed access):**
- An ECDF value of exactly 1.0 means the score strictly exceeds every score of the past 14 days.
- On DEV, the champion's raw SubIF score sets a new 14-day maximum on **687 rows in 180 runs**. C0 does so on 345 rows in 118 runs, and B-IF on 317 rows in 104 runs.
- The share of those rows outside windows is the same for the champion and C0 (53.7% vs 53.9%).
- So the champion is not worse at placing its extremes. It produces **about twice as many top-bucket rows**, with longer runs (3.8 vs 2.9 rows per run): a subsequence window that overlaps an event keeps setting new maxima as it slides.
- Without deduplication, each of those rows is a separate NAB detection. With a midrank ECDF there is no finer threshold above 1.0 to trade into, so for standard and low-FP the best option is never firing.
- On the sealed corpus the same pattern appears at 58-series scale: 2,651 top-bucket rows for the champion vs 1,370 for C0 at its optimum.
- This also explains the gap between (a) and (b): P2 persistence, the P3 severity floor and P4 cooldown are exactly the deduplication that turns those runs into a few pages.

**Truth-in-copy consequences:**
1. Variant (b) is **disclosed in `## Exact numbers` only**, with the sentence: "Under the scoreboard-style variant, which scores raw detector output against thresholds the scorer picks on the test series, without the paging layer, the champion scores 0.00 / 0.00 / 19.40. Its raw score hits its 14-day maximum about twice as often as C0's, and without paging every such reading counts as a separate detection."
2. Never put (b) in the headline, and never compare (b) with published scoreboard rows.
3. This is a second, independent piece of evidence that the gain lives in paging, not in the detector's raw score.

---

## 4. Phase D (TSB-AD-U-Eva, 327 non-NAB files) and the R11 audit

### 4.1 `tsbad_external.json`

| Check | Value | Result |
|---|---|---|
| Files / failures | 327 / **0** (`failures: []`; every per-file `failed = false` for both arms) | ✔ |
| Manifest | 327 files, 23 `_NAB_` excluded, file list sha `6f4e1d4d…` at `303dffbf…`, zip 72,900,868 B, sha `0c47020d…` | ✔ |
| Full-series mean VUS-PR | champion **0.3335**, C0 **0.3748** | ✔ = EXEC |
| Paired Δ (2,000, seed 42) | **−0.0413 [−0.0661, −0.0161]** | ✔ = EXEC (recomputed from `per_file`) |
| Scored-span sensitivity | 0.3495 vs 0.3892, Δ −0.0397 [−0.0657, −0.0144], **n = 326** | ✔ |
| Per-dataset means (22) | match the EXEC-S4b table | ✔ |

- **Why n = 326.** `277_NEK_id_1_WebService_tr_500_1st_17.csv` has its only anomaly at row 17, inside the 500-row training prefix. The scored span therefore has no positive label, and VUS-PR is `None` for both arms.
- **This file also flags a property of the full-series metric.** The full-series view mirrors upstream and includes in-sample scores on the training prefix. On that file the champion's full-series VUS-PR is 0.829 against C0's 0.186, and all of it is earned on a training-prefix anomaly. The effect is tiny across 327 files, but the Protocol must state that full-series VUS-PR includes in-sample prefix scores (upstream convention), with the scored-span value as the causal sensitivity.

### 4.2 Per-dataset reading and the point-vs-subsequence split

- **The champion wins on 9 of 22 datasets:** Exathlon +0.253, Daphnet +0.157 (n = 1), NEK +0.147, OPPORTUNITY +0.117, Stock +0.067, LTDB +0.057, TAO +0.040, MITDB +0.031, SWaT +0.007.
- **It loses on 13:** SMD −0.218, CATSv2 −0.209 (n = 1), SMAP −0.195, YAHOO −0.185, WSD −0.159, SED −0.138, IOPS −0.128, MSL −0.123, TODS −0.054, SVDB −0.048, UCR −0.039, Power −0.038 (n = 1), MGAB −0.005.

**Descriptive stratification by label-segment length** (post hoc, review-only; I read the labels from the downloaded files):

| Stratum (segment lengths) | n | Champion | C0 | Δ [95% CI] |
|---|---:|---:|---:|---|
| Point only (every anomaly segment is 1 row; 24 of 28 are YAHOO) | 28 | 0.060 | 0.269 | **−0.210 [−0.343, −0.095]** |
| Short (max segment 2–10 rows) | 24 | 0.492 | 0.506 | −0.014 [−0.064, +0.029] |
| Subsequence (max segment > 10 rows) | 275 | 0.347 | 0.374 | −0.027 [−0.053, +0.001] |

- Point-anomaly files contribute about 43% of the overall deficit (28/327 × −0.210 ≈ −0.018 of −0.041). That fits the design: a subsequence window smears a one-row spike.
- On subsequence files the deficit is small, and its CI touches zero. **Even on its home ground, SubIF does not beat C0.**
- **This stratification is not copy-eligible.** `nab_v2_report` must not load labels, and the split was not pre-registered. Copy may name the per-dataset losses that are in the artifact, for example "largest losses on SMD, SMAP, YAHOO and WSD; largest gains on Exathlon, NEK and OPPORTUNITY". Copy may not quote the stratum numbers.

### 4.3 R11 citations, re-fetched online 2026-12-17 (this review)

| Claim in `EXEC-S4b.md` | Re-check | Result |
|---|---|---|
| Leaderboard page `https://thedatumorg.github.io/TSB-AD/`, "Last updated: October 20, 2026" | The date is on the parent page, under the leaderboard heading. The iframe table (`…/static/leaderboard/TSB-AD-U.html`) has no date | ✔. Cite the parent page for the date |
| VUS-PR rows: Sub-PCA 0.42 (#1), KShapeAD 0.40 (#2), MatrixProfile 0.35, IForest 0.30, Sub-LOF 0.25, Sub-OCSVM 0.23, Sub-IForest 0.22, LOF 0.17 | All values match. In table order (32 methods) the ranks are 1, 2, 10, 16, 24, 28, 29, 31. Third place is a 0.39 three-way tie (POLY, Series2Graph, MOMENT (FT)) | ✔ |
| "Leaderboard averages the full 350-file Eva split" | **Not stated on the page.** The page says "Methods are ranked by average VUS-PR across the TSB-AD benchmark". The 350/23/327 counts come from `TSB-AD-U-Eva.csv` at `303dffbf…` (our manifest) | ⚠ Reword (below) |
| NAB README `numenta/NAB@ea702d75…/README.md`: ARTime 74.9/65.1/80.4; Numenta HTM **70.5–69.7 / 62.6–61.7 / 75.2–74.2**; RCF 51.7/38.4/59.7; Twitter ADVec 47.1/33.6/53.5; Windowed Gaussian 39.6/20.9/47.4 | All match the main Scoreboard table. The HTM range is "runs using different random seeds", "from NuPIC version 1.0" | ✔ |
| "Earlier v1 copy quoted 70.1 / 63.1 / 74.3" | **That value is real, but it is a different row:** "Numenta HTM using NuPIC v0.5.6" in the README's *Additional Scores* (NAB v1.0) table. v1 copy was not wrong, only out of date | Copy cites the main-table range and, if 70.1 is kept anywhere, labels it "NuPIC v0.5.6, Additional Scores" |

**Phase D copy caveat** (replaces the EXEC-S4b wording):

> The published TSB-AD-U leaderboard ranks methods by average VUS-PR over the benchmark's evaluation set, which includes 23 NAB files that this check excludes, and its methods are configured for that benchmark. This check runs two NAB-selected streaming detectors, frozen and unchanged, on the 327 non-NAB files. The comparison is indicative only, not a leaderboard entry.

Copy may set 0.3335 and 0.3748 beside the published band (for example "between IForest at 0.30 and MatrixProfile at 0.35"). Copy may not claim a rank.

---

## 5. S6 truth-in-copy and implementation plan

### 5.1 Framing rules (binding)

1. **Label.** The outcome is "**mixed**": the operational gates G2, G3 and G6 pass, and the non-inferiority gates G4 and G5 fail.
   - Copy never uses "improvement" as an unqualified claim.
   - Copy never uses a bare "negative result". Brief §5 reserves that term for a G2 or G3 failure, so it would understate a result whose primary gate passed.
   - `sealed_verdict.json → headline_claim = "negative_result"` stays untouched as the machine field. `headline.json` adds the copy label (§5.3).
2. **What may be claimed, against C0 (a causal port of the v1 ensemble) on 46 series scored once:**
   - higher budgeted range-F1;
   - fewer false pages;
   - higher range precision, above the random floor.
   Each claim comes with its number and CI from the verdict.
3. **What must be said in the same breath** (background and results):
   - recall fell and non-inferiority failed;
   - ranking quality is unchanged;
   - the external non-NAB check favours C0.
4. **Attribution.** The gain is attributed to **causal P1–P4 paging** (about four-fifths of ΔF). The detector's extra contribution "is not distinguishable from zero".
   - Forbidden phrasings: "better detector", "the new detector improves…", "subsequence detectors beat point-wise detectors", "state of the art", "beats NAB", "ranks on TSB-AD".
5. **NAB official.** Variant (a) is quoted only as "official NAB scorer on frozen pages, 46 sealed series, not a scoreboard entry". Variant (b) is quoted only in Exact numbers, with the §3.3 sentence. No arithmetic comparison with HTM, ARTime or any scoreboard row; they can be cited as context with URL and fetch date.
6. **History.** v1 numbers are true about v1 under the v1 protocol. They describe a superseded protocol whose detector was chosen on test spans and which had three causality defects: RC8 batch-relative ranks, RC9 argmax firing, RC10 `>=` ties. They leave the main thread (§5.2).
7. **Required disclosures** (Protocol, and Limits where marked L):
   - R-S3-1: date 2026-12-17, reason (selection did not reflect G5), and the fact that the reviewer knew the likely winner before issuing it;
   - DEV runs: 4 started, 3 completed (run 1 crashed on duplicate timestamps); 291 configs per run;
   - run 3 exceeded the RSS cap at `--n-jobs 8` and was rerun at `--n-jobs 4`;
   - B1, the duplicate-timestamp causality fix;
   - B2, the C0 LOF leave-self-out fix, which **favours C0**;
   - R12 flags empty, waiver unused;
   - CV optimism +0.026; fold winners `c2c_subif_q4` ×3 and `c1if_k5` ×1 (L: selection is unstable across folds);
   - one sealed read and one Phase D read, 0 re-reads;
   - cadence treated as known metadata (§1.6 of the S3 review);
   - the `machine_temperature` repeated hour interleaved by the stable sort;
   - the C2b matrix-profile invariance finding;
   - the §R.5 pre-sealed forecast and its outcome (§2.3 above);
   - variant (b) is test-tuned;
   - Phase D full-series VUS-PR includes in-sample prefix scores (§4.1).

### 5.2 v1 claims: what retires and where it goes

| v1 claim (current copy) | Disposition |
|---|---|
| short_version: "1,609 alerts … 80 pages … 66 pages to 35 at equal recall (0.604) … 51.45" | **Retire from short_version** and from the root README, docs index and docs blockquote rows. Move to Development history |
| background/results: 1,609 → 258 → 80 pages; 66 → 35 at 0.604; range-F1 0.388 → 0.533 [+0.009, +0.291]; 19 of 35 pages outside | `## Exact numbers` → "Development history: v1 protocol (12 series, 70/30 split, archived)". The docs page goes under `## Development history`. Archive paths go in the table |
| 0.527 range precision [0.230, 0.811]; pointwise PR-AUC 0.527; random 0.082 / recall 0.885; range-PR area 0.804 | Development history. `_m03` keeps guarding them at archive paths (§5.4.8) |
| Official NAB 51.45 / 49.81 / 62.46 (9 partial series) | Development history, with "9 partial series, test-span thresholds" kept. Superseded by v2 variant (a) |
| VUS-PR 0.575 / 0.559 / 0.363, +0.212 [+0.162, +0.257], +0.016 [−0.031, +0.054] | Development history |
| Tuning and refinement ledger (66 → 33, +0.081, fusion 14/17, calibration 2,546) | Development history. These stay true v1 negative results |
| Lesson "Average ranks, not raw scores … halved paged volume" | **Retire as a lesson.** Replace with the honest form: "v1's rank average ranked each score against the whole test span, so it peeked at later rows. The causal port ranks against fit-window scores instead (RC8)." |
| Lesson "Enforce alert budgets as hard page caps" | **Keep, strengthened** with v2 evidence: C0's own scores under causal paging: F 0.207 → 0.420, false pages per week 3.80 → 0.76 |
| Lesson "Pair every recall claim with a random detector" | Keep. v2 G6 random band p97.5 0.179 vs 0.434 |
| Synthetic track and NSL-KDD probe | Unchanged and still true (brief non-goal). Keep one compact `[[CONTROL]]` bullet in `data`. Move the remaining synthetic numbers to Exact numbers, where they already are |
| Limit "No external comparison" | **Replace** with the Phase D result and its caveat (§4.3) |
| Limit "Detector chosen on test spans" | **Replace** with "Detector chosen on 12 consumed series and scored once on 46; selection rule revised pre-sealed (R-S3-1)" |

### 5.3 `nab_v2_report.py` → `reports/nab_v2/headline.json` and figures

**Rules:**
- Read committed artifacts only: `sealed_verdict`, `sealed_scores`, `nab_official_v2`, `tsbad_external`, `champion_manifest`, `dev_selection`, `dev_baselines`, `dev_cv`, both manifests, and the archived v1 files.
- Never import `nab_corpus` loaders or read `data/`.
- Format every copy string with a single formatter: `f"{x:.{d}f}"`, sign `+` or U+2212.
- Copy and the headline checker use these strings verbatim.

```json
{
  "schema_version": 1, "protocol_id": "nab_v2", "generated_by": "nab-v2-report",
  "sources": {"<repo-relative path>": "<sha256>"},
  "verdict": {
    "all_pass": false, "headline_claim_machine": "negative_result",
    "copy_label": "mixed", "improvement_claim": false,
    "gates": {"G1": {"pass": true}, "G2": {"pass": true, "champion": "0.465", "comparator": "0.207", "delta": "+0.259", "ci95": ["+0.167", "+0.351"]},
              "G3": {"pass": true, "champion": "1.02", "comparator": "3.80", "delta": "−2.78", "ci95": ["−3.18", "−2.36"]},
              "G4": {"pass": false, "champion": "0.645", "comparator": "0.807", "delta": "−0.163", "ci95": ["−0.294", "−0.031"], "margin": "−0.05"},
              "G5": {"pass": false, "champion": "0.340", "comparator": "0.324", "delta": "+0.016", "ci95": ["−0.029", "+0.064"], "margin": "−0.02"},
              "G6": {"pass": true, "champion": "0.434", "random_p97_5": "0.179", "random_mean": "0.046"}}
  },
  "counts": {"series_sealed": 46, "series_with_windows": 40, "windows": 85,
             "pages": {"champion": 196, "c0_with_champion_paging": 184, "c0_v1port": 678},
             "false_pages": {"champion": 134, "c0_with_champion_paging": 124, "c0_v1port": 592},
             "windows_detected": {"champion": 52, "c0_with_champion_paging": 51, "c0_v1port": 68},
             "outside_share_pct": {"champion": "68.4", "c0_v1port": "87.3"}},
  "decomposition": {
    "c0_with_champion_paging": {"F": "0.420", "precision": "0.381", "recall": "0.596", "fp_per_week": "0.76"},
    "paging_share_of_delta_F_pct": "82",
    "post_hoc_paired_bootstrap": {"note": "post hoc, reported not gated; 2,000 draws, seed 42, from sealed_scores.json",
      "champion_minus_c0p": {"F": {"delta": "+0.045", "ci95": ["−0.037", "+0.125"]}, "recall": {}, "precision": {}, "fp_per_week": {}},
      "c0p_minus_c0": {"F": {"delta": "+0.213", "ci95": ["+0.132", "+0.293"]}, "recall": {}, "precision": {}, "fp_per_week": {}}},
    "dev_contrast": {"champion_F": "0.471", "c0p_F": "0.559", "c0_F": "0.174"}
  },
  "sensitivity": {"vus_median_delta": "−0.020", "vus_series_up_down": [18, 22], "recall_series_down_up_tie": [15, 5, 20],
                  "window_recall": {"delta": "−0.188", "ci95": ["−0.306", "−0.071"]}},
  "per_family": {"<family>": {"<arm>": {"F": "…", "recall": "…", "fp_per_week": "…", "pages": 0, "false_pages": 0, "detected": 0, "windows": 0}}},
  "nab_official_v2": {"a": {"<arm>": ["48.46", "40.13", "52.70"]}, "b": {"<arm>": ["0.00", "0.00", "19.40"]}},
  "phase_d": {"n_files": 327, "failures": 0, "champion": "0.3335", "c0": "0.3748", "delta": "−0.041", "ci95": ["−0.066", "−0.016"],
              "scored_span": {"n_files": 326, "delta": "−0.040", "ci95": ["−0.066", "−0.014"]},
              "per_dataset": {"<dataset>": {"n": 0, "delta": "…"}}},
  "disclosures": {"configs_per_run": 291, "dev_runs_started": 4, "dev_runs_completed": 3, "rule_revision": "R-S3-1",
                  "cv_optimism": "+0.026", "sealed_reads": 1, "phase_d_reads": 1, "scoring_core_sha256": "60eeb850…"},
  "previous_runs": {"nab_v1": {"source_dir": "reports/archive/nab_v1",
                    "values": {"raw_alerts": {"value": "1,609", "source": "reports/archive/nab_v1/nab_metrics.json → overall.alerts_fired"}}}}
}
```

**Notes on the schema:**
- The post-hoc intervals reuse `nab_vus.paired_series_bootstrap`, by import only, with no edit.
- Run `nab_vus.paired_series_bootstrap` on the stored per-series rows. If that function's resampler differs from my probe, `headline.json` is the source of truth, and S7 checks it against the numbers above to ±0.002.
- `external_references` (HTM range, TSB-AD rows) is **not** in `headline.json`. Those are cited constants: they live in copy with URL and fetch date, and in `EXEC-S6.md`.

**Figures** (Plotly JSON, axis titles required by `check_figure_axes.py`):

1. **`reports/figures/nab_v2_gates.json`**: two-panel forest plot.
   - Left panel, unitless: rows G2 range-F1, G4 range recall and G5 VUS-PR; markers at Δ with 95% CI whiskers.
   - Right panel: G3 Δ false pages per series-week.
   - Vertical line at 0 on both panels; dashed margin ticks at −0.05 (G4 row) and −0.02 (G5 row).
   - Marker colour by pass/fail. x titles "Champion − C0 (95% CI)" and "Champion − C0, false pages per series-week".
   - Caption: "Paired series bootstrap on 46 sealed NAB series (40 with windows), 2,000 resamples. Range-F1 and false pages clear zero; range recall misses its −0.05 non-inferiority margin and VUS-PR its −0.02 margin."
2. **`reports/figures/nab_v2_pages_by_family.json`**: grouped, stacked bars.
   - x: the 7 families; groups C0, C0+P and champion; stacks of pages inside windows (`pages − false_pages`) and outside (`false_pages`).
   - Source: `sealed_verdict.json → reported_not_gated.per_family`. y title "Pages on sealed series".
   - Caption totals: 678 (592 outside), 184 (124) and 196 (134). Name Tweets as the family where quieter paging costs the most windows (32, 26 and 21 of 33).
3. **Optional (owner decision, not required):** `nab_v2_tsbad_by_dataset.json`, a sorted per-dataset Δ VUS-PR bar chart for 22 datasets, with n labels and a line at the overall −0.041.

### 5.4 Surface-by-surface updates

**5.4.1 `story.yaml` (Storytelling v2; editorial gate §10 of the guide)**

**`short_version`** (278 characters; replace exactly):

> On 46 held-out NAB series scored once, causal paging cuts false pages from 3.80 to 1.02 per series-week and lifts range-F1 from 0.207 to 0.465 over a causal port of the old detector. Recall falls (0.807 to 0.645), so 2 of 6 pre-registered gates fail; no overall gain is claimed.

**`background`** (≤ 280 words, a hard lint cap):
- **Opening:** 2–3 plain sentences. The project builds a causal anomaly-detection and on-call paging pipeline for monitoring telemetry. It tests it on the Numenta Anomaly Benchmark with one held-out read.
- **Bullets:**
  - `[[DATA]]` 58 NAB series: 12 already used for development, 46 sealed by name before any v2 code existed and scored once.
  - `[[APPROACH]]` Seasonal, subsequence and level-shift detectors scored as a stream, plus four causal paging rules: rolling quantile, persistence, severity floor, cooldown.
  - `[[RESULT]]` The headline with full precision, **once**: "range-F1 **0.465** against **0.207** (paired Δ **+0.259**, 95% CI **+0.167 to +0.351**); false pages **1.02** against **3.80** per series-week".
  - `[[CAVEAT]]` "Range recall falls from 0.807 to 0.645 and ranking quality is unchanged, so two of six pre-registered gates fail. On 327 external benchmark series the old detector ranks better."
- **Diagram:** keep the `03-detection-pipeline` fence, with its spec rewritten (§5.4.9).
- **Card:** "**In plain terms:** On series nobody had looked at, the new paging rules cut false pages by about three-quarters, but they also miss more incidents. The gain comes from when to page, not from a better detector."

**`objectives`:**
- **Opening on the naive approach:** v1 picked its detector on the series it was scored on, and its ensemble ranked against the whole test span.
- **Contract bullets:**
  - split by name, committed first;
  - DEV-only selection over 291 configs with gate-aligned admissibility;
  - one guarded read;
  - G1–G6 with each margin and *why that margin*.
- **Target-vs-result table:** 6 rows, gate → target → sealed result → pass or fail. This table carries the full-precision gate values.
- Remove the stale `auto-03-anomaly-detection-1` fence (v1 labels).

**`data`:**
- 58 series, 116 windows. DEV is 12 series with 31 windows; SEALED is 46 series with 85 windows on 40 series. The 6 series without windows carry only false pages.
- NAB-native probation of at most 750 rows.
- **Real example:** the 12-row duplicate-timestamp block at `2014-03-09 03:00` on a DEV series (a US DST transition), which is why timestamps are non-decreasing rather than increasing.
- One `[[CONTROL]]` bullet: the synthetic stream and NSL-KDD are plumbing probes only.
- Remove the `auto-03-anomaly-detection-2` fence ("12 series / 16 of 17").

**`eda`** (findings that became decisions):
- Irregular cadence: TravelTime_387 has 909 off-cadence gaps in 2,499 intervals, so windows are defined in time.
- DST duplicates, leading to the B1 causality fix.
- v1-port paging under the full NAB span: DEV C0 F 0.174, about 3.6 false pages a week.
- One finding from the synthetic stream, kept short.
- Figure: `eda_signals_overview` may stay, captioned as the synthetic probe.

**`training`**, mechanisms in the §2 rhythm:
1. **Causal paging (P1–P4).**
   - Failure: a static 2% train quantile plus one-tick paging.
   - Fix: the four rules.
   - Example: `art_daily_no_noise` or a realTweets series from `sealed_scores.json`.
   - Evidence: C0's own scores, 0.207 → 0.420 F and 3.80 → 0.76 false pages per week.
   - Code excerpt (≤ 25 lines): the `page_stream` core from `paging.py` (rolling τ, strict `>`, persistence, severity-qualified episode, cooldown), introduced by one sentence and ending with a source link.
2. **Subsequence detector.**
   - Failure: row-wise features cannot see shapes.
   - Fix: SubIF on PAA(16) windows.
   - Evidence: its increment over C0+P is +0.045 with a CI spanning zero, stated honestly.
3. **Selection that respects the gates (R-S3-1).**
   - The first champion, `c1if_k3` (highest DEV F), failed the VUS analogue by −0.057.
   - Admissibility was added before the sealed read, and the disclosure is stated.
- **"What did not matter":**
  - matrix-profile C2b was invariant on DEV;
  - CUSUM;
  - the two highest-F configs, which were excluded.
- The figures list switches to `nab_v2_pages_by_family`. Drop `telemetry_flags`, `hpo_importance` and `nab_tune_surface` from this section. They stay on the docs page under Development history.

**`evaluation`** (threat model, one paragraph per threat):
1. **Peeking at the future.**
   - R10 bit-identity tests: 144 scorer cases and 75 paging cases.
   - Tell the failure that actually happened: the duplicate-timestamp leak.
2. **Selection overfit.** Seal by name, a hash-chained single read, and CV optimism of +0.026.
3. **Wide windows make recall cheap.** The 16-seed random band under the same paging.
4. **A handicapped comparator.** C0 is a causal port, and the LOF fix favours C0.
5. **One metric family.** The official NAB scorer (a) and the external TSB-AD check.

Then:
- Table: way the score could mislead | control | what it found.
- Remove the v1 rows.
- Figures: drop `pr_curves`, `range_pr` and `adaptive_stream` from this section.

**`results`:**
- **Direct answer:** "The sealed read split: paging works; the detector does not earn a claim."
- **Headline paragraph** (full precision, once): G2, G3 and G6 values with their CIs.
- **Behaviours, each with a real example:**
  - AWS: F 0.567 vs 0.239 at near-equal recall;
  - Tweets: 21 vs 32 of 33 windows;
  - KnownCause: the champion is worse, 1 of 5 windows.
- **The caveat stated once, fully:** G4 and G5 numbers; the median VUS Δ is negative; Phase D Δ −0.041 [−0.066, −0.016].
- **One sentence on official NAB (a),** with "not a scoreboard entry".
- **Cost:** 6.6 min sealed, 69 min Phase D, ≤ 3.2 GiB, CPU only.
- **Tables:**
  - the arms table from §3.1 (5 arms, including B-IF and B-SN);
  - the gates table.
- **Figures:** `nab_v2_gates`, plus `nab_v2_pages_by_family` if it is not used in `training`.
- **Remove** `metrics_keys` (synthetic ladder keys) from `results` and `objectives`, unless a gate requires them.
- **Card:** "**In plain terms:** Ship the paging rules and keep a person on the pager. This detector is not an upgrade, and on outside benchmarks the old one ranks anomalies better."

**`conclusions`:**
- **`## What I would reuse`:**
  - seal the test set by name before writing the code;
  - make selection admissible on every gate, not just the primary metric;
  - test causality with duplicate timestamps, not only strictly increasing ones;
  - never rank against the batch being scored;
  - forecast the sealed verdict before reading it.
- **`## Limits`:**
  1. Recall non-inferiority failed (G4 numbers), concentrated in Tweets. Paging trades incidents for quiet.
  2. Ranking unchanged; G5 failed (numbers, median −0.020).
  3. The detector's contribution is not established (+0.045 [−0.037, +0.125], post hoc).
  4. External check: TSB-AD-U-Eva, 327 files, favours C0. Point-anomaly datasets (Yahoo) lose most. Use the §4.3 caveat.
  5. KnownCause (n = 3) is worse than C0, and 27 false pages fall on 5 anomaly-free series.
  6. 68.4% of pages are still outside windows, against an aspirational 33%.
  7. The selection set is small (12 DEV series, 31 windows). Fold winners are unstable, and DEV had no Tweets, AdExchange or artificial series.
  8. Official NAB (a) is not a scoreboard entry; (b) is test-tuned. HTM is cited as context only, with the main-table range.
  9. Cadence is treated as known metadata.
  10. The synthetic track and NSL-KDD are probes, not transfer evidence; drift is untested on real data. Carry this over from v1, shortened.
  - Remove the bullets about "Detector chosen on test spans", "No external comparison" and "One refinement configuration". Their substance moves to Development history.
- **`## Exact numbers`:**
  - the v2 arms table, per-family table, NAB official (a) and (b) tables with the §3.3 sentence, the Phase D per-dataset table, and the sensitivity analyses;
  - then a sub-heading "**Development history: v1 protocol (archived, not comparable)**" with the current v1 tables kept intact (byte-identical rows) and archive paths, introduced by a warning sentence about different denominators.
- **`## Measured alternatives`:**
  - the DEV top configs and the admissible set (24 configs, 2 scorers);
  - `c1if_k3` and `c1if_k5` excluded on the VUS analogue;
  - B-IF and B-SN sealed rows; C0+P.
- **`## Protocol`:** all §5.1(7) disclosures, the source path of every quoted example, and the commit SHAs #1–#5.
- Remove the `auto-03-anomaly-detection-3` fence (v1 checklist), or replace it with a v2 checklist only if it can be fact-checked.
- **Card.**

**`roadmap`:**
- Keep the v1 items as `shipped`, retitled with "(v1)" where they quote v1 numbers.
- Add `shipped`: "Seal 46 NAB series and read them once" (G1–G6 computed in code), and "Causal P1–P4 paging" (false pages 3.80 → 1.02 per series-week).
- Add `next`: "Recover recall on short spikes" (P2 persistence costs Tweets windows; must be re-selected on a new DEV set, never on these 46 series).

**`key_concepts`:**
- Replace "Past-only splits", "Alert-budget stream" and "Rank-average ensemble" with: sealed set, causal paging (P1–P4), C0 causal port, non-inferiority margin, and VUS-PR.
- Keep "Event-aware range-F1".

**`figure_captions`:**
- Add captions for the new figures.
- Remove captions for figures that no longer appear in any section, unless a gate needs them.

**5.4.2 `docs/projects/03-anomaly-detection.md`**
- The blockquote's first line equals the new `short_version` word for word.
- The opening paragraphs retell `background` in "I", with no run codes.
- `## Key results`:
  - retitle "Key results: sealed NAB read (46 series, 85 windows)";
  - direct answer, then the gates table and the arms table.
  - **Before renaming any heading, grep for inbound anchors** (`check_docs.py`).
- `## Development history`:
  - opens with the warning sentence;
  - takes **every current v1 table row and every v1 figure line byte-identically**, under a lead-in naming the v1 protocol and the archive path;
  - keeps the existing synthetic, NSL and refinement bullets.
- `## Limits` makes the same claims as the story's Limits.
- `## Artifacts`: add `reports/nab_v2/*`, `manifests/*`, `headline.json` and the two new figures. Re-point the v1 artifact paths to `reports/archive/nab_v1/`.

**5.4.3 `README.md` (project)**
- Intro paragraph: 58 series, DEV/SEALED, causal streaming.
- `## Reproduce`:
  - add `nab-v2-seal`, `nab-v2-dev`, `nab-v2-sealed` (note: "refuses after the single read"), `nab-v2-tsbad` and `nab-v2-report`;
  - move v1 commands under "v1 (archived)", marking `nab`, `nab-sweep` and `nab-vus` as retired (§5.6).
- `## Results`: a new "NAB v2 sealed read" subsection with the gates table and the mixed framing.
- The current "NAB primary track" becomes "Development history (v1, archived)". It must keep `0.527`, `1,609`, `0.230`, `0.811`, `51.45`, `49.81` and `62.46` while `_m03` and `_m03_nab_official` list README as a surface.
- `## Limits`: mirror the story.

**5.4.4 `DESIGN.md`**
- Add `0.11.0 (2026-12-17)` to `## Changelog`, covering:
  - protocol v2 (58 series, DEV/SEALED by name, NAB probation, causal streaming);
  - candidates C1–C4 and P1–P4; R-S3-1; the B1 and B2 fixes;
  - the sealed verdict (G1–G3 and G6 pass, G4 and G5 fail);
  - Phase D; the v1 archive; the `SCORING_CORE` freeze.
- Add one pointer paragraph under `## Requirements`: "Current protocol: v2, see `collaboration/designs/20261217-03-anomaly-detection-v2/`; the Options/Pipeline sections below describe v1."
- Do not rewrite v1 sections.

**5.4.5 `portfolio.yaml`**
- `techniques`: IsolationForest, LOF, OneClassSVM, **subsequence IsolationForest**, **seasonal residual**, **matrix profile**, **CUSUM**, **causal paging**, Optuna, Polars. Drop "adaptive thresholds"; v1 rejected them, and P1 is better named by "causal paging".
- `data`: "NAB telemetry (58 series: 12 development, 46 sealed) + TSB-AD-U external check + seeded synthetic stream".
- `status` unchanged.

**5.4.6 `docs/data-registry/nab.md` and `data-registry/nab.md`** (currently identical; keep them byte-identical)
- 58 series, 116 windows; DEV/SEALED roles and counts from the split manifest.
- Commit pin `ea702d75cc22…` and labels sha `1e1fbc46…`.
- Snapshot date 2026-12-17; NAB-native probation.
- Replace the v1 "Headline results" sentence with a pointer to the v2 verdict.

**5.4.7 `data-registry/imports/nab.json`**
- Regenerate from `manifests/nab_v2_split.json` with a script, never by hand.
- 58 entries; URLs pinned to `…/numenta/NAB/ea702d75…/data/<family>/<name>.csv` (no longer `master`); the labels URL also pinned; `sha256` from the manifest.
- Add `"role": "dev" | "sealed"` only if nothing validates the shape. Nothing in `scripts/` or the apps reads this file today; I grepped.

**5.4.8 `scripts/check_headline_numbers.py`**
- `_m03` and `_m03_nab_official`: re-point to `projects/03-anomaly-detection/reports/archive/nab_v1/{nab_metrics,nab_official_score}.json`. Surfaces stay `["README.md", "story.yaml"]`, and both files keep these strings in Development history and Exact numbers.
- Add `_m03_v2`, reading only `reports/nab_v2/headline.json`. Return its preformatted strings, with no re-rounding in the checker:
  1. `"03-anomaly-detection"`, "v2 sealed G2/G3 headline": `0.465`, `0.207`, `+0.259`, `+0.167`, `+0.351`, `1.02`, `3.80`. Surfaces: `README.md`, `story.yaml`, and `//docs/projects/03-anomaly-detection.md`.
  2. "v2 sealed G4/G5 failures": `0.645`, `0.807`, `−0.294`, `−0.029`. Surfaces: `README.md`, `story.yaml`.
  3. "Phase D external check": `0.3335`, `0.3748`, `−0.066`, `−0.016`. Surfaces: `story.yaml`.
  4. "NAB official v2 (a)": `48.46`, `40.13`, `52.70`. Surfaces: `README.md`, `story.yaml`.
- U+2212 strings come straight from `headline.json`.
- `KNOWN_DRIFT` stays empty.

**5.4.9 Diagrams (`apps/showcase-web`)**
- `src/diagrams/detectionPipeline.ts` (hand-built, required by `diagramSpecs.test.ts`) currently labels a v1 pipeline: "12 labelled series", "Top-2% train threshold", "1,609 alerts", "Dedup + 24 h page cap". **Rewrite it in code before the story ships**, per guide §9:
  - NAB 58 series → DEV 12 / SEALED 46 (sealed by name);
  - causal streaming scorer (refit every 10%, fit-window ECDF);
  - P1 rolling 14-day quantile → P2 2-of-3 persistence → P3 severity floor → P4 12 h cooldown;
  - event-aware scoring with gates G1–G6;
  - synthetic stream → "plumbing probe".
  - Node detail text may only carry numbers that are in `headline.json`.
- `auto-03-anomaly-detection-{1,2,3}.ts` are v1. Drop their fences from the story (§5.4.1). Delete the generated files only if the generator or tests do not require them.
- The root `README.md` image `anomaly-timelines.png` (v1 IF alerts) stays. Its alt text is accurate for that image. Replacing it is an owner decision.

**5.4.10 Containment rows**
- Replace only the `short_version` text in the root `README.md` row; keep the `<br>Stack:` tail.
- Replace only the `short_version` text in the `docs/projects/index.md` row.
- **The `<br>Pinned:` tail for 03 is a v1 claim** ("16 of 17 … 1,609 alerts … 80 → 46"). Rewrite it as: "Pinned: one guarded read of 46 sealed NAB series; range-F1 and false-page gates pass, recall and VUS-PR non-inferiority fail; external TSB-AD-U check favours the earlier detector."
- This deviates from guide §8.9 ("keep the tail"), and it is required by truth in copy. Record it in `EXEC-S6.md`.

### 5.5 The four deferred S3 nits

| Nit | File | In `SCORING_CORE` or a frozen-stage dependency? | Ruling |
|---|---|---|---|
| Stale "strictly increasing" comment | `nab_stream.py:21` | **Yes** (core) | **Skip.** Editing it changes `scoring_core_sha256`. Record in `EXEC-S6.md` under "known, deliberately unfixed" |
| `g0.pass` checked by truthiness | `nab_v2_sealed.py:184` | A dependency of the frozen `nab_v2_sealed` stage, and the code that produced the verdict | **Skip.** The read is consumed, and a second read is refused by the read-log guard regardless. Keep the module byte-identical to the code at `84116d01` |
| `nab_sweep.py` missing from `nab_v2_dev` deps | `dvc.yaml` (frozen stage) | Frozen v2 stage | **Skip.** §7.3 requires the frozen v2 stages to stay unchanged. It is also harmless, because S6-A1 keeps `nab_sweep.py` byte-frozen |
| `grouped_cv` scores a fold with no admissible config as 0/0 | `nab_v2_select.py` | **Yes** (core) | **Skip.** It did not occur: `dev_cv.json → per_fold[*].n_admissible` = 35 and 36 on the folds I read, and all folds selected a config |

All four go in `EXEC-S6.md`'s "Deferred, not fixed (frozen code)" list, and in the archive README's caveats where relevant.

### 5.6 Handoff amendment S6-A1 (binding; replaces handoff S6 step 1, second bullet)

1. **`SCORING_CORE` is byte-frozen through S7.**
   - The S6 and S7 acceptance check: `scoring_core_sha256(project_root, get_config()) == "60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c"`.
   - No edits to `params.yaml`, `NabV2Config` defaults, or the v1 parameters inside the hash payload.
2. **Archive (R8).**
   - The owner runs the `git mv` exactly as in handoff S6 step 1.
   - Add `V1_ARCHIVE_SUBDIR: Final = "archive/nab_v1"` in `config.py` as a **module constant**, not a model field, so the hash payload is unchanged.
3. **Re-point non-core v1 modules only:** `nab_tune.py`, `nab_refinement.py`, `nab_official.py`, `nab_page_analysis.py`, `cli.py`, and their tests.
4. **Do not edit the core v1 writers** `nab.py` (`nab_metrics.json`), `nab_sweep.py` (`nab_sweep.json`) and `nab_vus.py` (`nab_vus_pr.json`). Instead:
   - in `cli.py`, the `nab`, `nab-sweep` and `nab-vus` commands exit with code 2 and the message "v1 protocol archived (R8): outputs in reports/archive/nab_v1/; writer modules are frozen scoring code";
   - update `tests/test_cli.py::…["nab"]` to assert that refusal;
   - library-level tests in `test_nab.py` keep calling the functions on `tmp_path` configs, unchanged.
5. **`dvc.yaml`.**
   - Point the v1 stages' outs at the archive paths and keep or set `frozen: true`.
   - Run `uv run dvc commit -f nab nab_sweep nab_tune nab_refine nab_official nab_page_analysis nab_vus`.
   - Leave `nab_v2_dev` and `nab_v2_sealed` untouched.
6. **`reports/archive/nab_v1/README.md`.** Cover:
   - the protocol id;
   - the superseding `reports/nab_v2/sealed_verdict.json`;
   - the v1 headline numbers with file paths;
   - the RC8–RC10 causality note;
   - "the `nab`, `nab-sweep` and `nab-vus` CLI writers are retired because their modules are frozen scoring code; the archived files are the record".
7. **`nab_v2_report`** imports `nab_vus.paired_series_bootstrap` read-only. It never imports `nab_corpus` loaders.

---

## Required changes (S6)

| Severity | Finding | Evidence | Required resolution |
|---|---|---|---|
| blocker | The handoff's S6 archive step would edit `nab.py`, `nab_sweep.py` and `nab_vus.py`, all in `SCORING_CORE` | `nab_v2_select.SCORING_CORE`; `nab.py:689`, `nab_sweep.py:350`, `nab_vus.py:50` | Apply S6-A1 (§5.6). Check that the sha is unchanged |
| blocker | All public copy states v1 as the current headline, including the docs-index `Pinned:` tail and the background diagram spec | `story.yaml`, `README.md`, `docs/projects/03-…md`, `docs/projects/index.md:15`, `detectionPipeline.ts` | §5.2 and §5.4, with the framing of §5.1 |
| major | The story must not present `headline_claim = "negative_result"` or any improvement claim as the label | §5.1 | `headline.json.copy_label = "mixed"`; the per-gate copy |
| major | Copy must use formatter output (C0 recall `0.807`, not `0.808`) | §2.1 | Single formatter in `nab_v2_report`; the checker reads its strings |
| major | The R11 caveat says the leaderboard "averages the full 350-file Eva split" | The page does not say that (§4.3) | Use the §4.3 caveat text |
| minor | Variant (b) needs its mechanism sentence | §3.3 | Exact numbers only |
| minor | Phase D full-series VUS-PR includes in-sample prefix scores | §4.1 (`277_NEK`) | Protocol disclosure |

## Suggestions

| Suggestion | Reason | Owner decision needed |
|---|---|---|
| Optional `nab_v2_tsbad_by_dataset` figure | Shows the external check at a glance | yes |
| Regenerate the root README `anomaly-timelines.png` from v2 pages | The current image is v1 (still accurately captioned) | yes |
| A future wave: re-select P2 for short spikes on a **new** DEV set | G4 failure mechanism (Tweets) | yes (future work, not S6) |

## Verification checked

- [x] Scope matches the handoff. S4 and S4b followed §6 and §R.6; `--n-jobs 4` is the approved deviation.
- [x] Integrity: both chains verified with project code; 1 read each; commit order; core sha at HEAD; dvc.lock md5s; artifact shas.
- [x] Every EXEC-S4 and EXEC-S4b number traced to its artifact. Aggregates and G2–G5 CIs recomputed independently.
- [x] R11 re-fetched online (2026-12-17): the TSB-AD-U leaderboard and parent page, and the NAB README at `ea702d75`.
- [n/a] Public copy: unchanged until S6.
- [ ] Gates: I re-ran no test, lint or build. Nothing outside `reports/nab_v2` changed since the S3 re-check, except the S4b code covered by its own commit.

## Closure

- **Verdict: PROCEED TO S6**, as a mixed-outcome story. Never back to S4.
- **S6 checklist (Kimi, after the owner's `git mv`):**
  1. [ ] S6-A1: archive and re-point non-core modules; CLI refusal for the three core writers; dvc outs and commit; archive README.
  2. [ ] `nab-v2-report` writes `headline.json` and the 2 figures, per §5.3 (single formatter, post-hoc block labelled).
  3. [ ] `check_headline_numbers.py`: re-point `_m03*`, add `_m03_v2` (§5.4.8).
  4. [ ] `story.yaml` rewritten per §5.1, §5.2 and §5.4.1. Truth ledger (guide §10.2) with a disposition for every v1 token, in `EXEC-S6.md`.
  5. [ ] Docs page, project README, DESIGN, portfolio, both data-registry pages and `imports/nab.json` (generated), root README and docs-index rows (§5.4.2–§5.4.7, §5.4.10).
  6. [ ] Rewrite `detectionPipeline.ts`; drop the stale `auto-03-*` fences (§5.4.9).
  7. [ ] R11 citations in `EXEC-S6.md` with URLs and fetch dates (§4.3 wording).
  8. [ ] The four nits recorded as deferred (§5.5).
  9. [ ] All §7.3 gates green.
  10. [ ] `scoring_core_sha256` unchanged.
  11. [ ] `dvc status`: no changed outputs; frozen v2 stages unchanged.
  12. [ ] `EXEC-S6.md` with the full gate outputs. No git mutations by the executor; no model trailers.
- **Remaining risks:**
  - The editorial pressure to call the result "an improvement" because the primary gate passed. §5.1 forbids it.
  - The background word cap (280) is tight for the required caveat bullet.
  - The docs page must keep the v1 tables byte-identical while their file paths change. Only the paths in the Artifacts list change, never the table rows.
- **Sealed status at the end of this review:** `sealed_read_log.json` and `tsbad_read_log.json` each hold exactly one read. Neither command was run.
