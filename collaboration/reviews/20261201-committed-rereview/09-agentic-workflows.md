# Working-tree re-review: 09 agentic workflows

Date: 2026-12-01 (read-only)
Tree: HEAD `2c23aa20` plus the uncommitted 2026-12-01 cover-issues edits. Scope: `projects/09-agentic-workflows` and `docs/projects/09-agentic-workflows.md`. The uncommitted 09 edits touch five files: the docs page, the project `README.md`, `story.yaml`, and the two evidence-folder READMEs.
Prior grade: 9.1 (committed-tree re-review, 2026-11-30, `collaboration/reviews/20261130-committed-rereview/09-agentic-workflows.md`).
Owner exclusion applied: the missing single-prompt baseline is a Part B new run. It does not count as a gap, and S is not marked down for it.

## Scores

| axis | sub-scores | score | reason |
|---|---|---|---|
| Contents | C 9.2 · L 9.0 | **9.10** | Fixed: the plain-terms line now reports `pass^5 = 17/19` with the h08 and h01 misses, the test count reads 108, and the docs no longer publish counts that DESIGN.md says were retracted. Still wrong: the provenance READMEs still say "default label" and "byte-identical". New error: this round added a false suite-cap claim (gap 1). Together these hold L at 9.0. |
| Results | R 9.2 · S 8.9 | **9.05** | Unchanged. Every headline number still recomputes, and the round changed no data or metrics. S still lacks a placement against current abstention and reliability benchmarks. |
| Technologies | Q 9.3 · T 9.2 | **9.25** | The documented test command `uv run pytest -o addopts="" projects/09-agentic-workflows/tests` now exits 0 from the repo root (108 passed), which closes the Q gap. T: the committed driver script still passes `--run-label`, a flag that appears in none of the five run logs. |
| Visualizations | V 9.0 | **9.00** | Unchanged. No figure or `figures.py` edits. `suite_summary` still plots raw counts over unequal denominators, and its title omits the 12/19 latency miss. |

**Overall: 9.1** ((9.10 + 9.05 + 9.25 + 9.00) / 4 = 36.40 / 4 = 9.10)

### Change from the prior 9.1

**Closed:**

- Gap 4: the test command exits 0 and the count reads 108.
- Gap 7: the plain-terms line now reports the repeats.

**Mostly closed:**

- Gap 3: the docs no longer contradict `DESIGN.md:191`. But both files now say the pre-pass counts are "not committed", and they are in git history (see gap 6 below).

**Still open:**

- Gap 1: the provenance READMEs are unchanged. `H-result.md` reports them as updated, but the only edit in those READMEs is the cap wording.
- Gap 2: the driver script still claims to have produced the labels.
- Gaps 5 and 6: chart and benchmark placement.

**Introduced by this round:** a false suite-cap claim in the confirmation README (gap 1 below).

## Gaps to 9.0 (ranked)

1. **New: the confirmation README now states the wrong suite cap.** `reports/live_confirmation_20261119/README.md:19-20` was changed from "a `$5` suite cap" to "the default `$2.00` suite cap". The run's own log contradicts this.
   - `collaboration/reviews/20261118-live-confirmation/run.log:1` reads "`$5.0 suite cap`", and `:256` reads "estimated spend $0.094112 of $5.0 suite cap".
   - The approved overnight handoff (commit `e9a770bb`) set `LLM_COST_LIMIT_USD=5 LLM_SUITE_COST_LIMIT_USD=5`.

   **Fix (copy-only):** restore "`LLM_SUITE_COST_LIMIT_USD=5` (overridden from the `$2.00` default for this run)" and cite the run.log line.
2. **The provenance READMEs are still false after the relabel** (prior gap 1, unchanged).
   - `reports/live_confirmation_20261119/README.md:15-16` still calls the `run_label` "the grader's default label". The file now reads `"live confirmation, 2026-11-19"`.
   - `:29-30` still says "byte-identical copies" and cites `d3a6fbed…c793`. The file hashes to `73d1933a…de9f`.
   - `reports/live_repeats_20261126/README.md:7-8` still says the confirmation folder "stays byte-untouched".

   **Fix (copy-only):** say that only `run_label` was relabelled offline on 2026-11-29, give the new hash, and keep the old hash as "as recorded".
