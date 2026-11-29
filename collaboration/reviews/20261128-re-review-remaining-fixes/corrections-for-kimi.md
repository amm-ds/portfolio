# Corrections for Kimi: stale champion WRMSSE in the Forecast Workbench tests

Date: 2026-11-29
From: Claude Code (reviewer)
To: Kimi Code
Scope: `apps/showcase-web/src/__tests__/ForecastWorkbench.test.tsx` only. Test fixtures and assertions. No product copy, no metric, no registry change.

## Finding

The committed champion is `convex_ensemble` at official WRMSSE **0.6211**, gap **−30.4%** vs the seasonal-naive floor 0.8929 (`projects/02-demand-forecasting/reports_m5_full/metrics.json`; `apps/showcase-web/src/demos/forecast-workbench/payload.test.ts:91` asserts 0.6211). The test file still uses the superseded 0.6161 in its mock payload and assertions, and −31.0% in a fixture.

The page renders the champion from the payload (`ForecastWorkbench.tsx:359`, `ensemblePooled.wrmsse.toFixed(4)`). So the tests only pass because the mock carries the stale value. The fixture is wrong, not the page.

0.6161 must stay in one place: the disclosure "An earlier 0.60/0.10/0.30 blend (selected on 2 origins) scored 0.6161" (`ForecastWorkbench.tsx:427`). Do not change that.

## Changes

1. **Mock payload, line 62.** `convex_ensemble.wrmsse: 0.6161` → `0.6211`.
2. **Mock payload, lines 76–78.** `champion_wrmsse`, `wrmsse_champion.wrmsse`, `absolute_ensemble_wrmsse`: `0.6161` → `0.6211`.
3. **Mock payload, line 80.** `convex_ensemble_vs_naive.wrmsse.rel`: `-0.31` → `-0.304`. Check that `diff` agrees: 0.6211 − 0.8929 = −0.2718 (currently −0.2768, which also goes stale; set it to −0.2718).
4. **Line 294.** `expect(wrmsseTile.textContent).toContain("0.6161")` → `"0.6211"`.
5. **Line 626.** `official WRMSSE 0.6161` → `official WRMSSE 0.6211`, and `gap −31.0%` → `gap −30.4%`.
6. **Line 629.** Keep as is. It is the disclosure of the earlier blend and is correct.
7. **`StorySection.test.tsx:344–356`.** Keep as is. It asserts that 0.6161 does not render, so it is still valid.

## Verification (required)

- Run `npm test` in `apps/showcase-web`, then `npm run lint` and `npm run build`. Report exit codes and the test count.
- Run the Forecast Workbench suite alone first (`npx vitest run src/__tests__/ForecastWorkbench.test.tsx`), then the full suite.
- Before the edit, run the same suite and record which assertions pass only because of the stale fixture. Save that output in `H-result.md` or a new `corrections-result.md` beside the group results.
- After the edit, `grep -rn "0\.6161" apps/showcase-web/src` must show only the earlier-blend disclosure (`ForecastWorkbench.tsx:427`), the earlier-blend test assertion (line 629), and the `StorySection.test.tsx` negative assertion.
- Gates: `npm test`, `npm run lint`, `npm run build` exit 0. If `gen_static_registry --check` or `check_short_copy --check` is affected, run it and report the exit code.

## Rules

- No git mutations. Do not commit.
- No new runs, no hosted calls, no metric edits.
- If a fixture change alters any other test's expectation beyond the lines above, stop and write `OPEN_QUESTIONS.md` beside this file instead of editing further.

## Report back

One line per change (done / skipped with reason), the before/after grep output, and the test, lint and build exit codes with counts.
