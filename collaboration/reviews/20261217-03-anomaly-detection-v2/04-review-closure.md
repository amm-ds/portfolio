# Review response: 03-anomaly-detection v2, S7 closure review

Date: 2026-12-17
Reviewer: Claude Code (Opus 5.5), designer and reviewer of record (`01-design-brief.md`, `03-implementation-handoff.md`, `04-review-dev.md`, `04-review-results.md`)
Implementation: working tree on `main` @ `41444706`, with the uncommitted S6 changes and `collaboration/designs/20261217-03-anomaly-detection-v2/EXEC-S6.md`.
Review bar: `04-review-results.md` §5.1–§5.6 and its §Closure checklist.
Status: **S7 re-check done (see §S7 Re-check at the end). B-1, B-2, M-1, M-2, m-1 to m-5, n-1 and n-2 are verified fixed. One new minor (m-6, a single token in `story.yaml`) remains. S7 closes on that fix under the pre-authorised check in §S7 Re-check.**
Original status: **CHANGES REQUIRED.** The fixes touch copy only: 2 blockers and 2 majors in `story.yaml`, plus minors. No code, artifact or frozen-file change is needed. After the fixes, a narrow re-check (§7) closes S7.

Constraints I kept during this review:
- I did not run `nab-v2-sealed` or `nab-v2-tsbad`. Nothing I ran reads `data/nab` or `data/tsbad`. I did not touch `reports/nab_v2/*_read_log.json`.
- I made no git mutations. I edited no file except this one.
- Every Python check ran under `nice` with `OMP/OPENBLAS/MKL/VECLIB/POLARS` threads set to 1. I did not run the full project-03 suite, the web build or mypy (EXEC-S6 §7 records them). I ran only the light gates and 49 targeted tests (§6).
- My probe scripts are in the session scratchpad, not in the repository.

---

## Verdict

**Code, artifacts and integrity pass. Two public tables in `story.yaml` → `## Exact numbers` carry wrong numbers.**

What passes:
- S6-A1 compliance is exact. The `SCORING_CORE` sha is unchanged, the frozen files are byte-identical, the CLI refuses correctly, DVC is re-pointed without touching the v2 stages, and the archive README covers all 5 items.
- `nab_v2_report.py` and `headline.json` are correct and reproducible. An in-memory rebuild equals the file on disk, and all 21 source shas match. The post-hoc bootstraps equal §3.1 exactly.
- `check_headline_numbers.py` is correct and exits 0.
- The short_version, framing, gate tables, Limits, the §3.3 sentence and the §4.3 caveat all comply.

What blocks closure:
- **B-1.** The Phase D per-dataset table in `story.yaml` misstates n and both means on 8 of its 22 rows. The n column sums to 344, but there are 327 files.
- **B-2.** The variant (b) official NAB table in `story.yaml` misstates three of its scores.
- `check_headline_numbers.py` does not guard either table, and `EXEC-S6.md` does not claim to have checked them, so neither was caught.
- Both are truth-in-copy failures on a public surface, so S7 cannot close until they are fixed.

Two majors describe mechanisms that no artifact supports:
- **M-1.** The matrix-profile (C2b) "invariance" finding is misread as "flat scores" and "invariant across DEV".
- **M-2.** The CUSUM "What did not matter" bullet invents a failure mechanism.

---

## 1. S6-A1 and frozen-code integrity

| Check | Evidence (this review) | Result |
|---|---|---|
| `scoring_core_sha256(PROJECT_ROOT, get_config())` (`get_config` from `cli.py`) | `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c` | ✔ equal |
| Zero diff in `SCORING_CORE` (`nab_corpus`, `nab_stream`, `ts_detectors`, `paging`, `nab_v2_metrics`, `nab_v2_select`, `nab`, `model`, `nab_sweep`, `range_pr`, `nab_vus`), `params.yaml`, `nab_v2_sealed.py`, `nab_v2_tsbad.py`, `manifests/`, `sealed_read_log.json`, `tsbad_read_log.json` | `git diff HEAD --stat` on the set is empty | ✔ |
| Frozen v2 stages | `dvc.yaml` hunks end at line 170 (`nab_vus` out); `nab_v2_dev` starts at 172. `dvc.lock` hunks end at 394; `nab_v2_sealed` starts at 395 | ✔ untouched |
| v1 stages | All 7 re-pointed to `reports/archive/nab_v1/…` and set `frozen: true`. Every out md5 is unchanged; only the dep hashes were refreshed by `dvc commit -f` | ✔ |
| 9 v1 JSONs moved | Staged as renames, 100% similarity, 0 insertions and 0 deletions (`git diff --cached -M`) | ✔ `git mv` |
| `reports/.gitignore` | The `!/nab_metrics.json` exception moved to `/archive/nab_v1/nab_metrics.json` | ✔ |
| `V1_ARCHIVE_SUBDIR` | `config.py:16`, `Final[str]` at module level. No `AnomalyConfig` field contains "archive", so the hash payload is unchanged | ✔ |
| Non-core re-pointing | `nab_tune`, `nab_refinement`, `nab_official`, `nab_page_analysis`, `cli` and their 4 test files | ✔ |
| CLI refusal | `uv run anomaly_detection {nab,nab-sweep,nab-vus}` → exit **2**. stderr carries exactly `v1 protocol archived (R8): outputs in reports/archive/nab_v1/; writer modules are frozen scoring code`. `test_cli.py::test_archived_v1_writer_commands_refuse` asserts the code and the text | ✔ |
| Archive README covers the 5 §5.6(6) items | protocol id ✔; superseding `sealed_verdict.json` ✔; v1 headline numbers with paths ✔; RC8–RC10 ✔; CLI retirement sentence ✔ | ✔ (two content slips, m-3) |
| `nab_v2_report` imports | AST: no `nab_corpus`. Runtime: `anomaly_detection.nab_corpus` is not in `sys.modules` after the import. `nab` is pulled in transitively through `nab_vus`, which is allowed | ✔ |
| 4 deferred S3 nits (§5.5) | All four are unfixed (the files are byte-frozen) and listed in `EXEC-S6.md` §5 and in the archive README caveats | ✔ |

