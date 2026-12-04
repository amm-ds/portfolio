# Keep closing the gap to 9.0 — consolidated result

Date: 2026-11-29. Branch `wave8-articles-truthfulness-2026-11-25`.
Governing: `keep-closing-gaps-message.md` + `keep-closing-gaps-plan.md`
(this folder). Execution base: the working tree. **Kimi did not commit or push;
the owner (or a later agent) committed and pushed** — commits `591a1e4f`
(feat) and `2c23aa20` (restamp) are now on both `main` and the wave branch
(both refs at `2c23aa20`, origin too). The working tree holds 70 further
changed entries (post-wave re-review reports and central fixes). Execution:
7 parallel coder agents on disjoint scopes (09 and 15 were already at 9.0
and excluded), each checking every ranked gap against the current tree and
reporting **skipped (closed in wave)** / **fixed now** / **blocked**.

## Per-group outcomes

- **A (02 + 12)** — 12 skipped-closed, 8 fixed, 1 blocked. 02: the dataset-link
  hedge and stale reader history removed; the "a extended" grammar fix;
  the MinT/ERM limitation added; the nine-origin WRMSSE figure added
  (`reports_m5_full/figures/m5_full_selection_origins.json`); the frozen
  `evaluate_m5_full` DVC lineage added. 12: the reproducible lag-24h paired
  bootstrap added (point **40.30**, hourly 95% CI **[35.99, 44.80]**) beside
  the 49.2 floor gap; the permutation panel added beside `mi_lollipop`.
  Blocked: 02's generated selection-rule disagreement (metrics.json:50 vs
  :113 and demo_payload.json:226) needs a payload regeneration or a
  restamp — recorded in `OPEN_QUESTIONS.md`. 215/44 tests pass; both charts
  regenerated through project commands and visually inspected.
- **B (13)** — all eight gaps audited: items 2–7 verified already closed
  (copy, generated reports, unit-handling branches, tests, DVC dependency,
  SOTA context, both docs PNGs). Item 1 (stale `dvc.lock`) is an owner
  decision (untouched). Item 8 (thread-matched rerun) is a Part B new run.
  No changes needed. 43 tests pass.
- **C (03 + 04)** — 03: items 1–4 skipped (closed in wave); item 5 fixed
  (the five NAB stages added and the `nab-page-analysis` CLI exposed with
  tests; locking and `_meta` provenance remain owner decisions); item 6
  blocked-owner-decision (VUS-PR/Sub-PCA needs a new run); item 7 fixed
  (the ensemble-vs-IF page-share figure added and embedded, Lyu 2026 linked
  to arxiv.org/abs/2607.11969, the Results Flesch warning cleared). 04:
  items 1–2 and 5 skipped; item 3 fixed (the public DistilBERT 94.39%
  comparison + the ±1.4 pp subset uncertainty added); item 4 fixed (the
  remaining absolute int8 scores replaced with the in-sample
  "int8 − fp32 = +0.0010" wording); item 6 fixed (the full-data confusion
  matrix, scale-ladder and cascade PNG embeds added, plus an offline project
  generator and regression test). 125/94 tests pass; the generated PNGs
  visually inspected.
- **D (01 + 10)** — 10 skipped-closed, 2 fixed, 2 blocked. 01 gap 5: the
  "85→87 of 92; Wilson intervals overlap" note added at story.yaml:103 and
  :253. 01 gap 6: the run-id-heavy lead replaced in story.yaml:2 and
  docs:5, and short Limits/Reproduce sections added at docs:229-244.
  Blocked: 01 gap 1 — the project's own output overlap is closed, but
  `uv run dvc dag` exits 255 on **project 03**'s overlap
  (`reports/figures` in `evaluate` vs `reports/figures/nab_tune_surface.json`
  in `nab_tune`) — recorded in `OPEN_QUESTIONS.md`. 10 gap 3 (the S-learner
  arm) is an owner decision. 189/71 tests pass; the 10 ranking test passed
  five consecutive targeted runs.
- **E (06 + 11)** — 9 skipped-closed, 1 fixed, 1 blocked-handoff. All six
  06 gaps verified closed. 11 gap 4 fixed: the residual "conversion tax"
  claims removed; copy now consistently describes end-to-end load-plus-query
  cells with loading included but not timed separately. 11 gap 3: fixed on
  E/project surfaces and `docs/llms.txt`, but root `README.md:60` still said
  "parity gate" — fixed centrally (A's file). 176/49 tests pass; web 223
  tests pass; the 06 small-case run was not performed (the uncommitted
  numeric claims were already removed).
- **F (07)** — items 1–3, 5, and 6 verified already closed (with current
  file/line and committed-JSON evidence). Item 1's Chronos-2 zero-shot arm
  is a Part B new run (not started). Item 4 (DVC wiring) is blocked pending
  the owner's lock decision (no YAML, lock, `_meta`, or metrics changed).
  No changes needed. 70 tests pass.
- **G (08 + 05)** — 11 skipped-closed, 4 fixed, 0 blocked. 05 gap 3: the
  headline clarified as "cost delta −$434, 95% CI −$508 to −$353" (the new
  short_version is 160 chars). 05 gap 4: verified literature placement added
  after reading both full arXiv HTML papers (Table 17 of 2611.12942 and
  Table VIII of 2607.10260 support the cited numbers). 05 gap 7: the stale
  embedded traces in `reports/report.html` regenerated through
  `ReportBuilder` from committed JSON (now includes contact-everyone, the
  logistic curve/0.450 star, and corrected legends). 05 gap 9: the permitted
  copy-only route chosen (one retained bootstrap against contact-everyone;
  logistic-at-0.5 described as a point-cost comparator without a retained
  interval). 19/69 tests pass.

## Central close-out (Kimi)

- Root `README.md` + `docs/projects/index.md` cells aligned for 01 and 05
  (their groups' short_version edits); root README:60's "parity gate" →
  "post-run parity check" in the 11 Stack cell.
- `storyShort.ts` and `staticRegistry.ts` regenerated through their scripts.
- 04's orphaned `per_class_f1_comparison` caption key removed (the figure
  was replaced by `confusion_matrix_full_data` in the previous wave).

## Gate exit codes

Recorded in `../20261127-grade-review-all/phase-corrections-gates.md` under
a "keep-closing" heading. `stamp_metrics_meta --check` fails as expected on
the changed artifacts (02, 03, 07, 12, 13, 15); the owner restamps after
committing.

## Open questions (recorded, not guessed)

`OPEN_QUESTIONS.md` in this folder:
1. `dvc dag` exits 255 on project 03's output overlap
   (`reports/figures` in `evaluate` vs `nab_tune_surface.json` in `nab_tune`).
2. 02's generated selection-rule disagreement (metrics.json:50 vs :113 and
   demo_payload.json:226) needs a payload regeneration or a restamp.
3. Owner decisions: the S-learner arm (10), the τ refit (04), the Chronos-2
   arm (07), VUS-PR/Sub-PCA (03), the aligned_naive lock (07), the 13 lock,
   and 15's gap_by_slice lock.

## Addendum — final gate run

All script gates exit 0, including `stamp_metrics_meta --check` (all stamped
artifacts valid). Web `npm test` initially failed once under concurrent sweep
load; the immediate re-run passes **771/771** (the same load-sensitive flake
pattern as the previous wave, not a regression). Lint and build exit 0.
