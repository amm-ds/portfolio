# Implementation handoff: remaining fixes from the fixed-copy re-review

Date: 2026-11-28
Designer: Claude Code
Executor: Kimi Code
Status: approved (owner, 2026-11-28)
Source design: `collaboration/designs/20261127-grade-review-corrections/` (fix round 1, executed)
Source reviews: `collaboration/reviews/20261127-grade-review-all/re-review-fixed/` (14 files + `SUMMARY.md`)

## Objective

Close the defects that the fixed-copy re-review still finds in the 14 projects and the web app, so every public claim matches committed evidence. Copy fixes come first. Code and figure fixes follow. Generated outputs are regenerated last, through their scripts. No model, pipeline or paid run is part of this round.

## Hard constraints

- No git mutations. Changes stay in the working tree. The owner commits and pushes.
- No `dvc repro` (scoped or unscoped), no `seal_read`, no hosted or paid calls, no benchmarks.
- Do not edit `dvc.lock` by hand. Do not restamp `_meta` (owner does that after commit).
- Do not change any committed metric value, sealed file, or RL value. `sealed_access.json` and `test_episodes.json` stay byte-identical.
- Do not touch `projects/08-inference-serving/data/bench_run_repeat.json` (gitignored).
- Any new number in copy must come from a committed JSON key or a committed script output. Never type a number that is not in a committed file.
- Regenerate generated outputs through their scripts. Never hand-edit a registry, `storyShort.ts`, `dvc.lock`, or a generated diagram file.
- If a step needs something outside this list, stop and write `OPEN_QUESTIONS.md` beside this handoff.

## Out of scope (owner decisions or new runs; do not do these)

- Owner decision: project 15 restamp vs `dvc.lock` conflict, and the missing `dvc.lock` entry for `analyse_gap_by_slice`.
- Owner decision: whether "graded 9 or more" uses these scores or the recorded grades, and whether to lower recorded grades.
- New runs, each needing separate owner approval: 02 neural baseline (N-HiTS/TFT/Chronos); 04 full test score; 06 PyVRP/HGS baseline; 07 Chronos-2 arm and any CI on the corrected headline; 08 quiet-window re-measure; 09 single-prompt and τ-bench baselines; 10 S-learner arm; 13 thread-matched rerun; 15 learning or bandit baseline and seed variance.
- Figure or report regeneration that needs a pipeline run beyond the project's own figure command.

## Ordered steps

Do them in this order. Each step names the exact file and the fix.

### Step 1. Copy and claims with no metric change

**Project 01**
- Headline F1 0.9091 needs a rerun caveat wherever it appears in `story.yaml`, `README.md` and the docs page. State that it comes from the rerun, and name the rerun scope.
- Add a published comparison or say plainly that none exists.

**Project 02**
- `docs/llms.txt:21`: "official hierarchical WRMSSE 0.6161" → 0.6211 (the committed champion). Check `docs/llms.txt` for any other 0.6161.
- `docs/projects/02-demand-forecasting.md:19–20`: remove "multi-day extended run". Say the 1,348,530.6 s figure is summed compute, not wall-clock, per `story.yaml:127` and `:214`.
- `docs/projects/02-demand-forecasting.md:63–64`: the 1.04–1.15 range is at the item×store level, which is 1.041–1.074. The floor is 1.383. Correct the attribution. 1.15 is AutoETS at item level.
- `README.md:109` (repo root): the generic reproduce line `cd projects/02-demand-forecasting && uv run dvc repro` rebuilds only the synthetic track. Add "synthetic track only".

**Project 03**
- Restore `projects/03-anomaly-detection/reports/nab_sweep.json` to the committed HEAD content, which removes the stale analysis block near line 6243. Use `git show HEAD:<path>` to read the committed bytes, and write them back. This is a file restore, not a git mutation. Confirm with a diff that only that block changed.
- Add a comparison with current detectors or state that none exists (S axis).

**Project 04**
- `story.yaml` interval attribution at about lines 17, 239–241, 349–352 and 409–412: the interval and McNemar result belong to the replication delta (−0.0011), not the committed +0.001 gain. Attribute each number to its run.
- Fresh-split numbers exist only in gitignored files. Say so in the copy and point to the committed path, or drop the number.

**Project 05**
- Headline compares only against the weakest baseline. Add one sentence saying so, and name the stronger baseline already committed if one exists. Do not add a literature placement claim without a source.

**Project 06**
- `docs/llms.txt:25` and the landing card: "within 4.2%" → "mean 4.2% above best-known". Find all remaining "within 4.2%" and "within 4.23%" in `docs/`, `apps/showcase-web/src/` and `llms.txt`. Fix each.
- The "no strong VRPTW baseline" caveat is a copy gap. State it on the docs page.

