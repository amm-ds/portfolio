# Fix list from the Opus re-review (before commit)

Date: 2026-11-27. For Kimi (implementation lane). Owner approved "fix first".
Source: `collaboration/reviews/20261127-grade-review-all/CONSOLIDATED.md` (re-review table).

## Hard constraints

- No `dvc repro` for any project (unscoped or scoped). No `seal_read`. No hosted or paid calls.
- No new sealed reads. No re-measurement or benchmark runs.
- Do not edit `dvc.lock` by hand. Do not restamp `_meta` (owner does that after commit).
- Do not commit. Do not push.
- Change only the files listed. Copy fixes must not change any metric value.
- After edits: run the gates in section 4 and report exit codes.

## 1. Code fixes (these change behaviour or output)

**C1. Project 12: permutation sign bug.**
- `projects/12-tabular-ml-lifecycle/src/tabular_ml_lifecycle/features.py` ~lines 231–235.
- `permutation_importance(..., scoring="neg_mean_absolute_error")` already returns the MAE increase. The code negates it, so every stored value is negative.
- Fix: store the importance without the negation. Update the test that asserts the sign, if any.
- Then re-check the copy claim "orders lag_24 and lag_168 differently" and remove it if the corrected order matches MI (168 h > 1 h > 24 h; MI order 1.00 / 0.88 / 0.78). Locations: `story.yaml:160, 341–342`; `docs/projects/12-tabular-ml-lifecycle.md:42–43`.
- Affected payload: a new analysis key or a corrected field in `reports/metrics.json`. Do not overwrite the `_meta` block. If a payload value changes, state which key changed in your report.

**C2. Project 12: stale and false epoch and design lines.**
- `story.yaml:409–410` says per-variant epoch counts are not committed. They are: `analysis.ablation_post_freeze_diagnostics[*].epochs_run` (26 / 150 / 47). Rewrite to cite them.
- `DESIGN.md:30` says the current run drops atemp and "correction needs a rerun". Stale vs v2. Rewrite to the v2 state.

**C3. Project 13: latency figure line order.**
- `projects/13-model-serving/src/.../figures.py:34`: `levels` is built from the dict key order (c1, c16, c4, c64). Sort numerically.
- Also fix the same pattern at `figures.py:163` (slope figure).
- Add a test in `tests/test_figures.py` that asserts the x-values are increasing.
- Re-render the PNG(s). Check the subtitle is not cut off, and the y-axis unit note is present.

**C4. Project 03: page-share analysis dropped on re-run.**
- `nab_page_analysis.py` rewrites `reports/nab_sweep.json`, and no DVC stage tracks that output. Re-running `cli nab-sweep` (`nab_sweep.py:352`) drops the `analysis` key.
- Fix: write the page-share analysis to its own committed file (`reports/nab_page_analysis.json`) and point the copy at it. Do not change the values.
- Only if the fix is small; otherwise report it and leave the copy as is.

**C5. Project 15: no code change needed**, but the analysis stage has no `dvc.lock` entry. Leave it. The owner decides this. Do not touch.

## 2. Copy fixes (no metric change)

**Project 01**
- `story.yaml:178`: "hold steady" is contradicted by the v4 rerun. State 24/28 (v3) and 11/28 (v4 rerun, 17 budget stops) in the same sentence.
- Objectives table (`story.yaml:41` area): add the same caveat to the 24/28 row.

**Project 02**
- `README.md:214`: `dvc repro` covers the synthetic track only, not UCI. Change to "synthetic track only".
- `story.yaml:186` and `docs/projects/02-demand-forecasting.md:69–70`: "over the 42,840 nodes" → "over the 41,957 valid nodes" (`headline_interval.json`, `n_valid_nodes`).
- `docs/projects/02-demand-forecasting.md:19–20`: "one command" next to multi-day runtime. Say "multi-day extended run".

**Project 03**
- `story.yaml:2` (short version) and `docs/projects/03-anomaly-detection.md:7`: "9 NAB series … 1,609 alerts" mixes scopes. 1,609 is the total over 12 series. Say "12 series, 1,609 alerts" or restate per scope.
- `docs/projects/03-anomaly-detection.md:40–46`: add the threshold-chosen-on-test caveat (present in story and README).