3. **The driver script was edited after the run** (prior gap 2, unchanged). `reports/live_repeats_20261126/run_repeats.sh:40` passes `--run-label`, but none of the five `run<i>/run.log` files contain it (grep count 0 in each). `README.md:16` (same folder) still calls the script "the driver that produced all five runs". **Fix (copy-only):** add a comment in the script and a README line saying the labels came from an offline re-grade on 2026-11-29.
4. **The headline chart compares counts over unequal denominators** (prior gap 5, unchanged). `suite_summary` (`src/agentic_workflows/figures.py:49`) draws passed counts for n = 15, 13, 6 and 19, and its title does not name the 12/19 latency miss. **Fix (no new run):** plot the pass rate with Wilson whiskers taken from `detail.heldout.pass_rate_intervals`, and put the latency miss in the title.
5. **No placement against current agent-reliability work (S)** (prior gap 6, unchanged). The only context is the τ-bench disclaimer at `docs/projects/09-agentic-workflows.md:160-161`. **Fix (copy-only):** add one sentence that places the unpaired probes against AgentAbstain's paired act/abstain design. Add another that places identical-repeat pass^5 against ReliabilityBench's perturbation and fault-injection variant.
6. **"Not committed" is inaccurate for the pre-pass tool counts** (remainder of prior gap 3). `docs/projects/09-agentic-workflows.md:66-67` and `:118-119` say the pre-pass per-call counts "are not committed", and `DESIGN.md:191` says there is "no committed artifact". Commit `8f118ec1` holds them in `reports/metrics.json:detail.tooling`: 47 calls, `exact_set_rate 0.533`, and extra calls `note_store` 4, `search_documents` 2, `calculator` 2. The "8/15" in the docs table (`:43`) also has no citation. **Fix (copy-only):** cite "pre-pass run, commit `8f118ec1`, `metrics.json:detail.tooling`" in both places. The counts can then be restored with a source.

## Verified claims

- The new plain-terms line (`story.yaml:320`) matches `live_repeats_20261126/README.md`: pass^5 17/19, h08 missed in runs 1 and 5 (`deadline_exceeded`), and h01 took 9 steps in run 1.
- The docs claim "drove exact-set accuracy down to 8/15" matches `tool_selection_accuracy 0.5333` at `8f118ec1`.
- The repeats README's `$0.40` per-run cap, `STOP_BEFORE_USD=1.10` and `$1.50` total cap match `run_repeats.sh:5-18`.
- Confirmation file hashes: the records file is `b1561ec6…d3b3`, as cited. The grading file is `73d1933a…de9f`, not the cited `d3a6fbed…c793`.
- The confirmation grading file's `run_label` is `"live confirmation, 2026-11-19"`, not a default label.
- The headline numbers are unchanged from the 2026-11-30 recomputation: tuning p50/p95, Wilson intervals, held-out and repeats aggregates, and $0.392066 total spend. No data, metrics or figure files changed in this round.

## Gate/tests run

| command (cwd) | result | exit |
|---|---|---|
| `uv run pytest -o addopts="" projects/09-agentic-workflows/tests -q -p no:warnings` (repo root) | 108 passed | 0 |
| `uv run python scripts/lint_story_language.py` (repo root) | 14 stories, 0 errors, 0 warnings | 0 |
| `shasum -a 256 reports/live_confirmation_20261119/*.json` | records `b1561ec6…d3b3`; grading `73d1933a…de9f` | 0 |
| `grep` of `run<i>/run.log` for `run-label` / `live repeat` | 0 matches in each of 5 | — |
| `git show 8f118ec1:…/reports/metrics.json` (read-only) | `detail.tooling` present with pre-pass counts | 0 |

No `dvc repro`, no `seal_read`, no hosted or paid calls, no benchmarks and no git mutations. The only file written is this report.

SCORE 9.1
