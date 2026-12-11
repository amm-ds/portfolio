# Implementation handoff: Kimi paid round ($13.00 cap) and repo cleanup

Date: 2026-12-11
Designer: Claude Code
Executor: Kimi Code
Status: approved (owner instruction 2026-12-11: "go with kimi api calls, 13$ budget … distribute, cleanup")
Source review: `collaboration/reviews/20261209-post-wave3-rereview/POST-EXEC-REVIEW.md` (section "Committed-tree re-review and regrade at `a2719cdb`")
Base tree: `a2719cdb` (`main` = `origin/main` = live)

## Objective

1. Spend at most **$13.00** of metered Kimi calls on the three experiments that can move a capped sub-score or close an open finding:
   - 01 R9;
   - a 09 baseline arm;
   - a 04 full-test cascade.

   Every metric and gate is stated before the run. Every run stops hard at its cap.
2. With zero paid calls:
   - bring every project's `dvc status` to zero stale stages, or to an explicit, justified frozen state;
   - fix the 02 nits N1–N3;
   - install the VPS maintenance.

Grade target: 01 reaches 9.0 (14/14), and the thin 9.0s (02, 04, 10) gain margin.

## Ground rules (read first)

- **What "$" means here.**
  - Every USD figure is the `SpendLedger` estimate at the reference card in `libs/portfolio-core/src/portfolio_core/llm_budget.py`: $1.00/Mtok in, $4.00/Mtok out, cached reads at 30%.
  - The configured key (`LLM_BASE_URL=https://api.kimi.com/coding/v1`, `LLM_MODEL=kimi-for-coding`; root `.env` and `projects/{01,04,09}/.env`) is membership quota. The ledger is the enforced cap, not an invoice. Report ledger numbers as "cloud-equivalent estimates", as the existing copy does.
  - Keep `kimi-for-coding` as the model. Every committed comparison was made with it, so switching models breaks comparability. If the owner instead wants a pay-per-token Moonshot key, see OQ-K1.
- **Secrets.** Never print, copy, log or commit `LLM_API_KEY` or any other `.env` value. Load it with `set -a && . ../../.env && set +a`, the pattern in `projects/09-agentic-workflows/reports/live_repeats_20261126/run_repeats.sh`.
- **Caps are set per run in the environment.** Do not edit `.env`.
  - `LLM_COST_LIMIT_USD` is the ledger cap. It applies to 01 and 04, and is the 09 process ledger.
  - `LLM_SUITE_COST_LIMIT_USD` is the 09 per-suite cap.
  - `LLM_MAX_REQUESTS=400` and `LLM_TOTAL_TOKENS_LIMIT=4000000` are per-`agent.run` `UsageLimits`. Leave them unchanged.
- **Score-once.** Each paid run is read once. A run that finishes is never re-run because of its result. Only an infrastructure failure (provider 5xx or timeouts on more than 5% of calls, network loss, or a crash before the scoring step) may be resumed or re-run, and only from the reserve with owner approval.
- **The cleanup shell has the hosted provider disabled.** Before any `dvc repro` or `dvc commit`, run `export LLM_API_KEY= LLM_BASE_URL=`. Environment variables override the `.env` file, and `is_hosted_active()` is then false.
  - Never `dvc repro` the stages in the "never re-run" list below, even with the provider disabled. Some of them fall back to local Ollama, which silently produces different numbers and overwrites committed results.
  - Always use `dvc repro -s <stage>`. Never run a whole project.
- No git mutations. The owner commits in the order given at the end.

## Budget allocation ($13.00 total)

