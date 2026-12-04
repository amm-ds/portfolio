# 10-uplift-experimentation — working-tree grade re-review

- Date: 2026-12-01
- Tree: HEAD 2c23aa20 plus uncommitted 2026-12-01 cover-issues edits (read-only). Changed files: README.md, DESIGN.md, story.yaml, docs page, `evaluate.py`, three figure JSONs (`profit_frontier`, `qini_curves`, `recommended_arm_distribution`), the new untracked `scripts/rebuild_committed_figures.py`, and the repo gate `scripts/check_headline_numbers.py`.
- Scope: projects/10-uplift-experimentation, docs/projects/10-uplift-experimentation.md
- Prior review: collaboration/reviews/20261130-committed-rereview/10-uplift-experimentation.md (8.3)
- Exclusion honoured: the S-learner arm is a Part B new run and is not counted.

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 8.8, L 9.0 | **8.9** | README, DESIGN and the docs page now state the two-arm mixed-scale convention with the population-scale equivalents ($32.6k, +$5.6k, ≈$0.60). The two Mens AUUC intervals are explained by protocol and seed. story.yaml is the showcase narrative and has no scale note, and it still prints the "≈$0.30 break-even" without a qualifier. Its new CI sentence is spliced into the "Prospective validation" bullet. |
| Results | R 8.3, S 8.5 | **8.4** | Every headline number still reproduces, and the scale problem is now disclosed with correct arithmetic. It is disclosed, not fixed: metrics.json `break_even` 0.2999, the $16,103 / +$2,812 headline and the "$0.20 grid drop" remain mixed-scale, and the disclosure does not say whether the grid read moves. The MDE is now labelled as derived (`ate_se_naive × 2.80` = 0.258 pp ✓) but is still not persisted. |
| Technologies | Q 8.7, T 8.5 | **8.6** | The gate now reads the 42,613 rows from committed `metrics.json` (`multi_arm.per_arm.mens.n_rows`) instead of the untracked dataset contract. The new rebuild script reproduces the committed JSON exactly. The new titles and the CI whisker have no test, and no test pins the units of incremental conversions versus emails sent. The frontier rebuild is partly circular, because it decodes curves from the previous figure JSON. |
| Visualizations | V 8.5 | **8.5** | `qini_curves`, `profit_frontier` and `recommended_arm_distribution` now have conclusion-led titles that match the data. `profit_frontier` shows the committed 95% whisker at the 25% budget. The decile and cost-sweep figures still have no uncertainty, and the frontier has a band only at one point. |
| **Overall** | | **8.6** | mean(8.9, 8.4, 8.6, 8.5) = 8.60 |

## Prior gaps: status

1. **Mixed two-arm dollar scale: partly closed.** The convention is now disclosed in README.md:75, DESIGN.md:49-55 and docs:43-49. The arithmetic checks out: 2× of $16,103 is about $32.6k, $48,684·42,613/64,000 is about $32.4k, and the break-even moves to about $0.60. The fix chose disclosure over correction, and story.yaml (lines 3, 14, 20-21, 46-47, 208, 233-234) carries no caveat.
2. **Unpersisted or untracked inputs: mostly closed.**
   - The gate now uses committed metrics.
   - README.md:195-196 marks `segment_summary.json` as gitignored and points to the committed `eda_segment_profile.json`.
   - README.md:182 and docs:136 say `.html` is gitignored.
   - The MDE is now labelled as derived but is still not a persisted key, which is a residual.
3. **No uncertainty on figures: partly closed.** Three titles are now conclusion-led. `profit_frontier` has the 25% whisker [4,430.17, 9,370.23], which equals `analysis.ci.policies.t_learner.profit_at_budget_ci` exactly. Decile binomial bars, cost-sweep bands and full-curve frontier bands are still missing. They are now disclosed as needing per-record or per-decile data, but `evaluate.py` has that data at repro time, so the omission is a choice rather than a constraint.
4. **Two Mens AUUC intervals: closed.** README.md:133 names the 3-arm resample (seed 2041) and the 2-arm resample (seed 1041). Both seeds are verified in `metrics.json`.
5. **Minor overclaims: partly closed.**
   - The docs now say "Every learned policy" and call random and treat-everyone point baselines.
   - `revenue_per_conversion = 114.0` is still hard-coded and reused for the three-arm DR, where the measured value is 116.36.
   - The X-learner still estimates a propensity under a known 0.5 randomization.

