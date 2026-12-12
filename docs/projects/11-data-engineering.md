# 11 · DataFrame Engines Benchmark (pandas / Polars / DuckDB / sqlite)

**Domain:** data engineering ·
**Data:** NYC TLC yellow taxi 2024-01 (2,964,624 trips, real parquet, sha256-pinned) + seeded synthetic CI/scalability tracks ·
**Status:** working showcase —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/11-data-engineering) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/11-data-engineering/DESIGN.md) ·
[Dataset card](https://amm-ds.github.io/portfolio/data-registry/nyc-tlc/)

> pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's "N/A" borough as
> missing. Row-for-row parity across four engines caught it. On 2.96M NYC trips, Polars is ×19.2 and
> DuckDB ×14.9 faster than pandas, but Polars clearly leads on only 2 of 10 tasks.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/11-data-engineering)

pandas silently lost 1,658 taxi trips. The city's zone table gives trips that
start outside New York the borough "N/A", pandas's CSV reader took that text
for a missing value, and the group-by dropped every row that carried it. There
was no error. I caught it only because three other engines answered the same
question and pandas came back one borough short.

So this benchmark checks answers before it reports speed. I ran ten everyday
data tasks over one pinned month of New York yellow-taxi trips, 2,964,624 of
them from January 2024, on pandas 2.3.3, Polars (lazy), DuckDB (SQL) and the
sqlite that ships with Python. The tasks are a parquet read, a CSV read, a
per-day group-by, a zone join, a top-N-per-day window, a filtered scan, a
string group-by, a distinct sort, a parquet write and a 31-file partitioned
read. Every engine returns canonical rows, and after the timed runs I compare
them across engines row for row. Python's sqlite cannot read parquet or CSV
itself, so each sqlite task loads the file into an in-memory database inside
the timed cell. Loading is included but not timed separately, so the sqlite
numbers measure the whole load-plus-query workflow.

The engines also do not perform identical physical reads: pandas reads all
eight projected columns, while Polars, DuckDB, and sqlite prune to the columns
each task needs. This asymmetry is part of the measured comparison.

The chart below shows each engine's speedup on every task, against pandas and,
for the SQL tasks, against sqlite.

![Speedup over pandas and sqlite across all ten tasks: Polars x19.2 and DuckDB x14.9 on the geomean; sqlite answers every SQL task, and its timed cells include file loading.](../assets/projects/11-data-engineering/speedup_overview.png){ width="100%" }

## Key results (real run, seed 42, median of 5 untraced warm repeats)

Polars and DuckDB return the same answers as pandas, beat it on every task,
and sit close enough to each other that the choice between them is mostly a
matter of style. By geometric mean over the ten tasks, Polars runs ×19.2 and
DuckDB ×14.9 faster than pandas, and sqlite is correct on every SQL task but
about 29× slower (geomean ×0.035) with file loading included. Three behaviours
sit behind those means.

- **pandas pays most for reading text.** Its CSV read takes 1.16 s of its
  2.99 s ladder, while every Polars and DuckDB cell sits between 2 and 83 ms.
  Polars reads the same CSV ×29 faster, the strongest single case for
  switching. On parquet the gap shrinks to 6.0–18.0×, because at this size the
  page cache, not the engine, sets much of the price.
- **The two fast engines are nearly tied.** Polars has the lowest median on 9
  of 10 tasks, but it is clearly fastest, with its slowest of five repeats
  beating DuckDB's fastest, only on the CSV read and the 31-file partitioned
  read. On the other 8 tasks the repeat ranges overlap within repeat noise.
  DuckDB has the lowest median on the sorted distinct rollup.
- **Memory depends on the task.** On the group-by, sqlite peaks at 992.6 MB
  against 718.2 MB for pandas, because the frame and the database share one
  process. Polars and DuckDB use roughly two to four times less memory than
  pandas on the compute tasks.

Median wall time per task, seconds; × = speedup vs pandas (bold: ladder
total). Every measured cell passed the post-run canonical-result parity check
(counts and keys exact, float sums within a 1e-5 band — parallel summation
reorder is noise, not drift). write_parquet is honestly **n/a** for sqlite.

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

