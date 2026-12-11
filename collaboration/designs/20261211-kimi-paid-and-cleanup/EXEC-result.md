# Execution report: 2026-12-11 Kimi paid round ($13.00 cap) & repo cleanup

Contract: `collaboration/designs/20261211-kimi-paid-and-cleanup/03-implementation-handoff.md`
Base tree: `a2719cdb` (`main` = `origin/main` before this round)
Commits on `main` (C1–C7, plus C8 restamp):
- **C1** `e1a00875` — `chore(dvc): cache:false for tracked outs, lock/freeze stale stages`
- **C2** `0b2a1b71` — `refactor(02): split m5 modules, fix ranking whisker, figures stage`
- **C3** `6ab2fbe6` — `docs(deploy): weekly cache prune, image retention, 80% alert`
- **C4** `0f4040ad` — `feat(04): full-test cascade at frozen tau`
- **C5** `8d7cc6a8` — `feat(09): plain tool-calling baseline vs graph`
- **C6** `0a79c4e5` — `chore(01): seal final_v5 set + prereg` (committed before P1 Step 3 paid eval)
- **C7** `8f5c4539` — `feat(01): final_v5 fresh sealed read + cross-family judge`
- **C8** (this commit) — `chore(metrics): restamp _meta after 8f5c4539`

## Budget & SpendLedger summary (cloud-equivalent estimates)

| Package | Project / scope | Hard cap | Actual metered spend | Status |
|---|---|---:|---:|---|
| P3 | **04**: full 7,600-row test cascade at frozen `τ = 0.6` | $1.00 | **$0.037022** | Complete (170 reviews, `spans_zero`) |
| P2 | **09**: 5 interleaved rounds (`graph` vs `--arm baseline`) | $2.50 | **$0.603036** | Complete (10 runs: `$0.388643` graph + `$0.214393` baseline; `not_distinguishable`) |
| P1 | **01**: `final_v5` fresh sealed set + `qwen3.6:35b` cross-family judge | $6.50 | **$1.392747** | Complete (`agent $0.769415` + `verify $0.188267` + `judge $0.435065` + `ragas $0.000000`; `qwen3.6` cal `30/30` `$0.00`; G1 **PASS**, G2 **MISS**) |
| R | Reserve | $3.00 | **$0.000000** | Untouched |
| | **Total spent** | **$13.00** | **$2.032805** | **$10.967195 remaining** (15.6% of cap used; every run well below its cap) |

All USD amounts are `SpendLedger` cloud-equivalent estimates ($1.00/Mtok input, $4.00/Mtok output, cached reads at 30%) on the configured `kimi-for-coding` endpoint. No `.env` edits, no secret values printed or committed.

---

## P3 — Project 04: full-test cascade at frozen `τ = 0.6` (COMPLETE)

- **Precondition verified:** `projects/04-nlp-classification/reports/models/distilbert_fulldata.pt` (255 MB) present locally.
- **Files changed/added:**
  - `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py` (`run_full_test_cascade`, `_paired_subset_report`, `_full_test_gate`)
  - `projects/04-nlp-classification/src/nlp_classification/cli.py` (`--split {default,full-test}`, `--threshold`)
  - `projects/04-nlp-classification/tests/test_llm_cascade.py` (offline frozen-threshold + reference-preservation + 3-gate-branch test)
  - `projects/04-nlp-classification/reports/llm_cascade_full_test.json` (new)
  - `projects/04-nlp-classification/reports/llm_cascade_full_test_rows.jsonl` (new, 7,600 rows with `in_bounded_test: bool`)
  - `projects/04-nlp-classification/README.md`, `projects/04-nlp-classification/story.yaml`, `docs/projects/04-nlp-classification.md`
- **Protected file check:** `git diff projects/04-nlp-classification/reports/llm_cascade.json` is empty (untouched).
- **Command:** `LLM_COST_LIMIT_USD=1.00 uv run python -m nlp_classification.cli llm-cascade --split full-test --threshold 0.6`
- **Pre-stated metrics (`reports/llm_cascade_full_test.json`):**

