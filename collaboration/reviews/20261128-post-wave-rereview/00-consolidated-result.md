# Post-wave re-review — consolidated result

Date: 2026-11-29. Branch `wave8-articles-truthfulness-2026-11-25`.
Governing: `kimi-gap-plan-message.md` (Part A items, Part B owner decisions,
Part C reporting) + `kimi-gap-plan.md` (the approved plan, this folder).
Execution base: the working tree. **Nothing committed by Kimi — the owner
commits and pushes.** Execution: 8 parallel coder agents on disjoint scopes
(3 at a time under the background cap), each writing `<group>-result.md` in
`../20261128-re-review-remaining-fixes/`.

## Per-group outcomes (one line per item)

- **A (02 + 12)**: 02's spike-capture selection/test narrative corrected
  (the capped 2,000-series run was scored on the test window; on committed
  selection origins the routed arm beat the champion, screen 0.6922 vs
  0.6938); bootstrap valid-node count 41,957; "byte-for-byte on any machine"
  → the measured score reproduction under 1e-6; the exact `ensemble.rule`
  disagreement with `demo_payload.json:226` and `metrics.json:113` documented
  in DESIGN.md; pooling-vs-strategy caveat and both rejected challengers
  added to the docs. 12: verified Grinsztajn/TabArena/TabPFN-TS placement;
  naive baselines, permutation evidence, and `week.n_blocks` moved into
  `evaluate` with the feature-contract dependency declared; DESIGN claims
  corrected; the 40.30 lag-24h point gain reported without an invented
  interval; early-stopping repetition cut to once; lag 1h/24h references
  added to the model-comparison figure. 12/13: the permutation sign fixed
  and the feature contract regenerated through a new deterministic script.
  Root README: the duplicated 05 CI clause and the unsupported "cost-aware
  HPO" wording removed. Done; 214/44/43 tests pass.
- **B (13 + 15)**: 13: `report.html`/`results.md`/figures regenerated with
  mixed-unit image wording instead of the additive "145 + 983 + 2";
  `size_unit: "MB"` added for future Docker measurements with tests for
  both branches; `docker_slim.json` added to report dependencies;
  batch-scaling, concurrency-overlap, three-largest-batch-cell, and
  CPU-saturation claims corrected; verified Treelite/lleaves/Triton FIL
  context with the HTTP/JSON/uvicorn overhead caveat; the latency chart
  reworked (native-specific title, explicit concurrency ticks, readable
  log-latency ticks); the data section's Flesch warning cleared; both owned
  PNGs regenerated and visually inspected. 15: binding price-cap and
  limited-headroom explanation added; seed-variance wording corrected in
  all four locations; post-hoc and no-multiple-comparison-correction labels
  added to `gap_by_slice.json`; a six-row slice forest plot added from
  committed means/CIs with tests, story integration, and a README link;
  rho confidence intervals added; the no-directly-comparable-external-
  benchmark caveat added with verified DP/heuristic examples. Done;
  43/41 tests pass.
- **C (03 + 04)**: 03's OCSVM adoption caption and the tuning caption made
  consistent with the artifact; alert scope clarified (1,609 across 12
  series; 1,545 across nine scored series); range-F1 clarified (0.157 over
  12 series; 0.210 over nine); the ensemble's test-span-sweep selection
  disclosed with validation comparison values. 04: the 356/400 (89%)
  cascade-fit validation-row overlap with full-model training disclosed,
  with a regression test ensuring future splits are disjoint; fresh-holdout
  values only in gitignored `fresh_holdout.json` removed (committed
  artifacts kept); int8 quality measurements marked in-sample; local-model
  costs relabelled as hypothetical API-equivalent rate-card values; the
  replication delta and CI moved to a separate zoomed delta axis and the
  figure regenerated offline. Done; 123/93 tests pass.
- **D (01 + 10)**: 01: the DVC directory output replaced with individual
  figure outputs (the overlap is fixed); reproduction, rerun, recall-
  denominator, confidence, trace, and audit copy corrected; sourced method
  comparisons added (Anthropic Contextual Retrieval, MiniCheck, Wataoka et
  al. — all opened and verified); chart layout fixed; the v3/rerun
  comparison figure added. 10: headline and literature claims corrected;
  the dataset-contract fallback added without restamping; Limits/Reproduce
  sections added; the decile chart corrected and embedded; the flaky test
  pinned to one worker (5 consecutive targeted runs all pass). One blocker
  recorded in `OPEN_QUESTIONS.md`: `uv run dvc dag` exits 255 because
  project 04 has a separate overlapping-output error (01's own overlap is
  fixed). Done; 189/71 tests pass.
- **E (06 + 11)**: 06: verified SINTEF, Pecin et al., HGS, and PyVRP
  placement; the best-known definition corrected (fewest vehicles first);
  truck count, solver count, runtime wording, stale card copy, and
  small-case claims fixed (uncommitted numeric small-case results removed
  rather than run anything). 11: the sqlite-panel row indexing and pandas
  legend fixed; figure and 39/39 committed-parity tests added;
  `build-report` regenerates figures offline; parity/sqlite wording
  corrected; the web diagram ordering and the 1.1648 s value fixed;
  Limits, Reproduce, and Polars PDS-H sections added. Shared: the 05 CI
  updated, its duplicate clause removed, 08 changed to seven setups, and
  09's unsupported repeat-pass claim removed. Done; 176/49 tests pass; the
  regenerated PNG visually checked.
