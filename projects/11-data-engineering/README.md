# 11: DataFrame Engines Benchmark: pandas vs Polars vs DuckDB vs sqlite

A dataframe-engine benchmark built the way the portfolio builds everything:
pinned public data, one task contract every engine must satisfy, a seeded
CI track, and numbers that re-run from the README.

- **Domain:** data engineering (engine benchmarking)
- **Data:** NYC TLC yellow taxi, January 2024 (2,964,624 trips, real parquet,
  sha256-pinned, the same snapshot family the registry pins for 07) + seeded
  synthetic tracks for CI and the scalability study
- **Status:** working showcase
- **Runtime:** real benchmark ≈ **8 min** for 10 tasks × 4 engines (39 timed
  cells; median of 5 warm untraced repeats + a tracemalloc pass +
  fresh-process probes); scalability study ≈ **5 min**; synthetic CI track
  ≈ **26 s**

## Problem

Every data platform eventually weighs migrating from pandas. Public
benchmarks rarely survive scrutiny: different queries per engine, no
correctness check, no pinned data, numbers from an unknown machine. This
project answers with a measured map, ten analytics-shaped tasks run on
**pandas 2.3.3**, **Polars (lazy)**, **DuckDB (SQL)**, and **sqlite3** (Python
stdlib, the engine every install already has) behind one contract: every
task returns canonical rows, with cross-engine rows checked after the run,
not gated before timing. sqlite has one honest gap, stdlib sqlite3 cannot write
parquet, so `write_parquet` is n/a there rather than faked.

## Design summary

See [DESIGN.md](DESIGN.md) for the full requirements/options/decision record.

- `fetch.py`: sha256-pinned download of the January-2024 snapshot + zone
  lookup (re-verified on every real-track run); derives the prepared layout:
  8-column projection (`VendorID`/`payment_type` as strings),
  `trips.parquet`, `trips.csv` (157 MB), and a 31-way hive-partitioned
  parquet directory.
- `synthetic.py`: the seeded CI/scalability track: same schema from one
  numpy generator, byte-stable to the checksum.
- `engines.py`: the four adapters (pandas/pyarrow reads, Polars lazy
  scans, DuckDB SQL over `read_parquet`/`read_csv_auto`/`COPY`, sqlite3 SQL
  over a per-call in-memory database loaded via pandas; loading is included
  in each timed cell but not measured separately).
- `tasks.py`: the registry: 10 tasks × 4 engines, from parquet read, CSV read,
  per-day group-by, zone join, top-N-per-day window, filtered scan
  (predicate pushdown), string-categorical rollup (payment_type × vendor),
  sorted distinct rollup, parquet write (sqlite n/a), 31-file partitioned
  read. Each returns canonical rows (dates ISO, 6 significant digits,
  canonically sorted).
- `scalability.py`: the seeded 1M / 3M / 10M study over the five most
  discriminating tasks; per-cell log-log growth slopes committed in
  `metrics.json`.
- `harness.py` + `cold.py`, the protocol: median of `repeats` warm
  in-process runs **without** tracemalloc (the tracer inflates
  allocation-heavy cells and would distort the timed region); one dedicated
  untimed tracemalloc pass per cell (full-protocol runs); one
  fresh-subprocess probe per task×engine cell for true peak RSS (and the
  cold read for IO tasks); a determinism gate between every pair of runs
  (counts/keys/dates exact, floats within 1e-5, parallel summation
  reorder is noise, structural drift fails loudly).
