# Re-review of the fixed copy: 09 agentic workflows (2026-11-28, read-only)

Prior record: 9.0. Re-review overall: **9.0** (exact, no rounding). Sub-scores C 9.2 · L 9.1 · R 9.1 · Q 9.2 · S 8.4 · T 9.2 · V 8.9. Axes: Contents 9.15, Results 8.75, Technologies 9.20, Visualizations 8.90. Arithmetic: 36.00 / 4 = 9.0.

## Fix verification
1. Hosted held-out count corrected to 10 (10 hosted + 2 local): landed (`docs/projects/09-agentic-workflows.md:181`, `projects/09-agentic-workflows/README.md:105`). `metrics.json` h01–h10 run 8.996–40.881 s. Local h11–h19: seven over 60 s (67.1–1,430.9 s), two pass; 12/19.
2. "Repeat stability" renamed "Held-out live repeats (2026-11-26)": landed. The 2026-10-29 section had no committed records and is removed from docs, README and three `story.yaml` bullets. Broken anchor replaced with plain text (docs:111).
3. Repeated headline paragraphs removed from docs opening: landed (docs:7).
4. `short_version` records that h08's deadline miss also failed the refusal grader: landed, 280 characters, identical across `story.yaml:2`, docs:7, root README, `docs/projects/index.md`, `storyShort.ts:19`. True in run 1 (latency 60.016 s; refusal should_fail 0.833).

## Remaining defects
1. `docs/index.md:29` and `docs/llms.txt:28` call the held-out set "sealed". It was expanded on 2026-10-30 and rerun live six times. `docs/index.md:27–32` omits the 12/19 latency result and the live repeats. Copy fix.
2. No single-prompt or plain tool-calling baseline, so the article cannot show what Plan→Execute→Critique adds. New run.
3. pass^5 = 17/19 is not placed against τ-bench's pass^k. Tasks are synthetic, single-turn and easier; say so (`story.yaml:296–301`, docs:141–152). Copy fix.
4. `docs/projects/09-agentic-workflows.md:111` has nested parentheses and is plain text. Minor copy fix.
5. Every live grading file carries `run_label` "legacy recorded run — each task executed once", which misdescribes them. Grader should take a label argument. Small code change.

## Verified (recomputed)
- Tuning suite: success 1.0, tool selection 1.0 (15/15); $0.0087559 per task, $0.131 suite.
- Legacy held-out: answers 13/13, refusals 5/6, step budget 18/19, latency budget 12/19; Wilson answer interval [0.7719, 1.0].
- 2026-11-19 live confirmation: 13/13 answers, 6/6 refusals, 19/19 step and latency budgets, $0.094.
- Repeats from `per_task`: pass^5 = 17/19 (h01, h08 failing), pass@5 = 19/19; h08's misses (runs 1, 5) and h01's step miss (run 1); 28/30 probe runs, 94/95 and 93/95 task runs; p50/p95 8.9/37.5 s; total $0.392.
- Figure data: h01 4/5, h08 3/5.
- 107 tests, matching docs:255.

## SOTA (2026-11-28)
- τ-bench (Yao et al., ICLR 2025; arXiv 2406.12045) defines pass^k; gpt-4o under 50% on tasks and under 25% at pass^8 on multi-turn policy tasks. The project's 17/19 is on easier synthetic single-turn tasks; not compared.
- ReliabilityBench (arXiv 2601.06112) adds perturbation and fault injection; the project runs identical repeats only and does not say so.

## Gates run by reviewer
`pytest` in project 09: 107 passed, 1 warning. `lint_story_language.py`: exit 0, none for 09.

## Not run
No live runs, `dvc repro`, benchmarks, or hosted calls. Figures checked from JSON, not rendered. No files edited; nothing committed.