**Project 07**
- `story.yaml:395` and `docs/projects/07-open-data-mobility.md:70`: the xGB 168 h gain is 12.2%, not 12.1%. Paired value is (5.10679 − 4.48622) / 5.10679 = 12.15%, which rounds to 12.2%. Do not use 12.1426%.
- `MODEL_CARD.md:54–55`: the issue-time wording contradicts `features.py:3–5`. Reword to match the code and the other pages.
- `docs/projects/07-open-data-mobility.md:89–91`: lag_1 (3.31) ranks first in permutation importance, then lag-168 (2.58) and lag-24 (2.48). Reword the claim that weekly and daily lags dominate.
- `README.md:73–77` and `MODEL_CARD.md:49–53`: add the 168 h comparison.
- Flesch warnings on background (43.1) and training (44.3) against the floor of 45: rewrite those sentences.
- Say in copy that the 15.0% and 8.4% gains have no confidence interval (the existing bootstrap is against the stored 25 h lag only).

**Project 08**
- Hero copy still says "zero failures" without the STOP verdict. Add the STOP verdict next to it, as in fix round 1.
- `story.yaml:313`: "disagreed by 12.7%" is not derivable from committed files. Use the value in `reports/remeasure_gate.json` with its basis, or drop the figure.
- Docs `:21–23`: "describe real traffic, not a lab proxy" → state that the workload is 8 synthetic prompts.
- `story.yaml` and `docs`: "8.8 single-host grade" is reader-facing copy. Remove it from reader copy.
- Add an outside comparison or state that none exists.

**Project 09**
- Replace the word "Sealed" in copy where it implies more than the committed evidence supports. Say what is sealed and what is not.
- State that no single-prompt baseline exists.
- State that the τ-bench comparison is absent.

**Project 10**
- `docs/projects/10-uplift-experimentation.md:65–66`: "the primary policy-value interval below" refers to content the page does not contain. Either point to `README.md:117–171` and `:202`, or add the interval from committed `metrics.json` (`analysis` keys only).
- `DESIGN.md:11`: "deterministic under seed: 42" has no test. Cite a test by name, or soften the claim.
- Docs page line 27 says "DQ gates" with no count. Name the gate count from the committed run, or drop the count word.
- Literature placement: `UTBoost` (arXiv 2312.02573) and `UpliftBench` (arXiv 2608.00915) are cited only as search results. **Before citing either, open the paper and quote a number from it.** If you cannot open it, do not cite it and report that in your result. Add the placement to `README.md`, `MODEL_CARD.md`, `story.yaml` Limits (`:291–310`) and the docs page only once verified.
- Add the uplift-by-decile chart to the docs page, or state that it is story-only.

**Project 11**
- Hero diagram shows a pre-timing gate. Fix the diagram source (see Step 4).
- Find and fix every remaining "pandas 2.x". Use "pandas 2.3.3" as stated in fix round 1.

**Project 12**
- `DESIGN.md`, `story.yaml` and docs: no SOTA framing. Add one sentence stating that the project's comparison is to its own naive baselines, with no outside reference. Do not add numbers.

**Project 13**
- `DESIGN.md`: the image breakdown does not sum. Recompute from committed values (`reports/`) and state the sum basis. Do not change any value.
- Threading asymmetry: state that the threading effect is unmeasured and that no thread-matched rerun exists. (Fix round 1 item; check it landed everywhere.)

**Project 15**
- `story.yaml:119`: "so the loss is not luck in this test" overclaims. Use the paired-contrast wording already used in `story.yaml:126`.
- The stage has no `dvc.lock` entry. Do not touch; owner decision (out of scope).
- `reports/gap_by_slice.json` is untracked, so "committed post-hoc slice analysis" (`README.md:32`) is not yet true. Leave the sentence; the owner commits the file. Report this.

**Web app and discovery surface**
- `apps/showcase-web/src/lib/cardCopy.ts:57` and `apps/showcase-web/src/components/ProjectsIndex.test.tsx:578` (or the test file that holds it): "within 4.2%" → "mean 4.2% above best-known".
- `apps/showcase-web/src/diagrams/auto/06-routing-optimization-4.ts:31`: stale label. Fix the source that generates it (Step 4), not the generated file alone.
- `apps/showcase-web/src/diagrams/engineBenchmark.ts`: pandas 2.x → 2.3.3; the "pre-timing gate" wording; the "29–44×" range → per-engine ranges, the same as project 11 copy (DuckDB CSV is 15.2×).

### Step 2. Code and tests (behaviour or output changes)

**Project 07 aligned baseline is not in the pipeline**
- `projects/07-open-data-mobility/src/mobility/aligned_naive.py` has no pipeline stage or CLI command. `dvc.yaml:110–120` covers only `evaluate`, so `dvc repro` and `cli all` do not regenerate the headline key. `evaluate.py:953–956` keeps the prior `analysis` block.
- Add the CLI command and make the evaluate step write the aligned key. Add a test that asserts the key is written.
- Do not edit `dvc.lock`. Do not run `dvc repro`. Report the new stage name so the owner can decide how to lock it.

