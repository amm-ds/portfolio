# 04 · NLP classification — post-wave re-review (Opus, read-only)

Project: 04-nlp-classification (AG News, DistilBERT + selective LLM cascade)
Prior grade (record): 8.6 (CONSOLIDATED); post-corrections re-review 8.7
Reviewed tree: working tree on top of `afe67bc8`, uncommitted wave edits to `story.yaml`, `README.md`, `DESIGN.md`, `docs/projects/04-nlp-classification.md`.

Sub-scores: C 8.3 · L 8.5 · R 8.2 · Q 8.8 · S 8.0 · T 8.7 · V 8.3
Axes: Contents 8.4 = (8.3+8.5)/2 · Results 8.1 = (8.2+8.0)/2 · Technologies 8.75 = (8.8+8.7)/2 · Visualizations 8.3
Overall: (8.4 + 8.1 + 8.75 + 8.3) / 4 = 33.55 / 4 = 8.3875 → **8.4**
Verdict vs prior: **down** (8.7 → 8.4). The wave fixed the earlier copy problems: the interval is now attributed to the replication, and the adoption gates match `llm_cascade.py`. This pass found a new problem. The "validation" split used to fit the cascade threshold is mostly training data for the full-data model.

## New material finding: the cascade "validation" split is mostly in-sample

`llm_cascade.py:309-311` loads `cfg.val_dir`. That is the bounded 400-row validation split, drawn from the 120k AG News train portion (`data.py:207-209`). The full-data model trains on 108k rows of the same 120k (`data.py:50-57`, `stratified_split(full_train, 0.1, seed=44)`). I rebuilt both splits from the local HF cache, read-only:

- 400 bounded-validation rows: **356 (89%) are in the full-data model's training set**, and 44 are in its own 12k validation.

So τ=0.6, the "validation 0.9602" row, and the replication's validation-based "selects transformer" decision all rest on rows the model was trained on. That explains why validation macro-F1 is 0.960 while the model's own 12k validation scores 0.9464 (`history_fulldata.json`) and bounded test scores 0.946. Test and fresh are not contaminated, so the test and fresh deltas remain fair. However, the copy repeatedly says the threshold is "fitted on validation only", which implies held-out data. Examples: `story.yaml:224`, `story.yaml:411`, `story.yaml:486`, `docs/projects/04-nlp-classification.md:63`, `README.md:71-77`, and the figure subtitle in `llm_cascade.py:293`.

## Why each sub-score is below 9.0

- **C 8.3:** The structure is complete (background through protocol), and claims map to artifacts. But the cascade method section describes a held-out threshold fit that did not happen. The replication caveat is repeated about six times, which buries the one decision a reader needs.
- **L 8.5:** The linter is clean for 04 (0 errors and 0 warnings for this story). Remaining problems:
  - The docs lead sentence "holds only within the 0.003 replication tolerance" (`docs:8`) is ambiguous: the decision flips even though the divergence is inside the tolerance.
  - The validation delta appears as both `+0.00005` (`story.yaml:224`) and `+0.0001` (`story.yaml:235,333,350`). The actual value is +0.000052.
  - "Cost ($/1k preds) 0.0654" for a *local* DistilBERT (`docs:119-124`, `story.yaml:448-452`) reads as a real token bill. It is a hypothetical rate-card figure based on tokenizer counts.
- **R 8.2:** Every headline number I checked recomputes exactly (list below). Paired CIs, McNemar, seeds, and negative results are reported honestly. Below 9 because:
  - The threshold and the validation row are in-sample (89%).
  - The fresh-holdout numbers other than the full-data model's 0.9529 (0.8785, 0.8962, 0.9031, 0.9074, 0.9061, 75.4%, 0.0105, and the fresh scale ladder) still live only in gitignored `reports/fresh_holdout.json`. This is disclosed at `story.yaml:383-386` but not fixed.
  - The int8 quality figure (0.9635) comes from bounded-train rows that the full model saw in training. It sits in the same column as test scores (`docs:124`).
  - The committed cascade delta has no interval of its own. The only interval comes from a different run.
