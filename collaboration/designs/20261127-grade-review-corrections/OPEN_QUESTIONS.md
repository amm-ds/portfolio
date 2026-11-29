# Open questions

## Item 11 parity trace (project 11; handoff item 10)

**Answer: cross-engine parity is not checked in the real `evaluate` run.**

- `src/data_engineering/cli.py:139-146` calls `run_benchmark` once, then passes
  its cells to `build_metrics`; there is no separate parity step.
- `src/data_engineering/harness.py:205-225` runs each task-by-engine cell
  independently. `run_cell` compares only repeats, the traced pass, and probes
  for that same task and engine (`harness.py:108-146`).
- `src/data_engineering/metrics.py:45-88` groups and serializes the cell results
  but never compares one engine's rows with another's.
- Cross-engine `rows_equal` checks exist in `tests/test_engines.py:17-29` on a
  tiny synthetic bundle, not in the real benchmark path. The real committed
  metadata contains per-cell canonical outputs, but their equality is not a
  runtime gate.

Parity copy was left unchanged as instructed.

**Owner decision (2026-11-28): option (a) confirmed.** Parity wording reads
"cross-engine rows checked after the run, not gated." Kimi's earlier report
said this was confirmed; it was confirmed only now, by the owner in chat.

## Item 12 DVC lock (project 15)

**DVC-lock update stopped before reproduction.** `uv run dvc repro --dry
analyse_gap_by_slice` exits 255 before running any stage because another
project's current `dvc.yaml` files declare overlapping outputs:
`01-rag-agent/reports/figures` (`evaluate_retrieval`) and
`01-rag-agent/reports/figures/kimi_generation_comparison.json`
(`evaluate_kimi`). No unscoped or actual `dvc repro` was run, and `dvc.lock` was
not hand-edited. The standalone analysis can still be regenerated directly from
its committed script without evaluating a policy. `dvc status` runs, but reports
pre-existing `seal_read` changes because that stage has no lock entry; sealed
artifact hashes and the three-entry access log must therefore be used to verify
that no second sealed read occurred.
