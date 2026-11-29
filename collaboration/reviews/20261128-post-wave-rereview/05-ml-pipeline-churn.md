# Post-wave re-review: 05 ML pipeline, churn modeling (2026-11-29, read-only)

Project: 05-ml-pipeline-churn, Churn Modeling with Production-Grade sklearn Pipelines
Prior grade: record 9.0; the re-review of the fixed copy (2026-11-28) gave 8.9
Tree reviewed: working tree on `main` after the 2026-11-28 wave, not committed

Sub-scores: C 8.9 · L 8.6 · R 8.5 · Q 9.0 · S 8.3 · T 9.0 · V 8.7
Axes: Contents 8.75 · Results 8.40 · Technologies 9.00 · Visualizations 8.7
Overall: **8.7**. (8.75 + 8.40 + 9.00 + 8.70) / 4 = 34.85 / 4 = 8.7125. This is not a midpoint, so it rounds to 8.7.
Verdict vs prior: down 0.2 (8.9 to 8.7). The landing page and the showcase card still quote an old bootstrap interval, [−485, −343], which contradicts the committed [−508, −353]. The wave also left a duplicated CI clause in two shared tables, and the SOTA placement is still missing.

## Why each sub-score is below 9.0

- **C 8.9.** The structure is complete: background, objectives, data, EDA, method, results, limits, and reproduce. Two things are missing. No section places the result against published Telco results. `DESIGN.md` still describes a logistic-only design with boosting "in the Roadmap", although XGBoost is the served model.
- **L 8.6.** `lint_story_language.py` exits 0 with no warnings for 05. The language problems are these:
  - The headline puts "(95% CI −$508 to −$353)" right after "$1,035", so the interval reads as if it bounds a cost, not the cost delta.
  - The shared rows say the CI twice.
  - "Cost-HPO XGB", "cost-aware HPO" and "grid-searched regularization" claim a search that the committed run did not do for the served model.
  - "No valid trial count" is wrong: zero is a valid count.
  - Figure legends say "naive majority" for contact-everyone and "logreg wave-2", which is internal jargon.
- **R 8.5.** Every project-level number recomputes (see Verified). Three things hold the score down:
  - Two public surfaces contradict the committed interval.
  - No logistic-at-0.5 interval is retained, although the protocol describes that bootstrap.
  - The near-tie against the contract rule appears only in the body text. The headline names logistic regression ($655) as the stronger comparator, but on 20 splits the month-to-month rule is the tighter one (median margin −$23, and the served policy loses 4 of 20).
- **Q 9.0.** The structure is clean, with DVC stages, a seeded reproduction gate in `repeated_splits.json` (`matches_committed: true`) and typed modules. The served XGBoost hyperparameters come from a search whose record no longer exists (`data/model_selection.json`: `n_trials: 0`, `best_score: NaN`). The README cites `data/*.json` files, but these are DVC outputs and are not tracked in git.
- **S 8.3.** The holdout ROC-AUC is 0.8317 calibrated and 0.8387 raw. That is at or slightly below published IBM Telco results, about 0.84 to 0.85, but the article does not say so. It has no CatBoost or TabPFN arm and does not mention that tabular foundation models are now competitive on churn.
- **T 9.0.** The tools fit the task: one Pipeline, isotonic calibration on a carve-out, OOF threshold freezing, paired bootstrap, repeated splits, a DQ contract, offline tests, and a serving bundle. It stops at 9.0 because there is no model card and the fairness slices cover the raw model, not the served one.
- **V 8.7.** The captions are accurate and the bootstrap figure carries the 20-split strip. However:
  - `business_cost_curve` has no logistic trace and no contract-rule marker, so the comparator the headline names is not drawn.
  - The contact-everyone line is labelled "naive majority", but the majority class is "stays", so that label means contact-nobody.
  - The PR legend says "logreg wave-2".
  - The fairness figure shows the raw model only, and this is disclosed.

## Remaining gaps and the exact fix needed for 9.0

1. **Stale interval on public surfaces.** `docs/index.md:23-24` and `apps/showcase-web/src/lib/cardCopy.ts:55` say "[−485, −343]". Replace it with "[−508, −353]" and use "cost delta −434" wherever a point value is given. Then update `ProjectsIndex.test.tsx` or any fixture that pins the card text. Fix type: copy-only.
2. **CI stated twice in the shared rows.** `README.md:54` (root) and `docs/projects/index.md:17` both contain "…(95% CI -$508 to -$353)… a stronger comparator. (95% paired bootstrap cost-delta CI -$508 to -$353)." Delete the second parenthetical. In the root README stack cell, also replace "cost-aware HPO" with "cost-priced OOF thresholds". Fix type: copy-only.
3. **Ambiguous headline interval.** `story.yaml:3` and `docs/projects/05-ml-pipeline-churn.md:6-7` should read "…costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353)". The same headline should also name the contract rule as the closest baseline: "A month-to-month-only rule is nearly as cheap: median margin −$23, served loses 4 of 20 splits." This must stay within the short_version cap of 244 characters; check with the schema sweep. Fix type: copy-only.
4. **No literature placement.** Add one sentence to the docs results section after `docs/...:47`, and a matching sentence in `story.yaml` results near `:230`. Suggested text: "Holdout ROC-AUC 0.832 to 0.839 sits at or just below published IBM Telco results (about 0.84 to 0.85 for tuned XGBoost, CatBoost or LightGBM; tabular foundation models reported slightly higher). No CatBoost or TabPFN arm was run." Cite arXiv 2611.12942 and 2607.10260 only after reading their full text. The search snippets disagree on what 2611.12942 reports. Fix type: copy-only (verified citation).
5. **Search overclaims.** Make these edits:
   - `README.md:5`: change "grid-searched regularization" to "a grid-searched logistic baseline".
   - `README.md:90`: change "cost-HPO XGB" to "XGB, fixed config".
   - `README.md:149`: change "train (cost-aware HPO)" to "train (fixed xgboost config; Optuna only with `model_family: auto`)".
   - `README.md:32-39`: draw `GridSearchCV(C)` as the logistic baseline branch, not as the input to the calibrated XGBClassifier.
   - `docs/llms.txt:24`: change "cost-aware HPO" to "cost-priced thresholds".

   Fix type: copy-only.
