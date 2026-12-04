# Committed-tree re-review: 09 agentic workflows

Date: 2026-11-30 (read-only)
Tree: committed `main` at HEAD `2c23aa20`. Scope: `projects/09-agentic-workflows`, `docs/projects/09-agentic-workflows.md`, and the 09 bullet in `docs/index.md`.
Prior grade: 9.0 (post-wave re-review, 2026-11-29, `collaboration/reviews/20261128-post-wave-rereview/09-agentic-workflows.md`).
Owner exclusion applied: the single-prompt or tool-calling baseline is a Part B new run (about $0.39), so its absence is not counted as a gap and S is not marked down for it.

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 9.2 · L 9.0 | **9.10** | The story is complete and every claim maps to evidence. Prior copy defects are fixed and the lint passes with 0 warnings. New provenance contradictions (DESIGN correction vs docs; "byte-identical" READMEs after relabelling) hold L at 9.0. |
| Results | R 9.2 · S 8.9 | **9.05** | Every headline number recomputes exactly from the raw records, and the stale landing-page repeat claim is gone. S: Wilson intervals, pass^5/pass@5 and pooled percentiles are sound; the work is not placed against current abstention or reliability benchmarks. |
| Technologies | Q 9.2 · T 9.2 | **9.20** | `--run-label` is threaded through the CLI and report and has a test; 108 tests pass. Not higher: the documented root test command exits 1, and the committed driver script was edited after the run. |
| Visualizations | V 9.0 | **9.00** | `suite_summary` now shows the held-out 18/19 step and 12/19 latency bars. Not higher: it plots raw counts over unequal denominators (15/13/6/19), its title omits the latency negative, and there is no per-provider latency view. |

**Overall: 9.1** ((9.10 + 9.05 + 9.20 + 9.00) / 4 = 36.35 / 4 = 9.0875, which rounds to 9.1)

Change from the prior 9.0: the wave closed prior gaps 1, 2, 3, 4 and 6 (stale index claim, `run_label`, story grammar and lint, docs parentheses, held-out bars on the headline chart). With the baseline excluded per the owner's decision, S rises from 8.6 to 8.9. The relabelling itself introduced small provenance contradictions (gaps 1 and 2).

## Gaps to 9.0 (ranked)

1. **Provenance READMEs are false after the relabel.** Commit `591a1e4f` re-graded `live_confirmation_20261119/live_grading_metrics.json` with a new `run_label`. Its sha256 is now `73d1933a…de9f`, not the cited `d3a6fbed…c793`.
   - `projects/09-agentic-workflows/reports/live_confirmation_20261119/README.md:15-16` still says the `run_label` is "the grader's default label".
   - `:28-29` still says both files are "byte-identical copies of the originals" and cites the old hash.
   - `projects/09-agentic-workflows/reports/live_repeats_20261126/README.md:7-8` says the confirmation folder "stays byte-untouched".

   **Fix (copy-only):** note that only the `run_label` field was relabelled offline on 2026-11-29, give the new hash, and keep the original hash as "as recorded".
2. **The driver script was rewritten after the run.** `projects/09-agentic-workflows/reports/live_repeats_20261126/run_repeats.sh:39-40` now passes `--run-label`, a flag that did not exist on 2026-11-26. None of the five `run<i>/run.log` files contain it. Yet `README.md:16` (same folder) calls the script "the driver that produced all five runs". **Fix (copy-only):** add a comment in the script and a line in the README saying the labels were applied by an offline re-grade on 2026-11-29. Alternatively, revert the script and document the re-grade command separately.
3. **The earlier-run tool counts contradict each other across files.** `projects/09-agentic-workflows/DESIGN.md:191` says the "8 unplanned calls" count "has no committed artifact behind it and is removed from the public copy". Yet `docs/projects/09-agentic-workflows.md:43` ("up from 8/15"), `:65-67` ("8 of 47 calls were unplanned") and `:116-118` (note_store on 4 tasks, search_documents on 2) still publish it, still without a source. The prior review verified the numbers in git commit `8f118ec1` (`metrics.json:detail.tooling`). **Fix (copy-only):** cite "pre-discipline run, commit `8f118ec1`, `metrics.json:detail.tooling`" in the docs, and update the DESIGN.md:191 correction to say the count is sourced in git history.
4. **The documented test command exits 1, and the test count is stale.** `projects/09-agentic-workflows/README.md:214` and `docs/projects/09-agentic-workflows.md:285` give `uv run pytest projects/09-agentic-workflows/tests`. Run from the repo root it exits 1, because the repo-wide `--cov` 80% floor gives 57%. `docs/projects/09-agentic-workflows.md:264` says "107 offline tests", but HEAD runs 108. **Fix (copy-only):** add `--no-cov` (or `cd` into the project first), and change 107 to 108.
5. **The headline chart compares counts over unequal denominators.** `reports/figures/suite_summary.json` (built in `src/agentic_workflows/figures.py`) puts x = passed counts on one axis for n = 15, 13, 6 and 19. A 13/13 bar draws shorter than 15/15 although both are 100%. The title still leads with "Every answer task passes" and does not name the largest negative, 12/19 latency. **Fix (no new run):** plot pass rate with Wilson whiskers (already in `detail.heldout.pass_rate_intervals`) and put the latency miss in the title. Optionally, add a held-out per-task latency strip from `data/heldout_records.json`, coloured by provider, with the 60 s line.
6. **No placement against current agent-reliability work (S).** The probes and pass^5 carry only a τ-bench disclaimer (`docs/projects/09-agentic-workflows.md:160-161`). **Fix (copy-only):** one sentence placing the six unpaired probes against AgentAbstain's paired act/abstain design, and the identical-repeat pass^5 against ReliabilityBench's perturbation and fault-injection variant.
7. **The "in plain terms" line glosses over the repeats.** `projects/09-agentic-workflows/story.yaml:320` says "an all-hosted rerun passed the remaining refusal check". In the repeats, h08 failed the refusal grader in 2 of 5 runs (28/30 probe-runs). **Fix (copy-only):** append "five repeats then missed it twice on the 60 s deadline".

