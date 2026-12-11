# Post-execution review: Kimi paid round ($13.00 cap) and repo cleanup

Date: 2026-12-11
Reviewer: Claude Code (design and review owner)
Contract: `03-implementation-handoff.md` (this folder)
Execution report: `EXEC-result.md` (this folder)
Tree reviewed: `42aa702b` = `main` = `origin/main`, clean. Range `a2719cdb..42aa702b`.
Live: `/health` reports `003c061240a03901721a383470af9dffcdf21854`, `ready: true` (checked 2026-12-11).
Method: read-only. No paid LLM calls, no git mutations, no `dvc repro`. The only computation was a local recomputation from committed row files, plus one offline AG News load from the HF cache.

## Verdict

**APPROVED WITH NITS. One ops fix is required before Monday 2026-12-14, 04:32 host time.**

All three paid packages:
- ran once, under their caps;
- were sealed or pre-stated before the read;
- report every pre-stated metric with its CI;
- use the fixed gate wording on every surface.

I recomputed the 04 and 09 headline intervals from the committed rows and got the same numbers to the last digit. The 01 seal holds: C6 precedes C7, the sha256 matches in three places, and the run manifest records commit `0a79c4e5`. Root `dvc status` shows exactly the 10 documented known-stale stages. All gates are green and the live site serves C8.

The required fix (F1) is in WP-C3. The image-retention cron line in `deploy/MAINTENANCE.md` fails to parse under `/bin/sh`, so as written it never runs. It touches no result or grade.

**Portfolio: 14 of 14 projects at or above 9.0** (was 13). Mean of the rounded overalls: 9.06 → **9.08**.

## Commit sequence and seal

| Check | Result |
|---|---|
| C1–C8 + deploy log | `e1a00875` C1 · `0b2a1b71` C2 · `6ab2fbe6` C3 · `0f4040ad` C4 · `8d7cc6a8` C5 · `0a79c4e5` C6 (08:42 +0100) · `8f5c4539` C7 (09:49) · `003c0612` C8 · `42aa702b` deploy log. C1–C5 share one timestamp, so the owner committed them as a batch. |
| C6 before C7 | Yes. C6 adds `data/golden_final_v5.{json,sha256.json,overlap.json}`, `reports/final_v5/PREREG.md`, the review sample, the file-access log and the qwen3.6 calibration. No later commit touches the set or the PREREG (`git log` lists only `0a79c4e5`). |
| sha256 | `shasum -a 256 data/golden_final_v5.json` = `c1005cdc…9a96f7`. That equals `golden_final_v5.sha256.json`, `PREREG.md:10` and `reports/runs/final_v5-c1005cdc40e7/manifest.json:set_sha256`. |
| Run after seal | The run manifest records `"commit": "0a79c4e5…"`, so the eval ran on top of C6. `meter.json` is stamped 08:40 UTC (09:40 local); with the reported 43m54s duration, the run started after C6. `dirty: true` is explained by C7's uncommitted script and figure edits. C7 changes no `src/rag_agent` module except `figures.py`. |
| Protected files | 01: no prior sealed set or report changed (C6 only adds three `final_v5` data files). 04: `reports/llm_cascade.json` has an empty diff. 02: `reports_m5_full/metrics.json` changed only in `_meta.created_at`/`git_sha`. Neither `demo_payload.json` (`reports_m5`, `reports_m5_full`) changed. 15: `splits.json`, `calibration.json` and `sealed_access.json` are untouched. Only `metrics.json` `_meta`, `dvc.yaml` `frozen: true` comments, `dvc.lock` and a new `reports/.gitignore` (`/models`) changed. |

## SpendLedger and gates

| Pkg | Cap | Committed ledger | Independent check |
|---|---:|---:|---|
| P3 (04) | $1.00 | **$0.037022** (`llm_cascade_full_test.json:ops.meter_spend_usd`) | matches |
| P2 (09) | $2.50 | **$0.603036** (`summary.json`) | The ten `run.log` "estimated spend" lines sum to $0.388643 for graph and $0.214393 for baseline, which matches. No run exceeded $0.087; the per-run cap was $0.40. |
| P1 (01) | $6.50 | **$1.392747** (agent $0.769415 + verify $0.188267 + judge $0.435065 + ragas $0) | The `f1_summary.json:meter.phases` values add up to that total. qwen3.6 calibration and re-judge ran on `127.0.0.1` at $0. |
| Reserve | $3.00 | $0.000000 | No reserve release is recorded. |
| **Total** | **$13.00** | **$2.032805** | 15.6% of the cap |

