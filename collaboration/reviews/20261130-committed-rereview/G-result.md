# Group G result — Projects 08 + 05 (committed-tree re-review)

Date: 2026-12-01 · Scope: `cover-issues-plan.md` Group G (Items 2, 6, 11; owns `docs/llms.txt`) · Base: working tree on `main` (`2c23aa20`, including prior `G-keep-result.md` edits).
Hard constraints honored: no commits, no pushes, no `dvc.lock` edits, no `_meta` restamps, no `dvc repro`, no `seal_read`, no hosted/paid calls, no benchmarks, no edits to committed `metrics.json`, `bench_run.json`, `bench_run_repeat.json`, `sealed_access.json`, `test_episodes.json`, or `CONSOLIDATED.md`.

---

## Per-item outcomes

### Item 2 (Project 05 — BLOCKING): Stale `metrics.json` (`analysis` block missing) and `dvc.lock` mismatch
- **Status:** **done (copy disclosure) / deferred-to-OPEN_QUESTIONS (owner `evaluate` rerun + lock + restamp)**
- **Old → New:**
  - Per `cover-issues-approval.md` (no `dvc repro`, no `metrics.json` or `dvc.lock` edits, no `_meta` restamps), used the permitted copy-disclosure option in `cover-issues-message.md` item 2 and logged the owner rerun/lock/restamp step in `OPEN_QUESTIONS.md` (item 3).
  - `projects/05-ml-pipeline-churn/README.md:100-110` & `docs/projects/05-ml-pipeline-churn.md:50-55`: explicitly state that the `-434 [-508, -353]` paired bootstrap interval lives in committed `reports/sensitivity.json`, `reports/demo_payload.json`, and `reports/figures/bootstrap_ci.json`, and that committed `reports/metrics.json` predates the `analysis` block schema and is out of sync with `dvc.lock`.
- **Evidence:** `check_docs.py` exit `0`, `check_headline_numbers.py` exit `0`, `metrics.json` and `dvc.lock` byte-identical.

### Item 6 (Project 05): Unsupported CV claim, month-to-month rule baseline, logistic-at-0.5 CI, dead README HTML links
- **Status:** **done**
- **Old → New:**
  - `projects/05-ml-pipeline-churn/README.md:111-116`: replaced `"XGBoost beats the logistic family on CV business cost (the synthetic track's winner)"` → `"Model choice rests on OOF policy cost, not a CV search table. Fixed-config calibrated XGBoost posts training OOF cost $2,425 versus $2,523 for the grid-searched logistic baseline (reports/models/serving/meta.json records n_trials: 0 and no CV search table; logistic won the synthetic track)."`
  - `projects/05-ml-pipeline-churn/README.md:117-121`: added the **month-to-month rule baseline** from committed `reports/repeated_splits.json` (`median -$367.5` vs `-$391.5` for the model; model beats the rule by a median of `$23`, range `-$67` to `+$28`, and loses on `4 of 20` splits).
  - Logistic-at-0.5 bootstrap interval: already closed via the permitted copy-only option in `G-keep-result.md` item 9 (`README.md:68-73, 108-110`, `docs:21-22, 50-55`, `story.yaml:192-194, 364-369`, `DESIGN.md:61-64`).
  - `projects/05-ml-pipeline-churn/README.md:222-229`: fixed all 8 dead gitignored `reports/figures/*.html` links → committed `reports/figures/*.json`.
- **Evidence:** Project 05 pytest `69 passed in 29.47s`, `ruff check` / `ruff format --check` / `mypy` exit `0`.

