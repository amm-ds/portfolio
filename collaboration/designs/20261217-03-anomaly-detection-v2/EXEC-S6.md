# Execution Record — S6: Archive v1, Report/Figures, Copy Surfaces, and Full Gates

- **Date:** 2026-12-17
- **Project:** `03-anomaly-detection` (`nab_v2`)
- **Base commit:** `41444706` (after S5 Opus verdict `PROCEED TO S6` in `collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-results.md`)
- **Amendment applied:** `S6-A1` (`04-review-results.md` §5.6) — `SCORING_CORE` kept byte-frozen through S7.

---

## 1. S6-A1 Compliance & `SCORING_CORE` Verification

- **Archived v1 JSON files (`git mv` → `projects/03-anomaly-detection/reports/archive/nab_v1/`):**
  - `nab_metrics.json`, `nab_sweep.json`, `nab_tune.json`, `nab_refinement.json`, `nab_vus_pr.json`, `nab_ensemble_bootstrap.json`, `nab_page_analysis.json`, `nab_official_score.json`, `nab_official_scores.json`
- **Archive record:** `projects/03-anomaly-detection/reports/archive/nab_v1/README.md` documents `protocol_id = nab_v1`, superseding `reports/nab_v2/sealed_verdict.json`, all v1 headline values with archived paths, causality defects RC8–RC10, CLI writer retirement, and the four deferred frozen-code nits.
- **Module constant (not Pydantic field):** `V1_ARCHIVE_SUBDIR: Final[str] = "archive/nab_v1"` added to `src/anomaly_detection/config.py`.
- **Non-core v1 modules re-pointed:** `nab_tune.py`, `nab_refinement.py`, `nab_official.py`, `nab_page_analysis.py`, `cli.py`, and their tests (`test_cli.py`, `test_nab_tune.py`, `test_nab_refinement.py`, `test_nab_official.py`).
- **Frozen core writers untouched:** `nab.py`, `nab_sweep.py`, `nab_vus.py`, `nab_corpus.py`, `nab_stream.py`, `ts_detectors.py`, `paging.py`, `nab_v2_metrics.py`, `nab_v2_select.py`, `nab_v2_sealed.py`, `model.py`, `range_pr.py`, and `params.yaml` have zero edits (`git diff` empty).
- **CLI retirement:** `nab`, `nab-sweep`, and `nab-vus` exit with code `2` and print `"v1 protocol archived (R8): outputs in reports/archive/nab_v1/; writer modules are frozen scoring code"`. Covered by `tests/test_cli.py::test_archived_v1_writer_commands_refuse`.
- **DVC:** All 7 v1 stages (`nab`, `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official`, `nab_page_analysis`, `nab_vus`) re-pointed to `reports/archive/nab_v1/...`, marked `frozen: true`, and committed via `uv run dvc commit -f`. `nab_v2_dev` and `nab_v2_sealed` were not touched.
- **`scoring_core_sha256` check:**
  - Expected: `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c`
  - Observed: `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c` (**MATCH**)
- **Sealed / Phase D read logs untouched:** `sealed_read_log.json` (`1` read) and `tsbad_read_log.json` (`1` read) have zero diffs.

---

## 2. `nab-v2-report` Artifact & Figure Summary

- **Module & tests:** `src/anomaly_detection/nab_v2_report.py` (never imports `nab_corpus`; verified by AST test in `tests/test_nab_v2_report.py`, `4 passed`, `94%` coverage). Imports `nab_vus.paired_series_bootstrap` read-only.
- **Single formatter:** `fmt_num` (`f"{x:.{d}f}"`, real U+2212 `−` minus sign). C0 recall `0.80749999…` formats as **`0.807`** everywhere.
- **Outputs:**
  - `projects/03-anomaly-detection/reports/nab_v2/headline.json`: `copy_label = "mixed"`, `headline_claim_machine = "negative_result"`, `improvement_claim = false`, `sources` sha256 map over all 21 input JSON artifacts, full gate/count/arm/decomposition/sensitivity/per-family/official-v2/phase-d/disclosure/`previous_runs.nab_v1` payload.
  - Post-hoc paired bootstrap (2,000 draws, seed 42, from `sealed_scores.json`):
    - `C0+P − C0`: `ΔF +0.213 [+0.132, +0.293]`, `Δrecall −0.211 [−0.328, −0.106]`, `Δprecision +0.257 [+0.171, +0.349]`, `ΔFP/wk −3.04 [−3.49, −2.56]` (paging share of ΔF: `82%`).
    - `Champion − C0+P`: `ΔF +0.045 [−0.037, +0.125]`, `Δrecall +0.049 [−0.065, +0.171]`, `Δprecision +0.053 [−0.043, +0.143]`, `ΔFP/wk +0.26 [−0.02, +0.58]`.
  - `projects/03-anomaly-detection/reports/figures/nab_v2_gates.json`: two-panel forest plot (G2/G4/G5 left with dashed `−0.05` and `−0.02` margin lines; G3 right; pass/fail colours; axis titles present).
  - `projects/03-anomaly-detection/reports/figures/nab_v2_pages_by_family.json`: grouped stacked bars across 7 families for C0, C0+P, and Champion (inside vs outside labelled windows; y-axis title `"Pages on sealed series"`).