## Verified claims (recomputed from committed files, not prose)

- **Tuning, `data/run_records.json`:** 15 records, 30 tool calls.
  - Median latency 18.227 s. Rounded-index p95 31.102 s, which matches `metrics.json:agentic_suite.p95_latency_s`. Maximum 31.581 s.
  - Tokens 85,174 in and 11,541 out. Cost 0.085174 + 4 × 0.011541 = $0.131338, or $0.0087559 per task, which matches `est_cost_usd_per_task`.
- **Wilson 95% intervals, recomputed:**
  - 15/15 → [0.7961, 1]
  - 13/13 → [0.7719, 1]
  - 5/6 → [0.4365, 0.9699]
  - 18/19 → [0.7536, 0.9906]
  - 12/19 → [0.4104, 0.8085]

  All match `metrics.json:detail.heldout.pass_rate_intervals`.
- **Held-out first run, `data/heldout_records.json`:**
  - Hosted h01–h10 took 8.996–40.881 s.
  - 7 of 9 local tasks exceeded 60 s (67.131–1,430.923 s).
  - h17 took 10 steps, the only step-budget miss.
  - h19's answer is "Workflow could not complete: execute failed after 2 attempts: exponent too large", with no number fabricated.
  - Local tokens: 111,492 in and 31,659 out.
- **Live repeats, rebuilt from the five raw `run<i>/heldout_live_records.json` files and the `run.log` spend lines:**
  - Misses: h01 took 9 steps in run 1; h08 hit `deadline_exceeded` at 60.016 s (run 1) and 60.029 s (run 5).
  - pass^5 = 17/19 and pass@5 = 19/19.
  - Pooled over n = 95: p50 8.878 s, p95 37.478 s, max 60.029 s.
  - Per-run spend $0.076560 / $0.077615 / $0.082598 / $0.076625 / $0.078668, for a total of **$0.392066**.

  All match the README, docs and story.
- **Relabelled grading files:** the `run_label` values in all five `run<i>/live_grading_metrics.json` files and in `live_confirmation_20261119/live_grading_metrics.json` now describe their runs. This closes prior gap 2.
- **Landing page:** the stale "two repeat hosted passes" clause is gone from `docs/index.md:27-33`. Prior gap 1 is closed.
- **`suite_summary` PNG:** `docs/assets/projects/09-agentic-workflows/suite_summary.png` was regenerated in `591a1e4f` and shows the 18/19 and 12/19 held-out bars. This matches `reports/figures/suite_summary.json`.

## Gate/tests run

| command (cwd) | result | exit |
|---|---|---|
| `uv run pytest tests -q -p no:warnings` (project dir) | pass | 0 |
| `uv run pytest tests -p no:warnings -o addopts=""` (project dir) | 108 passed | 0 |
| `uv run pytest projects/09-agentic-workflows/tests -q` (repo root) | tests pass, coverage 57.04% < 80% floor | 1 |
| `uv run python scripts/lint_story_language.py` (repo root) | 14 stories, 0 errors, 0 warnings | 0 |
| `shasum -a 256 reports/live_confirmation_20261119/*.json` | records hash matches `b1561ec6…d3b3`; grading file is `73d1933a…de9f`, not the cited `d3a6fbed…c793` | 0 |
| inline read-only Python recomputations (tuning, held-out, repeats, Wilson) | all match | 0 |

No `dvc repro`, no `seal_read`, no hosted or paid calls, no benchmarks and no git mutations. The only file written is this report.
