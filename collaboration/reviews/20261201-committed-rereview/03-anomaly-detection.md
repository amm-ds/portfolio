# Working-tree re-review: 03 anomaly detection over telemetry

Date: 2026-12-01 · Tree: HEAD `2c23aa20` plus the uncommitted 2026-12-01 cover-issues edits (working tree) · Read-only
Project: `projects/03-anomaly-detection`, `docs/projects/03-anomaly-detection.md`
Prior grade (2026-11-30 committed re-review): 8.7

This review grades the working tree. The edits touch eight tracked files and add two untracked artifacts: `reports/nab_ensemble_bootstrap.json` and `reports/figures/nab_page_shares.json`. Neither is gitignored; `figures/*.json` is re-included by `reports/.gitignore:3`. The grade assumes those two files are committed with the copy that cites them. If they are not, gaps 1 and 2 of the prior review reopen.

## Scores

| axis | sub-scores | axis score | reason |
|---|---|---:|---|
| Contents | C 9.1 · L 9.0 | **9.05** | C: the README figure table now links committed `.json` specs and includes `nab_tune_surface` and `nab_page_shares`. Lyu 2026 is linked in both places. The docs Artifacts line now lists `nab_refinement.json`, `nab_page_analysis.json` and the new bootstrap. The story lint passes with no Flesch warning. The NAB prevalence floor is stated in the conclusions and the docs Artifacts line, but not next to the headline PR-AUC (gap 2). L: unchanged and candid. There is no external comparison, the official score is not scoreboard-comparable, only the operating point is test-blind, and synthetic gains do not transfer. |
| Results | R 9.1 · S 8.6 | **8.85** | R: `dvc.yaml` now declares `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official` and `nab_page_analysis`, and their deps match the code (`nab_tune.py:351` reads the sweep and `nab_official.py:354` reads `nab_metrics.json`). The lock entries are an owner exclusion. The new bootstrap JSON reproduces exactly from the committed sweep (test passes), but no CLI command or DVC stage produces it (gap 1). S: the recommended-detector claim now carries a paired series bootstrap: Δpages −31 [−72, −5] and Δrange-F1 +0.146 [+0.009, +0.291] over 12 series. Both intervals exclude zero but are wide. VUS-PR and a strong univariate baseline are still roadmap-only. |
| Technologies | Q 9.0 · T 9.0 | **9.00** | Q: 126 tests pass, 3 more than at HEAD, with 95% coverage. `cli nab-page-analysis` replaces the bare-module invocation and has a CLI test. The figure has a test that checks its values against the committed analysis. `write_ensemble_bootstrap` is only reached from tests, and neither the figure nor the bootstrap is a declared `out`. T: unchanged. The official scorer is vendored at a pinned commit, with Optuna, Typer, a DQ report and DVC alongside it. |
| Visualizations | V 9.0 | **9.00** | `nab_page_shares` is a stacked bar of pooled pages inside and outside labelled windows: IF 19/47 of 66, ensemble 16/19 of 35. The values match `nab_page_analysis.json`. It is listed under the results section's `figures` (`story.yaml:151`), registered in `staticRegistry.ts:352` and captioned at `story.yaml:344-346`. The recommended ensemble is finally drawn. No dead README figure links remain. |

**Overall: 9.0**: (9.05 + 8.85 + 9.00 + 9.00) / 4 = 35.90 / 4 = 8.975. That is not a midpoint, so it rounds to 9.0.

Change vs prior: +0.3.

## Prior gaps: status

1. **No uncertainty for the recommended detector (S).** Closed for the interval part. The paired bootstrap at the prescribed settings (2,000 resamples, seed 42) is in `README.md:115-118`, `story.yaml:161` and `docs:99`. The VUS-PR and strong-univariate-baseline part is still open and carries over as gap 3.
2. **Ensemble absent from figures; README figure links broken (V).** Closed. The figure is added and wired, and all 12 README figure links point to committed `.json` files.
3. **NAB stages undeclared in DVC; page analysis not a CLI command (Q/R).** Closed. Five stages are declared, and `cli nab-page-analysis` exists (`cli.py:225-232`, `README.md:19`). One residual remains: the bootstrap and figure outputs have no producer stage (gap 1).
4. **NAB PR-AUC shown without its no-skill floor (S/C).** Partly closed. The floor "≈0.23" is now in `story.yaml:157` (conclusions) and `docs:99` (Artifacts), and it recomputes to 0.2313 over the nine series. It is still absent at the headline sites the prior review named: `README.md:61`, `story.yaml:7` and the `docs` results table and text at `:33-36`.
5. **Readability and citation polish (C).** Closed. The Flesch warning is cleared, Lyu is linked at `README.md:75` and `story.yaml:208`, and the docs Artifacts line is complete.

