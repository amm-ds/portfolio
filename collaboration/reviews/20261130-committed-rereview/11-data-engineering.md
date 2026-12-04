# Committed-tree re-review: 11 DataFrame engines benchmark

Date: 2026-11-30 · Tree: HEAD `2c23aa20` (committed files read via `git show HEAD:`; the working-tree edits to `README.md`, `DESIGN.md` and `story.yaml` were ignored; `reports/` matches HEAD) · Read-only.
Previous re-review (2026-11-29): 8.6.

| Axis | Sub-scores | Score | Reason |
|---|---|---|---|
| Contents | C 9.0 · L 8.8 | **8.90** | The story is now complete across README, docs and story, with Limits and Reproduce on the docs page. Two lines still overclaim the sqlite conversion share, and the fastest-engine tally is stated without noise caveats. |
| Results | R 9.2 · S 8.6 | **8.90** | Every headline number recomputes from `metrics.json`, and 39/39 parity is now a committed test. Polars-vs-DuckDB "fastest" calls are inside repeat noise on 8 of 10 tasks, the scalability medians use 2 repeats, and no interval is reported. |
| Technologies | Q 9.1 · T 9.1 | **9.10** | 49 tests pass at 90% coverage, with regression tests for the figure-axis bug and for parity. Tooling covers sha-pinned data, DVC, fresh-process RSS probes, untraced timing and a seeded CI track. |
| Visualizations | V 8.8 | **8.80** | `speedup_overview` is fixed and re-exported, and its pandas legend entry is now shown. The docs `memory_lollipop.png` is stale: dated Nov 4, it has a different title from the committed JSON. The speedup subtitle reads as pandas-only, though it sits above both panels. |

**Overall: 8.9** = (8.90 + 8.90 + 9.10 + 8.80) / 4 = 35.70 / 4 = 8.925, rounded down to 8.9. This is up 0.3 from 8.6, because gaps 1–6 of the 2026-11-29 review are mostly closed.

## Gaps to 9.0 (ranked)

1. **The "fastest per task" tally rests on overlapping repeats (S, L).** `projects/11-data-engineering/README.md:147-148` says "Polars takes 9 of 10; DuckDB takes the sorted distinct rollup". `figures.py:111` adds the same tally to the dot-plot subtitle, and `report.py:45` adds a "fastest" column. In committed `metrics.json`, the Polars and DuckDB min/max ranges over the 5 repeats overlap on 8 of 10 tasks: distinct_sort, filter, groupby, join, read_parquet, strings_groupby, window and write_parquet. strings_groupby, for example, is 0.005915 vs 0.005949 s. Only read_csv and partitioned_read separate cleanly. Fix (copy plus offline rebuild, no new run): report "Polars is clearly fastest on read_csv and partitioned_read; on the other 8 tasks Polars and DuckDB are within repeat noise". Mark ties in the `report.py` fastest column, or use a "tie" label when the ranges overlap. Then rebuild with `build-report`.
2. **sqlite conversion is still described as quantified (L).** `README.md:204` says "the classical engine's conversion tax is quantified, not assumed". `README.md:135` says "a large conversion constant". `story.yaml:310-311` says "a per-task conversion cost of seconds". All three contradict `README.md:108-109` and `story.yaml:200-201`, which say loading is not timed separately and its share is unknown. Copy-only fix: "the from-files cost of the classical engine is measured end to end (load plus query)".
3. **The docs `memory_lollipop.png` is stale (V).** `docs/assets/projects/11-data-engineering/memory_lollipop.png` was last committed in 373e3a3a (2026-11-04), with the title "Peak RSS by task — fresh-process probe (lollipop)". The committed `reports/figures/memory_lollipop.json` title is "sqlite peaks highest (to 1,520 MB) because it holds frame and database together". Re-export the PNG from the committed JSON. The `speedup_overview.png` re-export in 591a1e4f shows the same pattern.
4. **The speedup subtitle reads as pandas-only (V).** `figures.py:191` puts "pandas geomean x1.0; …; sqlite geomean x0.035 — the reference engine sits at x1 by definition" above both panels. The right panel is vs sqlite, where Polars reaches 145–1985×. Also, only the left panel has an x-axis title (`figures.py:180`). Fix: scope the subtitle to "left panel", or add a vs-sqlite geomean, then title both x axes.
5. **Statistical care for scalability (S).** `params.yaml:15` sets `scalability_repeats: 2`, so each "median" is the mean of 2 values. The slopes come from 3 points with no interval. The pandas read_csv run at 3M ranges 2.03–2.42 s (19% spread). Copy-only: state that the slopes are point estimates from 2 repeats × 3 sizes in `README.md:137-141` and in the docs Limits. Adding repeats would be a new run, which is the owner's call and not counted here.
6. **The pandas 3 version gap is disclosed only in the story (L).** The README Limits (`README.md:162-174`) and docs Limits (`docs/projects/11-data-engineering.md:90-105`) do not say that the pinned pandas 2.3.3 is one major version behind pandas 3.0. `story.yaml:346-348` does say so. Copy-only: mirror that sentence.
7. **Minor: residual "parity gate" wording.** Root `README.md:60` ("Stack: … parity gate") still calls the post-run check a gate. Change it to "post-run parity check".