**Project 12 negated feature-selection values**
- `projects/12-tabular-ml-lifecycle/data/feature_selection.json:82`: values are negated. The producing code was fixed in fix round 1 (C1). Regenerate this file through its producing script if one exists. If no script produces it, report that and leave the file unchanged.

**Project 13 units and figures**
- `projects/13-model-serving/src/.../figures.py:260` and `:271`: units are wrong. Fix the axis label and value unit to match the committed data.
- `projects/13-model-serving/src/.../dockerbuild.py:84–86` and `:93–95`: units are wrong in the same way. Fix them, and add a test that asserts the unit string.
- Footprint subtitle is clipped. Adjust the figure layout and re-render through the project's figure command.

**Project 07 figure**
- `docs/assets/projects/07-open-data-mobility/gbm_vs_nn.png`: hides the corrected headline (no aligned 24 h or 168 h lines); the twin MASE axis has odd ticks (0.7089…1.0387); the dotted MASE 1.0 line reads as an MAE level; the `temporal_net_tuned` x-labels are clipped. Re-render through the project's figure script. Do not run a new model.

### Step 3. Figures and generated outputs

Run each generator through its script, after Steps 1–2 are done.

- Project 07, 13 and 11 figures: re-render only through their figure scripts.
- `apps/showcase-web/src/lib/storyShort.ts`: `uv run python scripts/gen_story_short.py` (after any short-cell change).
- `apps/showcase-web/src/diagrams/auto/*`: regenerate through the diagram generator named in the repo; do not hand-edit.
- `uv run python scripts/gen_static_registry.py` if any registry input changed.

### Step 4. Diagram sources

- Project 11 hero diagram: fix the pre-timing gate in its source, then regenerate.
- Project 06 `06-routing-optimization-4.ts:31`: fix the source label, then regenerate.

## Commands and gates

Run the narrowest checks first, then the broader gates. Report every exit code.

```bash
# from the repo root
uv run ruff check .
uv run ruff format --check .
uv run mypy libs projects apps
uv run python scripts/lint_story_language.py
uv run python scripts/check_headline_numbers.py
uv run python scripts/check_docs.py
uv run python scripts/check_short_copy.py --check
uv run python scripts/gen_static_registry.py --check
uv run python scripts/gen_story_short.py --check
uv run mkdocs build --strict
git diff --check

# per touched project, from its directory
uv run pytest            # add -o addopts="" if the coverage floor blocks one project, and say so

# web app
cd apps/showcase-web && npm test && npm run lint && npm run build
```

`uv run python scripts/stamp_metrics_meta.py --check` is expected to fail on changed artifacts (02, 03, 07, 12, 13, 15). List which artifacts fail. Do not restamp.

## Acceptance criteria

- [ ] Every item in Step 1 is done, or marked skipped with a reason.
- [ ] No committed metric value changed. Diff `reports/metrics.json` and report any key that changed.
- [ ] `sealed_access.json` and `test_episodes.json` are byte-identical to HEAD.
- [ ] `dvc.lock` is byte-identical to HEAD in every project.
- [ ] No `_meta` block was edited.
- [ ] `docs/llms.txt` has no 0.6161, no "within 4.23%", no "within 4.2%".
- [ ] `story.yaml:395` and `docs/projects/07-open-data-mobility.md:70` say 12.2%.
- [ ] Each new test in Step 2 fails on the old code and passes on the new code (show both runs).
- [ ] Every gate in the list above has an exit code in the report.

## Verification evidence required

- Tests run and results, per project:
- Gate exit codes:
- Metric keys that changed (should be only the new analysis keys):
- Figures re-rendered, with paths:
- Web app test, lint and build results:
- Items skipped, and why:

## Risks and open questions

- The UTBoost and UpliftBench citations are unverified until the papers are opened (Step 1, project 10).
- Project 07 aligned-baseline stage needs an owner decision on how to lock it (Step 2). Do not add a `dvc.lock` entry by hand.
- Project 15 `analyse_gap_by_slice` is out of scope and remains an owner decision.
- `dvc repro --dry` is blocked repo-wide by project 01's overlapping outputs (`01-rag-agent/reports/figures` vs `reports/figures/kimi_generation_comparison.json`). Do not try to work around it; report it.
- If a step needs a new run to be accurate, stop on that step and write `OPEN_QUESTIONS.md`.

## Report back

One line per item: done, skipped (reason), or blocked. Then the gate exit codes, the list of changed files, the metric keys that changed, and the artifacts that fail `stamp_metrics_meta --check`. Do not commit.
