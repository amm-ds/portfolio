# Implementation handoff: post-Wave-3 fixes (F1–F7) and grade-lift items

Date: 2026-12-09
Designer: Claude Code
Executor: Kimi Code
Status: **approved (owner, 2026-12-09).** D1 = Option A (full fix with re-run). D2, D3 and D5 are approved: WP1, WP2, WP3 and WP5 are all in scope. WP4 stays an owner action.
Source design: `collaboration/designs/20261209-post-wave3-fixes/01-design-brief.md`
Source review: `collaboration/reviews/20261209-post-wave3-rereview/GRADES.md` (findings F1–F7)
Base commit: `484c4aca` (main = origin/main)

## Objective

Fix the F1 validation-split defect in project 07 and re-derive everything downstream of it. Fix the copy and figure defects F2, F3 and F5. Remove the hygiene debt F6 and F7. Then, on separate approval, run the cheapest grade-lift items for the projects still below 9.0. Every public number must come from a committed artifact produced by a script in this round or earlier.

## Hard constraints

- No git mutations. Leave changes in the working tree. The owner commits, pushes and restamps `_meta`.
- Do not hand-edit `dvc.lock`, `_meta`, registries, `storyShort.ts`, or generated diagram files. Regenerate them through their scripts.
- Never type a number into copy unless it is in a committed JSON key or a committed script output from this round.
- Do not touch the sealed or protected artifacts: 01 sealed sets, 04 `reports/llm_cascade.json`, 15 `sealed_access.json` / `test_episodes.json`, and 02 `groups.ensemble.rule`.
- No hosted or paid API calls. The HF download in WP3 is free, public and allowed.
- If a step needs anything not listed here, stop and write `OPEN_QUESTIONS.md` in this folder.

## Order of work

WP2 and WP3 can run first, because they are cheap and independent. WP1 is the long run, so start its re-run early once its code and test are done. WP5 runs only on per-item approval.

| WP | Needs | Projects | Runs | Projected grade effect |
|---|---|---|---|---|
| WP1 F1 time split + re-run | D1 | 07 | yes (HPO, local CPU) | 07 8.8 → about 9.0–9.1 |
| WP2 copy/figure F2, F3, F5 | D2 | 01, 10, 13 | 13 figure re-render only | 01 8.9 (L 9.1), 10 8.9 → 8.91, 13 8.9 → 8.93 |
| WP3 hygiene F6, F7 | D3 | 01, 04, 05, 06, 07 | 05 `evaluate` | Q/T +0.1 on 05, 06, 04, 01 |
| WP4 F4 lock vs `_meta` | D4 (owner action) | all | none by Kimi | process only |
| WP5 grade-lift runs | D5, per item | 13, 05, 04, 10, 03, 02 | yes | see WP5 |

---

## WP1 — 07: make validation temporal (F1)

**Approved: D1 = Option A.** Do all of WP1. The Option B wording in step 1.8 does not apply.

### Facts this rests on (reproduced on `data/features/train.parquet`)

- The train table is sorted by `(zone_id, ts)` (`src/mobility/features.py:40`): 1,698,120 rows over 265 zones.
- `tail(500_000)` keeps zones 187–265 only.
- The HPO validation block is 16 zones over 2024-01-08 → 2024-09-30. 100% of its rows fall at or before the last fit timestamp.
- NN early stopping validates on 53 zones over the same range.

### Steps

1.1 **Helper (one place).** In `src/mobility/model.py`, add:

```python
def _time_ordered(frame: pl.DataFrame) -> pl.DataFrame:
    """Rows in (ts, zone_id) order so any tail/split is a time cut, not a zone cut."""
    return frame.sort(["ts", "zone_id"])


def _temporal_val_split_ts(
    ts: np.ndarray | pl.Series, *, val_frac: float = 0.2, gap_hours: int = 24
) -> tuple[np.ndarray, np.ndarray]:
    """Fit = ts < val_from - gap; val = ts >= val_from; val_from on unique timestamps."""
```

- Compute `val_from` from the sorted unique timestamps, at position `floor((1 - val_frac) * n_unique)`.
- Raise `ValueError` if either side is empty.
- Return integer index arrays into the frame as passed. It must work on any row order.
- Then delete `_temporal_val_split(n, gap)`. If something outside these files imports it (grep first), keep it only as a deprecated wrapper that raises. No silent index split may remain.

