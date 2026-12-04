# Group C keep-closing result: 03 + 04

Date: 2026-11-29
Scope: `collaboration/reviews/20261128-post-wave-rereview/keep-closing-gaps-plan.md`, section **C: 03 + 04** only.

## Per-item result

### 03 — anomaly detection

1. **Skipped (closed in wave): OCSVM adoption contradiction.** `projects/03-anomaly-detection/story.yaml:230` now says OCSVM adopts `(0.5%, 72 h)` with validation gain `+0.056`; `docs/projects/03-anomaly-detection.md:75-81` records both margin-clearing detectors and that only IsolationForest improves test range-F1 in both feature sets. Old “OCSVM keeps its default / only IF clears the margin” wording is absent.
2. **Skipped (closed in wave): 1,609-alert scope.** `projects/03-anomaly-detection/story.yaml:7,157` and `docs/projects/03-anomaly-detection.md:7` scope 1,609 to all 12 series, with 1,545 on the nine scored series. The former nine-series attribution is gone.
3. **Skipped (closed in wave): range-F1 0.157 scope.** `projects/03-anomaly-detection/README.md:61-63` and `projects/03-anomaly-detection/story.yaml:7` label 0.157 as the mean over all 12 series and give 0.210 over the nine scored series.
4. **Skipped (closed in wave): test-span detector selection disclosure.** `projects/03-anomaly-detection/story.yaml:159`, `projects/03-anomaly-detection/README.md:111-129`, and `docs/projects/03-anomaly-detection.md:65-81` say the ensemble was selected on the test-span sweep, report validation defaults 0.288 / 0.237 / 0.196 / 0.150 and tuned IF 0.318, and state that only the operating point is test-blind.
5. **Fixed now (stage/CLI portion); blocked-owner-decision (lock and `_meta`).** Old: `dvc.yaml` ended at `nab`, and page analysis was module-only. New: `projects/03-anomaly-detection/dvc.yaml:92-132` adds `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official`, and `nab_page_analysis` with their report JSON outs; `src/anomaly_detection/cli.py:225-234` exposes `nab-page-analysis`; `tests/test_cli.py` covers the command. Figure outputs were deliberately not declared underneath the existing `evaluate` stage’s whole-directory `reports/figures` output, avoiding a new DVC overlap. `dvc.lock` remains byte-identical and has no new stage entries. Adding `_meta` to existing committed NAB reports would restamp/change them, so that portion and locking are recorded in `OPEN_QUESTIONS.md` for the owner.
6. **Blocked-owner-decision: VUS-PR and Sub-PCA/OLS external placement.** Not started: both require a new local analysis run. Recorded in `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`; no scores or baseline claims were added.
7. **Fixed now: ensemble test figure, Lyu link, and Results readability.** Old: Results had only single-family test figures, Lyu 2026 was unlinked, and its Flesch warning was 43.4. New: `src/anomaly_detection/nab_page_analysis.py` builds a stacked ensemble-vs-IF panel from committed page-share values; `reports/figures/nab_page_shares.json` was regenerated through `uv run python -m anomaly_detection.nab_page_analysis`; `story.yaml:142-151,344-347` embeds and captions it (IF 19 inside + 47 outside = 66; ensemble 16 inside + 19 outside = 35). `story.yaml:208` and `README.md:74-76` link Lyu to arXiv:2607.11969. The dense Results paragraph was split into shorter sentences; final story lint has **0 warnings**.

### 04 — NLP classification

1. **Skipped (closed in wave, copy-only alternative); blocked-owner-decision for τ refit.** `projects/04-nlp-classification/story.yaml:220-229,338-341,387-401`, `README.md:69-84`, and `docs/projects/04-nlp-classification.md:54-68` disclose the 356/400 (89%) overlap and label validation in-sample. `tests/test_full_data.py:51-56` asserts disjointness for the future full-train validation fit split. The hosted τ refit/re-score was not started and is recorded in `OPEN_QUESTIONS.md`.
2. **Skipped (closed in wave): uncommitted fresh-holdout numbers.** `projects/04-nlp-classification/story.yaml:379-384` says local-only `fresh_holdout.json` values are omitted. A scoped sweep found none of the removed 0.8785 / 0.8962 / 0.9031 / 0.9074 / 0.9061 / 75.4% / 0.0105 values in project/docs Markdown or YAML.
3. **Fixed now: DistilBERT-matched external placement.** Old: only XLNet 95.5% plus “subset scores are not comparable.” New: `projects/04-nlp-classification/story.yaml:350-357`, `README.md:324-333`, and `docs/projects/04-nlp-classification.md:148-154` cite the public Realgon DistilBERT AG News result of 94.39% on full test and explain the bounded 94.6% estimate’s approximately ±1.4-percentage-point binomial 95% sampling interval at n=1,000. The public model card was fetched and reports accuracy 0.9439; this is an external reference, not a new local measurement.
4. **Fixed now: int8 absolute in-sample scores remained open.** Old: docs/README tables still showed absolute 0.9635 / 0.9637. New: `docs/projects/04-nlp-classification.md:125-137` and `projects/04-nlp-classification/README.md:114-140` replace those quality cells with **int8 − fp32 = +0.0010 macro-F1 on the same 2,000 training rows (in-sample)** and remove the absolute scores from public copy.
5. **Skipped (closed in wave): local-inference cost label.** `docs/projects/04-nlp-classification.md:122-134`, `projects/04-nlp-classification/story.yaml:408-420,451-455`, and `README.md:120-140` call the column hypothetical API-equivalent cost based on rate card × tokenizer counts and explicitly state that local models incur no per-token API bill.
6. **Fixed now (remaining visual portions); delta axis was closed in wave.** The wave had already separated committed/replication deltas on zoomed `yaxis2`. Current-tree inspection found the full-data matrix and docs embeds still missing. New: `src/nlp_classification/llm_cascade.py:252-283` derives the headline matrix from committed `baseline_pred`/`gold` rows; `src/nlp_classification/cli.py:312-343` adds the offline `cascade-figures` generator; `tests/test_llm_cascade.py` verifies Business → Sci/Tech is 14/250. Running `uv run python -m nlp_classification.cli cascade-figures` generated `reports/figures/confusion_matrix_full_data.json` and docs PNGs for that matrix, `scale_ladder`, and `llm_cascade_comparison`. `docs/projects/04-nlp-classification.md:80,97,118` embeds all three; `story.yaml:265-296,514-518` includes the full-data view and correct model-scope prose. All three PNGs were visually inspected after generation.

