# Committed-tree re-review: 01 RAG agent

Date: 2026-11-30
Reviewer: Claude Opus (read-only)
Tree: HEAD `2c23aa20`. I read `story.yaml` and `docs/projects/01-rag-agent.md` with `git show HEAD:`. The working tree has uncommitted edits to both files. Those edits are the lead rewrite, the docs Limits and Reproduce sections, and the "85→87 of 92; Wilson intervals overlap" note. **They are not graded here.**
Rubric: `collaboration/reviews/20261127-grade-review-all/RUBRIC.md`.
Prior record: 8.4 (post-wave re-review, 2026-11-29, graded on the working tree).

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---:|---|
| Contents | C 8.7 · L 8.5 | **8.6** | The story is complete and the rerun is disclosed throughout. Two things hold it down. The docs page still has no Limits or Reproduce section and its lead is in internal shorthand. The headline F1 and precision are never defined. |
| Results | R 8.8 · S 8.6 | **8.7** | Every headline number I recomputed matches the committed JSON. The method-level SOTA comparison is now committed. Two things hold it down. The headline still rests on one same-family run that did not reproduce. The R0→S3 gain has no paired test, and the per-question rows needed for one are not committed. |
| Technologies | Q 8.6 · T 8.9 | **8.7** | Tests, ruff and mypy pass, and project 01's own output overlap is fixed. Three things hold it down. `dvc.lock` is out of date relative to `dvc.yaml`. `failure_taxonomy.json` has two writers. The README cites an evidence file that is not committed. |
| Visualizations | V 8.6 | **8.6** | The v3-vs-rerun figure has been added and the subtitles are no longer clipped. Three things hold it down. The ladder's value labels still collide with the error whiskers. The `final_outcome` FN bar is labelled "abstained" although 1 of the 12 rows answered. The rerun figure shows no uncertainty. |

Arithmetic:
- Contents = (8.7 + 8.5) / 2 = 8.60
- Results = (8.8 + 8.6) / 2 = 8.70
- Technologies = (8.6 + 8.9) / 2 = 8.75 → 8.7 (midpoint rounded down)
- Visualizations = 8.6
- **Overall = (8.6 + 8.7 + 8.7 + 8.6) / 4 = 34.6 / 4 = 8.65 → 8.6** (midpoint rounded down)

Verdict vs prior: **up 0.2** (8.4 → 8.6). Commit 591a1e4f closed several prior gaps:
- the SOTA comparison (story:211, docs:98-108)
- the copy the rerun contradicted (story:20, :193, :203)
- "calibrated confidence" (docs:23)
- "every trace committed" (story:170)
- the judge-audit heading (docs:211)
- project 01's own DVC overlap
- the rerun figure

Prior gaps 5 and 6 were fixed only in the working tree, so they still count against the committed tree.

## Gaps to 9.0 (ranked)

1. **The headline F1 and precision are never defined, so the precision figure is easy to misread.**
   - **Where:** story.yaml:170, :186 and :292; docs:85; README:9.
   - **What the code does:** `scripts/run_e2e_eval.py:101-114` treats "answerable" as the positive class.
     - FN = any answerable row not answered correctly. The one unsupported-claim *answer* is therefore an FN, not an FP.
     - FP = any unanswerable row not cleanly refused. All 4 v3 FPs are budget stops that shipped no answer.
   - **Why it misleads:** "precision 0.9524" next to "one unsupported answer" reads as "95% of shipped answers were right". The metric does not measure that.
   - **Fix:** add one sentence that defines TP, FP and FN at the first use of F1 (story:16 or :170, docs:85). Fix type: copy-only.

2. **The docs page in HEAD still lacks a Limits section, a Reproduce section and a plain-language lead.**
   - **Where:** docs:5 and story.yaml:2 still read "Cited QA … final_v3: … final_v4_rerun …". docs:229 goes straight from the judge audit to "## Links".
   - **Also:** docs:242 says article selection is "reproducible via `dvc repro`", but README:47-49 says no single `dvc repro` covers the reported pipeline.
   - **Status:** the working-tree diff already fixes this. Commit it, and soften docs:242 to "corpus preparation via `dvc repro prepare_corpus`". Fix type: copy-only (already drafted).