**S6-A1: PASS.**

---

## 2. `nab_v2_report.py`, `headline.json` and figures (§5.3)

### 2.1 Module

- **Inputs.** It reads only committed JSON: 13 v2 and manifest files plus 8 archived v1 files, for 21 `sources`. It never touches `data/`.
- **Formatter.**
  - `fmt_num` does `round(x, d)` and then `f"{abs:.{d}f}"`, with U+2212 for negatives and `+` when signed. A rounded −0.000 is normalised to 0.
  - This is equivalent to the single formatter required by §5.3. Python's `round` and format-spec rounding are both correctly rounded on the binary value.
  - `0.8074999999999999` → `0.807` (tested).
- **Bootstrap.** `paired_series_bootstrap` is imported read-only. `nab_vus.py` is unchanged.
- **Verdict labels.** `_copy_label` returns `mixed` only when G2, G3 and G6 pass and `all_pass` is false. `improvement_claim` = `all_pass`.

### 2.2 `headline.json` against its sources

| Check | Result |
|---|---|
| Rebuild in memory (`build_headline(cfg)`) vs file on disk | **identical** |
| 21 `sources` sha256 vs files | 0 mismatches |
| G2–G5 strings vs `sealed_verdict.json` through an independent `f"{x:.{d}f}"` + U+2212 | 0 mismatches. G4 comparator `0.8074999…` → `0.807` |
| `copy_label` / `improvement_claim` / `headline_claim_machine` / `all_pass` | `mixed` / `false` / `negative_result` / `false` ✔ |
| ASCII hyphen-minus in any non-`sources` string value | none |
| Counts (46 / 40 / 85; pages 196 / 184 / 678; false 134 / 124 / 592; detected 52 / 51 / 68; outside 68.4 / 87.3) | ✔ |
| Post-hoc C0+P − C0: F +0.213 [+0.132, +0.293], recall −0.211 [−0.328, −0.106], precision +0.257 [+0.171, +0.349], FP/wk −3.04 [−3.49, −2.56] | **exactly** §3.1, Δ = 0.000 (within ±0.002) |
| Post-hoc Champion − C0+P: +0.045 [−0.037, +0.125], +0.049 [−0.065, +0.171], +0.053 [−0.043, +0.143], +0.26 [−0.02, +0.58] | **exactly** §3.1 |
| `paging_share_of_delta_F_pct` "82"; DEV contrast 0.471 / 0.559 / 0.174 | ✔ |
| Sensitivity: median VUS Δ −0.020; 18/22; 15/5/20; window recall −0.188 [−0.306, −0.071]; family-stratified [+0.167, +0.345] and [−3.10, −2.46] | ✔ (§2.2 of the S5 review) |
| `nab_official_v2` (a) and (b), all 4 arms × 3 profiles | ✔ vs `nab_official_v2.json` |
| Phase D: 327 / 0; 0.3335 / 0.3748; −0.041 [−0.066, −0.016]; span n = 326, −0.040 [−0.066, −0.014]; 22 datasets with n summing to 327 | ✔ |
| Disclosures: 291; 4 started / 3 completed; R-S3-1; +0.026; 1 / 1 reads; core sha | ✔ |

### 2.3 Figures

**`nab_v2_gates.json`:**
- The file on disk equals a rebuild from `sealed_verdict.json`, trace for trace.
- Two panels:
  - The left panel has G5, G4 and G2 on a categorical y axis, with raw Δ values and asymmetric CI whiskers.
  - It has dashed margin segments at −0.02 on the G5 row (index 0) and −0.05 on the G4 row (index 1), and a dotted zero line.
  - The right panel has G3 and its own zero line.