| Pkg | Project / finding | Hard cap (ledger) | Expected | Why Kimi helps |
|---|---|---|---|---|
| P1 | **01 R9**: a fresh sealed set, read once | **$6.50** | $1.2–4.3. The 55-question sealed pass cost $1.95 (about $0.036/question); the 120-question `final_v4_rerun` generation cost $1.19. | The fresh generation must come from the production system (`kimi-for-coding` agent, verifier and judge). **Kimi is not the cross-family judge**: it is the generator. The cross-family judge is local `qwen3.6:35b-a3b-q4_K_M` on Ollama, at $0. It is installed (`ollama list`) and is a much stronger judge than the `qwen2.5:3b` that gave κ 0.55. |
| P2 | **09**: plain tool-calling baseline plus a same-day incumbent | **$2.50** | about $0.80–1.60. One 19-task held-out run costs about $0.08 (`repeats_summary.json`). | It closes "No single-prompt or plain tool-calling baseline exists" (README:166), which holds S at 8.9. |
| P3 | **04**: cascade on the full 7,600-row test, at the frozen τ = 0.6 | **$1.00** | about $0.15–0.30. 22 reviews cost $0.024; at about 2% routing, 7,600 rows means about 150–250 reviews. | It gives the cascade's +0.001 a properly powered paired interval and settles the replication reversal (S 8.9). |
| R | Reserve | **$3.00** | $0 | Released only by the owner, only for an infrastructure-failed P1–P3 run, and never because of a result. It stays unspent otherwise. |
| | **Total** | **$13.00** | about $2.2–6.2 | |

**Projects that do not benefit from Kimi calls:**
- 02, 03, 05, 06, 07, 10, 11, 12, 13 and 15 have no LLM in their pipelines.
- 08 is a local llama.cpp/MLX serving benchmark. Hosted calls would measure a different system (network plus a remote engine), so they cannot raise any of its sub-scores.
- `apps/agent-chat` and `apps/document-intelligence` are not graded.

### P1 — 01 R9: fresh sealed set `final_v5` (cap $6.50)

1. **Build the set (free, local).** Copy `scripts/build_final_v3.py` to `scripts/build_final_v5.py`. Change only:
   - the output names (`data/golden_final_v5.json`, `reports/final_v5_drafts/`, `reports/final_v5_file_access.json`, `reports/final_v5_review_sample.md`);
   - `SEED = 4242`;
   - the overlap validator, which must also load `data/golden_final_v3.json`. Keep the existing thresholds, `JACCARD_MAX = 0.4`, `COSINE_MAX = 0.85` and `TITLE_OVERLAP_MAX = 0.05`, and `TARGETS = {"single_hop": 68, "multi_hop": 24, "unanswerable": 28}`.

   The model stays `qwen3.6:35b-a3b-q4_K_M`, localhost only, with the same guarded-open read restrictions.

   ```bash
   cd projects/01-rag-agent
   export LLM_API_KEY= LLM_BASE_URL=
   HF_HUB_OFFLINE=1 uv run python scripts/build_final_v5.py
   ```

   - STOP if any non-localhost host is recorded, or if fewer than 120 questions are accepted after `MAX_ATTEMPTS`.
2. **Owner gate (free).** The owner hand-checks `reports/final_v5_review_sample.md`. Kimi writes `reports/final_v5/PREREG.md` containing:
   - the set's sha256;
   - the metric list and gates below;
   - the exact command;
   - the cap.

   **The owner commits the set, its sha256 manifest and the PREREG before step 3.** The commit is the seal.
3. **Paid run, once.**

   ```bash
   cd projects/01-rag-agent
   set -a && . ../../.env && set +a
   export LLM_COST_LIMIT_USD=6.50
   uv run python -m rag_agent.cli evaluate --heldout \
     --heldout-file data/golden_final_v5.json --reports-dir reports/final_v5
   ```

   - Run `uv run python -m rag_agent.cli evaluate --help` first, and confirm that `--heldout-file` and `--reports-dir` combine. They do in `cli.py:340-370`.
   - If the ledger hits $6.50, the CLI exits with `BudgetExceededError`. STOP and report partial results as partial. Do not top up.