| Subset | n | Reviews | Baseline → Cascade macro-F1 | Δ macro-F1 [95% CI] | Baseline → Cascade acc | Δ acc [95% CI] | Exact McNemar |
|---|---:|---:|---|---:|---|---:|---|
| **Disjoint (primary)** | **6,600** | **154** (2.33%) | `0.9459 → 0.9477` | **`+0.0018` [`−0.0003`, `+0.0042`]** | `0.9459 → 0.9477` | `+0.0018` [`−0.0003`, `+0.0042`] | `b = 37, c = 25, p = 0.1619` |
| All test | 7,600 | 170 (2.24%) | `0.9459 → 0.9478` | `+0.0018` [`−0.0002`, `+0.0040`] | `0.9459 → 0.9478` | `+0.0018` [`−0.0003`, `+0.0039`] | `b = 41, c = 27, p = 0.1143` |
| Bounded test (sanity) | 1,000 | 16 (1.60%) | `0.9460 → 0.9480` | `+0.0020` [`−0.0029`, `+0.0069`] | `0.9460 → 0.9480` | `+0.0020` [`−0.0030`, `+0.0070`] | `b = 4, c = 2, p = 0.6875` |

- **Spend & ops:** `17,689` input / `5,773` output tokens, `63.293 s` review latency, **$0.037022** metered (`$0.040781` uncached card rate).
- **Pre-stated gate verdict:** `spans_zero` → **"not distinguishable at n = 6,600"**. Applied verbatim across README, `story.yaml`, and docs; cascade stays selected with that caveat.
- **Tests:** `projects/04-nlp-classification` full suite **97 passed**.

---

## P2 — Project 09: plain tool-calling baseline vs graph (COMPLETE)

- **Files changed/added:**
  - `projects/09-agentic-workflows/src/agentic_workflows/workflow.py` (`BASELINE_SYSTEM`, `run_baseline_async`, `run_baseline`)
  - `projects/09-agentic-workflows/src/agentic_workflows/evals.py` (`arm: Literal["graph", "baseline"]` in `run_suite`, `run_baseline_sync`)
  - `projects/09-agentic-workflows/src/agentic_workflows/cli.py` (`--arm {graph,baseline}` on `run-all`)
  - `projects/09-agentic-workflows/tests/test_baseline_arm.py` (4 offline `FunctionModel` tests: routing, graph preservation, deadline/request/cost caps, refusal grading)
  - `projects/09-agentic-workflows/reports/baseline_vs_graph_20261211/run_pairs.sh` + 10 round directories (`round{1..5}_{graph,baseline}`) + `summary.json`
  - `projects/09-agentic-workflows/scripts/analyze_baseline_vs_graph.py`
  - `projects/09-agentic-workflows/README.md`, `projects/09-agentic-workflows/story.yaml`, `docs/projects/09-agentic-workflows.md` (τ-bench caveat preserved)
- **Commands:** `bash reports/baseline_vs_graph_20261211/run_pairs.sh` (5 interleaved rounds `graph` then `baseline`, `LLM_SUITE_COST_LIMIT_USD=0.40`, stop threshold `$2.10`), then `uv run python scripts/analyze_baseline_vs_graph.py`.
- **Pre-stated metrics (`reports/baseline_vs_graph_20261211/summary.json`):**
  - **Graph arm:** pooled pass **`92/95` (`0.9684`)**, **`pass^5 = 16/19` (`0.8421`)**, mean `5,075.5` tokens/task, `$0.006638` card cost/task, `11.10 s`/task, ledger total **`$0.388643`**.
  - **Baseline arm (`--arm baseline`):** pooled pass **`87/95` (`0.9158`)**, **`pass^5 = 16/19` (`0.8421`)**, mean `3,616.2` tokens/task, `$0.004349` card cost/task, `8.75 s`/task, ledger total **`$0.214393`**.
  - **Pass-rate difference (`graph − baseline`):** **`+0.0526`**, task-cluster bootstrap 95% CI **`[−0.0316, +0.1579]`** (19 clusters, 2,000 resamples, seed 42).
  - **Exact two-sided sign test on per-task pass counts:** 3 graph wins, 3 baseline wins, 13 ties (**`p = 1.000`**).
  - **Resource ratios (`graph / baseline`, 19-cluster bootstrap 95% CI):**
    - Tokens/task: **`1.40×` `[1.20×, 1.72×]`**
    - Cost/task: **`1.53×` `[1.33×, 1.86×]`**
    - Latency/task: **`1.27×` `[0.79×, 2.08×]`**
  - **Cumulative metered spend across all 10 runs:** **`$0.603036`** of `$2.50` cap (`$1.043799` uncached card rate).