- Colours: pass `#34d399`, fail `#fb7185`.
- x titles: "Champion − C0 (95% CI)" and "Champion − C0, false pages per series-week". y title: "Pre-registered gate".
- The caption in `story.yaml` → `figure_captions.nab_v2_gates` is the §5.3 text verbatim.

**`nab_v2_pages_by_family.json`:**
- The file on disk equals a rebuild, trace for trace.
- 7 families × 3 arms. Each arm is drawn as an `offsetgroup`, with the outside segment stacked on the inside segment through `base`. That gives 6 traces.
- y title: "Pages on sealed series". x title: "NAB series family (46 sealed series)".
- The caption carries 678 (592), 184 (124) and 196 (134), and names Tweets as 32, 26 and 21 of 33. All of these match `per_family`.

**§5.3: PASS.**

---

## 3. `scripts/check_headline_numbers.py` (§5.4.8)

- `_m03` → `reports/archive/nab_v1/nab_metrics.json`, and `_m03_nab_official` → `reports/archive/nab_v1/nab_official_score.json`. Both keep the surfaces `README.md` and `story.yaml`. ✔
- The four `_m03_v2*` functions each `_load` only `reports/nab_v2/headline.json` and return its strings verbatim, with no `_fmt` or re-rounding. The values and surfaces are exactly §5.4.8 items 1–4, including `//docs/projects/03-anomaly-detection.md` for G2/G3. ✔
- Matching is a raw substring test (`value not in text`) with no hyphen normalisation, so the U+2212 strings are enforced as written. ✔
- `KNOWN_DRIFT: set[str] = set()`. ✔
- `uv run python scripts/check_headline_numbers.py --check` → `29 claims checked, 0 finding(s)`, `OK (no unknown drift)`, **exit 0**. ✔

**Gap (it is why B-1 and B-2 escaped):** no claim covers `phase_d.per_dataset` or `nab_official_v2.b` for arms other than the champion. See suggestion S-1.

---

## 4. Truth-in-copy and surface audit (§5.1, §5.2, §5.4)

### 4.1 Items that comply