Projected scores after gaps 1–4 and 6–7: L 9.0, S 8.8, V 9.1. That gives Contents 9.0, Results 9.0, Technologies 9.1 and Visualizations 9.1, for an overall of 9.0.

## Verified claims (recomputed from committed `reports/metrics.json`)

- Per-task medians and speedups match the headline table in README:83-93, docs:52-62 and the story table exactly. For example, read_csv takes pandas 1.1648 s and Polars 0.0396 s (×29.4); window is ×43.48 for Polars and ×38.40 for DuckDB; filter is ×4.07 for DuckDB.
- Totals: pandas 2.9855 s, Polars 0.1634 s, DuckDB 0.2210 s, sqlite 40.5494 s.
- Geomean vs pandas: Polars 19.157, DuckDB 14.886, sqlite 0.035 (≈29× slower). These match `summary.by_engine`.
- Peak RSS ranges: pandas 548.7–944.7 MB (join), Polars 200.0–529.2, DuckDB 178.4–632.9, sqlite 396.0–1520.2 (read_csv).
- Cold reads: pandas CSV 1.229 s vs 1.165 s warm; sqlite CSV 5.820 s vs 5.753 s.
- Scalability slopes: pandas 0.983–1.001, sqlite 1.003–1.092, Polars 0.440–0.758, DuckDB 0.314–0.645. At 10M rows, group-by takes pandas 1.146 s, Polars 0.031 s, DuckDB 0.020 s and sqlite 26.35 s; sqlite CSV takes 19.41 s vs 0.116 s for Polars. All match the copy.
- Cross-engine parity is 39/39 cells, now asserted by the committed test `tests/test_committed_parity.py`. The 1,658 N/A-borough trips appear in the committed join results (`metrics.json:2245` etc., `evaluation_metadata.json:53-56`).
- The `speedup_overview` axis bug is fixed. `figures.py:150` (block-relative) uses `tasks.index(t)`. The committed JSON puts the sqlite panel's partitioned_read points at 8.73, 8.91 and 9.09, the index-9 offsets, and puts nothing on write_parquet. `tests/test_figures.py:11-24` pins this behaviour, and the docs PNG was re-exported on 2026-11-29.
- Gate wording is cleared from the project README, docs page, story, `docs/llms.txt` and the hero diagram. `engineBenchmark.ts:6,69` now reads "parity after timing". A PDS-H anchor was added (README:171-174, docs:102-105, story:327-330).
- Figure titles in committed JSON agree with the data: the scalability title slopes 0.73 / 0.63 match groupby Polars 0.729 and DuckDB 0.628, and the heatmap shows "sqlite slowest in 9".

## Gate/tests run

| Command | cwd | Exit | Result |
|---|---|---|---|
| `uv run --offline pytest -q -n 4` | `projects/11-data-engineering` | 0 | 49 passed, 5 warnings, coverage 90.01% |
| `uv run --offline python scripts/lint_story_language.py` | repo root | 0 | 14 stories, 0 errors, 0 warnings |
| `uv run --offline python <scratchpad>/p11_check.py` (read-only recomputation from `reports/metrics.json`) | `projects/11-data-engineering` | 0 | All headline numbers match |
| Inline `python3` reads of `reports/figures/*.json` and Polars/DuckDB repeat-range overlap | `projects/11-data-engineering` | 0 | Found gap 1 and gap 3 |

Not run: `dvc repro`, the benchmark, `build-report`, `seal_read`, and hosted calls. No repo files were edited apart from this report.