---

## 3. Truth Ledger (Guide §10.2 — Dispositions for Every v1 Token)

| v1 token / claim | Disposition | Home in v2 |
|---|---|---|
| `short_version` ("1,609 alerts … 80 pages … 66 pages to 35 at equal recall (0.604) … 51.45") | Retired from `short_version`, root `README.md`, `docs/projects/index.md`, `docs/projects/03-anomaly-detection.md` blockquote, `storyShort.ts`, and `cardCopy.ts` | Replaced verbatim with 278-char v2 `short_version` (`04-review-results.md` §5.4.1); v1 numbers kept in Development history |
| `1,609 → 258 → 80` pages; `66 → 35` at `0.604`; range-F1 `0.388 → 0.533` (`+0.146 [+0.009, +0.291]`); `19/35` outside | Retired from `background`, `training`, `results` | Moved to `story.yaml` `## Exact numbers → ### Development history: v1 protocol (archived, not comparable)` (28/28 `conclusions` v1 rows preserved, including 18/18 from HEAD `## Exact numbers`; main-section v1 rows retired per §5.4.1) and `docs/projects/03-anomaly-detection.md` `## Development history` (11/11 v1 table/PNG lines byte-identical), and `README.md` Development history |
| `0.527` range precision (`[0.230, 0.811]`), `0.527` pointwise PR-AUC, random `0.082` / recall `0.885`, range-PR area `0.804` | Retired from main thread | Kept in Development history; guarded by `_m03` in `scripts/check_headline_numbers.py` pointing at `reports/archive/nab_v1/nab_metrics.json` |
| Official NAB v1 `51.45 / 49.81 / 62.46` (9 partial series, test-span thresholds) | Superseded by official NAB v2 variant (a) `48.46 / 40.13 / 52.70` | Kept in Development history with "9 partial series, test-span thresholds" caveat; guarded by `_m03_nab_official` at archive path |
| v1 VUS-PR `0.575 / 0.559 / 0.363`, `+0.212 [+0.162, +0.257]`, `+0.016 [−0.031, +0.054]` | Retired from main thread | Kept in Development history with archive path `reports/archive/nab_v1/nab_vus_pr.json` |
| v1 tuning & refinement ledger (`66 → 33`, `+0.081`, fusion `14/17`, calibration `2,546`) | Kept as true v1 negative results | Moved to Development history |
| Lesson "Average ranks, not raw scores … halved paged volume" | Retired as a lesson | Replaced in `## What I would reuse` with honest RC8 lesson ("Never rank against the batch being scored") |
| Lesson "Enforce alert budgets as hard page caps" | Kept & strengthened with v2 evidence | `C0` under causal paging: F `0.207 → 0.420`, false pages `3.80 → 0.76`/week |
| Lesson "Pair every recall claim with a random detector" | Kept & updated with v2 G6 | Champion `0.434` vs random band p97.5 `0.179` |
| Synthetic track (`0.1355`, `0.9999`) & NSL-KDD (`56.9%`, `0.8877 / 0.8979`) | Unchanged plumbing probes | Compact `[[CONTROL]]` bullet in `data`; exact numbers in Development history |
| Limit "No external comparison" | Replaced | Replaced with Phase D `TSB-AD-U-Eva` result (`0.3335` vs `0.3748`, `Δ −0.041 [−0.066, −0.016]`) and §4.3 caveat |
| Limit "Detector chosen on test spans" | Replaced | Replaced with 12 DEV / 46 SEALED single-read protocol + `R-S3-1` pre-sealed revision disclosure |
| `0.808` for C0 recall | Never used for C0 | C0 recall prints as `0.807` everywhere (`0.808` appears only for `B-IF` recall `0.8083`) |
| `auto-03-anomaly-detection-{1,2,3}` fences | Dropped from `story.yaml` | Stale v1 fences removed; `03-detection-pipeline` rewritten in `detectionPipeline.ts` for v2 |

