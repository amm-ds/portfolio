# Group D result — Projects 01 + 10 (committed-tree re-review)

Date: 2026-12-01 · Scope: `cover-issues-plan.md` Group D (Items 7, 16) · Base: working tree on `main` (`2c23aa20`, including prior `D-keep-result.md` edits).
Hard constraints honored: no commits, no pushes, no `dvc.lock` edits, no `_meta` restamps, no `dvc repro`, no `seal_read`, no hosted/paid calls, no benchmarks, no edits to committed `metrics.json`, `sealed_access.json`, `test_episodes.json`, `projects/08-inference-serving/data/bench_run_repeat.json`, or `CONSOLIDATED.md`.

---

## Per-item outcomes

### Item 16 (Project 01): F1/precision definition, drafted lead/Limits/Reproduce, `dvc.lock` owner note, chunk-token & README fixes
- **Status:** **done (copy & script naming)** / **deferred-to-OPEN_QUESTIONS (`dvc.lock:122-126` & `failure_taxonomy.json` two-writer ownership)**
- **Old → New:**
  - **F1 / precision / recall definition:** updated `projects/01-rag-agent/story.yaml:170` and `docs/projects/01-rag-agent.md:85` to define TP (`80` answerable rows answered correctly with a cited relevant passage), FN (`12` answerable rows not answered correctly — `10` empty, `1` search miss, `1` unsupported answer), FP (`4` unanswerable rows not cleanly refused — all `4` budget stops with no answer), and TN (`24`), clarifying that precision `0.9524` (`80/84`) measures refusal precision rather than "% of shipped answers right".
  - **Drafted lead, Limits, Reproduce:** already present in working tree from `D-keep-result.md`; softened `docs/projects/01-rag-agent.md:256` from `"reproducible via dvc repro"` to `"Corpus preparation is reproducible via dvc repro prepare_corpus"`.
  - **Token-count rationale (`projects/01-rag-agent/story.yaml:105`):** replaced `"443 mean tokens vs 748 at top 5"` (wrong comparison) with `"443 mean tokens vs 1,023 at 400-token chunks and 1,928 at 800-token chunks"`.
  - **README evidence & scripts (`projects/01-rag-agent/README.md:25, 47-50`):** replaced gitignored `reports/cost_telemetry.json` with `reports/final_v3_e2e/metrics.json` (`meter` block) and named the four committed scripts (`run_e2e_eval.py`, `grade_final_v4_rerun.py`, `cross_family_judge.py`, `build_final_figures.py`).
  - **`dvc.lock:122-126` & `failure_taxonomy.json` two-writer ownership:** left untouched per no-lock-edit rule and recorded in `OPEN_QUESTIONS.md` (item 4).
- **Evidence:** Project 01 pytest `189 passed, 1 skipped in 3.03 s`, `ruff check` / `ruff format --check` / `mypy src` exit `0`.

