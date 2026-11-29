# Post-wave re-review: 11 DataFrame engines benchmark (2026-11-29, read-only)

Project: 11-data-engineering, DataFrame Engines Benchmark (pandas / Polars / DuckDB / sqlite)
Prior grade (record): 8.8. Fixed-copy re-review (2026-11-28): 8.8.
Sub-scores: C 8.8 · L 8.6 · R 9.0 · Q 8.8 · S 8.5 · T 9.0 · V 8.2
Axes: Contents 8.70 · Results 8.75 · Technologies 8.90 · Visualizations 8.20
Overall: **8.6**. (8.70 + 8.75 + 8.90 + 8.20) / 4 = 34.55 / 4 = 8.6375, rounded to 8.6.
Verdict vs prior: down 0.2. The wave fixed the hero diagram's gate wording and the "pandas 2.x" text. But `speedup_overview` has a plotting bug: its sqlite panel puts the partitioned_read values on the write_parquet row, which is n/a for sqlite. Several "gate" and "conversion dominates" lines also remain.

## Why each sub-score is below 9.0

- **C 8.8:** The story covers background through to reproduction. The docs page (`docs/projects/11-data-engineering.md`) ends at line 88 with no Limits or Reproduce section. The copy disagrees with itself on whether sqlite's conversion dominates its time: `story.yaml:200-201` says that is not established, while `README.md:104-105`, `README.md:116-117`, `docs:23` and `docs/projects/index.md:23` say it is.
- **L 8.6:** Some lines still read as an in-run cross-engine gate. They contradict the "checked after the run, not gated" wording used everywhere else. README:195 also says "the same four engines tie on one task", which is false: sqlite is 75× or more slower than both columnar engines on every task. The hero diagram says pandas CSV takes 1.17 s, but the median is 1.1648 s (1.16 s everywhere else).
- **R 9.0:** All headline numbers recompute (see below). The cross-engine parity claim is true: 39 of 39 cells match. No committed script or test checks it on the real `metrics.json`, so the evidence depends on the reviewer recomputing it.
- **Q 8.8:** 47 tests pass with 89.9% coverage. The figure code has an untested indexing bug (`figures.py:146-150`). No code performs the post-run cross-engine check that the copy describes.
- **S 8.5:** The benchmark has no outside anchor, such as Polars PDS-H or ClickBench. It has no pandas 3 arm (`story.yaml:342-344` discloses this). Polars and DuckDB are current (2.0.0 for both).
- **T 9.0:** Good practice throughout: sha-pinned data, DVC stages, fresh-process RSS probes, untraced timing, versions and hardware metadata, and a seeded CI track. Not higher because the parity check is not a committed artifact.
- **V 8.2:** In `speedup_overview`, the sqlite panel's rows are offset by one from the shared task axis. pandas, the yellow dots in that panel, is missing from the legend. The docs PNG (Nov 4) is older than the figure JSON (Nov 26) and has a different title. The other four figures support their captions.

## Remaining gaps to reach 9.0 (ranked)

1. **speedup_overview misplaces rows.** `projects/11-data-engineering/src/data_engineering/figures.py:146-150`: `pos` enumerates `panel_tasks`, which is the 9-task sqlite list, while the y axis is shared with the 10-task list. Points from `partitioned_read` vs sqlite (pandas 107.8×, Polars 1433×, DuckDB 850×) therefore sit on the `write_parquet` row, and the `partitioned_read` row is empty. Fix: use `pos = tasks.index(t)` (the full-list index) for both panels. Add `showlegend` for pandas in column 2, or rename the legend entry. Add a test that asserts no sqlite-panel y position falls on the write_parquet index. Then rebuild the figures with `build-report`, which is offline from committed metrics, and re-export `docs/assets/projects/11-data-engineering/speedup_overview.png`. No benchmark run is needed.
2. **The cross-engine parity check has no committed code.** Add a test, for example `tests/test_committed_parity.py`, that loads `reports/metrics.json` and asserts `rows_equal(pandas.result, engine.result)` for every non-n/a cell (39 cells). Or add the same check in `metrics.py` and write `summary.parity = {cells: 39, failures: 0}`. This is new analysis with no new run. The reviewer's recomputation gives 39/39, 0 failures.
3. **"Gate" wording remains for cross-engine parity.** Copy-only fix: replace with "post-run parity check", or "cross-engine check after the run".
   - `story.yaml:293`: "Every cell passed the canonical-result gate."
   - `story.yaml:377`: "passed the canonical gate"
   - `story.yaml:404`: "passed the canonical result gate"
   - `story.yaml:57-58`: "Correctness comes before speed at every step." Change to "Determinism is gated during the run; cross-engine parity is checked after it."
   - `docs/projects/11-data-engineering.md:46`: "passed the canonical-result gate"
   - `docs/projects/11-data-engineering.md:69`: "The gates earned their keep before the first figure shipped"
   - root `README.md:60`: "parity gate"
   - `docs/llms.txt:30`: "behind a parity gate"
   - `DESIGN.md:118`, `:122`: "parity gate"
4. **The copy contradicts itself on conversion dominance.** Align all surfaces with `story.yaml:200-201`, which says loading is included but not timed separately, so its share is unknown. Copy-only:
   - `README.md:104-105`: "That conversion dominates". Change to "That conversion is inside every sqlite cell".
   - `README.md:116-117`: "because the conversion, not the interpreter startup, is its cost". Drop the causal clause.
   - `README.md:164`: "because the file→database conversion is timed". Change to "because the file→database load is inside the timed cell".
   - `docs/projects/11-data-engineering.md:23` (alt text): "its file-loading conversion dominates". Change to "its timed cells include file loading".
   - `docs/projects/index.md:23`: "~29x slower through file conversion". Change to "~29x slower on the from-files workflow".