Fresh-process peak RSS: pandas 549–945 MB (945 MB on the join), Polars
200–529 MB, DuckDB 178–633 MB, sqlite 396–1,520 MB (frame and database
coexist). The map, not the mean, is the takeaway: parquet IO sits at
6.0–18.0x, Polars runs 29.4–43.5x and DuckDB 15.2–38.4x ahead on CSV, group-by
and window work, and sqlite's load-plus-query cells take seconds per task.

The checks earned their keep before the first figure shipped. The post-run
parity check caught pandas dropping every trip whose borough is the literal
string "N/A": the default CSV parser reads it as missing, and the group-by
skips missing keys, so the join's borough totals lost 1,658 trips and
$136,505 in fares without an error. The fix is `keep_default_na=False` in the
pandas join, with the same rule in sqlite's pandas-based zone loader, and a
regression test pins it. The determinism gate caught parallel-float rounding cliffs: Polars
and DuckDB reorder summation between runs, so the gate compares counts, keys
and dates exactly and float sums within the 1e-5 band.

The 31 January days are not the whole file. The per-day group-by returns 35
dates, including 31 December 2002, 1 January 2009, 31 December 2023 and
1 February 2024 (18 trips in all). I kept them, so every engine must place the
same stray trips on the same days.

Seeded 1M/3M/10M scalability tracks separate the engines further: pandas
and sqlite grow linearly (log-log slopes 0.98–1.09) while Polars (0.44–0.76)
and DuckDB (0.31–0.65) grow sub-linearly — the per-row advantage widens
with scale. At 10M group-by: pandas 1.15 s, Polars 0.031 s, DuckDB 0.020 s,
sqlite 26.4 s.

The full protocol (median-of-5 untraced warm repeats, one dedicated traced
allocation pass per cell, cold fresh-process IO reads, true peak RSS in a
fresh process), versions and hardware live in
`reports/evaluation_metadata.json`; per-task tables and figures in
`reports/`. A seeded synthetic track runs the whole protocol in about
26 seconds — that is the CI path.

The chart below shows each task's peak memory per engine, measured in a fresh
process.

![Peak RSS per task from fresh-process probes: pandas reaches 945 MB on the join, sqlite peaks at 1.5 GB on CSV, while Polars and DuckDB stay lower on the heavy tasks.](../assets/projects/11-data-engineering/memory_lollipop.png){ width="100%" }

## Development history

These numbers come from an earlier protocol and must not be combined with the
results above. My first protocol ran Python's allocation tracer (tracemalloc)
inside the timed region, and pandas's group-by read 1.52 s under it against
0.37 s untraced. The current protocol times untraced repeats and measures
allocations in one separate, untimed pass per cell.

## Limits

- One month of one city's taxis shapes this map; deeper joins, wider rows,
  other hardware, and different task mixes can move the numbers.
- Wall-clock medians come from one shared laptop. Read their ordering and
  magnitude, not the third decimal. The pinned `pandas` 2.3.3 is one major
  version behind `pandas` 3.0 (released 2026-01-21).
- "Clearly fastest" rests on five repeats: Polars wins outright on 2 of 10
  tasks, the min–max ranges overlap on the other 8, and five repeats give no
  formal interval, so overlap is not proof of a tie either.
- pandas reads all eight projected columns, while Polars, DuckDB and sqlite
  prune to the columns each task needs; the asymmetry is part of the measured
  comparison.
- Cold reads start a fresh interpreter but do not drop the OS page cache.
- sqlite measures the from-files workflow: load, then query. Loading is
  included but not timed separately, so its share is unknown; a long-lived
  database is a different benchmark.
- The scalability tracks are seeded synthetic data (point estimates from
  2 repeats × 3 sizes with no interval) and measure growth shape, not
  real-trip behavior at 10M rows.
- Public [Polars PDS-H results](https://www.pola.rs/posts/benchmarks/) also
  place streaming Polars and DuckDB far ahead of pandas. That vendor benchmark
  uses different decision-support queries, hardware, and data scale, so its
  timings are not comparable to this task slice.

## Reproduce

```bash
cd projects/11-data-engineering
uv run python -m data_engineering.cli fetch-data                # real track (network, sha-pinned)
uv run python -m data_engineering.cli evaluate                  # real benchmark (~8 min)
uv run python -m data_engineering.cli evaluate --scalability    # + scalability study (~5 min)
uv run python -m data_engineering.cli evaluate --synthetic      # CI fast path (~26 s)
uv run python -m data_engineering.cli build-report              # offline from committed metrics
uv run pytest -q                                                # offline tests
```
