# Committed-tree re-review: 03 anomaly detection over telemetry

Date: 2026-11-30 · Tree: HEAD `2c23aa20` (committed files only; read with `git show HEAD:` / `git archive HEAD`) · Read-only
Project: `projects/03-anomaly-detection`, `docs/projects/03-anomaly-detection.md`
Prior grade (2026-11-29 post-wave re-review): 8.6

The working tree contains uncommitted fixes for 03: five new NAB DVC stages, a `cli nab-page-analysis` command, a `nab_page_shares` figure, a Lyu link and a split Results paragraph. **None of them is graded here.** This review scores only HEAD.

## Scores

| axis | sub-scores | axis score | reason |
|---|---|---:|---|
| Contents | C 8.9 · L 9.0 | **8.95** | C: the prior scope errors are fixed (1,609 is the 12-series count, range-F1 is 0.157 over 12 and 0.210 over 9, the test-span pick of the ensemble is disclosed), but the README figure table links six gitignored `.html` files and the committed Results section still fails the Flesch floor. L: the limits are candid: no external comparison, the official score is not scoreboard-comparable, only the operating point is test-blind, and synthetic gains do not transfer. |
| Results | R 8.9 · S 8.0 | **8.45** | R: every headline number recomputes from the committed JSON, and the OCSVM adoption copy now matches `nab_tune.json`. The sweep, tune, refine, official and page-analysis artifacts have no declared DVC stage at HEAD (only the lock is an owner exclusion). S: the recommended-detector claim (66 → 35 pages) has no interval, there is no VUS-PR and no strong univariate baseline, and the NAB PR-AUC 0.527 is shown without its ~0.23 prevalence floor. |
| Technologies | Q 8.8 · T 9.0 | **8.90** | Q: 123 tests pass with 95.2% coverage on the committed tree. `nab_page_analysis` is a bare module, not a CLI command, and five NAB analyses sit outside `dvc.yaml`. T: the official scorer is vendored at a pinned commit, alongside Optuna, Typer, a DQ report and DVC; the stack fits. |
| Visualizations | V 8.4 | **8.40** | The recommended ensemble appears in no committed figure (`nab_page_shares` is uncommitted). Six README figure links point at gitignored HTML. `nab_tune_surface` is missing from the README figure table. |

**Overall: 8.7**: (8.95 + 8.45 + 8.90 + 8.40) / 4 = 34.70 / 4 = 8.675. That is not a midpoint, so it rounds to 8.7.

Change vs prior: +0.1. The four copy contradictions from the 2026-11-29 review (OCSVM adoption, the 1,609 scope, the range-F1 scope and the undisclosed test-span choice) are fixed at HEAD. The S, V and DVC-declaration gaps remain.

## Gaps to 9.0 (ranked)

1. **No uncertainty or external placement for the recommended detector (S).** `story.yaml:94`, `:159` and `README.md:114-117` state "66 → 35 pages, range-F1 0.388 → 0.533" as a point estimate. Meanwhile `pa_k_2_precision_interval` gives the IF precision a series bootstrap. Fix with no new run: a paired series-level bootstrap of Δpages and ΔF1 (ensemble+rolling minus IF+rolling) from the per-series `streams.budgeted` rows already in `reports/nab_sweep.json`, using the same 2,000 resamples and seed 42. Further out, VUS-PR (TSB-AD) and one strong univariate baseline remain roadmap-only (`story.yaml:305-307`, limit at `:170`). These are cheap and local, but they need a new run.
2. **Ensemble absent from every committed figure; README figure links broken (V).** At HEAD, `story.yaml:149` lists `figures: [nab_timelines, nab_alert_budget]`, both of which are IF-only, and `story.yaml:142` says so. No committed figure shows the 47/66 vs 19/35 page split. `README.md:190-191,192,194,198,199` link `reports/figures/*.html`, which `reports/.gitignore:12` (`/figures/*.html`) excludes, so they are dead links on GitHub. Only `.json` figures are committed. The README table also omits `nab_tune_surface`. (The uncommitted working tree adds `nab_page_shares`; committing it closes the first half.)
3. **NAB analysis stages undeclared in DVC; page analysis not a CLI command (Q/R).** At HEAD, `dvc.yaml:83-90` ends at `nab`. `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official` and `nab_page_analysis` produce the recommended-detector evidence but have no stage. `README.md:19` runs `python -m anomaly_detection.nab_page_analysis` instead of a `cli` command (`src/anomaly_detection/nab_page_analysis.py:1-5`). The missing lock entries are an owner exclusion. The missing stage *declarations* are not. The working tree has the fix uncommitted.
4. **NAB PR-AUC shown without its no-skill floor (S/C).** `README.md:61`, `story.yaml:7` and `docs/projects/03-anomaly-detection.md:33` quote PR-AUC 0.527. The test-span point prevalence over the nine series averages 0.231 (range 0.167–0.341, `nab_metrics.json → series.*.point_prevalence`), because NAB windows are wide. Add "against a prevalence floor of ≈0.23" so readers do not read 0.527 on a rare-event scale. The synthetic floor (1.89%) is stated; the NAB floor is not.
5. **Readability and citation polish (C).** The committed Results section fails the Flesch floor at 43.4 (< 45; see gates). Lyu 2026 is unlinked at `README.md:74` and `story.yaml:206`. `docs/projects/03-anomaly-detection.md:99` lists artifacts but omits `reports/nab_refinement.json` and `reports/nab_page_analysis.json`, which the story cites.

