# Grade review corrections — gate exit codes

Date: 2026-11-27. Branch `wave8-articles-truthfulness-2026-11-25`. Run once
after all edits (including the central short-version/lint fixes).

| gate | exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check .` | 0 |
| `uv run mypy libs projects apps` | 0 |
| `uv run python scripts/lint_story_language.py` | 0 |
| `uv run python scripts/check_headline_numbers.py` | 0 |
| `uv run python scripts/check_docs.py` | 0 |
| `uv run python scripts/check_short_copy.py --check` | 0 |
| `uv run python scripts/gen_static_registry.py --check` | 0 |
| `uv run python scripts/gen_story_short.py --check` | 0 |
| `uv run python scripts/stamp_metrics_meta.py --check` | **1 — expected** (stale `_meta` on the artifacts changed in this round: 02, 03, 07, 13, 15; the owner restamps after committing) |
| `uv run mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| `apps/showcase-web`: npm test | 0 |
| `apps/showcase-web`: npm run lint | 0 |
| `apps/showcase-web`: npm run build | 0 |

Per-project suites (run by each agent from its project dir with
`-o addopts=""`; all green, counts in `corrections-result.md`): 01: 190 ·
02: 214 · 03: 122 · 04: 92 · 05: 69 · 06: 176 · 07: 69 · 08: 18 ·
09: 107 · 10: 71 · 11: 47 · 12: 44 · 13: 36 · 15: 40.

## Findings fixed during the close-out sweep

- `check_short_copy` flagged that agents' short_version edits (04, 07, 01,
  06, 09) weren't mirrored into the root `README.md` / `docs/projects/index.md`
  cells (agents were forbidden to touch them) — aligned centrally.
- 01's short_version (342 chars) and roadmap detail (96 chars) exceeded the
  280/90 schema caps — trimmed with all required disclosures kept; 06's
  short_version trimmed 296 → 275.
- 02's duplicate-claim deletion stranded the rounded-range headline claim —
  `_m02_origins` re-keyed to one decimal (23.6%–41.6%), test updated.
- 07/09 background sections exceeded the 150-word first-section cap after
  the agents' edits — trimmed to the cap without losing the required
  clarifications (offset/issue-time wording for 07; hosted-tuned deadline +
  local-misses clarification for 09).

## Re-review fix wave (07-fixes-from-re-review.md) — final exit codes

Run after all re-review edits + the central mirror fixes. Execution base:
the uncommitted corrections-round working tree.

| gate | exit |
|---|---|
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `mypy libs projects apps` | 0 |
| `lint_story_language.py` | 0 |
| `check_headline_numbers.py` | 0 |
| `check_docs.py` | 0 |
| `check_short_copy.py --check` | 0 |
| `gen_static_registry --check` | 0 |
| `gen_story_short --check` | 0 |
| `stamp_metrics_meta --check` | **1 — expected** (02, 03, 07, 13, 15 artifacts changed; owner restamps after committing) |
| `mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| web npm test / lint / build | **0 / 0 / 0** (one earlier run had 1–2 flaky timing failures under concurrent sweep load — `App.test.tsx` routing and `ChurnSandbox.test.tsx` pointer events; both pass in isolation and the full suite passes **771/771** on a quiet run) |

Findings fixed during this sweep: 11's background overran the 150-word cap
after the parity edit (trimmed); 04's docs opening had the disclosure
sentences interleaved into the short_version (restructured); 09's docs
opening had lost the short_version when the repeated headline was removed
(restored); 03's short_version was 310 chars (trimmed to 279); the 06/09/03
cells were re-aligned after their agents' edits.

## Remaining fixes (20261128 handoff) — final exit codes

Run after all edits + the central mirror/generator fixes.

| gate | exit |
|---|---|
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `mypy libs projects apps` | 0 |
| `lint_story_language.py` | 0 |
| `check_headline_numbers.py` | 0 |
| `check_docs.py` | 0 |
| `check_short_copy.py --check` | 0 |
| `gen_static_registry --check` | 0 |
| `gen_story_short --check` | 0 |
| `stamp_metrics_meta --check` | **1 — expected** (02, 03, 07, 12, 13, 15 artifacts changed; the owner restamps after committing) |
| `mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| web npm test / lint / build | **0 / 0 / 0** (one earlier run had 1–2 flaky timing failures under concurrent sweep load — `App.test.tsx` routing and `ChurnSandbox.test.tsx` pointer events; both pass in isolation and the full suite passes **771/771** on a quiet run) |

