# Post-wave re-review: 10 uplift experimentation (2026-11-29, read-only)

Project: 10-uplift-experimentation, Retention Uplift & Experimentation
Prior grade (record): 9.0. Previous re-review (2026-11-28): 8.9.
Sub-scores: C 8.9 · L 8.8 · R 9.1 · Q 9.0 · S 8.6 · T 9.0 · V 8.9
Axes: Contents 8.85 · Results 8.85 · Technologies 9.0 · Visualizations 8.9
Overall: **8.9**. (8.85 + 8.85 + 9.0 + 8.9) / 4 = 35.6 / 4 = 8.9.
Verdict vs prior: same. The wave added literature placement and fixed the dangling interval reference, the "3–4×" spread wording, the DQ wording and the determinism claim. Review found a headline contradiction on the docs page and a literature summary that leaves out UpliftBench's own Hillstrom result.

## Why each sub-score is below 9.0

- **C 8.9.** The docs page has no Limits section and no Reproduce section (headings at `docs/projects/10-uplift-experimentation.md:20, :43, :104, :118`). Those sections exist only in the README and the story. The rubric structure asks for both on the article.
- **L 8.8.** The docs headline contradicts its own body. Line 16 says "the ranking against a plain response model is not [established]". Lines 77–82 say the value advantage over the response model **IS established**: the CI [−$3,617, −$48] is entirely below zero. Only the Qini ranking is unsettled. The UpliftBench summary says "weak Qini alignment", but the paper reports no detectable alignment (rank correlation +0.07, CI [−0.03, +0.16]). Lint: 0 errors, no warnings for project 10.
- **Q 9.0, T 9.0, R 9.1.** At 9.0 or above. Q drops from 9.1 because one ranking test is flaky (gap 7). One provenance gap: `metrics.json` `_meta.data_contract_sha256` is `null`, because the stamper looks for the contract in a different place from where this project keeps it (gap 4).
- **S 8.6.** Literature is now cited, which raises S from 8.4. But there is still no S-learner arm. UpliftBench reports that a plain single-model learner (SoloModel) **leads on Hillstrom**, and the April 2026 meta-learner study on Criteo finds the S-learner highest on Qini. The article does not say this. UTBoost's HILLSTROM table has 42,693 rows, which matches **Womens vs control** (21,387 + 21,306). The project already has Womens scores but reports no normalized Qini for that like-for-like contrast.
- **V 8.9.** The decile figure title "Predicted uplift tracks the observed contrast in the top deciles only" overclaims. In the top decile, predicted uplift is 0.0250 and measured is 0.0111, so the model over-predicts about 2.25×. The story's own text says "the top decile over-predicts" (`story.yaml:202`). The decile chart, which is the evidence for the 3–4× claim, is still not shown on the docs page.

## Gaps to 9.0 (ranked)

1. **Headline contradiction.** `docs/projects/10-uplift-experimentation.md:16`. Copy-only fix. Replace "the ranking against a plain response model is not." with "its value advantage over a plain response model is also established (paired CI [−$3,617, −$48] for response − T); the Qini-area ranking is not."
2. **UpliftBench and UTBoost summaries are incomplete.** `README.md:211–216`, `MODEL_CARD.md:72–77`, `story.yaml:306–311`, `docs/projects/10-uplift-experimentation.md:97–102`. Copy-only fix. Change "reports weak Qini alignment with effect accuracy on its continuous benchmark" to "finds no detectable Qini alignment with effect accuracy on IHDP, and reports a single-model (S-learner) estimator leading on Hillstrom under its 3-fold protocol; no S-learner arm was run here". Change UTBoost's "a different arm construction" to "the Womens-vs-control contrast (42,693 rows)".
3. **No S-learner arm.** `src/uplift_experimentation/models.py` (add a learner beside T and X), with the policy table at `README.md:62` and `docs/projects/10-uplift-experimentation.md:51–55`. New run (cheap, CPU, about a minute). Add an S-learner (a single classifier with the treatment flag as a feature) using the same 5-fold cross-fitting and paired bootstrap. Report its Qini, its 25%-budget value and both pair CIs against the T-learner.
4. **Null dataset provenance.** `scripts/stamp_metrics_meta.py:90` looks for `data/raw/dataset_contract.json`. The project keeps it at `data/dataset_contract.json`. Small code fix: fall back to `data/dataset_contract.json`, then restamp `_meta` (no model rerun).
5. **No Limits or Reproduce section on the docs page.** `docs/projects/10-uplift-experimentation.md:103`, before "## Artifacts". Copy-only fix. Add "## Limits" (one 2008 campaign; $114 is revenue, not margin; the bootstrap omits model-refit uncertainty; planning layer 3–4× too wide; best-arm vs single-arm not established) and "## Reproduce" (`uv sync --all-packages --dev`, `uv run python -m uplift_experimentation.cli all`).
6. **Decile title overclaims, and the chart is missing from the docs page.** `src/uplift_experimentation/evaluate.py:765`. Change the title to "Predicted uplift ranks coarsely; the top decile over-predicts about 2×", regenerate the figure, and add the PNG to `docs/projects/10-uplift-experimentation.md` after line 76. The figure change is a regeneration-only run. Option, a new analysis with no new run: compute normalized Qini for the Womens arm from `data/scores_multi.parquet` (`uplift_womens`) and set it beside UTBoost's T-LGB 0.0567 ± 0.018 as context.
7. **Flaky ranking test.** `tests/test_models_evaluate.py:54–65` failed once in the full suite and passed alone and on rerun, with the same seed (7) and 2 folds. Small code fix: pin `n_jobs=1` and a fixed `random_state` on the base learners used by `cross_fit_scores` in this test, or widen the synthetic uplift gap in `_make_uplift_frame` so the assertion has margin. Then run the suite 5 times to confirm.

