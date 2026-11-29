# Group C result: post-wave re-review 03 + 04

Date: 2026-11-29
Scope: `collaboration/reviews/20261128-post-wave-rereview/kimi-gap-plan.md`, group C only.

## Per-item result

- **03 OCSVM adoption: done.** `projects/03-anomaly-detection/story.yaml:228`, `projects/03-anomaly-detection/story.yaml:344`, `docs/projects/03-anomaly-detection.md:75-81` — “OCSVM keeps its default / only IsolationForest clears the margin” → OCSVM adopts `(0.5%, 72 h)` at validation gain `+0.056`; IsolationForest and OCSVM clear the `+0.05` margin, but only IsolationForest improves test range-F1 in both feature sets.
- **03 alert and range-F1 scope: done.** `projects/03-anomaly-detection/story.yaml:7`, `projects/03-anomaly-detection/story.yaml:155`, `projects/03-anomaly-detection/README.md:61-66` — “1,609 alerts on nine series / range-F1 0.157 on evaluable windows” → 1,609 across all 12, 1,545 on the nine scored series, range-F1 0.157 over all 12 and 0.210 over nine. The existing 12-series `short_version` scope was retained.
- **03 detector-selection disclosure: done.** `projects/03-anomaly-detection/story.yaml:157`, `projects/03-anomaly-detection/DESIGN.md:41`, `projects/03-anomaly-detection/README.md:111-129`, `docs/projects/03-anomaly-detection.md:65-81` — detector choice implied to be test-blind → recommended ensemble explicitly chosen from the test-span sweep; only its operating point is test-blind. Added committed validation defaults 0.288 vs 0.237 (plus LOF 0.196, OCSVM 0.150) and tuned IsolationForest 0.318.
- **04 cascade-fit overlap and future-split test: done (copy-only alternative; owner refit not started).** `projects/04-nlp-classification/story.yaml:220-229`, `projects/04-nlp-classification/story.yaml:334-348`, `projects/04-nlp-classification/story.yaml:387-394`, `projects/04-nlp-classification/story.yaml:456-461`, `projects/04-nlp-classification/README.md:69-84`, `docs/projects/04-nlp-classification.md:54-66`, `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py:1-8` — “threshold fitted on validation only” presented as held-out evidence → explicit 356/400 (89%) full-model training overlap and “89% in-sample” validation labels. `projects/04-nlp-classification/tests/test_full_data.py:51-56` adds a regression test asserting that the future full-train validation cascade-fit split is disjoint from full-model training rows.
- **04 uncommitted fresh-holdout values: done (dropped, not committed).** `projects/04-nlp-classification/story.yaml:376-380`, `projects/04-nlp-classification/README.md:196-219`, `docs/projects/04-nlp-classification.md:79-92`, `projects/04-nlp-classification/DESIGN.md:80-90`, `projects/04-nlp-classification/DESIGN.md:133-139` — local-only fresh model ladder, router scores, fresh scale gains, fresh device deltas, and fresh HPO intervals → removed from copy. The full-data 0.9529 and other fresh values backed by committed `llm_cascade.json` / `llm_cascade_paired_ci.json` remain. A scoped sweep finds none of the removed values in project/docs Markdown or YAML.
- **04 int8 quality basis: done.** `docs/projects/04-nlp-classification.md:114-127` (with matching clarification in `projects/04-nlp-classification/README.md:131-147`) — quality figures presented beside test scores with only a generic training-sample note → explicitly labelled **in-sample**, measured on 2,000 training rows, with in-sample accuracy/F1 column labels in the README.
- **04 local cost label: done.** `projects/04-nlp-classification/story.yaml:408-420`, `projects/04-nlp-classification/story.yaml:451-455`, `projects/04-nlp-classification/README.md:120-147`, `docs/projects/04-nlp-classification.md:114-127` — “Cost ($/1k preds)” for local models → “Hypothetical API-equivalent $/1k” (rate card × tokenizer counts), explicitly not a per-token API bill for local inference.
- **04 cascade figure axis: done.** `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py:250-329`, `projects/04-nlp-classification/tests/test_llm_cascade.py:157-189`, `projects/04-nlp-classification/reports/figures/llm_cascade_comparison.json:1` — replication interval mapped onto a committed bar on a 0–1 axis → committed bars plus a separate lower delta panel, committed and replication deltas shown independently, replication CI on zoomed `yaxis2` range `[-0.0095207654, 0.0073688268]`, and a zero reference line. Regenerated offline through `_comparison_figure` + `save_json`/`save_html` from committed JSON only; the ignored HTML was regenerated locally too.
- **Skipped or blocked assigned items: none.** No step required a new run, paid call, lock change, or committed metric change, so no `OPEN_QUESTIONS.md` was needed. Part B owner decisions were not started.

## Gates

| Gate | Result | Exit code |
|---|---|---:|
| Project 03: `uv run pytest -q -o addopts=""` | 123 passed, 1 warning in 46.76 s | 0 |
| Project 03: `uv run ruff check src tests` | All checks passed | 0 |
| Project 03: `uv run ruff format --check src tests` | 41 files already formatted | 0 |
| Project 03: `uv run mypy src` | No issues in 21 source files | 0 |
| Project 04: `uv run pytest -q -o addopts=""` | 93 passed, 3 warnings in 65.85 s | 0 |
| Project 04: `uv run ruff check src tests` | All checks passed | 0 |
| Project 04: `uv run ruff format --check src tests` | 29 files already formatted | 0 |
| Project 04: `uv run mypy src` | No issues in 14 source files | 0 |
| `uv run python scripts/lint_story_language.py` | 14 stories, 0 errors, 3 non-blocking warnings | 0 |
| Scoped `git diff --check` | No whitespace errors | 0 |

The remaining story-language warnings are project 03's pre-existing Results Flesch 43.4 and warnings owned by groups E (06) and H (09). Project 04's pytest warnings are existing torch quantization deprecations. No coverage-floor failure occurred with the required `-o addopts=""` form.

## Files edited in this pass

- `projects/03-anomaly-detection/DESIGN.md`
- `projects/03-anomaly-detection/README.md`
- `projects/03-anomaly-detection/story.yaml`
- `docs/projects/03-anomaly-detection.md`
- `projects/04-nlp-classification/DESIGN.md`
- `projects/04-nlp-classification/README.md`
- `projects/04-nlp-classification/story.yaml`
- `docs/projects/04-nlp-classification.md`
- `projects/04-nlp-classification/src/nlp_classification/llm_cascade.py`
- `projects/04-nlp-classification/tests/test_full_data.py`
- `projects/04-nlp-classification/tests/test_llm_cascade.py`
- `projects/04-nlp-classification/reports/figures/llm_cascade_comparison.json`
- `projects/04-nlp-classification/reports/figures/llm_cascade_comparison.html` (ignored local output)
- `collaboration/reviews/20261128-re-review-remaining-fixes/C-result.md`

## Constraint summary

- Metric keys changed: **none**. No committed metric, sealed, RL, or lockfile value changed.
- `dvc.lock`, `sealed_access.json`, and `test_episodes.json`: no diffs; project 08's `bench_run_repeat.json` was not touched.
- No git mutations, `dvc repro`, `seal_read`, hosted/paid calls, benchmarks, `_meta` restamps, central generators, or edits to forbidden/shared files.
- New copy numbers come from committed `nab_metrics.json`, `nab_tune.json`, `llm_cascade.json`, `llm_cascade_paired_ci.json`, `latency_probe.json`, or the explicitly assigned split-overlap finding. The figure was regenerated from committed JSON without model inference.