---

## 4. R11 External Citations (Fetched & Re-verified 2026-12-17)

1. **TSB-AD-U Leaderboard:**
   - Parent page: `https://thedatumorg.github.io/TSB-AD/` (fetched `2026-12-17`; displays `"Last updated: October 20, 2026"`).
   - Table iframe: `https://thedatumorg.github.io/TSB-AD/static/leaderboard/TSB-AD-U.html` (fetched `2026-12-17`): Sub-PCA `0.42`, KShapeAD `0.40`, MatrixProfile `0.35`, IForest `0.30`, Sub-LOF `0.25`, Sub-OCSVM `0.23`, Sub-IForest `0.22`, LOF `0.17`.
   - Caveat used verbatim in public copy (§4.3): *"The published TSB-AD-U leaderboard ranks methods by average VUS-PR over the benchmark's evaluation set, which includes 23 NAB files that this check excludes, and its methods are configured for that benchmark. This check runs two NAB-selected streaming detectors, frozen and unchanged, on the 327 non-NAB files. The comparison is indicative only, not a leaderboard entry."*
2. **NAB Official Scoreboard README:**
   - Source: `https://github.com/numenta/NAB/blob/ea702d75cc2258d9d7dd35ca8e5e2539d71f3140/README.md` (fetched `2026-12-17`).
   - Main Scoreboard table rows cited as context only: ARTime `74.9 / 65.1 / 80.4`, Numenta HTM (NuPIC 1.0, across random seeds) `70.5–69.7 / 62.6–61.7 / 75.2–74.2`, Random Cut Forest `51.7 / 38.4 / 59.7`, Twitter ADVec `47.1 / 33.6 / 53.5`. (`70.1 / 63.1 / 74.3` is NuPIC v0.5.6 under Additional Scores and is not cited as the main row.)

---

## 5. Deferred, Not Fixed (Frozen Code — `04-review-results.md` §5.5)

All four non-blocking S3 nits remain deliberately untouched to preserve byte-identical `SCORING_CORE` and frozen-stage dependencies through S7:

1. `src/anomaly_detection/nab_stream.py:21` — stale `"strictly increasing"` docstring comment (in `SCORING_CORE`).
2. `src/anomaly_detection/nab_v2_sealed.py:184` — `g0.pass` checked by truthiness (dependency of frozen `nab_v2_sealed` stage; read already consumed and guarded by read-log).
3. `dvc.yaml` (`nab_v2_dev` deps) — `nab_sweep.py` omitted from frozen `nab_v2_dev` deps (frozen stage unchanged; `nab_sweep.py` itself is byte-frozen under S6-A1).
4. `src/anomaly_detection/nab_v2_select.py` — `grouped_cv` 0/0 branch when a fold has zero admissible configs (in `SCORING_CORE`; did not occur: `n_admissible` was 35–47 across all 4 folds).

---

## 6. Containment-Row & Web Card Deviation Note (§5.4.10)

- **`docs/projects/index.md` line 15 (`<br>Pinned:` tail):** Rewritten from the v1 claim ("16 of 17 … 1,609 alerts … 80 → 46") to *"Pinned: one guarded read of 46 sealed NAB series; range-F1 and false-page gates pass, recall and VUS-PR non-inferiority fail; external TSB-AD-U check favours the earlier detector."* This intentionally deviates from guide §8.9 ("keep the tail") as required by `04-review-results.md` §5.4.10 for truth-in-copy.
- **`apps/showcase-web/src/lib/cardCopy.ts` (`03-anomaly-detection`):** Updated `CARD_DOES`, `CARD_ACHIEVES`, and `CARD_TAGS` from v1 ("16 of 17 … 1,609 raw alerts … 80 pages") to the v2 mixed-outcome summary so the Projects Index cards match `short_version`.
- **`README.md` (root) line 52:** Replaced `short_version` text only; kept `<br>Stack:` tail intact. Existing `anomaly-timelines.png` kept as-is per §5.4.9.

