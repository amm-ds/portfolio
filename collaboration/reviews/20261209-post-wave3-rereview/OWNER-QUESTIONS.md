# Owner questions: post-Phase-2 / Wave-3 re-review (2026-12-09)

One decision per question. None of these has been acted on. F-numbers refer to `GRADES.md` in this folder.

## Carried over from 12/04 and still unanswered

- **Q1. Rounding.** 12/04 Q1 asked whether axes are rounded before the overall.
  - At `484c4aca`, the round-first convention changes no grade, so the question is moot this round.
- **Q2. Record column.** Should CONSOLIDATED's Record column move to these 12/09 scores?
  - 05, 10 and 13 would go down from 9.0 to 8.7, 8.9 and 8.9.
  - 07 would go up from 8.2 to 8.8.
- **Q3. Project 15 hold.** It has scored above 9.0 on five reviews in a row (9.1, 9.1, 9.2, 9.3, 9.3). Should the hold be lifted?

## New this round

- **Q4. F4: DVC lock vs `_meta` restamp.** The `_meta` restamp makes every `metrics.json` differ from its `dvc.lock` md5, so `dvc status` shows all evaluate stages as modified. Pick one:
  - (a) Move `_meta` to a sidecar file that DVC does not track.
  - (b) Re-run `dvc commit` after each restamp.
  - (c) Accept it, and document that lineage is checked by `stamp_metrics_meta.py --check` and not by the lock.
- **Q5. F1: 07 validation split.** Approve a design and handoff for this? It would:
  - make the HPO, early-stopping and selection split temporal (`tune.py`, `arms.py`, `model.py`);
  - add a regression test (`val.ts.min() > fit.ts.max() + 24h`);
  - re-run HPO, selection and `val_paired_intervals.py`;
  - rewrite the "embargoed temporal validation" copy.

  Correction after deeper checks: the test split is clean, but re-tuning on a correct split refits the served model, so **the headline (4.68 MAE, −8.4% / −15.0%) and the serving choice may both change**. HPO currently sees only zones 187–265. This is the only regression this round. Option B (copy-only retraction, no re-run) is in `../../designs/20261209-post-wave3-fixes/01-design-brief.md`.
- **Q6. F2: 01 copy.** Reword `story.yaml:210`, `README.md:269-273` and docs `:233-237` to say the paired replay measured S3 at 88/92 and 0.891, one question more than the promotion run? Copy only, no run.
- **Q7. F3: 10 MDE copy.** Replace `README.md:54-56` with the stored `analysis.power.mde` (0.20 pp, control-variance form), and keep 0.26 pp only as the unpooled alternative? Copy only.
- **Q8. F5: 13 slope title.** Retitle `backend_comparison_slope` to state the direction, for example "Native p50 is lower at every concurrency (ONNX ×1.20–×1.84)", and fix "x-labels" to "point labels"? This is a figure-code change plus a PNG re-render.
- **Q9. F6 and F7: hygiene.**
  - Drop the raw bootstrap vectors from 05 `metrics.json`.
  - Add DVC stages or tests for the four Phase 2 scripts.
  - Pin the HF `revision` in `sota_reference.py`.

  These can be done all together or not at all.

## Still-open plan items (unchanged; each needs its own yes)

R3 (02), R7 (03), R9 (01), R10 (13), O2 (02). Of these, R10 is the cheapest route to 9.0 for 13, together with Q8.
