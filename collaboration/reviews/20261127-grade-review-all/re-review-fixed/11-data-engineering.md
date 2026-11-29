# Re-review of the fixed copy: 11 DataFrame engines benchmark (2026-11-28, read-only)

Prior record: 8.8. Previous re-review: 8.7. Re-review overall: **8.8** (8.79, rounded). Sub-scores C 9.0 · L 8.6 · R 9.0 · Q 9.0 · S 8.5 · T 9.0 · V 8.6. Axes: Contents 8.80, Results 8.75, Technologies 9.00, Visualizations 8.60. Arithmetic: 35.15 / 4 = 8.79.

## Fix verification
1. Parity option (a), "cross-engine rows checked after the run, not gated": landed in `story.yaml` (`:16, :21, :111, :390, :423`, roadmap title), README (`:25, :141–145, :198, :208`), and docs (`:19, :34`). Incomplete; see gaps 1–3.
2. Per-engine ranges, DuckDB CSV 15.2×: landed in README `:122–124` and docs `:67–68`. Both recompute.
3. "pandas 2.x" → "pandas 2.3.3": landed only in docs `:32`. Missed in README `:23`, `DESIGN.md:5`, `engineBenchmark.ts:21`. `story.yaml:342` already says 2.3.3.
4. Column-pruning asymmetry: landed (README `:70–72`, docs `:39–41`, `story.yaml:145–149`).
5. Other diff items (warm CSV 1.17 → 1.16 s; groupby memory sqlite 992.6 vs pandas 718.2 MB; version-currency sentence): landed and correct.

## Remaining gaps
1. Hero diagram still shows a pre-timing hard gate. `apps/showcase-web/src/diagrams/engineBenchmark.ts`: `:66` "Canonical-result parity gate", `:69` "a hard failure gate", `:93` edge "gate passed", `:21` "pandas 2.x", and `:78` "29–44× on CSV, group-by and window" (wrong for DuckDB, 15.2–38.4×). Copy-only.
2. The copy describes a post-run check that no committed code performs. The run gates determinism within each engine (`harness.py:111–146`). Cross-engine parity is tested only on a tiny synthetic bundle (`tests/test_engines.py:18–29`); no script compares engines on the real `metrics.json`. The claim is true (all 39 cells match on recomputation), but a check script or test over `reports/metrics.json` would back it. New analysis, no new run.
3. Lines still reading as an in-run cross-engine gate: `story.yaml:293`, `:377`, `:404`, `:57–58`; `docs:46`, `docs:69`; root `README.md:60`; `docs/llms.txt:30`. Copy-only.
4. "pandas 2.x" remains in `README.md:23` and `DESIGN.md:5`. Copy-only.
5. No SOTA anchor (ClickBench, Polars PDS-H); no pandas 3 arm, and the article says so (`story:342–344`). A new run is cheap (about 8 minutes per run).
6. `docs:68` "15.2–43.5x on joins, CSV and window work" vs `README:124` "CSV, group-by, and window": numbers fit both groupings. Copy-only.

## Verified (recomputed from `reports/metrics.json` with the project's `rows_equal`)
- Cross-engine parity: 39/39 cells match pandas, 0 failures.
- Geomean speedup vs pandas: Polars 19.158, DuckDB 14.886, sqlite 0.0346 (~29× slower).
- Ladder totals: pandas 2.986 s, Polars 0.163 s, DuckDB 0.221 s, sqlite 40.549 s.
- Parquet IO 6.0–18.0×; Polars CSV/group-by/window 29.4–43.5×; DuckDB 15.2–38.4×.
- Peak RSS ranges and the write and groupby memory figures match.
- Cold vs warm: pandas CSV 1.23 vs 1.16 s; sqlite 5.82 vs 5.75 s.
- Polars fastest on 9 of 10 tasks; DuckDB on distinct_sort.
- Versions: pandas 2.3.3, Polars 2.0.0, DuckDB 2.0.0, sqlite 3.47.1, pyarrow 26.

## Unverified or contradicted
- "Checked after the run" has no committed code behind it (gap 2).
- `engineBenchmark.ts:69` and `:78` contradict the code and metrics (gap 1).
- 1,658 dropped trips is historical; the `keep_default_na=False` fix exists (`tasks.py:239–242`), but no test pins the 1,658 count.

## SOTA (2026-11-28)
- pandas 3.0.0 released 2026-01-21 (pandas what's new). The `story:343` claim is correct; no pandas 3 arm.
- Polars 2.0 makes streaming default for LazyFrame collect (Polars 2.0 announcement and upgrade guide). `story:344` is correct; the run used 2.0.0.
- No external anchor such as ClickBench or PDS-H; roadmap (`README:219`) names only DataFusion.

## Gates run by reviewer
`pytest -n 4` in project 11: 47 passed, coverage 89.9%. `lint_story_language.py`: exit 0, none for 11.

## Not run
No `dvc repro` or benchmark. Figures checked through diagram source and captions, not rendered. No files edited.
