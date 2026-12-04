# 04 · NLP classification — working-tree re-review (read-only)

Date: 2026-12-01
Tree: HEAD `2c23aa20` plus uncommitted 2026-12-01 cover-issues edits (modified: `README.md`, `story.yaml`, `src/.../cli.py`, `src/.../llm_cascade.py`, `tests/test_evaluate.py`, `tests/test_llm_cascade.py`, `docs/projects/04-nlp-classification.md`; untracked: `reports/hpo_selection_summary.json`, `reports/figures/confusion_matrix_full_data.json`, and three docs PNGs `confusion_matrix_full_data`, `scale_ladder`, `llm_cascade_comparison`).
Prior record: 8.5 (20261130 committed re-review).

Caveat: several closures below depend on **untracked** files. They hold only once those files are committed. None of them is gitignored (`reports/.gitignore:3` un-ignores `figures/*.json`, and the summary JSON matches no ignore rule).

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---|---|
| Contents | C 8.5 · L 8.9 | **8.7** | C: the story drops the unsourced ECE and 24/15 claims, and adds the full-data confusion matrix to the narrative. But the calibration retraction is only partial, so the copy now contradicts itself (see gap 1). The Protocol and key concepts still describe a "keyword-first router". L: the SOTA gap is now quantified with a DistilBERT reference and the ±1.4 pp binomial interval. The docs lead at line 8 is still ambiguous. |
| Results | R 8.8 · S 8.4 | **8.6** | R: the HPO CI, seed mean/std, and full-data 14/250 now have committed sources, and all of them recompute. The 24/250 → 15/250 points and ECE 37% are still claimed in README/docs with no committed source. S: there is now an architecture-matched reference with a sampling interval. The committed +0.001 delta still has no interval of its own, and risk-coverage (AURC) is still not surfaced. |
| Technologies | Q 8.8 · T 8.7 | **8.75** | Q: 94/94 tests pass. The `hpo_seeds.json` clean-checkout failure is fixed through a committed-summary fallback. A new test pins 14/250 from the committed JSONL. T: an offline `cascade-figures` CLI rebuilds the figures from committed rows only. It writes the docs PNGs through a hard-coded `parents[4]` repo path, and headline training still sits outside DVC. |
| Visualizations | V 8.8 | **8.8** | The docs page now embeds 5 figures: training curve, both confusion matrices, scale ladder, and the cascade with the delta panel. The README figure table no longer links gitignored HTML. Minor issues: the README now links raw JSON specs, which GitHub shows as text. The cascade's 0–1 bar panel is visually uninformative. The confusion matrices draw World at the bottom, so the diagonal runs bottom-left to top-right. |

**Overall = (8.7 + 8.6 + 8.75 + 8.8) / 4 = 34.85 / 4 = 8.7125 → 8.7** (up from 8.5).

## Gaps to 9.0 (ranked)

1. **The calibration copy now contradicts itself (new, introduced by the partial retraction).**
   - The retraction: `story.yaml:154-160`, `story.yaml:332-334`, `story.yaml:449-451`, and `README.md:260-264` now say that neither T nor ECE is recorded in committed artifacts and that no calibration gain is claimed.
   - Claims still standing:
     - `README.md:323-324`: "Temperature scaling cuts ECE by 37% on the shared test split."
     - `docs/projects/04-nlp-classification.md:109-111`: "cuts selected-model test calibration error … recorded in the project DESIGN.md".
     - `story.yaml:499-500` (key concept): "One temperature fitted on validation cut this error".
     - `DESIGN.md:113-114` still records T = 0.927 and ECE 0.0360 → 0.0227.
   - Fix (copy only): pick one position. Either commit a tiny calibration summary from the local `selection.json` (as was done for HPO) and restore the claim everywhere, or remove the remaining four claims.
2. **The 24/250 → 15/250 curve is still unsourced in README and docs.**
   - The story was fixed to read 25/250 → 14/250, both committed and recomputed.
   - `README.md:222` ("24/250 at 3.6k → 15/250 at 20k → 14/250 at 120k") and `docs:112-114` still cite the old pre-ladder points, which have no committed confusion matrix.
   - Fix: mirror the story wording.
3. **The Protocol and key concepts still describe the stale keyword-first router.**
   - `story.yaml:457-461` says the router uses TF-IDF confidence and the transformer leg is the bounded model. `story.yaml:495-496` has the "Keyword-first router" key concept.
   - The selected cascade gates on full-data transformer softmax instead (`story.yaml:209-211`). The router's evidence lives in gitignored `fresh_holdout.json`, which the story says is omitted.