1.2 **Caps become time caps.** Apply `_time_ordered` **before** any `tail(...)`:
- `model._bounded_train` (`:41-48`)
- `model._nn_data` (`:208-211`)
- `tune._hpo_window` (`:46-57`)
- `arms._hpo_window` (`:95-109`)
- `arms.fit_arm_pair` (`:154-157`)

Fix the "most-recent slice" log lines so they print the resulting `ts` range and zone count.

1.3 **Splits.** Replace each index split with `_temporal_val_split_ts(train["ts"])`:
- `tune._hpo_window` (`:56`)
- the NN path in `tune.py` (`:127-128`; `_nn_data` must return the `ts` array, or its frame must be time-ordered and expose `ts`)
- `arms._hpo_window` (`:102`; drop the direct `TimeSeriesCV` use)
- `model.py:257`

All HPO arms (`gbm_tuned`, `xgb_tuned`, `lgbm_tuned`, `nn_tuned`) must see the **same** fit/val window, because selection compares their `best_val_mae`.

1.4 **Bounds.** `tune._val_window_bounds` and the `arms` bounds dict must report `fit_until = max(ts[fit_idx])` and `val_from = min(ts[val_idx])`. Add `n_zones_fit`, `n_zones_val` and `gap_hours`. Remove the `- 25` row arithmetic.

1.5 **`portfolio_core.timecv`.** Docstring only. Add to `TimeSeriesCV`'s docstring: "Indices are positions; the guarantees hold only if rows are in time order. Panel data must be time-sorted or split on timestamps." No behaviour change.

1.6 **Tests** in `projects/07-open-data-mobility/tests/`:
- Replace `test_temporal_val_split_has_embargo` (`test_model.py:68`) with a **multi-zone** fixture: at least 5 zones × 30 days hourly, stored in `(zone_id, ts)` order as `features.py` writes it. Assert that:
  - `val_ts.min() >= fit_ts.max() + 24h`;
  - every zone appears in both fit and val;
  - the split is identical if the fixture is shuffled.
- Rewrite `test_bounded_train_keeps_most_recent` on the same multi-zone fixture. After the cap, every zone is present and `min(ts)` rose.
- Add a test that `tune._hpo_window` and `arms._hpo_window` return the same window on the fixture. Monkeypatch `cfg.features_dir` to a tmp parquet.
- Add a smoke test for `scripts/val_paired_intervals.py` on the fixture. This also covers part of F7.

1.7 **Re-run** (local, long). From `projects/07-open-data-mobility`:

```bash
uv run dvc repro tune train-baselines train-arms train-nn evaluate aligned-naive transfer build-serving-artifact dashboard
uv run python scripts/val_paired_intervals.py
```

- Use the stage names as listed in `dvc.yaml`. If the DVC cycle exclusion noted in earlier rounds blocks `dvc repro`, run the same `mobility.cli` commands in stage order and record that in the report.
- Do **not** change Optuna trial counts, search spaces, seeds or `select_serving_arm`. The selection rule is pre-registered as unchanged.
- Add `val_paired_intervals.py` as a DVC stage (deps: the script, `hpo_*.json`, `train.parquet`; out: `reports/validation_paired_intervals.json`, `cache: false`).

1.8 **Copy.** Regenerate from the new `metrics.json`, `hpo_*.json` and `validation_paired_intervals.json`. Every number at every site below must match the new files.
- Sites: `README.md:47,78`; `story.yaml:30,78-79,176,383,498` and every headline number (4.68 MAE, −8.4% / −15.0%, 12.2% / 18.5%, 3.165 / 3.173 / 3.182); `docs/projects/07-open-data-mobility.md:21,31,50,93,180`; and the `gbm_vs_nn.png` caption.
- Wording to use (Option A): "time-ordered validation on the last ~20% of the training hours (all 265 zones), with a 24-hour gap before it". Do not use "embargoed" unless the gap is described in the same sentence.
- `story.yaml:30`: there is **no** gap between tuning and the Q4 test months, so say "tuning never sees the Q4 test months" instead.
- Docs `:180`: replace "carry no validation bootstrap CI" with the new interval result, or delete it.
- Add one limitation line: "Before 2026-12, validation split zones rather than time (fixed; earlier selection margins are superseded)." Truth-in-copy requires stating the correction. Keep it to one line.
- If the served arm changes, say so in the headline area and update `select_serving_arm`'s output files, not the rule.
- Option B wording, used only if D1 = B: "a cross-zone holdout (zones 187–265, the same months as fit), not a temporal one".

