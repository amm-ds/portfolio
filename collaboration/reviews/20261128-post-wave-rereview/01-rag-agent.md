# Post-wave re-review: 01 RAG agent (2026-11-29)

Reviewer: Claude Opus (read-only). Scope: the working tree after the wave (uncommitted): `projects/01-rag-agent/`, `docs/projects/01-rag-agent.md`, `story.yaml`. Rubric: `collaboration/reviews/20261127-grade-review-all/RUBRIC.md`.

```
Project: 01-rag-agent, RAG & Agentic AI Assistant
Prior grade (record): 8.6
Sub-scores: C 8.6 · L 8.4 · R 8.8 · Q 8.3 · S 8.0 · T 8.8 · V 8.3
Axes: Contents 8.5 · Results 8.4 · Technologies 8.5 · Visualizations 8.3
Overall: 8.4 (arithmetic shown below)
Verdict vs prior: down 0.2. The wave added the rerun caveat and the comparison
statement. The dvc.yaml overlap is still there, so `dvc dag` fails. This review
also found new copy problems: mixed recall denominators, "calibrated confidence"
and "every trace committed". The figures have clipped subtitles.
```

## Arithmetic

- Contents = mean(8.6, 8.4) = 8.50 → 8.5
- Results = mean(8.8, 8.0) = 8.40 → 8.4
- Technologies = mean(8.3, 8.8) = 8.55 → 8.5 (midpoint rounded down)
- Visualizations = 8.3
- Overall = (8.5 + 8.4 + 8.5 + 8.3) / 4 = 33.7 / 4 = 8.425 → 8.4

## Why each sub-score is below 9.0

- **C 8.6.** The story has every section the rubric asks for. Three things hold the score down:
  - The docs page puts the judge audit and the `final_v4_rerun` paragraph under the heading "Superseded grounding configuration". Those are current results, not superseded ones.
  - The docs page has no Limits section and no Reproduce section.
  - Three passages still describe the v3 behaviour as the general lesson, although the rerun contradicts it: story:20, story:193 and story:203.
- **L 8.4.** The language lint reports 0 errors and no warnings for 01. Four problems hold the score down:
  - The lead line (story:2 / docs:5) is written in internal shorthand: "Cited QA", "final_v3:", "final_v4_rerun".
  - Recall on the 65-question tuning set is reported as 0.831 in some places and as 0.9636→1.000 in others, with no explanation. The two numbers use different denominators: 54/65 counts all questions, 53/55 counts only the answerable ones.
  - "calibrated confidence" (docs:23) is not backed by any committed measurement.
  - "lifted"/"climbed" for R0→S3 describes a difference of 2 questions with overlapping intervals.
- **R 8.8.** All the headline numbers I recomputed match (list below), and the failed rerun is disclosed plainly. Three things hold the score down:
  - The headline F1 still rests on one same-family run that did not reproduce.
  - The final_v3 answer texts were never committed (`reports/cross_family_judge_2026-11-26/summary.json` → `final_v3_regrade.status: blocked`). Even so, story:170 says "every trace committed".
  - The R0→S3 gain is 85→87 of 92 questions. The Wilson intervals overlap ([0.851, 0.963] vs [0.879, 0.977]) and no paired test is reported.
- **Q 8.3.**
  - Results of the checks I ran: 189 passed, 1 skipped; ruff is clean; mypy is clean.
  - `uv run dvc dag` fails with an overlapping-output error: `reports/figures` (`evaluate_retrieval`) contains `reports/figures/kimi_generation_comparison.json` (`evaluate_kimi`).
  - README:43 tells readers to run `uv run dvc repro`, which does not work.
  - The final_v3 E2E pass and the v4 rerun are not DVC stages.
- **S 8.0.**
  - "No published external comparison exists for this custom question set" is true for the numbers.
  - The article never places the method against current published practice. That is the gap. The relevant work: contextual chunk prefixes + BM25 + rerank (Anthropic), small trained fact-checkers in place of an LLM verifier (MiniCheck), and the self-preference bias of same-family judges.