3. **The DVC lock and the figure ownership disagree.**
   - **Stale lock:** `dvc.lock:122-126` records `reports/figures` as a directory output of `evaluate_retrieval` (14 files), but `dvc.yaml:47-61` now lists individual files. The lock also has no `evaluate_kimi` entry (`dvc.yaml:66-77`).
   - **Two writers for one file:**
     - `dvc.yaml:61` declares `reports/figures/failure_taxonomy.json` as an `evaluate_retrieval` output, written by `src/rag_agent/evaluate.py:1318` from the tuning-pass traces.
     - The committed file is the final_v3 taxonomy (104/10/4/1/1), written by `scripts/build_final_figures.py:76-84`.
     - A `dvc repro evaluate_retrieval` would overwrite the story's figure with the 65-question taxonomy.
   - **Fix:** drop `failure_taxonomy.*` from the `evaluate_retrieval` outs, or rename one of the two files. Then refresh the lock with `dvc commit` or a cache-only update; this is the owner's call because it is a mutation. Fix type: code (small).

4. **R0→S3 retrieval gain is worded as a lift, with no paired evidence.**
   - **Where:** story.yaml:103 ("climbed"), story.yaml:253 ("rose") and the ladder title (`src/rag_agent/figures.py:581`, "lifts").
   - **Size of the gain:** 85→87 of 92 questions. The Wilson intervals overlap: [0.851, 0.963] and [0.879, 0.977], which I recomputed.
   - **Why no paired test:** neither `reports/retrieval_baseline/final_v3.json` nor `…/s3_structure_hybrid_diverse__final_v3.json` has per-question rows, so McNemar cannot be computed from committed files.
   - **Fix:** commit the working-tree note, and change "lifts" to "0.924 → 0.946 (2 questions)" in the figure title. A paired test needs a retrieval-only rerun (no LLM cost) that persists per-question hits. Fix type: copy-only, plus an optional free rerun.

5. **The token-count rationale for 200-token chunks cites the wrong comparison.**
   - **Claim:** story.yaml:105 says "200 tokens won by keeping top-3 prompts compact (`443` mean tokens vs `748` at top 5)".
   - **Where 443 and 748 come from:** they are S3 on final_v3, top-3 vs top-5 (`s3_structure_hybrid_diverse__final_v3.json`). They are not a chunk-size comparison.
   - **The right figures:** the chunk-size evidence is `chunk_400__dev_v1.json` (1023 top-3 tokens) and `chunk_800__dev_v1.json` (1928), against about 443 for 200 tokens.
   - **Fix:** use the 200/400/800 top-3 token counts. Fix type: copy-only.

6. **Figure details.**
   - **(a) Ladder labels.** Labels sit on top of the error whiskers ("0.9¦46", "0.9¦24" and "0.982" are struck through in `docs/assets/projects/01-rag-agent/retrieval_ladder.png`; `figures.py:531-571`). Fix: offset the labels or put them inside the bars.
   - **(b) final_outcome FN label.** The FN bar is labelled "FN abstained" (`figures.py:624`), but 1 of the 12 FNs is an answered unsupported claim (traces: 10 empty, 1 retrieval-miss, 1 unsupported, not abstained). Fix: relabel it "FN not correct".
   - **(c) rerun_comparison.** The figure shows F1 with no interval. Fix: add Wilson whiskers for 24/28 vs 11/28 refusals, using committed counts.
   - Fix type: figure rebuild from committed data.

7. **The README cites an evidence file that is not committed.**
   - **Where:** README:25 lists `reports/cost_telemetry.json` as evidence. The file is gitignored and not in HEAD.
   - **Also:** README:47-49 says the E2E and rerun passes "use the committed scripts under `scripts/`" but names none of them (`run_e2e_eval.py`, `grade_final_v4_rerun.py`, `cross_family_judge.py`, `build_final_figures.py`).
   - **Fix:** name the scripts and either drop the cost-telemetry reference or point it to `final_v3_e2e/metrics.json → meter`. Fix type: copy-only.

8. **Out of reach without a new run (S ceiling).** The headline is graded by one model family on a set that has been read four times. Getting S above about 9.0 needs a newly sealed set graded by a stronger judge from another model family. Fix type: new run (owner decision).

**Expected effect of fixing gaps 1–7:**

