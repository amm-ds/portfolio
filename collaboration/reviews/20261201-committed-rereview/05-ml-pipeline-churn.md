# 05-ml-pipeline-churn — grade re-review (working tree, 2026-12-01 cover-issues round)

- **Date:** 2026-12-01
- **Tree:** HEAD `2c23aa20` plus uncommitted edits to `README.md`, `DESIGN.md`, `story.yaml`, `reports/report.html` and `docs/projects/05-ml-pipeline-churn.md`. `src/`, `tests/`, `params.yaml`, `dvc.lock` and the committed JSON reports are unchanged from HEAD.
- **Reviewer lane:** read-only review. No repo file edited except this one. No `dvc repro`, no training, no hosted calls. Two public arXiv pages were fetched to check the new external citations.
- **Owner exclusions honored:** the frozen 0.450 logistic star and the fixed-config (non-searched) XGBoost calibration are documented design choices and are not counted as gaps.

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---|---|
| Contents | C 9.0, L 9.0 | **9.0** | The month-to-month rule baseline is now in the README key findings, the CV-winner claim is reworded to the OOF-policy comparison, and an external ROC-AUC placement with checked citations was added. Small issues remain: one sign convention is muddled, and the hero line dropped the stronger 655 logistic comparator. |
| Results | R 8.0, S 8.5 | **8.2** | Headline numbers still reproduce, and the copy now states plainly that `metrics.json` is stale. But the canonical `metrics.json` and `dvc.lock` are still out of sync, `report.html` was re-rendered from that stale file, and the logistic-at-0.5 CI is still not retained. The gate was narrowed in the copy, not met. |
| Technologies | Q 8.5, T 8.5 | **8.5** | Unchanged code. 69 tests pass and ruff is clean. The NaN in `meta.json` and the `naive_majority` key are still there. |
| Visualizations | V 8.0 | **8.0** | README figure links no longer 404, but they now point to raw Plotly JSON, which GitHub shows as text, not a figure. The permutation-importance, "contact everyone" cost-trace and PR-trace naming defects are unchanged. |
| **Overall** | mean(9.0, 8.2, 8.5, 8.0) = 8.425 | **8.4** | Up from 8.3. Contents now meets the 9.0 bar. Results and Visualizations still need owner-lane regeneration and code fixes. |

## Status of prior gaps (2026-11-30 review)

| # | Prior gap | Status |
|---|---|---|
| 1 | Stale `reports/metrics.json` vs code and `dvc.lock` | **Open, now disclosed.** The md5 is still `34ac1fe7…` at 1,723 B, while `dvc.lock:242-245` records `30ab4cbe…` at 3,532 B. `report.html` was re-rendered (258,807 B vs lock 2,633 B, md5 `a5ed4049…` vs `f22efefb…`). The README and docs now say the owner must re-run `evaluate`. That is honest, but the artifact is still stale. |
| 2 | Logistic-at-0.5 CI computed but not retained | **Partly closed.** The docs gate (docs:21), DESIGN.md:61-64, README.md:70-72 and story.yaml now say logistic-at-0.5 is a point-cost comparator. The copy no longer claims an interval it lacks. The evidence was not restored, though: the gate was narrowed to fit what exists. |
| 3 | Unsupported "XGBoost beats logistic on CV" claim | **Closed in substance.** README.md:110-115 now gives OOF policy cost $2,425 vs $2,523 and says `n_trials: 0` and "logistic won the synthetic track". The logistic baseline really is grid-searched (`model.py:180-191`, `GridSearchCV` over `c_grid`). Residual: the $2,523 figure lives only in gitignored `data/operating_policy.json`. Committed `meta.json` has only the 2,425 side. |
| 4 | README omits the month-to-month rule baseline | **Closed.** README.md:116-120 gives median −367.5 vs −391.5, a margin range of −67 to +28, and the model losing on 4/20 splits. These match my prior re-derivation. Minor: "beats the rule by a median of $23 (range -$67 to +$28)" mixes conventions. The $23 is a positive "beats by" amount, but the range is in model-minus-rule sign, where negative means the model wins. |
| 5 | Permutation importance overstates what it measured | **Open.** No change to `evaluate.py:510,527` or the figure subtitle. |
| 6 | Served-policy fairness deferred unnecessarily | **Open.** Slices are still on the raw model at 0.225 (`evaluate.py:752-760`). |
| 7 | Viz/link defects | **Partly closed.** README.md:220-229 now links the committed `reports/figures/*.json` (all 8 are tracked), so nothing 404s. Those are Plotly specs that render as raw text on GitHub, while the docs page uses PNGs. The "contact everyone" trace that jumps to 1,870 and the "naive majority (base rate)" PR trace are unchanged. |
| 8 | Contract hygiene | **Partly closed.** The DESIGN.md wave-13 point is already covered by DESIGN.md:164-165 ("wave-13/14 … superseded by wave 15"), so I withdraw that item. The `NaN` in `reports/models/serving/meta.json` and the `naive_majority` key remain. |

