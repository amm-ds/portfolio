# 05-ml-pipeline-churn — committed-tree grade re-review

- **Date:** 2026-11-30
- **Tree:** HEAD `2c23aa20` (committed tree only; extracted with `git archive`). Uncommitted working-tree edits to README.md, DESIGN.md, story.yaml, report.html and the docs page were not graded.
- **Reviewer lane:** read-only review. No repo file edited, no `dvc repro`, no hosted calls.
- **Owner exclusions honored:** the frozen 0.450 logistic star and the fixed-config (non-searched) XGBoost calibration are documented design choices and are not counted as gaps.

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---|---|
| Contents | C 8.5, L 9.0 | **8.7** | Clear priced-decision story and candid limits. The README leaves out the month-to-month rule baseline that the docs page and story report, and it makes one CV-winner claim the committed artifacts do not support. |
| Results | R 8.0, S 8.5 | **8.2** | Every headline number reproduces from committed JSON. However, committed `metrics.json` lacks the `analysis` block the code writes and that downstream commands need, `dvc.lock` is stale, and the logistic-at-0.5 CI was lost. |
| Technologies | Q 8.5, T 8.5 | **8.5** | One leakage-safe Pipeline. 69 offline tests pass, and ruff and mypy are clean. Minor contract issues: NaN in `meta.json`, and the `naive_majority` key names a contact-everyone policy. |
| Visualizations | V 8.0 | **8.0** | Eight figures with takeaway titles. Bootstrap plus a repeated-split strip is strong. Problems: permutation importance shows non-input columns as "≈0", the "contact everyone" cost trace is a base-rate scorer that jumps to 1,870, and the README figure links point to gitignored HTML. |
| **Overall** | mean(8.7, 8.2, 8.5, 8.0) = 8.35 | **8.3** | Midpoint rounds down. |

## Gaps to 9.0 (ranked)

1. **Committed `reports/metrics.json` is stale against the code and the lockfile (R).**
   - `src/churn_pipeline/cli.py:411-428` writes a top-level `analysis` block: `cost_delta_ci`, `cost_delta_ci_logreg`, `*_opt` thresholds and `slices`. The committed `reports/metrics.json` (1,723 bytes) has only `_meta` plus the five run rows.
   - `dvc.lock:242-245` records `md5 30ab4cbe…`, size 3532, for that output. The committed file does not match, and neither does `reports/report.html` (`dvc.lock` 2633 bytes vs 172,923 committed).
   - Effect: on the committed tree, both `cli.py:505-507` (`sensitivity`) and `demo_payload.py:47-58` raise "re-run the evaluate stage".
   - The headline CI −434 [−508, −353] survives only in derived files (`reports/sensitivity.json` fn5, `reports/demo_payload.json`, and the `bootstrap_ci` figure title). It is not in the canonical metrics file.
   - Fix: re-run `evaluate` (owner/Kimi lane), commit the regenerated `metrics.json` and `dvc.lock`, then restamp.
2. **The logistic-at-0.5 paired CI was computed but not retained, so a stated acceptance gate is unmet in committed evidence (S/R).**
   - `docs/projects/05-ml-pipeline-churn.md:21` sets the gate "Bootstrap the exact frozen policy against contact-everyone and logistic-at-0.5". README.md:102-103 and docs:49-50 then admit the interval is not retained.
   - `evaluate.py:744-751` computes it. Commit `c3b7b212` carried it as −90 [−159, −26] in `_meta`.
   - Fix: the same re-run as gap 1 restores it. Quote it, or a CI against the stronger OOF-frozen 0.450 logistic, in the README key findings.
3. **The README makes an unsupported "XGBoost beats the logistic family on CV business cost" claim (C/R).**
   - README.md:104-105 says this, yet README.md:85-87 and the committed `reports/models/serving/meta.json` (`n_trials: 0`, `best_score: NaN`, `family_scores: {}`) record no CV comparison.
   - The parenthetical "(the synthetic track's winner)" is ambiguous. It reads as if XGBoost won the synthetic track, but DESIGN.md:142-143 says logistic won there.
   - The only supporting evidence is training OOF policy cost: 2,425 calibrated XGB vs 2,523 logistic, in gitignored `data/operating_policy.json`.
   - Fix: reword to the OOF-policy comparison, and commit `operating_policy.json` (README.md:66-67 calls it "the single source") or copy those costs into a committed report.
4. **The README omits the month-to-month rule baseline (C/S).**
   - `reports/repeated_splits.json` `month_to_month_rule` shows that a one-line contract rule captures most of the saving: median delta −367.5 vs −391.5 for the model. The model's margin over the rule has median −23 and range −67 to +28, and the model loses on 4 of 20 splits. I re-derived these numbers.
   - docs:55-57 and story.yaml:251 report this, but the README key findings and limits (README.md:97-142) do not. It is the most decision-relevant comparator for a client.
5. **The permutation-importance figure overstates what it measured (V/S).**
   - `gender` and `senior_citizen` are fairness-slice pass-through columns, not model inputs (`model.py:56-58`, `feature_cols` at `model.py:68-71`). Their "≈0" importance (`evaluate.py:527`, subtitle in `reports/figures/permutation_importance.json`) holds by construction.
   - Scoring is `f1` at sklearn's default 0.5 cut (`evaluate.py:510`), not the frozen 0.225 policy or business cost.
   - Fix: drop non-input columns and score with the cost at the frozen threshold, or label both choices.