5. **Wrong facts in the hero diagram and README.** Copy-only:
   - `apps/showcase-web/src/diagrams/engineBenchmark.ts:24`: "1.17 s" → "1.16 s".
   - `engineBenchmark.ts:92-93`: the edges run tasks → parity → "Compared + timed", which still shows the check before timing. Reorder to tasks → compared + timed → post-run parity check, or relabel the output node "Compared (timing already recorded)".
   - `README.md:195`: "the same four engines tie on one task and sit 44× apart on another" → "Polars and DuckDB tie on strings_groupby (25.1× vs 25.0×) yet sit 4.1× to 43.5× ahead of pandas across tasks".
6. **No SOTA anchor.** Add one cited sentence in `story.yaml` Limits (near `:324`) and in `README.md:161-167`. It should say that public PDS-H results (pola.rs, May 2025, SF-100) also rank streaming Polars and DuckDB far ahead of pandas, and that this benchmark is a single-machine, ~3M-row slice and not comparable to those numbers. This is copy-only. A pandas 3.0 arm would be a new run of about 8 minutes, and the owner decides whether to fund it. Also add Limits and Reproduce sections to the docs page, mirroring `README.md:161-184` (copy-only, for C).

Projected scores after gaps 1–6 (with no pandas 3 run): C 9.0, L 9.0, R 9.1, Q 9.0, S 8.8, T 9.1, V 9.0. That gives Contents 9.0, Results 8.95, Technologies 9.05 and Visualizations 9.0, for 36.0 / 4 = 9.0. Gap 1 by itself raises V from 8.2 to about 9.0, which is the largest single lever.

## Verified claims (recomputed from `reports/metrics.json`, working tree unchanged)

- Geomean speedup vs pandas: Polars 19.157, DuckDB 14.886, sqlite 0.035. Matches.
- Totals: pandas 2.9855 s, Polars 0.1634 s, DuckDB 0.2210 s, sqlite 40.5494 s. Matches.
- Per-engine ranges: Polars 6.73–43.48×, DuckDB 4.07–38.40×, parquet IO 6.0–18.0×. Matches.
- vs sqlite: 75.1–1984.9×. sqlite is 4.9–110.4× slower than pandas. Matches the caption ("75-1985x", "5-110x").
- Peak RSS: pandas 548.7–944.7 MB, Polars 200.0–529.2, DuckDB 178.4–632.9, sqlite 396.0–1520.2; groupby sqlite 992.6 vs pandas 718.2. Matches.
- Compute-task memory ratio of pandas to Polars or DuckDB: 2.19–4.29×. Matches "about 2–4×".
- Cold reads: pandas CSV 1.229 vs 1.165 s warm; sqlite 5.820 vs 5.754 s. Matches.
- Scalability slopes recomputed by OLS on the log-log medians match the committed `loglog_slope` values. At 10M rows: groupby takes pandas 1.146 s, Polars 0.031 s, DuckDB 0.020 s, sqlite 26.35 s; sqlite CSV takes 19.41 s vs Polars 0.116 s. Matches.
- Cross-engine parity with the project's `rows_equal`: 39 of 39 cells, 0 failures. Polars is fastest on 9 of 10 tasks and DuckDB on distinct_sort. Matches.
- The N/A-borough fix is pinned by a regression test (`tests/test_engines.py:75-126`). This is a correction to the prior re-review's note.

## Unverified or contradicted

- `figures.py:146-150` and the `speedup_overview` JSON and PNG: the sqlite panel shows values on the write_parquet row (gap 1).
- `README.md:104-105`, `:116-117`, `docs:23` and `docs/projects/index.md:23` contradict `story.yaml:200-201` (gap 4).
- `engineBenchmark.ts:24` says 1.17 s; the metric is 1.1648 s.
- `README.md:195` ("four engines tie") is false.
- The 1,658 dropped-trip count is historical. No test pins the count itself, only the behaviour.

## SOTA check (searched 2026-11-29)

- pandas 3.0.0 was released 2026-01-21 (https://pandas.pydata.org/docs/whatsnew/v3.0.0.html). The benchmark pins 2.3.3, and `story.yaml:342-343` discloses this. The gap is a missing pandas 3 arm.
- Polars 2.0 was released October 2026 with streaming as the default (https://pola.rs/posts/announcing-polars-2/; https://docs.pola.rs/releases/upgrade/2/). The run used 2.0.0, so it is current.
- DuckDB 2.0.0 LTS was announced 2026-10-21 (https://duckdb.org/2026/10/21/announcing-duckdb-200). The run used 2.0.0, so it is current.
- Polars PDS-H (https://www.pola.rs/posts/benchmarks/, May 2025, SF-100) reports streaming Polars at 3.89 s, DuckDB at 5.87 s and pandas 2.2.3 at 365.71 s. This is a vendor benchmark at a much larger scale. The project cites no such anchor, which is the gap.

## Tests and gates run

- `uv run --offline pytest -q -n 4` in `projects/11-data-engineering`: 47 passed, 5 warnings, coverage 89.91%, exit 0.
- `uv run --offline python scripts/lint_story_language.py`: 14 stories, 0 errors, 5 warnings, none for 11. Exit 0.
- A recomputation script in the session scratchpad imports the project's `rows_equal`. It is read-only.

## Stop conditions

None hit. Not run: `dvc repro`, the benchmark, `build-report`, and hosted calls. The figures were checked through the PNGs and figure JSON; the showcase was not rendered in a browser. No project files were edited.