**Project 04**
- Docs `:11–13`, `:67–70`; `README.md:85–89`: the interval [−0.0081, +0.0060] and McNemar (b=6, c=7) belong to the replication's −0.0011 delta, not the committed +0.001 gain. Attribute them correctly.
- Docs `:6`: say the headline cascade decision flips on re-run and holds only within the 0.003 tolerance; say the bounded-test gate still improves in the replication and only fresh non-regression fails.

**Project 05**
- `README.md:161–164`: delete "every train re-runs selection and rewrites the file". With `model_family: xgboost` selection is skipped (`cli.py:275`). Say selection runs only for `auto`.
- `README.md:46–55`, `SERVING.md:29`: Optuna claims for a run with `n_trials: 0`. Reword to say the committed run did not run the search.
- `README.md:39`: ASCII pipeline ends at LogisticRegression; served model is XGBoost. Fix.
- Story `:250–252` and docs: add the contract-rule margin (median −23 per split, range −67 to +28, 4 of 20 losses), and add the baseline to the docs page.

**Project 06**
- `docs/index.md:25` and `docs/projects/index.md:18`: "within 4.23% of best-known solutions on all 56" → "mean gap 4.23% to best-known across 56 instances (worst 19.48%)". Keep the cell within the schema cap; run `gen_story_short`.
- `story.yaml:273–275` and `docs/projects/06-routing-optimization.md:71–73`: remove "with more trucks" from the frontier sentence (vehicles are not tracked there); add the 10 s mean (0.89%).
- `story.yaml:3, :21, :390`; `README.md:55`: "within 4.2%" → "mean 4.2% above best-known".

**Project 07**
- Headline stays 15.0% against the aligned 24 h baseline. Add one sentence: against the aligned 168 h baseline (MAE 5.107) the served GBM is 8.4% better; xGB 12.2%. `docs/projects/07-open-data-mobility.md:61–63`; `story.yaml:379–387`.
- `docs/projects/07-open-data-mobility.md:58–59`; `story.yaml:375–376`: TemporalNet rows show "−15.5%" and "−20.5%" against the stored lag. State that the neural nets do not beat the aligned baselines (5.510 vs 5.504; 5.178 vs 5.107), with the row-set caveat (584,855 vs 584,590).
- `docs:107`, `README.md:161`, `story.yaml:435`: "ΔMAE vs naive −34.6%" → add "vs stored 25 h lag".
- `docs:23–24`, `story.yaml:79–80, 455–456`, `README.md:46–47`: issue-time wording. `features.py:3–5` makes lag_1 the latest completed hour at issue time. Reword to match the code.
- Figure caption (`docs:65`, `story.yaml:17–18`): the figure shows only the stored 25 h naive. Say so, or add the aligned reference lines (new analysis, no new run).

**Project 08**
- Public docs page (`docs/projects/08-inference-serving.md`) and `README.md:52–68`: add the re-measure STOP verdict, the OLLAMA_NUM_PARALLEL note, the tokenizer caveat, and the note that the GSM8K path is unused.
- `story.yaml:313`: "disagreed by 12.7%" is not derivable. Use the value from `reports/remeasure_gate.json` (state its basis), or use 12.1% with its basis.
- `story.yaml:315`: drop "The 8.8 single-host grade" from reader copy.
- `docs:21–23`: "describe real traffic, not a lab proxy" → it is 8 synthetic prompts. Reword.
- `docs:90–91`: "c=8 costs roughly 8x on every arm" → state the actual ratios (5.5×, 6.2×, 6.4×, 9.6×).

**Project 09**
- `docs/projects/09-agentic-workflows.md:185`: "all 12 hosted held-out tasks ran 9.0–40.9 s" → 10 hosted tasks (the 12 latency passes are 10 hosted plus 2 local).
- `docs/projects/09-agentic-workflows.md:115`: "see Repeat stability below" → "see Held-out live repeats (2026-11-26)".
- `docs/projects/09-agentic-workflows.md:7–11`: remove the repeated headline.
- `story.yaml:2`: add that h08's deadline miss also failed the refusal grader.