### Item 7 (Project 10): Mixed-scale dollar convention, MDE note, clean-checkout headline gate, gitignored HTML/segment summary, figure titles
- **Status:** **done** (uncertainty bands on decile/frontier/cost charts noted as requiring an `evaluate` rerun — deferred rather than running models or altering `metrics.json`)
- **Old → New:**
  - **Mixed-scale two-arm dollar convention (`projects/10-uplift-experimentation/README.md:74`, `DESIGN.md:48-55`, `docs/projects/10-uplift-experimentation.md:40-49`):** explicitly disclosed that two-arm `inc(f) = n_t(f)·(rate_t − rate_c)` counts incremental conversions among the treated half (`≈ f·N/2`) while `mailed(f) = f·N` charges send cost on all rows; stated that the `$0.01` verdict holds on either scale, while population-scale deployment (`N/n_t ≈ 2×`) roughly doubles absolute two-arm dollars (mail-everyone `≈ $32.6k`, matching multi-arm DR's `$48,684` on 64k `≈ $32.4k` per 42,613; top-25% T vs random `≈ +$5.6k`; break-even `≈ $0.60/email`), and warned against comparing two-arm mixed-scale dollars directly against multi-arm DR dollars.
  - **MDE `0.26 pp` (`README.md:53-55`):** noted `"derived from ate_se_naive × 2.80; not stored as a separate key in reports/metrics.json"`.
  - **Clean-checkout headline gate (`scripts/check_headline_numbers.py:235-250`):** replaced reading untracked DVC `data/dataset_contract.json` with `int(m["multi_arm"]["per_arm"]["mens"]["n_rows"])` (`42,613`) from committed `reports/metrics.json`.
  - **Gitignored HTML & `segment_summary.json` + Mens AUUC + docs wording:** updated `README.md:185` (`committed .json specs; .html is gitignored`), `README.md:198` (`segment_summary.json` local/gitignored; arm-profile values committed in `eda_segment_profile.json`), `README.md:133` (explained two-arm seed `1041` `[0.77, 24.39]` vs three-arm seed `2041` `[−0.47, 24.21]`), and `docs:40` (`"Every policy number"` → `"Every learned policy"`).
  - **Descriptive-only figure titles (`src/uplift_experimentation/evaluate.py:746, 860, 1045` & `reports/figures/{qini_curves,profit_frontier,recommended_arm_distribution}.json`):** updated all three to conclusion-led titles while keeping figure `data` 100% byte-equal.
- **Evidence:** Project 10 pytest `71 passed in 20.61 s`, `ruff check` / `ruff format --check` / `mypy src` exit `0`, `check_headline_numbers.py` exit `0`.

---

## Gate exit codes

| Gate | Exit | Result |
|---|---|---|
| Project 01 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (46 files formatted, 22 source files clean) |
| Project 01 `uv run pytest -q -o addopts=""` | `0` | 189 passed, 1 skipped, 1 warning in 3.03 s |
| Project 10 `uv run ruff check src tests` / `ruff format --check` / `mypy src` | `0` | 0 errors (26 files formatted, 15 source files clean) |
| Project 10 `uv run pytest -q -o addopts=""` | `0` | 71 passed in 20.61 s |
| `uv run ruff check scripts/check_headline_numbers.py` / `ruff format --check` | `0` | All checks passed |
| `uv run python scripts/check_headline_numbers.py` | `0` | 24 claims checked, 0 findings |
| `uv run python scripts/check_docs.py` | `0` | OK |
| `uv run python scripts/lint_story_language.py` | `0` | 14 stories — 0 errors, 0 warnings |
| `git diff --check` | `0` | clean |
| Protected files (`dvc.lock`, `01/10 metrics.json`, `sealed_access.json`, `test_episodes.json`, `08/bench_run_repeat.json`) | `0` | 0 modified files (byte-identical) |

## Files touched by Group D

### Edited in this pass (2026-12-01)
- **Project 01:** `README.md`, `story.yaml`, `docs/projects/01-rag-agent.md`.
- **Project 10:** `README.md`, `DESIGN.md`, `docs/projects/10-uplift-experimentation.md`, `src/uplift_experimentation/evaluate.py`, `reports/figures/{qini_curves,profit_frontier,recommended_arm_distribution}.json` (layout title only, `data` byte-equal).
- **Scripts & review:** `scripts/check_headline_numbers.py`, `collaboration/reviews/20261130-committed-rereview/{D-result.md,OPEN_QUESTIONS.md}`.

### Pre-existing uncommitted working-tree changes in Group D scope (from 2026-11-28 `D-keep-result.md`, predating this pass)
- **Project 01:** `story.yaml` (plain-language lead, R0→S3 Wilson-overlap caveat), `docs/projects/01-rag-agent.md` (plain-language lead, Limits & Reproduce sections).

---

## Gap close (item 7 bands and titles)

- **Uncertainty bands option chosen:**
  - **`profit_frontier.json` (`f = 0.25` operating point):** Added the committed 95% paired-bootstrap error bar (`[$4,430, $9,370]`, `array: +2,532.08`, `arrayminus: -2,407.98`) from `reports/metrics.json` → `analysis.ci.policies.t_learner.profit_at_budget_ci` onto the recommended 25% budget star marker in `evaluate.py:profit_figure`.
  - **Omitted unpersisted bands (not fabricated):** Continuous bands across all fractions `f ∈ [0, 1]` on `profit_frontier`, per-cost sweep bands on `cost_sensitivity`, and per-decile binomial SEs on `uplift_by_decile` cannot be computed from committed artifacts because `metrics.json` `analysis.deciles` omits per-decile `p_t`/`p_c` and `data/scores.parquet` is DVC-tracked and not committed. Recorded in `collaboration/reviews/20261130-committed-rereview/OPEN_QUESTIONS.md` (item 5) and disclosed in `projects/10-uplift-experimentation/README.md`, `story.yaml`, and `docs/projects/10-uplift-experimentation.md`.
- **Dynamic metric-driven titles & script regeneration:**
  - `projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py`: replaced hardcoded `"$16.1k"`, `"$0.01/send"`, `"25%"`, `"+$2,812"` in `profit_figure` (`:894-908`) with values computed from `curves`, `budget_profits`, and `cfg`; replaced hardcoded `"76%"`, `"20%"`, `"4%"` in `recommended_arm_figure` (`:1081-1085`) with values formatted from `shares`; wired `budget_ci=ci_meta["policies"]` at `:1506`. (`qini_figure` already had zero hardcoded numeric literals.)
  - `projects/10-uplift-experimentation/scripts/rebuild_committed_figures.py`: regenerated `reports/figures/recommended_arm_distribution.json` (data verified byte-equal to `HEAD`) and `reports/figures/profit_frontier.json` directly via `evaluate.py` without hand-editing any JSON.
- **Files changed:**
  - `projects/10-uplift-experimentation/src/uplift_experimentation/evaluate.py`
  - `projects/10-uplift-experimentation/scripts/rebuild_committed_figures.py`
  - `projects/10-uplift-experimentation/reports/figures/{profit_frontier,recommended_arm_distribution}.json`
  - `projects/10-uplift-experimentation/{README.md,story.yaml}`
  - `docs/projects/10-uplift-experimentation.md`
  - `collaboration/reviews/20261130-committed-rereview/{D-result.md,OPEN_QUESTIONS.md}`
- **Verification (all exit `0`):**
  - `cd projects/10-uplift-experimentation && uv run pytest -q -o addopts=""`: `71 passed in 34.46 s` (exit `0`)
  - `uv run ruff check src tests scripts` / `uv run ruff format --check src tests scripts` / `uv run mypy src` (Project 10): exit `0` (`28 files formatted`, `15 source files clean`)
  - `uv run python scripts/check_headline_numbers.py`: exit `0` (`24 claims checked, 0 findings`)
  - `uv run python scripts/check_docs.py`: exit `0` (`check-docs: OK`)
  - `uv run python scripts/lint_story_language.py`: exit `0` (`14 stories — 0 errors, 0 warnings`)
  - `uv run python scripts/check_figure_axes.py` / `check_figure_budget.py` / `git diff --check`: exit `0`
  - `projects/10-uplift-experimentation/reports/metrics.json` & all `dvc.lock` files remain byte-identical to `HEAD`.
