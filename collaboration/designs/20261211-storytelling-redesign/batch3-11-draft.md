# Batch 3 · Project 11 (`11-data-engineering`): Draft v1

Date: 2026-12-12
Designer: Claude Code (editorial owner)
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`; `02-rollout-plan.md` §4 (Batch 3 → 11) and §6 (F-11a, F-11b); exemplars `projects/01-rag-agent/story.yaml` and `projects/07-open-data-mobility/story.yaml`; base commit `867b6869`

## How to read and mark up this draft

- **§A** lists the fact flags and judgment calls. A3, A5 and A6 need a yes or no.
- **§B** is the complete replacement for `projects/11-data-engineering/story.yaml`. `roadmap` and `key_concepts` are byte-identical to the current file (diffed). `figure_captions` are lightly edited, keeping every number.
- **§C** is the complete replacement for `docs/projects/11-data-engineering.md`.
- **§D** gives the new `short_version` and its containment edits.
- **§E** is the rubric self-check, the scratch gate results and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser (backticked words counted). "Prose only" leaves out table rows. "Code spans" counts inline code spans outside fenced blocks.

| Section | Lint words (old) | Lint words (new) | Prose only | Code spans (old → new) | Opening move | Real example(s) |
|---|---:|---:|---:|---:|---|---|
| `background` | 176 | 219 / 220 cap | 219 | 21 → 0 | Failure: "pandas silently lost 1,658 taxi trips." | The "N/A" borough |
| `objectives` | 353 | 483 | 400 | 4 → 0 | The naive approach (time each engine's own query, rank the finishers) | The rule-vs-result table |
| `data` | 227 | 293 | 293 | 6 → 0 | What the data is, with the zone table's catch-all rows | N/A join row: 1,658 trips, $136,505; Manhattan 2,646,948 |
| `eda` | 230 | 215 | 193 | 8 → 0 | A surprise: "A January file is not only January." | The four out-of-month dates (2002 to 2024, 18 trips); the 168,468-trip filter |
| `training` | 552 | 426 | 426 | 46 → 0 | A constraint that forced a design choice (sqlite reads neither format) | sqlite's per-day count (5.2 s vs 0.37 s); the code excerpt |
| `evaluation` | 442 | 669 | 610 | 29 → 1 | A question: "How could these timings lie?" | The N/A fix; tracer 1.52 s vs 0.37 s; 569 MB traced allocations; cold CSV 1.23 vs 1.16 s; 10M-row growth |
| `results` | 302 | 518 | 469 | 50 → 0 | A direct answer | CSV read 1.16 s vs the 2–83 ms band; the filter's overlapping repeats; `groupby` memory 992.6 vs 718.2 MB |
| `conclusions` | 1,070 | 1,674 (557 visible) | 1,402 | 72 → 87 (collapsed ledger) | A lesson led by its story (the bug would have shipped) | Five transferable lessons |
| **Main thread (7 sections)** | **2,282** | **2,823** | **2,610** | **164 → 1** | | |

At about 250 words per minute the 2,610 prose words take roughly 10.5 minutes, under the 12–15 minute promise and well under 01's 3,845. Bold openers: 0 of 8 (was 2). `(#sec-…)` links: 0 (was 7). "we"/"our"/"us": 0 in both files (was 4 in the story). Figure IDs in prose: 0 (was 5). Diagram tours: 0 (was 4 sections). Dictionary sentences: 0 (the parquet/CSV, join, floating-point, wall time, warm, cold read, CI, SHA-256, EDA, in-memory, ulp and log-log definitions are gone or folded into one clause). Cards: `background`, `results`, `conclusions`, each with 0 digits (old cards in all 8 sections, 5 over the 2-number advisory). The only code span in the main thread is `keep_default_na=False`, the fix itself.

## A. Fact flags & notes

**A1. F-11a closed: the background diagram matches the story.** After B0.3 (`22a008cd`), `11-engine-benchmark` says Polars has the "Lowest median on 9 of 10 tasks (clearly ahead of DuckDB on 2, overlapping within noise on 8)". I re-checked every node fact against `reports/metrics.json`: 2,964,624 trips; 157 MB CSV; 31 partitions; pandas ladder 2.99 s and CSV 1.1648 s; Polars 0.16 s / ×19.2 / slopes 0.44–0.76; DuckDB 0.22 s / ×14.9 / lowest median on `distinct_sort` / slopes 0.31–0.65; sqlite 40.55 s; 39 timed cells; parity "after the run, not a pre-timing gate"; 1,658 trips; parquet IO 6.0–18.0×; Polars 29.4–43.5× and DuckDB 15.2–38.4× on CSV, group-by and window. All correct. The fence stays in `background` (required by `diagramSpecs.test.ts`), with one "what it proves" sentence.

**A2. F-11b, with a correction to the premise.** The plan says 11's metrics are DVC outs, so the ledger reads the README. That is still how `check_headline_numbers.py` works for 11 (`surfaces: ["README.md"]`). But `reports/metrics.json`, `reports/results.md` and `reports/evaluation_metadata.json` **are git-tracked** today (`git ls-files`; `reports/.gitignore` says "this project commits them (house convention, see 05/08/13)"; last commit `003c0612`). So the `repo-conventions.md` exception sentence ("projects 11 and 12 keep their metrics as DVC outs for now") is stale for 11, at least. I checked every number against both the project README and `metrics.json`; they agree. Not blocking. Suggest a one-line conventions fix in a later chore.

**A3. New flag F-11c: the data-section diagram has a wrong column count (needs a yes to drop).** `auto-11-data-engineering-2` labels its first node "raw parquet (20 cols) · sha256-pinned". The pinned file `yellow_tripdata_2024-01.parquet` has **19** columns (`pyarrow.parquet.read_schema` on the local DVC copy: `VendorID` … `Airport_fee`; the 20th, `cbd_congestion_fee`, arrived in 2025 files). The same "20" appears in `src/data_engineering/fetch.py:7` and `DESIGN.md:33`. Following the 01 precedent for stale auto fences, the draft **drops** this fence from `data`. Alternative: regenerate it with "19 cols" (code task, outside this draft) and restore it. The prose avoids the column count entirely, saying "eight of the file's columns". The `fetch.py` and DESIGN.md wording is an implementation follow-up and does not block this batch.

**A4. New flag F-11d: the conclusions fence groups a read under "writes".** `auto-11-data-engineering-5` chains "writes · write parquet" → "partitioned read". `partitioned_read` is a read task (category `io`, "Multi-file out-of-core style read"). The fence adds nothing the headline table does not show, so it is dropped. Kept fences: `11-engine-benchmark` (`background`), `auto-11-data-engineering-1` (`objectives`), `-3` (`eda`), and `-4`, moved from `evaluation` to Exact numbers (the evaluation prose now tells the same gate as stories, so the diagram is reference material). Every kept label checks out against `metrics.json` and `DESIGN.md`. None is used twice.

**A5. "Clearly fastest" is defined in prose (needs a yes).** The committed claim is "Polars clearly fastest on 2 (`read_csv`, `partitioned_read`); overlap within noise on 8", with no rule stated. I derived the rule from the committed `time_min_s`/`time_max_s`: Polars's slowest repeat beats DuckDB's fastest on exactly those two tasks (`read_csv` 0.0424 < 0.0716; `partitioned_read` 0.0047 < 0.0052), and the ranges overlap on the other eight. The rule reproduces the committed 2/8 split exactly, so `results` and Limits state it in words. If the harness used a different rule, I will reword.

**A6. Values added from committed artifacts (needs a yes).** None is a new experiment:
- **Join result** (`metrics.json` `tasks.join.engines.*.result`): borough N/A, 1,658 trips, total fare 136505.0 → "$136,505"; Manhattan 2,646,948; all eight boroughs sum to 2,964,624. "pandas returned seven boroughs where … eight" is **derived**: the committed (fixed) result has 8 boroughs and the bug removed one. No pre-fix output is committed. "Polars and DuckDB, which kept 'N/A' as text" is derived from their committed results containing the N/A row.
- **Out-of-month dates** (`tasks.groupby…result`): 2002-12-31 (2 trips), 2009-01-01 (3), 2023-12-31 (10), 2024-02-01 (3); 18 in all. All four engines return them.
- **Filter result**: 168,468 rows, fare sum 12055500.0 (Exact numbers only).
- **Tracemalloc peaks** on `read_csv`: pandas 569.257 MB, Polars 0.003 MB, used to explain why a traced stopwatch tilts against pandas.
- **Repeat ranges** for the A5 rule and the filter example. On the filter, DuckDB's five repeats are 0.0057, 0.0046, 0.0117, 0.0118, 0.0118 and Polars spans 0.0040–0.0062. The prose says "two of DuckDB's five repeats land inside Polars's range" and "DuckDB's median there is nearly three times Polars's" (0.0117 / 0.0043 = 2.7).
- **Group-by RSS** for Polars 315.8 MB and DuckDB 255.2 MB (Exact numbers), beside the protected-anchor pair 992.6 / 718.2.
- **Traced-protocol timing** (project README:126–130): pandas `groupby` 1.52 s traced vs 0.37 s untraced. It is told in `evaluation` as the failure and kept in the docs page's new Development history. It changes how a reader reads the protocol, so rule 12 allows it in prose.
- **Zone table rows** (pinned `taxi_zone_lookup.csv`): LocationID 264 borough "Unknown"; 265 borough "N/A", zone "Outside of NYC". These match project 07's wording.

**A7. The determinism-gate story is told softly on purpose.** DESIGN.md:79 says "the gate caught both failure shapes on the real track before this wording settled", and the old story says "the repeat check exposed parallel floating-point drift". No committed record says what the first gate's exact rule was, so the story says "The repeat check first flagged answers that were right", not "demanded exact equality". The old "No EWR-specific attribution is supported" disclaimer is kept implicit: the story says "a borough's fare sum" and names no borough.

**A8. Shared facts with 07 stay identical.** 07's `data` section says the outside-NYC bucket is borough "N/A", zone "Outside of NYC", kept "on purpose", and is "the same literal 'N/A' that made pandas silently drop 1,658 trips", linking to 11. 11's `data` now links back to 07 ("My demand forecast keeps the same bucket as its own row on purpose, and it is the one place that forecast's band falls short"), which matches 07's 84.7% outside-NYC coverage. Both say "silently" and 1,658.

**A9. External claims re-verified online (2026-12-12).** pandas 3.0.0 was released on 2026-01-21 ([pandas what's new 3.0.0](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html); [pandas 3.0 release blog](https://pandas.pydata.org/community/blog/pandas-3.0.html)). Polars 2.0 makes the streaming engine the default for lazy queries ([Polars 2 announcement](https://pola.rs/posts/announcing-polars-2/); [upgrade guide](https://docs.pola.rs/releases/upgrade/2/)). Both existing sentences stay true. The PDS-H Limits bullet is unchanged.

**A10. `short_version` drops sqlite (judgment call).** The plan says to lead with the dropped trips. At 275 characters, the new text holds the failure, the fix's evidence, both protected speedups and the honest end (2 of 10), and leaves sqlite out. sqlite's ~29× is still in `background`, `results`, the docs page, and the untouched `docs/projects/index.md` Pinned tail. The alternative with sqlite (261 characters, without the 2-of-10 caveat) is in §D.

**A11. Structure moves.**
- The engine summary table moved from `training` to `results`, with ASCII `x19.2` changed to `×19.2` and code spans removed from cells. The per-task headline table stays in Exact numbers, now with `×` in its header and total row (rows otherwise byte-identical).
- Cold reads moved from `results` to `evaluation` ("A warm cache that flatters").
- The scalability story and slope table stay in `evaluation` (as "One size could hide the trend"), so `results` keeps three figures.
- The old `conclusions` blocks "Results summary" and "What the experiment taught" became `## What I would reuse`. Every number from "Results summary" is in Exact numbers or the record table.
- Two new Limits bullets: **"Clearly fastest" rests on five repeats** (the honest-end caveat, stated fully once) and **Column reads differ by engine** (moved from `training` prose and the docs page, so the caveat is stated once where it bites and once in Limits). Limits bullets gained bold labels, as in 07.
- Old dictionary-style asides that carried no number or claim were dropped: the platform-sizing framing paragraph in `evaluation`, and "This row count does not imply typical fares, hourly peaks, or fare causes" in `eda` (the new `eda` makes no fare claim).

**A12. Docs page.**
- The blockquote is the new `short_version`. The TL;DR and the "engine question" paragraph are replaced by first-person paragraphs that retell the `background` scene. The first paragraph has no code spans, paths or run codes.
- `## Key results (…)` keeps its heading text. It opens with the direct answer and three behaviours, then the table.
- All 13 table lines and both PNG lines are byte-identical (script-checked), each PNG with a one-line lead-in.
- New `## Development history` holds the traced-protocol number, opening with the do-not-combine warning.
- Limits mirror the story's eight bullets, in shorter form, and contradict none.
- Inbound-anchor grep (`docs/`, root and project READMEs, `apps/showcase-web/src`): 0 links to `11-data-engineering.md#…` or `11-data-engineering/#…`. No heading was renamed anyway.
- The page grows from 119 to 168 lines, mostly from the opening and the N/A and out-of-month paragraphs.

## B. Full `story.yaml`

````yaml
project_id: 11-data-engineering
short_version: |
  pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's "N/A" borough as missing. Row-for-row parity across four engines caught it. On 2.96M NYC trips, Polars is ×19.2 and DuckDB ×14.9 faster than pandas, but Polars clearly leads on only 2 of 10 tasks.
sections:
- id: background
  text_md: |
    pandas silently lost 1,658 taxi trips. The city's zone table gives trips that start outside New York the borough "N/A", pandas's CSV reader took that text for a missing value, and the group-by dropped every row that carried it. There was no error. I caught it only because three other engines answered the same question and pandas came back one borough short.

    So this benchmark checks answers before it reports speed. I ran ten everyday data tasks on nearly 3 million New York taxi trips from one pinned month, using pandas, Polars, DuckDB and Python's built-in sqlite.

    ```diagram 11-engine-benchmark
    ```

    Every engine reads the same snapshot, and their answers are compared row for row after timing.

    By geometric mean over the ten tasks, Polars runs **×19.2** and DuckDB **×14.9** faster than pandas. The sqlite runs are correct but about 29 times slower, with file loading inside every timed cell. The ranking at the top is softer: Polars is clearly fastest on only 2 of the 10 tasks and overlaps DuckDB within repeat noise on the other 8.

    **In plain terms:** For file analytics like this, moving off pandas pays, and Polars and DuckDB are close enough that a team's taste for dataframes or SQL can decide. Check that the engines return the same rows before comparing their speed.
  figures: []
- id: objectives
  text_md: |
    The usual way to compare data engines is to write each one's version of a query, time it, and rank the finishers. That ranks speed without asking whether the engines computed the same thing, and on this data one of them had not. So I fixed four rules before measuring anything, and a timing counts only if it passes all of them.

    ```diagram auto-11-data-engineering-1
    ```

    A timing reaches the record only after its engine has returned the same canonical rows on every run, while memory and cold reads come from separate fresh processes.

    **The same answer from every engine.** Each task returns canonical rows: dates in one format, numbers rounded to six significant digits, rows in one fixed order. Counts, keys and dates must match exactly across engines and across repeats. Float sums may differ within a relative band of 1e-5, because parallel engines add numbers in a different order from run to run; the evaluation tells the failure that set that band.

    **Tasks that look like real work.** The ten tasks cover what an analyst does with a month of trips. Four move data: reading the parquet file, reading the CSV, writing parquet, and reading the month back from 31 daily files. Six compute: counting trips per day, joining trips to zone names, ranking the top five pickup zones each day, filtering long and expensive trips, rolling up payment type by vendor, and sorting the top ten zones by fare. The sqlite engine runs nine of them. Python's built-in sqlite3 has no parquet writer, so that cell is reported as not applicable rather than faked.

    **Time what a person waits for.** Each cell is the median wall time of five warm repeats, taken after the task has already run once so that first-call setup is not counted. A median resists one slow repeat on a shared laptop, and five repeats are enough to see whether two engines' ranges overlap. Peak memory comes from a fresh process for each task, so one task's peak is never charged to the next, and the four file-reading and file-writing tasks also get one cold read in a new interpreter.

    **Replay from a clean clone.** The real file is pinned by checksum. A seeded synthetic track with the same columns runs the whole protocol in about 26 seconds, which is the path continuous integration runs, and larger seeded tracks test how each engine grows with data size.

    | Rule | Threshold | Result on the January 2024 run |
    |---|---|---|
    | Same answer | Counts, keys and dates exact; float sums within a 1e-5 relative band | 39 of 39 measured cells passed the post-run check |
    | Coverage | 10 tasks × 4 engines | 39 timed cells; sqlite parquet write n/a |
    | Timing | Median of 5 untraced warm repeats | Committed for every cell, with min and max |
    | Determinism | No structural change across repeats, traced pass and probe | 0 structural mismatches |
    | Replay | Pinned checksum; seeded CI track | CI track about 26 s |
  figures: []
- id: data
  text_md: |
    The input is one month of real trips: the January 2024 yellow-taxi file from New York's Taxi and Limousine Commission, 2,964,624 trips ([dataset card](https://amm-ds.github.io/portfolio/data-registry/nyc-tlc/)). The fetch step pins the file's SHA-256 checksum and checks it on every run, so if the city republishes the file, the benchmark fails loudly instead of quietly timing different data. The same family of files feeds my [taxi demand forecast](https://amm-ds.github.io/portfolio/projects/07-open-data-mobility/).

    The tasks need only eight of the file's columns: pickup time, both zone IDs, passengers, distance, fare, vendor and payment type. I cut those out once, up front, and turned vendor and payment type into strings so that the real and synthetic tracks share one input layout. The cut keeps the derived CSV at 157 MB instead of roughly 700 MB. Every engine then reads byte-identical files in three layouts: one 43 MB parquet file, one CSV, and 31 daily parquet files stored one folder per day (hive partitioning), the way data lakes usually land data.

    The zone table holds the detail that matters most. It maps each zone ID to a borough, and two of its rows are catch-alls: one with the borough "Unknown", and one with the borough "N/A" and the zone "Outside of NYC". Here "N/A" is a real place, not a missing value. In the committed join result, that bucket holds 1,658 trips and $136,505 in fares, beside 2,646,948 Manhattan pickups. My demand forecast keeps the same bucket as its own row on purpose, and it is the one place that forecast's band falls short.

    The synthetic tracks regenerate the same eight columns from a fixed seed and are verified against a checksum, so a CI run and a scalability run always see the same rows.
  figures: []
- id: eda
  text_md: |
    A January file is not only January. The per-day count returns 35 dates, four more than January has, and the extras are not near misses at the month's edges: the oldest is the last day of 2002.

    | Pickup date outside January 2024 | Trips |
    |---|---:|
    | 31 December 2002 | 2 |
    | 1 January 2009 | 3 |
    | 31 December 2023 | 10 |
    | 1 February 2024 | 3 |

    A cleaning step would usually drop those 18 trips. I kept them, because this benchmark measures engines rather than trip quality, and stray dates make a free test of date handling: every engine has to put the same trips on the same four odd days, and all four do. The daily average of about 95,600 trips divides by January's own days, not by every date in the file.

    The second finding shaped the filter task. Trips with fares over $50 and distances over 10 miles number 168,468, a small slice of the month, so the filter is a selective scan where an engine that discards rows and columns early saves real work. It is also the task where the two fast engines' medians sit furthest apart, as the results show.

    ```diagram auto-11-data-engineering-3
    ```

    The month's shape in one view: the daily volume, the out-of-month dates every engine must reproduce, and the long, expensive tail the filter selects.
  figures: []
- id: training
  text_md: |
    Python's built-in sqlite cannot read parquet or CSV at all, and that forced the first design choice. Leaving sqlite out would drop the one engine every Python install already has. Timing only its queries, on data loaded off the clock, would hide the cost that anyone using it on files actually pays.

    ### Charging sqlite for its real workflow

    So each timed sqlite task loads the prepared file into a fresh in-memory database through pandas and then runs plain SQL, window functions included. The per-day count, for example, takes 5.2 seconds on sqlite against 0.37 for pandas, and the nine tasks together take about 41 seconds. Loading sits inside every one of those cells, and I did not time it on its own, so I cannot say how much of each cell is loading and how much is query. A long-lived sqlite database would pay that conversion once, which makes it a different benchmark rather than a better result for this one.

    ### Each engine in its own idiom

    Forcing four engines through one shared interface would measure the interface. Each engine instead runs the way its own users write it. pandas reads parquet through PyArrow and CSV through its default parser, with the timestamp column parsed explicitly. Polars builds a lazy query plan and runs it when the result is collected, so the timed region covers planning as well as execution. DuckDB runs parameterized SQL on one in-memory connection and scans the parquet and CSV files directly.

    The physical reads differ as a result. pandas reads all eight projected columns, while Polars, DuckDB and sqlite read only the columns each task needs. That asymmetry is part of what I measured, not something I corrected for, and Limits records it.

    ### One contract for every answer

    Compared raw, the four outputs would disagree for reasons that are not errors: sqlite returns dates as text, Polars as date values, and parallel sums differ in their last digits. So every task ends in the same canonicalization step, which writes dates as ISO strings, rounds numbers to six significant digits and sorts rows in a fixed order. All 39 measured cells pass the post-run comparison across engines.

    The excerpt shows the per-day count in Polars and in DuckDB. Notice where each one does its work, Polars at the collect call and DuckDB inside one SQL string, and that both end in the same canonical-rows step.

    ```python
    # Polars: build the plan, execute at the boundary
    out = (
        ad.scan_parquet(str(bundle.trips_parquet))
        .group_by(pl.col("tpep_pickup_datetime").dt.date().alias("day"))
        .agg(
            pl.len().alias("trips"),
            pl.sum("fare_amount").alias("total_fare"),
            pl.mean("trip_distance").alias("mean_distance"),
            pl.mean("passenger_count").alias("mean_passengers"),
        )
    )
    result = canonical_rows(ad.to_polars(out.collect()))

    # DuckDB: the same aggregation as parameterized SQL
    frame = ad.query(
        "SELECT CAST(tpep_pickup_datetime AS DATE) AS day, count(*) AS trips,"
        " sum(fare_amount) AS total_fare, avg(trip_distance) AS mean_distance,"
        " avg(passenger_count) AS mean_passengers"
        " FROM read_parquet($1) GROUP BY 1",
        (str(bundle.trips_parquet),),
    )
    result = canonical_rows(frame)
    ```

    Excerpt from [tasks.py](https://github.com/amm-ds/portfolio/blob/main/projects/11-data-engineering/src/data_engineering/tasks.py).

    The chart beside this section shows each engine's speedup on every task, against pandas and, for the SQL tasks, against sqlite.
  figures: [speedup_overview]
  metrics_keys: []
- id: evaluation
  text_md: |
    How could these timings lie? I found three ways while building the benchmark, and each one left a control behind. Three more are risks I guarded against before they bit.

    **A fast wrong answer.** By default, pandas's CSV reader treats a short list of strings, "N/A" among them, as missing. The zone table's "N/A" borough became a missing value, and the group-by, which skips missing keys by default, left those trips out of the borough totals. Nothing failed: pandas returned seven boroughs where Polars and DuckDB, which kept "N/A" as text, returned eight. The "Unknown" borough survived only because pandas does not treat that word as missing. The fix is one argument, `keep_default_na=False`, in the pandas join, with the same rule in sqlite's zone loader because it also reads the CSV through pandas. A regression test now fails if the "N/A" borough disappears.

    **A profiler inside the stopwatch.** My first protocol tracked memory with Python's allocation tracer (tracemalloc) running inside the timed region. Under it, pandas's per-day count read 1.52 seconds; without it, 0.37. The distortion is not neutral, because the tracer sees only memory that Python itself allocates. On the CSV read, pandas allocates about 569 MB that way and Polars almost none, so a traced stopwatch tilts the comparison against pandas. Timed repeats now run untraced, and one separate, untimed pass records allocations.

    **A rounding cliff mistaken for drift.** The repeat check first flagged answers that were right. Polars and DuckDB add in parallel, so the order of additions changes between runs, and a borough's fare sum can sit within one unit in the last place (ulp) of a rounding boundary: one run rounds up, the next rounds down. That is reordering noise, not drift, so the gate now compares counts, keys and dates exactly and float sums within the 1e-5 band, and it still fails loudly on a structural change. It recorded no structural mismatch across the repeats, the traced pass and the memory probe of any cell.

    **Memory charged to the wrong task.** In one long-running process, a task's peak memory includes whatever an earlier task left behind. Each cell's peak RSS (resident set size, the most physical memory the process holds) therefore comes from a fresh process that runs only that task.

    **A warm cache that flatters.** Every warm repeat reads files the operating system has already cached. A cold read in a new interpreter barely moves the numbers: pandas's CSV read takes 1.23 seconds cold against 1.16 warm. The new interpreter still reads from the same page cache, because dropping it needs administrator rights, so "cold" here means a fresh process, not a cold disk.

    **One size could hide the trend.** A ranking at one data size says little about the next. I reran the five tasks that separate the engines most on seeded synthetic tracks of 1, 3 and 10 million rows. Then I fitted how time grows with rows on log-log axes, where a slope of 1 means ten times the rows costs ten times the time.

    pandas and sqlite grow linearly, with slopes from 0.98 to 1.09. Polars and DuckDB grow more slowly, between 0.31 and 0.76, so their lead widens with size.

    At 10 million rows the per-day count takes pandas 1.15 seconds, Polars 0.031 and DuckDB 0.020. These are synthetic rows with two repeats per size and no interval, so they show the shape of growth, not real-trip timings (see Limits).

    | Scaled task (1M–10M rows) | Polars slope | DuckDB slope | pandas slope | sqlite slope |
    |---|---:|---:|---:|---:|
    | filter | 0.47 | 0.65 | 0.99 | 1.00 |
    | groupby | 0.73 | 0.63 | 1.00 | 1.09 |
    | join | 0.67 | 0.52 | 0.98 | 1.01 |
    | read_csv | 0.76 | 0.31 | 1.00 | 1.00 |
    | window | 0.44 | 0.46 | 1.00 | 1.08 |

    The chart beside this section shows the fitted slopes for all five tasks and the per-day count's growth curve for each engine.
  figures: [scalability_lines]
- id: results
  text_md: |
    Polars and DuckDB return the same answers as pandas, beat it on every task, and sit close enough to each other that the choice between them is mostly a matter of style. By geometric mean over the ten tasks, an average of ratios that keeps one large speedup from swamping the rest, Polars runs **×19.2** and DuckDB **×14.9** faster than pandas. The whole ladder takes Polars 0.16 seconds of median work and DuckDB 0.22, against 2.99 for pandas. The sqlite engine answers every SQL task correctly in 40.55 seconds, about 29 times slower than pandas with file loading included. All 39 measured cells passed the cross-engine check once the "N/A" fix was in.

    **pandas pays most for reading text.** Its CSV read takes 1.16 seconds, more than a third of its whole ladder, while every Polars and DuckDB cell sits between 2 and 83 milliseconds. That single task is the strongest case for switching, with Polars reading the same CSV 29 times faster. On parquet the gap shrinks, because at this file size the operating system's page cache, not the engine, sets much of the price.

    **The two fast engines are nearly tied.** Polars has the lowest median on 9 of the 10 tasks, which reads like a sweep and is not one. Polars is clearly fastest only where its slowest of five repeats beats DuckDB's fastest, and that happens on two tasks: the CSV read and the read across 31 daily files. On the other 8 the two engines' repeat ranges overlap. The filter shows why the distinction matters. DuckDB's median there is nearly three times Polars's, yet two of DuckDB's five repeats land inside Polars's range, so the repeats cannot separate them. DuckDB has the lowest median on the remaining task, the sorted top-ten rollup.

    **Memory depends on the task, and sqlite is not the light option.** On the per-day count, sqlite peaks at 992.6 MB against 718.2 MB for pandas, because the loaded frame and the database sit in one process. Polars and DuckDB use roughly two to four times less memory than pandas on the compute tasks. Writing parquet is the exception: every engine has to hold the whole frame, and all three land within about a hundred megabytes of each other.

    The table sums each engine's ladder; the full per-task table is in Exact numbers.

    | Engine | Total median time (10 tasks) | Geomean speedup vs pandas | Clearly fastest |
    |---|---:|---:|---:|
    | Polars | **0.16 s** | **×19.2** | **2 / 10** (read_csv, partitioned_read) |
    | DuckDB | **0.22 s** | **×14.9** | 0 / 10 |
    | pandas | 2.99 s | ×1.0 | 0 / 10 |
    | sqlite | 40.55 s (9 SQL tasks) | ×0.035 | 0 / 10 |

    The charts beside this section show every cell's median with its repeat range, peak memory per task, and each task's times scaled to its fastest engine.

    **In plain terms:** Switching from pandas to Polars or DuckDB makes this kind of file analytics many times faster on less memory, and either engine is a sound choice. Use sqlite for this work only when the data already lives in a database.
  figures: [task_times_dotplot, memory_lollipop, normalized_heatmap]
- id: conclusions
  text_md: |
    ## What I would reuse

    The bug that opens this story would have shipped if I had only timed the engines. pandas's borough totals looked plausible; they were simply missing a borough. **If you compare data engines, reduce every output to the same canonical rows and compare them across engines, because a fast wrong answer looks exactly like a fast right one.**

    **Report a ranking with its noise.** "Lowest median on 9 of 10 tasks" and "clearly fastest on 2" describe the same measurements. If you publish an engine ranking, show each cell's repeat range beside its median and say how you decide a win, or readers will take ties for victories.

    **Keep profilers out of the stopwatch.** The allocation tracer roughly quadrupled one pandas timing. Measure allocations in a separate, untimed pass, and time only untraced runs.

    **Compare structure exactly and floats with a tolerance.** Exact float equality flags parallel reordering as drift, while no check at all hides lost rows. Exact counts and keys plus a tight relative band on sums caught both failure shapes here.

    **Charge a baseline for the workflow people actually run, and say what you did not separate.** sqlite's cells include loading because that is what using sqlite on files costs. The honest gap is that loading and querying are not split.

    For this task mix I would choose Polars for dataframe pipelines, DuckDB for teams that think in SQL, and sqlite only when the data already lives in a database, a case the from-files timing does not measure.

    ## Limits

    - **One month, one city, one machine.** The map is shaped by this schema and this laptop; deeper joins, wider rows, other hardware and different task mixes can move the numbers.
    - **Shared-laptop medians.** Wall-clock medians of 5 untraced warm repeats on one shared machine: read the ordering and magnitude, not the third decimal. The pinned `pandas` 2.3.3 is one major version behind `pandas` 3.0 (released 2026-01-21).
    - **"Clearly fastest" rests on five repeats.** Polars is clearly fastest on 2 of 10 tasks (read_csv, partitioned_read) because its slowest repeat beats DuckDB's fastest there; on the other 8 the min–max ranges overlap. Five repeats give no formal interval, so overlap is not proof of a tie either.
    - **Column reads differ by engine.** `pandas` reads all eight projected columns; Polars, DuckDB and sqlite prune to the columns each task needs. The asymmetry is part of the measured comparison.
    - **Cold reads keep the page cache.** Cold reads start a fresh interpreter but do not drop the OS page cache (not portable without root); "cold" means a fresh process, not a cold disk.
    - **sqlite measures the from-files workflow.** Every sqlite cell is load-then-query; loading is not timed separately, so its share is unknown. A long-lived sqlite database would pay the conversion once, not per task, and that steady state is a different benchmark.
    - **Synthetic scalability tracks.** The 1M / 3M / 10M tracks are seeded synthetic data with the same schema (point estimates from 2 repeats × 3 sizes, no interval); they measure growth shape, not real-trip behavior at 10M.
    - **No like-for-like public benchmark.** Public [Polars PDS-H results](https://www.pola.rs/posts/benchmarks/) also place streaming Polars and DuckDB far ahead of pandas. That vendor benchmark uses different decision-support queries, hardware, and data scale, so its timings are not comparable to this task slice.

    The [full evaluation report](https://amm-ds.github.io/portfolio/projects/11-data-engineering/) holds every table and chart.

    ## Exact numbers

    Headline: geomean speedup vs `pandas` ×19.2 (`Polars`, 19.157), ×14.9 (`DuckDB`, 14.886); `sqlite` ×0.035 (about 29× slower). Medians of 5 untraced warm repeats on one shared machine (macOS on ARM64 with 16 cores; `pandas` 2.3.3, `Polars` 2.0.0, `DuckDB` 2.0.0, `sqlite` 3.47.1, pyarrow 26). The pinned `pandas` 2.3.3 is one major version behind `pandas` 3.0 (released 2026-01-21), and `Polars` 2.0 runs streaming by default.
    Terms: **speedup**, median `pandas` time divided by the engine's;
    **`peak RSS`**, high-water mark of one fresh process per task;
    **cold read**, the same task in a fresh interpreter.

    **Headline table** (median wall time, seconds; × = speedup vs `pandas`;
    run ids in `reports/metrics.json`):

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

    Per-task speedups vs `pandas`: `Polars` x6.7 to x43.5, `DuckDB` x4.1 to x38.4. `sqlite` cells take 1.9–5.9 s each (fastest: the filter at 1.947 s); its CSV read comes closest to `pandas` at 0.2×. `pandas` spends 1.16 s of its 2.99 s ladder on the CSV read.

    **Record** (`peak RSS`, MB, fresh-process probes; cold reads for I/O):

    | finding | record |
    |---|---|
    | peak RSS | pandas 549-945 MB (join worst); Polars 200-529; DuckDB 178-633; sqlite 396-1520 (read_csv worst: frame and database coexist) |
    | cold CSV read | pandas 1.23 s cold vs 1.16 s warm; Polars 0.048 s; DuckDB 0.080 s; sqlite 5.82 s (includes file loading, not timed separately) |
    | fastest per task | Polars clearly fastest on 2 (`read_csv`, `partitioned_read`); Polars/DuckDB overlap within noise on 8 |
    | scalability | pandas slopes 0.98-1.00 and sqlite 1.00-1.09 (linear); Polars 0.44-0.76 and DuckDB 0.31-0.65 (sub-linear) |
    | parity + determinism | 39 of 39 measured cells passed the post-run canonical parity check; 0 structural mismatches across 5 repeats + traced pass + probe each |

    Memory detail: `groupby` peaks at 992.6 MB on `sqlite`, 718.2 MB on `pandas`, 315.8 MB on `Polars` and 255.2 MB on `DuckDB`. On `write_parquet`, the three applicable engines sit at 529–633 MB. `sqlite` peaks at 1,520 MB on `read_csv`. `sqlite` cold reads track warm ones (5.82 s vs 5.75 s on the CSV).

    Repeat ranges (min–max of 5, seconds) behind "clearly fastest": `read_csv` Polars 0.0348–0.0424 vs DuckDB 0.0716–0.0785; `partitioned_read` Polars 0.0033–0.0047 vs DuckDB 0.0052–0.0131; `filter` Polars 0.0040–0.0062 (median 0.0043) vs DuckDB 0.0046–0.0118 (median 0.0117; its first two repeats, 0.0057 and 0.0046, fall inside the Polars range). `distinct_sort` has DuckDB's lowest median (0.0052 vs 0.0066).

    Scalability at 10M rows: `groupby` takes `pandas` 1.15 s, `Polars` 0.031 s, `DuckDB` 0.020 s and `sqlite` 26.4 s; `sqlite`'s CSV read needs 19.4 s against `Polars`'s 0.12 s.

    Committed task outputs quoted in the story: the `join` result's N/A borough row (1,658 trips, $136,505 fare total; Manhattan 2,646,948 trips; all eight boroughs sum to 2,964,624); the `filter` result (168,468 rows, $12,055,500 fare sum); the `groupby` result's 35 dates (31 in January plus 2002-12-31, 2009-01-01, 2023-12-31 and 2024-02-01, 18 trips in all); tracemalloc peak on `read_csv`, `pandas` 569 MB vs `Polars` 0.003 MB. The first, traced protocol timed `pandas` `groupby` at 1.52 s against 0.37 s untraced.

    ```diagram auto-11-data-engineering-4
    ```

    Every timed cell passes through the same determinism gate, fed by its untraced repeats, its traced pass and its fresh-process probe.

    ## Protocol

    - **Benchmark:** 10 tasks x 4 engines (39 timed cells; write_parquet x
      `sqlite` is n/a) over the pinned January-2024 slice (`2,964,624` rows,
      8-column projection, 43 MB parquet, 157 MB CSV, 31-file hive partition);
      5 untraced warm repeats, median wall time; 1 untimed `tracemalloc`
      pass per cell; 1 fresh-process probe per cell for `peak RSS`; cold read
      for the 4 I/O tasks.
    - **Engines:** `pandas` reads parquet through `PyArrow` and CSV through its
      default parser with explicit timestamp parsing; `Polars` runs lazy plans
      to `collect`; `DuckDB` runs parameterized SQL over one in-memory
      connection (`read_parquet`, `read_csv_auto`, `COPY ... TO`); `sqlite3`
      loads each file into a per-call in-memory database through `pandas`.
    - **Scalability:** the 5 most discriminating tasks x 4 engines on
      seeded synthetic tracks at 1M / 3M / 10M rows; median of 2 warm
      repeats, no probes; per-cell log-log slopes committed.
    - **Correctness:** every task returns canonical rows (ISO dates, 6
      significant digits, canonical sort); cross-engine rows are checked after
      the run, not gated before timing. Counts, keys and dates are compared
      exactly across engines and repeats, with float sums within a `1e-5`
      relative band (parallel summation reorder is noise). The "N/A" borough
      fix is `keep_default_na=False` (`src/data_engineering/tasks.py`; the
      sqlite loader's `keep_strings=True` in `src/data_engineering/engines.py`),
      pinned by `tests/test_engines.py`.
    - **Pinned snapshot:** `registry/nyc-tlc-yellow-2024-01.dvc` (SHA-256
      re-verified on every real-track run).
    - **Synthetic tracks:** same schema from a seeded generator; the `CI`
      path runs the full protocol in ~`26 s`; the scalability datasets cache
      under `data/scalability/`, verified against the seeded checksum.
    - **Quoted examples:** the N/A join row, the out-of-month dates, the filter
      count, repeat ranges, per-cell peak RSS and tracemalloc peaks come from
      `reports/metrics.json` (`tasks.<task>.engines.<engine>`); the traced
      1.52 s timing from the project README; the two catch-all zone rows from
      the pinned `taxi_zone_lookup.csv` written by `fetch-data`.
    - **Artifacts:** `reports/metrics.json`, `reports/results.md`,
      `reports/evaluation_metadata.json` (versions + hardware), 5 figures,
      `report.html`.

    **In plain terms:** On file analytics like this, Polars and DuckDB both beat pandas by a wide margin and return the same answers. The check that proves the answers match is the part of this benchmark worth copying.
  figures: []
roadmap:
- status: shipped
  title: Check cross-engine rows after the run
  detail: 39 of 39 measured cells passed the post-run canonical result parity check.
- status: shipped
  title: Keep timings honest with untraced medians
  detail: Median of 5 warm repeats; tracing stays outside the timed region.
- status: shipped
  title: Catch dropped rows with parity checks
  detail: Cross-engine comparison exposed 1,658 hidden N/A-borough trips.
- status: shipped
  title: Measure scaling from 1M to 10M rows
  detail: Polars/DuckDB slopes span 0.31–0.76; pandas/sqlite stay near 1.0.
- status: next
  title: Extend the benchmark to cold caches
  detail: 'Gate: use a bigger-than-RAM real track and pre-register a cache-drop protocol.'
key_concepts:
- '**Wall-time speedup:** divide one engine''s median elapsed time by another''s. Read it per task; the geomean is the geometric
  mean of those ratios.'
- '**Peak RSS (resident set size):** the most physical memory a process holds. A fresh process per task keeps earlier tasks
  out of the measurement.'
- '**Canonical result contract:** every engine returns comparable rows, with exact counts and floats within a tight band;
  cross-engine rows are checked after the run, not gated before timing.'
- '**Lazy evaluation:** build a query plan first and execute it later. Polars uses this approach, so timing includes its whole
  plan.'
- '**sqlite conversion cost:** standard-library sqlite cannot read parquet or CSV directly, so each timed task loads the file
  into an in-memory database first.'
- '**Log-log slope:** the growth rate of time versus row count on logarithmic axes. A slope of 1.0 is linear; lower measured
  slopes are sub-linear.'
figure_captions:
  task_times_dotplot: 'Median wall time per task and engine on a log scale. Each dot is the median of 5 untraced warm repeats,
    and the whiskers span the fastest and slowest repeat. pandas''s CSV read (1.16 s) towers over the Polars and DuckDB band
    at 2-83 ms, and sqlite''s end-to-end from-files cells (load plus query) form a higher band at 1.9-5.9 s.'
  speedup_overview: Speedup on a log scale against pandas (left) and, for the SQL tasks, against sqlite (right); the dashed
    line is x1. Against pandas, Polars spans x6.7-x43.5 and DuckDB x4.1-x38.4, and both reach up to three orders of magnitude
    past sqlite (75-1985x). sqlite never crosses x1 against pandas (0.01-0.2x, or 5-110x slower), with one n/a exception.
  scalability_lines: Committed log-log growth exponents for all five tasks (left; the dashed reference at 1.0 is linear growth)
    and the group-by curves on seeded 1M / 3M / 10M row tracks (right). pandas and sqlite hold slope ~1.0; Polars and DuckDB
    are sub-linear (0.31-0.76). At 10M rows, group-by takes 0.020-0.031 s versus pandas's 1.15 s and sqlite's 26.4 s.
  memory_lollipop: Peak RSS per task from fresh-process probes, each stem rising from zero to the process high-water mark.
    pandas reaches 549-945 MB (945 MB on the join), Polars 200-529 MB and DuckDB 178-633 MB; sqlite runs 396-1520 MB because
    the loaded frame and its database share the process.
  normalized_heatmap: Each task's median time scaled to its fastest engine, on a log color scale where one step darker is
    10x slower. The write_parquet x sqlite square is n/a, not zero, because standard-library sqlite has no parquet writer.
````

## C. Full `docs/projects/11-data-engineering.md`

````markdown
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
````

## D. `short_version` (README & index sync)

New `short_version` (275 characters, ≤ 280; leads with the dropped trips; keeps U+00D7 `×19.2` and `×14.9`):

```text
pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's "N/A" borough as missing. Row-for-row parity across four engines caught it. On 2.96M NYC trips, Polars is ×19.2 and DuckDB ×14.9 faster than pandas, but Polars clearly leads on only 2 of 10 tasks.
```

Old text, to be replaced (it appears once in each surface below):

```text
Ten data tasks over 2.96M NYC taxi trips, parity-checked on pandas, Polars, DuckDB and stdlib sqlite: Polars 19x, DuckDB 15x pandas; sqlite's from-files workflow is ~29x slower, with loading not timed separately; parity catches 1,658 dropped trips. NYC TLC 2024-01.
```

Containment edits (replace only the old text; everything else on the row stays):

1. **Root `README.md`, line 60 (projects row 11):** replace the old text with the new one, and keep the `<br>Stack: 10-task contract on pandas / Polars / DuckDB / sqlite, post-run parity check, median-of-5 untraced timing + traced allocation pass + fresh-process RSS probes |` tail.
2. **`docs/projects/index.md`, line 23:** replace the old text with the new one, and keep the `<br>Pinned: geomean x19.2 (Polars) / x14.9 (DuckDB) vs pandas across 10 parity-checked tasks; sqlite correct on every SQL task but ~29x slower on the from-files workflow; 1M-10M tracks show the fast two scaling sub-linearly | Working showcase |` tail.
3. **`docs/projects/11-data-engineering.md` blockquote:** already in §C.
4. Run `uv run python scripts/gen_story_short.py` to regenerate `storyShort.ts`.

`projects/11-data-engineering/README.md` does not carry `short_version` and needs no edit. It is the only headline surface for 11 and still holds `×19.2` and `×14.9`.

Alternative if A10 is a no (261 characters; keeps sqlite and drops the 2-of-10 caveat):

```text
pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's "N/A" borough as missing, and only row-for-row parity caught it. On 2.96M NYC trips, Polars is ×19.2 and DuckDB ×14.9 faster than pandas; sqlite's from-files workflow is ~29x slower.
```

If the alternative is chosen, replace the blockquote in §C with it too.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | `background` opens on the plan's failure line, "pandas silently lost 1,658 taxi trips.", then the mechanism in one sentence and how it was caught. The only number in the first sentence is the count of lost trips, which is the hook the plan prescribes. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: sqlite can't read files (problem) → load inside the timed cell (fix) → the per-day count at 5.2 s vs 0.37 s (example), ~41 s total, and what is not separated (evidence and honesty). Native idioms: a shared interface would measure the interface → each engine's own style → the code excerpt → the column-read asymmetry stated. Canonical rows: raw outputs disagree for non-errors → canonicalization → 39 of 39 pass. `evaluation`: six threats, three of which actually happened (N/A, tracer, rounding cliff), each with fix and evidence. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: the N/A join row and Manhattan count. `eda`: the four out-of-month dates (table) and the 168,468-trip filter. `training`: sqlite's per-day count and the code excerpt. `evaluation`: the N/A fix, 1.52 vs 0.37 s, 569 MB traced, 1.23 vs 1.16 s cold, the 10M-row per-day count. `results`: the CSV read, the filter's overlapping repeats, `groupby` memory. `conclusions`: lessons each point back to one of these. Protocol's "Quoted examples" bullet names every source. No invented illustrations. |
| 4 | ≤ 4 numbers per narrative paragraph | **Pass** | A scripted per-paragraph count finds two paragraphs over 4, both headline paragraphs (`background` 6, `results` 8), as § 3 allows. Limits and the collapsed ledger are exempt. |
| 5 | Each caveat once, fully, where it bites | **Pass** | 2-of-10: `background` (headline caveat, one clause), fully in `results`, Limits; `conclusions` lesson is a pointer. sqlite loading: `background` (one clause), fully in `training`, `results` "with file loading included", Limits. Column asymmetry: `training` + Limits. Page cache: `evaluation` + Limits. Synthetic tracks: `evaluation` "(see Limits)" + Limits. |
| 6 | Each card adds a consequence | **Pass** | Background: moving off pandas pays; let style choose between Polars and DuckDB; check rows before speed. Results: switch, either engine is sound, sqlite only in a database. Conclusions: the parity check is the part to copy. 0 digits in each card; none restates its section's opener. Cards removed from `objectives`, `data`, `eda`, `training`, `evaluation` (five of the old eight cards broke the card-number advisory). |
| 7 | Every number accounted for | **Pass** | See E.3. |

### E.2 Scratch gate results

Scratch copy: the §B file at `<scratchpad>/p11/projects/11-data-engineering/story.yaml`, outside the repo.

- `uv run python scripts/lint_story_language.py --projects-root <scratchpad>/p11/projects`: **0 errors, 0 warnings.** The old story gave 0 errors and 17 warnings (numeric density in 6 sections, card numbers in 5, figure IDs in 3, one long sentence, 7 `#sec-` links, plural voice ×4). Two earlier iterations of this draft hit the `background` cap (274, then 231 words) and four >45-word sentences; I fixed them by cutting the opening and splitting the task list, the scalability method, and the headline sentence.
- `portfolio_core.story.load_story` on the scratch copy: schema valid, 8 sections, `short_version` 275 characters. (The first `short_version` draft was 288 and failed validation; trimmed.)
- Protected strings (`_m11` = `×19.2`, `×14.9`, U+00D7): `story.yaml` 6× / 6×, docs page 3× / 3×, `short_version` 1× / 1×. The project README (the only checked surface) is unchanged.
- `roadmap` and `key_concepts` diffed against the current file: identical.
- `check_short_copy.docs_opening_blockquote(...).contains(short_version)` on §C: **True**.
- Docs table lines (13) and image lines (2): 15 of 15 present byte-identical (script).
- "we"/"us"/"our"/"the owner"/"the author": 0 in both files (regex, whole words).
- `#sec-` links: 0. Bold section openers: 0. Main-thread code spans: 1.
- Diagram fences: 4 kept, 2 dropped (A3, A4), `11-engine-benchmark` still in `background`, none reused.

Not run, because they need the real files in place: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check`, `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, `npm test` and `npm run build`. Those are Kimi's port gates. Dropping the two auto fences needs no code change: `check_diagram_fences.py` only checks that every fence resolves, and `diagramSpecs.test.ts` has no orphan-spec check. 01's dropped fences likewise left their auto spec files in place.

### E.3 Truth ledger (guide § 10.2)

Method: extract every numeric token (`[−+-]?\d[\d,]*(\.\d+)?`) and every backticked span from the current `story.yaml` and docs page, then search the matching new file. Numbers were also checked against `projects/11-data-engineering/README.md` (F-11b) and `reports/metrics.json`.

**`story.yaml` numeric misses (5):**

| Old token | Disposition |
|---|---|
| `19`, `15` (old `short_version`: "Polars 19x, DuckDB 15x pandas") | Formatting variant: rounded forms of ×19.2 and ×14.9, which are present 6× each. |
| `0.00001` (old `eda`: "a difference of at most 0.00001 times the value") | Duplicate: the dictionary gloss of the 1e-5 band, which is kept in `objectives`, `evaluation`, the table and Protocol. |
| `64,` (old Exact numbers: "ARM64, a 64-bit processor design") | Formatting variant: tokenizer artifact of a dictionary gloss. "ARM64" stays in Exact numbers. |
| `8,` (tokenizer artifact of list punctuation) | Formatting variant: 8 is present ("eight", "8-column", "other 8"). |

**`story.yaml` backtick misses (60), all formatting variants or rule-4 removals:**

| Old span(s) | Disposition |
|---|---|
| 36 numeric spans (`1,658`, `2.99 s`, `992.6 MB`, `718.2 MB`, `1.16 s`, `95,600`, `168,468`, `$50`, `157 MB`, `43 MB`, `40.55 s`, `1.947 s`, `0.2×`, `1.9–5.9 s`, `529–633 MB`, `945 MB`, `1.23 s`, `5.82 s`, `5.75 s`, `19.4 s`, `0.12`, `1.15 s`, `0.031 s`, `0.020 s`, `0.16 s`, `0.22 s`, `10x`, `2024`, `31`, `35`, `2`, `4`, `5`, `8`, `9`, `10`, …) | Formatting variant (rule 5): each value is present as plain text in prose, a table, Exact numbers or Protocol. |
| `178–633 MB`, `200–529 MB`, `549–945 MB`, `396–1,520 MB` | Formatting variant: present as `178-633`, `200-529`, `549-945 MB`, `396-1520` in the record table and the memory caption; `1,520 MB` in Exact numbers. |
| `2–83 ms` | Formatting variant: "between 2 and 83 milliseconds" (`results`) and "2-83 ms" (caption). |
| `x19.2`, `x14.9`, `x0.035`, `29x`, `~29×` | Formatting variant: now `×19.2`, `×14.9`, `×0.035`, "29 times" / "29×" (U+00D7, matching the protected form). |
| `speedup_overview`, `scalability_lines`, `task_times_dotplot`, `memory_lollipop`, `normalized_heatmap` | Figure IDs removed from prose (rule 4). They stay as `figures:` entries and caption keys. |
| `NYC TLC` | Now "New York's Taxi and Limousine Commission" in prose; "NYC" is in `short_version`. |
| `Parquet`, `CSV`, `SQL`, `SHA-256`, `January 2024`, `n/a`, `ulp` | Formatting variant: plain text (rule 5). |
| `registry/nyc-tlc-yellow-2024-01.dvc` | File path removed from prose (rule 4); now in Protocol ("Pinned snapshot"). |

**Docs page numeric misses (3):**

| Old token | Disposition |
|---|---|
| `19`, `15` (old blockquote "Polars 19x, DuckDB 15x") | Formatting variant: ×19.2 and ×14.9, present 3× each. |
| `44` (old TL;DR: "up to 44x ahead of pandas on group-by and window work") | Formatting variant: rounding of 43.5×, which is present ("29.4–43.5x") along with the full table. |

Docs backtick misses: 0.

**Claims changed on purpose:**
- All 4 "we"/"our" removed; everything is in "I".
- All 7 "Next, … ([X →](#sec-…))" transitions removed; 2 reasoned forward references remain ("the evaluation tells the failure that set that band", "as the results show").
- Both bold section openers removed, including the 30-word bold `results` opener.
- Diagram tours removed from `background` ("Follow one task through the test in three steps"), `objectives` ("Read the diagram from input to accepted measurement"), `data` ("Follow the projection branch…", "The zone branch shows…") and `evaluation` ("Follow one cell through the protocol diagram").
- Old background bullet "This parity check catches `1,658` trips that `pandas` silently drops" (present tense) became the past-tense failure story, with the fix (`keep_default_na=False`) and regression test named in `evaluation`. Present tense would imply the bug is live.
- "The repeat check exposed parallel floating-point drift" became "The repeat check first flagged answers that were right" (A7).
- The old results card "about 2–4× less memory on compute tasks" became "roughly two to four times less memory than pandas on the compute tasks". DuckDB's join ratio is 4.3×, so "roughly" is deliberate.
- The old `eda` disclaimer "This row count does not imply typical fares, hourly peaks, or fare causes" was dropped. The new `eda` makes no fare claim.

**Values added from committed artifacts:** see A6. New tokens: 136,505; 2,646,948; 2002/2009/2023/2024 dates with 2, 3, 10, 3 and 18 trips; 12,055,500; 569 MB and 0.003 MB; 1.52 s; repeat ranges 0.0348–0.0424, 0.0716–0.0785, 0.0033–0.0047, 0.0052–0.0131, 0.0040–0.0062, 0.0046–0.0118, 0.0057, 0.0043, 0.0117, 0.0052, 0.0066; 315.8 and 255.2 MB; 19.157 and 14.886 (the unrounded geomeans, from the README); 5.2 s (`groupby` sqlite 5.179, rounded).

**Diagram fences:** 4 kept (`11-engine-benchmark`, `auto-11-data-engineering-1`, `-3`, `-4`), 2 dropped (`-2`, wrong column count, F-11c; `-5`, partitioned read grouped under writes, F-11d).

**Protected-string check (§ 10.2 step 5):** `_m11` reads `summary.by_engine.*.geomean_speedup_vs_pandas` (19.157, 14.886) and expects `×19.2` and `×14.9` on `README.md` only. The project README is not edited, so the check is unaffected. Both strings are also kept verbatim (U+00D7) in `story.yaml`, the docs page and `short_version`.