| Item | Evidence | Result |
|---|---|---|
| `short_version` | Byte-equal to §5.4.1, **278** characters. The same text appears in the docs blockquote, the root README row, the docs index row and the `storyShort.ts` map (`check_short_copy` reports 42 surfaces single-sourced) | ✔ |
| Mixed framing | Every "improvement" on these surfaces is negated ("no overall improvement is claimed"). There is no bare "negative result" for v2; the only hit is the roadmap title "…detector-challenge negative result **(v1)**", the v1 refinement result, which is correctly scoped. None of "better detector" (except the prescribed negated card), "state of the art", "beats NAB", "ranks on" or "outperform" appears | ✔ |
| C0 recall | `0.807` everywhere. `0.808` appears only as B-IF recall (`0.8083`), which is correct | ✔ |
| Background | Matches the §5.4.1 skeleton. The headline appears once at full precision. The caveat bullet has all three parts (G4, ranking, external check). The card is verbatim. Lint: 0 errors; numeric-density warnings are advisory only | ✔ |
| Objectives | Naive-approach opening, 4 contract bullets, each margin with its reason, and a 6-row target-vs-result table. All stale `auto-03-*` fences are gone, and `metrics_keys` is gone | ✔ |
| Results | Direct answer verbatim. AWS, Tweets and KnownCause examples. Caveat stated once in full. Official (a) with "not a scoreboard entry". Cost. Arms and gates tables. Card verbatim | ✔ |
| Quoted per-series examples | `Twitter_volume_AAPL` C0 31 → C0+P 4 pages (3/4); `Twitter_volume_AMZN` 4/4 → 1/4; `art_daily_no_noise` 10 pages in 11.9 days (C0 12, C0+P 11); `rogue_agent_key_{hold,updown}` 0/2 and 0/2. All verified against `sealed_scores.json` | ✔ |
| Per-family exact table | All 7 rows × 5 metric groups equal `headline.json → per_family` (checked programmatically) | ✔ |
| Sensitivity paragraph | Wilcoxon p = 3.6e-5, 6.3e-9, 0.022 and 0.95, the medians and the counts match `sealed_verdict.json → reported_not_gated.wilcoxon` | ✔ |
| §3.3 variant (b) sentence | Byte-equal to §3.3 item 1, and in `## Exact numbers` only | ✔ |
| §4.3 Phase D caveat | Verbatim in story Limits (a citation parenthetical is inserted after "leaderboard"; acceptable) and in docs Limits. The published rows are context only, with no rank claim | ✔ |
| HTM | Main-table range `70.5–69.7 / 62.6–61.7 / 75.2–74.2` with URL and fetch date. The old `70.1` is not cited | ✔ |
| §5.1(7) disclosures | R-S3-1 date, reason and "knew the winner" ✔. 4 runs started / 3 completed / 291 ✔. Run 3 RSS rerun ✔ (`4,047.4 MiB` matches `EXEC-S2.md`). B1 ✔. B2 "favours C0" ✔. R12 ✔. CV +0.026 and 3 vs 1 (also in Limits) ✔. 1 + 1 reads, 0 re-reads ✔. Cadence ✔. `machine_temperature` ✔. C2b ✔ but misworded (M-1). Forecast ✔. (b) test-tuned ✔. In-sample prefix ✔ | ✔ except M-1 |
| DEV claims in Measured alternatives | `c1if_k3` F 0.503 / FP 0.472 / VUS 0.284; `c1if_k5` 0.492 / 0.504 / 0.303; floor 0.341 − 0.02 = 0.321; 24 admissible across {`c2c_subif_q4`, `c4_e2`}; rule text equals `selection_trace.admissibility_rule` | ✔ |
| Development history (story) | All 28 v1 rows in HEAD `conclusions` are byte-present, including all 18 in HEAD `## Exact numbers`. The 23 v1 rows that were missing came from HEAD `objectives`, `evaluation` and `results`, which §5.4.1 told the executor to retire | ✔ |
| Docs page | Blockquote = short_version. Key-results retitled; there are no inbound anchors to the old heading (grep and `check_docs` OK). 11/11 v1 table and PNG lines byte-identical. Limits mirror the story. Artifacts re-pointed | ✔ |
| Project README | v2 commands (`--prepare` and `--n-jobs` exist in `cli.py`). "v1 (archived)" with the 3 retired writers. Gates and arms tables. v1 history keeps `0.527`, `1,609`, `0.230`, `0.811`, `51.45`, `49.81` and `62.46`. Limits mirror the story | ✔ |
| DESIGN.md | `0.11.0 (2026-12-17)` covers every §5.4.4 item, and the pointer paragraph is under `## Requirements`. v1 sections are untouched | ✔ |
| `portfolio.yaml` | Techniques and data per §5.4.5. "adaptive thresholds" dropped. `status` unchanged | ✔ |
| Data registry | `data-registry` is a symlink to `docs/data-registry`, so the two pages are byte-identical by construction. 58 series, 116 windows, commit pin, labels sha, snapshot date, probation, and a pointer to the v2 verdict | ✔ |
| `imports/nab.json` | 58 entries. `role`, `sha256` and the pinned `ea702d75` URLs equal `manifests/nab_v2_split.json` for every entry (12 dev / 46 sealed). The labels URL is pinned | ✔ |
| Root README and docs index rows | Only the short_version text changed; the root `<br>Stack:` tail is kept. The docs-index `Pinned:` tail is the §5.4.10 text verbatim, and the deviation is recorded in `EXEC-S6.md` §6 | ✔ |
| `cardCopy.ts` | Does, Achieves and Tags are v2 and mixed. "4 of 6 gates pass" is correct (G1, G2, G3, G6) | ✔ |
| `detectionPipeline.ts` | Its result numbers (0.465, 0.207, 1.02, 3.80, 0.434, 0.179, 0.645, 0.807, 0.340, 0.324, 0.3335, 0.3748, 82%, 196/134, 678/592, 291) all appear in `headline.json`. Its structural counts do not (m-2) | ✔ / m-2 |
| `EXEC-S6.md` | Truth ledger, R11 citations, deferred nits, containment deviation and §7.3 gate outputs are all present. One count is inaccurate (m-5) | ✔ / m-5 |

### 4.2 Findings

**B-1. Phase D per-dataset table: wrong n and means (`story.yaml`, `## Exact numbers`, lines 218–241)**

The Δ column is correct on all 22 rows. On 8 rows, n and both means are wrong:

| Dataset | Story n / champion / C0 | `headline.json` (= `tsbad_external.json`) |
|---|---|---|
| Stock | 20 / 0.531 / 0.464 | **8 / 0.709 / 0.642** |
| TAO | 3 / 0.337 / 0.298 | **2 / 0.939 / 0.900** |
| SWaT | 2 / 0.180 / 0.173 | **1 / 0.139 / 0.132** |
| UCR | 81 / 0.219 / 0.258 | **70 / 0.046 / 0.085** |
| SVDB | 16 / 0.184 / 0.232 | **18 / 0.180 / 0.227** |
| TODS | 7 / 0.469 / 0.523 | **13 / 0.604 / 0.659** |
| WSD | 22 / 0.185 / 0.344 | **20 / 0.116 / 0.275** |
| YAHOO | 28 / 0.053 / 0.238 | **30 / 0.156 / 0.341** |

**Fix:** copy every row from `headline.json → phase_d.per_dataset` (n, champion, c0, delta), keeping the current sort order by Δ.

