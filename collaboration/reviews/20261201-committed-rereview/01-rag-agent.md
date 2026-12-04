# Working-tree re-review: 01 RAG agent

Date: 2026-12-01
Reviewer: Claude Opus (read-only)
Tree: HEAD `2c23aa20` plus the uncommitted 2026-12-01 cover-issues edits to `projects/01-rag-agent/story.yaml`, `projects/01-rag-agent/README.md` and `docs/projects/01-rag-agent.md`. **The working tree is graded here.** No source, script, DVC or figure file in project 01 differs from HEAD (`git diff --stat HEAD` on `src/`, `scripts/`, `dvc.yaml`, `dvc.lock` and `docs/assets/projects/01-rag-agent/` is empty).
Rubric: `collaboration/reviews/20261127-grade-review-all/RUBRIC.md`.
Prior record: 8.6 (committed-tree re-review, 2026-11-30).

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---:|---|
| Contents | C 8.8 · L 8.9 | **8.8** | The docs page now has a plain-language lead, a Limits section and a Reproduce section, and F1 is defined at first use. One thing holds it down: the new definition calls precision "refusal precision", which is the wrong name for the metric. The README results lines still use precision without the definition. |
| Results | R 8.9 · S 8.6 | **8.7** | The R0→S3 gain is now shown as 85→87 of 92 with overlapping intervals, and the chunk-size token comparison now uses the right files. The headline still rests on one same-family run that did not reproduce, and the R0→S3 gain still has no paired test. |
| Technologies | Q 8.7 · T 8.9 | **8.8** | The README now names the four scripts outside DVC and drops the uncommitted cost-telemetry file. The stale `dvc.lock` and the two writers of `failure_taxonomy.json` are unchanged. |
| Visualizations | V 8.6 | **8.6** | No figure was rebuilt. The ladder labels still collide with the whiskers, the FN bar is still labelled "abstained", the rerun figure has no interval, and the ladder title and docs caption still say "lifts". |

Arithmetic:
- Contents = (8.8 + 8.9) / 2 = 8.85 → 8.8 (midpoint rounded down)
- Results = (8.9 + 8.6) / 2 = 8.75 → 8.7 (midpoint rounded down)
- Technologies = (8.7 + 8.9) / 2 = 8.80
- Visualizations = 8.6
- **Overall = (8.8 + 8.7 + 8.8 + 8.6) / 4 = 34.9 / 4 = 8.725 → 8.7**

Verdict vs prior: **up 0.1** (8.6 → 8.7).

## Prior gaps: status

| Prior gap (2026-11-30) | Status | Evidence |
|---|---|---|
| 1. F1 and precision never defined | **Mostly closed; new wording defect** | story.yaml:170 and docs:85 now define TP 80 / FN 12 / FP 4 / TN 24 with positive class = answerable, which matches `scripts/run_e2e_eval.py:101-114`. Both then call precision "refusal precision". See new gap 1. |
| 2. Docs lacks Limits, Reproduce and plain lead; docs:242 overclaims `dvc repro` | **Closed** | docs:5 lead rewritten; `## Limits` and `## Reproduce` added (docs:229-242); docs:256-257 now says "`dvc repro prepare_corpus`". story.yaml:2 short_version matches docs:5. |
| 3. Stale `dvc.lock`; two writers of `failure_taxonomy.json` | **Open** | `dvc.lock:123` still records `reports/figures` as one directory output; no `evaluate_kimi` lock entry; `dvc.yaml:60-61` still declares `failure_taxonomy.*` under `evaluate_retrieval`. |
| 4. R0→S3 worded as a lift with no paired evidence | **Partly closed** | story.yaml:103 and :253 now add "85→87 of 92; Wilson intervals overlap". The ladder title (`src/rag_agent/figures.py:581`, "lifts") and the docs caption (docs:115, "S3 lifts") are unchanged, and :253 still says "rose". No per-question retrieval rows, so no McNemar. |
| 5. Token rationale cites the wrong comparison | **Closed** | story.yaml:105 now reads 443 vs 1,023 vs 1,928. I checked: `reports/retrieval_sweeps/s1_structure_200__dev_v1.json` mean_context_tokens_top3 442.69, `chunk_400__dev_v1.json` 1023.25, `chunk_800__dev_v1.json` 1928.38. Same split. |
| 6. Figure details (ladder labels, FN "abstained", rerun interval) | **Open** | No figure or `figures.py` change. `figures.py:624` still "FN<br>abstained". |
| 7. README cites uncommitted evidence; scripts not named | **Closed** | README:25 now points to `reports/final_v3_e2e/metrics.json` (`meter` block; it sits at `detail.final_v3.meter`). README:49-51 names all four scripts, and all four exist under `scripts/`. |
| 8. S ceiling (new sealed set, cross-family judge) | **Open, owner decision** | Not graded as a fixable gap. |

## Gaps to 9.0 (ranked)

