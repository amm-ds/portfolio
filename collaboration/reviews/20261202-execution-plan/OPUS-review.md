# Phase 1 execution review (2026-12-02 plan)

Reviewer: Claude Code. Read-only review of the working tree at HEAD `2c23aa20` plus uncommitted edits. I made no edits other than this file and ran no git mutation, DVC command, training, benchmark or hosted call.

## Verdict

**Accept with fixes.** The hard rules on protected data held: no lock, params, metrics, sealed or RL file moved. The two approved runs left their outputs byte-identical. Regenerated figures changed only the intended arrays, and PNGs were rendered one at a time. The fixes are mostly process and copy:

- Group H edited two files owned by other groups, while citing ownership as its reason for not editing a third.
- `check_short_copy --check` still exits 1.
- A source/artifact drift is left in 02.
- A few copy lines need tightening.

None of this needs a run.

## Findings, ranked by severity

### 1. Group H edited files owned by Groups A and D (hard-rule breach, ownership). Medium.

- `projects/02-demand-forecasting/story.yaml` (Group A) was modified at 21:50, after G finished. H quoted the `m5_full_candidate_ranking` caption at `story.yaml:244`. H-result.md:9 admits this ("A Group A YAML caption-colon issue … was fixed").
- `docs/projects/10-uplift-experimentation.md:7-9` (Group D) was modified at 21:51. H rewrote the opening blockquote to the new project 10 `short_version`. H-result.md:9 says "the Group D docs opening carry project 10's new short copy".
- Plan §2 row H says H "must not edit: everything a group owns". Plan §1 and the execution-message stop rules say: if a fix needs another group's file, write the request and mark the item `blocked`.
- Both edits are correct in content. The breach is in process, and H applied the rule selectively: it edited these two files but blocked H3 on `docs/projects/index.md` on ownership grounds.
- Evidence: `stat` mtimes. Every other Phase 1 file falls inside its group's time window and ownership (checked all 129 files modified after `plan.md` was written at 20:21).

### 2. A YAML parse error from Group A passed gates A through G (gate gap). Medium.

- Group A's A1-2 caption added `Whisker: node-bootstrap …` inside an unquoted plain scalar.
- I reproduced the unquoted form in the scratchpad. `yaml.safe_load` fails with "mapping values are not allowed here" at line 244.
- No per-group gate parses `story.yaml` as YAML. `lint_story_language.py` uses a minimal stdlib parser (`scripts/lint_story_language.py:263`), and the per-group gates do not run `gen_story_short`/`gen_static_registry`.
- The error surfaced only in H. Groups A to G each recorded `lint_story_language` exit 0 while project 02's story was not valid YAML.

### 3. H3 is blocked correctly, but the root cause is a missed step in Group D plus a plan gap (stop-rule case, gate gap). Medium.

- Re-run: `uv run python scripts/check_short_copy.py --check` exits **1**: "10-uplift-experimentation: docs/projects/index.md row … does not contain the short_version".
- Verified against plan §2: `docs/projects/index.md` is not in any group's "Owns" column. H owns only root `README.md`, `export_readme_figures.py`, the three `.ts` files and `H-result.md`. The executor could not fix it within any group, so the block is a real stop-rule case.
- Group D changed the 10 `short_version` (D2-3) but did not update its own docs opening (`docs/projects/10-uplift-experimentation.md`, which D owns). That is why H later edited it (finding 1).
- The plan's per-group gates omit `check_short_copy`, so D could not see the failure. This is a plan defect, not only an executor miss.

### 4. Per-group pytest "collection collision": the defect is in the plan's gate command, not in the test layout (gate gap). Medium.

- `pyproject.toml:205` sets `addopts = "-q --import-mode=importlib …"`, with a comment at `:202` that test modules share basenames by design. The plan's commands pass `-o addopts=""`, which also strips `--import-mode=importlib`.
- `uv run pytest projects/02-demand-forecasting projects/12-tabular-ml-lifecycle -o addopts="" -p no:cacheprovider --collect-only -q` exits **2** (1 error, `test_features.py`).
- The same command with `--import-mode=importlib` exits **0** and collects 262 tests (218 + 44, matching A-result.md).
- The executor ran the suites separately, which is a valid workaround. Its suggestion to package the test directories (A-result.md:70, B-result.md:57) is unnecessary. The fix is to add `--import-mode=importlib` to the scoped gate commands.

### 5. Full pytest result is unverified (gate gap). Medium.