| Sub-score | Now | After gaps 1–7 |
|---|---:|---:|
| C | 8.7 | about 9.0 |
| L | 8.5 | about 9.0 |
| Q | 8.6 | about 9.0 |
| S | 8.6 | about 8.8 |
| V | 8.6 | about 9.0 |

That would put the overall score at about 8.9–9.0.

## Verified claims (recomputed from committed files)

**Headline F1 and accuracy**
- F1 0.9091 = 160/176 (tp 80, fp 4, tn 24, fn 12). Precision 0.9524 and recall 0.8696 also match. Source: `reports/final_v3_e2e/f1_summary.json`.
- Accuracy 104/120, Wilson 95% [0.7944, 0.9162]. I recomputed this and it matches.
- Outcome counts 104/10/4/1/1 match. I re-derived them per row from `final_v3_e2e/question_traces_heldout.json`; FN = 10 empty + 1 retrieval-miss + 1 unsupported.

**Rerun and judge checks**
- Rerun F1 0.8466 (fp 17, tn 11). Per-question recount: abstain-correct 11, abstain-budget 17, answer-budget 7, so 24 budget stops in total. Unsupported answers: 2. Source: `reports/final_v4_rerun/judge_replication.json`.
- Cross-family judge:
  - 28/30 matches with the owner labels. Source: `cross_family_judge_2026-11-26/summary.json`.
  - 141/147 = 95.9% agreement with the committed claim labels, kappa 0.9182. Same source.
  - Weak-3B read: F1 0.6626, agreement 78.3%, kappa 0.547 overall and 0.092 on answered questions. Source: `final_v4_rerun/agreement.json`.
- Judge agreement 30/30, Wilson [0.8865, 1.0]. I recomputed this and it matches.

**Retrieval**
- S3 recall@5 0.9457 (87/92). Same file: all-articles@5 0.8804, multi-hop recall 0.8333, gold-chunk coverage 0.8859, article coverage 0.9348. These match story:178's 88.6% and 93.5%.
- R0 recall@5 0.9239 and multi-hop 0.7917. Source: `retrieval_baseline/final_v3.json`.

**Faithfulness, verify loop, cost and latency** (all from `final_v3_e2e/metrics.json`)
- Faithfulness 0.8717 [0.8092, 0.9304].
- Verify funnel 166/16/150/148/159/7, mean support 0.9739, retention 0.9578.
- Verify latency 6.242 s, 31% of answer latency.
- p50 16.47 s, p95 40.47 s.
- Cost: agent $0.781 + verify $0.233 = $1.014, which is $0.0084/query. Adding the judge's $0.444 gives $1.458, which is $0.0121/query.
- Cached agent reads: 724,736 / 983,908 = 73.7%, which rounds to the story's 74%.

**Figures match their data**
- The rerun_comparison figure JSON matches its sources: 0.9091/0.8466, 4/24, 24/28 vs 11/28.

**Contradicted or unsupported**
- story:105, 443 vs 748 tokens: wrong comparison (gap 5).
- figures.py:624, "FN abstained": inaccurate for 1 row (gap 6b).
- README:25, `cost_telemetry.json`: not committed (gap 7).

## Gate/tests run

| Command (from the repo root unless noted) | Exit | Result |
|---|---:|---|
| `uv run pytest projects/01-rag-agent/tests --no-cov -o addopts="" -q` | 0 | 189 passed, 1 skipped |
| `uv run pytest tests --no-cov -o addopts="" -q` (in `projects/01-rag-agent`) | 0 | same |
| `uv run ruff check projects/01-rag-agent` | 0 | clean |
| `uv run mypy projects/01-rag-agent/src` | 0 | no issues in 22 files |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. This ran on the working-tree story. The HEAD story differs only in 3 lines. |
| `uv run dvc dag` (in `projects/01-rag-agent`) | error | DVC printed an ERROR; the shell reported 0 because of the pipe. The overlap is now **project 04's** (`reports/figures` vs `llm_cascade_comparison.json`), which is excluded. Project 01's own overlap is gone (`dvc.yaml:47-61` lists individual files). |

Read-only checks: python recomputation of the Wilson intervals, the per-question verdict counts and the lock-vs-file md5 values, and a visual inspection of `retrieval_ladder.png`, `rerun_comparison.png` and `final_outcome.png`.

Not run, as the brief requires: `dvc repro`, `seal_read`, hosted or paid calls, benchmarks. No repo file was edited except this report.
