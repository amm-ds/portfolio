# Post-wave re-review: 09 agentic workflows (2026-11-29, read-only)

Project: 09-agentic-workflows, Agentic AI Workflows
Prior grade (record): 9.0 (fixed-copy re-review 2026-11-28: 9.0)
Tree reviewed: working tree on `main` at `afe67bc8`, post-wave changes uncommitted (`README.md`, `story.yaml`, `docs/projects/09-agentic-workflows.md`).

Sub-scores: C 9.2 · L 9.0 · R 9.1 · Q 9.1 · S 8.6 · T 9.2 · V 8.9
Axes: Contents 9.10 · Results 8.85 · Technologies 9.15 · Visualizations 8.90
Overall: **9.0** ((9.10 + 8.85 + 9.15 + 8.90) / 4 = 36.00 / 4 = 9.00)
Verdict vs prior: same. The wave fixed "sealed" and added the baseline and τ-bench disclaimers, so S goes up 0.2. The landing page still carries the removed 2026-10-29 repeat claim, `run_label` still mislabels the live files, and several copy defects remain, so L and Q go down 0.1 each.

## Why each sub-score is below 9.0 (or not higher)

- **C 9.2:** Complete structure, and each claim maps to evidence. Not higher because there is no baseline arm, so the question "what does the graph add" stays open (disclosed).
- **L 9.0:** The lint passes but warns that the results section is 559 words against a 550-word soft budget. There is one ungrammatical sentence, two sentences broken by parentheses, and one leftover nested-parenthesis reference (gaps 3–5).
- **R 9.1:** Every headline number I recomputed matches. Not higher because `docs/index.md:33-34` still claims "two repeat hosted passes confirming 15/15" with no committed records, and the live grading files say "each task executed once".
- **Q 9.1:** 107 tests pass and the code is typed, DVC-staged and free of secrets (`.env` is gitignored). Two problems: the `run_label` value in `report.py` is hard-coded, and the test command in the README exits 1 when run from the repo root because of the repo-wide coverage threshold.
- **S 8.6 (below 9.0):** The gaps are now disclosed, but there is still no single-prompt or plain tool-calling baseline. The project is not placed against current agent abstention or reliability work beyond a disclaimer.
- **T 9.2:** pydantic-graph, pydantic-evals, typed outcomes, spend ledger, HITL checkpoint, DVC, and a reconciliation test for the repeats. Strong.
- **V 8.9 (below 9.0):** The headline chart, `suite_summary`, leaves out the main held-out negative (12/19 latency). No figure shows held-out latency against the 60 s line by provider. The docs page does not embed `live_repeats` or `cost_latency_bars`.

## Remaining gaps to 9.0+ (ranked)

1. **Stale repeat claim on the landing page.** `docs/index.md:33-34` reads "with two repeat hosted passes confirming 15/15 answers and exact tool sets". The 2026-10-29 records were never committed, and the claim was removed from the README, story and docs in this wave. **Fix (copy-only):** delete that clause, or replace it with "five all-hosted held-out repeats: pass^5 = 17/19".
2. **Live grading files mislabelled.** `src/agentic_workflows/report.py:279` and `:430` hard-code `"run_label": "legacy recorded run — each task executed once"`, so the label appears in all five `reports/live_repeats_20261126/run*/live_grading_metrics.json` files and in `live_confirmation_20261119/live_grading_metrics.json`. **Fix (small code change, no new run):** add a `run_label` argument to `evaluate` (CLI flag `--run-label`) with the current string as the default. Then re-grade the committed live records offline with labels such as "live repeat i of 5, 2026-11-26". Add one test.
3. **Ungrammatical sentence.** `projects/09-agentic-workflows/story.yaml:317-318` reads "unlike the first recorded run, mix of `10` hosted and `9` local tasks". **Fix (copy-only):** change it to "unlike the first recorded run, which mixed `10` hosted and `9` local tasks". Also move the transition sentence at `story.yaml:308` below the table, or reword it, and trim the results section (`story.yaml:263-324`) to 550 words or fewer to clear the lint warning.
4. **Nested parentheses and broken parenthetical sentences in docs.** `docs/projects/09-agentic-workflows.md:111` reads "(see Held-out live repeats (2026-11-26))". Fix: "; see the Held-out live repeats section". `:170-172` opens a parenthesis at "(`qwen3.6…`;" and closes it after a full stop. Fix: end the parenthesis after the model tag and make "Hosted credentials were blanked…; 27 metered calls, 111k in / 32k out tokens, ~35 min for 9 tasks." its own sentence. `:189-190` has the same pattern ("speeds. 12/19 … overall)"). Fix: close the parenthesis after "speeds" and start a new sentence, "Overall, 12/19 held-out tasks met the latency budget." (copy-only)
5. **Earlier-run numbers have no source.** `docs/projects/09-agentic-workflows.md:43` ("up from 8/15") and `:65-67` ("8 of 47 calls were unplanned") are true: I verified them in `git show 8f118ec1:projects/09-agentic-workflows/reports/metrics.json` (tool_selection 0.533, n_calls 47, extras 2+4+2). Nothing in the tree cites that source. **Fix (copy-only):** add "(pre-discipline run, commit `8f118ec1`, `metrics.json:detail.tooling`)".
6. **Headline chart leaves out the held-out latency negative.** `suite_summary` (`reports/figures/suite_summary.json`, built in `src/agentic_workflows/figures.py`) has no held-out step or latency bars. **Fix (new analysis, no new run):** add a "held-out all tasks (19)" series for step budget (18) and latency budget (12), or add a held-out per-task latency strip coloured by provider with the 60 s line, from `data/heldout_records.json`. Also embed `live_repeats.png` in `docs/projects/09-agentic-workflows.md` after line 152.
7. **No baseline (S, out of scope for copy).** Copy cannot close this. **Fix (new run, low cost; the 5 repeats cost about $0.39):** run a single-agent tool-calling baseline on the same 19 held-out tasks over 5 repeats, and report pass^5 next to the graph's 17/19. This is the main step from S 8.6 towards 9.0.
8. **Test command fails from the repo root.** `projects/09-agentic-workflows/README.md:214`: `uv run pytest projects/09-agentic-workflows/tests` exits 1 from the repo root (the root `pyproject.toml:205` adds `--cov=libs` with an 80% floor). **Fix (copy-only):** document `--no-cov`, or run it from the project directory.