**P3 (04): `spans_zero` → "not distinguishable at n = 6,600".** I reproduced the disjoint-6,600 result from `llm_cascade_full_test_rows.jsonl`:
- Δ macro-F1 +0.0018168;
- paired bootstrap 95% CI [−0.0003364, +0.0042403] (seed 42, 2,000 resamples);
- McNemar b = 37, c = 25.

All three match the report exactly. The gate wording appears in README:109-110, `story.yaml:255,325` and docs:86. The cascade stays selected with the caveat, as the rule requires.

**P2 (09): `not_distinguishable` → "not distinguishable from a plain tool-calling agent on 19 tasks".** From `summary.json:per_task` I recomputed:
- 92/95 vs 87/95;
- Δ +0.0526, with a task-cluster CI of [−0.0316, +0.1579];
- pass^5 16/19 for both arms;
- discordant tasks h08, h11 and h13 (baseline wins) and h09, h12 and h18 (graph wins), giving a sign test p of 1.0.

The token, cost and latency ratios are reported with CIs. README:165-177 replaces the old "no baseline" sentence, and no stale "no single-prompt / plain tool-calling baseline" phrase remains anywhere. The τ-bench caveat is intact in README:175-177, `story.yaml:303-304` and docs:170-172.

**P1 (01):**
- **G1 PASS.** |0.9302 − 0.9091| = 0.0211 ≤ 0.03. F1 = 160/172 from TP 80, FP 0, FN 12. "Replicates on a fresh sealed set" appears with `0.9091` next to it in the short version (README, docs, root README, docs index) and in `story.yaml:2,16,171,215,225`.
- **G2 MISS.** Agreement 86.7% [0.7944, 0.9162], κ 0.4711 < 0.60. The disagreement is stated plainly, the cross-family F1 0.8205 [0.7517, 0.8810] is reported next to the headline (README:24, docs:18), and the "single-family" caveat is kept on every surface.
- **G3.** 28/28 [0.8794, 1.0] against v3's 24/28 [0.6851, 0.9430] overlaps, and no superiority claim is made. Against v4_rerun's 11/28 [0.2357, 0.5759] the intervals separate, and the copy says so. Wilson intervals are shown everywhere.
- **qwen3.6 Phase 1 calibration:** 30/30, κ 1.0, Wilson [0.8865, 1.0], 0 parse failures. It is reported in PREREG, README, docs and `story.yaml:164`.

## WP-C1, WP-C2, WP-C3

| Item | Result |
|---|---|
| Root `uv run dvc status` (provider disabled) | Exactly 10 `projects/*` stages: 01 `evaluate_kimi`; 02 `evaluate`, `serving`; 03 `evaluate`; 09 `run`, `evaluate`, `evaluate_kimi`; 12 `evaluate`, `report`; 15 `calibrate`. This equals the EXEC list. `registry/*.dvc` show `deleted` (not pulled) as expected, and `telco-churn`/`bike-sharing` checksums are untouched (OQ-DVC-3). |
| `cache: false` audit | My own script walked every `projects/*/dvc.yaml` out, metric and plot against `git ls-files`. **0** git-tracked outs are cached. |
| Known-stale justification | Each of the 10 has a recorded reason (OQ-DVC-1 real drift, reverted; OQ-DVC-2 semantic change since a paid run). This follows R-b step 3 and R-c step 5 to the letter. |
| 02 module split | `m5_track.py` is 766 lines and `m5_full.py` 650. The new modules range from 117 to 709 lines. All are ≤ 800. |
| 02 `figures_m5_full` | The stage is in `dvc.yaml:141-148` with `cache: false` and locked in `dvc.lock:336-352`. It is not stale. |
| 02 N1 (viewed `m5_full_candidate_ranking.png`) | Fixed. Only the gold `convex_ensemble` bar carries a whisker, and none of the other seven bars has a cap. The live JSON serves the two-trace form. |
| 02 N2 (viewed `m5_full_sample_series.png`) | Fixed. Each subplot title has a single ADI (1.23 / 105.86 / 1.10). The mixed `d-55…d0` + date x-axis remains; that was optional in N2. |
| 01 `rerun_comparison.png` (viewed) | Legible. Three panels: F1 with bootstrap whiskers, budget stops, and refusals with Wilson whiskers (v3 upper 26.4 = 0.943 × 28; v5 lower 24.6 = 0.8794 × 28). Values are printed in the bars, and the subtitle names the single-family judge and the sources. |
| `deploy/MAINTENANCE.md` | It has `docker builder prune -af --filter until=168h` weekly, 2-tag retention that skips images in `docker ps --format '{{.Image}}'`, the alert at 80%, and a `logger -t disk-alert` no-MTA fallback. **The retention line does not parse (F1).** |

