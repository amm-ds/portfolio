# Re-review of the fixed copy: 04 NLP classification with transformers (2026-11-28, read-only)

Prior record: 8.6. Previous re-review: 8.7. Re-review overall: **8.7** (8.6875, rounded). Sub-scores C 9.0 · L 8.6 · R 8.5 · Q 8.9 · S 8.4 · T 8.9 · V 8.6. Axes: Contents 8.80, Results 8.45, Technologies 8.90, Visualizations 8.60. Arithmetic: 34.75 / 4 = 8.6875.

## Fix verification
1. Interval [−0.0081, +0.0060] and McNemar (b=6, c=7, p=1.000) tied to the replication's −0.0011 delta: landed in `docs:12–15`, `docs:70–75`, `README:84–93`. **Not landed in `story.yaml`**, which still attributes the interval to the committed gain (story was not in the fix list).
2. Docs `:8` cascade flip and tolerance wording: landed. Rows file confirms: bounded test 0.9460→0.9470, fresh 0.9529→0.9519, divergence 0.00204 vs tolerance 0.003.
3. Central fix: docs opening keeps short_version verbatim with disclosure after (`docs:6–8`); README:53, `docs/projects/index.md:16`, `storyShort.ts:14` match. Landed.
4. Earlier round: DESIGN.md calibration pointer, "local, not committed" note (`docs:148`), XLNet non-comparability sentence all present. Landed.

## Remaining gaps
1. Interval still called the interval of "the gain" next to the committed +0.001. Copy fix at `story.yaml:17, 239–241, 349–352, 409–412, 501, 527–530` and `docs/projects/04-nlp-classification.md:133–134`.
2. Several fresh-split numbers exist only in gitignored local files (`fresh_holdout.json`, `selection.json`, `hpo_seeds.json`): TF-IDF fresh 0.8785 (`story.yaml:8`); keyword router 0.9061 with 75.4% on keyword path (`docs:69`, `README:83`); scale ladder fresh 0.9067 / 0.9219 / 0.9428 (`docs:88–91`); HPO +0.0073, CI [−0.0048, +0.0204] (`docs:50`, `README:244`); seed mean 0.8910 ± 0.0042 (`README:254`). Commit the files or derived values (no new run).
3. Cascade figure: `reports/figures/llm_cascade_comparison.json` places error bars (y=0.95393, arrayminus 0.0091, array 0.0050) on the committed cascade bar, though the interval belongs to the replication delta. Re-plot from a replication marker or plot the delta (no new run).
4. Headline disagreement: `story.yaml:242–244` says the 0.0020 divergence is inside tolerance, "so the committed run stays the headline"; `docs:8` says the decision flips on re-run. Copy fix.
5. No score on the full 7,600-row AG News test set, so no published comparison. New run (low cost, local).

## Verified (recomputed from `llm_cascade_rows_20261126.jsonl`)
- Replication macro-F1 validation 0.96015→0.95767, test 0.94602→0.94704, fresh 0.95294→0.95189; match `llm_cascade_paired_ci.json`.
- Review counts 6/16/22; McNemar b=6, c=7, exact p=1.000.
- Paired bootstrap (2,000 resamples, seed 42): [−0.008113, +0.005961].
- Committed cascade table matches `llm_cascade.json`; 96.933 s; $0.023671; selected cascade.
- Ladder values in `metrics.json` match README:54–60.
- Scale deltas +1.51 / +1.61 / +1.29 vs copy +1.5 / +1.6 / +1.3.
- "~40× faster": 4477.8/112.5 = 39.8×.
- Probe peak 0.9477 in `history_probe4.json`.

## Unverified or contradicted
- Local-only numbers in gap 2: could not be checked (files missing from tree).
- Interval misattribution in gap 1: contradicted by the artifact.
- DESIGN.md calibration values (T=0.927, ECE 0.0360→0.0227): no artifact to check.

## SOTA (2026-11-28)
- XLNet ~95.5% on full AG News test (arXiv 1906.08237; nlpprogress). The project's 0.953 fresh and 0.946 bounded accuracy come from 1,000-row subsets; the article says this (`docs:136–138`, `story:354–356`).
- Leaderboard (hyper.ai) shows several entries around 95.5% and above; the project's gap is about 1–2 pp, unmeasured on the standard split. Survey arXiv 2008.00364 gives the same XLNet figure.

## Gates run by reviewer
`pytest -o addopts=""` in project 04: 92 passed, 3 warnings. `lint_story_language.py`: exit 0, none for 04. `check_headline_numbers.py`: 24 claims, 0 findings.

## Not run
No `dvc repro`, provider or paid calls, or benchmarks. No files edited; nothing committed.