- **Pre-stated gate verdict:** `not_distinguishable` → **"not distinguishable from a plain tool-calling agent on 19 tasks"**. Replaced `README.md:165-167` and matching docs/`story.yaml` lines; kept τ-bench caveat.
- **Tests:** `projects/09-agentic-workflows` full suite **112 passed** (108 existing + 4 new offline baseline tests).

---

## P1 — Project 01: `final_v5` fresh sealed set & cross-family judge (COMPLETE)

- **Step 1 & 2 (sealed set + prereg, commit C6 `0a79c4e5` BEFORE paid eval):**
  - Built `projects/01-rag-agent/data/golden_final_v5.json` (`120` questions: `68` single-hop, `24` multi-hop, `28` unanswerable; SHA-256 `c1005cdc40e7f1c01322ff068bcf4429e9c6619c990ba8cb00e715baee9a96f7`; `0/116` sealed-title overlap vs `sealed_v2` and `final_v3`; `request_hosts: ["localhost"]`; `$0.00`).
  - Pre-flight `validate_heldout_set` caught 17 `absent_terms` across 11 unanswerable slots before any LLM call (`$0.00`); `build_final_v5.py` was tightened to enforce the exact corpus-wide `absent_terms` check, those 11 slots were redrafted locally, `validate_heldout_set` passed with **0 problems**, and C6 was sealed at `0a79c4e5` before Step 3 launched.
  - Committed `reports/final_v5/PREREG.md`, `data/golden_final_v5.{json,sha256.json,overlap.json}`, `reports/final_v5_file_access.json`, `reports/final_v5_review_sample.md` in C6.
- **Step 3 (paid evaluation, once, `LLM_COST_LIMIT_USD=6.50`):**
  - Command: `LLM_COST_LIMIT_USD=6.50 HF_HUB_OFFLINE=1 uv run python -m rag_agent.cli evaluate --heldout --heldout-file data/golden_final_v5.json --reports-dir reports/final_v5`.
  - Duration: `43m54s`, exit 0, `480` API calls (`1,425,068` input / `118,970` output / `726,016` cached input tokens).
  - **Spend by phase (cloud-equivalent estimates):** `agent $0.769415` (`119` calls), `verify $0.188267` (`123` calls), `judge $0.435065` (`238` calls), `ragas $0.000000` (`0` calls) → **total `$1.392747`** (`$0.0080/q` answer path, `$0.0116/q` incl. judging) of `$6.50` cap.