1.9 **Generated surfaces.**

```bash
(cd apps/showcase-web && node scripts/mermaid-to-flow.mjs)  # regenerates diagrams/auto/07-*.ts from story.yaml
uv run python scripts/gen_story_short.py
uv run python scripts/gen_static_registry.py
uv run python scripts/gen_route_manifest.py
uv run python scripts/check_headline_numbers.py --check
```

Check `apps/showcase-web/scripts/mermaid-to-flow.mjs`'s own usage line for its exact arguments before running it.

### WP1 acceptance

- [ ] No index-based split or `tail` on zone-sorted data remains (`grep -n "tail(\|_temporal_val_split(" src/mobility` shows only time-ordered call sites).
- [ ] The new multi-zone tests fail on `484c4aca` code and pass after the change. Show both runs.
- [ ] `validation_paired_intervals.json` has `n_zones_val == 265`, `val_from - fit_until >= 24h`, and a `val_from` in September 2024.
- [ ] The headline and selection copy matches the new artifacts. `check_headline_numbers.py --check` reports 0 findings.
- [ ] The report states the old and new `best_val_mae` per arm, the served arm before and after, and the old and new test MAE and gains.

---

## WP2 — Copy and figure fixes (F2, F3, F5) — needs D2

2.1 **01 (F2).** At `projects/01-rag-agent/story.yaml:210`, `README.md:269-273` and `docs/projects/01-rag-agent.md:233-237`:
- Keep the promotion-run counts (`85 → 87 of 92`, `0.8804`) as the promotion result.
- Introduce the replay separately: "A paired retrieval-only replay re-ran both retrievers (`reports/retrieval_r0_vs_s3_mcnemar.json`). It measured S3 at 88/92 recall@5 and 0.891 all-articles@5, one question more than the promotion run on each. On that replay, recall@5 is not significant (p = 0.375; 4 vs 1 discordant; 95% CI [−0.011, 0.087]), and all-articles@5 moves 0.815 → 0.891 (9 vs 2; p = 0.065; CI [0.011, 0.152])."
- Do not explain why the replay differs unless a committed artifact shows it.

2.2 **10 (F3).** Replace `projects/10-uplift-experimentation/README.md:54-56` with the stored value: "minimum detectable effect at 80% power, α = 0.05: 0.20 pp (`analysis.power.mde`, control-rate variance in both arms). The unpooled form (`ate_se_naive × 2.80`) gives about 0.26 pp." Grep `story.yaml` and `docs/projects/10-*.md` for other MDE mentions and align them the same way.

2.3 **13 (F5).** In `projects/13-model-serving/src/model_serving/figures.py:193-200`:
- Title: `f"Native p50 is lower at every concurrency level (ONNX ×{min(ratios):.2f}–×{max(ratios):.2f})"`. Compute it from the data. Assert in code that ONNX is slower at every level, and fall back to a neutral title if not.
- Subtitle: "x-labels" becomes "point labels".
- Re-render with `uv run --python 3.12.9 python -m model_serving.cli report --params-file params.yaml`. It must not re-run the benchmark: confirm it reads committed benchmark JSON. Then view the PNG and confirm nothing is clipped.
- Update any test that pins the old title.

### WP2 acceptance

- [ ] `lint_story_language.py`, `check_short_copy.py --check` and `check_headline_numbers.py --check` are clean.
- [ ] The 13 PNG has been viewed, and the title states the direction.

---

## WP3 — Hygiene (F6, F7) — needs D3

3.1 **05 (F6).** In `projects/05-ml-pipeline-churn/src/churn_pipeline/evaluate.py:270`, `paired_bootstrap_cost_delta` returns `deltas` (2,000 floats). The figure at `:303` (`bootstrap_ci_figure`) histograms them.
- Keep `deltas` in memory for the figure, but strip `deltas` from both `cost_delta_ci` and `cost_delta_ci_logreg` before `metrics.json` is written.
- If any code path rebuilds the figure from `metrics.json` (grep `cost_delta_ci` in `cli.py` and `report*`), write the vectors to `reports/bootstrap_deltas.json` instead. Declare it as a DVC out with `cache: false`, and read it from there.
- Re-run with `uv run --python 3.12.9 python -m churn_pipeline.cli evaluate --params-file params.yaml`, or `dvc repro evaluate`. `metrics.json` should shrink by about 4,200 lines. Every other key must be numerically identical, because the bootstrap is seeded: diff and show this.