## Gates, tests, live health

| Gate | Result |
|---|---|
| `ruff check .` | pass |
| `ruff format --check .` | pass (1,231 files) |
| `lint_story_language.py` | 14 stories, 0 errors, 0 warnings |
| `check_docs.py` | OK |
| `check_short_copy.py --check` | 42 surfaces, single-sourced |
| `check_demo_contract.py` | OK |
| `gen_static_registry` / `gen_story_short` / `gen_route_manifest --check` | current (28 routes) |
| `check_headline_numbers.py --check` | 25 claims, 0 findings (includes `_m01_final_v5`) |
| `check_diagram_fences.py` | 71 fences, 77 specs, 0 unresolved |
| `stamp_metrics_meta.py --check` | 17 artifacts valid |
| pytest (`OMP_NUM_THREADS=1`, `-q -o addopts="" --import-mode=importlib --disable-warnings`) | 01 **192 passed** · 02 **218 passed** · 04 **97 passed** · 09 **112 passed** (all exit 0) |
| Live | `/health` sha `003c0612…` `ready: true`. HTTP 200 on `/`, `/projects/01-rag-agent`, `/projects/02-demand-forecasting`, `/projects/04-nlp-classification` and `/projects/09-agentic-workflows`. Live `rerun_comparison.json` serves the v3/v4/v5 traces. |

I did not re-run mypy, `mkdocs build --strict`, the `npm` suite or the other eight project suites. EXEC reports them green.

## Acceptance criteria (from `03-implementation-handoff.md`)

- [x] Total ledger ≤ $13.00 ($2.032805). Each run is under its cap. Spend is recorded in each report.
- [x] Every paid result has its pre-stated metrics with CIs and its gate verdict. The copy uses the gate wording in both directions (G1 pass, G2 miss, P2/P3 null).
- [x] 01: C6 precedes C7. qwen3.6 calibration is reported. The headline cites `final_v5` next to `0.9091`.
- [x] 09: baseline arm with 4 offline `FunctionModel` tests; paired, interleaved results; README:165-167 replaced.
- [x] 04: `llm_cascade.json` untouched. The primary estimate is on the disjoint 6,600 rows (see N2 for a disclosure nit).
- [x] Root `dvc status`: only the documented R-b/R-c known-stale stages.
- [x] 02: five PNGs re-exported (I viewed the two that were fixed). No zero-length caps. Modules ≤ 766 lines. Figure JSON was byte-identical across the split, before the N1 two-trace change.
- [ ] **Partially met: `MAINTENANCE.md` is updated and a cron is installed, but the retention job as documented cannot run (F1).** The installed job is a user crontab for `amm` because the host has no passwordless sudo and no MTA. That deviation is disclosed. The deploy log does not record `crontab -l` or a syntax check.
- [x] All gates green. `stamp_metrics_meta --check` passes after C8.

## Findings

### Required