6. **"No valid trial count."** At `docs/projects/05-ml-pipeline-churn.md:44`, `story.yaml:336` and `README.md:82`, write "the selection artifact records zero trials and no search score". Add that the XGBoost parameters in `params.yaml` come from an earlier search whose record was not kept. Fix type: copy-only.
7. **The cost figure omits the named comparator.** In `src/churn_pipeline/evaluate.py:796-808`, add the logistic cost curve and its 0.450 frozen star, and rename "naive majority" to "contact everyone". At `:781`, rename "logreg wave-2" to "logistic baseline". Regenerate the figures through the figure-only path, with no model refit and no `dvc repro`. Re-render `docs/assets/.../business_cost_curve.png`. Fix type: new analysis (no new run), because the probabilities are already persisted.
8. **Stale DESIGN.md.** At `projects/05-ml-pipeline-churn/DESIGN.md:10` and `:26`, and in the 5,000-row mermaid diagram at `:35-37`, either add a "Superseded (synthetic wave-2)" banner or update the text to the served XGBoost and the 7,043-row telco split. Fix type: copy-only.
9. **Logistic interval described but not kept.** `story.yaml:192-194` and `:362-364` and `docs/...:26` describe a paired bootstrap against logistic-at-0.5. Either persist `cost_delta_ci_logreg`, which `evaluate.py:743` already computes, in `reports/metrics.json` or a sibling report, or reword these passages to "one retained bootstrap against contact-everyone". Fix type: copy-only, or a small code change with no model run.

Items 1 to 3, 5, 6 and 8 are copy-only and would bring L to about 9.0 and R to about 8.9. Item 4 brings S to about 8.8 and C to about 9.1. Item 7 brings V to about 9.0. Together they give an overall of about 9.0.

## Verified claims (recomputed from committed files)

- $601 versus $1,035 gives −41.9%: 1 − 601/1035 = 0.4193. The point delta of −434 and the CI [−508, −353] match `reports/sensitivity.json` fn5 and the `bootstrap_ci.json` title.
- Over 20 splits, the delta has median −391.5 and 2.5/97.5 percentiles −438.6 and −340.4. Rounded, these match the stated −392 and [−439, −340].
- Served minus contract rule, per split: median −23, minimum −67, maximum +28, with the served policy losing 4 of 20. Matches.
- At FN=3/5/8 the thresholds are 0.250/0.175/0.150, the costs 514/601/718, and the CIs [−581, −456], [−508, −353] and [−418, −204]. Matches.
- `metrics.json` gives ROC-AUC 0.8292, 0.8387 and 0.8317, ECE 0.028 and 0.016, and costs 1035/691/655/644/601. Matches.
- OOF training costs are 2,523 (logistic), 2,440 (raw) and 2,425 (calibrated), from `data/operating_policy.json`. These support "XGBoost beats logistic on CV business cost" (`README.md:100`).

## Unverified or contradicted claims

- Contradicted: `docs/index.md:24` and `apps/showcase-web/src/lib/cardCopy.ts:55` say "[−485, −343]".
- Overclaims: `README.md:5`, `:90`, `:149`; root `README.md:54`; `docs/llms.txt:24`.
- Stale: `DESIGN.md:10`, `:26`, `:35-37`.
- No committed source for "on the synthetic track the search picked a logistic" (`README.md:83`).

## SOTA check (searched 2026-11-29)

- arXiv 2607.10260 (https://arxiv.org/pdf/2607.10260): CatBoost reports holdout ROC-AUC 0.8403 on IBM Telco. The project's 0.832 to 0.839 is at parity or slightly below. The article does not state this.
- arXiv 2611.12942 (https://arxiv.org/pdf/2611.12942): the search snippet gives a 10-split mean ROC-AUC of about 0.845 to 0.846 for XGBoost, CatBoost and LightGBM, and 0.849 for the best tabular foundation model. I could not confirm this from the full text. If it holds, it shows a gap of about 0.01 AUC and no foundation-model arm in the project.
- ICML 2026 workshop paper "Benchmarking Tabular Foundation Models for Churn Prediction" (https://icml.cc/virtual/2026/71540): it benchmarks 16 models, including TabPFN and TabICL, on nine churn datasets. I did not see its numbers. The project does not mention it.
- arXiv 2608.26151 (https://arxiv.org/pdf/2608.26151): XGBoost 0.8369 on a 1,409-row test set, which is the same protocol size as this project. That is parity with the raw model.

## Tests and gates

- `uv run python scripts/lint_story_language.py`: exit 0. The run reports 0 errors and 5 warnings across the 14 stories, none of them for 05.
- `uv run pytest projects/05-ml-pipeline-churn -q`: exit 0; 69 tests passed, all green, no network

## Stop conditions

I did not run `dvc repro`, `seal_read`, any hosted call or any benchmark. I made no edits outside this report and no git mutation. I checked the figures from their JSON specs, not from rendered images. I could not recompute the bootstrap bounds, because the committed JSON keeps only histogram bins. I did not read the cited papers in full.
