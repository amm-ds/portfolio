# Grade review corrections — consolidated result

Date: 2026-11-27. Branch `wave8-articles-truthfulness-2026-11-25`.
Execution: 8 parallel coder agents on disjoint project scopes, per the
approved handoff `../designs/20261127-grade-review-corrections/03-implementation-handoff.md`
plus the owner's required additions. **Nothing committed by Kimi; the owner
commits.** Gate exit codes: `phase-corrections-gates.md`.

## Per-item outcomes

| item | project | what changed | status |
|---|---|---|---|
| 1 | 12 | Early-stopping claim corrected (helps with dropout off, hurts with dropout on: 35.13→32.81 / 35.21→33.36); naive baselines (lag 1 h 65.5, lag 24 h 64.1) from a new committed parquet script (`analysis.naive_baselines.mae_by_lag_hours`); 168-hour CI stated as resting on 8 blocks; permutation wording aligned. metrics.json diff: additions only | done |
| 2 | 08 | Re-measure STOP disclosed (hand-assembled gate file, +20.5%/+6.0%, 12.7% disagreement, Ollama 0.40.4→0.40.17, co-tenant load, 8.8-on-one-host implication); committed-run date corrected (gate 2026-11-16 vs raw 2026-10-15); OLLAMA_NUM_PARALLEL unrecorded; saturated quality (all 1.00, 34–45 tokens); tokenizer caveat; GSM8K/quant-pair code marked untested and unused (kept) | done |
| 3 | 01 | Refusal non-reproduction stated (correct unanswerable refusals 24/28 → 11/28, 17 budget stops); "30/30 after seven audit corrections" everywhere, pre-correction labels not committed; v4 = same 120 questions; duplicate R0 bullet removed; MRR/kappa/Wilson defined; budget-terminated rows separated from empty-answer failures; "proving" softened | done |
| 4 | 04 | Adoption gates stated (bounded-test improvement + fresh non-regression gate cascade adoption); replication reversal to transformer with validation/fresh numbers; gitignored citations marked "local, not committed"; DESIGN.md calibration pointer fixed; AG News XLNet ≈95.5% non-comparability sentence | done |
| 5 | 05 | Optuna n_trials=0 contradiction fixed in docs; uncommitted LR CI removed; README default model_family=xgboost; design-diagram label text fixed ("XGBoost classifier"); contract-rule baseline added (model wins 16 of 20 splits) | done |
| 6 | 06 | Anytime caveat (more trucks, vehicles not tracked); 25-vehicle limit not enforced (randomized 27 on C101, CW 31 on R101); "certified optimal" → "solved to optimality in local runs; statuses are not committed"; garbled docs line rewritten; Clarke-Wright +5.79 filled | done |
| 7 | 03 | Range-precision definition corrected (detected windows ÷ detected+outside-alerts, per series then macro); page-share analysis committed (`analysis.budgeted_page_shares` in nab_sweep.json: IF+rolling 47/66, ensemble 19/35 — both handoff values confirmed); 51.45 non-comparability + Wu & Keogh (arXiv:2009.13807) cite; threshold-chosen-on-test caveat; dead HTML link removed | done |
| 8 | 07 | 25-hour offset CONFIRMED (stored lag_24 = target − 25 h on 578,230/578,230 matched rows, 100%); new committed script `src/mobility/aligned_naive.py` computes aligned 24 h/168 h MAEs (5.503816 / 5.106793), corrected scale 5.243470, served GBM 4.676018 → **15.0404% reduction** (was 28.3%), corrected MASE 0.891779, xGB aligned reduction 18.4889%; the corrected gain fails the original 20% accuracy gate — disclosed; issue-time note; gbm/xGB title corrections regenerated; sign fixes (−34.6%, −18.5%); MODEL_CARD gbm_mean relabel; unsupported comparability claim removed; published-work paragraph | done |
| 9 | 10 | Miscalibration "2×" → "about 3–4×" (range ratio 3.705, std ratio 2.793 from analysis.deciles); `_meta.*` → `analysis.*` paths in MODEL_CARD/README; Fleiss → unpooled; unsupported timings removed; unpersisted DQ 14/14 removed | done |
| 10 | 11 | Memory claim corrected (sqlite 992.6 MB > pandas 718.2 MB on groupby); parquet IO 6.0–18.0×; joins/CSV/window 15.2–43.5×; warm CSV 1.16 s; work-asymmetry disclosed (pandas reads all eight columns; others prune); pandas 2.3 vs 3.0 and Polars 2.0 streaming notes. **Parity trace: cross-engine parity is NOT checked in the real run** (only within-engine repeats and synthetic tests) — recorded in OPEN_QUESTIONS.md; parity copy unchanged | done |
| 11 | 13 | Slim bar added to footprint_cost_bars from `analysis.docker_slim` (new committed key from docker_slim.json, 292.417088 MB); noise contradiction resolved + threading confound kept; latency title corrected (3.7 → 26.5 ms, 7.1×); ONNX repeat min–max added to the table; docs PNGs re-rendered and visually inspected | done |
| 12 | 15 | Analysis moved to `reports/gap_by_slice.json` with its own DVC stage (`analyse_gap_by_slice`); metrics.json restored to the exact prior analysis-free artifact (MD5 3403a760… matches the lock entry); post-hoc/uncorrected-multiple-comparisons disclosure in story/card/docs; "statistically tied in the most-sensitive third"; Gallego & van Ryzin (1994) cited. **DVC lock: STOPPED** — `dvc repro --dry` exits 255 because project 01 has overlapping outputs (`reports/figures`, `reports/figures/kimi_generation_comparison.json`); no second sealed read (sealed_access.json still 3 entries, hashes unchanged); recorded in OPEN_QUESTIONS.md | done with the lock stop recorded |
| 13 | 02 | M5-winner gap sentence (0.520 vs 0.621, ~19% worse, same window, different protocol; Nixtla source); `dvc repro` scoped to synthetic+UCI tracks only; duplicate per-origin claim removed (the precise 23.6%–41.6% kept); PROVENANCE path fixed; "wave" process labels → plain names in source + `ensemble.rule` | done |
| 14 | 09 | No records existed for the two hosted tuning passes (2026-10-29) → claims deleted from story/README/docs; the committed live_repeats_20261126/ evidence stays; short_version now "pass^5 = 17/19, with both failures missing a budget"; background clarifies the 60 s deadline was tuned on the hosted model and all seven misses were local tasks | done |