4. **Cross-family judge (free, local).**
   - Add `--model` and `--reports-dir` options to `scripts/cross_family_judge.py` and `scripts/grade_final_v4_rerun.py`. The defaults stay as they are, so committed artifacts remain reproducible.
   - Phase 1 is calibration on the 30 owner-labelled claims with `--model qwen3.6:35b-a3b-q4_K_M`.
     - Gate: at least 25/30, which is the existing rule.
     - Below 25/30: the qwen verdicts are diagnostic only. Say so, and STOP leg 4.
   - Phase 2 re-judges the persisted `answer` and `claims` in `reports/final_v5/question_traces_heldout.json`. Traces carry both fields, as verified on `final_v4_rerun`.
   - Write the output to `reports/final_v5/judge_cross_family.json`.
5. **Pre-stated metrics.** Each comes with a 95% interval: Wilson for proportions, question bootstrap for F1, seed 42, 2,000 resamples.
   - answerable-positive F1, precision and recall (same-family judge);
   - correct refusals out of 28;
   - budget-terminated rows;
   - unsupported answers;
   - recall@5;
   - cross-family verdict agreement and κ against the Kimi judge, overall and on answered questions;
   - ledger spend by phase.
6. **Gates and copy rules.** These are fixed now and are not to be changed after the read.
   - G1: if |F1(final_v5) − 0.9091| ≤ 0.03, the copy says "replicates on a fresh sealed set". Otherwise it says final_v5 is the primary unbiased estimate, and that 0.9091 was read four times. Either way, final_v5 becomes the cited headline next to 0.9091. It is never hidden.
   - G2: cross-family agreement ≥ 0.80 and κ ≥ 0.60 gives "cross-family check agrees". Otherwise, report the disagreement and keep the "single-family" caveat.
   - G3: report refusals against 24/28 (v3) and 11/28 (v4) as measured. Make no claim either way unless the Wilson intervals separate.
7. **Copy and figure.**
   - Update README, docs and `story.yaml`.
   - Add one `final_v5` bar to `rerun_comparison`, or a small new figure, with CIs.
   - Regenerate short copy and the registry through the scripts.
   - Add a `check_headline_numbers` claim for the final_v5 F1.

### P2 — 09: plain tool-calling baseline (cap $2.50)

1. **Code (free).**
   - Add `--arm {graph,baseline}` (default `graph`) to `run-all`.
   - `baseline` is one pydantic-ai `Agent` with the same tool set, system constraints, `task_cost_limit_usd` (0.25), step budget and 60 s latency budget. It has no plan, execute or critique nodes.
   - Records go to `--records-path`. Grading is unchanged: the same `evaluate --heldout`.
   - Add offline tests with `FunctionModel`:
     - the arm routes correctly;
     - the caps are enforced;
     - records parse with the existing grader.
2. **Paid.** Write a driver `reports/baseline_vs_graph_20261211/run_pairs.sh`, cloned from `run_repeats.sh`. It runs 5 rounds. Each round runs `graph`, then `baseline`, on the 19 held-out tasks. The interleaving cancels provider drift.
   - Per run: `LLM_SUITE_COST_LIMIT_USD=0.40`.
   - Stop before any run that could push cumulative spend past $2.10. That is the $2.50 cap less one run's $0.40.
3. **Pre-stated metrics.**
   - per-task pass on all criteria, per arm and run;
   - pass^5 per arm;
   - pass-rate difference with a task-cluster bootstrap 95% CI (19 clusters);
   - an exact sign test on per-task pass counts;
   - tokens, cost and latency per task as ratios with bootstrap CIs.
4. **Gate and copy rule.**
   - If the pass-rate difference CI excludes 0, write "the graph raises pass rate by X [CI]". Otherwise write "not distinguishable from a plain tool-calling agent on 19 tasks".
   - Report cost and latency either way.
   - Replace README:165-167 and the matching docs and `story.yaml` lines.
   - The τ-bench caveat stays.

### P3 — 04: full-test cascade at τ = 0.6 (cap $1.00)

- **Precondition.** The full-data transformer weights that produced `reports/distilbert_full_test_7600.json` must be present locally. If they are missing, STOP. There is no retraining in this round.

