Project: 15 · Dynamic Pricing with RL. Working-tree re-review, read-only.
Date: 2026-12-01 · HEAD 2c23aa20 plus uncommitted cover-issues edits · Reviewer: Claude (Opus)
Prior record: 9.1 (2026-11-30 committed-tree re-review).

Uncommitted edits in scope: `docs/projects/15-dynamic-pricing-rl.md`, `projects/15-dynamic-pricing-rl/README.md`, `projects/15-dynamic-pricing-rl/story.yaml`, `scripts/export_readme_figures.py` (adds `gap_by_slice`), and the untracked `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png`.

## Scores

| Axis | Sub-scores | Axis score | Reason |
|---|---|---:|---|
| Contents | C 9.4 · L 9.4 | 9.40 | The docs page now carries the slice figure and the no-external-benchmark limit. README, story and docs now say UB bounds expected profit, with the 350/1,000 count. The table row label "UB fluid ceiling" and the B2 grid corner are still unqualified. |
| Results | R 9.4 · S 9.2 | 9.30 | Headline numbers are unchanged and recompute. The new "B1 exceeds UB on 350 of 1,000" claim recomputes exactly. The SOTA citation is now "Jiang et al., 2024" on both surfaces. |
| Technologies | Q 9.1 · T 9.1 | 9.10 | 41 tests pass and both gates are clean. The export tuple now includes `gap_by_slice`. The headline gate still does not cover the docs page. |
| Visualizations | V 9.2 | 9.20 | The slice forest plot is exported, embedded with alt text, and labelled post-hoc and uncorrected. Its x-range is still [-0.04, 0.02], about twice the data span, and the y labels print `\|epsilon\|` rather than `\|ε\|`. |

**Overall: 9.2.** (9.40 + 9.30 + 9.10 + 9.20) / 4 = 37.00 / 4 = 9.25, a midpoint, which rounds down to 9.2.

Up from 9.1 on the prior scale (9.1375). Prior gap status:

- Gap 1 (UB in expectation only): **closed** in prose. `README.md:74-77`, `story.yaml:34,168` and `docs/...:93-96` now state the expectation-level scope and the 350/1,000 count. A cosmetic residual is listed below.
- Gap 2 (misattributed citation): **closed.** `story.yaml:165` and `docs/...:116-117` say "Jiang et al., 2024".
- Gap 3 (docs figure and benchmark limit): **closed** in the working tree. The figure is exported, `gap_by_slice.png` exists and is embedded at `docs/...:89`, and the limit is at `docs/...:114-118`. The PNG is untracked and the export-script change is uncommitted, so this needs to land in a commit.
- Gap 4 (headline gate misses docs): **open.**
- Gap 5 (B2 grid corner): **open.**
- Gap 6 (slice x-range): **open.**

## Gaps to 9.0 (ranked)

All axes are at or above 9.0. These are the ranked gaps that keep the project below about 9.3.

1. **The headline gate does not cover the docs surface (Q).**
   - `scripts/check_headline_numbers.py:306-310` lists only `README.md` and `story.yaml` for project 15. The docs page carries RL 0.5120 and -1.86% too.
   - Fix: add `"//docs/projects/15-dynamic-pricing-rl.md"` to that claim's `surfaces`. Project 04 already uses this pattern at line 370.
2. **The B2 tuned optimum sits at a grid corner, and the copy does not say so (L).**
   - `reports/baselines_val.json` `train.best_b2` is behind 20% (the grid maximum) and ahead 5% (the grid minimum). Only the B1 cap is disclosed (`story.yaml:75`, `README.md:40-41`, `docs/...:41-42`).
   - Fix: add one clause next to the B1 cap sentence: "B2's optimum also sits at a grid corner, so B2 may be under-tuned."
3. **The slice figure's x-range is loose, and the labels use ASCII (V).**
   - `src/dynamic_pricing/figures.py:37,273`: `_padded_range` gives [-0.04, 0.02] for intervals spanning [-0.0205, +0.0010].
   - Fix: use a smaller pad (about [-0.025, 0.005], keeping the zero line). Render `|ε|` in the y-axis labels, then regenerate the report JSON and docs PNG.
4. **Unqualified "ceiling" labels remain (L, cosmetic).**
   - The table row "UB fluid ceiling" / "UB — relaxed fluid ceiling" appears at `README.md:55`, `story.yaml:115` and `docs/...:63`. "Ceiling" also appears at `story.yaml:128,141,202,224` and `DESIGN.md:33`.
   - The nearby prose now qualifies it, so the impact is low.
   - Fix: rename the row to "UB — expected-profit bound" and the figure caption at `story.yaml:224` to match.

Excluded by instruction: the `analyse_gap_by_slice` DVC lock and the restamp-versus-lock conflict. No RL metric values were changed or proposed for change.

## Verified claims

- **UB in expectation only.** Counts from `reports/test_episodes.json` `sets.test.policies`: B1 > UB on 350 episodes, RL on 235, B3 on 214 and B2 on 49. This matches the new copy ("350 of 1,000").
- **B2 tuning.** `best_b2` = {behind 20.0, ahead 5.0, train mean 0.40228}. Both values sit at grid edges (gap 2).
- **Slice figure.** `docs/assets/projects/15-dynamic-pricing-rl/gap_by_slice.png` was inspected. The title says post-hoc and uncorrected 95% CIs. The subtitle correctly says only the most-sensitive tercile interval crosses zero. Points and intervals match the `gap_by_slice.json` values recorded in the 2026-11-30 review.
- **Citation.** The arXiv 2403.00318 first author is Jiang, as checked online in the 2026-11-30 review. Both surfaces now match.
- **Headline numbers** are unchanged from the 2026-11-30 verification (RL 0.5120, B1 0.5217, lift -1.86%, CI [-0.011437, -0.007998]). The headline gate reconfirms README and story.

## Gate/tests run

| Command (cwd) | Exit | Result |
|---|---:|---|
| `uv run pytest -q -o addopts=""` (projects/15-dynamic-pricing-rl) | 0 | 41 passed, 2 warnings |
| `uv run python scripts/check_headline_numbers.py` (repo root) | 0 | 24 claims, 0 findings |
| `uv run python scripts/lint_story_language.py` (repo root) | 0 | 14 stories, 0 errors, 0 warnings |
| Ad-hoc read-only Python over `reports/test_episodes.json` and `reports/baselines_val.json` | 0 | counts above |

Not run, by constraint: `dvc repro`, `dvc status`, `seal_read`, and any hosted or paid API. No repository file was edited except this report, and no git mutations were made.