## New content checked

- **External placement (docs:49, story.yaml:234).** "holdout ROC-AUC 0.832–0.839 sits at or just below published IBM Telco results of 0.840–0.846 … tabular foundation models at 0.848–0.850".
  - arXiv:2611.12942 Table 17 (Telco column, mean over 10 splits): XGBoost 0.846, LightGBM 0.844, CatBoost 0.845; TabICL v2 0.849, TabPFN-2.5 0.848, TabPFN-3.5 0.850.
  - arXiv:2607.10260 Table VIII: XGBoost 0.8408, LightGBM 0.8397, CatBoost 0.8403.
  - The ranges are correct and the citations exist.
  - Caveats:
    - The same Table 17 reports **logistic regression at 0.845** on Telco, against 0.829 here. The copy compares only against boosters and hides a 1.6-point gap on the like-for-like baseline.
    - The ROC-AUC figure is the low end, 0.832, not 0.829. The project's own logistic is 0.8292, so "0.832–0.839" leaves out the logistic arm.
    - "At" is generous: 0.839 is below every cited number.
    - The project reports one split, while 2611.12942 reports a 10-split mean.
    - Adding "the selected model uses 4 features" would explain the shortfall honestly.
- **Hero line (docs:6, story.yaml:3).** It now quotes the −434 delta and CI correctly. It no longer mentions that contact-everyone is the weakest baseline, or the 655 logistic arm. The body still carries both, so this is a small loss of candour rather than an error.
- **report.html.** The run table matches `metrics.json` (601 / 644 / 655 / 691 / 1,035). The EDA figure was added. It is still rendered without the `analysis` block, so it cannot show the CI.

## Gaps to 9.0 (ranked)

1. **Stale canonical metrics (R).** `reports/metrics.json` and `reports/report.html` do not match `dvc.lock`. `sensitivity` and `demo-payload` cannot run on the committed tree. Fix: owner/Kimi re-runs `evaluate`, commits the regenerated `metrics.json`, `report.html` and `dvc.lock`, and restamps. This single action also restores gap 2.
2. **No retained interval against any logistic comparator (S).** The copy is now honest, but the only CI is against the weakest baseline. After the re-run, quote `cost_delta_ci_logreg`, or better a CI against the OOF-frozen 0.450 logistic (655).
3. **Permutation-importance figure (V/S).** Drop `gender` and `senior_citizen`, which are not model inputs, and score by cost at the frozen threshold, or label both choices on the figure.
4. **"Contact everyone" cost trace and PR trace naming (V).** The base-rate scorer jumps to "contact nobody" above t=0.275 under a "contact everyone" legend. Draw a flat 1,035 line, or relabel.
5. **Served-policy fairness on this holdout (S/L).** Slice the calibrated 0.175 policy. It is in scope now and needs no fresh data.
6. **External-placement copy (C).** Add the published logistic 0.845 and the 10-split vs single-split difference, and drop "at". Fix the sign convention in the rule-margin sentence.
7. **README figure links (V).** Link the committed PNG assets used by the docs page, or the published docs page, instead of raw Plotly JSON.
8. **Hygiene (Q/R).** Remove the `NaN` in `serving/meta.json`. Rename the `naive_majority` key, or alias it. Copy the 2,523 logistic OOF cost into a committed artifact.

## Gate/tests run

| Command | Exit |
|---|---|
| `git status --short` / `git diff HEAD` on project 05 and its docs page | 0 |
| `uv run pytest projects/05-ml-pipeline-churn -q -o addopts="" -p no:cacheprovider` (69 passed) | 0 |
| `uv run ruff check projects/05-ml-pipeline-churn` | 0 |
| `uv run python scripts/check_headline_numbers.py --check` (24 claims, 0 findings) | 0 |
| `md5` of `reports/metrics.json` and `reports/report.html` vs `dvc.lock` (still mismatched) | 0 |
| Read-only inspection of `data/operating_policy.json` (2,523 / 2,440 / 2,425) and `model.py` GridSearchCV | 0 |
| `curl` arXiv abs and HTML for 2611.12942 (Table 17) and 2607.10260 (Table VIII), saved to scratchpad | 0 |