- **T 8.8.** The stack is strong: pydantic-ai schema, provider seam, cost meter, sha-pinned splits, Wilson intervals. The broken DVC graph and the E2E stages outside DVC are what hold it down.
- **V 8.3.** Three problems:
  - The subtitles in `retrieval_ladder.png` and `final_outcome.png` are cut off at the right edge (src/rag_agent/figures.py:583, :661).
  - The data labels in the ladder overlap ("1.0001.0001.000").
  - `final_outcome` repeats the results table, and no figure shows the key v3-vs-v4 reproducibility result.

## Remaining gaps to 9.0 (ranked)

1. **dvc.yaml overlapping outputs.** `projects/01-rag-agent/dvc.yaml:49` and `:62`. Fix: track individual figure files in `evaluate_retrieval` instead of the whole `reports/figures` directory, or move `kimi_generation_comparison.json` out of `reports/figures/`. Then confirm `uv run dvc dag` exits 0. If you are not adding stages for the E2E and rerun passes, say in README:42-43 that they are not DVC stages. Fix type: code (small).
2. **No method-level SOTA comparison.** story.yaml:211, docs:96-97. Fix: replace the single "none exists" line with 2–3 sentences:
   - S3's title prefixes + BM25 + rerank are a light form of Anthropic's Contextual Retrieval (2024-09; top-20 failure 5.7%→1.9% with rerank). This project adds titles only, not LLM-written context.
   - The verifier is an LLM; MiniCheck (EMNLP 2024) reports GPT-4-level grounding accuracy at about 400x lower cost.
   - Same-family judging is a known bias (Wataoka et al. 2024). This is why 0.9091 is an upper bound.

   Fix type: copy-only.
3. **Copy that the rerun contradicts.** Fix type: copy-only.
   - story.yaml:203: "Budget rails turned four refusals into errors". Change to "four in v3, seventeen in the rerun". State that early exit before the budget is now the main open defect.
   - story.yaml:193: the main trade-off is "overly cautious … skipping 10 answerable questions". Add that the rerun's main failure was the opposite: 17 unanswerable rows ran into the budget.
   - story.yaml:20: "keeping unsupported answers down to 1 out of 120". Add "(2 in the rerun)".
4. **Mixed recall@5 denominators.** story.yaml:100 (0.9636→1.000, article-level, 55 answerable) vs story.yaml:105/224 and docs:114 (0.831 = 54/65, unanswerables counted as misses). Fix: name the denominator at each place, for example "0.831 (54/65, all questions)" and "0.964 (53/55 answerable, article-level)". Fix type: copy-only.
5. **Overstatements.** Fix type: copy-only.
   - docs:23: "calibrated confidence". Change to "a self-reported confidence score (not calibrated)".
   - story.yaml:170: "every trace committed under `reports/final_v3_e2e/`". Change to "question-level traces committed; final_v3 answer texts were not persisted, so the run cannot be re-graded".
   - story.yaml:103 and story.yaml:253: after the R0→S3 recall@5 figures, add "(85→87 of 92; Wilson intervals overlap)".
6. **Structure and lead.** Fix type: copy-only.
   - docs:183: the paragraph at docs:195-210 sits under "Superseded grounding configuration". Move it to a new "## Judge audit and replication" heading, and add short "## Limits" and "## Reproduce" sections that link to the README.
   - story.yaml:2 / docs:5: rewrite the lead in plain words, for example "Cited question answering over 593 Wikipedia articles. … A second run on the same 120 questions scored F1 0.8466." Keep the ids out of the lead.
7. **Figures.** src/rag_agent/figures.py:583 and :661. Fix type: new figure from committed data (no new run).
   - Wrap or shorten the subtitles so they fit inside the canvas.
   - Thin the overlapping bar labels in the ladder.
   - Add a small v3-vs-v4_rerun outcome comparison from the committed `f1_summary.json` and `judge_replication.json`: budget stops 4 vs 24, refusals 24/28 vs 11/28.
   - Rebuild the PNGs with `scripts/build_final_figures.py`.