- **Step 4 (cross-family judge, free local Ollama `qwen3.6:35b-a3b-q4_K_M`, `$0.00`):**
  - **Phase 1 calibration (`reports/cross_family_judge_qwen36_20261211/summary.json`):** `30/30` owner agreement (`1.0000`, Wilson 95% CI `[0.8865, 1.0000]`, `κ = 1.0000`, `0` parse failures, `24 s`, `$0.00`) — **PASSED** (`>= 25/30` gate).
  - **Phase 2 re-judge (`reports/final_v5/{judge_cross_family,agreement,meter}.json`):** `83` answered questions re-judged (`120` claim calls, `162,721` in / `6,217` out local tokens, `$0.00`, `127.0.0.1` only):
    - Overall verdict agreement (`n = 120`): **`86.7%` (`104/120`, Wilson 95% CI `[0.7944, 0.9162]`)**, Cohen's **`κ = 0.4711`**.
    - Answered-subset agreement (`n = 83`): **`80.7%` (`67/83`, Wilson 95% CI `[0.7096, 0.8777]`)**, Cohen's **`κ = 0.0000`** (Kimi marked all 83 answered rows correct).
    - Cross-family F1: **`0.8205`** (`2,000`-resample bootstrap 95% CI `[0.7517, 0.8810]`, `TP=64, FP=0, TN=28, FN=28`).
    - Disagreements: `16` total (`12` multi-hop, `4` single-hop, including `6` claim JSON parse failures across `5` rows; judged against single-query top-3 retrieval context).
- **Pre-stated metrics (`reports/final_v5/f1_summary.json`, 2,000-resample bootstrap seed 42 / Wilson 95% CIs):**
  - Answerable-positive **F1 `0.9302` `[0.8876, 0.9655]`**, precision **`1.0000` `[1.0000, 1.0000]`** (`TP=80, FP=0`), recall **`0.8696` `[0.7979, 0.9333]`** (`FN=12`: `8` empty answers, `1` budget stop, `3` uncited gold articles).
  - Strict accuracy: **`0.9000` `[0.8333, 0.9419]`** (`108/120`; rubric-taxonomy correct `111/120 = 0.9250 [0.8750, 0.9667]`); faithfulness (`n=92`): **`0.9181` `[0.8651, 0.9626]`**.
  - Slices (strict TP/TN): single-hop **`60/68` (`0.8824 [0.7847, 0.9392]`)**, multi-hop **`20/24` (`0.8333 [0.6415, 0.9332]`)**, unanswerable refusals **`28/28` (`1.0000 [0.8794, 1.0000]`)**.
  - Budget-terminated: **`1/120` `[0.0015, 0.0457]`**; unsupported answers: **`0/120` `[0.0000, 0.0310]`**.
  - Retrieval `recall@5` (`n=92` answerable): exact gold-chunk **`0.9565` (`88/92`, `[0.8935, 0.9830]`)**, article-level **`1.0000` (`92/92`, `[0.9599, 1.0000]`)**, `all_articles@5` **`0.9565` (`88/92`, `[0.8935, 0.9830]`)**; operational all-120 `recall@5` **`0.7667`**.
  - Latency: `p50 11.5 s`, `p95 18.4 s`.
- **Fixed gate verdicts (applied verbatim in copy):**
  - **G1 PASS:** `|0.9302 − 0.9091| = 0.0211 <= 0.03` → `"replicates on a fresh sealed set"`, citing `final_v5` (`0.9302`) as headline next to `0.9091`.
  - **G2 MISS:** agreement `86.7% >= 80%`, **but** `κ = 0.4711 < 0.60` → disagreement reported plainly and `"single-family"` caveat kept across all surfaces.
  - **G3:** `28/28` (`[0.8794, 1.0000]`) reported alongside `v3` `24/28` (`[0.6851, 0.9430]`, overlaps — no superiority claim) and `v4_rerun` `11/28` (`[0.2357, 0.5759]`, separates).
- **Figure, copy, & headline check (commit C7 `8f5c4539`):**
  - Updated `rerun_comparison_figure` (`figures.py`, `build_final_figures.py`, `test_figures.py`) to compare `v3 original`, `v4 rerun`, and `v5 fresh` with bootstrap 95% F1 whiskers and Wilson 95% refusal whiskers; re-exported and visually inspected `docs/assets/projects/01-rag-agent/rerun_comparison.png`.
  - Updated `projects/01-rag-agent/{README.md,story.yaml}`, `docs/projects/01-rag-agent.md`, root `README.md`, `docs/projects/index.md`, regenerated `staticRegistry.ts` / `storyShort.ts` / `route_manifest.json`, and added `_m01_final_v5` to `scripts/check_headline_numbers.py` (25 claims, 0 findings).
