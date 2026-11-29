Project: 15 · Dynamic Pricing with RL (post-wave working tree, uncommitted; 2026-11-29, read-only Opus re-review)
Prior grade (record): 9.0 (held). Earlier re-review: 9.1.
Sub-scores: C 9.2 · L 9.2 · R 9.2 · Q 9.0 · S 8.8 · T 9.1 · V 8.8
Axes: Contents 9.20 · Results 9.00 · Technologies 9.05 · Visualizations 8.8
Overall: 9.0. (9.20 + 9.00 + 9.05 + 8.80) / 4 = 36.05 / 4 = 9.0125, not a midpoint, so 9.0.
Verdict vs prior: same as the record, 0.1 below the earlier re-review. Every number I recomputed matches. I mark it down because the copy does not say how little room the ceiling left above B1, and because "seed-level variance is not measured" is inexact.

## Why each sub-score is below 9.0 or short of 9.5
- C 9.2: the structure is complete. Two facts that shape the result are missing. B1's chosen 1.30× is the top step of the price ladder, and its train grid rises at every step (`baselines_val.json` b1_grid 0.141 → 0.524), so the ladder cap binds. The ceiling UB (0.5291) is only +1.42% above B1 (0.5217), so P1's +1.0% bar needed RL to capture about 70% of the available headroom.
- L 9.2: plain and precise, and the post-hoc wording is correct everywhere. One inexact sentence: "seed-level variance is not measured". Validation does measure it (three seeds, 0.5125–0.5144); only test variance is unmeasured.
- R 9.2: all headline numbers trace and recompute. Two problems remain. `gap_by_slice.json` is untracked while README calls it "committed". The rho slices are quoted without their CIs in the docs and story.
- Q 9.0: 40 tests pass. `dvc.lock` has no entry for the new stage, and the `figures` lock entry is stale because `src/dynamic_pricing` changed after the lock. The output JSON does not carry its own post-hoc flag.
- S 8.8: the only external anchors are theory (Gallego and van Ryzin) and an elasticity prior (Bijmolt). No published RL-pricing result or DP-optimal gap is cited, and nothing says that no comparable benchmark exists.
- T 9.1: strong practice: pre-registration, a one-read guard, action masks, common random numbers, a model card, and a fluid bound. The lock gap holds it back.
- V 8.8: four accurate figures. The post-hoc slice result, the one new finding, has only a table and text, with no figure.

## Gaps to 9.0+ (ranked; each with the exact fix)
1. Headroom and ladder cap not stated. `story.yaml:75`, `docs/projects/15-dynamic-pricing-rl.md:39-43`, `README.md:39-40`. Copy-only. Add: "B1's train grid rises at every step and 1.30× is the top ladder price, so the cap binds. UB sits only 1.42% above B1 (0.5291 vs 0.5217), so P1's +1.0% bar required RL to capture about 70% of the remaining headroom."
2. Seed-variance wording is inexact. `story.yaml:164`, `README.md:103`, `MODEL_CARD.md:60`, `docs/...:105`. Copy-only. Replace with: "test-set seed variance is not measured; on validation the three seeds span 0.5125–0.5144, all below B1's 0.5225."
3. Lock and provenance. `dvc.yaml:53-61` has no `dvc.lock` entry; `dvc.lock:30-34` holds a stale `src/dynamic_pricing` hash for `figures`. Owner action, no new run. (a) Commit `reports/gap_by_slice.json`; until then, `README.md:32` "committed" is untrue. (b) Lock only `analyse_gap_by_slice` and `figures` without re-running seal_read (for example `dvc commit analyse_gap_by_slice figures`, after owner sign-off). (c) Narrow the `figures` deps (`dvc.yaml:62-68`) from the whole `src/dynamic_pricing` to the figure modules, so analysis-only edits stop invalidating it.
4. The output does not label itself post-hoc. `src/dynamic_pricing/analyse_gap_by_slice.py:100-104`. Small code change plus a cheap re-run of the analysis script; no sealed read. Add `"status": "post-hoc, computed after sealed read"` and `"multiple_comparison_correction": "none"` to the block. Extend `tests/test_analyse_gap_by_slice.py` to assert both fields.
5. No slice figure. `src/dynamic_pricing/figures.py`, `story.yaml:142`. New figure from committed data, no new run. Add a `gap_by_slice` forest plot: three tercile rows plus three rho rows, point and CI, a zero line, and the caption "post-hoc, uncorrected".
6. Rho slices quoted without CIs. `docs/...:80-81`, `story.yaml:126`. Copy-only. Add the intervals already in the JSON: 0.7 [−0.0107, −0.0055], 1.0 [−0.0137, −0.0080], 1.3 [−0.0139, −0.0070].
7. SOTA context (raises S to about 9.0). `story.yaml:157` or the Limits section. Copy-only. Add one sentence: published RL-pricing studies compare PPO mainly with DP or heuristic policies (for example arXiv 2403.00318), not with a tuned static price under matched constraints, so no external number is directly comparable.