1. **Code (free).**
   - Add `--split full-test --threshold 0.6` to `llm-cascade`.
   - The threshold is frozen. **Do not refit it.**
   - Write to `reports/llm_cascade_full_test.json` and `reports/llm_cascade_full_test_rows.jsonl`. **Never overwrite `reports/llm_cascade.json`.**
   - Tag each row `in_bounded_test: bool`. The 1,000 bounded rows were already scored.
2. **Paid.**

   ```bash
   cd projects/04-nlp-classification
   set -a && . ../../.env && set +a
   export LLM_COST_LIMIT_USD=1.00
   uv run python -m nlp_classification.cli llm-cascade --split full-test --threshold 0.6
   ```

3. **Pre-stated metrics.** Report these on the **6,600 rows disjoint from the bounded test**, which is primary, and on all 7,600:
   - cascade minus transformer macro-F1 and accuracy, with a paired bootstrap 95% CI (seed 42, 2,000 resamples);
   - McNemar;
   - the number of reviews;
   - the ledger spend.
4. **Gates.**
   - CI excludes 0 and is positive: "cascade improves macro-F1 by X [CI]".
   - CI spans 0: "not distinguishable at n = 6,600". The cascade stays the selected policy, with that caveat.
   - CI is entirely negative: STOP. Add `OPEN_QUESTIONS.md`. The owner decides whether to retract the cascade as the selected policy.

## Cleanup work packages (zero paid calls)

### WP-C1 — DVC lock cleanup, all projects

**Rule set.** Apply it to every stage and record a one-line decision per stage in `EXEC-result.md`.
- **R-a.** Every out that is git-tracked gets `cache: false`. The exact list from `git ls-files` is below.
- **R-b, class A (re-run, then commit).** The stage is cheap and deterministic.
  1. Run `dvc repro -s <stage>`.
  2. `git diff` must show no numeric or content change outside `_meta`, timestamps and `elapsed*`.
  3. If it does, STOP for that stage: `git checkout -- <outs>` and log it in `OPEN_QUESTIONS.md`. It is a real staleness finding.
  4. Then run `dvc commit -f <stage>`.
- **R-c, class C (never re-run).** These are paid, sealed, timing, GPU-hours, wall-clock-bounded or network stages.
  1. Record `git log --format=%h -1 -- <primary out>` as the producing commit.
  2. Record `git diff --stat <producing>..HEAD -- <deps>`.
  3. Write one line saying why the dependency change does not affect this stage's outputs. Examples: a refactor, typing, or only another stage's module.
  4. If it is non-semantic, add `frozen: true` with a comment `# frozen: outputs from <sha>; re-run = <cost/why>`, then `dvc commit -f <stage>`.
  5. If it is semantic, do **not** commit. Leave the stage stale and list it as known-stale in `EXEC-result.md`.

**Cached outs that are git-tracked and need `cache: false`:**
- 01 `evaluate_kimi: reports/figures/kimi_generation_comparison.json`.
- 02 `evaluate: reports/report.html, reports/figures, reports/evaluation_metadata.json, reports/metrics.json` and `serving: reports/models/serving`.
- 03:
  - `evaluate: reports/report.html, reports/champion_selection.json, reports/figures, reports/metrics.json`;
  - `nab: reports/nab_metrics.json`;
  - `nab_sweep`, `nab_tune`, `nab_refine` and `nab_official`: their report JSONs (5 files).
- 04:
  - `evaluate: report.html` plus the 7 figure JSONs and `metrics.json`;
  - `llm_cascade: reports/figures/llm_cascade_comparison.json, reports/llm_cascade.json`.
- 06 `download: data/raw`, `solve: reports/solutions.json`, and `evaluate: reports/metrics.json, report.html, figures`.
- 08 `bench: data/bench_run.json` and `report: report.html, figures, metrics.json`.
- 09 `prepare: data/tasks.json`, `run: data/run_records.json`, `evaluate: reports/figures, reports/metrics.json`, and every `evaluate_kimi` out.
- 10 `prepare: reports/figures/eda_segment_profile.json`.
- 11 every `evaluate` out (14 files).
- 12:
  - `eda`: 3 figure JSONs;
  - `features: data/feature_selection.json, reports/figures/mi_lollipop.json`;
  - `train`: 3 figure JSONs;
  - `report: report.html, results.md`.

