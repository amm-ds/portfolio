Project: 15 · Dynamic Pricing with RL. Committed-tree re-review, read-only.
Date: 2026-11-30 · HEAD 2c23aa20 · Reviewer: Claude (Opus)
Prior record: 9.0 (2026-11-29 post-wave re-review of the uncommitted tree).

## Scores

| Axis | Sub-scores | Axis score | Reason |
|---|---|---:|---|
| Contents | C 9.3 · L 9.3 | 9.30 | The story is complete, and the headroom and ladder cap are now stated. The UB ceiling holds only in expectation, and the copy does not say so. The docs page leaves out the benchmark-gap limit. |
| Results | R 9.4 · S 8.9 | 9.15 | Every headline number recomputes exactly from committed episodes. The bound-share statistic compares expected-value UB with realised episodes, and that is not disclosed. One SOTA citation is misattributed. |
| Technologies | Q 9.1 · T 9.1 | 9.10 | 41 tests pass, the gates are clean, and the masking, CRN, pre-registration and one-read guard are strong. The headline gate does not cover the docs page. |
| Visualizations | V 9.0 | 9.0 | The new gap_by_slice forest plot is accurate and labelled post-hoc. It is not exported to the docs page. Its x-range is about twice the data span. |

**Overall: 9.1.** (9.30 + 9.15 + 9.10 + 9.00) / 4 = 36.55 / 4 = 9.1375, which rounds to 9.1.

Up from 9.0. Since the prior review, prior gaps 1, 2, 4, 5, 6 and 7 are fixed in committed copy. Prior gap 3 (lock and restamp) is an owner decision and is excluded from this review.

## Gaps to 9.0 (ranked)

All axes are already at or above 9.0. These are the ranked gaps that keep the project below about 9.3.

1. **UB is a ceiling in expectation, not per episode, and the copy does not say so (S, L).**
   - The evidence comes from `reports/test_episodes.json` (test set, normalised profit). UB falls below B1 on 350 of 1,000 episodes, below RL on 235, below B3 on 214, and below B2 on 49.
   - The cause is in `src/dynamic_pricing/bound.py:35-36`: the LP bounds expected sales and profit. Bound share is then a ratio of means (`metrics.json` `bound_share_method`). That makes it valid only at the aggregate level.
   - The only test is `tests/test_baselines.py:23-35`, which checks dominance on zero-noise fixtures.
   - The copy says "ceiling" with no qualifier at `README.md:74-75`, `docs/projects/15-dynamic-pricing-rl.md:63,91-92`, `story.yaml:34,168` and `DESIGN.md:35-37`.
   - Fix (copy only): add one sentence. "UB bounds expected profit; on individual stochastic episodes B1 exceeds it 35% of the time, so bound share is meaningful only as a ratio of means."
2. **Misattributed SOTA citation (S, L).**
   - `story.yaml:165` cites "Ren et al., 2024" for arXiv 2403.00318. The arXiv page lists Jinyang Jiang as first author, with Tao Ren third.
   - The paper is a general DRL-for-management paper, not a dedicated RL-pricing study.
   - Fix: write "Jiang et al., 2024", or drop it and keep only Nomura, Liu & Nishi (2025, Applied Sciences 15(5):2421). That citation is verified correct; its abstract describes PPO against DP for perishable pricing and ordering.
3. **The docs page is missing the new slice figure and the benchmark limit (V, C).**
   - The Phase-2 article quotes the post-hoc slice numbers at `docs/projects/15-dynamic-pricing-rl.md:74-87` with no figure.
   - `scripts/export_readme_figures.py:65-70` exports only 4 figures for project 15 and omits `gap_by_slice`. `docs/assets/projects/15-dynamic-pricing-rl/` therefore has no `gap_by_slice.png`.
   - The "No matched external benchmark" limit at `story.yaml:165` is missing from the docs Limits section (`docs/...:98-111`).
   - Fix: add `"gap_by_slice"` to the export tuple, regenerate the PNG, embed it after docs line 87, and add the one-sentence limit to the docs page.
4. **The headline gate does not cover the docs surface (Q).**
   - `scripts/check_headline_numbers.py:304-309` checks RL 0.5120 and -1.86 only in `README.md` and `story.yaml`. The docs page that carries the same numbers (`docs/...:10,62,68`) is not guarded.
   - Fix: add the docs page to `surfaces`, or add a docs-specific claim entry.