## Gaps to 9.0+ (ranked)

1. **The bootstrap artifact has no producer entry point (Q/R).** `reports/nab_ensemble_bootstrap.json` is cited in three copy sites. Only `write_ensemble_bootstrap` (`nab_page_analysis.py:217`) writes it, and nothing calls that function: neither the CLI, `main()`, nor any DVC stage. The `nab_page_analysis` stage (`dvc.yaml:126-132`) lists only `reports/nab_page_analysis.json` as an out, so `reports/figures/nab_page_shares.json` is also undeclared. Fix: call `write_ensemble_bootstrap()` from `cli nab-page-analysis`, add both files to that stage's `outs`, and add `params.yaml`/plotting deps if needed. This needs no new run.
2. **The prevalence floor is missing at the headline PR-AUC (S/C).** Add "against a ≈0.23 test-span prevalence floor" at `README.md:61`, at the hook `story.yaml:7`, and beside the docs results table at `docs/projects/03-anomaly-detection.md:33-36`. Today a reader of the headline still sees 0.527 with no floor.
3. **No external or strong-baseline placement (S).** VUS-PR (TSB-AD) and one strong univariate baseline are still roadmap-only (`story.yaml:305-307`). Both are local and cheap, but they need a new run. This is the main ceiling on S.
4. **Disclose the nine-series bootstrap (S, minor).** The artifact also reports Δrange-F1 over the nine scored series: +0.194 [+0.002, +0.377]. Its lower bound almost touches zero. The copy quotes only the 12-series interval. One clause would make the evidence fully candid.
5. **Provenance (R, minor).** NAB artifacts, including the new bootstrap and page-share JSON, still carry no `_meta` provenance block. `metrics.json` does.

## Verified claims (recomputed on the working tree)

- `nab_ensemble_bootstrap.json`: IF total 66, ensemble 35, Δ −31 [−72, −5]. Mean F1 is 0.3878 → 0.5333, Δ +0.1455 [+0.0086, +0.2911] over 12 series and +0.1940 [+0.0018, +0.3766] over 9. `test_committed_ensemble_bootstrap_reproduces` rebuilds it bit-for-bit from `nab_sweep.json`. The copy rounds it correctly (−31 [−72, −5], +0.146 [+0.009, +0.291]).
- `nab_page_shares.json` traces: inside [19, 16], outside [47, 19]. This matches `nab_page_analysis.json` and the caption.
- NAB test-span point prevalence: the mean over the nine series is 0.2313, which supports "≈0.23".
- Unchanged headline numbers (PR-AUC 0.527, range-F1 0.157/0.210, 1,609/1,545, 66 → 35, 0.388 → 0.533, recall 0.604) were spot-checked against the prior recomputation. `check_headline_numbers.py --check` reports no drift.

## Gate/tests run

| command | exit | result |
|---|---:|---|
| `uv run python -m pytest -q -p no:cacheprovider -o addopts=""` (in project 03) | 0 | 126 passed, 1 warning, 16 s |
| same with `--cov=anomaly_detection` | 0 | TOTAL 95%; `cli.py` 78%, `nab_page_analysis.py` 87% |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings, no unknown drift |
| `uv run dvc dag` (from project 03) | 255 / 0 | the error is project 04's overlapping outs (owner exclusion); it does not come from 03's `dvc.yaml` |
| read-only Python reads of `reports/*.json` | 0 | figures above |

No `dvc repro`, `dvc commit`, `seal_read`, benchmarks, training, or hosted or paid calls were run. No git mutations were made. No repo file was edited except this report.