## Verified claims (recomputed from committed files)

- T vs random: $6,838.15 − $4,025.80 = +$2,812.34, which is +69.9%. CI [$717.6, $4,766.7]. Matches "+$2,812 (+70%), CI [+$718, +$4,767]".
- Response − T: Qini CI [−8.18, 9.52] and value CI [−$3,616.7, −$48.3]. Both match.
- From the raw CSV (`data/raw/hillstrom.csv`, 64,000 rows): Mens 267 of 21,307 and control 122 of 21,306 give an ATE of +0.6805 pp with SE 0.0921 pp. Matches "+0.68pp, SE 0.09pp".
- Unpooled power: 3,062.3, rounded up to 3,063 per arm. Matches.
- Mean converter spend (Mens plus control) is $113.68, which rounds to $114. Matches.
- Decile spread: predicted top-to-bottom 0.0333 vs measured 0.0079 is 4.2×; max–min is 3.7×. "3–4×" holds.
- Planning vs DR: $35,514 / $17,967 = 1.98. "About 2× hot" holds.
- DR best-arm − random: $6,990 [$1,107, $13,282]. Best-arm − single-arm: −$2,902 [−$7,702, $1,965]. Both match.
- Per-arm AUUC: Mens 12.03 [−0.47, 24.21] and Womens 3.37 [−6.78, 13.75]. Both match.
- CUPED variance reduction: 0.083% for conversion and 0.518% for visit. Matches.

## Unverified or contradicted claims

- `docs/projects/10-uplift-experimentation.md:16` contradicts lines 77–82 (gap 1).
- The UpliftBench description says "weak" alignment, but the paper says no detectable alignment, and the copy omits the paper's Hillstrom result (gap 2).
- `src/uplift_experimentation/evaluate.py:765`: the figure title "tracks ... in the top deciles" is contradicted by the top-decile values (gap 6).

## SOTA check (2026-11-29)

- UTBoost, arXiv 2312.02573 v2 (Dec 2024), https://arxiv.org/html/2312.02573v2. Its HILLSTROM set has 42,693 rows (Womens vs control) and reports normalized Qini over 10 folds. Learners tie within SE: S-LGB 0.0616 ± 0.018, X 0.0619 ± 0.015, T-LGB 0.0567 ± 0.018. This is consistent with the project's "ranking not established". Gap: no normalized-Qini read on the same contrast.
- UpliftBench, arXiv 2608.00915 (2 Aug 2026), https://arxiv.org/abs/2608.00915. Qini vs effect-accuracy rank correlation on IHDP is +0.07 [−0.03, +0.16]. A single-model (S-learner) estimator leads on Hillstrom in its protocol. Gap: no S-learner, and the copy omits this.
- Large-scale meta-learner vs causal forest comparison, arXiv 2604.06123 (Apr 2026, Criteo v2.1), https://arxiv.org/html/2604.06123v1. The S-learner is highest on Qini. Gap: the same missing baseline.

## Tests and gates run

- `uv run python scripts/lint_story_language.py`: exit 0. 14 stories, 0 errors, 5 warnings, none for project 10.
- `uv run pytest -q -p no:cacheprovider` in `projects/10-uplift-experimentation`, run 1 (machine under heavy load from other reviewers' suites): exit 1. One failure: `tests/test_models_evaluate.py::test_t_and_x_learners_rank_known_uplift_segment`.
- The same test run on its own: passed.
- Full suite, run 2: exit 0, 71 of 71 passed.
- No source file in the model path changed in this wave. The diff is a docstring in `power.py` only. So the test is flaky, not a regression; see gap 7.

## Stop conditions

No `dvc repro`, no regeneration, no hosted calls, no git mutations. Figures were checked from their JSON specs and captions, not rendered. The UpliftBench Hillstrom ranking comes from a search summary; the paper's Hillstrom table was not opened.
