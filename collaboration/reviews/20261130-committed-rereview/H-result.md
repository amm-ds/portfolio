# Group H Result (`09-agentic-workflows`)

## Item 12 — `09-agentic-workflows`
- **Provenance READMEs reconciled with `run_repeats.sh` and ADR-0004**:
  - `projects/09-agentic-workflows/reports/live_confirmation_20261119/README.md`: corrected `$5 suite cap` → default `$2.00` suite cap (`LLM_SUITE_COST_LIMIT_USD`, `kimi-for-coding` from repo-root `.env` via ADR-0004).
  - `projects/09-agentic-workflows/reports/live_repeats_20261126/README.md`: aligned the per-run `$0.40` suite cap description (`STOP_BEFORE_USD=1.10`) with the experiment's `$1.50` total cap in `run_repeats.sh`.
- **Removed unbacked pre-pass call-count breakdown from public docs**:
  - `docs/projects/09-agentic-workflows.md`: replaced the unbacked `8 of 47 calls` / `note_store ×4` / `search_documents ×2` / `calculator ×2` counts (already retracted in `DESIGN.md:191`) with qualitative descriptions + the committed `8/15` exact-set score.
- **Test count, test command, and plain-terms repeat summary**:
  - `docs/projects/09-agentic-workflows.md`: updated `107 offline tests` → `108 offline tests`, and updated the pytest command in both `docs/projects/09-agentic-workflows.md` and `projects/09-agentic-workflows/README.md` to `uv run pytest -o addopts="" projects/09-agentic-workflows/tests` (matching root `pyproject.toml`).
  - `projects/09-agentic-workflows/story.yaml`: updated `**In plain terms:**` under `evidence` to report `pass^5 = 17/19` across the five repeats (`h08` timed out on 2 of 5 repeats and `h01` exceeded its step budget once).
- **Verification**:
  - `cd projects/09-agentic-workflows && uv run ruff format --check src tests && uv run ruff check src tests && uv run mypy src && uv run pytest -q -o addopts=""` → exit `0` (`25 files already formatted`, `13 source files` clean, `108 passed in 101.40s`).
