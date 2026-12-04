# 10-uplift-experimentation — committed-tree grade re-review

- Date: 2026-11-30
- Tree: HEAD 2c23aa20 (read-only; `_meta.git_sha` in metrics.json = 591a1e4f, restamped)
- Scope: projects/10-uplift-experimentation, docs/projects/10-uplift-experimentation.md
- Exclusion honoured: absence of an S-learner arm (Part B new run) is not counted.

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 8.5, L 9.0 | **8.7** | Clear decision-science story with an honest "mail-everyone wins at $0.01" headline; limits are thorough, but the two-arm dollar scale convention (gap 1) is never disclosed. |
| Results | R 7.5, S 8.5 | **8.0** | Every headline number reproduces exactly from committed metrics and local scores, but two-arm dollars mix treated-half incremental conversions with full-N mailing cost; statistics (paired bootstrap, DR/IPW, spans-zero verdicts) are careful, though model-refit uncertainty is left out (disclosed). |
| Technologies | Q 8.5, T 8.5 | **8.5** | Hand-rolled cross-fitted meta-learners, DVC stages, about 71 tests across 10 files, and a headline gate. The gate reads an untracked DVC output, and no test pins the units of incremental conversions versus emails sent. |
| Visualizations | V 8.0 | **8.0** | Insight-led titles on most figures and CI bands on Qini/per-arm, but the decile, frontier and cost figures show no uncertainty, and two titles are only descriptive. |
| **Overall** | | **8.3** | mean(8.7, 8.0, 8.5, 8.0) = 8.30 |

## Gaps to 9.0 (ranked)

1. **The two-arm dollar figures mix two scales (correctness, Results R).**
   `src/uplift_experimentation/qini.py:6-18` defines `inc(f) = n_t(f)·[rate_t − rate_c]`, which counts incremental conversions only among the *treated* rows of the slice (about half of it). `qini.py:93` charges send cost on `mailed = f·N`, which covers *all* rows. A deployed policy that mails f·N customers would earn about f·N·uplift, roughly 2× `inc(f)`. As a result:
   - README.md:65/75 "mail-everyone $16,103" is about $32.6k at population scale. The multi-arm DR on the same rule supports the larger figure: mail-everyone-Mens is $48,684 on 64,000 rows, about $32.4k per 42,613 (metrics.json:751).
   - The break-even at README.md:83-85 and metrics.json:111 (`0.2999`) becomes about **$0.60** at population scale: 114·(290−121.8)/(42,613·0.75). The same applies to `evaluate.py:292`.
   - The headline +$2,812 (README.md:63, docs:8/15, story.yaml:3) becomes about +$5.6k. The +70% ratio barely moves.
   - The bootstrap repeats the same scaling (`qini.py:210,214`).

   No sign changes or verdict flips at $0.01. However, the absolute dollars, the break-even and the "drops below full-mail at $0.20" grid read are all on a mixed scale, and they cannot be compared with the multi-arm DR block on the same page (README.md:142-146). Fix: scale `inc(f)` by N/n_t (or n_slice/n_t_slice) for the money layer, or charge cost on treated rows only. Either way, state the convention in DESIGN.md:42-51 and README.md:68-72.
2. **Unpersisted or untracked headline inputs (Results R, Tech Q).**
   - README.md:54: the MDE "about 0.26 pp" does not appear in metrics.json `analysis.power` (metrics.json:297-305). It can only be derived by hand from `ate_se_naive`·2.80.
   - `scripts/check_headline_numbers.py:238` gates the 42,613 count from `data/dataset_contract.json`, which is a DVC output and is not in git. Run against the committed tree alone, the gate cannot resolve it.
   - The story's arm-profile figures (story.yaml:9, 363-365: ~$242/$243, visit rates) come from the gitignored `reports/segment_summary.json`. They are recoverable from the committed `eda_segment_profile.json`, but the README (README.md:195) points to the untracked file.
   - README.md:182 says figures are committed as `.html + .json`, but `reports/.gitignore` excludes `figures/*.html`.
3. **The figures show no uncertainty even though the README calls the deciles "noisy" (V).**
   - `reports/figures/uplift_by_decile.json` has no error bars on empirical uplift. With about 2.1k rows per arm per decile at a 1% base rate, a binomial CI would show that most deciles overlap. The 2.25× top-decile claim (docs:79) has no interval.
   - `profit_frontier.json` and `cost_sensitivity.json` have no bands, although `analysis.ci` already holds them.
   - The `qini_curves` ("Qini curves by targeted fraction"), `profit_frontier` and `recommended_arm_distribution` titles are descriptive rather than conclusion-led.
