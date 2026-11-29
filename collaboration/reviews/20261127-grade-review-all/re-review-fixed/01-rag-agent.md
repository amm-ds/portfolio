# Re-review of the fixed copy: 01 RAG and agentic AI assistant (2026-11-28, read-only)

Prior record: 8.5 (axes 8.70 / 8.15 / 8.35 / 8.8). Re-review overall: **8.6** (up 0.1; 8.65 rounded down). Sub-scores C 9.0 · L 8.9 · R 8.7 · Q 8.6 · S 7.6 · T 8.8 · V 8.8. Axes: Contents 8.95, Results 8.15, Technologies 8.70, Visualizations 8.8. Arithmetic: 34.60 / 4 = 8.65.

## Fix verification
- `story.yaml:178`, 24/28 (v3) vs 11/28 (v4, 17 budget stops) in one sentence: landed. "Hold steady" removed.
- Objectives table row, same caveat (`story.yaml:41`): landed.
- Earlier corrections: all landed. "30/30 after seven audit corrections; pre-correction labels not committed" appears in story `:2, :154, :163, :282`, README, docs, root README, `docs/projects/index.md`, `storyShort.ts`. final_v4 stated as byte-identical to v3 (story `:208`, README, docs `:93-95`). Duplicate R0 bullet removed. MRR@5, Cohen's kappa and Wilson intervals defined (story `:105, :153, :137`). Budget stops separated from empty answers (`:177`). "Proving" softened (`:105, :253`).
- Central fixes: root README:50, `docs/projects/index.md:13`, `storyShort.ts:11` aligned; `gen_story_short --check` current. Roadmap trimmed (`:282, :285`).

## Remaining defects (ranked)
1. Headline still shows F1 0.9091 with no rerun caveat: `story.yaml:2`, root README:50, `docs/projects/index.md:13`, `docs/projects/01-rag-agent.md:5`, `storyShort.ts:11`. The rerun gave 0.8466 and failed the pre-set 0.03 tolerance; disclosed only in Limits (`:209`). Copy fix within the 280-character cap.
2. No comparison with published work in the article; RAGAS appears only as a tool. Copy fix, needs cited sources.
3. `dvc.yaml` output overlap still open: `dvc.yaml:49` (`reports/figures`) and `dvc.yaml:62` (`reports/figures/kimi_generation_comparison.json`). This makes `dvc repro --dry` exit 255 repo-wide and blocks project 15's lock update. Code fix, no new run.
4. `docs/llms.txt:20` says "retrieval recall@5 0.831" (the tuning number, not the 0.946 headline) and omits F1 and the non-reproduction. Copy fix.
5. `docs/index.md:15-19` flagship blurb uses older numbers (faithfulness 0.6209, 17/65 tuning, 44/55 held-out). These check out, but the blurb gives neither the final_v3 F1 nor the refusal non-reproduction. Copy fix.
6. `story.yaml:178` heading "Slice balance did not reproduce" is too broad: in the v4 rerun answerable slices held (single-hop 61/68, multi-hop 19/24); only unanswerable fell to 11/28. Caption at `story.yaml:291` shows v3 only, no pointer to the rerun. Copy fix.
7. Minor: `projects/01-rag-agent/README.md:9` short line differs in wording from `story.yaml:2`; numbers agree.

## Verified (recomputed from committed files)
- `final_v3_e2e/f1_summary.json`: tp 80, fp 4, tn 24, fn 12. Precision 0.9524, recall 0.8696, F1 0.9091. Unanswerable 24/28.
- final_v3 traces: single-hop 60/68, multi-hop 20/24; 10 empty answers, 4 budget stops (all unanswerable), 1 retrieval miss, 1 unsupported claim (16 misses).
- `final_v4_rerun/judge_replication.json`: F1 0.8466; unanswerable 11 correct, 17 budget-terminated; 24 budget stops in total.
- `data/golden_final_v4.json` vs `golden_final_v3.json`: byte-identical (`cmp`).
- `owner_sample_validated.json`: 30/30, Wilson [0.886487, 1.0]; records 7 accepted corrections.
- Held-out: 44/55 correct, 9 of 11 failures at top_rank 1; faithfulness 0.6209.

## Unverified or contradicted
- Contradicted: `docs/llms.txt:20` (0.831 as retrieval headline).
- Overbroad: `story.yaml:178` heading.
- Not recomputed: cost ($0.0084 per query) and latency (16.5 s / 40.5 s).

## SOTA (WebSearch, 2026-11-28; arXiv preprints, peer-review status not checked)
- DeclineCraft (arXiv 2610.28340): RAG abstention benchmark, correct-abstention about 50–59% across BM25, dense and hybrid retrievers. The project's 24/28 is on off-topic unanswerables only, and fell to 11/28 on rerun. No comparison made.
- CRUMQs (arXiv 2510.11956, v3 Jan 2026): most RAG benchmarks rarely test realistic multi-hop or unanswerable queries. Supports the scope caveat; not cited.
- LiveRAG hybrid evaluation (arXiv 2506.22644): reranking cut refusals from 17% to 3.5%, so the abstention effect depends on setup. No external retrieval benchmark (for example BEIR) to place recall@5 0.946.

## Gates run by reviewer
`pytest projects/01-rag-agent/tests --no-cov`: 190 passed. `lint_story_language.py`: exit 0, none for 01. `check_headline_numbers.py`: OK. `gen_story_short --check`: current.

## Not run
No `dvc repro`, `seal_read`, hosted or paid calls; `dvc repro --dry` not rerun (overlap taken from `dvc.yaml` and `OPEN_QUESTIONS.md`). No files edited; no git mutations.