---

## 7. §7.3 Verification Gate Outputs

| Gate | Command | Result |
|---|---|---|
| Story short generator | `uv run python scripts/gen_story_short.py --check` | `story short map is current` (exit 0) |
| Static registry generator | `uv run python scripts/gen_static_registry.py --check` | `static registry is current` (exit 0) |
| Route manifest generator | `uv run python scripts/gen_route_manifest.py --check` | `route manifest is current (28 routes)` (exit 0) |
| Short copy single-source | `uv run python scripts/check_short_copy.py --check` | `short copy is single-sourced (42 surfaces across 14 stories)` (exit 0) |
| Diagram fences | `uv run python scripts/check_diagram_fences.py` | `45 fences, 77 registered specs, 0 unresolved` (exit 0) |
| Demo contract | `uv run python scripts/check_demo_contract.py` | `demo-contract: OK` (exit 0) |
| Headline numbers | `uv run python scripts/check_headline_numbers.py --check` | `29 claims checked, 0 finding(s) — OK (no unknown drift)` (exit 0) |
| Docs lint | `uv run python scripts/check_docs.py` | `check-docs: OK` (exit 0) |
| Figure axes | `uv run python scripts/check_figure_axes.py` | `figure-axes: OK (166 figures; 0 warnings on project 03)` (exit 0) |
| Story language lint | `uv run python scripts/lint_story_language.py` | `03-anomaly-detection`: **0 errors**, 2 advisory numeric-density warnings (`background` 7.7, `results` 12.3 — headline precision paragraphs only) (exit 0) |
| MkDocs strict build | `uv run mkdocs build --strict` | `Documentation built in 1.54 seconds` (exit 0) |
| Ruff lint & format | `uv run ruff check . && uv run ruff format --check .` | `All checks passed! 1314 files already formatted` (exit 0) |
| Mypy strict | `uv run mypy --exclude '/data/' libs projects apps` | `Success: no issues found in 325 source files` (exit 0) |
| Project 03 pytest | `cd projects/03-anomaly-detection && nice -n 10 uv run pytest -q -rs` | **`423 passed, 0 skipped, 0 failed`** (`77.72%` coverage >= 60% floor) (exit 0) |
| Core & API pytest | `uv run pytest -q --no-cov libs/portfolio-core apps/showcase-api` | **100% passed** (exit 0) |
| `scoring_core_sha256` | `scoring_core_sha256(PROJECT_ROOT, get_config())` | `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c` (**unchanged**) |
| DVC status (scoped to 03) | `cd projects/03-anomaly-detection && uv run dvc status dvc.yaml` | Zero changed outputs on all 7 archived v1 stages and both frozen v2 stages (`nab_v2_dev`, `nab_v2_sealed`) (exit 0) |
| Web tests + lint + build | `cd apps/showcase-web && npx vitest run --maxWorkers=2 && npm run lint && npm run build` | **`56/56` test files, `772/772` tests passed** (incl. `188/188` `diagramSpecs.test.ts`), `eslint src` clean, `✓ built in 32.98s` (exit 0) |
| Byte-identical v1 row check | Python diff against `HEAD` | `docs/projects/03-anomaly-detection.md`: `11/11` v1 table/PNG lines preserved; `story.yaml`: `28/28` `conclusions` v1 rows preserved (`18/18` from HEAD `## Exact numbers`; main-section v1 rows retired per §5.4.1) |

*(Note: Running `scripts/tests` shows two pre-existing unrelated failures in other projects: `test_check_headline_numbers.py::test_m02_pinned_and_origin_range_verify_against_real_repo` and `test_no_meta_subscript.py` flagging `projects/14-llm-finetuning/src/llm_finetuning/evaluate.py:197`. Zero Project 03 or shared-package tests fail.)*

---

## 8. S7 Fix-Round Addendum (Copy-Only Resolution of `04-review-closure.md`)

All findings from `collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-closure.md` were resolved with copy-only edits (zero code, artifact, `headline.json`, DVC, or `SCORING_CORE` changes):