4. **Statistical framing of the committed cascade (still open).**
   - The committed +0.001 fresh delta has no paired interval of its own. Only the replication's interval exists.
   - `reports/risk_coverage/metrics.json` (AURC 0.0068, CI [0.0037, 0.0106]) is still not mentioned in README, docs, or story. It is the natural justification for τ.
5. **Stale artifact provenance and an ambiguous lead (still open).**
   - `reports/llm_cascade.json:5` `routing_fit` still reads "validation only" with no in-sample note.
   - `docs/projects/04-nlp-classification.md:8`: "holds only within the 0.003 replication tolerance" still reads ambiguously, because the decision flips even though the divergence is inside tolerance.
6. **The SOTA reference is weak (minor).**
   - The cited model (`Realgon/distilbert_agnews_padding70model`) does report 0.94395 on the AG News test split. I verified this from the HF model-index API.
   - But the figure is self-reported (`verified: false`) by an obscure model with 9 downloads. A peer-reviewed or widely used DistilBERT AG News figure would be sturdier. The better fix is still one local CPU pass over the 7,600-row test set, which costs nothing.
7. **Clean-checkout robustness (minor).**
   - `tests/test_evaluate.py:185-192` silently skips the seed-noise assertion when neither `hpo_seeds.json` nor the summary exists. It should assert that the summary exists.
   - The untracked files must be committed, or gaps 2–4 from 20261130 reopen.

## Verified claims

- **Full-data confusion matrix**, from the committed `llm_cascade_rows_20261126.jsonl` (1,000 bounded-test rows):
  - Rows [[236,2,9,3],[1,247,1,1],[5,1,230,14],[6,0,11,233]], so Business→Sci/Tech = **14/250**.
  - Accuracy 0.946, which matches the `metrics.json` `full_120k` value of 0.9460.
  - The figure JSON, the PNG, and the test assertion `z[2][3]==14` all agree. **Match.**
- **HPO summary** (`reports/hpo_selection_summary.json`):
  - Δ 0.00731, CI [−0.00479, +0.02043], seeds 0.8953 / 0.8852 / 0.8926, mean 0.8910, std 0.0042.
  - These match `story.yaml:127-153` and `README.md:240-258`. **Match.**
- **Binomial interval:** 1.96·√(0.946·0.054/1000) = 0.0140, which supports the ±1.4 pp claim. **Match.**
- **DistilBERT reference:** the HF API model-index gives AG News test accuracy 0.9439473684 (unverified flag). **Match** with "94.39%".
- **int8 relabel:** "int8 − fp32 = +0.0010" is consistent with `latency_probe.json` (0.9637 − 0.9627). **Match.**
- **Showcase registry:** `staticRegistry.ts:385` lists `confusion_matrix_full_data`. It replaces `per_class_f1_comparison` in the story figure list.
- **Unchanged since 20261130:** all bounded ladder, scale ladder, cascade, replication, and latency numbers. They were spot-checked through the unchanged artifacts.

## Prior gaps (20261130): status on this tree

| # | Gap | Status |
|---|---|---|
| 1 | DVC DAG overlap (exit 255) | Excluded (owner decision). Still 255. |
| 2 | Test fails on a clean checkout (`hpo_seeds.json`) | **Closed** once `hpo_selection_summary.json` is committed. Note the silent-skip fallback (gap 7). |
| 3 | Headline claims without a committed source | **Mostly closed**: HPO CI, seed stats, and full-data 14/250 are now sourced. ECE was retracted in the story but survives elsewhere (gap 1). 24/15 survives in README/docs (gap 2). |
| 4 | Public-page visuals | **Closed**: the docs embed the scale ladder, cascade, and full-data matrix, and the README no longer links dead HTML. |
| 5 | Architecture-matched SOTA | **Closed (copy)**: DistilBERT 94.39% plus the ±1.4 pp interval. The reference is weak (gap 6). |
| 6 | Stale artifact and copy | **Open**: `llm_cascade.json` provenance, keyword-first router, `docs:8`. |
| 7 | Statistical framing of the cascade | **Open**: no committed-delta CI, risk-coverage not surfaced. |

## Gates and tests run

| Command | Exit | Result |
|---|---|---|
| `.venv/bin/python -m pytest -q -p no:cacheprovider -o addopts="" tests` (in 04, working tree) | 0 | 94 passed, 25.7 s. |
| `uv run --offline dvc dag` (repo root) | 255 | Same 04 overlap (excluded). |
| `python3 scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| Inline `python3` recompute over the committed JSONL | 0 | Confusion matrix, accuracy, binomial half-width. |
| `curl` of the HF model API for `Realgon/distilbert_agnews_padding70model` | 0 | Read-only check of the reference value. |

Only this review file was written. No git mutations, `dvc repro`, `seal_read`, training, benchmarks, or paid calls were run.
