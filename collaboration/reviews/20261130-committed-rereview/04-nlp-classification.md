# 04 · NLP classification — committed-tree re-review (read-only)

Date: 2026-11-30
Tree: committed HEAD `2c23aa20`, exported with `git archive` (the working tree has uncommitted 04 edits, which were not graded).
Prior record: 8.4 (20261128 post-wave re-review).

## Scores

| Axis | Sub-scores | Score | One-line reason |
|---|---|---|---|
| Contents | C 8.5 · L 8.8 | **8.65** | C: the story is complete, and the 89% in-sample τ disclosure is now consistent across README, docs, story, and figure. But the replication caveat is still repeated about six times, and the protocol describes a stale keyword-first router. L: cost, int8, and in-sample limits are labeled honestly. The docs lead is still ambiguous, and the SOTA gap is not quantified. |
| Results | R 8.4 · S 8.2 | **8.3** | R: every committed headline number recomputes exactly. ECE, HPO CI/seed std, and the 24→15→14 confusion counts have no committed source, and one is cited to a DESIGN.md that does not contain it. S: the paired bootstrap and exact McNemar recompute. The committed delta has no interval of its own, τ is fit in-sample, and there is no architecture-matched public reference. |
| Technologies | Q 8.5 · T 8.7 | **8.6** | Q: 92/93 tests pass on a clean committed checkout. One test reads a gitignored file, and root `dvc dag` still exits 255 on the 04 output overlap. T: the hand-written loop, temperature scaling, persisted per-row LLM decisions, the latency probe, and the risk-coverage module fit the problem well. The headline full-data training sits outside DVC. |
| Visualizations | V 8.5 | **8.5** | The cascade figure now has a zoomed fresh-delta panel with the replication CI, and the titles state their own data (test-checked). The docs page embeds only 2 of 8 figures, no full-data confusion matrix is committed, and the README figure links point to gitignored HTML. |

**Overall = (8.65 + 8.3 + 8.6 + 8.5) / 4 = 34.05 / 4 = 8.5125 → 8.5** (up from 8.4).

## Gaps to 9.0 (ranked)

1. **The DVC DAG is broken by the 04 output overlap (still present).**
   - Where: `projects/04-nlp-classification/dvc.yaml:98` (the `evaluate` stage outputs `reports/figures`) overlaps `dvc.yaml:114` (the `llm_cascade` stage outputs `reports/figures/llm_cascade_comparison.json`).
   - Effect: root `uv run --offline dvc dag` exits **255** with "overlap and are thus in the same tracked directory". This blocks DAG and repro checks for the whole repo, not only 04.
   - Fix (config only, no run): move the cascade figure out of `reports/figures/`, for example to `reports/cascade/llm_cascade_comparison.json`, and update `llm_cascade.py`, the showcase registry, and the test path. Alternatively, list the evaluate figures individually instead of the whole directory.
2. **A committed test fails on a clean checkout.**
   - Where: `tests/test_evaluate.py:185` reads `reports/hpo_seeds.json`, which is gitignored (`reports/.gitignore:10`).
   - Effect: `test_committed_figure_titles_state_their_own_data` raises `FileNotFoundError` on the committed tree. It passes only on the author's machine, which has the local file.
   - Fix: commit a small `hpo_seeds.json` summary (std, per-seed bests), or skip that clause when the file is absent.
3. **Some headline claims have no committed source.**
   - `story.yaml:405-408` cites `DESIGN.md` for the Business→Sci/Tech curve "24/250 → 15/250 → 14/250", but committed `DESIGN.md` contains none of those counts. The same 14/250 appears at `README.md:222`, `README.md:280`, `README.md:283`, and `docs/projects/04-nlp-classification.md:110`. The full-data confusion matrix exists only as an untracked file (`reports/figures/confusion_matrix_full_data.json`).
   - ECE 0.0360→0.0227 and T=0.927 (`story.yaml:157`, `story.yaml:331`, `story.yaml:446`) are prose-only in `DESIGN.md:113-114`. The underlying `selection.json` is gitignored.
   - The HPO paired CI [−0.0048, +0.0204] and the seed mean 0.8910 ± 0.0042 (`docs:51-53`, `story.yaml:127-153`) come from gitignored `selection.json` and `hpo_seeds.json`. `README.md:240` cites `reports/hpo_study.json` without the "local, not committed" note it uses elsewhere.
   - Fix: commit small JSON summaries (selection CI, calibration T/ECE, seed stats, full-data confusion matrix), or soften and remove these claims.