## Final gates

All commands below are final runs after the fixes.

| Gate | Result | Exit code |
|---|---|---:|
| 03: `uv run pytest -q -o addopts=""` | 125 passed, 1 warning in 22.96 s | 0 |
| 03: `uv run ruff check src tests` | All checks passed | 0 |
| 03: `uv run ruff format --check src tests` | 41 files already formatted | 0 |
| 03: `uv run mypy src` | No issues in 21 source files | 0 |
| 04: `uv run pytest -q -o addopts=""` | 94 passed, 3 existing torch quantization warnings in 32.41 s | 0 |
| 04: `uv run ruff check src tests` | All checks passed | 0 |
| 04: `uv run ruff format --check src tests` | 29 files already formatted | 0 |
| 04: `uv run mypy src` | No issues in 14 source files | 0 |
| Root: `uv run python scripts/lint_story_language.py` | 14 stories, 0 errors, 0 warnings | 0 |
| Root: `uv run python scripts/check_docs.py` | `check-docs: OK` | 0 |
| Scoped `git diff --check` | No whitespace errors | 0 |
| Protected-artifact `git diff --exit-code` | No `dvc.lock`, `sealed_access.json`, `test_episodes.json`, or `bench_run_repeat.json` diff | 0 |

Additional targeted verification: 03 page-analysis/CLI tests were 17 passed; 04 cascade tests were 9 passed. Regenerating 03 page analysis left `reports/nab_page_analysis.json`’s SHA-256 unchanged.

## Files changed in this pass

- `collaboration/reviews/20261128-post-wave-rereview/OPEN_QUESTIONS.md`
- `collaboration/reviews/20261128-re-review-remaining-fixes/C-keep-result.md`
- `docs/projects/04-nlp-classification.md`
- `docs/assets/projects/04-nlp-classification/confusion_matrix_full_data.png`
- `docs/assets/projects/04-nlp-classification/llm_cascade_comparison.png`
- `docs/assets/projects/04-nlp-classification/scale_ladder.png`
- `projects/03-anomaly-detection/README.md`
- `projects/03-anomaly-detection/dvc.yaml`
- `projects/03-anomaly-detection/src/anomaly_detection/cli.py`
- `projects/03-anomaly-detection/src/anomaly_detection/nab_page_analysis.py`
- `projects/03-anomaly-detection/story.yaml`
- `projects/03-anomaly-detection/tests/test_cli.py`
- `projects/03-anomaly-detection/tests/test_nab_page_analysis.py`
- `projects/03-anomaly-detection/reports/figures/nab_page_shares.json`
- `projects/04-nlp-classification/README.md`
- `projects/04-nlp-classification/src/nlp_classification/cli.py`
- `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py`
- `projects/04-nlp-classification/story.yaml`
- `projects/04-nlp-classification/tests/test_llm_cascade.py`
- `projects/04-nlp-classification/reports/figures/confusion_matrix_full_data.json`

## Constraint summary

- No git mutations, `dvc repro`, lock hand-edits, `_meta` restamps, sealed reads, hosted/paid calls, benchmarks, central generators, or grades-report edits.
- No committed metric value changed. All `dvc.lock`, `sealed_access.json`, `test_episodes.json`, and 08 `bench_run_repeat.json` files are byte-identical; 08’s benchmark artifact was not touched.
- New local figure values come only from committed `nab_page_analysis.json` / `nab_sweep.json` and committed cascade JSON/JSONL. Generated figures and PNGs were produced through project commands, not hand-edited.
- Forbidden/shared copy surfaces (`docs/llms.txt`, root `README.md`, `docs/index.md`, `docs/projects/index.md`) were not edited.