## Verified claims (recomputed from committed artifacts)

- `nab_metrics.json`: PR-AUC 0.527 (9-series mean), range-F1 0.157 (12-series) and 0.210 (9-series, recomputed), range recall 0.729 (12-series, zeros for 3 train-only series), range precision 0.107, 16/17 windows, 1,609 alerts over 12 series and 1,545 over 9 (recomputed). Family rows match: AWS 0.404/0.088/3/3 (132), KnownCause 0.438/0.074/8/9 (1,289), Traffic 0.728/0.310/5/5 (188). nyc_taxi 3/4, recall 0.750, PR-AUC 0.462, 179 alerts. Adaptive drift fires on 31 chunks.
- Range-PR area 0.804. No-skill 0.228 [0.081, 0.401], 16 seeds. Precision at 0.5/1/2/5% is 0.680/0.632/0.527/0.234, with recall 0.944 at 2%. No-skill precision 0.082 [0.063, 0.105], recall 0.885 [0.806, 0.962]. Bootstrap 0.527 [0.230, 0.811], n_boot 2,000, seed 42, 9 series.
- `nab_sweep.json`, recomputed from per-series `streams` (all eight cells, raw and budgeted): IF+rolling 1,864 → 66, F1 0.154 → 0.388, recall 0.729 → 0.604. IF+rolling_residual 1,609 → 80, F1 0.157 → 0.315, recall → 0.562. Ensemble+rolling 1,157 → 35, F1 0.485 → 0.533, precision 0.553 vs IF 0.347. Ensemble+rolling_residual 1,003 → 45, F1 0.365. LOF+rr 3,586 → 122. The budgeting ratio range is 20.1–33.1×, F1 rises in all 8 cells, and the recall cost is 0.125–0.25. Minute PR-AUC is 0.566–0.577 for the ensemble and 0.515–0.574 for single detectors.
- Page shares were recomputed independently from the sweep: IF 47 of 66 outside, ensemble 19 of 35 outside. Both match `nab_page_analysis.json`.
- `nab_tune.json`: validation at the default point is ensemble 0.288, IF 0.237, LOF 0.196, OCSVM 0.150. Best gains: IF +0.081 at (0.5%, 24 h) to 0.318; OCSVM +0.056 at (0.5%, 72 h); LOF +0.042; ensemble +0.0095. Test results: IF 66 → 33 and 80 → 46, ΔF1 +0.045/+0.067; OCSVM 87/91 → 35/35, ΔF1 −0.043/+0.033, Δrecall −0.229/−0.125. The copy at `story.yaml:228` and `:344` and `docs:77-81` now matches.
- `nab_official_score.json`: standard 51.45, reward_low_FP 49.81, reward_low_FN 62.46. Null 0, perfect 100. Upstream commit `ea702d75` pinned.
- `nab_refinement.json`: no candidate adopted. if_calibrated 2,546 alerts, precision 0.490 vs 0.512. fusion_if_lof 786 → F1 0.403, 14/17. fusion_norm 887, F1 0.391, 15/17.
- Synthetic `metrics.json` and `champion_selection.json`: champion `ocsvm_tuned`, 2,791 validation rows at 2.15%. Test ROC/PR: random 0.5091/0.0194, IF 0.9158/0.1239, tuned IF 0.9171/0.1208, tuned OCSVM 0.9056/0.1355. `_meta` provenance is present on `metrics.json` only; NAB artifacts carry none.
- `check_headline_numbers.py --check` reports no unknown drift.

## Gate/tests run

| command | exit | result |
|---|---:|---|
| `git archive HEAD projects/03-anomaly-detection scripts docs/projects/03-anomaly-detection.md \| tar -x -C <scratchpad>/head03` | 0 | committed snapshot extracted (scratchpad only) |
| `PYTHONPATH=<snapshot>/src uv run --project <repo> python -m pytest -q -p no:cacheprovider` (in the committed snapshot) | 0 | 123 passed, 1 warning, 66 s; coverage 95.18% |
| `uv run python scripts/lint_story_language.py --projects-root <snapshot>/projects` | 0 | 0 errors, 1 warning: 03 `results` Flesch 43.4 (floor 45) |
| `uv run python scripts/lint_story_language.py` (repo working tree, for reference) | 0 | 14 stories, 0 errors, 0 warnings (03 warning cleared by uncommitted edits) |
| `uv run python scripts/check_headline_numbers.py --check` (repo) | 0 | OK, no unknown drift |
| read-only Python recomputations over `reports/*.json` | 0 | figures above |

There was one failed attempt: the lint run from the snapshot root exited 1 because `glossary.json` is not in the archive. It was rerun via `--projects-root`. No `dvc repro`, `seal_read`, hosted or paid calls, or benchmarks were run. No repo file was edited except this report.