- **Tests:** `projects/01-rag-agent` full suite **192 passed**.

---

## WP-C2 — Project 02: N1, N2, `figures_m5_full` stage, and module split (COMPLETE)

1. **N1 (zero-length whisker caps eliminated):**
   - In `projects/02-demand-forecasting/src/demand_forecasting/m5_full_figures.py` (`fig_candidate_ranking`), separated `convex_ensemble` into its own `go.Bar` trace carrying `error_y` and placed the other 7 candidates in a second `go.Bar` trace with no `error_y` (`barmode="overlay"`, explicit `categoryarray`) — Plotly drew tiny white caps even on `None` entries when using a single bar trace, and the two-trace layout completely eliminates them (visually confirmed on the rendered PNG).
   - Added `figures_m5_full` DVC stage to `projects/02-demand-forecasting/dvc.yaml` (`cache: false` on `reports_m5_full/figures`) and locked it.
2. **N2 (duplicated ADI removed):**
   - Removed duplicate `ADI 105.9` from `SAMPLE_SERIES` label in `m5_full_figures.py`; subplot 2 title now shows a single `(ADI 105.86)`.
3. **All five PNGs re-exported and visually inspected:**
   - `docs/assets/projects/02-demand-forecasting/m5_full_candidate_ranking.png` (confirmed: gold `convex_ensemble` whisker only, zero caps on all 7 other bars)
   - `docs/assets/projects/02-demand-forecasting/m5_full_sample_series.png` (confirmed: single ADI in subplot 2 title)
   - `docs/assets/projects/02-demand-forecasting/m5_full_per_level_wrmsse.png`
   - `docs/assets/projects/02-demand-forecasting/m5_full_pooling_panel.png`
   - `docs/assets/projects/02-demand-forecasting/m5_full_selection_origins.png`
4. **Module split (`m5_track.py` 2,342L and `m5_full.py` 2,132L → all split modules ≤ 766L):**
   - `m5_track.py` (766L) + `m5_track_constants.py` (185L) + `m5_track_metrics.py` (305L) + `m5_track_models.py` (607L) + `m5_track_ensemble.py` (709L).
   - `m5_full.py` (650L) + `m5_full_constants.py` (117L) + `m5_full_hierarchy.py` (329L) + `m5_full_models.py` (519L) + `m5_full_panel.py` (280L) + `m5_full_challenger.py` (491L).
   - **No-behaviour-change gates:**
     - Pre-split vs post-split `build-figures-m5-full` JSON SHA256s matched **byte-for-byte** across all 5 files (`4245c4b6…`, `0f5a3a3d…`, `9033418d…`, `2b31b834…`, `c050556e…` prior to the subsequent two-trace N1 refinement).
     - `projects/02-demand-forecasting/reports_m5_full/metrics.json` untouched (`git diff` empty).
     - Full Project 02 pytest suite: **218 passed, 0 failed**.

---

## WP-C3 — Hetzner VPS maintenance (COMPLETE)

- Updated `deploy/MAINTENANCE.md`:
  - Weekly build-cache prune changed to `docker builder prune -af --filter until=168h`.
  - Added Monday `04:32` image-retention job keeping the newest 2 `amm-ds-portfolio` tags and never touching any image reported by `docker ps --format '{{.Image}}'`.
  - Lowered disk alert threshold from 85% to **80%** (steady state is 72%), with `logger -t disk-alert` + local log fallback for hosts without an MTA (`NO_MTA` verified on host) plus uptime-probe check guidance.
- Installed matching user crontab for `amm` on Hetzner (`amm` is in `docker` group; `SUDO_NOPASSWD=no`, `NO_MTA`): verified via `crontab -l`, `df -h /` (`72%`, `11G` free), and `docker system df`.

---

## WP-C1 — Repo-wide DVC cleanup (`LLM_API_KEY= LLM_BASE_URL=`) (COMPLETE)