- **B-1 (`story.yaml` Phase D per-dataset table):** Replaced all 22 rows programmatically from `reports/nab_v2/headline.json → phase_d.per_dataset` (fixing Stock, TAO, SWaT, UCR, SVDB, TODS, WSD, YAHOO; `sum(n) = 327`, verified 22/22 rows programmatically).
- **B-2 (`story.yaml` Official NAB variant (b) table):** Fixed C0 (`35.04 / 17.55 / 45.77`) and B-SN (`43.21 / 29.02 / 49.97`) from `reports/nab_v2/headline.json → nab_official_v2.b` (verified 4/4 rows programmatically).
- **M-1 (`story.yaml` C2b disclosure in Training and Protocol):** Replaced `"flat scores"` / `"invariant across DEV"` with the artifact-supported finding from `04-review-dev.md` §2.4 (z-normalised discords ignore amplitude and offset, reaching best DEV range-F1 `0.125` and lowest VUS-PR `0.155–0.167`).
- **M-2 (`story.yaml` CUSUM bullet in Training):** Replaced unsupported per-family miss claim with `dev_selection.json` facts (`c3_cusum_k05` F `0.390` / VUS `0.282`, `c3_cusum_k10` F `0.423` / VUS `0.295`, both below the `0.321` VUS admissibility floor).
- **m-1 (`story.yaml` Training family list):** Added causal rank ensembles to the four-family list.
- **m-2 (`apps/showcase-web/src/diagrams/detectionPipeline.ts` header):** Updated comment header to cite both `reports/nab_v2/headline.json (results)` and `manifests/nab_v2_split.json (split counts, probation, refit rule)`.
- **m-3 (`projects/03-anomaly-detection/reports/archive/nab_v1/README.md`):** Relabelled the `1,609 → 258 → 80` row to `IsolationForest + rolling_residual` and formatted paired Δ range-F1 as `+0.146`.
- **m-4 (`story.yaml` Protocol example sources):** Cited `01-design-brief.md` §1 for `TravelTime_387` (`909` of `2,499` intervals) and `04-review-dev.md` §1.3 for the `2014-03-09 03:00` 12-row duplicate block.
- **m-5 (`EXEC-S6.md` §3 and §7):** Corrected preserved v1 row counts to `28/28` (`story.yaml` `conclusions`, `18/18` in HEAD `## Exact numbers`) and `11/11` (`docs/projects/03-anomaly-detection.md`).
- **n-1 & n-2 (`story.yaml`):** Made the `paging.py` `L209-L220` excerpt verbatim and tightened the pre-sealed forecast wording in `## What I would reuse`.

**Re-run gates after S7 fixes:**
- Programmatic table verification vs `headline.json`: `22/22` Phase D rows (`sum(n) = 327`) + `4/4` official NAB (a)/(b) rows exact match.
- `gen_story_short.py --check`, `gen_static_registry.py --check`, `gen_route_manifest.py --check`: all current (exit 0).
- `check_short_copy.py --check`, `check_diagram_fences.py`, `check_headline_numbers.py --check`, `check_docs.py`: all OK (exit 0).
- `lint_story_language.py`: exit 0 (`03-anomaly-detection`: 0 errors, 3 advisory numeric-density warnings: `background` 7.7, `training` 5.6 after M-1/M-2 exact DEV values, `results` 12.3).
- `scoring_core_sha256`: `60eeb85028b00173097dbebd3bf0b45aea43b0a59054cc04bc9c541c5789565c` (unchanged).
- `npx vitest run --maxWorkers=2 src/__tests__/diagramSpecs.test.ts`: `188/188` passed (exit 0).

**Final m-6 closure step (per `04-review-closure.md` S7 Re-check):**
- Changed `F 0.493` → `F 0.492` on `projects/03-anomaly-detection/story.yaml:307` (`c1if_k5` DEV range-F1 = `0.49249…`). No other file was modified.
- `grep -n "0\.493" projects/03-anomaly-detection/story.yaml`: `0` matches (`0.493 absent from story.yaml OK`).
- `uv run python scripts/check_headline_numbers.py --check`: `29 claims checked, 0 finding(s) — OK (no unknown drift)` (exit 0).
- `uv run python scripts/lint_story_language.py`: exit 0 (`03-anomaly-detection`: 0 errors, same 3 advisory numeric-density warnings: `background` 7.7, `training` 5.6, `results` 12.3).
- **S7 Closure Status:** **`closed and verified`**.