Findings fixed during this sweep: 07's new render script needed a kaleido
type-ignore (mypy); 01's cells drifted after group D's short_version edit
(aligned + regenerated); 04's roadmap detail (100 chars) and 05's
short_version (439 chars) exceeded their caps (trimmed to 76 / 244); 03's
short_version trimmed to 279.

## Post-wave re-review (20261128 gap plan) — final exit codes (fresh run)

Re-run by Kimi after all edits + central mirror/generator fixes, replacing
the earlier section per the owner's note.

| gate | exit |
|---|---|
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `mypy libs projects apps` | 0 |
| `lint_story_language.py` | 0 |
| `check_headline_numbers.py` | 0 |
| `check_docs.py` | 0 |
| `check_short_copy.py --check` | 0 |
| `gen_static_registry.py --check` | 0 |
| `gen_story_short.py --check` | 0 |
| `stamp_metrics_meta.py --check` | **1 — expected** (02, 03, 07, 12, 13, 15 artifacts changed; the owner restamps after committing) |
| `mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| web npm test / lint / build | **0 / 0 / 0** (one earlier run had 1–2 flaky timing failures under concurrent sweep load — `App.test.tsx` routing and `ChurnSandbox.test.tsx` pointer events; both pass in isolation and the full suite passes **771/771** on a quiet run) |

Per-project suites (agent runs during the wave): 01: 189 · 02: 214 ·
03: 123 · 04: 93 · 05: 69 · 06: 176 · 07: 70 · 08: 19 · 09: 108 ·
10: 71 · 11: 49 · 12: 44 · 13: 43 · 15: 41.

Findings fixed during the wave: 07's short_version was 319 chars after
group F's edits (trimmed to 277 and mirrored to all four surfaces);
05's short_version (439) and 06's (296) trimmed; 04's roadmap detail (100)
trimmed to 76; staticRegistry regenerated (new figures).

## Keep-closing (20261128 keep-closing-gaps-plan) — final exit codes

Run after all edits + central mirror/generator fixes.

| gate | exit |
|---|---|
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `mypy libs projects apps` | 0 |
| `lint_story_language.py` | 0 |
| `check_headline_numbers.py` | 0 |
| `check_docs.py` | 0 |
| `check_short_copy.py --check` | 0 |
| `gen_static_registry.py --check` | 0 |
| `gen_story_short.py --check` | 0 |
| `stamp_metrics_meta.py --check` | 0 (all stamped artifacts valid) |
| `mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| web npm test / lint / build | **0 / 0 / 0** (one concurrent-load run had `npm test` = 1; the immediate re-run passes **771/771** — the same load-sensitive flake pattern as the previous wave, not a regression) |

Findings fixed during this wave: 04's orphaned `per_class_f1_comparison`
caption key removed; root `README.md` + `docs/projects/index.md` cells
aligned for 01 and 05; root README:60's "parity gate" → "post-run parity
check"; storyShort + staticRegistry regenerated.

## committed-rereview (20261130 cover-issues-plan) — final exit codes

Run after all 8 groups (`A`–`H`) + central generator/mirror fixes.

| gate | exit |
|---|---|
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `mypy libs projects apps` | 0 |
| `lint_story_language.py` | 0 (`14 stories — 0 errors, 0 warnings`) |
| `check_headline_numbers.py` | 0 (`24 claims checked, 0 finding(s)`) |
| `check_docs.py` | 0 |
| `check_short_copy.py --check` | 0 (`42 surfaces across 14 stories`) |
| `gen_static_registry.py --check` | 0 |
| `gen_story_short.py --check` | 0 |
| `check_diagram_fences.py` | 0 (`71 fences, 77 registered specs, 0 unresolved`) |
| `stamp_metrics_meta.py --check` | 0 (`17 artifacts carry a valid _meta`) |
| `mkdocs build --strict` | 0 |
| `git diff --check` | 0 |
| web `npm test` / `npm run lint` / `npm run build` | **0 / 0 / 0** (`56` test files passed, `vite build` succeeded) |

Findings fixed during central close-out: `07-open-data-mobility` `short_version` (trimmed to `<= 280` chars and mirrored to `README.md`, `docs/projects/index.md`, `docs/projects/07-open-data-mobility.md`), `07` `background` word count (`164` → `< 150`), `07` `roadmap.1.detail` and `08` `roadmap.{1,3}.detail` (`<= 90` chars), `06` `README.md` + `docs/projects/index.md` short-copy alignment, and `storyShort.ts` + `staticRegistry.ts` regenerated.