**B-2. Official NAB variant (b) table: three wrong scores (`story.yaml` lines 210 and 212)**

| Arm | Story (b) | `headline.json → nab_official_v2.b` |
|---|---|---|
| C0 | 35.04 / **21.84** / **45.67** | 35.04 / **17.55** / **45.77** |
| B-SN | **37.86** / 29.02 / 49.97 | **43.21** / 29.02 / 49.97 |

The champion row, the B-IF row and all four variant (a) rows are correct.

**Fix:** copy the rows from `headline.json`.

**M-1. C2b disclosure misstated (`story.yaml` lines 92 and 315)**

The story says:
- Training: "The streaming matrix-profile model produced flat scores on development series".
- Protocol: "Matrix-profile candidate `C2b` was invariant across DEV".

What the S3 review found (`04-review-dev.md` §2.4):
- The z-normalised discord has **the wrong invariance for NAB's amplitude-type anomalies**. z-normalisation discards amplitude and offset, and the profile is near-saturated, so discords do not stand out.
- On DEV: best F 0.125 (`c2b_mp_q2`) and 0.066 (`c2b_mp_q4`); VUS-PR 0.155–0.167, the lowest of any scorer.

"Flat scores" and "invariant across DEV" are not what the artifact or the review says.

**Fix.** Use wording such as:
- Training: "Matrix profile ranked worst: z-normalised discords ignore amplitude and offset, which is what most NAB anomalies change, so it reached range-F1 0.125 at best and the lowest VUS-PR on DEV (0.155–0.167)."
- Protocol: "C2b's z-normalised discord is amplitude-invariant, the wrong invariance for NAB's amplitude-type anomalies (`04-review-dev.md` §2.4)."

**M-2. CUSUM bullet invents a mechanism (`story.yaml` line 93)**

The story says: "Pure level-shift detectors missed cyclic and spike incidents across CloudWatch and traffic series." No artifact or review supports a per-family miss pattern for C3.

What the artifact supports (`dev_selection.json → aggregates`):
- `c3_cusum_k05` peaked at DEV F 0.390, and `c3_cusum_k10` at 0.423.
- Their VUS-PR was 0.282 and 0.295, both below the 0.321 admissibility floor.
- So C3 never entered the admissible set.

**Fix:** state that, or delete the bullet.

---

## 5. Minor findings and nits

| # | Severity | File | Finding | Fix |
|---|---|---|---|---|
| m-1 | minor | `story.yaml:58` | "four families — seasonal residuals, subsequence PCA and matrix profile, subsequence IsolationForest, and CUSUM" leaves out C4 (causal rank ensembles). C4-E2 is one of the two admissible scorers, and the README and DESIGN list it | "…seasonal residuals, subsequence detectors (PCA, matrix profile, IsolationForest), CUSUM, and causal rank ensembles" |
| m-2 | minor | `detectionPipeline.ts:3,16` | The header says `Facts: …/headline.json`, but node facts carry "58", "12 development", "31 windows" and "10%", which are not in `headline.json` (§5.4.9) | **Designer ruling:** structural split facts may come from the split manifest. Change the header to `Facts: reports/nab_v2/headline.json (results); manifests/nab_v2_split.json (split counts, probation, refit rule).` Result numbers stay headline-only |
| m-3 | minor | `reports/archive/nab_v1/README.md` table | (i) The row label "Alert-load reduction (IsolationForest + rolling)" goes with `1,609 → 258 → 80`, but that cell is IF + **rolling_residual** (IF + rolling is 1,864 → 66). (ii) The paired Δ range-F1 is printed `+0.145`, but `0.14553` formats to `+0.146`, as in every other surface | Relabel the row "IsolationForest + rolling_residual". Print `+0.146` |
| m-4 | minor | `story.yaml:318` | The Protocol source path for `TravelTime_387` (909 of 2,499) and the `2014-03-09 03:00` block cites `manifests/nab_v2_split.json` and `dev_run_log.json`. Neither file contains those facts; a grep hit in the manifest is a sha substring. §5.4.1 requires the source of every quoted example | Cite `01-design-brief.md` §1 (cadence table) and `04-review-dev.md` §1.3 (duplicate-block probe on the DEV CSVs) |
| m-5 | minor | `EXEC-S6.md` §3, §7 | It claims "33/33 v1 table rows preserved" for the story. I count 28/28 rows in HEAD `conclusions` (18/18 in HEAD `## Exact numbers`). The retired main-section rows are not mentioned | Correct the count and add an S7-fix addendum listing B-1, B-2, M-1, M-2 and m-1–m-4 with the re-run gate outputs |
| n-1 | nit | `story.yaml:66-78` | The excerpt merges `paging.py:211-212` into one tuple assignment, so it is not verbatim with the `L209-L220` link. The guide does not require verbatim; the semantics are identical | Optional: paste lines 209–220 verbatim |
| n-2 | nit | `story.yaml:163` | "pre-sealed forecasting exposed that the … development split lacked Twitter and AdExchange shapes". The gap was flagged before the read (handoff §11) and confirmed afterwards by the forecast's G4 miss | "comparing the pre-sealed forecast with the outcome showed…" |