- H-result.md:20 records exit 0 and "did not print a final test-count summary". With no count line, the pass is not evidenced.
- `uv run pytest -o addopts="--import-mode=importlib" -p no:cacheprovider --collect-only -q` collects **1579** tests (exit 0). I did not re-run the full suite.
- The per-project counts reported by groups A–G sum to 1,325 project tests, which is plausible next to `libs` and `apps`. The 97.09% coverage figure covers `libs` only (`[tool.coverage.run] source = ["libs"]`).

### 6. A1-4 leaves source and artifact out of sync (correct block; follow-up needed). Low–medium.

- The block is correct. Regeneration changed `groups.ensemble.rule` from "wave-30 screen …" to "stability screen …", because the generator reads `reports_m5_full/metrics.json:50`, which says "stability screen". The plan's Done-when allows only the `curve_provenance` diff, and fixing this from inside Group A would need a metrics or payload decision. Restoring was the right call.
- I confirmed `demo_payload.json` is byte-identical to HEAD (`b1c7c823…`) and to the scratch backup.
- The change to `src/demand_forecasting/m5_full_payload.py:332-352` stays in the tree. The committed payload therefore no longer matches its generator, and the next `demo-payload-m5-full` will change two strings.

### 7. 12 copy: "committed `lightgbm.pkl`", and the "not in metrics.json" caveat is gone (copy-truth). Low.

- `projects/12-tabular-ml-lifecycle/README.md:91-93`, `story.yaml:255-256` and docs `:83-85` say "`naive-gain-interval` reads the committed `lightgbm.pkl` predictions".
- `data/models/lightgbm.pkl` is gitignored (`projects/12-tabular-ml-lifecycle/.gitignore:5`). Only the `data/models/` directory is a DVC output (`dvc.yaml:71,82`), so "committed" overstates it.
- Plan A2-8 said to keep wording that the values "are not yet in committed `metrics.json`". The current copy drops that caveat, and it follows a sentence that cites `analysis.naive_baselines`.
- The numbers themselves match the CLI output pasted in A-result.md:20-28: day [29.70, 52.29], week [33.04, 47.09], hourly [35.99, 44.80].

### 8. 01 copy: "4 of 84 positives" (copy-truth, from the plan's own wording). Low.

- `story.yaml:170`, docs `:85` and `README.md:119` say precision "measures how rarely an unanswerable question escaped a clean refusal (4 of 84 positives)".
- 84 is TP+FP, the *predicted* positives. The positive class has 92 rows (`f1_summary.json`: tp 80, fn 12).
- Readers may also read "how rarely an unanswerable question escaped" as a rate over the 28 unanswerables, which would be 4/28. Suggested wording: "4 of the 84 rows the system treated as answerable".

### 9. 10 copy: the population-scale numbers are derived, not committed (copy-truth). Low.

- `$32.6k`, `+$5.6k` and `≈$0.60` now appear at `story.yaml:21, 47, 238-239, 281, 337-338` and in the docs opening.
- They are ≈2× scalings of committed sample-scale values. No committed JSON holds them (`metrics.json:analysis` has no scale key).
- The plan told D to match README/DESIGN, which already carried them from an earlier round. They still break the literal rule that every number comes from a committed file. Either persist them with R8 or label them as derived.

### 10. 07: the card copy contradicts the F1-2 relabel (copy-truth, outside item scope). Low.

- `apps/showcase-web/src/lib/cardCopy.ts:59` says "beats same-hour-yesterday by **28.3%** (**4.68 vs 6.52**)".
- F1-2 relabelled 6.52 as the "stored 25 h lag". The 07 `short_version` says "15.0% vs yesterday (4.68 vs 5.50)".
- Two "yesterday" baselines now appear on the showcase. H owns `cardCopy.ts`.

### 11. Figure legibility (copy-truth, visual). Low.

- `docs/assets/projects/09-agentic-workflows/suite_summary.png`: the passed/total labels ("5/6", "15/15", "12/19") sit under the whisker lines and are hard to read.
- `docs/assets/projects/08-inference-serving/latency_concurrency.png`: the title says p95 "rises near-linearly" (`figures.py:57`). On the equal-spaced 1/2/4/8 categorical axis, a linear-in-c series draws as a convex curve, so the title and the shape disagree.

### 12. The protected-path check cannot see `bench_run_repeat.json` (gate gap). Low.

- `projects/08-inference-serving/data/bench_run_repeat.json` is gitignored (`.gitignore:15` `data/`) and is not in HEAD. `git diff --stat HEAD` can never show it, and "byte-identical to HEAD" cannot be checked with git.
- I verified it separately: sha256 `4afaccb6…` matches F-result.md:38, and its mtime is 2026-10-30, so it was untouched.

### 13. Side effect of the full pytest run (informational)