- `metrics.py` / `figures.py` / `report.py`: `metrics.json`,
  `evaluation_metadata.json` (versions + hardware, 08's convention), five
  figures (dot plot, speedup dot chart, scalability lines, memory lollipop,
  normalized heatmap) in showcase JSON + docs HTML, and the shared
  `EvalReport` HTML + `results.md`.
- `cli.py`: typer: `fetch-data`, `evaluate` (`--synthetic` for CI,
  `--scalability` for the size study), `build-report` (offline rebuild from
  committed artifacts).

The engines do not perform identical physical reads: pandas reads all eight
projected columns, while Polars, DuckDB, and sqlite prune to the columns each
task needs. This asymmetry is part of the measured comparison.

## Results (real run: NYC TLC 2024-01, 2,964,624 rows, seed 42)

Median wall time per task (seconds; × = speedup vs pandas; the bold row is
the ladder total). Full record in `reports/metrics.json` and
`reports/results.md`; the evaluation protocol and hardware context in
`reports/evaluation_metadata.json`.

| task | pandas | Polars | DuckDB | sqlite | Polars × | DuckDB × |
|---|---|---|---|---|---|---|
| read_parquet | 0.044 | 0.002 | 0.003 | 4.869 | 18.0 | 15.4 |
| read_csv | 1.165 | 0.040 | 0.077 | 5.753 | 29.4 | 15.2 |
| groupby | 0.374 | 0.009 | 0.010 | 5.179 | 40.7 | 36.2 |
| join | 0.242 | 0.010 | 0.010 | 3.650 | 25.3 | 23.8 |
| window | 0.341 | 0.008 | 0.009 | 5.882 | 43.5 | 38.4 |
| filter | 0.048 | 0.004 | 0.012 | 1.947 | 11.0 | 4.1 |
| strings_groupby | 0.149 | 0.006 | 0.006 | 4.212 | 25.1 | 25.0 |
| distinct_sort | 0.075 | 0.007 | 0.005 | 3.866 | 11.4 | 14.3 |
| write_parquet | 0.500 | 0.074 | 0.083 | n/a | 6.7 | 6.0 |
| partitioned_read | 0.048 | 0.004 | 0.006 | 5.190 | 13.3 | 7.9 |
| **total / geomean** | **2.99** | **0.16** | **0.22** | **40.55** | **×19.2** | **×14.9** |

Ladder total: **×19.2 / ×14.9 is the geometric mean of the per-task median
speedups vs pandas** across the ten tasks (polars 19.157, duckdb 14.886 in
`metrics.json:summary.by_engine`); the totals row is the plain sum of the
per-task medians (2.99 s pandas vs 0.16 s polars). Per-cell spread across the
five recorded warm repeats (`time_min_s` / `time_max_s` in `metrics.json`)
is drawn as whiskers on `task_times_dotplot`.

sqlite's per-task numbers are the honest cost of doing analytics with the
classical engine on file-shaped data: it cannot read parquet or CSV itself,
so every task first loads the file into its in-memory database (timed, by
design). That conversion is inside every sqlite cell: sqlite totals 40.55 s
for the same results pandas produces in 2.99 s (geomean ×0.035, about 29×
slower than pandas), and it peaks at 1.5 GB of RSS on the CSV cell (the frame
and the database coexist). Loading is not timed separately, so its share is
unknown. Its one unimplementable task, the parquet write, is
reported as n/a, not faked.

Fresh-process peak RSS per task: pandas 549–945 MB (join worst), Polars
200–529 MB, DuckDB 178–633 MB, sqlite 396–1520 MB (read_csv worst). On the
write task all three applicable engines land within 529–633 MB, the frame
has to exist somewhere. Cold reads (fresh interpreter; the OS page cache is
not dropped): pandas's CSV read is 1.23 s cold vs 1.16 s warm; sqlite's
cold tracks its warm almost exactly (5.82 vs 5.75 s). Interpreter startup and
file loading are not isolated in these cells.

Key findings:

- **The map matters more than the mean.** Per-task speedups run from 6–18×
  (parquet IO, where the page cache sets much of the price) to 29.4–43.5× for
  Polars and 15.2–38.4× for DuckDB on CSV, group-by, and window work; one
  number never answers the engine question.
- **Untraced timing changed the record, the tracer was the distortion.**
  With tracemalloc inside the timed region (the first protocol), pandas's
  group-by read 1.52 s; without it, 0.37 s. The wall-time protocol now runs
  repeats untraced and measures the Python-side allocation peak in one
  dedicated untimed pass, so no engine is timed through a profiler.
- **CSV parsing is still pandas's heaviest tax:** 1.16 s of its 2.99 s
  ladder, the single strongest task-level case for Polars (×29).
- **sqlite is the honest classical baseline, not a competitor:** correct on
  every SQL task (window functions included) and linear in the data; its
  from-files cells include loading, which is not timed separately. At 10M rows
  it needs 19.4 s to read the CSV where Polars needs 0.12 s.
- **Scalability curves separate the engines by shape, not just height** (see
  `scalability_lines`, point estimates from 2 repeats × 3 sizes with no CI):
  pandas and sqlite grow linearly (log-log slope 0.98–1.09 on every task);
  Polars (0.44–0.76) and DuckDB (0.31–0.65) grow sub-linearly, at 10M rows the
  group-by costs pandas 1.15 s, Polars 0.031 s, DuckDB 0.020 s, sqlite 26.4 s.
- **The post-run parity check earned its keep.** pandas's default CSV parsing
  reads the zone lookup's literal `"N/A"` borough as missing, and `groupby`
  then silently drops those rows. Cross-engine rows are checked after the run,
  not gated; the comparison caught 1,658 hidden trips. Fixed with
  `keep_default_na=False`; a regression test pins it.
- **Fastest per task:** Polars is clearly fastest on `read_csv` and
  `partitioned_read`; on the other 8 tasks Polars and DuckDB repeat ranges
  overlap within repeat noise.

Figures (`reports/figures/`, JSON + HTML for the showcase API):

- `task_times_dotplot`: median dot with min/max whiskers per task × engine
  (log scale): the map at a glance, including sqlite's load-plus-query cells.
- `speedup_overview`: dot chart vs the pandas baseline, and vs sqlite for
  the SQL tasks.
- `scalability_lines`: log-log time-vs-size lines per engine on the five
  discriminating tasks (1M / 3M / 10M).
- `memory_lollipop`: fresh-process peak RSS per task × engine.
- `normalized_heatmap`: each task scaled to its fastest engine; the
  write_parquet × sqlite cell is an honest n/a gap.

## Limits

sqlite is the honest classical baseline, not a competitor, correct on every
SQL task but ~29× slower than pandas on the from-files workflow. Every timed
cell includes the file→database load, which is not timed separately, so its
share is unknown. Speedups are this machine's map, not a universal constant;
the pinned `pandas` 2.3.3 is one major version behind `pandas` 3.0 (released
2026-01-21); the out-of-core cold-cache track and further engines are deferred
(roadmap below).

Public [Polars PDS-H results](https://www.pola.rs/posts/benchmarks/) also
place streaming Polars and DuckDB far ahead of pandas. That vendor benchmark
uses different decision-support queries, hardware, and data scale, so its
timings are not comparable to this single-machine taxi-task slice.

## Reproduce

```bash
cd projects/11-data-engineering
uv run python -m data_engineering.cli fetch-data                # real track (network, sha-pinned)
uv run python -m data_engineering.cli evaluate                  # real benchmark -> reports/ (~8 min)
uv run python -m data_engineering.cli evaluate --scalability    # + 1M/3M/10M study (~5 min)
uv run python -m data_engineering.cli evaluate --synthetic      # CI fast path (~26 s)
uv run python -m data_engineering.cli build-report              # rebuild figures + reports offline
```

Tests (offline, synthetic track only):

```bash
uv run pytest -q            # or with the CI flags: -n 2 --timeout=900
```

## Common errors

| symptom | cause | fix |
|---|---|---|
| `evaluate` (or `--scalability`/`build-report`) fails on a missing prepared file | the prepared layout (`data/prepared/`, ~157 MB CSV + hive partitions) is derived, not committed | run `uv run python -m data_engineering.cli fetch-data` first (sha256-pinned download + derive, re-verified on every run), or `uv run dvc repro` |

## What this demonstrates for a client

- **Decisions on measured maps, not slogans:** engine choice depends on the
  task mix. Polars and DuckDB tie on `strings_groupby` (25.1× vs 25.0×) yet
  sit 4.1× to 43.5× ahead of pandas across tasks; sqlite's from-files
  load-plus-query workflow is measured end to end.
- **Correctness alongside performance:** cross-engine rows are checked after
  the run, not gated; the parity check caught a genuine data-loss footgun.
- **Honest measurement:** untraced wall-time medians, a separate allocation
  diagnostic, fresh-process memory probes (no cross-task charging),
  hardware and versions recorded next to every number.
- **Reproducibility:** sha256-pinned data, seeded synthetic tracks running
  the full protocol in seconds, determinism gates that fail loudly.

## Current capabilities

- Ten-task contract on pandas / Polars / DuckDB / sqlite3 with cross-engine
  rows checked after the run, not gated (geomean ×19.2 / ×14.9 vs pandas).
- Pinned real track (NYC TLC 2024-01, sha256) + derived CSV and partitioned
  layout; seeded synthetic CI + scalability tracks (1M / 3M / 10M).
- sqlite3 as the stdlib baseline: every SQL task parity-checked, the parquet
  write honestly n/a.
- Fresh-process peak-RSS probes, cold IO reads, untraced timing with a
  dedicated allocation pass; metadata records versions, hardware, and both
  protocols.

Deferred (engagement-dependent): bigger-than-RAM out-of-core track with a
cold page cache; additional engines (e.g. DataFusion); object-storage IO.

## Figures

| figure | file |
|---|---|
| memory lollipop | [reports/figures/memory_lollipop.html](reports/figures/memory_lollipop.html) |
| normalized heatmap | [reports/figures/normalized_heatmap.html](reports/figures/normalized_heatmap.html) |
| scalability lines | [reports/figures/scalability_lines.html](reports/figures/scalability_lines.html) |
| speedup overview | [reports/figures/speedup_overview.html](reports/figures/speedup_overview.html) |
| task times dotplot | [reports/figures/task_times_dotplot.html](reports/figures/task_times_dotplot.html) |