---

## 6. Gates I re-ran (light, niced, single-threaded)

| Gate | Result |
|---|---|
| `gen_story_short.py --check` | `story short map is current` (exit 0) |
| `gen_static_registry.py --check` | `static registry is current` (exit 0) |
| `gen_route_manifest.py --check` | `route manifest is current (28 routes)` (exit 0) |
| `check_short_copy.py --check` | `42 surfaces across 14 stories` (exit 0) |
| `check_diagram_fences.py` | `45 fences, 77 registered specs, 0 unresolved` (exit 0) |
| `check_demo_contract.py` | `demo-contract: OK` (exit 0) |
| `check_docs.py` | `check-docs: OK` (exit 0) |
| `check_figure_axes.py` | `OK (166 figures; 1 over-wide window warning(s))`. The warning is project 04's `llm_cascade_comparison`, not 03 (exit 0) |
| `lint_story_language.py` | exit 0. Project 03 has 0 errors and two advisory numeric-density warnings (background 7.7, results 12.3) |
| `check_headline_numbers.py --check` | 29 claims, 0 findings (exit 0) |
| `pytest` on `test_nab_v2_report`, `test_cli`, `test_nab_official`, `test_nab_tune` and `test_nab_refinement` | **49 passed** |
| `ruff check` and `ruff format --check` (project 03 + checker) | clean |
| `scoring_core_sha256` | unchanged (§1) |

Not re-run, to protect the concurrent Project 14 job: the full project-03 suite (EXEC: 423 passed), mypy, web vitest/lint/build, mkdocs, and `dvc status`. I accept EXEC-S6 §7 for these: S6 changed no logic that they cover beyond what I re-ran, and the S7 fixes are copy-only.

---

## Required changes (S7 fix round)

| Severity | Finding | Evidence | Required resolution |
|---|---|---|---|
| blocker | B-1: Phase D per-dataset table has wrong n and means on 8 of 22 rows (n sums to 344) | §4.2 B-1 | Copy all 22 rows from `headline.json → phase_d.per_dataset` |
| blocker | B-2: Variant (b) table has wrong C0 low-FP and low-FN and wrong B-SN standard | §4.2 B-2 | Copy from `headline.json → nab_official_v2.b` |
| major | M-1: C2b "flat scores" and "invariant across DEV" | `04-review-dev.md` §2.4; `dev_selection.json` | Reword per §4.2 M-1 in Training and Protocol |
| major | M-2: CUSUM mechanism claim has no artifact behind it | `dev_selection.json → aggregates.c3_*` | Replace with the F and VUS-floor facts, or delete the bullet |
| minor | m-1 to m-5 | §5 | As listed in §5 |

Scope of the fix round:
- Files: `story.yaml`, `reports/archive/nab_v1/README.md`, the comment header of `detectionPipeline.ts`, and an `EXEC-S6.md` addendum.
- Out of bounds: no code, no artifact, no `headline.json` regeneration, no `dvc` command, and no touching of `SCORING_CORE`.
- The fixes do not change the short_version, so the generated maps (`storyShort.ts`, `staticRegistry.ts`, the route manifest) should not change. Re-run their `--check` anyway.

## Suggestions

| Suggestion | Reason | Owner decision needed |
|---|---|---|
| S-1: Add checker claims or a unit test that compare story `## Exact numbers` rows for `phase_d.per_dataset` and `nab_official_v2.b` (all arms) with `headline.json` | B-1 and B-2 were hand-typed tables that no gate covered. A guard stops the same drift on future edits | yes (it is a new gate; not required for S7) |
| S-2: Optional `nab_v2_tsbad_by_dataset` figure (carried over from S5) | The per-dataset story at a glance | yes |
| S-3: Regenerate the root README `anomaly-timelines.png` from v2 pages (carried over) | The image is v1, though accurately captioned | yes |

## Verification checked

- [x] S6-A1: core sha, frozen-file diffs, `git mv` renames, `V1_ARCHIVE_SUBDIR` as a module constant, non-core re-pointing, CLI exit 2 with the exact text, dvc v1-only hunks, archive README 5 items.
- [x] `nab_v2_report`: no `nab_corpus` (AST and runtime), single formatter, U+2212, reproducible headline, 21 source shas, gates and the full payload checked against sources, post-hoc intervals equal to §3.1.
- [x] Figures: on-disk JSON equals a rebuild; axis titles, layout and data values checked.
- [x] Checker: archive paths, verbatim `headline.json` strings, empty `KNOWN_DRIFT`, `--check` exit 0.
- [x] Surfaces: every file in the brief audited; short_version byte-equal at 278 characters; framing grep; C0 `0.807`; §5.1(7) disclosures; §3.3 and §4.3 text; v1 byte-identity (docs 11/11, story 28/28); `imports/nab.json` vs manifest; programmatic story-table checks (they found B-1 and B-2).
- [x] Light gates re-run (§6).
- [ ] Full project-03 suite, web build, mypy and mkdocs: not re-run (resource constraint); EXEC-S6 §7 accepted.