- **R-a (`cache: false` audit):** Verified **0** git-tracked DVC outs lack `cache: false` across all 14 projects. Also resolved a hidden DVC output overlap in `09-agentic-workflows/dvc.yaml:evaluate` by listing its 8 individual figure files (`cost_latency_bars`, `node_waterfall`, `suite_summary`, `tool_usage_matrix`, `.html` + `.json`) so they do not overlap `evaluate_kimi`'s `reports/figures/kimi_workflow_comparison.json`.
- **N3 (Project 02 dep narrowing):** Derived exact imports via `python -X importtime -m demand_forecasting.cli <cmd> --help` (`cli, config, data, evaluate, features, model, probabilistic, reconcile, serving`, plus `hpo` for `hpo`) and replaced the directory dep `src/demand_forecasting` on `prepare, features, hpo, train, evaluate, serving`.
- **Before vs After stale `projects/*` stages in root `uv run dvc status`:** **64 stale stages → 10 documented known-stale stages** (8 of 14 projects at **0 stale**: `04, 05, 06, 07, 08, 10, 11, 13`).
- **Per-stage decisions:**

| Project | Stage(s) | Class & decision |
|---|---|---|
| 01 | `prepare_corpus`, `build_index`, `evaluate_retrieval` | Class C non-semantic → `frozen: true` + `dvc commit -f` |
| 01 | `evaluate_kimi` | Class C semantic (`src/rag_agent` upgraded after Nov-7 `b13b877b`) → **known-stale** (R-c step 5) |
| 02 | `prepare`, `features`, `figures_m5_full` | Class A → `dvc repro -s`, 0 numeric drift → locked |
| 02 | `hpo`, `train`, `evaluate_m5_full` | Class C non-semantic (only `m5_*` / module split changed) → `frozen: true` + `dvc commit -f` |
| 02 | `evaluate`, `serving` | Class A **real drift** (`reconciliation.json` shrinkage `0.0→0.1` + wiped `hpo_*.json`; synthetic vs UCI serving bundle) → reverted, **known-stale** (R-b step 3, `OQ-DVC-1`) |
| 03 | `prepare`, `validate`, `features`, `train`, `detect`, `residuals`, `nsl`, `nab`, `nab_sweep`, `nab_refine`, `nab_official`, `nab_page_analysis`, `nab_vus` | Class A → `dvc repro -s`, 0 numeric drift → locked |
| 03 | `tune`, `nab_tune` | Class C non-semantic (only `nab-vus`/`range_pr` added since `0803ddfd`) → `frozen: true` + `dvc commit -f` |
| 03 | `evaluate` | Class A **real drift** (wiped `nab_page_shares.json`/`nab_tune_surface.json` + dropped `injected anomaly` trace in `eda_signals_overview.json`) → reverted, **known-stale** (R-b step 3, `OQ-DVC-1`) |
| 04 | `prepare`, `train-*`, `hpo`, `hpo-seeds`, `evaluate`, `llm_cascade`, `fresh_holdout` | Class C non-semantic (`data/train` rows identical — only one HF `.map()` cache file added; `evaluate.py` figure labels / D0 `_meta` only; `llm_cascade.py` lazy agent + replication helpers only) → `frozen: true` + `dvc commit -f` (0 stale) |
| 05, 07 | all stages | Already clean (0 stale) |
| 06 | `download`, `solve` | Class C non-semantic (`9d008135` added optional anytime helpers only) → `frozen: true` + `dvc commit -f` |
| 06 | `evaluate` | Class A → `dvc repro -s`, 0 semantic diffs outside `_meta` → locked (0 stale) |
| 08 | `prepare`, `report` | Class A → `dvc repro -s`, 0 semantic diffs outside `_meta`/UUID → locked |
| 08 | `bench` | Class C non-semantic (offline bootstrap helper + tags only) → `frozen: true` + `dvc commit -f` (0 stale) |
| 09 | `prepare` | Class A → `dvc repro -s`, 0 diffs → locked |
| 09 | `evaluate` | Class A **real drift** (dropped `.detail.heldout` from `reports/metrics.json`) → reverted, **known-stale** (R-b step 3, `OQ-DVC-1`) |
| 09 | `run`, `evaluate_kimi` | Class C semantic (`efbb55f7` changed `workflow.py` prompts/outcomes + P2 `--arm`) → **known-stale** (R-c step 5, `OQ-DVC-2`) |
| 10 | `prepare`, `train` | Class A → `dvc repro -s`, 0 diffs; `evaluate` & `demo_payload` stayed clean (0 stale) |
| 11 | `fetch`, `evaluate` | Class C non-semantic (docstrings/dead-code/figure polish since `fc81118e`) → `frozen: true` + `dvc commit -f` (0 stale) |
| 12 | `prepare`, `eda`, `features`, `train` | Class A → `dvc repro -s`, 100% bit-identical including PyTorch MLP → locked |
| 12 | `evaluate`, `report` | Class A **real drift** (`evaluate` dropped `.previous_runs` from `metrics.json`, failing `test_sensitivity.py`) → reverted, **known-stale** (R-b step 3, `OQ-DVC-1`) |
| 13 | `train` | Class A → `dvc repro -s`, verified `abs_diff = 0.0` (only `train_runtime_s` changed) → locked |
| 13 | `benchmark`, `docker` | Class C non-semantic (`train` `abs_diff = 0.0`; `Dockerfile`/compose unchanged) → `frozen: true` + `dvc commit -f` (0 stale) |
| 15 | `baselines`, `train`, `seal_read`, `analyse_gap_by_slice`, `figures` | `baselines`/`train`/`seal_read`: Class C non-semantic (only `analyse_gap_by_slice.py`/`figures.py` changed since `3fd1f98a`) → `frozen: true` + `dvc commit -f`; `analyse_gap_by_slice` & `figures`: Class A verified 0 numeric drift → locked |
| 15 | `calibrate` | Class A **real drift** (overwrote `data/splits.json`, dropping `.episodes` & `.sealed_evaluation`, 25,817 lines) → reverted immediately, **known-stale** (R-b step 3, `OQ-DVC-1`) |

