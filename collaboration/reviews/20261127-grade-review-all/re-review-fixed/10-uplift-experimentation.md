# Re-review of the fixed copy: 10 uplift experimentation (2026-11-28, read-only)

Prior record: 9.0. Prior review: 8.9. Previous re-review: 8.8. Re-review overall: **8.9** (8.925, midpoint rounded down). Sub-scores C 9.0 · L 9.0 · R 9.1 · Q 9.1 · S 8.4 · T 9.0 · V 8.9. Axes: Contents 9.00, Results 8.75, Technologies 9.05, Visualizations 8.90. Arithmetic: 35.70 / 4 = 8.925.

## Fix verification
1. "3–4× hot" → "spread 3–4× too wide; planning money about 2× hot vs DR" (`MODEL_CARD.md:52`, `README.md:158`): landed. Also `story.yaml:12, :202, :289, :303, :381`. No "3–4× hot" or "~2× hot" left.
2. `DESIGN.md:71` "~2×" and `DESIGN.md:12` "minutes": landed. "end-to-end in minutes" removed from `README.md:5, :31` too.
3. `DESIGN.md:114` path → `analysis.cuped_multivariate`: landed. README `:47, :85` and `MODEL_CARD.md:45` also moved from `_meta.*` to `analysis.*`.
4. `power.py:9–10` docstring names the unpooled form: landed. README `:52` "Fleiss" → "unpooled".
5. `docs/projects/10-uplift-experimentation.md:94` determinism claim: landed (deleted, along with "14/14 DQ checks" and "~30 s").
6. `README.md:54` minimum detectable effect wording: landed.

## Remaining gaps (ranked)
1. No comparison with published uplift work. No S-learner arm; no literature placement for Hillstrom in README, MODEL_CARD, `story.yaml` Limits (`:291–310`) or the docs page. UTBoost (arXiv 2312.02573) reports S, T and X learners within one SE of each other on Hillstrom; UpliftBench (arXiv 2608.00915) reports simple estimators lead within fold noise. The project's "T vs response not established" finding fits this, but the article does not say so. Copy fix; an S-learner arm is a cheap new run.
2. `docs/projects/10-uplift-experimentation.md:65–66` refers to "the primary policy-value interval below", which the page does not give. The page has no multi-arm DR/IPW section and no Limits section; the README covers both (`:117–171`, `:202`). Copy fix.
3. `DESIGN.md:11` "deterministic under `seed: 42`" with no test cited: same blanket claim deleted from the docs page. Cite a test or soften.
4. Docs page no longer gives a DQ gate count after the line-94 deletion (line 27 says "DQ gates"). Minor copy fix.
5. Docs page shows only the three two-arm figures. The uplift-by-decile chart, the evidence for the 3–4× claim, is in the story but not on the docs page.

## Verified (recomputed from `reports/metrics.json`)
- T-learner vs random: +$2,812.34 on a $4,025.80 base = +69.9% ("+70%" holds); CI [$718, $4,767].
- Response model delta +$855.66 (copy "+$856"); Qini difference CI [−8.18, 9.52]; value difference CI [−$3,617, −$48]; X-learner Qini 5.90, value $4,564.
- Planning vs DR: $35,514 / $17,967 = 1.98 ("about 2× hot" holds).
- Decile spread: predicted vs measured 3.7× (max-min) and 4.2× (top-to-bottom); "3–4×" holds.
- Power: unpooled 3,062.28 → 3,063 stated; pooled gives 3,065.03.
- MDE at n = 21,306 per arm: 0.258 pp ("about 0.26 pp").
- "~61 of ~145" incremental conversions: (6,838 + 106.53) / 114 = 60.9.
- DR: best-arm minus random $6,990 [$1,107, $13,282]; best-arm minus single-arm −$2,902 [−$7,702, $1,965].

## SOTA (2026-11-28; searched, arXiv papers not opened)
- UTBoost (arXiv 2312.02573): Hillstrom Qini with LightGBM base learners; learners statistically tie. Not cited by the project.
- UpliftBench (arXiv 2608.00915): simple estimators lead on Hillstrom within fold noise. Supports the project's "ranking not established" finding; not cited.

## Gates run by reviewer
`lint_story_language.py`: exit 0, none for 10. `pytest` in project 10: 71 passed, 40.5 s.

## Not run
No `dvc repro`, regeneration, or hosted calls. Figures checked against captions and `metrics.json`, not rendered. No repository files touched.