## Closure

- **Verdict: CHANGES REQUIRED.** 2 blockers and 2 majors, all in `story.yaml` copy; 5 minors and 2 nits.
- **Not ready** for the local S6+S7 commit or the owner's push and deploy until the fix round lands.
- **S7 re-check scope** (short, copy-only). I will:
  1. re-run my programmatic story-table comparison against `headline.json`;
  2. read the M-1, M-2 and m-1–m-4 wording;
  3. re-run `check_headline_numbers --check`, `lint_story_language`, `check_short_copy --check`, `gen_story_short --check`, `check_docs`, `check_diagram_fences`, the `diagramSpecs` vitest file and the `scoring_core_sha256` check.
  - If those pass, the verdict becomes **closed and verified**, and no further full-suite run is needed.
- **Remaining risk:** hand-typed tables. S-1 removes that risk.
- **Sealed status at the end of this review:** `sealed_read_log.json` and `tsbad_read_log.json` each still hold exactly one read (zero diff). Neither guarded command was run.

---

## S7 Re-check (fix round)

Date: 2026-12-17
Reviewer: Claude Code (Opus 5.5)
Scope: the "S7 re-check scope" in §Closure, plus m-5, n-1 and n-2. These were fixed in `story.yaml`, `reports/archive/nab_v1/README.md`, the `detectionPipeline.ts` comment header and `EXEC-S6.md` §8.

Constraints I kept:
- I did not run `nab-v2-sealed` or `nab-v2-tsbad`.
- `git diff HEAD` on `sealed_read_log.json` and `tsbad_read_log.json` is empty, so each still holds exactly one read.
- I made no git mutations and edited only this file.
- Every Python gate ran under `nice -n 10` with `OMP/OPENBLAS/MKL/VECLIB/POLARS` threads set to 1. vitest ran with `--maxWorkers=2`.

### R.1 Fix-round containment

- **Files changed after the closure review.** `find -newer 04-review-closure.md` over `projects/03-anomaly-detection`, `apps/showcase-web/src`, `scripts`, `docs` and `collaboration` returns exactly four files:
  - `story.yaml`
  - `reports/archive/nab_v1/README.md`
  - `detectionPipeline.ts`
  - `EXEC-S6.md`
- **Untouched.** No code, `headline.json`, DVC file, manifest or `SCORING_CORE` file changed. ✔
- **`scoring_core_sha256(PROJECT_ROOT, get_config())`** = `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c`. ✔ equal

### R.2 Programmatic table comparison (B-1, B-2)

I parsed the `## Exact numbers` section of `story.yaml` and compared it with `reports/nab_v2/headline.json`.

| Check | Result |
|---|---|
| Phase D per-dataset rows vs `phase_d.per_dataset` (n, champion, c0, Δ; string-equal) | **22/22** rows, 0 mismatches, no extra rows. `sum(n) = 327`. Sorted by Δ, descending ✔ |
| Official NAB v2 table vs `nab_official_v2.a` and `.b` (all 4 arms × 3 profiles × 2 variants; string-equal) | **4/4** rows, 0 mismatches. C0 (b) `35.04 / 17.55 / 45.77` and B-SN (b) `43.21 / 29.02 / 49.97` ✔ |
| ASCII hyphen-minus used as a numeric sign in those table rows | none (U+2212 throughout) ✔ |

**B-1: fixed. B-2: fixed.**

### R.3 Wording fixes

