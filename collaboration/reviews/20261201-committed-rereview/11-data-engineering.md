# Committed-tree re-review: 11 DataFrame engines benchmark

Date: 2026-12-01 · Tree: HEAD `2c23aa20` plus the uncommitted 2026-12-01 cover-issues edits (working tree read as-is: `README.md`, `DESIGN.md`, `story.yaml`, `docs/projects/11-data-engineering.md`, `src/data_engineering/{figures,report}.py`, rebuilt `reports/`, and re-exported docs PNGs `memory_lollipop.png` and `speedup_overview.png`, both dated 2026-12-01) · Read-only.
Previous re-review (2026-11-30): 8.9.

| Axis | Sub-scores | Score | Reason |
|---|---|---|---|
| Contents | C 9.0 · L 8.8 | **8.90** | The sqlite overclaims ("quantified", "conversion constant", "conversion cost of seconds") are gone from the README, docs, DESIGN and story. The pandas 3 note and the scalability point-estimate caveat are now in both Limits sections. But the story still states the old "Polars wins 9 of 10" tally in two places, and these contradict the new bold lead in the same section. One caption still calls the sqlite band the cost of loading. |
| Results | R 9.2 · S 8.9 | **9.05** | Headline numbers are unchanged and still recompute. Ties are now labelled when the top two engines' repeat ranges overlap: in `results.md`/`report.html` (8 ties, 2 clear), in the README finding and in the dot-plot subtitle. Scalability is labelled as point estimates from 2 repeats × 3 sizes with no interval. The story's engine table still shows 9 / 10 and 1 / 10. |
| Technologies | Q 9.0 · T 9.1 | **9.05** | 49 tests pass, and the story lint is clean. The new tie logic in `report.py:45-51` and `figures.py:107-121` has no test. The dot-plot tally hardcodes "Polars" as the clear winner and "Polars and DuckDB" as the tied pair, without reading the engine names from the data. It is true today, but it would mislabel silently on a rerun. |
| Visualizations | V 9.0 | **9.00** | `memory_lollipop.png` is re-exported and its title matches the JSON ("sqlite peaks highest (to 1,520 MB)…"). The speedup subtitle is now scoped ("left panel vs pandas: …"). The dot-plot subtitle no longer overclaims. The right "vs sqlite" panel still has no x-axis title (`xaxis2` title is null in the committed JSON). |

**Overall: 9.0** = (8.90 + 9.05 + 9.05 + 9.00) / 4 = 36.00 / 4 = 9.00. This is up 0.1 from 8.9.

## Prior gaps (2026-11-30)

| # | Gap | Status |
|---|---|---|
| 1 | "Fastest per task" tally inside repeat noise | **Mostly closed.** The README:147-149 finding, the `report.py` tie column, the dot-plot subtitle, the story results lead (story:272-273) and the evaluation table (story:381) are all fixed. Still open: story:207-212 (table "Fastest tasks" 9 / 10, 1 / 10) and story:282 ("`Polars` wins `9` of `10` tasks and `DuckDB` wins `distinct_sort`"). |
| 2 | sqlite conversion "quantified" | **Closed.** README:42-43, 134-136 and 205-206, docs:36-37, DESIGN:111-112 and story:311-314 now say loading is included but not timed separately. One related caption residue is listed as new gap 3. |
| 3 | Stale docs `memory_lollipop.png` | **Closed.** Re-exported 2026-12-01, and the PNG title matches the committed JSON. |
| 4 | Speedup subtitle reads pandas-only, and the right x axis has no title | **Half closed.** The subtitle is scoped to the left panel. The right panel x axis is still untitled. |
| 5 | Scalability statistical care | **Closed (copy).** README:138 and docs Limits say "point estimates from 2 repeats × 3 sizes with no interval". More repeats would be a new run, which is the owner's call. |
| 6 | pandas 3 gap disclosed only in the story | **Closed.** README:168-169 and docs:95-96. |
| 7 | Root README "parity gate" | **Closed.** Root `README.md:60` now reads "post-run parity check". |

