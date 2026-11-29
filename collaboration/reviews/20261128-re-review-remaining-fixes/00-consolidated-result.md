# Remaining fixes from the fixed-copy re-review — consolidated result

Date: 2026-11-28. Branch `wave8-articles-truthfulness-2026-11-25`.
Governing: `../../designs/20261128-re-review-remaining-fixes/03-implementation-handoff.md`
+ the owner's revision (shared-file ownership, the 12.1% → 12.2% sweep, the
standalone aligned-key CLI, explicit PNG re-renders, per-group result files,
fail/pass test evidence). Execution base: the working tree; **nothing
committed by Kimi — the owner commits and pushes.**

Per-group result files (in this folder): `A-result.md` … `H-result.md`, plus
the fail/pass test logs (`B-unit-tests-{old,new}-code.txt`,
`F-aligned-cli-{old,new}-code.txt`).

## Per-group outcomes (one line per item)

- **A (12 + 02)**: 12 no-SOTA-framing sentence in DESIGN/story/docs;
  `data/feature_selection.json` regenerated through the committed producer
  (`cli features`) with all 16 permutation signs corrected. 02: llms.txt
  0.6161 → 0.6211 everywhere; summed-compute vs wall-clock wording fixed;
  item×store range attribution corrected (1.041–1.074; floor 1.383; 1.15 =
  AutoETS at item level); root README reproduce line says "synthetic track
  only". Done; gates 0.
- **B (13 + 15)**: 13 units fixed (figures.py + dockerbuild.py) with
  unit-string tests; footprint subtitle clipping fixed (wrapping + margins)
  and re-rendered, visually checked; DESIGN.md sum basis documented
  (mixed-unit note: 145 MB + 983 MiB + 2 MiB ≠ 1,060 MB total); threading
  caveats verified everywhere. 15: "not luck" → paired-contrast wording;
  the untracked `gap_by_slice.json` sentence left as instructed (owner
  commits the file); the DVC lock untouched. Done; gates 0; old/new test
  evidence recorded (2 failed on old code → 2 passed on new).
- **C (03 + 04)**: `reports/nab_sweep.json` restored byte-identical to HEAD
  (sha ef74dae6…); the standalone `nab_page_analysis.json` untouched;
  no-current-detector-comparison limitation added. 04: interval + McNemar
  attributed to the replication's −0.0011 delta everywhere (story +
  background + limits + exact numbers + roadmap + caption + docs);
  gitignored fresh-split files marked local-only with committed paths
  given. Done; gates 0.
- **D (01 + 10)**: 01: the final_v4_rerun caveat beside every F1 0.9091
  (same 120 questions, fresh answers, rerun F1 0.8466); no published
  external comparison stated. 10: the forward-reference fixed (committed
  interval from `analysis` keys); determinism claim softened with a named
  test; the uncounted "DQ gates" wording removed; **both papers were opened
  (UTBoost + UpliftBench)** — verified quotes + source URLs recorded in
  `D-result.md`; external paper numbers were NOT added to copy; the decile
  chart marked story-only. Done; gates 0 (01's short_version changed →
  central regen).
- **E (06 + 11)**: 06 cardCopy + its test now say "mean 4.2% above
  best-known"; the no-strong-external-VRPTW-baseline caveat added;
  `docs/index.md` + `docs/projects/index.md` cells verified. 11: every
  remaining "pandas 2.x" → "pandas 2.3.3"; `engineBenchmark.ts` now
  describes post-run parity checks and the per-engine ranges; the 06 label
  override added to `scripts/mermaid-to-flow.mjs` (generated diagram left
  for central regen). Web: 223 diagram/ProjectsIndex tests passed. Note:
  `docs/llms.txt:25`'s 06 line was fixed centrally (group A had already
  finished). Done; gates 0.
- **F (07)**: every 12.1% → **12.2%** with the paired basis stated
  ((5.10679 − 4.48622) / 5.10679 = 12.15%); issue-time wording matched to
  `features.py:3-5`; permutation wording corrected (lag_1 3.31 first, then
  lag-168 2.58, lag-24 2.48); 168 h comparison added to README +
  MODEL_CARD; Flesch warnings cleared (background + training, no 07 warnings
  left); the no-CI disclosure added for the 15.0%/8.4% gains. Step 2:
  standalone `mobility.cli aligned-naive` (in `cli all`) + DVC stage
  **`aligned_naive`** at dvc.yaml:120 — **the owner's lock decision is
  still open; `dvc.lock` untouched**. The committed aligned-analysis JSON
  reproduces exactly from committed parquets. `gbm_vs_nn` figure fixed
  (aligned 24 h/168 h references visible, legacy MASE twin axis and the
  ambiguous dotted line gone, x-labels unclipped) and visually inspected.
  Done; 70 tests pass; fail/pass test evidence recorded.