### Item 11 (Project 08): Offline latency bootstrap & drift bounds, host-state claims, "exact rebuild" narrowing, README figure links & report parity test
- **Status:** **done**
- **Old → New:**
  - **Offline latency bootstrap (`src/inference_serving/bench.py:443-496`, new `reports/latency_bootstrap.json`):** deterministic 2,000-resample percentile bootstrap (seed `42`) over the 40 committed request latencies per cell in `data/bench_run.json` (zero edits to `bench_run.json` or `metrics.json`). Headline `qwen3.6` `c=1`: `p50 = 0.63 s [0.61, 0.68]`, `p95 = 0.81 s [0.77, 1.01]`.
  - **Uncertainty & drift copy (`docs/projects/08-inference-serving.md:39-45`, `story.yaml:129-135, 192`):** cites `reports/latency_bootstrap.json` (`0.81 s [0.77, 1.01]`), states that the re-measurement gate's `+6.0%` to `+20.5%` (`±20%`) run-to-run drift bounds `67.7 tok/s`, the `2.9×` / `+53%` ratios, and electricity (`≈ $0.10–$0.12/1M`), and rewords gpt-oss `"flat or slightly rising"` → `"flat within run-to-run drift"`.
  - **Host-state claims (`story.yaml:23, 40-41, 48-50, 249, 291-292, 359-361`, `docs/projects/08-inference-serving.md:27, 32-33`):** qualified `"quiet"` and `"128 GB"` as author-reported with host load and memory unrecorded in `bench_run.json`.
  - **"Exact rebuild" narrowed (`README.md:85-90`, `docs:35-38`, `story.yaml:28-29, 127-129`):** re-derives latency percentiles, token totals, and rates for all 19 cells from the 760 raw records, taking cell wall time from the stored cell.
  - **README links & offline report test:** `projects/08-inference-serving/README.md:110-125` links committed `reports/figures/*.json` (not gitignored `*.html`); `docs:18` updated to `"figure specs on GitHub"`; added `test_latency_bootstrap_matches_committed_artifact` and `test_build_report_offline_matches_committed_metrics` in `tests/test_bench_math.py`.
- **Evidence:** Project 08 pytest `21 passed in 0.96s`, `ruff check` / `ruff format --check` / `mypy` exit `0`.

---

## Gate exit codes

| Gate | Exit | Result |
|---|---|---|
| Project 08 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (12 files formatted, 7 source files clean) |
| Project 08 `uv run pytest -q -o addopts=""` | `0` | 21 passed in 0.96 s |
| Project 05 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (23 files formatted, 11 source files clean) |
| Project 05 `uv run pytest -q -o addopts=""` | `0` | 69 passed in 29.47 s |
| `uv run python scripts/lint_story_language.py` | `0` | 14 stories — 0 errors, 0 warnings |
| `uv run python scripts/check_headline_numbers.py` | `0` | 24 claims checked, 0 findings |
| `uv run python scripts/check_docs.py` | `0` | OK |
| `git diff --check` | `0` | clean |
| Protected files (`dvc.lock`, `05/08 metrics.json`, `bench_run.json`, `bench_run_repeat.json`, `sealed_access.json`, `test_episodes.json`) | `0` | 0 modified files (byte-identical) |

## Files touched by Group G

### Edited in this pass (2026-12-01)
- **Project 05:** `projects/05-ml-pipeline-churn/README.md`, `docs/projects/05-ml-pipeline-churn.md`.
- **Project 08:** `projects/08-inference-serving/README.md`, `projects/08-inference-serving/story.yaml`, `projects/08-inference-serving/src/inference_serving/bench.py`, `projects/08-inference-serving/tests/test_bench_math.py`, new `projects/08-inference-serving/reports/latency_bootstrap.json`, `docs/projects/08-inference-serving.md`.
- **Review:** `collaboration/reviews/20261130-committed-rereview/{G-result.md,OPEN_QUESTIONS.md}`.

### Pre-existing uncommitted working-tree changes in Group G scope (from 2026-11-28 `G-keep-result.md`, predating this pass)
- **Project 05:** `projects/05-ml-pipeline-churn/{DESIGN.md,story.yaml,reports/report.html}` (regenerated `report.html`, headline CI wording, literature placement, logistic-at-0.5 disclosure).
- `docs/llms.txt`: audited, no edit needed.