| # | Location | Verification | Result |
|---|---|---|---|
| M-1 | `story.yaml:93` (Training), `:316` (Protocol) | "flat scores" and "invariant across DEV" are gone (grep shows 0 hits). The new text matches `dev_selection.json`: best C2b F `0.1248` (`c2b_mp_q2`) → `0.125`; C2b VUS `0.1551` / `0.1666` → `0.155–0.167`, the two lowest scorer VUS values. The next lowest is `c1z_k3` at 0.2056. Protocol cites `04-review-dev.md` §2.4 | ✔ |
| M-2 | `story.yaml:94` | The per-family miss claim is gone. The new text matches `dev_selection.json`: `c3_cusum_k05` F `0.3904` / VUS `0.2817`; `c3_cusum_k10` F `0.4231` / VUS `0.2951`. Both are below the floor of `0.321`. The bullet title "CUSUM level shifts" names the detector, not a mechanism | ✔ |
| m-1 | `story.yaml:58` | The family list now includes "causal rank ensembles" | ✔ |
| m-2 | `detectionPipeline.ts:3–4` | The header now cites `headline.json` (results) and `nab_v2_split.json` (split counts, probation, refit rule), per the ruling. Every numeric token in the spec's strings appears in one of those two files, except `99.5` (see n-3) | ✔ (n-3) |
| m-3 | archive README:13, :15 | The row is relabelled "IsolationForest + rolling_residual". Δ range-F1 now reads `+0.146` | ✔ |
| m-4 | `story.yaml:319` | It cites `01-design-brief.md` §1 for `TravelTime_387` and `04-review-dev.md` §1.3 for the `2014-03-09 03:00` block | ✔ |
| m-5 | `EXEC-S6.md:46`, `:115`, §8 | It says `28/28` (`18/18` in HEAD `## Exact numbers`) and `11/11`, and says the main-section rows were retired. The §8 addendum lists every finding and the re-run gates | ✔ |
| n-1 | `story.yaml:66–78` | The excerpt is byte-equal to `paging.py` lines 209–220 | ✔ |
| n-2 | `story.yaml:164` | It now reads "comparing the pre-sealed forecast with the outcome showed…" | ✔ |

### R.4 Gates re-run

| Gate | Result |
|---|---|
| `check_headline_numbers.py --check` | `29 claims checked, 0 finding(s)`, `OK (no unknown drift)` (exit 0) |
| `lint_story_language.py` | `0 errors` (exit 0). Project 03 has 3 advisory numeric-density warnings: background 7.7, training 5.6 (new, because of the exact DEV values M-1 and M-2 asked for) and results 12.3 |
| `check_short_copy.py --check` | `42 surfaces across 14 stories` (exit 0) |
| `gen_story_short.py --check` | current (exit 0) |
| `gen_static_registry.py --check` | current (exit 0) |
| `gen_route_manifest.py --check` | `current (28 routes)` (exit 0) |
| `check_docs.py` | `check-docs: OK` (exit 0) |
| `check_diagram_fences.py` | `45 fences, 77 registered specs, 0 unresolved` (exit 0) |
| `npx vitest run --maxWorkers=2 src/__tests__/diagramSpecs.test.ts` | **188/188** passed |
| `scoring_core_sha256` | equal (R.1) |

### R.5 Remaining findings

| # | Severity | File | Finding | Fix |
|---|---|---|---|---|
| m-6 | minor (truth in copy) | `story.yaml:307` (`## Exact numbers` → Measured alternatives) | `c1if_k5\|b0.01\|p2of3\|soff\|c12` is printed with `F 0.493`. `dev_selection.json → aggregates` gives F `0.4924914…`, which the §5.3 formatter prints as **`0.492`**. My closure review marked this row compliant at `0.492` (§4.1). Either the value changed during the fix round or I misread it then; either way the public surface is wrong by one unit in the last digit. No other public surface carries this value | Change `F 0.493` to `F 0.492`. Leave the other numbers on that line as they are; they are correct |
| n-3 | nit (optional) | `detectionPipeline.ts:3–4` | The fact "2-of-3 persistence plus 99.5% episode severity floor" (line 52) is frozen champion config (`severity_q: 0.995` in `reports/nab_v2/champion_manifest.json`). It is correct, but neither of the two cited sources contains it. My m-2 ruling did not list this fact | Optional: add `reports/nab_v2/champion_manifest.json (frozen paging config)` to the header comment |

### R.6 Verdict

- **B-1, B-2, M-1, M-2, m-1 to m-5, n-1 and n-2: verified fixed.**
- **All gates pass, and the integrity invariants hold.**
- **One remaining finding: m-6, a single token.** S7 is therefore **not yet closed** as of this re-check.

**Pre-authorised closure (no further reviewer pass needed):**
1. The executor changes `F 0.493` to `F 0.492` in `story.yaml:307`. Applying n-3 is optional.
2. The executor confirms that the diff since this re-check touches only that token (and the n-3 header comment, if applied).
3. The executor re-runs `check_headline_numbers.py --check`, `lint_story_language.py` and `grep -n "0.493" projects/03-anomaly-detection/story.yaml`. The grep must return no hits. If n-3 was applied, the executor also re-runs the `diagramSpecs` vitest.
4. The executor records the outputs in `EXEC-S6.md` §8.

If all four steps hold, S7 is **closed and verified**, and the work is ready for the local S6+S7 commit and the owner's push and deploy. A full-suite re-run is not required (§6 and EXEC-S6 §7 stand; every change is copy-only).

**Remaining risk.** Hand-typed numbers that no gate covers. m-6 is the third instance, after B-1 and B-2. I recommend suggestion S-1 again: widen it to cover the DEV aggregates quoted in `## Exact numbers`.