- **Q 8.8:** The package is typed (`py.typed`), uses a pydantic config, DVC stages, 15 test modules, and seeded splits. There are no hardcoded secrets. Below 9 because the headline `distilbert_full_120k` and scale-ladder training are manual CLI runs outside `dvc.yaml`. Also, no test asserts that the cascade-fit split is disjoint from the routed model's training rows, which is the bug above.
- **S 8.0:** The XLNet reference is correct: 4.45 error, about 95.5% accuracy. The article does not give a DistilBERT-matched public reference. Public DistilBERT AG News cards report about 94.4% on the full 7,600-row test set. The 1,000-row subset has roughly a ±1.4 pp binomial 95% interval, so the article cannot say whether it matches or trails published results. It says "not comparable" without quantifying why.
- **T 8.7:** Strong practices: a hand-written training loop, temperature scaling, persisted per-row LLM decisions, a paired bootstrap, McNemar, risk-coverage/AURC, and a latency probe with a declared rate card. Gaps: no model card, int8 evaluated on in-sample rows, and the cost column applies an API meter to a local model.
- **V 8.3:**
  - The cascade figure draws the *replication's* delta interval onto the *committed* cascade bar (`llm_cascade.py:256-281`). It mixes two runs, and on a `yaxis_range=[0,1]` axis both the deltas and the whiskers are invisible.
  - `confusion_matrix_selected` and `per_class_f1_comparison` show the bounded 0.901 model, not the 0.946 headline model.
  - The docs page embeds only `training_curve` and `confusion_matrix_selected`. No figure shows the headline cascade or the scale result.

## Remaining gaps to 9.0 (ranked)

1. **Cascade threshold fitted on training rows.**
   - Where: `src/nlp_classification/llm_cascade.py:309-311`
   - Fix: fit τ on held-out full-data validation rows, either the 12k `load_full_train(cfg, None)[1]` split or the 44 rows of the bounded split that are disjoint from training. Re-score test and fresh. This is a new run with hosted LLM cost of about $0.03.
   - Copy-only alternative: disclose the 356/400 overlap, and relabel the validation row "in-sample for the full-data model" at `story.yaml:224-229`, `story.yaml:406`, `story.yaml:486`, `docs/projects/04-nlp-classification.md:63`, `README.md:71`, and the subtitle at `llm_cascade.py:293`.
   - Also add a test that asserts the fit split is disjoint from the model's training rows.
2. **Fresh numbers only in gitignored files.**
   - Where: `reports/.gitignore:13` (`/fresh_holdout.json`)
   - Fix: un-ignore and commit `reports/fresh_holdout.json`, or drop the uncommitted fresh numbers from `story.yaml:390-399`, `story.yaml:430-439`, and `docs:68-69`. Copy or commit only.
3. **No DistilBERT-matched SOTA comparison.**
   - Where: `docs:137-139`, `story.yaml:356-358`
   - Fix: add a sentence citing a public DistilBERT AG News full-test result (about 94.4%) and the subset's ±1.4 pp interval. Better: score `distilbert_full_120k` once on the full 7,600-row test (a local CPU inference run of about 70 s) and report it beside XLNet's 95.5%.
4. **int8 row is in-sample and on a different basis.**
   - Where: `docs:124-127`, `reports/latency_probe.json` (`int8_quality`)
   - Fix: replace the absolute 0.9635/0.9637 with "int8 − fp32 = +0.0010 on the same 2,000 training rows (in-sample)". Or rerun the int8 quality check on bounded test (local inference, no hosted cost).
5. **Cost column mislabels local inference.**
   - Where: `docs:119-123`, `story.yaml:448-452`
   - Fix: rename the column "hypothetical API-equivalent $/1k (rate card × tokenizer counts)" or set it to 0 for local models with a note. Copy only.
6. **Cascade figure mixes runs and hides the deltas; the headline figures show the wrong model.**
   - Where: `llm_cascade.py:256-291`, `story.yaml:301`, `docs:102-111`
   - Fix:
     - Plot the delta and its CI per run on a zoomed axis: committed point delta, replication delta with its interval, and the zero line.
     - Add the full-data model's confusion matrix (14/250) beside the bounded one.
     - Embed `scale_ladder` and `llm_cascade_comparison` PNGs on the docs page.
   - Type: new analysis, no new run (rows are committed).