6. **The served-policy fairness check is deferred when it could already run on this holdout (S/L).**
   - `evaluate.py:752-760` slices `proba["selected"]` at 0.225 (the raw model). The calibrated served probabilities are already in scope.
   - docs:76-77 and README.md:121-123 treat served-policy fairness as needing fresh data. Fresh data is needed only for temporal validity, not for a served-policy slice table on this holdout.
7. **Several visualization and link defects (V).**
   - The `business_cost_curve` "contact everyone" trace is a constant base-rate scorer (`evaluate.py:386-393`). Its cost jumps 1,035 → 1,870 above t=0.275, which is "contact nobody", under a "contact everyone" legend.
   - The README figure table (README.md:206-215) links `reports/figures/*.html`, which `reports/.gitignore:4` excludes, so every link 404s on GitHub. The docs page uses PNG assets instead.
   - The PR-curve trace is named "naive majority (base rate)".
8. **Minor contract hygiene (Q).**
   - `reports/models/serving/meta.json` contains bare `NaN` (`best_score`), which is invalid strict JSON for non-Python clients.
   - Run key `naive_majority` (`evaluate.py:405`) versus copy "contact everyone".
   - The DESIGN.md:147-148 wave-13 numbers (−416, recall 0.98) are not flagged superseded the way wave 14 is (DESIGN.md:164).

## Verified claims

Checked against committed artifacts at HEAD.

- **Run table (README.md:89-95, docs:31-37):** every threshold, ROC-AUC, accuracy, macro P/R/F1, ECE and cost matches `reports/metrics.json` exactly: 1,035 / 691 / 655 / 644 / 601; ECE 0.0283 → 0.0164; AUC 0.8292 / 0.8387 / 0.8317.
- **−41.9%:** (1035−601)/1035 = 41.93%. ✔
- **Paired delta −434 [−508, −353], n_boot 2,000:** matches `reports/sensitivity.json` fn5 (`matches_baseline: true`), `reports/demo_payload.json` and the `bootstrap_ci` figure title. It is not in `metrics.json` (gap 1).
- **Sensitivity FN=3/5/8:** thresholds 0.250/0.175/0.150, costs 514/601/718, raw 518/644/725, all CIs exclude zero ([−581, −456], [−508, −353], [−418, −204]). ✔ (`reports/sensitivity.json`)
- **Repeated splits:** 20 seeds, median −391.5 (copy −392), p2.5/p97.5 −438.6/−340.4 (copy [−439, −340]), all below zero. The seed-42 reproduction gate gives `matches_committed: true` (601 / 1,035 / 0.175). ✔
- **"Committed split on the favorable side":** −434 is more negative than 15 of 20 split deltas. ✔
- **Month-to-month rule (docs:55-57):** I recomputed the model-minus-rule margin per split: median −23, range −67 to +28, rule wins 4/20. ✔
- **Fairness (README.md:118-123):** recall 0.834 / 0.829 (gender), 0.898 / 0.808 (senior), 0.918 / 0.250 / 0.000 (contract), from the `fairness_slices` figure JSON titled "raw model at t = 0.225". ✔ The 27/36 and 9/9 counts are consistent with the recalls. Counts are not stored directly.
- **Permutation importance:** 0.213 / 0.174 / 0.088 / 0.033 ordering, and the subtitle's 76% share. ✔
- **EDA:** month-to-month churn 42.7%, two-year 2.8%. ✔
- **Serving:** threshold 0.175, 4 features, training OOF cost 2,425, XGB params (211, 0.0309, depth 3, subsample 0.5187). ✔ (`reports/models/serving/meta.json`, matching README.md:84-85 and SERVING.md)
- **Cost curves:** the frozen stars sit at 655 / 644 / 601 in `business_cost_curve.json`. The logistic holdout minimum is 611 at t=0.30, so the OOF-frozen 0.450 is visibly suboptimal on the holdout. That is honest and consistent with the procedure.
- **Not verifiable from the committed tree:** the thresholds 0.450 / 0.225 and `n_trials: 0` live in gitignored `data/operating_policy.json` and `data/model_selection.json`. They are indirectly corroborated by the metrics key, figure titles and serving meta. I cross-checked the local copies: they agree.

## Gate/tests run

| Command | Exit |
|---|---|
| `git archive HEAD projects/05-ml-pipeline-churn docs/projects/05-ml-pipeline-churn.md \| tar -x` (to scratchpad) | 0 |
| `uv run pytest projects/05-ml-pipeline-churn -q -p no:cacheprovider` (69 collected, all passed; src/tests unchanged vs HEAD) | 0 |
| `uv run ruff check projects/05-ml-pipeline-churn` | 0 |
| `uv run mypy projects/05-ml-pipeline-churn/src` | 0 |
| `uv run python scripts/check_headline_numbers.py --check` ("no unknown drift"; reads the working tree) | 0 |
| Python md5 comparison of committed outs vs `dvc.lock` (read-only script) | 0 (found 2 mismatches: metrics.json, report.html) |
| Python re-derivation of repeated-split and month-to-month statistics from `reports/repeated_splits.json` | 0 |
| `git log -S cost_delta_ci_logreg` / `git show c3b7b212:…/metrics.json` (history lookup) | 0 |