- The ignored root directory `data/synthetic/` (trips.csv, parquet partitions, contract) was created at 22:04:27, during the H5 full pytest run.
- The cause is project 11's default `data_dir` resolving against the current directory (`cli.py:59-63`). The new `tests/test_report.py` does not cause it.
- It is not a protected path, and it is not a benchmark.

### 14. The plan's wording conflicts on "runs" (informational)

- Plan §4 says "no runs except the two named". Several items, however, require regeneration commands: `build-figures-m5-full`, `build-report-m5-full`, `demo-payload-m5-full`, `dynamic_pricing.cli figures`, `build_final_figures.py`, `rebuild_committed_figures.py`, project 11 `build-report`, and the scratch-params `inference_serving.cli report`.
- The executor ran only these, inside their items. I found no evidence of an evaluate, benchmark or training run (see the verified claims below).

## Verified claims (commands run by me)

| Claim | Command / method | Exit | Result |
|---|---|---:|---|
| Protected paths unchanged except 02/03 `dvc.yaml` | `git diff --stat HEAD -- '*dvc.lock' '*dvc.yaml' '*params.yaml' '*metrics.json' '*sealed_access.json' '*test_episodes.json' '*bench_run_repeat.json'` | 0 | Only 02 `dvc.yaml` (+17/−1) and 03 `dvc.yaml` (+42) |
| 02/03 `dvc.yaml` diff did not grow | `git diff HEAD -- <file> \| shasum -a 256` | 0 | 02 `28cecb53…4e59`, 03 `229bb43d…7faa`; both match the baseline. File mtimes are Nov 29 |
| `CONSOLIDATED.md` did not grow | same hash method, plus `git diff --numstat` and `stat` | 0 | Diff sha `a0b0a899…e18a` matches. +36/−0, matching plan §1's "+36 lines" written before Phase 1. mtime Nov 30 11:49, so untouched in Phase 1. No saved start-diff file exists in the scratch backups; the evidence is the plan's +36 figure, the stable hash across all eight result files, and the mtime |
| 15 sealed/test/metrics/slice/baselines byte-identical | `shasum` vs `git show HEAD:` | 0 | All SAME |
| 08 `bench_run`, metrics, remeasure gate byte-identical | same | 0 | SAME. `latency_bootstrap.json` is untracked (manifest); its hash matches F-result |
| 02 `evaluation_metadata.json`, `demo_payload.json` byte-identical | same | 0 | SAME (A1-1, A1-4 restore) |
| C1-2 run left outputs identical | `cmp` against `artifacts/20261202-execution-plan-scratch/group-c/*` | 0 | All three identical. `nab_page_analysis.json` equals HEAD |
| A2-8 run wrote nothing | `git status` on project 12 `reports/` | 0 | No report change |
| No other run | `find -newer plan.md` over the tree (caches excluded) | 0 | Only figures, `report.html` and `results.md` rewrites (`results.md` identical to its scratch backup). No `metrics.json`, model or raw-result change |
| Regeneration changed only intended data arrays | script comparing every trace's x/y/z/error/text array against the scratch backups (37 figure JSONs) | 0 | 33 SAME. 4 intended DIFFs: 15 `gap_by_slice` y labels `\|epsilon\|`→`\|ε\|`; 01 `final_outcome` FN label; 01 `rerun_comparison` new error_y (I recomputed Wilson: 24/28 −4.817/+2.404, 11/28 −4.402/+5.125; exact match); 09 `suite_summary` counts→rates with Wilson whiskers (G1-5 intended; 15/15 lower 0.796, 13/13 lower 0.772 recomputed) |
| PNGs rendered via `render_png`, not `main()` | mtimes of all 53 docs PNGs | — | Only the 12 expected PNGs changed, at separate times from 20:53 to 21:46. `main()` would have rewritten all 53 |
| `DOCS_FIGURES` matches H2 | `git diff scripts/export_readme_figures.py`, plus a script checking that every stem is embedded and its PNG exists | 0 | 13 `backend_comparison_slope`, `batch_throughput_curve` and 08 `toks_per_s` added. 15 `gap_by_slice` is also in the diff (not listed in H2; consistent with the earlier round). All 37 stems are embedded and have PNGs. No 06 stem, consistent with E1-3 skipped |
| H1 | `grep -c "quantization frontier" README.md` | 1 (0 matches) | "one Q8_0-vs-QAT quantization pair" present |
| E1-3 skip allowed | plan §4 and approval list it as optional; no 06 figure or registry change | — | OK |
| Owner exclusions untouched | protected diff, `gap_by_slice.json` hash, 07 src diff (no `aligned_naive`), 02 `m5_full.py` diff (only the provenance-path line) | 0 | OK. No 13/04 `dvc` change; 03 lock and `dvc.yaml` unchanged |
| Manifest files exist | each `H-result.md` manifest path: `test -e` plus `git check-ignore` | — | 29/29 exist, all exit 1 (not ignored). The only untracked files not in the manifest are earlier-round review records |
| Done-when greps (02, 04, 06, 07, 08, 09, 10, 11, 13, 15) | the plan's grep for each item | 1 (no match) | All clean. Remaining hits are only `15 story.yaml:168` and `06 DESIGN.md:155`, which the plan keeps on purpose |
| Focused Phase 1 tests | `uv run pytest -o addopts="" --import-mode=importlib -p no:cacheprovider` on 9 changed or new test files (02/13 readme numbers, 11 report, 07 transfer, 10 titles, 09 figures, 03 cli, 08 bench_math, 04 evaluate) | 0 | 54 passed, no tree changes |
| `check_short_copy --check` | `uv run python scripts/check_short_copy.py --check` | **1** | 1 violation (`docs/projects/index.md`, project 10) |
| `check_headline_numbers --check` | | 0 | 24 claims, 0 findings |
| `check_docs` | | 0 | OK |
| `lint_story_language` | | 0 | 14 stories, 0/0 |
| `gen_story_short --check`, `gen_static_registry --check`, `gen_route_manifest --check` | | 0, 0, 0 | current |
| `stamp_metrics_meta --check` | | 0 | 17 valid |
| `check_demo_contract` | | 0 | OK |
| `ruff check --no-cache .`, `ruff format --check --no-cache .` | | 0, 0 | 1185 files formatted (H recorded 1184; trivial difference) |
| `git diff --check` | | 0 | clean |