05, 07, 13 and 15 have none.

**Stage classes.** "Stale" is as of root `dvc status` on `a2719cdb`. 05 and 07 are already clean.

| Project | Class A (re-run, compare, commit) | Class C (diff review, then freeze and commit, or leave stale) | Never re-run |
|---|---|---|---|
| 01 | — | `prepare_corpus` (network fetch), `build_index`, `evaluate_retrieval` (its cmd has no `--offline`, so it runs the agent) | `evaluate_kimi` (paid, unlocked), `evaluate_retrieval` |
| 02 | `prepare`, `features`, `evaluate`, `serving`, after the N3 dependency narrowing below | `hpo` (50 Optuna trials), `train`. Expected non-semantic: since the lock, only `m5_*` modules changed. | `evaluate_m5_full` (frozen, already locked) |
| 03 | `prepare`, `validate`, `features`, `train`, `evaluate`, `detect`, `residuals`, `nsl`, `nab`, `nab_sweep`, `nab_refine`, `nab_official`, `nab_vus` (the last four are unlocked) | `tune`, `nab_tune` (Optuna; class A if one re-run takes under 20 min and matches) | — |
| 04 | — | `prepare` (HF download; the `data/train` out differs, so diff it, and STOP if the rows differ), `train-*`, `hpo`, `hpo-seeds`, `evaluate`, `fresh_holdout` | `llm_cascade` (paid, unlocked) |
| 06 | `evaluate` (offline from `solutions.json`) | `download`, `solve` (a wall-clock-bounded ALNS run is not bit-reproducible) | `solve` |
| 08 | `prepare`, `report` | `bench` (timing) | `bench` |
| 09 | `prepare`, `evaluate` (offline grading) | `run` | `run` and `evaluate_kimi` (paid or local LLM; unlocked) |
| 10 | `prepare`, `train`, then confirm `evaluate` and `demo_payload` stay clean | — | — |
| 11 | — | `fetch` (network), `evaluate` (timing benchmark) | `evaluate` |
| 12 | `prepare`, `eda`, `features`, `train` (if the torch MLP is not bit-identical: STOP and treat it as class C), `evaluate`, `report` | — | — |
| 13 | `train` (the reproduction gate already asserts `abs_diff = 0.0`) | `docker` (build plus footprint measurement) | `docker` |
| 15 | `calibrate` (compare `calibration.json` and `splits.json` byte-for-byte; the 02 `data_m5/subset_*` deps are dated 2026-10-27 and unchanged, they were just never locked), `analyse_gap_by_slice`, `figures` | `baselines`, `train` (PPO) | **`seal_read` (sealed; never re-run).** Commit it only after a diff review of `src/dynamic_pricing` since the commit that produced `reports/sealed_access.json`. |

`registry/*.dvc` show `deleted` outs because the data is not pulled locally. That is expected; leave them alone. `registry/telco-churn.dvc` also shows `changed checksum`. Run `git log -p -- registry/telco-churn.dvc` and report what changed. Do not edit it without an owner decision.

**N3 (02) in this package.** Replace the `src/demand_forecasting` directory dependency of `prepare`, `features`, `hpo`, `train`, `evaluate` and `serving` with the modules each CLI command actually imports. Derive them with `python -X importtime -m demand_forecasting.cli <cmd> --help 2>&1 | grep demand_forecasting`, and list them explicitly. Then a later M5-only edit no longer stales the UCI chain.

**Gate.**
- Root `uv run dvc status` lists **no** `projects/*` stage, except those recorded as known-stale under R-c.
- Paste the full output into `EXEC-result.md`.

### WP-C2 — code, figure and copy cleanups (02)