- **`registry/telco-churn.dvc` history:** Single commit `e27840ca` (2026-10-15) created it with `frozen: true` and `md5: d41d8cd98f00b204e9800998ecf8427e` (empty-string md5) on the remote IBM GitHub CSV URL + unpulled `telco-churn` out. Untouched per handoff.

### Root `uv run dvc status` (after WP-C1)

```text
projects/01-rag-agent/dvc.yaml:evaluate_kimi:        (R-c known-stale)
projects/02-demand-forecasting/dvc.yaml:evaluate:    (R-b known-stale, OQ-DVC-1)
projects/02-demand-forecasting/dvc.yaml:serving:     (R-b known-stale, OQ-DVC-1)
projects/03-anomaly-detection/dvc.yaml:evaluate:     (R-b known-stale, OQ-DVC-1)
projects/09-agentic-workflows/dvc.yaml:evaluate:     (R-b known-stale, OQ-DVC-1)
projects/09-agentic-workflows/dvc.yaml:evaluate_kimi:(R-c known-stale, OQ-DVC-2)
projects/09-agentic-workflows/dvc.yaml:run:          (R-c known-stale, OQ-DVC-2)
projects/12-tabular-ml-lifecycle/dvc.yaml:evaluate:  (R-b known-stale, OQ-DVC-1)
projects/12-tabular-ml-lifecycle/dvc.yaml:report:    (R-b known-stale, OQ-DVC-1)
projects/15-dynamic-pricing-rl/dvc.yaml:calibrate:   (R-b known-stale, OQ-DVC-1)
registry/*.dvc (9 unpulled datasets; telco-churn & bike-sharing checksums untouched)
```

---

## Gates & test verification