3.2 **04 HF pin (F7).** In `src/nlp_classification/sota_reference.py:54-55`:
- Pass `revision=<commit sha>` to both `from_pretrained` calls. Resolve the sha once with `huggingface_hub.model_info("textattack/distilbert-base-uncased-ag-news").sha`, put it in `params.yaml` or a module constant, and record `checkpoint_revision` in `reports/distilbert_full_test_7600.json`.
- Re-running the reference is **not** required. If you do re-run it, all numbers must be unchanged; if they change, stop and report.

3.3 **Tests for the Phase 2 scripts (F7).** Add one fast test per script, using tiny fixtures and no network:
- `01 scripts/retrieval_mcnemar.py`: the contingency and exact McNemar p on a hand-built 2×2. Include the known case 4 vs 1 → p = 0.375.
- `04 sota_reference.py`: the scoring and paired-ΔF1 function on fake logits. Do not download the model.
- `06 multiseed.py`: the aggregation (mean ± sd, max) on fake per-seed results.
- `07 val_paired_intervals.py`: covered by WP1 step 1.6. If WP1 is not approved, test the block and cluster bootstrap on a fixture.

If a script has no importable function to test, extract the pure function. Make no other refactor.

3.4 **DVC stages.** Add a stage only for 07's script, in WP1. For 01, 04 and 06, record `generated_by`, the inputs' sha256 and (for 04) `checkpoint_revision` in each JSON, which most already do. DVC stages for them are out of scope.

### WP3 acceptance

- [ ] 05 `metrics.json` has no list longer than 100 elements. Other keys are unchanged (diff shown). The `bootstrap_ci` figure is unchanged (viewed).
- [ ] The project suites for 01, 04, 05, 06 and 07 pass, with counts **up** from `GATES.md` (01: 189, 04: 94, 05: 69, 06: 176, 07: 71).

---

## WP4 — F4, lock vs `_meta` (owner action, D4)

Kimi does not change anything here. Recommendation for the owner: after `stamp_metrics_meta.py` restamps, run `uv run dvc commit -f <stage>` in each project for the restamped stages, so `dvc.lock` matches the committed bytes. Then `dvc status` is clean and becomes a valid staleness check again. Alternatively, move `_meta` to a sidecar, which is a larger change. In the WP1/WP3 completion report, Kimi lists the stages whose outputs changed, so the owner knows which to commit.

---

## WP5 — Grade-lift runs (approved; run in table order after WP1–WP3)

Ordered by expected grade gain per hour of work. Each item lists what moves.

| # | Project | Work | Moves | Projected overall |
|---|---|---|---|---|
| 5.1 | 13 | **R10 thread-matched rerun.** Set the ONNX `intra_op_num_threads=1` to match `lgbm.py:25` `num_threads: 1`, or run both at N threads. Repeat the benchmark ≥ 5 times and report p50/p95 with a bootstrap or repeat-spread CI. Drop or caveat the knee if the points are non-monotone. | S 8.2 → about 8.8 | 8.93 → about 9.0–9.1 (with WP2 F5) |
| 5.2 | 04 | **V fixes.** Give the cascade figure a 0–1 accuracy panel a zoomed axis or annotated deltas. Make the confusion-matrix orientation explicit (true = rows, predicted = columns) and label it. Re-render through the project's figure command. | V 8.8 → 9.0 | 8.91 → about 9.0 |
| 5.3 | 10 | **V/T items.** Re-check the deciles and cost-sweep figures now that R8's CIs exist: draw the CIs if they are not yet drawn. Replace the hard-coded `revenue_per_conversion` (`params.yaml:13`) for three-arm results with the committed `analysis.cost_model.measured_revenue_per_conversion_three_arm`, if not already done. Verify before changing. | V/T → 9.0 | 8.91 → about 9.0 |
| 5.4 | 05 | **Rebuild the figures.** Render PNGs for the 6 "spec only" README rows (`README.md:230-235`) from their committed JSON specs, using the repo's figure renderer (the same path other projects use). Link the PNGs. Fix the figure defects the captions currently describe (the contact-everyone jump, the PR trace) at the source, not in the captions. | V 8.2 → about 8.8 | 8.74 → about 8.9 |
| 5.5 | 03 | **R7.** Add VUS-PR (a published definition, from TSB-UAD / Paparrizos et al. 2022) and a strong univariate baseline (for example, a seasonal-naive residual or a matrix-profile discord) on the same NAB series, with the existing paired bootstrap. | S 8.7 → about 9.0 | 9.05 → about 9.1 (removes the thin margin) |
| 5.6 | 02 | **R3.** A paired block-bootstrap interval for the 0.0009 blend-over-store edge, from committed per-series errors if they exist. Otherwise a scoped re-score, with no refit. Also O2: give `evaluate_m5_full` a lock entry, or `cache: false`. | S 8.5 → about 8.8, T +0.1 | 8.84 → about 8.9 |
| — | 01 | R9 (sealed set, cross-family judge) is the only route past 8.9. It is outside this round unless the owner opens it. | | |

