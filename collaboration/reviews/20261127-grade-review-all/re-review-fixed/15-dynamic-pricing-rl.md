# Re-review of the fixed copy: 15 dynamic pricing RL (2026-11-28, read-only)

Prior record: 9.0 (held). Earlier re-review: 9.1. Re-review overall: **9.1** (9.075, not a midpoint). Sub-scores C 9.3 · L 9.2 · R 9.3 · Q 9.0 · S 8.9 · T 9.1 · V 8.9. Axes: Contents 9.25, Results 9.10, Technologies 9.05, Visualizations 8.9. Arithmetic: 36.30 / 4 = 9.075.

## Fix verification
1. "statistically tied" → "not distinguishable from zero": landed (`story.yaml:126`, `MODEL_CARD.md:47`, `docs/projects/15-dynamic-pricing-rl.md:78–80`). No remaining instance.
2. README names `reports/gap_by_slice.json` (`README.md:32–33`) and adds `python -m dynamic_pricing.analyse_gap_by_slice` to Reproduce (`README.md:89`): landed.
3. `story.yaml:126` names `resamples_below_zero` as the source of "all 2,000 resamples": landed. The value is from the full paired difference (`analyse_gap_by_slice.py:84`), not a slice.
4. Corrections round, checked: analysis writes `reports/gap_by_slice.json`; new stage at `dvc.yaml:53–61`; `reports/metrics.json` byte-identical to sealed commit 3fd1f98a, MD5 3403a760…, matching `dvc.lock:16`; post-hoc wording in `story.yaml:126`, `MODEL_CARD.md:34–36`, docs `:73–74`; `script_sha256` in `gap_by_slice.json` matches the current script.
5. C5 lock for the new stage: open by design (`OPEN_QUESTIONS.md:25`).

## Remaining gaps (ranked)
1. `analyse_gap_by_slice` has no `dvc.lock` entry (`dvc.yaml:53–61` unlocked). Owner decision. `dvc repro --dry` is blocked by project 01's overlapping outputs.
2. The restamp plan conflicts with the lock. `stamp_metrics_meta --check` fails on 15 because `metrics.json` "did not exist at `_meta.git_sha` b9d37131b0". The restored `_meta` has `created_at: null` and a uv_lock sha (cfaed5…) differing from today's `uv.lock` (addd27…). Restamping as planned (`re-review-result.md:100`) changes the MD5 and makes `dvc.lock:16` stale again: the same defect commit afe67bc8 caused. Owner decision: exempt sealed artifacts from the stamp check, or stamp and relock together.
3. `reports/gap_by_slice.json` is untracked and has no `_meta` block. Until committed, "committed post-hoc slice analysis" (`README.md:32`) is not true. Commit (owner).
4. `story.yaml:119` "so the loss is not luck in this test" overclaims; the other copy uses paired-contrast wording. Copy fix.
5. No learning-based or bandit pricing baseline (for example Thompson-sampling pricing). Single seed's checkpoint kept; seed variance not measured (docs ~line 104). New run.
6. Slice result has no figure, only a table and text. New analysis, no new run.

## Verified (recomputed from `reports/test_episodes.json` and `reports/metrics.json`)
- RL mean 0.5120, B1 mean 0.5217; relative lift −1.8585%; paired difference −0.009696.
- Bootstrap (seed 42, 2,000 resamples): [−0.011437, −0.007998], matching `primary.paired_difference`; all resamples below zero.
- RL beats B0 by 24.72%, B2 by 28.69%, B3 by 1.82%; RL wins 35.1% of 1,000 paired episodes.
- Slice means and intervals match `gap_by_slice.json`: −0.0174 [−0.0205, −0.0143]; −0.0105 [−0.0138, −0.0073]; −0.0012 [−0.0033, +0.0010]. Stock-pressure means −0.0082, −0.0107, −0.0102. Tercile cuts 2.178 and 2.878.
- Bound shares 96.76% (RL), 98.60% (B1); zero violations for every policy.

## SOTA (2026-11-28)
- Gallego and van Ryzin (Management Science 40(8):999–1020, 1994; DOI 10.1287/mnsc.40.8.999): citation correct; abstract supports that fixed-price policies are asymptotically optimal as volume grows, which explains B1's strength. Disclosed in story, card and docs. Only abstracts reachable.
- No learning-based or bandit baseline; the article scopes results to the simulator. No further benchmark numbers cited.

## Gates run by reviewer
`lint_story_language.py`: exit 0, none for 15. `pytest` in project 15: 40 passed. `stamp_metrics_meta --check`: exit 1, five stale artifacts including 15's `metrics.json` (expected; see gap 2).

## Not run
No `dvc repro` or `seal_read`; lock parity checked by MD5 only. Read and report only; nothing edited, committed, or published.