5. **The B2 tuned optimum sits at a grid corner (L).**
   - In `reports/baselines_val.json` `train.best_b2`, behind 20% is the grid maximum and ahead 5% is the grid minimum. The B2 grid binds the same way the B1 cap does, but only the B1 cap is disclosed (`story.yaml:75`).
   - B2 is a secondary comparator, so this is low impact.
   - Fix: add one clause, "B2's optimum also sits at the grid corner, so B2 may be under-tuned," next to the B1 cap sentence.
6. **The slice figure's x-range is loose (V).**
   - The x-axis range in `reports/figures/gap_by_slice.json` is [-0.04, 0.02]. The intervals span [-0.0205, +0.0010], so the data fill about half the axis.
   - Fix: tighten the range to about [-0.025, 0.005] in `src/dynamic_pricing/figures.py`, keeping the zero line.

Excluded by instruction: the `analyse_gap_by_slice` DVC lock and the restamp-versus-lock conflict. No RL metric values were changed or proposed for change.

## Verified claims

All values below were recomputed from committed `reports/test_episodes.json` and cross-checked against `reports/metrics.json`.

- **Means.** RL 0.512003, B1 0.521698, UB 0.529123, B0 0.410528, B2 0.397845, B3 0.502838. Violations are 0 for B0–B3 and RL. Verdicts: P1 fail, P2 pass, P3 context_only.
- **Primary contrast.** Relative lift is -1.8585%. The paired difference is -0.0096956. An episode bootstrap (numpy default_rng(42), 2,000 resamples) gives [-0.011437, -0.007998], which matches `metrics.json` `primary.paired_difference` exactly.
- **Secondary lifts.** RL beats B0 by +24.72%, B2 by +28.69% and B3 by +1.82%.
- **Headroom.** UB/B1 - 1 = 1.423%. The +1% bar needs 70.3% of the headroom, which matches the "about 70%" in the copy.
- **Win share and bound shares.** RL wins 35.1% of episodes. Bound share is 96.76% for RL and 98.60% for B1. RL's share by rho is 97.36%, 96.90% and 95.74%.
- **Stress sets** (from `metrics.json`). At mean -1.5, RL vs B1 is -3.52% and RL vs B3 is +1.75%. At mean -3.5, RL vs B1 is -0.40% and RL vs B3 is +1.34%.
- **Post-hoc slices** (`reports/gap_by_slice.json`). The block carries `status` and `multiple_comparison_correction` labels. Tercile cuts are 2.178 and 2.878.
  - Tercile gaps: -0.0174 [-0.0205, -0.0143], -0.0105 [-0.0138, -0.0073], -0.0012 [-0.0033, +0.0010].
  - Rho gaps: -0.0082 [-0.0107, -0.0055], -0.0107 [-0.0137, -0.0080], -0.0102 [-0.0139, -0.0070].
  - `resamples_below_zero` is 2000/2000.
  - The file is now tracked (prior "untracked" gap closed). `script_sha256` 129e21f0… equals the shasum of the committed script.
- **Validation.**
  - Seeds 0/1/2 score 0.512536, 0.514370 and 0.514288 (`ppo_val.json`), so the 0.5125–0.5144 span is correct.
  - B1 validation is 0.522480, or 0.5225.
  - The B1 train grid rises monotonically from 0.1410 to 0.5238, so the cap binds at action 6 (1.30×).
- **Access log.** `reports/sealed_access.json` holds exactly one `seal_read` entry for each of the test, m1_5 and m3_5 sets.
- **Code reference.** `docs/...:47` cites `src/dynamic_pricing/env.py:183-197`. Those lines contain exactly the `action_masks` method.
- **SOTA (checked online 2026-11-30).** Nomura, Liu & Nishi (2025), Applied Sciences 15(5):2421, is confirmed: PPO against DP for perishable pricing and ordering. arXiv 2403.00318's first author is Jiang, not Ren (gap 2). The Gallego and van Ryzin 1994 DOI is unchanged and was verified in the prior review.

## Gate/tests run

| Command (cwd) | Exit | Result |
|---|---:|---|
| `uv run pytest -q` (projects/15-dynamic-pricing-rl) | 0 | 41 passed; only Gymnasium and coverage warnings |
| `uv run python scripts/check_headline_numbers.py` (repo root) | 0 | pass |
| `uv run python scripts/lint_story_language.py` (repo root) | 0 | 14 stories, 0 errors, 0 warnings |
| Ad-hoc read-only Python recomputation over `reports/*.json` | 0 | the first attempt hit a KeyError on UB `violations` (exit 1); it was rerun correctly |

Not run, by constraint: `dvc repro`, `dvc status`, `seal_read`, and any hosted or paid API. No repository file was edited except this report, and no git mutations were made.