4. **Visuals do not show the headline model or the cascade on the public page.**
   - `docs/projects/04-nlp-classification.md:103` and `docs/projects/04-nlp-classification.md:112` embed only `training_curve` and the bounded `confusion_matrix_selected` (the 0.901 model). The `scale_ladder` and `llm_cascade_comparison` PNGs are not committed under `docs/assets/projects/04-nlp-classification/`.
   - The `README.md:421-427` figure table links `reports/figures/*.html`, which is gitignored (`reports/.gitignore:12`). Those links are dead on GitHub.
5. **No architecture-matched SOTA reference.**
   - Where: `docs/projects/04-nlp-classification.md:141-143`, `story.yaml:350-352`, `README.md:325-327`.
   - Problem: these cite only XLNet (about 95.5%) and say "not comparable". Public DistilBERT AG News full-test results are about 94.4–94.8%, and the 1,000-row subset's binomial 95% half-width is about ±1.4 pp. Stating both would show that 0.946 is on par.
   - Better fix: a single local CPU inference pass over the full 7,600-row test set.
6. **The committed artifact and some copy are stale.**
   - `reports/llm_cascade.json:5`: provenance `routing_fit` still says "validation only" with no in-sample note, even though the current code (`llm_cascade.py:435`) writes the disclosure.
   - `story.yaml:453-456` (Protocol) and `story.yaml:490` (key concepts) describe a "keyword-first router" with a bounded-transformer leg. Its evidence lives in gitignored `fresh_holdout.json`, which the story says it omits (`story.yaml:377-380`). This confuses the selected-cascade narrative.
   - `docs/projects/04-nlp-classification.md:8`: "holds only within the 0.003 replication tolerance" is still ambiguous. The decision flips even though the 0.0020 divergence is inside tolerance.
7. **Statistical framing of the committed cascade.**
   - The committed +0.001 fresh delta has no paired interval of its own. Only the replication's interval exists. The committed run's per-row decisions were not persisted.
   - The committed risk-coverage analysis (`reports/risk_coverage/metrics.json`: AURC 0.0068, CI [0.0037, 0.0106], risk 0.0093 at 75% coverage) is not surfaced anywhere in the README, docs, or story. It is the natural justification for τ.
   - Not counted as a gap per owner decision: the τ refit on held-out full-data validation (a Part B run).

## Verified claims (recomputed from committed files)

- **Bounded ladder** (`reports/metrics.json`): naive 0.2500/0.1000, random 0.2540/0.2533, TF-IDF 0.8720/0.8714, encoder_b 0.8980/0.8982, distilbert 0.9020/0.9021, tuned 0.9010/0.9011, full_120k 0.9460/0.9460. **Match.**
- **Gains vs the random floor:** +61.8 / +64.5 / +64.9 / +69.3 pp. **Match.**
- **Scale ladder:** 0.9019 → 0.9170 → 0.9331 → 0.9460, which gives +1.5 / +1.6 / +1.3. The CPU/MPS twin differs by 0.0002. **Match.**
  - Rung validation F1 (`history_scale_*.json`): 0.8849 / 0.9120 / 0.9320. **Match.**
  - Wall-clock (`scale_meta_*.json`): 84.2 / 291.8 / 994.6 s. **Match.**
- **Committed cascade** (`reports/llm_cascade.json`):
  - Validation 0.9601531 → 0.9602051 (+0.00005, 6 reviews). Test 0.9460236 → 0.9490153 (16 reviews). Fresh 0.9529432 → 0.9539265 (22 reviews).
  - 96.933 s review latency. $0.023671 = 9,807 × $1/M + 3,466 × $4/M.
  - **Match.**
- **Replication** (my recompute from the 2,400 rows in `llm_cascade_rows_20261126.jsonl`):
  - Validation 0.9601531 → 0.9576663. Test 0.9460236 → 0.9470398. Fresh 0.9529432 → 0.9518851 (Δ −0.0010582).
  - Exact McNemar b=6, c=7, p=1.000.
  - My independent 2,000-resample bootstrap gives [−0.0083, +0.0061], against the committed [−0.0081, +0.0060]. The small difference comes from the RNG.
  - All routed rows have confidence < 0.6, and routing equals `confidence < 0.6` on every row.
  - Divergence from the committed fresh cascade score is 0.0020, inside the 0.003 tolerance.
  - **Match.**
