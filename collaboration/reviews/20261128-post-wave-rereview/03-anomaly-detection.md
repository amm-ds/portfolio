# Post-wave re-review: 03 anomaly detection over telemetry (2026-11-29, read-only)

Project: 03-anomaly-detection — Anomaly Detection over Telemetry (NAB)
Prior grade (record): 8.6 (re-review of the fixed copy: 8.7)
Sub-scores: C 8.8 · L 8.7 · R 8.6 · Q 8.8 · S 7.9 · T 9.0 · V 8.4
Axes: Contents 8.75 · Results 8.25 · Technologies 8.90 · Visualizations 8.4
Overall: **8.6** — (8.75 + 8.25 + 8.90 + 8.4) / 4 = 34.30 / 4 = 8.575, which rounds to 8.6 (it is not a midpoint, so the round-down rule does not apply)
Verdict vs prior: same as the record (8.6), down 0.1 from the 8.7 re-review. The wave fixed the page-share wording, the stale sweep block and the "no external comparison" disclosure. This pass found defects the earlier passes missed: an OCSVM adoption contradiction, the wrong scope for the 1,609 alerts and for range-F1, and a detector choice made on the test sweep without saying so.

## Why each sub-score is below 9.0

- **C 8.8.** The structure is complete. However, the article does not say that the recommended detector (the ensemble) was picked from the test-span sweep (`DESIGN.md:41` "wins the sweep"). Two statements also have the wrong scope (gaps 2 and 3).
- **L 8.7.** The lint passes, but the Results section has Flesch 43.4 against a floor of 45 (warning). The short version puts the "80 pages" cell (rolling+residual) next to "66 → 35" (rolling) without naming the feature sets. The text is dense with numbers.
- **R 8.6.** Every headline number recomputes. Two copy lines contradict `nab_tune.json`: OCSVM *is* adopted (validation gain 0.056 > 0.05). The 66 → 35 ensemble claim has no interval or variance, while the 0.527 precision has one.
- **Q 8.8.** 123 tests pass. Only `prepare … nab` are DVC stages (`dvc.yaml:83-90`). `nab-sweep`, `nab-tune`, `nab-refine`, `nab-official` and `nab_page_analysis` have no stage or lock entry, so the recommended-detector evidence is not DVC-reproducible. No NAB artifact carries `_meta` provenance. `nab_page_analysis` is not a CLI command.
- **S 7.9.** The copy now says honestly that no external comparison exists. There is still no shared-protocol placement: no VUS-PR and no TSB-AD-style strong univariate baseline. TSB-AD VUS-PR appears only as a roadmap item (`story.yaml:306`).
- **T 9.0.** Meets the bar: official scorer vendored at a pinned commit, Optuna, Typer, a data-quality report and DVC. VUS-PR is the current primary TSAD metric and is not computed.
- **V 8.4.** The recommended ensemble appears in no test-span figure; only its validation panel appears in `nab_tune_surface`. The `nab_tune_surface` caption contradicts the figure's own OCSVM "adopted" star.

## Remaining gaps to 9.0 (ranked)

1. **OCSVM adoption contradicted** — `projects/03-anomaly-detection/story.yaml:228`, `:344` — copy-only. Line 228: replace "The ensemble, `lof`, and `ocsvm` cells keep their defaults" with "The ensemble and `lof` cells keep their defaults; `ocsvm` adopts `(0.5%, 72 h)` (validation gain `+0.056`)". Line 344: replace "Only IsolationForest's (0.5%, 24 h) adoption clears the 0.05 margin and transfers to test" with "IsolationForest (0.5%, 24 h, +0.081) and OCSVM (0.5%, 72 h, +0.056) clear the 0.05 margin; only IsolationForest improves test range-F1 in both feature sets". Also add the OCSVM adoption to `docs/projects/03-anomaly-detection.md:75`.
2. **1,609 alerts attributed to nine series** — `story.yaml:7` ("On nine NAB series … fires 1,609") and `story.yaml:155` ("on 9 of NAB's 12 series … fires 1,609 alerts") — copy-only. The nine evaluable series emit 1,545 alerts; 1,609 is the total over all 12. Use the short-version scope: "Across 12 NAB series (9 with scored incidents) … 1,609 raw alerts".
3. **range-F1 0.157 scope** — `README.md:62` ("range-F1 0.157 on the evaluable test windows") and `story.yaml:7` — copy-only. 0.157 is the 12-series mean with zeros for the three train-only series; the 9-series mean is 0.210. Write "range-F1 0.157 (mean over all 12 series)".
4. **Detector choice made on test spans, undisclosed** — `docs/projects/03-anomaly-detection.md:65`, `story.yaml:157`, `README.md:115` — copy-only (new analysis from the committed `nab_tune.json`, no run). Add: "The ensemble was chosen from the test-span sweep. On validation at the default point it also leads (range-F1 0.288 vs IsolationForest 0.237, LOF 0.196, OCSVM 0.150), but tuned IsolationForest scores higher on validation (0.318)." `README.md:115` should say that only the operating point, not the detector, is test-blind.
5. **NAB stages outside DVC** — `projects/03-anomaly-detection/dvc.yaml:83-90` — small code change. Add `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official` and `nab_page_analysis` stages, with outs at their `reports/*.json`. Expose `nab_page_analysis` as `cli nab-page-analysis`. Add `_meta` provenance. Locking needs the owner's `dvc repro` (owner decision).
6. **External placement (S)** — `story.yaml:170`, `:306-307` — new run (cheap and local). Compute VUS-PR (TSB-AD package) for the IF and ensemble scores already committed on the nine series. Add one strong univariate baseline, for example Sub-PCA or the OLS linear baseline (arXiv 2602.00672), under the same split. Until that exists, S stays near 8.
7. **Ensemble absent from test figures; Lyu citation unlinked** — `story.yaml:142`, `:206`; `README.md:73` — new analysis (no run) plus copy. Add an ensemble-vs-IF budgeted-pages panel from `nab_page_analysis.json` (47/66 vs 19/35). Link Lyu 2026 to https://arxiv.org/abs/2607.11969. Raise the Results Flesch score above 45 by splitting the 142 paragraph.

