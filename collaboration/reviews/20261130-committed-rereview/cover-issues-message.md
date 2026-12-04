# Message for Kimi (orchestrator): cover the committed-tree re-review issues

Date: 2026-11-30
From: owner (relayed via Claude Code)
To: Kimi Code (orchestrator)

Paste this into Kimi's session.

---

Cover the issues the committed-tree re-review found. Full detail is in `collaboration/reviews/20261130-committed-rereview/NN-*.md`; the list below is the working set. Write a plan first to `collaboration/reviews/20261130-committed-rereview/cover-issues-plan.md`, group the work by file ownership (no two groups edit the same file), and wait for owner approval before editing.

Rules (unchanged):
- No commits or pushes until the owner asks.
- No `dvc repro`, `seal_read`, hosted or paid calls, or benchmarks.
- No `dvc.lock` edits and no `_meta` restamps. Lock and restamp steps are owner decisions.
- Do not change committed metric, sealed, or RL values. `sealed_access.json` and `test_episodes.json` stay byte-identical.
- Leave `projects/08-inference-serving/data/bench_run_repeat.json` alone.
- Excluded, owner decisions: 02's selection-rule disagreement; 03's NAB stage lock; 07's `aligned_naive` lock; 15's `gap_by_slice` lock; the `dvc dag` exit 255 (project 04's output overlap). Note these in the plan; do not act on them.
- Anything needing a new run, a new benchmark, or a metric change goes to `OPEN_QUESTIONS.md` beside the plan, not into the edits.

Working set, by priority:

**Blocking (fix first)**
1. **02**: `catalog_forecasts.parquet` is gitignored (root `.gitignore:29`) but listed as a committed artifact; `test_m5_full_refit.py:242` fails on a clean checkout (212 passed, 1 skipped, 1 failed). Fix the listing or the test's dependency; do not commit the parquet.
2. **05**: committed `reports/metrics.json` lacks the `analysis` block that `cli.py:411-428` writes; `sensitivity` and `demo_payload` fail on the committed tree; `dvc.lock:242-245` hashes don't match `metrics.json` or `report.html`. Regenerate through the script, or state the gap in copy. No hand-edits of the lock.
3. **04**: `tests/test_evaluate.py:185` reads the gitignored `reports/hpo_seeds.json` and fails on a clean checkout. Make the test skip or use a committed fixture.

**Copy and claim corrections**
4. **02**: served `report.html` is stale: line 31 says "in the winning ballpark" and "only 2 selection origins" (the real protocol uses 9). Hardcoded copy at `m5_full_report.py:171,200,203`; its catalog figure still shows the 0.6161 blend curves. Regenerate through the report script.
5. **02**: add a paired interval for blend vs floor and blend vs best single (the paired-bootstrap code exists). Three of four figures lack axis titles.
6. **05**: `README.md:104-105` says "XGBoost beats logistic on CV business cost", but the record shows zero search trials and no scores. Also add the month-to-month rule baseline (beats it by a median of 23; loses on 4 of 20 splits). The logistic-at-0.5 bootstrap interval is computed (`evaluate.py:744`) but dropped from committed reports; restore it through the script, or state its absence.
7. **10**: two-arm dollar figures mix scales (`qini.py:6-18`, `:93`): incremental conversions counted only among treated rows, send cost charged on every row. Disclose the convention or make both sides consistent through the script; the $0.01 verdict holds. The 0.26pp MDE appears in no artifact; the gate reads a 42,613 row count from an untracked DVC file; figure HTML is gitignored though the README says committed. Add uncertainty to the decile, frontier and cost charts. Fix the two descriptive-only titles.
8. **13**: `DESIGN.md:9, :12, :19-26, :57-58` still describes the v1 MLP (25.4316 MAE, 7.2e-07 parity). Update to the committed LightGBM run (23.7636; 2.65e-4 gap passes only on the relative term). "Bit-for-bit" claim: `params.yaml:26` allows 0.05 MAE drift and `artifacts.py:198` computes the frame checksum without comparing it; either enforce it or soften the copy. `README.md:135-138` links four HTML files that are gitignored; only two of four PNGs are committed. Fix links or commit the figures.
9. **06**: "solved to optimality" appears about 12 times (docs:10, `cardCopy.ts:57`, `story.yaml:3`) with no committed backing. Commit `small_case_cp_sat.json` from a local run, or drop the claim from the headline and card. ALNS uses seed 42 only; add a 5-seed run or a Limits sentence (`story.yaml:289`). `docs:66-71`: explain the 10 s frontier mean (0.89%) next to the 4.23% headline.
10. **07**: 8.4% headline (`story.yaml:2-4`, `docs:6-8, :12-13`): add that its seven-day-block 95% interval crosses zero ([−1.139, 0.192]), or lead with 15.0%, which holds under both protocols. `hpo_*.json` / `README:89-93`: state that the served model had 30 trials vs 15 per challenger. "Measured peak RAM near 2 GB" (`docs:22`, `story.yaml:313, :510`): no committed measurement; remove or commit one.
11. **08**: add bootstrap uncertainty to headline numbers (0.81 s, 67.7 tok/s, $0.12, 2.9×, +53%) from the committed records; no new run. "Quiet machine" and "128 GB" (`story.yaml:23, :48, :288, :355`, `docs:27`) have no committed record; remove or commit. "Exact rebuild" (`tests/test_bench_math.py:119`) reuses stored wall time; re-derive tok/s and $ from records or narrow the claim.
12. **09**: provenance READMEs are false after the relabel. `live_confirmation_20261119/README.md:15-16, :28-29` and `live_repeats_20261126/README.md:7-8` say "default label" / "byte-identical"; the relabelled `live_grading_metrics.json` hashes to `73d1933a…`, not the cited `d3a6fbed…`. `run_repeats.sh:39-40` now passes `--run-label`, which no `run.log` contains; repeats `README.md:16` still calls it "the driver that produced all five runs". Reconcile `DESIGN.md:191` ("8 unplanned calls" removed) with `docs/projects/09-agentic-workflows.md:43, :65-67, :116-118`, which still publish it.
13. **11**: "fastest per task" (`README.md:147-148`, `figures.py:111`: Polars 9 of 10) falls within noise on 8 of 10 tasks; state that or drop the tally. sqlite load cost is called "quantified" (`README.md:204, :135`, `story.yaml:310-311`) but `README.md:108-109` says loading isn't timed separately; align. `docs/assets/projects/11-data-engineering/memory_lollipop.png` is stale (Nov 4) and its title differs from the committed figure; regenerate through `figures.py`.
14. **12**: no paired interval for the 40.30 gain over the lag-24h baseline (`story.yaml:250-252`, `README.md:88-89`); add it in `stages.py:455-462` from committed data. Unequal tuning is not mentioned: LightGBM gets 50 Optuna trials; the MLP uses one config (`params.yaml:27-38`); two dropout-off ablation rows reach 29.5 validation MAE vs LightGBM's 31.9. State this. `features.py:286` plots MI only; add a permutation figure. `README.md:209` links `sensitivity_pruning_lags.html`, which is not committed.
15. **15**: "ceiling" is used for the fluid upper bound, which holds only on average (B1 beats it on 350 of 1,000 test episodes). Qualify at `README.md:74-75`, `docs:91-92`, `story.yaml:34, :168`. `story.yaml:165` cites arXiv 2403.00318 as "Ren et al."; the first author is Jiang. Add the `gap_by_slice` figure to the docs page: `scripts/export_readme_figures.py:65-70` omits it. Add the "no matched external benchmark" limit to the docs.
16. **01**: F1 and precision are never defined. In `scripts/run_e2e_eval.py:101-114` the one unsupported answer counts as a false negative, and all four false positives are budget stops with no answer. Define the metrics in copy (`story.yaml:170, :186`) so "precision 0.9524" isn't read as "95% of answers correct". Commit the drafted lead, Limits and Reproduce changes (docs:5, `story.yaml:2`). `dvc.lock:122-126` is out of date against `dvc.yaml`; regenerate only if the owner approves a lock step; otherwise record it.
17. **03**: the ensemble claim (66 → 35 pages; range-F1 0.388 → 0.533, `story.yaml:159`, `README.md:114`) needs a paired series bootstrap from `nab_sweep.json`. The ensemble appears in no committed figure, and `README.md:190-199` links six HTML files that `reports/.gitignore:12` excludes. Commit a PNG or remove the links.
18. **04**: `story.yaml:405-408` cites DESIGN.md for the 24→15→14 of 250 confusion counts; DESIGN.md doesn't contain them. Commit the source for those counts, or cite the file that does. ECE, T, the HPO CI and seed std exist only in prose or gitignored files; commit or remove.

**Owner decisions (do not act; list in the plan only):** 02 selection-rule disagreement; 03 NAB lock; 07 `aligned_naive` lock and the evaluate → aligned_naive DVC cycle (`dvc.yaml:109-129`); 15 `gap_by_slice` lock; 13 `dvc.lock` stale entries; the `dvc dag` overlap.

**Report**: per item, done / skipped (with reason) / blocked. Include gate exit codes for every touched project and the central gates (ruff, mypy, lint, headline-numbers, docs, short-copy, registry, story-short, mkdocs strict, `git diff --check`, web test/lint/build). Write `cover-issues-result.md` in this folder and list changed files. Do not edit the grades report; I will re-review afterwards.
