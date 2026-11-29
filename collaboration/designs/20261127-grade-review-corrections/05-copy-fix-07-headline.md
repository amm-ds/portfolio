# Copy fix: project 07 headline (follow-up to the correction round)

Date: 2026-11-27. For Kimi. Copy only: no metric, figure, or code change.

## Why

Item 8 restated the 07 headline from 28.3% to 15.0% against the
timestamp-aligned same-hour-yesterday baseline. The story, README and project
page were updated. Three site-level places still carry the old 28.3% with the
old "same hour yesterday" or "persistence" label.

## Edits

1. `docs/index.md:10`: replace "**−28.3% forecast error** vs the "same hour
   yesterday"" with "**15.0% lower forecast error** than an aligned same-hour-yesterday baseline".
   Keep the rest of the sentence.
2. `docs/llms.txt:26`: replace "−28.3% vs persistence" with "15.0% lower error
   vs aligned same-hour-yesterday".
3. `docs/projects/index.md` (07 row, "Pinned:" clause): replace
   "−28.3% demand error on 41.2M trips" with "15.0% lower demand error than the aligned same-hour-yesterday baseline on 41.2M trips".
   Then regenerate with `gen_story_short` so the short cell matches, and run
   `check_short_copy --check`.

## Do not change

- The tables that say "vs stored 25 h lag" (`docs/projects/07-open-data-mobility.md:55`,
  `projects/07-open-data-mobility/README.md:67`, `story.yaml:373`). They are
  correctly labelled and show the old comparison on purpose.

## Gates

Run after the edits: `check_short_copy --check`, `gen_story_short --check`,
`gen_static_registry --check`, `lint_story_language.py`, `check_headline_numbers.py`,
`check_docs.py`, `mkdocs build --strict`, `git diff --check`.
The `stamp_metrics_meta --check` failure is the expected staleness and stays.

## Report back

The exact lines changed, and the exit code of each gate above.
Do not commit. Do not run `dvc repro` for any project.
