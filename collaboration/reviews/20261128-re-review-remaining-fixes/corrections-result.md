# Corrections result: Forecast Workbench stale champion fixture

Date: 2026-11-29. Scope: `apps/showcase-web/src/__tests__/ForecastWorkbench.test.tsx`
only. No product copy, metric, or registry change. No git mutations; owner commits.

## Per-change outcome

| change | status |
|---|---|
| Mock line 62 `convex_ensemble.wrmsse` 0.6161 → 0.6211 | done |
| Mock lines 76–78 (`champion_wrmsse`, `wrmsse_champion.wrmsse`, `absolute_ensemble_wrmsse`) → 0.6211 | done |
| Mock line 80 `diff` −0.2768 → −0.2718; `rel` −0.31 → −0.304 (unasserted consistency fix) | done |
| Line 294 `toContain("0.6161")` → `toContain("0.6211")` | done |
| Line 626 evidence `official WRMSSE 0.6161` → `official WRMSSE 0.6211`, `gap −31.0%` → `gap −30.4%` | done |
| Line 289 regex `/committed pooled WRMSSE −0\.2768/` → `/committed pooled WRMSSE −0\.2718/` (chip is computed from the mock at line 62: 0.6211 − 0.8929) | done |
| Line 615 (−0.2328, different assertion pair) | left alone per owner instruction |
| Earlier-blend disclosure (`ForecastWorkbench.tsx:427`) and its line-629 assertion | untouched, correct |
| `StorySection.test.tsx:344–356` negative assertion | untouched, still valid |

## Verification

- Before the edit: the suite passed **18/18** on the stale fixture (the tile
  rendered the mock's 0.6161, so the assertions held only because of the mock).
- After the edit: the same suite passes **18/18**.
- `grep -n "0\.2768" src/__tests__/ForecastWorkbench.test.tsx` → no hits.
- `grep -rn "0\.6161" apps/showcase-web/src` → only the four allowed hits:
  the component's earlier-blend disclosure at `ForecastWorkbench.tsx:427`,
  the line-629 test assertion, and `StorySection.test.tsx:344,356` (the
  negative assertion).
- `npm test`: exit 0 (full suite).
- `npm run lint`: exit 0.
- `npm run build`: exit 0.
- `gen_static_registry --check` / `check_short_copy --check`: not affected
  (test-only change; the last run of both after this wave's edits passed).

The page itself was always correct: it renders the champion from the payload.
