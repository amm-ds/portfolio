# Re-review of the fixed copy: 05 ML pipeline, churn modeling (2026-11-28, read-only)

Prior record: 9.0. Prior independent review and consolidated table: 8.9. Re-review overall: **8.9** (8.9125, not a midpoint). Sub-scores C 9.1 · L 9.0 · R 8.9 · Q 9.1 · S 8.3 · T 9.1 · V 8.9. Axes: Contents 9.05, Results 8.60, Technologies 9.10, Visualizations 8.9. Arithmetic: 35.65 / 4 = 8.9125.

## Fix verification
1. Selection runs only for `auto`: landed. `cli.py:275–285` calls `run_study` only when `model_family == "auto"`; otherwise `ModelSelection` with `n_trials=0`, `best_score=NaN`. `README.md:164–168` says so; `params.yaml:11` is `model_family: xgboost`.
2. Optuna `n_trials: 0` rewording: landed (`README.md:47–58`, `SERVING.md:28–30`), matching `data/model_selection.json`. Docs page no longer claims a 25-trial search (`docs:44–47`).
3. ASCII pipeline ends at the calibrated XGBClassifier: landed (`README.md:39`).
4. Contract-rule margin: landed (`story.yaml:250–254`, `docs:59–61`). Recomputed from `reports/repeated_splits.json`: median −23, min −67, max +28, served loses 4 of 20.
5. Also landed: the untraceable −90 [−159, −26] logistic interval removed (`docs:52–54`, `story.yaml:316–317`).

## Remaining defects (ranked)
1. Headline uses only the weakest baseline: `story.yaml:3`, `README.md:54`, `docs/projects/index.md:17` compare against contact-everyone. The near-tie contract rule (median −$23, loses 4 of 20) appears only in body text. Copy fix.
2. No SOTA or literature placement: no TabPFN, CatBoost, or published Telco ROC-AUC. The holdout AUC 0.832–0.839 is in line with published IBM Telco numbers (about 0.84) but the article does not say so. Copy fix.
3. Stale `DESIGN.md`: `:10` "small grid over C" and `:26` "logistic regression… boosting is in the Roadmap". The served model is XGBoost. Copy fix or mark as history.
4. "No valid trial count" (`docs:44`, `story.yaml:336`): the artifact records `n_trials: 0`, a valid count. Copy: "records zero trials and no search score".
5. Logistic bootstrap still described as an evidence step (`docs:26`, `story.yaml:192–194, 362–364`) though no logistic interval is kept (`story.yaml:316`). Copy fix.
6. "Cost-aware HPO" in the root `README.md:54` stack cell overclaims; the committed run did no search. Copy fix.

Minor: README cites `data/model_selection.json`, which is a DVC output (`dvc.lock:138`), not a git-committed file.

## Verified (recomputed from committed files)
- $601 vs $1,035, −41.9% (1 − 601/1035 = 0.4193); point delta −434 matches `bootstrap_ci.json`.
- [−508, −353] appears in the figure JSON title; the raw resample array is binned, so the interval itself was not recomputed.
- 20-split delta median −392, range [−439, −340] (summary gives −391.5, −438.6, −340.4; match after rounding).
- ROC-AUC 0.8387 raw / 0.8317 calibrated; ECE 0.028 → 0.016; costs 644 / 655 / 691.

## Unverified or contradicted
Items 3–6 above. No headline number is contradicted.

## SOTA (2026-11-28)
- IBM Telco: CatBoost holdout ROC-AUC 0.8403 (Springer s44163-026-00983-0). The project's 0.8317–0.8387 is at parity; not stated.
- arXiv 2611.12942: TabPFN-3.5 slightly ahead of XGBoost on telecom churn with profit- and calibration-aware evaluation. Dataset and metric unclear, no numbers cited. No TabPFN arm in the project.
- ICML 2026 "Benchmarking Tabular Foundation Models for Churn Prediction": foundation models beat XGBoost on PR-AUC across nine churn datasets. Not mentioned.

## Gates run by reviewer
`lint_story_language.py`: exit 0, none for 05. `pytest projects/05-ml-pipeline-churn`: 69 passed, 36.7 s.

## Not run
No `dvc repro`, benchmark, or hosted calls. Bootstrap bounds not recomputed (committed JSON keeps only histogram bins). Figures checked from JSON, not rendered. No files edited; nothing committed.