## Gaps to a firm 9.0+ (ranked)

1. **The story still carries the old 9-of-10 tally (L, S).** `story.yaml:209-212`: the table column "Fastest tasks" reads Polars **9 / 10** and DuckDB 1 / 10 (distinct_sort). `story.yaml:282` reads "`Polars` wins `9` of `10` tasks and `DuckDB` wins `distinct_sort`". Both contradict story:272-273 and story:381, and the committed `results.md` tie column. Copy-only fix: change the column to "Clearly fastest" with Polars 2 / 10 (read_csv, partitioned_read), DuckDB 0 / 10 and "8 within noise", and change the :282 bullet to match.
2. **The tie logic is untested and partly hardcoded (Q).** `figures.py:107-121` counts clear wins but always prints "Polars clearly fastest … Polars and DuckDB overlap". `report.py:45-51` has no test either. Fix: build the subtitle from `ordered[0]` and `ordered[1]` (for example "{winner} clearly fastest on …"), and add a small `tests/test_report.py` case on a synthetic metrics dict with one overlapping task and one separated task. This is an offline rebuild, not a new run.
3. **Caption residue on the sqlite band (L).** The `story.yaml:438-440` caption for `task_times_dotplot` says the 1.9-5.9 s band shows "the measured cost of loading files into its in-memory database". The band is load plus query, and loading is not timed separately. Fix: "showing its end-to-end from-files workflow (load plus query)".
4. **Right speedup panel x-axis title (V).** `figures.py:194` sets the log type on both axes, but only the left one has a title. Add `title_text="x faster than sqlite"` for `col=2`, or give each panel's x axis its own title, then re-export `speedup_overview` and its PNG.
5. **Minor: README Limits line wrap.** `README.md:167-169` has one 100+ character line ("…constant; the pinned `pandas`"). Reflow it to match the surrounding 80-column prose.

Projected scores after gaps 1-4: L 9.0, S 9.0, Q 9.1, V 9.1. That gives Contents 9.0, Results 9.1, Technologies 9.1 and Visualizations 9.1, for an overall of 9.1.

## Verified

- `reports/results.md` tie column: 8 tasks are labelled "(tie)". The two clear wins, `read_csv` and `partitioned_read`, are both Polars. This matches the 2026-11-30 repeat-range overlap analysis.
- Committed JSON titles: the dot-plot subtitle reads "Polars clearly fastest on 2 of 10 tasks; Polars and DuckDB overlap within repeat noise on 8". The speedup subtitle reads "left panel vs pandas: … — reference sits at x1 by definition." The memory title reads "sqlite peaks highest (to 1,520 MB)…". Both PNGs were viewed and match their JSON.
- Grep over the project README, DESIGN, story, docs page and the showcase `storyShort.ts`/`cardCopy.ts` found no remaining "conversion tax", "quantified" or "conversion constant". The "gate" hits that remain refer to the in-run determinism gate, which is a real gate.
- The headline numbers are unchanged from the 2026-11-30 verification (geomean ×19.157 / ×14.886 / ×0.035, totals, RSS ranges and slopes).

## Gate/tests run

| Command | cwd | Exit | Result |
|---|---|---|---|
| `uv run --offline pytest -q -o addopts="" -p no:cacheprovider` | `projects/11-data-engineering` | 0 | 49 passed |
| `uv run --offline python scripts/lint_story_language.py` | repo root | 0 | 14 stories, 0 errors, 0 warnings |
| Inline `python3` read of `reports/figures/{task_times_dotplot,speedup_overview,memory_lollipop}.json` titles and axes | `projects/11-data-engineering` | 0 | Confirmed V findings |

Not run: `dvc repro`, the benchmark, `build-report`, `seal_read`, and hosted calls. No repo files were edited apart from this report.