| ID | Area | Finding | Evidence | Fix |
|---|---|---|---|---|
| **F1** | WP-C3 (ops) | The image-retention cron line is a shell syntax error. `case "$img" in *:<none>) …` leaves `<` unquoted, so `/bin/sh` parses it as a redirection. cron runs commands with `/bin/sh` (`SHELL=/bin/sh` in the file; dash on Debian/Ubuntu). The job fails every Monday, and with no MTA the error goes nowhere. The host currently holds 4 images (14.22 GB, per the deploy log), so retention matters. | `dash -n` reports "Syntax error: redirection unexpected"; bash `sh -n` reports "syntax error near unexpected token `<`". Quoting the pattern (`*":<none>")`) parses, and on a 4-tag sample it removes only the oldest non-running tag. | Quote the pattern in `MAINTENANCE.md:38`. On the host, run `crontab -l` for `amm`, apply the same fix if the line was copied, run `sh -n` on the extracted command, and append the `crontab -l` output plus a dry run (with `echo` in place of `docker rmi`) to `DEPLOYMENT-REPORT.md`. |

### Non-blocking nits

| ID | Area | Finding | Suggested action |
|---|---|---|---|
| N1 | 01 (Q/L) | `build_final_v5.py` departs from "change only output names, SEED, validator" in six places: `MAX_ATTEMPTS` 3→6, a reworded unanswerable prompt ("2-3 specific multi-word key phrases"), a new 37-topic `ADJACENT_TOPICS` list, `think: False`, a corpus-wide (not title-only) absent-terms check, and a substantive-chunk pair guard. All were made before the seal and blind to outcomes, so the seal stands. But EXEC and PREREG disclose only the last two, and `OPEN_QUESTIONS.md` OQ-P1-1 still says "Decision needed from owner". Separately, `golden_final_v5.sha256.json:note` still reads "owner review sample pending", and the run manifest has `created_at: ""`. | Mark OQ-P1-1 resolved and list all six deviations in PREREG or EXEC. Add one line to the 01 G3 text: v5's unanswerables were built with a stricter absent-term rule than v3/v4, so 28/28 vs 11/28 also reflects set construction, not only system behaviour. |
| N2 | 04 (R) | The "6,600 rows disjoint from the bounded test" include the 1,000-row fresh holdout. That holdout gated cascade adoption (`story.yaml:87,97-99`), so 1,000 of the primary rows were not untouched. I recomputed on the 5,600 truly unused rows: Δ +0.0020 [−0.0006, +0.0047], McNemar b = 31, c = 20. That still spans zero, so the verdict is unchanged. | Add one sentence to README, docs and `story.yaml`: "the 6,600 include the 1,000-row fresh holdout used for adoption; on the other 5,600 the interval still spans zero." |
| N3 | 01 (S) | The answered-subset κ is 0.00 because Kimi marked all 83 answered rows correct. The cross-family F1 interval [0.7517, 0.8810] excludes the same-family 0.9302. So the "replicates" verdict depends on the judge, and `precision 1.0000 [1.0, 1.0]` is a property of the Kimi judge, not of the answers. The copy reports all of this; the short version mentions κ but not the cross-family F1. | Optional: add "cross-family F1 0.82" to the short version. The roadmap item (persist multi-hop context for the cross-family judge) is the right next lever. |
| N4 | 03, 09, 12, 15 (T) | OQ-DVC-1 shows that four `evaluate`/`calibrate` stage commands cannot reproduce their committed artifacts: they wipe figures written by other stages, drop `heldout` or `previous_runs` blocks, or (15 `calibrate`) overwrite `splits.json` and drop the sealed-evaluation block. A careless `dvc repro` would destroy committed or sealed evidence. 02 `serving` builds from a different dataset than the committed bundle. | Next round, zero cost: split shared output dirs per stage, make `evaluate` merge rather than overwrite, and guard 15 `calibrate` so it refuses to overwrite a `splits.json` that carries `sealed_evaluation`. Until then, keep these stages known-stale. |
| N5 | WP-C3 | There is no off-host path for the disk alert: no MTA, and the uptime probe checks `/health`, not disk. The handoff asked for "a check in the existing uptime probe"; the doc only names the probe as a backstop. | Optional: expose disk use on an existing health/metrics endpoint, or add a sentinel that fails `/health` above 90%. |
| N6 | 09 (L) | The short version still cites the earlier repeats (pass^5 17/19) and does not mention the baseline result. The same-day graph arm scored 16/19. | Optional: append "matches a plain tool-calling agent (16/19 both) at 1.5× cost". |
| N7 | 02 (Q) | `m5_report.py` is 857 lines. It was outside the WP-C2 scope. | Optional, in a later split. |