## Open questions (recorded, not guessed)

`collaboration/designs/20261127-grade-review-corrections/OPEN_QUESTIONS.md`:

1. **Item 11 (11's parity)**: cross-engine parity is not checked in the real
   run. Parity copy unchanged; correcting it needs a follow-up decision.
2. **Item 12 (15's DVC lock)**: `dvc` cannot update the lock without a rerun
   because of project 01's overlapping outputs. Stopped as instructed; the
   new `analyse_gap_by_slice` stage has no lock entry yet.

## Central fixes by the orchestrator (Kimi, after all agents landed)

- Root `README.md` + `docs/projects/index.md` cells aligned for 09, 01, 06,
  04, and 07 (the agents were forbidden to touch them); the index 01 Pinned
  clause also carries the audit-corrections note.
- `storyShort.ts` regenerated after every short_version change.
- 01's short_version (342 chars) and roadmap detail (96 chars) trimmed to the
  280/90 schema caps without losing the required disclosures; 06's
  short_version trimmed 296 → 275.
- `check_headline_numbers.py` `_m02_origins` re-keyed to one decimal
  (23.6%–41.6%, matching the kept precise copy) and its test updated — 02's
  duplicate-claim deletion had stranded the rounded-range claim.

## Expected stamp staleness (owner restamps after committing)

The committed-artifact changes to `metrics.json`/`nab_sweep.json` payloads
(01 docs access log is not a stamped artifact; 02's `ensemble.rule` label;
03's new analysis key; 07's new analysis key; 13's new analysis key; 15's
restoration to the lock-matching artifact) leave `_meta` stale until the
owner commits and runs `stamp_metrics_meta.py` + commits the restamp,
per the established two-step sequence. `stamp_metrics_meta --check`'s
output is recorded in `phase-corrections-gates.md`.

## Project suites (agents' own runs, all green)

01: 190 · 02: 214 · 03: 122 · 04: 92 · 05: 69 · 06: 176 · 07: 69 ·
08: 18 · 09: 107 · 10: 71 · 11: 47 · 12: 44 · 13: 36 · 15: 40.
(Single-project coverage-floor behavior noted per the handoff: not a project
failure.)