## Verified claims (recomputed from committed files)

- Tuning: 15/15 on all four graders. Median latency 18.227 s; rounded-index p95 31.102 s (t15); maximum 31.581 s (t05). Tokens 85,174 in and 11,541 out. Cost 0.085174 × 1 + 0.011541 × 4 = $0.131338, so $0.0087559 per task. Matches.
- Wilson 95% intervals: 15/15 [0.796, 1]; 13/13 [0.772, 1]; 5/6 [0.436, 0.970]; 18/19 [0.754, 0.991]; 12/19 [0.410, 0.809]. All match.
- Held-out first run: hosted h01–h10 took 9.0–40.9 s; 7 of the 9 local tasks took 67.1–1,430.9 s. h17 used 10 steps. Local tokens 111,492 in and 31,659 out. Matches.
- t15 trace: search_documents ×2 and calculator, answer 119, 31.1 s, 7,709 in / 862 out tokens, 0 retries. Matches.
- Repeats, rebuilt from the raw per-run records rather than the summary: pass^5 = 17/19 (h01 failed run 1 with 9 steps; h08 failed runs 1 and 5 on `deadline_exceeded` at 60.016 s and 60.029 s). pass@5 = 19/19. Probe runs 28/30, step budget 94/95, latency budget 93/95. Pooled p50/p95/max 8.878 / 37.478 / 60.029 s over n = 95. Spend $0.392066. All match.
- Earlier-run numbers 8/15 and 47 calls (8 unplanned): match git history `8f118ec1`.

## Unverified or contradicted

- `docs/index.md:33-34`: the two repeat hosted passes have no committed evidence (contradicted by the wave's own removal of the claim).
- `docs/projects/09-agentic-workflows.md:171`: "27 metered calls" is not checked. The records hold 25 tool calls; the figure refers to LLM calls in the ledger, which I did not open.

## SOTA check (searched 2026-11-29)

- τ-bench (Yao et al., ICLR 2025; https://arxiv.org/abs/2406.12045): gpt-4o succeeds on fewer than 50% of tasks and its pass^8 is below 25% on multi-turn policy tasks. The project's pass^5 of 17/19 is on synthetic single-turn tasks. The article now says the two are not comparable. The gap is disclosed, not measured.
- τ-Knowledge extension (arXiv 2603.04370, March 2026; https://arxiv.org/html/2603.04370v1): frontier models reach about 25.5% pass^1 on knowledge-retrieval banking tasks. The project's tasks are far easier. Not cited.
- ReliabilityBench (arXiv 2601.06112, January 2026; https://arxiv.org/html/2601.06112v1) adds perturbation and fault injection to pass^k. The project runs identical repeats only, and the article does not say so.
- AgentAbstain (NeurIPS 2026 listing; https://www.alphaxiv.org/abs/2607.10059): 263 paired act/abstain tasks; the best of 17 LLMs reaches 59.5% paired accuracy. The project's 6 probes are a small, unpaired version of this design. Not cited. Cheap copy fix: one sentence placing the probes against this design.

## Tests and gates run

- From the project directory, `uv run pytest tests`: 107 passed, 1 warning, exit 0.
- From the repo root, `uv run pytest projects/09-agentic-workflows/tests`: 107 passed, but exit 1 because the coverage floor is not met (57% < 80%).
- With `--no-cov`: 107 passed, exit 0.
- `uv run python scripts/lint_story_language.py`: exit 0; one warning for 09 (results section, 559 words against a 550-word soft budget).

## Stop conditions

No live or hosted runs, no `dvc repro`, no `seal_read`, no benchmarks and no git mutations. I checked the figures from their JSON specs and did not render them. The only file written is this report.