## Regrade at `42aa702b` (live `003c0612`)

Convention unchanged:
- axis = mean of its two sub-scores (Contents = C, L; Results = R, S; Technologies = Q, T; Visualizations = V);
- overall = mean of the four axes, one decimal, exact midpoints round down.

The previous column is the `a2719cdb` regrade.

| Project | C | L | R | S | Q | T | V | Unrounded | **Overall** | a2719cdb | Δ | Why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 RAG | 9.0 | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 8.9 | 8.9875 | **9.0** | 8.9 | **+0.1** | S 8.7 → 9.0: R9 closed two of its three caps (a fresh sealed set read once; it replicates). The judge-family cap remains (G2 missed, cross-family F1 0.82). R 9.0 → 9.1: preregistered and scored once, with a CI on every metric. T 8.9 → 9.0: three stages frozen and locked, `cache: false`, `evaluate_kimi` known-stale with a stated reason. V 8.8 → 8.9: v5 bar with CIs, legible. Q holds at 8.9 (N1). Thin: a round-up. |
| 02 Demand | 9.1 | 9.1 | 9.0 | 8.9 | 9.1 | 8.9 | 9.1 | 9.0375 | **9.0** | 9.0 | 0 | V 9.0 → 9.1: N1 and N2 fixed and viewed. T 8.8 → 8.9: module split, N3 deps narrowed, `figures_m5_full` stage. It is held below 9.0 by OQ-DVC-1: `evaluate` drifts on re-run, and `serving` builds from synthetic data while the committed bundle came from UCI. Margin is up from 9.000. |
| 03 Anomaly | 9.2 | 9.2 | 9.2 | 8.9 | 9.2 | 9.1 | 9.0 | 9.100 | **9.1** | 9.1 | 0 | 15 stages locked or frozen. `evaluate` is known-stale because DVC wipes figures written by other stages (N4). Net T unchanged. |
| 04 NLP | 9.0 | 9.1 | 9.1 | 9.0 | 9.0 | 9.1 | 9.0 | 9.0375 | **9.0** | 9.0 | 0 | R 9.0 → 9.1: properly powered paired test (n = 6,600) with McNemar, honest null. S 8.9 → 9.0: settles the strongest-baseline question (LLM review adds nothing distinguishable over the transformer). That is consistent with the cascade literature, where gains are task-dependent. T 9.0 → 9.1: 0 stale stages. N2 is a disclosure nit. Margin is up from 9.000. |
| 05 Churn | 9.1 | 9.1 | 9.0 | 8.9 | 9.0 | 9.0 | 9.0 | 9.0125 | **9.0** | 9.0 | 0 | carried (0 stale before this round) |
| 06 Routing | 9.2 | 9.3 | 9.1 | 9.0 | 9.1 | 9.1 | 8.9 | 9.075 | **9.1** | 9.1 | 0 | T 9.0 → 9.1: `download`/`solve` frozen, `evaluate` locked, 0 stale |
| 07 Mobility | 9.1 | 9.1 | 9.1 | 9.0 | 9.1 | 9.1 | 9.1 | 9.0875 | **9.1** | 9.1 | 0 | carried |
| 08 Serving | 9.1 | 9.2 | 8.9 | 8.8 | 9.1 | 9.0 | 9.2 | 9.0625 | **9.1** | 9.0 | **+0.1** | T 8.9 → 9.0: `prepare`/`report` locked, `bench` frozen, 0 stale. It was a rounded-down midpoint (9.05) and is now 9.06. |
| 09 Agentic | 9.2 | 9.3 | 9.3 | 9.1 | 9.3 | 9.2 | 9.2 | 9.225 | **9.2** | 9.2 | 0 | S 8.9 → 9.1: the missing plain tool-calling baseline now exists, paired and interleaved. The null result and the 1.5× cost are reported, consistent with recent work finding that single agents match workflows on simple tasks. R 9.2 → 9.3: cluster CIs and a sign test. T 9.3 → 9.2: `evaluate` cannot reproduce the committed `metrics.json`, and `run`/`evaluate_kimi` are stale (N4). |
| 10 Uplift | 9.0 | 9.1 | 8.9 | 8.8 | 8.9 | 9.1 | 9.0 | 8.975 | **9.0** | 9.0 | 0 | T 9.0 → 9.1: `prepare` and `train` locked, 0 stale. Still a round-up, but the margin rose from 8.9625. |
| 11 Data eng | 9.1 | 9.1 | 9.2 | 9.0 | 9.2 | 9.2 | 9.1 | 9.125 | **9.1** | 9.1 | 0 | T 9.1 → 9.2: `fetch`/`evaluate` frozen, 0 stale. A midpoint, rounded down. |
| 12 Tabular | 9.1 | 9.2 | 9.1 | 9.1 | 9.2 | 9.0 | 9.1 | 9.1125 | **9.1** | 9.1 | 0 | `prepare`–`train` are bit-identical (including the MLP) and locked. `evaluate`/`report` are known-stale with drift (N4). T unchanged. |
| 13 Serving | 9.1 | 9.0 | 9.1 | 8.9 | 9.1 | 9.1 | 9.0 | 9.0375 | **9.0** | 9.0 | 0 | T 9.0 → 9.1: `train` locked (`abs_diff 0.0`), `benchmark`/`docker` frozen, 0 stale |
| 15 RL | 9.4 | 9.5 | 9.4 | 9.2 | 9.2 | 9.1 | 9.3 | 9.300 | **9.3** | 9.3 | 0 | 5 of 6 stages are now locked. `calibrate` is known-stale and destructive on re-run (N4). Net T unchanged. |

