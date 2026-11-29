# Re-review fix wave — consolidated result

Date: 2026-11-27. Branch `wave8-articles-truthfulness-2026-11-25`.
Governing: `../designs/20261127-grade-review-corrections/07-fixes-from-re-review.md`
(owner approved "fix first"; parity option (a) confirmed directly by the
owner on 2026-11-27). Execution base: the uncommitted corrections-round
working tree (the corrections weren't committed when this wave ran).
Execution: 9 parallel coder agents on disjoint scopes (3 at a time under the
background cap). **No commits by Kimi; the owner commits.**

## Code fixes

| item | status | what changed |
|---|---|---|
| C1 (12 permutation sign) | done | `features.py:234` drops the negation (`-m` → `m`); test added; the committed payload gains `analysis.permutation_val_mae_increase` (new key, recomputed from committed params + parquet with the corrected code; the deterministic Ridge probe only, no ladder retrain). Changed key listed in full for the owner's restamp. The corrected lag order (168 h > 1 h > 24 h) now matches MI, so the "orders lags differently" claim was corrected in story + docs. `_meta` untouched |
| C2 (12 stale lines) | done | story cites `epochs_run` (26 / 150 / 47); DESIGN.md rewritten to the v2 state |
| C3 (13 line order) | done | `figures.py:34` + `:163` sort numerically (c1/c4/c16/c64); increasing-x test added; JSONs regenerated from committed metrics; PNGs re-rendered (a clipped subtitle found and fixed: top margin 140 + explicit line breaks) |
| C4 (03 page-share durability) | done | analysis now writes its own committed file `reports/nab_page_analysis.json` (values unchanged); the nab-sweep rewrite no longer touches the key; regression test proves the sweep stays unchanged; copy points at the new file |
| C5 (15 lock) | untouched by design | owner decides |

## Copy fixes (per project)

- **01**: 24/28 (v3) vs 11/28 (v4, 17 budget stops) in one sentence at
  story.yaml:178; the objectives-table row carries the same caveat. Done.
- **02**: `dvc repro` = synthetic track only (README:214); 42,840 → 41,957
  valid nodes (verified `n_valid_nodes` in headline_interval.json);
  "one command" → "multi-day extended run". Done.
- **03**: scope fixed ("Across 12 NAB series (9 with scored incidents)…
  1,609 alerts"); threshold-on-test caveat added to the docs page. Done.
- **04**: the [−0.0081, +0.0060] CI and McNemar (b=6, c=7, p=1.000) now
  explicitly belong to the replication's −0.0011 delta, not the committed
  +0.001 gain; docs:6 states the cascade decision flips on re-run, holds
  only within 0.003, and only fresh non-regression fails. Done.
- **05**: selection runs only for `auto` (cli.py:275-285 confirmed);
  Optuna `n_trials: 0` reworded in README + SERVING.md; ASCII pipeline now
  ends at the calibrated XGBClassifier; contract-rule margin added
  (median −23 per split, range −67 to +28, 4 of 20 losses) in story + docs.
  Done.
- **06**: "within 4.23% on all 56" → "mean gap 4.23% to best-known across
  56 instances (worst 19.48%)" on docs/index.md + projects index; frontier
  sentence drops "with more trucks" and adds the 10 s mean (0.89%);
  "within 4.2%" → "mean 4.2% above best-known". Done.
- **07**: aligned 168 h comparison added (GBM 8.4% better; xGB **12.1%** —
  the fix list said 12.2%, but the artifact gives 12.1426%, so the
  artifact-derived value is used); TemporalNet rows state the nets don't
  beat the aligned baselines (5.510 vs 5.504; 5.178 vs 5.107) with the
  row-set caveat; "−34.6%" gains "vs stored 25 h lag"; issue-time wording
  matches features.py:3-5 (lag_1 = latest completed hour at issue time);
  the ladder caption says it shows only the stored 25 h naive. Done.
- **08**: the STOP verdict, OLLAMA_NUM_PARALLEL note, tokenizer caveat, and
  GSM8K-unused note are now on the public docs page and README; the 12.7%
  disagreement is attributed to the hand-assembled gate file's
  verdict_reason; the 8.8-grade mention dropped from reader copy;
  "real traffic" → eight synthetic prompts; "roughly 8x" → the actual
  ratios (5.5×/6.2×/6.4×/9.6×, verified from committed metrics). Done.
- **09**: hosted held-out count corrected to 10 (10 hosted + 2 local);
  "Repeat stability" → "Held-out live repeats (2026-11-26)"; repeated
  headline paragraphs removed from the docs opening; short_version now
  records that h08's deadline miss also failed the refusal grader. Done.
- **10**: "spread 3–4× too wide; planning money about 2× hot vs DR
  (best-arm $35.5k vs $18.0k at 25% budget)"; DESIGN.md fixed (~2×,
  minutes, `_meta` → `analysis` path); power.py docstring reworded to the
  unpooled form (pooled 3,065 vs unpooled 3,062); the blanket determinism
  claim deleted; "smallest effect" → "minimum detectable effect at 80%
  power, α = 0.05 (about 0.26 pp)". Done.
- **11**: parity option (a) applied — cross-engine rows checked after the
  run, not gated (all listed places + two extra pre-timing spots found by
  the agent); CSV/group-by/window per-engine ranges (DuckDB CSV 15.2×);
  "pandas 2.x" → "pandas 2.3.3"; column-pruning asymmetry added to docs +
  README. Done.
- **12**: naive-baseline provenance added — the parquet is DVC-tracked and
  its MD5 (33c945eb…) does not match `dvc.lock:72` (c426c86d…), stated in
  story + docs. Done.
- **13**: DESIGN.md "291 MB vs 6,466 MB" → "292 MB vs 1,060 MB"; threading
  asymmetry stated as unmeasured with no thread-matched rerun; batch cells
  say the 60 requests are sent at once (bench.py:287-288), explaining batch
  latency. Done.
- **15**: "statistically tied" → "not distinguishable from zero" in story,
  card, and docs; README names `reports/gap_by_slice.json` and adds the
  `python -m dynamic_pricing.analyse_gap_by_slice` reproduce command;
  story.yaml:126 names `gap_by_slice.json` `resamples_below_zero` as the
  source of "all 2,000 resamples". Done.

## Central fixes (Kimi, after the agents landed)

- Root `README.md` + `docs/projects/index.md` cells aligned for 03 and 09
  (and the earlier 01/06/04/07 cells from the corrections round); 09's docs
  opening had lost the short_version when the repeated headline was removed —
  restored; 04's opening had the disclosure sentences interleaved into the
  short_version — restructured so the short_version stays verbatim with the
  disclosure following it.
- 03's short_version (310 chars) trimmed to 279 (schema cap 280) keeping the
  scope fix and the NAB score; 09's short_version is exactly 280.
- `storyShort.ts` regenerated per repo rules after every short-cell change.

## Gate exit codes

Recorded in `phase-corrections-gates.md` (final sweep after all edits).
`stamp_metrics_meta --check` fails as expected on the changed artifacts
(02, 03, 07, 13, 15); the owner restamps after committing.

## Changed files

All under: `projects/{01,02,03,04,05,06,07,08,09,10,11,12,13,15}*/`
(their story.yaml / README.md / MODEL_CARD.md / DESIGN.md / and for code
fixes `src/.../{features.py,figures.py,nab_page_analysis.py,power.py}` +
tests), `docs/projects/*.md`, `docs/index.md`, `docs/llms.txt`, and the
generated `apps/showcase-web/src/lib/storyShort.ts` + `staticRegistry.ts`.
Docs PNGs regenerated for 07 and 13.

## Blocked / open

- The 11 parity question is answered by option (a) (owner-confirmed).
- The 15 DVC lock stays open (owner decision; recorded in OPEN_QUESTIONS.md).
- Nothing else blocked; every listed item was applied.