## 2026-12-01 figure checks

- **The new titles come from committed data.**
  - `qini_curves` says "T-learner and response model beat random Qini; bands overlap between them". The Qini CIs are T [0.77, 24.39] and response [1.83, 24.36], and the paired response − T is [−8.18, 9.52]. ✓
  - `recommended_arm_distribution` says "76% … Mens, 20% … Womens, 4% … no send". The `multi_arm.recommended_arm_shares` are 0.760 / 0.202 / 0.038. ✓
  - `profit_frontier` says "Mail-everyone peaks at $16.1k ($0.01/send); T-learner leads at 25% budget (+$2,812)". `profit_full` is 16,103.22 and `t_learner.profit_delta_vs_random` is 2,812.34. ✓ Nit: the model curves top out slightly above $16.1k at about 97% budget (X-learner $16,467, T $16,236). "Peaks" therefore overstates mail-everyone's position, though the excess is within noise.
- **Figure JSON matches the generator.**
  - I ran the rebuild script's `main()` in memory with the saves redirected, so no files were written. Its output is byte-identical (sorted-key JSON) to the working-tree `profit_frontier.json` and `recommended_arm_distribution.json`.
  - The `qini_curves.json` title string equals `evaluate.py:746`.
  - All curve traces are unchanged from HEAD. Only the star trace (`y` and `error_y`), the annotation and the titles changed.
- **Hygiene residual:** the star now sits at `metrics.json` `profit_at_budget` (6,838.1468) through `budget_profits_override`. The `evaluate_core` path has no override and would place it at 6,838.1443, a $0.0025 difference from `f·N` rounding. A future `dvc repro` would therefore drift the JSON in the fourth significant decimal, though the titles would not change.

## Gaps to 9.0 (ranked)

1. **Fix or carry the two-arm scale through the showcase (Results R, Contents C).** Either scale `inc(f)` by N/n_t in the money layer (then re-gate the break-even, headline and grid), or add the scale caveat to story.yaml wherever $16,103, +$2,812 or ≈$0.30 appear. Also say whether the "$0.20 grid drop" read moves on population scale.
2. **Add uncertainty to the remaining figures (V).** Compute per-decile binomial CIs and cost-sweep bands inside `evaluate.py` from the scores it already holds, and persist the per-decile n and rates in `analysis.deciles`. Right now the README calls the deciles "noisy" with no bars, and the 2.25× top-decile claim has no interval.
3. **Pin the new figure contract in tests (Tech Q).** Extend `tests/test_figure_titles.py` to cover the `qini_curves`, `profit_frontier` and `recommended_arm_distribution` titles and the whisker endpoints against `analysis.ci.policies`. Add a units test for incremental conversions versus mailed rows. Make the rebuild script source its curves from metrics or scores rather than from its own prior output, or document that it is title- and CI-only.
4. **Copy polish (Contents C).**
   - Move the story.yaml CI/omission sentence out of the "Prospective validation" bullet.
   - Soften "Mail-everyone peaks" in the frontier title.
   - Persist the MDE in `analysis.power`.
5. **Residual soft spots (minor).** Measure and persist revenue per conversion for each frame instead of hard-coding $114 in params, and fix the X-learner propensity to the known 0.5.

## Gate/tests run

| command | exit |
|---|---|
| `uv run --offline python scripts/check_headline_numbers.py` | 0 ("24 claims checked, 0 finding(s)"; "OK (no unknown drift)") |
| `uv run --offline pytest projects/10-uplift-experimentation/tests -q -o addopts=""` | 0 (71 passed) |
| `uv run --offline python <scratchpad>/check.py` (rebuild script `main()` with the saves redirected to memory; compared with committed JSON) | 0 (both figures IDENTICAL) |
| read-only `python3` comparisons of the HEAD and working-tree figure JSON and `metrics.json` | 0 |

Apart from this file, no repo files were edited. There were no git mutations, no `dvc repro` or `dvc commit`, no training and no network calls.