- **G (08 + 05)**: 08's hero "zero failures" now carries the STOP verdict;
  the underivable 12.7% figure dropped (the committed STOP basis kept);
  8-synthetic-prompts wording verified; the 8.8-grade mention removed from
  reader copy; no-outside-comparison stated. 05: the weakest-baseline
  disclosure added, naming the stronger committed logistic-regression arm
  (cutoff 0.450, holdout cost $655). Done; gates 0.
- **H (09)**: "sealed" scoped to what is actually sealed (task definitions
  and expected answers are committed, but the held-out set was expanded and
  rerun — not sealed); no single-prompt/plain-tool-calling baseline stated;
  no τ-bench comparison stated (synthetic single-turn tasks don't establish
  τ-bench performance). The original "sealed" wording at `docs/index.md:29`
  and `docs/llms.txt:28` was fixed centrally (the owning groups had already
  finished). Done; 107 tests pass.

## Central close-out (Kimi)

- Remaining shared-file fixes: llms.txt's 06 line ("mean gap 4.23%… worst
  19.48%"), the two "sealed" lines at docs/index.md:29 + llms.txt:28.
- Root `README.md` + `docs/projects/index.md` cells aligned for 01, 08
  (and 03/09 below); storyShort.ts + staticRegistry.ts regenerated;
  `mermaid-to-flow.mjs` applied the 06 label override (61 specs registered).
- Schema-cap fixes caught by the sweep: 04's roadmap detail (100 → 76 chars)
  and 05's short_version (439 → 244 chars, dropping the optional
  re-select-cutoff guidance sentence, which remains in the body copy); 03's
  short_version (310 → 279 chars).
- 04's docs opening had the disclosure sentences interleaved into the
  short_version — restructured so the short_version stays verbatim with the
  disclosure following; 09's docs opening had lost the short_version when
  the repeated headline was removed — restored.
- PNG re-renders: 13 (B), 07's gbm_vs_nn.png (F) — all through the project
  figure commands with no model runs. No 11/06 figure sources changed beyond
  diagram sources (regenerated through mermaid-to-flow.mjs).

## Acceptance-critical checks

- `docs/llms.txt`: 0.6161 = 0 hits; "within 4.2%" = 0 hits;
  "within 4.23%" = 0 hits. ✓
- `story.yaml:395` and `docs/projects/07-open-data-mobility.md:70` say
  **12.2%** with the paired basis stated. ✓ (This reverses the earlier
  Kimi-round's 12.1% choice — recorded as an owner-directed reversal.)
- `sealed_access.json`, `test_episodes.json`, and every `dvc.lock` are
  byte-identical to HEAD. ✓
- No `_meta` block edited. ✓
- Committed metric values unchanged; the only metric-payload changes are the
  new analysis keys (07's aligned_seasonal_naive from the previous wave;
  12's permutation_val_mae_increase from the C1 fix; 13's docker_slim from
  the previous wave; 02's ensemble.rule label; 03's page-share key moved to
  its own file). ✓
- New Step-2 tests fail on old code and pass on new code, with both runs
  saved (B + F evidence files). ✓

## Gate exit codes

Appended to `../20261127-grade-review-all/phase-corrections-gates.md` under
a "remaining fixes" heading. `stamp_metrics_meta --check` fails as expected
on the changed artifacts (02, 03, 07, 12, 13, 15); the owner restamps after
committing.

## Open / owner decisions

- 07's new `aligned_naive` DVC stage has no lock entry — the owner decides
  how to lock it. (`dvc repro --dry` remains blocked repo-wide by project
  01's overlapping outputs; reported, not worked around.)
- 15's `analyse_gap_by_slice` lock + the restamp-vs-lock conflict stay owner
  decisions.
- 15's `reports/gap_by_slice.json` is untracked until the owner commits it
  (the "committed post-hoc slice analysis" sentence in README.md:32 was left
  as instructed).
- 10's UTBoost/UpliftBench citations: both papers were opened and verified;
  verified quotes + URLs are in `D-result.md`; no external paper numbers
  were added to copy.