**Result: 14 of 14 at or above 9.0 (was 13 of 14). 01 crossed and 08 rose to 9.1.**
- Mean of the rounded overalls: 126.9 / 14 = 9.06 → **127.1 / 14 = 9.08**.
- Mean of the unrounded overalls: **9.084**.
- Thin margins: 01 at 8.9875 (a round-up), 10 at 8.975 (a round-up), 05 at 9.0125. 02, 04 and 13 are each at 9.0375.

**Online checks for the S changes (2026-12-11):**
- 01: same-family judges show measurable self- and family-preference, and cross-family re-judging is the standard check. Reported cross-family κ ranges from about 0.5 to 0.97 depending on the task, with no agreed threshold, so keeping the "single-family" caveat at κ 0.47 is correct. Sources: [arXiv 2508.06709](https://arxiv.org/html/2508.06709v1), [arXiv 2604.06996](https://arxiv.org/pdf/2604.06996.pdf), [arXiv 2606.13685](https://arxiv.org/pdf/2606.13685), [arXiv 2606.16707](https://arxiv.org/pdf/2606.16707).
- 09: recent work finds single agents match or beat workflows on simple tasks, at lower cost. 09's null result at 1.5× cost fits that pattern. Sources: [arXiv 2610.01017](https://arxiv.org/pdf/2610.01017), [AgentArch, arXiv 2509.10769](https://arxiv.org/html/2509.10769v2).
- 04: two-model cascades give task-dependent gains. 04's null result at a 95% transformer baseline is a plausible outcome. Source: [arXiv 2605.06350](https://arxiv.org/pdf/2605.06350).

## Current status and remaining items

- The round is complete, pushed and live at `003c0612`. $10.967195 of the $13.00 cap is unspent, and the $3.00 reserve is untouched.
- **Required:** F1, the retention cron syntax, plus a host `crontab -l` check, before 2026-12-14 04:32.
- **Optional, zero-cost, next round:**
  - N1/N2 disclosure lines (01 builder deviations and the G3 set-construction caveat; 04 fresh-holdout overlap);
  - the N4 pipeline hygiene (shared figure dirs, merge-not-overwrite `evaluate`, a 15 `calibrate` sealed guard);
  - N5 (an off-host disk signal);
  - N6/N7.
- **Owner decisions still open:**
  - OQ-DVC-3 (`registry/telco-churn.dvc` empty-md5 checksum);
  - whether to record these grades in the Record column;
  - whether to fund a judge-context fix for 01 G2 (persist cited multi-hop context, then re-judge locally at $0 and report it as diagnostic, since `final_v5` is now consumed).