Numeric spot checks (all trace to a file):

- 12 day/week/hourly intervals: match the pasted CLI output. That output is not committed (finding 7).
- 03 +0.194 [+0.002, +0.377]: matches `nab_ensemble_bootstrap.json:delta_range_f1_9_scored_series` (untracked; in the manifest).
- 04 AURC 0.0068 [0.0037, 0.0106]: matches `reports/risk_coverage/metrics.json` (tracked).
- 15 B2 behind 20%, ahead 5%: matches `baselines_val.json:train.best_b2`, and the `params.yaml` grid is 5–20.
- 07 validation MAEs 3.165/3.173/3.182 at 30/15/15 trials: in committed `params.yaml` and `dvc.lock`. The HPO JSONs themselves are gitignored.
- 09: 47 calls, `exact_set_rate` 0.533, extras note_store 4, search_documents 2, calculator 2. Matches `git show 8f118ec1:…/metrics.json` (read-only). The sha256 `73d1933a6cb1…ede9f` matches the file.
- 11 Polars 2/10 clearly fastest, 8 ties: matches `reports/results.md`.
- 01 TP/FP/TN/FN 80/4/24/12: matches `f1_summary.json`.

## Not verified

- The full `uv run pytest -q` pass (finding 5). Not re-run.
- `mkdocs build --strict` and `npm test`/`lint`/`build`. Not re-run, because they write `site/` and `dist/`.
- Whether each PNG "was viewed" by the executor. I viewed two (09 `suite_summary`, 08 `latency_concurrency`) and record the issues in finding 11.
- Whether the A–G gate exit codes were recorded after each group's last edit. Finding 2 suggests that at least Group A's story lint passed on content that was not valid YAML. That is consistent with the stdlib parser, so it is not proof of a stale record.
- A saved start-of-run `CONSOLIDATED.md` diff. None exists in the scratch backups; see the table for the substitute evidence.

## Owner decisions needed

1. Do you accept H's two out-of-ownership edits (02 `story.yaml` caption quoting, 10 docs opening) as they are, or should they be re-attributed to Groups A and D in their result files before commit?
2. May the project 10 row in `docs/projects/index.md` be updated to the new `short_version`, so that `check_short_copy --check` exits 0?
3. Should the uncommitted `m5_full_payload.py` change (A1-4) stay in the tree while `demo_payload.json` stays at HEAD, or be reverted until a payload regeneration with the `stability screen` rule text is approved?
4. Should the plan's scoped pytest gate commands add `--import-mode=importlib` (matching `pyproject.toml:205`) instead of packaging the test directories?
5. Should the full `uv run pytest -q` be re-run with a visible count (expect 1579 collected) before the commit decision?
6. Should the 12 copy change "committed `lightgbm.pkl`" to "the DVC-tracked local model", and restore "not yet in committed `metrics.json`"?
7. Should the 01 phrase "4 of 84 positives" become "4 of the 84 rows treated as answerable"?
8. Should `cardCopy.ts:59` (07) relabel 6.52 as the stored 25 h lag, to match F1-2 and the short copy?