- **F (07)**: `gbm_tuned_vs_168h` and `gbm_xgb_tuned_vs_168h` added with
  paired seven-day-block and zone-cluster bootstrap intervals (both 168 h
  day-block intervals include zero; both zone-cluster intervals exclude
  zero — copy states this explicitly); metrics.json regenerated through
  `mobility.cli aligned-naive` reading saved parquets only. Verified
  Chronos-2, Forecaster, and DMVST-VGNN citations added (including why
  published graph-model errors are not comparable). Headlines now lead
  with 8.4% versus same-hour-last-week while retaining 15.0% versus
  same-hour-yesterday; the missed 20% gate is explicit in the story. The
  tuned TemporalNet comparison corrected; the green-retrained MAPE gain
  corrected −18.5% → −18.8%. The run-ladder's stray legend removed, the
  served bar highlighted in teal, and the borough title corrected to
  compare the stored 25 h lag with served `gbm_tuned`. Both figures
  regenerated through `scripts/render_gbm_vs_nn.py` and visually inspected.
  Done; 70 tests pass.
- **G (08 + 05)**: 08's invented cloud rate card replaced with dated,
  opened public prices (Qwen3.6 from LiteLLM, gpt-oss-20b from OpenRouter);
  hosted gpt-oss-20b documented as cheaper than the local $0.21 estimate.
  The exact 19-cell/760-record rebuild test added, plus future-run
  `engine`/`concurrency` record fields. `report` wording, seven-build
  counts, latency caption, run-date mismatch, and the MLX quantization
  label corrected. Opened-source placement added using arXiv:2511.05502,
  vllm-metal v0.28, and SiliconBench. The unused `quality.py` and its three
  CLI commands deleted (owner's default). The report regenerated through
  its script. 05: served-model search overclaims removed and "no valid
  trial count" changed to "zero trials"; DESIGN.md updated to the
  fixed-config calibrated XGBoost on the 7,043-row telco split; the
  logistic cost curve and frozen 0.450 star added, "naive majority" renamed
  to "contact everyone", and the PR legend fixed; an offline
  `rebuild-figures` command added, both figure pairs regenerated without
  fitting, and the exported PNG visually checked. `docs/llms.txt` updated
  including the project-11 parity-wording handoff. Done; 19/69 tests pass.
- **H (09)**: `docs/index.md`'s unsupported repeat-pass clause was already
  absent (E owns it). A configurable `run_label` provenance and
  `evaluate --run-label` flag added, retaining the legacy default; all six
  committed live-record sets regraded offline (before/after comparisons
  prove only `detail.heldout.run_label` changed). Story grammar fixed and
  Results trimmed from 559 to 529 words. All three malformed parenthetical
  passages in the project docs fixed. The held-out 18/19 step-budget and
  12/19 latency-budget series added to `suite_summary`. `live_repeats.png`
  embedded and visually verified. Done; 108 tests pass.

## Central close-out (Kimi)

- Root `README.md:57` now says "seven LLM serving setups" (A's file; A had
  already finished).
- `storyShort.ts` and `staticRegistry.ts` regenerated through their scripts
  after the last short-cell and registry-input changes.
- All figure/PNG re-renders were done by the owning groups through the
  project figure commands (01, 04, 07, 13, 15, plus 05 and 11) with no model
  runs.

## Acceptance-critical checks

- `docs/llms.txt`: 0.6161 = 0 hits; "within 4.2%" = 0 hits;
  "within 4.23%" = 0 hits. ✓
- `story.yaml:395` and `docs/projects/07-open-data-mobility.md:70` say
  **12.2%** with the paired basis stated (owner-directed reversal of the
  earlier 12.1% choice, recorded). ✓
- `sealed_access.json`, `test_episodes.json`, and every `dvc.lock` are
  byte-identical to HEAD. ✓
- No `_meta` block edited. ✓
- Committed metric values unchanged; the only payload changes are the new
  analysis keys (07's aligned_seasonal_naive, 12's permutation_val_mae_increase,
  13's docker_slim, 02's ensemble.rule label, 03's page-share file, and the
  new gap_by_slice.json). ✓

## Gate exit codes

Recorded in `../20261127-grade-review-all/phase-corrections-gates.md` under
a "post-wave re-review" heading. `stamp_metrics_meta --check` fails as
expected on the changed artifacts (02, 03, 07, 12, 13, 15); the owner
restamps after committing.

## Open / owner decisions

- `uv run dvc dag` remains blocked by project 04's separate overlapping
  output (01's own overlap is fixed) — recorded in `OPEN_QUESTIONS.md`.
- 07's new `aligned_naive` DVC stage has no lock entry — the owner decides
  how to lock it.
- 15's `analyse_gap_by_slice` lock and the restamp-vs-lock conflict stay
  owner decisions.
- Part B items (new runs, hosted calls, locks) were not started.

## Addendum — fresh gate run (this section replaces the pre-wave note)

Re-run by Kimi after all edits + central mirror/generator fixes. Every script
gate exits 0 except `stamp_metrics_meta --check` = 1 (expected on the changed
artifacts: 02, 03, 07, 12, 13, 15). Web test/lint/build exit 0: one earlier
run had 1–2 flaky timing failures under concurrent sweep load
(`App.test.tsx` routing and `ChurnSandbox.test.tsx` pointer events); both
pass in isolation and the full suite passes 771/771 on a quiet run.