1. **N1.**
   - In `m5_full_figures.py` `fig_candidate_ranking`, use `None` instead of `0.0` for non-blend entries in `error_y.array` and `arrayminus`.
   - Add a `figures_m5_full` DVC stage: cmd `uv run python -m demand_forecasting.cli build-figures-m5-full`; deps `reports_m5_full/metrics.json` and `src/demand_forecasting/m5_full_figures.py`; outs `reports_m5_full/figures` with `cache: false`.
   - Re-export the PNGs with `uv run python scripts/export_readme_figures.py`.
   - **View all five PNGs**, and list them in `EXEC-result.md`.
2. **N2.** Remove the duplicated ADI from the sample-series subplot titles.
3. **02 oversized modules (T 8.8 → 9.0).**
   - Split `m5_track.py` (2,342 lines) and `m5_full.py` (2,132 lines) into cohesive modules of about 800 lines or fewer each.
   - Re-export the public names from the original modules for import stability, as 09's `figures.py`/`report.py` split did.
   - **No behaviour change.** The gates:
     - the full 02 suite passes, 218 tests or more;
     - `build-figures-m5-full` output JSON is byte-identical before and after;
     - `reports_m5_full/metrics.json` is untouched (no re-run).
   - If any gate fails, revert the split and report it. The rest of the round still lands.

### WP-C3 — Hetzner VPS maintenance (owner on the host, Kimi on docs)

Context: `deploy/DEPLOYMENT-REPORT.md` (2026-12-10) shows the disk at 72% after rollout, with 11 GB free. The release needed a manual `docker builder prune -af` (7.9 GB) and an image removal. The weekly prune in `MAINTENANCE.md` (`docker builder prune -f`) removes only dangling cache, so it would not have prevented that.

1. Kimi edits `deploy/MAINTENANCE.md`:
   - the weekly job becomes `docker builder prune -af --filter until=168h`;
   - add an image-retention line that keeps the current and previous `amm-ds-portfolio` tags and never touches the tag a running container uses: `docker ps --format '{{.Image}}'`;
   - lower the alert to **80%**, because the steady state is 72%;
   - for a host without a mail transfer agent, add a fallback: `logger -t disk-alert` plus a check in the existing uptime probe.
2. The owner, on the host (`ssh <deploy-user>@<deploy-host>` per `HETZNER.md`):
   - install `/etc/cron.d/amm-ds-portfolio-maintenance` with a real `MAILTO`, root-owned, mode `0644`;
   - send a test mail;
   - run `df -h /` and `docker system df`;
   - append the result to `deploy/DEPLOYMENT-REPORT.md`.

   No secrets or hostnames go into git.

## Ordered steps and commit/restamp order

1. **WP-C1 + WP-C2** (no paid calls).
   - Gates: ruff check, ruff format check, mypy (`libs projects apps`), the touched project suites (02 full suite, 03, 04, 06, 08, 09, 10, 11, 12, 13, 15) and root `dvc status`.
   - Owner commits:
     - **C1** `chore(dvc): cache:false for tracked outs, lock/freeze stale stages`;
     - **C2** `refactor(02): split m5 modules, fix ranking whisker, figures stage`.
2. **WP-C3 docs.** Owner commits **C3** `docs(deploy): weekly cache prune, image retention, 80% alert`, then installs the cron on the host.
3. **P3** (04, cheapest first; it also checks the metering path). Copy, tests and regenerated short copy and registry. Owner commits **C4** `feat(04): full-test cascade at frozen tau`.
4. **P2** (09). Owner commits **C5** `feat(09): plain tool-calling baseline vs graph`.
5. **P1** (01), in this order:
   1. the set build and PREREG → owner commit **C6** `chore(01): seal final_v5 set + prereg`;
   2. the paid run plus the cross-family judge, then copy → owner commit **C7** `feat(01): final_v5 fresh sealed read + cross-family judge`.