1. **The new F1 definition gives precision the wrong name.**
   - **Where:** story.yaml:170 ("measures refusal precision") and docs:85 ("precision reflects refusal precision").
   - **What the code computes:** precision = TP / (TP + FP) = 80/84, with answerable as the positive class. FP counts unanswerable rows that were not cleanly refused. So 0.9524 is the share of rows the system did not cleanly refuse that were truly answerable *and* answered with a citation. It goes down when the system fails to refuse an unanswerable question.
   - **Why the name is wrong:** "refusal precision" normally means the precision of the refusal class, TN / (TN + FN) = 24/36 = 0.667. A reader who knows the term gets the wrong number.
   - **Fix:** replace "refusal precision" with something like "how rarely an unanswerable question escaped a clean refusal (4 of 84 positives)". Keep the "not % of shipped answers right" clause. Also add a short pointer at README:9, :16 and :109, where precision 0.952 still appears without the definition. Fix type: copy-only.

2. **The DVC lock and the figure ownership still disagree** (prior gap 3, unchanged).
   - `dvc.lock:123` records `reports/figures` as a directory output, but `dvc.yaml:47-61` lists individual files. The lock has no `evaluate_kimi` entry.
   - `dvc.yaml:61` declares `reports/figures/failure_taxonomy.json` as an `evaluate_retrieval` output, but the committed file is the final_v3 taxonomy written by `scripts/build_final_figures.py`. A `dvc repro evaluate_retrieval` would overwrite it.
   - **Fix:** drop `failure_taxonomy.*` from the `evaluate_retrieval` outs, or rename one file. Then refresh the lock; this is the owner's call because it is a mutation. Fix type: code (small).

3. **Figure details** (prior gap 6, plus what is left of prior gap 4).
   - **(a)** Ladder value labels collide with the error whiskers (`figures.py:531-571`).
   - **(b)** `figures.py:624` labels the FN bar "abstained", but 1 of the 12 FNs is an answered unsupported claim. Relabel it "FN not correct".
   - **(c)** `rerun_comparison` shows no interval. Add Wilson whiskers for 24/28 vs 11/28 refusals.
   - **(d)** The ladder title (`figures.py:581`) and docs caption (docs:115) still say "lifts". Use "0.924 → 0.946 (85→87 of 92)" to match the corrected story copy.
   - Fix type: figure rebuild from committed data.

4. **The R0→S3 gain still has no paired test** (rest of prior gap 4). The copy is now honest about this. A retrieval-only rerun that saves per-question hits (no LLM cost) would allow a McNemar test. Fix type: optional free rerun.

5. **Out of reach without a new run (S ceiling).** The headline is graded by one model family on a set that has been read four times. Fix type: new run (owner decision).

**Expected effect of fixing gaps 1–3:**

| Sub-score | Now | After gaps 1–3 |
|---|---:|---:|
| C | 8.8 | about 9.0 |
| L | 8.9 | about 9.0 |
| Q | 8.7 | about 9.0 |
| V | 8.6 | about 9.0 |

With R 8.9 and S 8.6 unchanged, the overall score would be about 8.9.

## Verified claims (working tree)

- TP 80 / FP 4 / TN 24 / FN 12 and precision 80/84 = 0.9524 match `reports/final_v3_e2e/f1_summary.json` and the logic in `scripts/run_e2e_eval.py:101-125`. The FN breakdown (10 empty, 1 retrieval-miss, 1 unsupported) and "all 4 FP were budget stops" match the prior per-row recount.
- 85/92 = 0.9239 and 87/92 = 0.9457. The Wilson intervals [0.851, 0.963] and [0.879, 0.977] overlap, as the new copy says.
- Chunk-size top-3 context tokens on dev_v1: 442.69 / 1023.25 / 1928.38 (200 / 400 / 800). The story's 443 / 1,023 / 1,928 match.
- The README script names exist: `scripts/run_e2e_eval.py`, `grade_final_v4_rerun.py`, `cross_family_judge.py`, `build_final_figures.py`. `reports/final_v3_e2e/metrics.json` is tracked and has a `detail.final_v3.meter` block.
- The new docs Limits section (593 capped articles, set read four times, one model family, rerun did not reproduce, answer texts not persisted) agrees with story.yaml and the 2026-11-30 verified claims.
- All other headline numbers are unchanged from the 2026-11-30 verified list and still match their committed sources.

## Gate/tests run

| Command (from the repo root) | Exit | Result |
|---|---:|---|
| `uv run pytest projects/01-rag-agent/tests --no-cov -o addopts="" -q` | 0 | 189 passed, 1 skipped |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings |

Ruff and mypy were not rerun because no code changed since the 2026-11-30 run, which passed both.

Read-only checks: `git diff` of the three edited files; `git diff --stat HEAD` on code, DVC and figure paths (empty); Python reads of the sweep JSONs and `final_v3_e2e/metrics.json`.

Not run, as the brief requires: `dvc repro`, `dvc commit`, `seal_read`, hosted or paid calls, benchmarks, training. No repo file was edited except this report.