7. **Copy clean-ups.**
   - Fix: write the validation delta as `+0.00005` everywhere (`story.yaml:235,333,350`). Rewrite `docs:8` as "The replication's fresh cascade score differs by 0.0020 (inside the 0.003 tolerance), yet its decision flips to transformer." Remove repeated replication paragraphs so each section states the caveat once. Copy only.

## Verified claims (recomputed from committed files)

- Cascade (committed `llm_cascade.json`): fresh delta 0.9539265 − 0.9529432 = +0.00098 (+0.001). Bounded-test delta +0.0029916 (+0.0030). Validation delta +0.000052. Cost 9,807 × $1/M + 3,466 × $4/M = $0.023671. **Match.**
- Replication from `llm_cascade_rows_20261126.jsonl` (2,400 rows, my own F1 and exact McNemar):
  - Fresh 0.9529432 → 0.9518851 (Δ −0.0010582); b = 6, c = 7, p = 1.000.
  - Validation 0.9601531 → 0.9576663.
  - Test Δ +0.0010.
  - Routed counts 6/16/22. All routed confidences are below 0.6 (max 0.59995).
  - **Match.**
- Scale ladder (`metrics.json`): 0.9019 → 0.9170 → 0.9331 → 0.9460, which gives +1.51 / +1.61 / +1.29. CPU/MPS twin 0.9021 − 0.9019 = 0.0002. **Match.**
- Keyword speed "~40×": 4,477.8 / 112.5 = 39.8. **Match.**
- Probe history: epoch 3 peak 0.9477, then validation loss rises (0.1609 → 0.1774). The headline final score is 0.9464. **Match.**
- Fresh values against the local gitignored `fresh_holdout.json`: 0.8785, 0.8962, 0.9031, 0.9074, 0.9529. Fresh ladder +1.52 / +2.09 / +1.01. HPO fresh CI [−0.0025, +0.0161]. **Match, but not committed.**

## Unverified or contradicted

- **Contradicted:** "threshold fitted on validation only" implies held-out data, but 356/400 validation rows are full-model training rows. See `story.yaml:224`, `docs:56-63`, and `llm_cascade.json` provenance `routing_fit`.
- **Unverifiable from committed files:** ECE 0.0360 → 0.0227 and T = 0.927 (`story.yaml:160`, `story.yaml:338`) appear only in `DESIGN.md:115` and gitignored `selection.json`. HPO values 0.8953 / 0.8910 ± 0.0042 come from gitignored `hpo_study.json` and `hpo_seeds.json`.

## SOTA check (searched 2026-11-29)

- XLNet, AG News error 4.45 (about 95.5% accuracy): [arXiv 1906.08237](https://arxiv.org/abs/1906.08237), [HyperAI AG News leaderboard](https://hyper.ai/en/sota/tasks/text-classification/benchmark/text-classification-on-ag-news). The citation is correct. The gap is about 1 pp versus 0.946, but that is inside the ±1.4 pp subset interval. The article says "not comparable" but does not quantify why.
- [NLP-progress](https://nlpprogress.com/english/text_classification.html) lists XLNet at 4.49, a minor discrepancy that does not affect the copy.
- DistilBERT on AG News, full test: [Realgon/distilbert_agnews_padding70model](https://huggingface.co/Realgon/distilbert_agnews_padding70model) reports 0.9439 on the test split. [textattack/distilbert-base-uncased-ag-news](https://huggingface.co/textattack/distilbert-base-uncased-ag-news) reports 0.9479 on its eval set. The project's 0.946 is on par with these architecture-matched results. The article does not say so.

## Tests/gates run

- `python3 scripts/lint_story_language.py` → exit 0. 14 stories, 0 errors, 5 warnings, none for 04.
- `uv run --offline pytest -q` in `projects/04-nlp-classification` → exit 0. 92 tests passed (counted from the progress dots; the repo's pytest config suppresses the summary line). The run took about 4 minutes.
- Read-only split-overlap check with `uv run --offline python`, using the local HF cache plus `data/val`: 356/400 overlap.

## Stop conditions hit

None blocking. I did not re-run training, the cascade, or any hosted call. I could not verify ECE, HPO, or temperature values from committed files because they are in gitignored files.