- **Cascade figure** (`reports/figures/llm_cascade_comparison.json`): the bars match `llm_cascade.json`. The lower panel plots the committed delta +0.00098 and the replication delta −0.00106 with its CI on a zoomed axis [−0.0095, +0.0074]. The subtitle discloses 356/400 in-sample. **Match.** (Prior gap 6 is partly closed.)
- **Latency** (`reports/latency_probe.json`):
  - Sizes: 0.5 / 255.5 / 255.5 / 132.3 MB. p50: 0.2 / 9.0 / 8.7 / 13.2 ms. Throughput: 4477.8 / 110.7 / 112.5 / 77.6 pred/s.
  - $/1k: 0 / 0.0656 / 0.0654 / 0.0654.
  - int8 0.9635/0.9637 on 2,000 bounded-train rows. fp32 0.9627, Δ +0.0010.
  - The ~40× claim: 4477.8 / 112.5 = 39.8.
  - **Match.** The in-sample label is present at `docs:120-130`.
- **Training histories:** headline validation F1 0.9433 → 0.9464, epoch-2 time not checked (`history_fulldata.json`). The probe gives 0.9407 → 0.9474 → 0.9477 → 0.9471, with validation loss 0.1566 → 0.1609 → 0.1774 (`history_probe4.json`). **Match.**
- **Misclassification examples:** bounded selected-model accuracy 0.901, F1 0.9010576, top pair Business→Sci/Tech 25 (`misclassification_examples.json`). The `confusion_matrix_selected.json` Business row is [4, 1, 220, 25]. **Match.**
- **HPO figure:** best validation 0.8953 over 12 trials (`hpo_history.json`). **Match.**
- **Risk-coverage:** fresh macro-F1 recomputed as 0.9529432, matching committed (`risk_coverage/metrics.json`).
- **Not verifiable from committed files:**
  - ECE 0.0360 → 0.0227 and T=0.927 (prose only in DESIGN.md).
  - HPO CI [−0.0048, +0.0204].
  - Seed stats 0.8910 ± 0.0042.
  - The 24/15/14 confusion curve.
  - Full-data 14/250.

## Prior gaps: status at HEAD

| # | Gap | Status |
|---|---|---|
| 1 | In-sample τ fit | Closed by copy-only disclosure (the refit is excluded per owner). |
| 2 | Fresh numbers only in gitignored files | Closed: those numbers were dropped. |
| 3 | DistilBERT-matched SOTA | Open. |
| 4 | int8 in-sample | Closed (labeled). |
| 5 | Cost column | Closed (relabeled "hypothetical API-equivalent"). |
| 6 | Figures | Partly closed: the cascade delta panel was added; the docs embeds and the full-data confusion matrix are still missing. |
| 7 | Copy | Partly closed: +0.00005 is now consistent; `docs:8` is still ambiguous. |

## Gate/tests run

| Command | Exit | Result |
|---|---|---|
| `git archive HEAD projects/04-nlp-classification docs/projects/04-nlp-classification.md \| tar -x -C <scratchpad>/head` | 0 | Read-only export of the committed tree. |
| `uv run --offline dvc dag` (repo root) | **255** | ERROR: `projects/04-nlp-classification/reports/figures` (evaluate) and `.../reports/figures/llm_cascade_comparison.json` (llm_cascade) overlap. |
| `PYTHONPATH=<export>/src .venv/bin/python -m pytest -q -p no:cacheprovider -o addopts="" tests` (in the exported 04 tree) | **1** | 92 passed, 1 failed: `test_evaluate.py::test_committed_figure_titles_state_their_own_data`, `FileNotFoundError` for `reports/hpo_seeds.json` (gitignored). 42 s. |
| `python3 scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. Note: this ran on the working tree, not HEAD. |
| Inline read-only `python3` recompute scripts | 0 | Over committed JSON/JSONL (F1, McNemar, bootstrap, latency, ladder). |

No repo files were edited. No git mutations, `dvc repro`, `seal_read`, hosted or paid calls, or benchmarks were run.
