# Group E Result (`06-routing-optimization`, `11-data-engineering`)

## Item 9 — `06-routing-optimization`
- **Removed unbacked small-case optimality claims** from:
  - `apps/showcase-web/src/lib/cardCopy.ts` (removed `; small cases were solved to optimality in local runs (not committed)`).
  - `projects/06-routing-optimization/story.yaml` (removed small-case claims from hook, thesis, method, baseline comparison, and roadmap detail; retained single explicit disclosure in `Limits` that small-case optimality runs are not committed).
  - `projects/06-routing-optimization/README.md` (removed small-case claims from headline summary, benchmark summary, and roadmap; retained explicit note in `Limitations` that small-case optimality runs are not committed).
  - `docs/projects/06-routing-optimization.md` (removed small-case claims from summary, key takeaways, and roadmap; retained explicit note in `Limitations` that small-case runs are not committed).
- **Added missing technical caveats**:
  - `docs/projects/06-routing-optimization.md` & `story.yaml` & `README.md`: documented that the 25-vehicle cap is enforced on ALNS (`min_vehicles: 25`), whereas `nearest_neighbor`, `clarke_wright`, and `ortools_first_solution` use unconstrained vehicle counts; documented that the 10-second `ortools_guided_local_search` frontier point is distance-only (`+0.39%` over ALNS at `0.157s` distance-only) whereas the main 10-benchmark comparison includes the 25-vehicle penalty (`25` vs `25` vehicles); documented that ALNS runs are single-seed (`seed = 42`), so variance across random restarts is not measured.
- **Verification**:
  - `cd projects/06-routing-optimization && uv run ruff check src tests && uv run ruff format --check src tests && uv run mypy src && uv run pytest -q -o addopts=""` → exit `0` (`176 passed in 2.49s`).

## Item 13 — `11-data-engineering`
- **Overlap-aware fastest-per-task tally**:
  - `projects/11-data-engineering/src/data_engineering/figures.py`: updated `speedup_overview` subtitle (`left panel vs pandas: ...`) and replaced absolute winner count with overlap-aware tally (`Polars clearly fastest on 2 of 10 tasks; Polars and DuckDB overlap on 8 of 10`).
  - `projects/11-data-engineering/src/data_engineering/report.py`: updated per-task fastest summary to mark `"Polars / DuckDB (tie)"` when the top two repeat ranges overlap.
- **Rebuilt report/figures and re-exported PNGs**:
  - `cd projects/11-data-engineering && uv run python -m data_engineering.cli build-report` → exit `0` (rebuilt `reports/report.html`, `reports/figures/speedup_overview.json`, `reports/figures/memory_lollipop.json`).
  - `render_png` for `docs/assets/projects/11-data-engineering/memory_lollipop.png` and `docs/assets/projects/11-data-engineering/speedup_overview.png` → exit `0` (`EXPORTED_11_PNGS`); both PNGs inspected visually.
- **Updated prose**:
  - `projects/11-data-engineering/README.md`, `projects/11-data-engineering/story.yaml`, `docs/projects/11-data-engineering.md`: replaced `Polars wins 9 of 10` with overlap-aware count (`clearly fastest on 2 of 10 tasks, overlapping with DuckDB within repeat ranges on 8`), added `2`-repeat × `3`-size scalability caveat, and noted `pandas 2.3.3` vs `pandas 3.0` PyArrow copy-on-write scope.
- **Verification**:
  - `cd projects/11-data-engineering && uv run ruff check src tests && uv run ruff format --check src tests && uv run mypy src && uv run pytest -q -o addopts=""` → exit `0` (`49 passed in 90.27s`).
