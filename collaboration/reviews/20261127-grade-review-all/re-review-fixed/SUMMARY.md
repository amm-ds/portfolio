# Re-review of the fixed copy: summary (2026-11-28, read-only)

Fourteen read-only Opus re-reviews against `RUBRIC.md`, on the working tree after the fix wave (uncommitted). Each report is in this folder. Overall = mean of the four axes, rounded (midpoints down).

| Project | Record | Re-review (fixed copy) | Previous re-review | Main remaining reason |
|---|---|---|---|---|
| 01 RAG | 8.5 | 8.6 | 8.5 | Headline F1 0.9091 shown without rerun caveat; no published comparison; dvc.yaml output overlap |
| 02 Demand | 8.9 | 9.0 | 9.0 | `llms.txt` stale 0.6161; "multi-day run" implies a wall-clock duration; no neural arm |
| 03 Anomaly | 8.6 | 8.7 | 8.6 | Stale `nab_sweep.json` block; no comparison with current detectors (S) |
| 04 NLP | 8.6 | 8.7 | 8.7 | `story.yaml` still attributes the interval to the committed gain; fresh-split numbers only in gitignored files |
| 05 Churn | 9.0 | 8.9 | 8.9 | Headline compares only against the weakest baseline; no literature placement |
| 06 Routing | 9.0 | 8.8 | 8.8 | No strong VRPTW baseline (PyVRP/HGS); `llms.txt` and landing card still say "within 4.2%" |
| 07 Mobility | 8.2 | 8.3 | 8.2 | xGB 168 h gain should be 12.2% (not 12.1%); aligned analysis has no pipeline stage |
| 08 Serving | 8.8 | 8.5 | 8.3 | Hero still "zero failures" without STOP; 12.7% not derivable; no outside comparison |
| 09 Agentic | 9.0 | 9.0 | 9.0 | "Sealed" wording; no single-prompt baseline; τ-bench comparison missing |
| 10 Uplift | 9.0 | 8.9 | 8.8 | No literature placement; dangling "interval below" reference |
| 11 Data eng | 8.8 | 8.8 | 8.7 | Hero diagram shows a pre-timing gate; "pandas 2.x" remains; no public anchor |
| 12 Tabular | 8.8 | 8.8 | 8.8 | `data/feature_selection.json` still has the negated values; no SOTA framing |
| 13 Serving | 9.0 | 8.8 | 8.7 | Image breakdown does not sum; footprint subtitle clipped; threading unmeasured |
| 15 RL | 9.0 (held) | 9.1 | 9.1 | Stage has no `dvc.lock` entry; restamp conflicts with the lock |

## Count against the owner's rule

Owner rule for the orchestrator message: send when covered and graded 9 or more.

- At 9.0 or above: **3 of 14** (02, 09, 15).
- Below 9.0: 11 of 14.

## Decisions still open

- Whether "graded 9 or more" means these re-review scores or the recorded grades. Under the re-review scores the orchestrator message is not yet authorized.
- Project 15: restamp vs lock conflict (owner decision).
- Project 07: confirm the 12.2% correction for xGB 168 h.
- Whether to lower the recorded grades now.
- The web-app copy outside this repo (`cardCopy.ts`, diagrams) and `llms.txt` items.

Nothing is committed or pushed. No `dvc repro`, `seal_read`, hosted calls, or benchmarks were run during any review.