6. **Restamp, once, after C7:**
   1. `uv run python scripts/stamp_metrics_meta.py`;
   2. `dvc commit -f` on every stage whose `metrics.json` the restamp touched (01 `evaluate_retrieval`, 04 `evaluate`, 09 `evaluate`, plus any others it reports);
   3. `uv run python scripts/stamp_metrics_meta.py --check`;
   4. root `dvc status`, as in step 1;
   5. owner commits **C8** `chore(metrics): restamp _meta after <C7 sha>`.
7. Push, then deploy per `deploy/DEPLOY.md`.
   - Before the build, run `df -h /`. If less than 12 GB is free, follow `HETZNER.md`.
   - Verify `/health` sha = C8, and that `/projects/01-rag-agent`, `/projects/04-nlp-classification` and `/projects/09-agentic-workflows` return 200.
   - Log the deploy in `DEPLOYMENT-REPORT.md`.

## Commands and gates (after every package)

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy libs projects apps
uv run python scripts/lint_story_language.py && uv run python scripts/check_docs.py
uv run python scripts/check_short_copy.py --check && uv run python scripts/check_demo_contract.py
uv run python scripts/gen_static_registry.py --check && uv run python scripts/gen_story_short.py --check
uv run python scripts/gen_route_manifest.py --check && uv run python scripts/check_headline_numbers.py --check
uv run python scripts/check_diagram_fences.py
uv run mkdocs build --strict      # after any docs edit
(cd apps/showcase-web && npm test && npm run lint && npm run build)   # after registry/short-copy regen
uv run dvc status                 # from the repo root
```

## Acceptance criteria

- [ ] The total ledger spend across P1–P3, plus any released reserve, is at most $13.00. Each run is at or under its own cap, and each run's spend is recorded in its report.
- [ ] Every paid result has its pre-stated metrics with CIs and its gate verdict. The copy uses the gate wording, whichever way the result went.
- [ ] 01: the `final_v5` set is committed before the paid run (C6 precedes C7); the qwen3.6 calibration result is reported; the headline copy cites final_v5.
- [ ] 09: a baseline arm with offline tests; paired results; README:165-167 replaced.
- [ ] 04: `llm_cascade.json` is untouched; the full-test result is on the disjoint 6,600 rows.
- [ ] Root `dvc status`: no `projects/*` stage is stale, apart from the R-c known-stale list.
- [ ] 02: the five PNGs are re-exported and viewed; no zero-length caps; modules are about 800 lines or fewer, with byte-identical figure JSON.
- [ ] `MAINTENANCE.md` is updated; the cron is installed and its output logged.
- [ ] All gates are green; `stamp_metrics_meta --check` passes after C8.

## Verification evidence required

- Ledger output (spend by phase) for each paid run. No keys.
- `dvc status` before and after, with the per-stage class decisions.
- Pytest counts per touched suite, and the `npm`/`mkdocs` results.
- The PNG paths viewed.
- `/health` sha after the deploy.

## Risks and open questions

- **OQ-K1.** If the owner means a pay-per-token Moonshot key (`LLM_BASE_URL=https://api.moonshot.ai/v1`) rather than the membership endpoint, set `USD_PER_MTOK_INPUT` and `USD_PER_MTOK_OUTPUT` to that model's card, so the ledger matches the invoice. The model must stay `kimi-for-coding`-equivalent, or P1–P3 lose comparability with the committed results. Default: the membership endpoint.
- **R1.** P1 could show final_v5 F1 well below 0.9091. That is the point of R9. The grade gain comes from the honest, fresh, cross-checked estimate, not from the number.
- **R2.** The qwen3.6 calibration can fail the 25/30 gate. Then G2 cannot pass and 01's S gains less, but the fresh sealed read still lifts it.
- **R3.** 01 still needs T or V at 9.0 to round to 9.0. With R9 alone it reaches 8.95, which rounds down. The 01 rows in WP-C1 (freeze, commit, `cache: false`) are its T lever. Do not skip them.
- **R4.** In WP-C1, a class A re-run that changes numbers is a finding, not something to fix. Stop that stage and report it.