## Verified claims (recomputed from `reports/metrics.json` and `reports/test_episodes.json`)
- All match: RL 0.5120, B1 0.5217, UB 0.5291; lift −1.86%; paired −0.009696, bootstrap (seed 42, 2,000 resamples) [−0.011437, −0.007998]; all 2,000 resamples below zero.
- Also matching: RL vs B0, B2 and B3 at +24.72%, +28.69% and +1.82%; stress vs B1 −3.52% and −0.40%, vs B3 +1.75% and +1.34%. Bound shares 96.76% and 98.60%; RL by rho 97.36%, 96.90% and 95.74%.
- Slices match: tercile cuts 2.178 and 2.878; gaps −0.0174, −0.0105 and −0.0012 with their CIs; rho gaps −0.0082, −0.0107 and −0.0102; win share 35.1%; validation seed means.
- `metrics.json` MD5 3403a760… equals `dvc.lock:16`, so it is back to sealed byte parity. `script_sha256` b3bc69… matches the current script.
- Post-hoc and uncorrected wording is present in `story.yaml:126`, `MODEL_CARD.md:34-36` and `docs/...:73-74`. The earlier reversed sentence ("fixed markup hurts most…") is gone, and the "not luck" overclaim is fixed (`story.yaml:119`).

## Unverified or contradicted claims
- `README.md:32`: "committed post-hoc slice analysis". The file is untracked (`?? reports/gap_by_slice.json`).
- `story.yaml:164` and related lines: "seed-level variance is not measured" contradicts the three validation seed means reported in `ppo_val.json`.
- `metrics.json` `_meta` has `created_at: null`, `git_sha` b9d37131 (where the file did not exist) and uv_lock sha cfaed5…, which differs from the current addd27…. This is the sealed original; restamping it would break lock parity. The open owner decision is unchanged.

## SOTA check (searched 2026-11-29)
- Bijmolt, van Heerde and Pieters (2005, JMR 42(2)) report a mean elasticity of −2.62; the −2.5 prior is a fair anchor. https://scholarhub.vn/publication/New-Empirical-Generalizations-on-the-Determinants-of-Price-Elasticity/dda89f35-a5e0-4a4f-83cf-f03e6d397e73. A 2021 JMR study reports a mean near −0.42 across countries (https://journals.sagepub.com/doi/10.1177/00222437211058102), so the prior may sit on the sensitive side. The −1.5 stress set partly covers this; the article does not mention it.
- Gallego and van Ryzin (1994, Management Science 40(8):999–1020). The abstract confirms that fixed-price policies are asymptotically optimal as volume grows, and that the paper's deterministic upper bound matches this project's UB. Citation correct. https://ideas.repec.org/a/inm/ormnsc/v40y1994i8p999-1020.html
- RL pricing practice: PPO is benchmarked against DP (about a 10% optimality gap; https://www.mdpi.com/2076-3417/15/5/2421) or against heuristics (https://arxiv.org/pdf/2403.00318). The search found no matched PPO-vs-tuned-static benchmark. The article does not state this gap (gap 7).

## Tests and gates run
- `uv run pytest -p no:cacheprovider` in project 15: 40 passed, exit 0.
- `uv run python scripts/lint_story_language.py`: exit 0; 0 errors, 5 warnings across the repo, none for 15.

## Stop conditions hit
- Not run, by constraint: `dvc repro`, `dvc status`, `seal_read`. Lock parity was checked by MD5 and git history only.
- Full papers were not read; only abstracts and search summaries.
- Nothing was edited except this report, and no git mutations were made.
