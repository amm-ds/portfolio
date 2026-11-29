# Re-review of the fixed copy: 12 Tabular ML lifecycle (2026-11-28, read-only)

Prior record: 8.8. Re-review overall: **8.8** (same). Sub-scores C 9.0 · L 8.7 · R 9.0 · Q 9.0 · S 8.0 · T 9.0 · V 8.8. Axes: Contents 8.85, Results 8.5, Technologies 9.0, Visualizations 8.8.

## Fix verification
- C1 permutation sign: landed in code (`features.py:234`, test at `tests/test_features.py:106`) and copy (`story.yaml:160`, `story.yaml:344-345`, `docs/projects/12-tabular-ml-lifecycle.md:42-43`). `metrics.json` gains `analysis.permutation_val_mae_increase`; order matches MI. Not landed in the committed contract: `data/feature_selection.json:82` still holds the negated values.
- C2 epoch and design lines: landed (`story.yaml:413-416`, `DESIGN.md:12, 27, 30`).
- Naive-baseline provenance: landed in `story.yaml:245-250`, `docs:66-71`, `README.md:85-87`. The README omits the MD5 caveat (local `33c945eb…` vs `dvc.lock:72` `c426c86d…`).
- Early-stopping claim: landed in all 7 places; the figures match the payload.

## Remaining defects
1. `data/feature_selection.json:82`: negated permutation values disagree with corrected `metrics.json`. This is the 12→13 contract (`README.md:40`). Fix: rewrite from the same probe (new analysis) or rerun.
2. `DESIGN.md:33`: "measures the damage" is false for dropout-on rows. Copy fix.
3. No state-of-the-art framing (TabPFN, TabM, RealMLP, TabArena, ensembles). Gain over the floor is reported only against lag 168 h, while the best naive baseline is 24 h (64.1). Copy fix for the comparison; new analysis (no run) for the gain against the best naive baseline.
4. Naive-baseline source parquet is not committed and does not match `dvc.lock`. The script `scripts/analyse_naive_baselines.py` is untracked and has no reproduce line. Fix: commit it and add a reproduce line.
5. The early-stopping sentence repeats about 8 times (`story.yaml:192, 226, 305, 353, 416, 503`; `docs:82`; `README.md:96`). The training section is 551 words against a 550 budget. Copy fix.
6. `_meta.git_sha` stale: expected until restamp.

## Verified
Served LightGBM gain 49.21 with CIs; `n_blocks` 8; validation MAE 31.94 vs 35.13; test MAE 23.76 vs floor 72.98; ablation argmin 29.52; naive 65.46 and 64.07; pruning keeps `atemp`, drops `temp` (r = 0.987); MI and permutation order.

## Gates run by reviewer
- `uv run --frozen pytest -q` in project 12: 44 passed.
- `lint_story_language.py`: exit 0 (project 12 word-budget warning only).

## Not run
No `dvc repro`, `seal_read`, hosted calls, or benchmarks. No files edited; nothing committed.

## SOTA check
One search: TabArena (arXiv 2506.16791v4, https://arxiv.org/html/2506.16791v4). Gradient-boosted trees remain strong; TabPFNv2 and TabICL are strong on small data; cross-model ensembles lead. The project has no such baseline and does not explain that a hand-written MLP losing to tuned LightGBM is expected under a 240 s budget.