Gaps 3–6 are copy-only and would lift C to about 9.0 and L to 9.0+. Gap 1 would lift Q and T to 9.0. Gap 2 would lift S to about 8.8. Gap 7 would lift V to about 9.0. With all seven fixed, the overall score is about 9.0. S stays below 9.5 until a newly sealed set is graded by a judge from another family; that needs a new run.

## Verified claims (recomputed from committed files)

- F1 0.9091 = 160/176 from tp 80, fp 4, fn 12 (`reports/final_v3_e2e/f1_summary.json`). Precision 0.9524 and recall 0.8696 also match.
- Rerun F1 0.8466 = 160/189 (fp 17) (`final_v4_rerun/judge_replication.json`). Matches.
- Per-question recount of the rerun: unanswerable correct 11/28, unanswerable budget stops 17, total budget-terminated 24. Matches.
- Wilson 95% for 104/120 = [0.7944, 0.9162] and for 30/30 = [0.8865, 1.0]. Both match.
- recall@5 0.9457 (87/92) is in `retrieval_sweeps/s3_structure_hybrid_diverse__final_v3.json`; 0.9239 for R0 is in `retrieval_baseline/final_v3.json`; multi-hop 0.7917→0.8333. Matches.
- Cost: $0.781 + $0.233 = $1.014; adding the judge's $0.444 gives $1.458. Matches.
- Verify funnel: 166/16/150/148/159/7 and mean support 0.9739. Matches.
- `data/golden_final_v4.json` is byte-identical to `golden_final_v3.json` (`cmp`). Matches the copy.
- "Pre-correction labels not committed": checked `owner_sample.json` in HEAD and in git history (c43d3500 unlabelled; 3b7f8c16 equal to the validated labels). Holds.

## Unverified or contradicted

- docs:23 "calibrated confidence": no committed calibration measurement.
- story.yaml:170 "every trace committed": the answer texts are not committed.
- story.yaml:203 and story.yaml:193: the general lesson is contradicted by the rerun.

## SOTA check (searched 2026-11-29)

- Anthropic, Contextual Retrieval, 2024-09: https://www.anthropic.com/engineering/contextual-retrieval. Contextual embeddings + contextual BM25 cut top-20 retrieval failures by 49%; adding reranking cuts them by 67%. Gap: S3 adds title prefixes only, not LLM-generated chunk context. The article does not mention this.
- Tang, Laban, Durrett, MiniCheck, EMNLP 2024: https://arxiv.org/abs/2404.10774. A 770M checker reaches GPT-4-level grounding accuracy at about 400x lower cost. Gap: the verifier here is a hosted LLM at 31% of answer latency, and no small-checker arm was tested. The article does not mention this.
- Wataoka et al., Self-Preference Bias in LLM-as-a-Judge, 2024: https://arxiv.org/abs/2410.21819. Judges favour text that is familiar to them. Gap: the headline is graded by one model family. The article discloses this but cites no source.

## Tests and gates run

- `uv run python scripts/lint_story_language.py`: exit 0. 14 stories, 0 errors, 5 warnings, none for 01.
- `uv run pytest projects/01-rag-agent/tests --no-cov -o addopts=""`: 189 passed, 1 skipped. With the default addopts, the run exits 1 only because of the repo-wide 80% coverage gate on a subset run (77.18%). That is not a project-01 failure.
- `uv run ruff check projects/01-rag-agent`: passed. `uv run mypy projects/01-rag-agent/src`: no issues in 22 files.
- `uv run dvc dag` (read-only): **failed**, overlapping outputs.

## Stop conditions

- I did not run `dvc repro`, `seal_read`, hosted calls or the benchmarks (the brief rules them out).
- I could not check the answer texts for final_v3 because they are not committed.