## Verified claims (recomputed from committed files)

- 1,609 raw alerts = sum over 12 series in `nab_metrics.json` (1,545 over the 9 evaluable). Match for the 12-series scope.
- 16/17 windows touched; PR-AUC 0.527 (9 series); range-F1 0.157 and recall 0.729 (12-series mean); range precision 0.107. Match.
- Range-PR area 0.804; no-skill 0.228 [0.081, 0.401]; precision at 2% 0.527 [0.230, 0.811] (2,000 resamples, seed 42); no-skill 0.082 [0.063, 0.105]. Match.
- Budgeted pages: IF rolling 66, IF rolling+residual 80, ensemble rolling 35, ensemble rolling+residual 45. Match.
- Outside-window pages recomputed independently from `nab_sweep.json`: 47/66 (IF) and 19/35 (ensemble). Match `nab_page_analysis.json`.
- Tuning: IF 66→33 and 80→46; OCSVM 87/91→35/35, test ΔF1 −0.043/+0.033, Δrecall −0.229/−0.125; ensemble gain +0.0095. Match.
- Official NAB standard score 51.449 (9 series, 17 windows, probation 0). Match.
- Minute PR-AUC: ensemble 0.566–0.577, single detectors 0.515–0.574. Match.

## Contradicted claims

- `story.yaml:228` and `:344` (OCSVM adoption); `story.yaml:7` and `:155` (nine-series scope of 1,609); `README.md:62` (range-F1 scope).

## SOTA check (searched 2026-11-29)

- Liu & Paparrizos, TSB-AD, NeurIPS 2024 D&B (https://nips.cc/virtual/2024/poster/97690). The benchmark has 1,070 series and uses VUS-PR as its primary metric; it finds that simpler statistical methods often win on univariate data. Gap: no VUS-PR here and no placement on TSB-AD-U. The copy now states that no comparison exists.
- Strong Linear Baselines Strike Back (arXiv 2602.00672, 2026; https://arxiv.org/abs/2602.00672). It reports that an OLS or reduced-rank linear model on past history reaches state-of-the-art univariate TSAD results. Gap: that baseline is cheap but not tested here.
- Wu & Keogh, arXiv 2009.13807 (TKDE; https://arxiv.org/abs/2009.13807). Verified: it documents flawed benchmark labels (mislabeled ground truth, unrealistic anomaly density). The copy cites it correctly.
- Lyu, arXiv 2607.11969 (July 2026; https://arxiv.org/abs/2607.11969). Verified: it recommends reporting single-run scores or the number of runs, and prefers PR-based metrics. The copy cites it with no link.

## Tests and gates run

- `uv run python scripts/lint_story_language.py`: exit 0; 14 stories, 0 errors, 5 warnings. The warning for 03 is Results Flesch 43.4 (floor 45).
- `uv run pytest projects/03-anomaly-detection -q`: exit 0; 123 passed in 156 s; total coverage 85.90%.

## Stop conditions

No `dvc repro`, sealed reads, hosted or paid calls, or benchmarks were run. VUS-PR leaderboard numbers were not read: the TSB-AD PDF and README did not expose them. No benchmark numbers are cited. No project files were edited; only this report was written.