**Project 10**
- `projects/10-uplift-experimentation/MODEL_CARD.md:52` and `README.md:158`: "magnitudes about 3–4× hot" → "spread 3–4× too wide; planning money about 2× hot vs DR (best-arm $35.5k vs $18.0k at the 25% budget)".
- `DESIGN.md:71` ("~2×") and `DESIGN.md:12` ("minutes"): fix to match the corrected copy.
- `DESIGN.md:114` (`_meta.cuped_multivariate`): change to `analysis.cuped_multivariate`.
- `power.py:9–10` docstring: "Fleiss-style" and "conservative relative to the pooled-rate form" are wrong (pooled gives 3,065, unpooled gives 3,062). Reword to the unpooled form.
- `docs/projects/10-uplift-experimentation.md:94` "The pipeline is deterministic": cite a test or delete.
- `README.md:54`: "smallest effect this audience could ever resolve" → "minimum detectable effect at 80% power, α = 0.05 (about 0.26 pp)".

**Project 11**
- Parity copy: either (a) reword to "cross-engine rows checked after the run, not gated" in every place listed, or (b) stop and report, if (a) is not owner-approved. Default to (a). Places: `docs/projects/11-data-engineering.md:19, 33–34`; `story.yaml:16, 21, 111, 390, 422`; `README.md:139–140, 195, 206`.
- `README.md:117–119`: "29–44× on CSV, group-by, and window" → per-engine ranges (DuckDB CSV is 15.2×).
- `docs/projects/11-data-engineering.md:32`: "pandas 2.x" → "pandas 2.3.3".
- Add the column-pruning asymmetry (story.yaml:146–149) to docs and README.

**Project 12**
- See C1 for the permutation claim. Also add the naive-baseline provenance line: the parquet is DVC-tracked and its MD5 does not match `dvc.lock:72`; state this.

**Project 13**
- `DESIGN.md:76`: "291 MB vs 6,466 MB" → "292 MB vs 1,060 MB" (committed values).
- Threading asymmetry: state that the effect is unmeasured and that no thread-matched rerun exists.
- Batch cells: say the 60 requests are sent at once (`bench.py:287–288`), which explains the batch latency.

**Project 15**
- `story.yaml:126`, `MODEL_CARD.md:47`, `docs/projects/15-dynamic-pricing-rl.md:77`: "statistically tied" → "not distinguishable from zero".
- `README.md:30–31, 74–87`: mention `reports/gap_by_slice.json` and add `python -m dynamic_pricing.analyse_gap_by_slice` to the Reproduce block.
- `story.yaml:126`: name the source of "all 2,000 resamples" (`gap_by_slice.json` `resamples_below_zero`).

## 3. Not in this round

- Owner decisions: project 15 record hold; project 11 parity (copy option a vs b); project 15 DVC lock.
- New runs (cost or risk): 02 neural baselines; 04 full test score; 06 PyVRP; 07 Chronos-2; 08 quiet-window re-measure; 13 thread-matched rerun.

## 4. Gates to run and report (exit codes)

From the repo root:
- `uv run ruff check .` and `uv run ruff format --check .`
- `uv run mypy libs projects apps`
- `uv run python scripts/lint_story_language.py`
- `uv run python scripts/check_headline_numbers.py`
- `uv run python scripts/check_docs.py`
- `uv run python scripts/check_short_copy.py --check` (after `gen_story_short` if any short cell changed)
- `uv run python scripts/gen_static_registry.py --check`
- `uv run python scripts/gen_story_short.py --check`
- `uv run mkdocs build --strict`
- `git diff --check`
- For each project you touched: `uv run pytest` from its directory (with `-o addopts=""` if the coverage floor blocks a single project; say so).
- `apps/showcase-web`: `npm test`, `npm run lint`, `npm run build`.

`stamp_metrics_meta.py --check` is expected to fail on changed artifacts. Report which ones.

## 5. Report back

One line per item (C1–C4, and each copy item), marked done, skipped (with reason), or blocked. The gate exit codes. The list of changed files. Do not commit.
