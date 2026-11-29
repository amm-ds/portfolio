# Re-review of the fixed copy: 03 anomaly detection over telemetry (2026-11-28, read-only)

Prior record: 8.6. Prior review: 8.6 (axes 8.90 / 7.80 / 9.15 / 8.5). Re-review overall: **8.7** (up 0.1, midpoint rule not applied). Sub-scores C 9.0 · L 8.9 · R 8.9 · Q 9.1 · S 7.8 · T 9.1 · V 8.5. Axes: Contents 8.95, Results 8.35, Technologies 9.10, Visualizations 8.5. Arithmetic: 34.90 / 4 = 8.725.

## Fix verification
1. Scope fix ("Across 12 NAB series (9 with scored incidents)… 1,609 alerts"): landed in `story.yaml:2`, `docs/projects/03-anomaly-detection.md:7`, root `README.md`, `docs/projects/index.md`, `storyShort.ts`. 279 characters, under the 280 cap.
2. Threshold-on-test caveat: landed in `docs/projects/03-anomaly-detection.md:43-47`, with the 9-series / 30%-span non-comparability note and the Wu & Keogh citation. Same text in `README.md` and `story.yaml:166`.
3. C4 page-share analysis in its own file: landed. `nab_page_analysis.py` writes only `reports/nab_page_analysis.json`; a regression test checks the sweep is unchanged; values unchanged (47/66, 19/35). Leftover: working-tree `reports/nab_sweep.json:6243` still carries the old `analysis` block, the only diff from HEAD.
4. Precision definition and page-share wording: correct. `README:88`, `story.yaml:142` and `story.yaml:259-262` match `nab.py:165-171` (tp / (tp + out-of-window alerts)). No "half of pages false" or "65% → 45%" wording remains.

## Remaining defects
1. `reports/nab_sweep.json:6243`: stale duplicate `analysis` block. Fix: restore the HEAD version of the file (no rerun). Also keeps 03 in the stale-`_meta` set.
2. `story.yaml:2` and `docs/projects/03-anomaly-detection.md:7`: "cut that to 80 pages" (rolling + residual) sits beside "66 pages to 35" (rolling only) without saying they are different feature sets. Copy fix.
3. Page shares are not wired into `cli nab-sweep` or a DVC stage; `nab_page_analysis.json` can go stale silently. Small code change or README note.
4. S is the binding axis: no comparison with current detectors or the NAB scoreboard beyond the non-comparability note. Needs new analysis or a run.
5. The ensemble (the recommended detector) appears in no figure (`story.yaml:142` says so). New analysis, no new run.
6. Results section Flesch 43.4 vs floor 45 (lint warning). Copy fix.

## Verified (recomputed from committed files)
- 1,609 raw alerts for IsolationForest on rolling + residual; sum over all 12 series in `nab_metrics.json`, including the 3 without scored incidents. "Across 12" is the right scope.
- 16 of 17 incidents touched, over 9 evaluated series.
- Budgeted pages: 80 (IF, rolling + residual); 66 → 35 (IF vs ensemble, rolling).
- Ensemble vs IF on rolling: recall 0.604 both; range-F1 0.388 → 0.533; range precision 0.347 → 0.553.
- Pages outside labelled windows: 47 of 66 (IF), 19 of 35 (ensemble).
- Precision 0.527, interval [0.230, 0.811] (2,000 resamples, seed 42, 9 series).
- NAB standard score 51.449 → 51.45 (9 series, 17 windows).
- Each scored span is the last 30% of its series.

## Gates run by reviewer
`lint_story_language.py`: exit 0, 14 stories, 0 errors, 6 warnings (03's is item 6). `pytest -q` in project 03: 123 passed, coverage 95.18% (exit code not captured).

## SOTA
Not re-verified online this pass; S is carried from the prior review, adjusted for the added caveats. No new benchmark numbers cited.

## Not run
No `dvc repro`, sealed reads, hosted calls, or benchmarks. No files edited; nothing committed.