Rules that apply to every WP5 item:
- Pre-state the metric and the comparison in the completion report before running.
- Report the result whatever it is. A null or worse result goes into the copy as-is.
- Regenerate copy and generated surfaces as in WP1 step 1.9.

---

## Commands and gates (run what was touched; all for the final report)

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy libs projects apps
OMP_NUM_THREADS=1 uv run pytest projects/<NN> -q          # each touched project
uv run pytest libs/portfolio-core -q                       # WP1 docstring touch
uv run python scripts/lint_story_language.py
uv run python scripts/check_headline_numbers.py --check
uv run python scripts/check_docs.py
uv run python scripts/check_short_copy.py --check
uv run python scripts/check_demo_contract.py
uv run python scripts/gen_static_registry.py --check
uv run python scripts/gen_story_short.py --check
uv run python scripts/gen_route_manifest.py --check
uv run python scripts/check_diagram_fences.py
uv run mkdocs build --strict                               # docs pages changed
cd apps/showcase-web && npm test && npm run lint && npm run build   # diagram/short-copy regenerated
```

`stamp_metrics_meta.py --check` will fail on regenerated `metrics.json` until the owner restamps. List the affected files; do not restamp.

## Generated artifacts (regenerate, never hand-edit)

- 07: everything under `reports/` from the WP1 re-run; `reports/validation_paired_intervals.json`; the 07 diagram TS; story short copy; registry; route manifest.
- 13: the `backend_comparison_slope.png` re-render (and `report.html` if the report command rewrites it).
- 05: `reports/metrics.json`, `report.html`, and the figures touched by the `evaluate` re-run.
- `dvc.lock` entries change only through `dvc repro` or `dvc commit` run by the tools. Never edit them.

## Verification evidence required (completion report: `collaboration/reviews/20261209-post-wave3-rereview/EXEC-result.md`)

- For each WP: the files changed, the commands run, and their exit status and output tail.
- WP1: the old and new `hpo_*.json` `best_val_mae`; the old and new served arm; the old and new test MAE and naive gains; the new validation window (`fit_until`, `val_from`, zone counts); the failing-then-passing test runs; and wall time.
- WP2: the 13 PNG path, viewed. Before and after copy lines for 01 and 10.
- WP3: the 05 `metrics.json` line count before and after, and a diff showing the other keys unchanged; the pinned HF sha; and the new test counts.
- The list of `metrics.json` files that need an owner restamp and `dvc commit`.
- Anything skipped, with the reason.

## Risks and open questions

- **WP1 may make 07's headline worse, or change the served arm.** That is acceptable and must be reported plainly. The grade rewards a correct split more than a flattering number.
- WP1 runtime: HPO on a 500k-row time window across all zones may be slower than on the zone-sliced window, because there is more heterogeneity. If one arm exceeds 3× its previous wall time, stop and report. Do not cut trials.
- Time-ordered rows change `_nn_data` normalisation statistics only through the capped slice. That is intended, but note the mu/sigma change in the report.
- The cause of F2's 87-vs-88 difference is unexplained. If the owner wants it explained, that is a separate investigation (rerank determinism), not part of this round.
- F4 stays open until the owner acts on D4. Until then, `dvc status` is not a valid staleness signal. Reviewers should use regenerated content instead.
