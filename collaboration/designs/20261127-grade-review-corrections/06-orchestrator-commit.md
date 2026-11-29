# Orchestrator message: commit the grade-review correction round

Date: 2026-11-27. Branch `wave8-articles-truthfulness-2026-11-25`, HEAD `afe67bc8`.
Owner-approved. Commit only. Do not push until the owner says so.

## 1. Payload commit (one commit)

Stage these paths. They are the correction round, the owner's grade record, and the
review folder. Do not stage anything under `.env`, `reports/*.parquet` caches, or
`node_modules`.

- `collaboration/reviews/20261127-grade-review-all/` (RUBRIC, CONSOLIDATED, corrections-result, phase-corrections-gates)
- `collaboration/designs/20261127-grade-review-corrections/` (03 handoff, OPEN_QUESTIONS, 05 copy-fix, 06 this message)
- `projects/01-rag-agent/`, `projects/02-demand-forecasting/`, `projects/03-anomaly-detection/`,
  `projects/04-nlp-classification/`, `projects/05-ml-pipeline-churn/`, `projects/06-routing-optimization/`,
  `projects/07-open-data-mobility/`, `projects/08-inference-serving/`, `projects/09-agentic-workflows/`,
  `projects/10-uplift-experimentation/`, `projects/11-data-engineering/`, `projects/12-tabular-ml-lifecycle/`,
  `projects/13-model-serving/`, `projects/15-dynamic-pricing-rl/`
- `docs/` (projects/*.md, index.md, llms.txt, index.md)
- `README.md`, `apps/showcase-web/src/lib/storyShort.ts`
- `collaboration/reviews/20261126-grades-pass-5-close-to-9/phase-7-result.md` (SUPERSEDED note)

Message: `docs: grade-review corrections, 14 projects (copy, evidence, analysis keys)`

## 2. Restamp (separate commit)

1. `uv run python scripts/stamp_metrics_meta.py`
2. `uv run python scripts/stamp_metrics_meta.py --check` must exit 0.
3. Commit only the `_meta` changes. Expected artifacts: projects 02, 03, 07, 13, 15 (plus 12 if stale).
   Message: `chore(metrics): restamp _meta after grade-review corrections`

## 3. Project 15 specifics (do not change these)

- `reports/metrics.json` returns to the analysis-free artifact (MD5 `3403a7603e61b455649fcf8c9febef8b`, matching `dvc.lock`).
- The analysis lives in `reports/gap_by_slice.json` with its own stage `analyse_gap_by_slice`.
- The `dvc.lock` has no entry for that stage. Leave it that way. Do not run `dvc repro`, scoped or unscoped.

## 4. Do not

- Do not push or deploy until the owner says so.
- Do not run `dvc repro` for any project. It would re-read `seal_read`.
- Do not change `dvc.lock` by hand.

## 5. Report back

The two commit hashes, the `--check` exit code, and `git status` after both commits.
