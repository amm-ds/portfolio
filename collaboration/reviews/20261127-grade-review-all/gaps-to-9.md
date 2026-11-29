# Gaps to close each project to 9.0 (2026-11-29)

Basis: fixed-copy re-review overall (`re-review-fixed/SUMMARY.md`, 2026-11-28, pre-wave tree). "Wave" = the 2026-11-28 remaining-fixes wave (copy and code applied, not re-reviewed). Gaps are the remaining reasons after the wave, from the per-project re-review files.

| Project | Re-review | To 9.0 | Gap still open after wave | Needs |
|---|---|---|---|---|
| 01 RAG | 8.6 | +0.4 | Published comparison or an explicit "none exists"; dvc.yaml output overlap (reproducibility) | Copy (comparison statement); code (fix overlapping outputs in dvc.yaml) |
| 02 Demand | 9.0 | met | Optional: neural arm (N-HiTS/TFT/Chronos) for a stronger baseline | Not required for 9.0 |
| 03 Anomaly | 8.7 | +0.3 | Comparison with current detectors (S axis) | Analysis over committed data, or copy stating none exists |
| 04 NLP | 8.7 | +0.3 | Fresh-split numbers live only in gitignored files | Commit the numbers or drop them from copy |
| 05 Churn | 8.9 | +0.1 | Headline compares only the weakest baseline; no placement | Copy: name the stronger committed baseline (already in the repo) |
| 06 Routing | 8.8 | +0.2 | No strong VRPTW baseline (PyVRP/HGS); `llms.txt` "within 4.2%" (wave) | New run (PyVRP) for the strong baseline, or copy stating none exists; owner funds the run |
| 07 Mobility | 8.3 | +0.7 | Aligned baseline has no pipeline stage (wave added CLI); no CI on corrected headline; no external comparison; figure fixes (wave) | Lock decision for the new stage; bootstrap analysis (no new model run); Chronos-2 arm is a new run |
| 08 Serving | 8.5 | +0.5 | STOP verdict in hero (wave); 12.7% not derivable (wave); no outside comparison; no quiet-window re-measure | Copy done in wave; re-measure is a new run (owner funds) |
| 09 Agentic | 9.0 | met | Optional: single-prompt baseline and τ-bench comparison for Results | Not required for 9.0 |
| 10 Uplift | 8.9 | +0.1 | No literature placement; dangling "interval below" (wave) | Verify UTBoost / UpliftBench papers before citing; copy |
| 11 Data eng | 8.8 | +0.2 | Public anchor for the benchmark; diagram and pandas wording (wave) | Copy: cite an outside anchor (verified) |
| 12 Tabular | 8.8 | +0.2 | SOTA framing (wave); feature_selection.json (wave) | Copy: one verified outside reference |
| 13 Serving | 8.8 | +0.2 | Threading effect unmeasured; image breakdown and subtitle (wave) | Thread-matched rerun is a new run (owner funds) |
| 15 RL | 9.1 | met (record held 9.0) | Record hold; `analyse_gap_by_slice` lock entry; restamp conflict | Owner decision on lock; no grade change needed for 9.0 |

## Summary

- Already at 9.0+ on re-review: 02, 09, 15.
- Copy or small code gaps only (no new run): 01, 03, 04, 05, 10, 11, 12. Most are already addressed by the wave; the post-wave re-review decides.
- Needs a new run (owner funds): 06 (PyVRP), 07 (Chronos-2), 08 (quiet-window re-measure), 13 (thread-matched rerun).
- Blocked on owner decision: 15 lock; 07 lock for the aligned stage.

## Recommended next step

Re-review all 14 on the post-wave tree before spending on new runs. The wave closed many listed gaps, so the real remaining gap may be smaller than this table.