4. **Two Mens AUUC intervals for one score without an explanation in the README (Contents C).** README.md:130 labels Mens [−0.47, 24.21] "same score as the primary binary T-learner", but the primary interval is [0.77, 24.39] (README.md:63). One excludes zero and the other does not. story.yaml:241-244 and 276-277 explain that these come from different bootstrap protocols, but README.md does not.
5. **Minor overclaims and soft spots.**
   - docs/projects/10-uplift-experimentation.md:40 says "Every policy number carries a paired-bootstrap 95% CI", but random and treat-everyone have none (docs:59-60).
   - `revenue_per_conversion = 114.0` is hard-coded in params.yaml rather than computed and persisted. It is measured as 113.68 on the two-arm frame and 116.36 on the three-arm frame, yet it is used unchanged for the multi-arm DR money.
   - The X-learner estimates a logistic propensity (DESIGN.md:40-41) even though assignment is known to be randomized at 0.5. This is harmless but unnecessary variance.

## Verified claims

Checked against the committed `reports/metrics.json` unless noted otherwise.

- **Experiment read:**
  - ATE 0.006805 (+0.68pp) and SE 0.000921 (0.09pp).
  - p_t 1.253% and p_c 0.573%.
  - n = 21,307 treated and 21,306 control.
- **Power:** n_per_arm 3,063 and actual 21,306.
- **CUPED:**
  - Conversion variance reduction 0.083% and visit 0.518%.
  - Multivariate reads 0.122% and 0.948%.
  - ATE 0.006808 vs 0.006805.
- **Policy table:**
  - Qini 13.01 / 12.03 / 5.90.
  - Revenue minus send cost $4,881 / $6,838 / $4,564, with random at $4,026 and full mail at $16,103.
  - Δ vs random +$856 / +$2,812 / +$539.
  - All CIs match `analysis.ci.policies`.
- **Paired CIs:**
  - Response − T: Qini [−8.18, 9.52] and money [−$3,617, −$48].
  - T − random [+$718, +$4,767].
  - T − mail-everyone [−$13,125, −$5,808].
- **Break-even and cost grid:**
  - Break-even 0.2999 (mixed-scale caveat in gap 1).
  - The grid's best share is 0.9 at $0.20, 0.9 at $0.30 and 0.25 at $0.50, where it earns $1,618 against −$4,777.
- **Arithmetic:**
  - ~61 of ~145 conversions; 60.92 incremental at k = 10,653.
  - +70% (2812/4026 = 69.9%).
  - Top decile 0.02502 / 0.01113 = 2.25×.
- **Multi-arm:**
  - AUUC Mens 12.03 [−0.47, 24.21] and Womens 3.37 [−6.78, 13.75].
  - DR/IPW policy values and CIs (README.md:142-146) all match `multi_arm.policy_value`.
  - Best-arm − random DR $6,990 [$1,107, $13,282] and best-arm − single-arm −$2,902 [−$7,702, $1,965]; best-arm − mail-everyone-Mens −$30,718.
  - Planning figures $35,514 / $29,487 / $16,563, with Qini 121.20 / 131.73.
  - Shares 76.0 / 20.2 / 3.8%; break-even 0.308.
- **Independent recompute from local `data/scores.parquet`** (the DVC output): top-25% values reproduced to the cent — response $4,881.46, T $6,838.15, X $4,564.45, full $16,103.22.
- **$114 revenue per conversion:** measured mean spend among converters is 113.68 on the two-arm frame.
- **EDA figure:** `eda_segment_profile.json` holds visit rates 18.3 / 10.6 / 15.1% and pre-period spend $242.8 / $240.9 / $242.5.
- **Literature claims:** the UTBoost and UpliftBench sentences are hedged and claim no score. They were not re-verified online in this pass.

## Gate/tests run

| command | exit |
|---|---|
| `uv run --offline python scripts/check_headline_numbers.py` | 0 ("headline-numbers: OK (no unknown drift)") |
| `uv run --offline pytest projects/10-uplift-experimentation/tests -q` (with repo coverage addopts) | coverage gate FAIL (59.83% < 80%), but the coverage scope reported only `libs/`, so this is a harness artifact of running one project in isolation; the pass/fail result is in the next row |
| `uv run --offline pytest projects/10-uplift-experimentation/tests -q --no-cov` | 0 (71 passed) |
| `uv run --offline python -c ...` (read-only recompute of top-25% profit and converter mean spend from local parquet) | 0 |

No repo files were edited, no git mutations, no `dvc repro`, and no network or API calls.