| Gate / suite | Result |
|---|---|
| `uv run ruff check .` | **PASS** (0 errors) |
| `uv run ruff format --check .` | **PASS** (1,231 files formatted) |
| `uv run mypy libs projects apps` | **PASS** (299 source files, 0 issues) |
| `lint_story_language.py` | **PASS** (14 stories, 0 errors, 0 warnings) |
| `check_docs.py` | **PASS** |
| `check_short_copy.py --check` | **PASS** (42 surfaces across 14 stories) |
| `check_demo_contract.py` | **PASS** |
| `gen_static_registry.py --check` / `gen_story_short.py --check` / `gen_route_manifest.py --check` | **PASS** |
| `check_headline_numbers.py --check` | **PASS** (25 claims, 0 findings — includes `_m01_final_v5`) |
| `check_diagram_fences.py` | **PASS** (71 fences, 77 specs, 0 unresolved) |
| `stamp_metrics_meta.py --check` | **PASS** (17 artifacts carry a valid `_meta`) |
| `uv run mkdocs build --strict` | **PASS** (0.45 s) |
| `apps/showcase-web`: `npm test && npm run lint && npm run build` | **PASS** (56 files passed, eslint clean, Vite build clean in 13.21 s) |
| Pytest touched suites (`OMP_NUM_THREADS=1`, per-project) | **1,203 passed, 0 failed** — `01`: 192, `02`: 218, `03`: 131, `04`: 97, `06`: 178, `08`: 22, `09`: 112, `10`: 73, `11`: 50, `12`: 44, `13`: 45, `15`: 41 |

---

## Acceptance checklist

- [x] Total ledger spend across P1–P3 + reserve is ≤ $13.00 (`$2.032805` spent; every run under its own cap; reserve `$3.00` untouched).
- [x] Every paid result has its pre-stated metrics with CIs and its gate verdict; copy uses the gate wording verbatim.
- [x] 01: `final_v5` set committed before paid run (C6 `0a79c4e5` precedes C7 `8f5c4539`); `qwen3.6` calibration (`30/30`) reported; headline copy cites `final_v5` (`0.9302`) alongside `0.9091` with `"single-family"` caveat preserved.
- [x] 09: baseline arm with offline tests; paired results; `README:165-167` replaced.
- [x] 04: `llm_cascade.json` untouched; full-test result on disjoint 6,600 rows.
- [x] Root `dvc status`: no `projects/*` stage is stale apart from the 10 documented R-c/R-b known-stale stages.
- [x] 02: five PNGs re-exported and viewed (plus `01` `rerun_comparison.png`); no zero-length caps; modules ≤ 766 lines with byte-identical figure JSON.
- [x] `MAINTENANCE.md` updated; cron installed on Hetzner and output logged.
- [x] All gates green; `stamp_metrics_meta --check` passes after C8.
- [x] Pushed `a2719cdb..003c0612` to `origin/main` and deployed `003c061` to Hetzner VPS:
  - Pre-build disk prune: freed `7.93 GB` build cache + dropped non-running `c74cc70` (`7.18 GB`); `df -h /` moved `72% → 38%` (`23G` free) pre-build and settled at `72%` (`11G` free, `a2719cd` kept for rollback) post-rollout.
  - Live `/health` sha: `003c061240a03901721a383470af9dffcdf21854` (`ready: true`).
  - Live HTTP 200 verified on `/`, `/projects`, `/projects/01-rag-agent`, `/projects/02-demand-forecasting`, `/projects/04-nlp-classification`, `/projects/09-agentic-workflows`; live `01` `rerun_comparison.json` serves `[0.9091, 0.8466, 0.9302]` (`24/28`, `11/28`, `28/28`); live `02` `m5_full_candidate_ranking.json` serves `[True, False]` error_y traces.
  - Headroom: api `92.25 MiB / 1 GiB`, caddy `24.58 MiB / 256 MiB`. Logged in `deploy/DEPLOYMENT-REPORT.md`.
