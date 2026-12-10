# 02 · Demand Forecasting

**Domain:** time-series forecasting · **Data:** Walmart M5 accuracy track at
full scale (30,490 daily store-item series) · **Status:** working showcase on
the standard platform (flagships: [01](01-rag-agent.md), [07](07-open-data-mobility.md))

> M5 full panel: 30,490 series, one scored test origin (final 28 days) with official 42,840-node WRMSSE. Pooled LightGBM ensemble: 0.6211 vs seasonal-naive 0.8929 (−30.4%); level 95% CI [0.5588, 0.6974]; quiet days favor the floor.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting)

## What it shows

Production-depth demand forecasting measured with the official M5 metric.
Global and multi-level pooled LightGBM fits (per store, per store×category,
and per department), a
Tweedie-loss variant for skewed intermittent demand, per-series AutoETS, and a
seasonal-naive floor, combined by a stability-screened convex ensemble and
scored through the full 12-level, 42,840-node hierarchy with revenue weights.
Reproducible under pinned packages from sha-pinned data (cross-platform bit
identity is not tested); the committed 10-origin evaluation logs 1,348,530.6
seconds of summed compute, not wall-clock time.

## Protocol (`m5_full_v1`, committed `reports_m5_full/`)

The full bottom-level panel (30,490 series × 1,969 days, 2011-01-29..2016-06-19,
zero share 59.5%) is evaluated over 10 weekly rolling origins (7-day spacing,
min 1,096 days of history), forecasting 28 days. The first nine origins select
the ensemble (stability screen: mean + 1.0 × population std of per-origin
official WRMSSE); the last origin — the literal M5 competition window
(2016-05-23..2016-06-19) — is scored once. The machine-readable record is
`reports_m5_full/evaluation_metadata.json`; hierarchy nodes derive from the
panel's own item/department/category/store/state structure (42,840 nodes), and
level weights are the preceding 28 days' revenue — the official scheme.

## Key results — official hierarchical WRMSSE on the competition window

Lower is better; weights are revenue-based across all 42,840 nodes.

| candidate | official WRMSSE | vs floor |
|---|---|---|
| seasonal_naive (floor) | 0.8929 | — |
| auto_ets | 0.7093 | −20.6% |
| lgbm (global) | 0.6601 | −26.1% |
| lgbm_tweedie | 0.6473 | −27.5% |
| lgbm_pool_storecat | 0.6225 | −30.3% |
| lgbm_pool_store | 0.6219 | −30.3% |
| lgbm_pool_dept | 0.6459 | −27.7% |
| **convex_ensemble (champion)** | **0.6211** | **−30.4%** |

Ensemble composition (selection screen, test never consulted): lgbm_pool_storecat
× 0.95 + lgbm_pool_store × 0.00 + lgbm_pool_dept × 0.05.

- **The internal baseline is the supported comparison** — the ensemble improves
  −30.4% over the seasonal-naive floor on the same full hierarchy and scored-once
  window. The M5 winner used the same final window but a different training
  protocol; [Nixtla's M5 evaluation](https://nixtlaverse.nixtla.io/datasetsforecast/m5.html.md)
  reports about 0.520 WRMSSE against 0.621 here, roughly 19% worse for this
  project. No leaderboard equivalence is claimed.
- **Pooled direct fits beat the recursive global fit at full scale** — all three
  pooled fits beat the single global model (0.6219–0.6459 vs 0.6601) in this
  committed run. Because the pooled arms are direct and the global arm recursive,
  this does not isolate pooling as the cause; the 600-series subset measured the
  opposite, which is why the conclusion is stated at full scale only.
- **The hierarchy is the hard part** — the ensemble's biggest edge sits at the
  aggregate levels (total 0.314 vs floor 0.560; store level 0.461 vs 0.718);
  at the item×store leaves every learned candidate lands at 1.041–1.074 while the
  floor scores 1.383: intermittent leaves stay noisy for everyone. The wider
  1.04–1.15 range across item-grain levels is driven by AutoETS's 1.15 at item
  level, not by the item×store candidates.
- **91% of the panel is intermittent** (27,736 of 30,490 series by ADI/CV²) —
  on zero-actual days the naive floor still wins (66.6% vs 57.2% accuracy);
  full scale prices that in instead of solving it.
- **Two erratic-series challengers were rejected** — spike-capture routing on
  the test window (+0.0025 WRMSSE, CI [0.0018, 0.0031]; a disclosed second use
  of the window) and a Huber arm stopped at the first selection origin
  (0.8683 vs 0.7409). Neither replaced the champion.
- **Stated limits** — the selection screen runs on nine origins; the headline
  level carries a seeded node-bootstrap interval [0.5588, 0.6974] over the
  41,957 valid nodes (2,000 resamples). Paired node-bootstrap intervals are in
  `paired_intervals.json`; the −0.00087 [−0.00615, +0.00361] edge over
  `lgbm_pool_store` spans zero (a near-tie).
  The demo envelope is member spread, not
  a calibrated interval; neural global models (N-HiTS/TFT/foundation) are not
  benchmarked; the M5 headline has no hierarchical reconciliation (MinT/ERM)
  arm and aggregates forecasts bottom-up only; stockouts, promotions, and
  returns remain unmodeled.

## Figures

![Official WRMSSE on the competition window, ranked across all 8 candidates and 42,840 hierarchy nodes. Whisker shows the seeded node-bootstrap 95% CI of the blend level [0.5588, 0.6974]; other bars have none.](../assets/projects/02-demand-forecasting/m5_full_candidate_ranking.png){ width="100%" }

![Per-level official WRMSSE on the competition window comparing the convex ensemble, seasonal-naive floor, and best single pooled fit across all 12 hierarchy levels.](../assets/projects/02-demand-forecasting/m5_full_per_level_wrmsse.png){ width="100%" }

![Signed bias and zero-day accuracy across all 8 candidates on the 30,490 bottom series: the seasonal-naive floor wins zero-actual days (66.6% vs 57.2%) while the blend over-forecasts slightly (+2.2% bias).](../assets/projects/02-demand-forecasting/m5_full_pooling_panel.png){ width="100%" }

![Official WRMSSE across the nine rolling selection origins (selection data, not independent tests) for the blend, best single on test, and seasonal-naive floor.](../assets/projects/02-demand-forecasting/m5_full_selection_origins.png){ width="100%" }

![Three catalog series at origin 2016-05-22 (top-units, hardest intermittent, and mid-volume): 56-day history, 28-day actuals, and the committed 0.6211 blend with its member envelope (not a calibrated prediction interval).](../assets/projects/02-demand-forecasting/m5_full_sample_series.png){ width="100%" }

## Artifacts

- Metrics + protocol: `reports_m5_full/metrics.json` · `evaluation_metadata.json`
- Headline node-bootstrap interval: `reports_m5_full/headline_interval.json`
- Paired blend-vs-floor and blend-vs-member node-bootstrap intervals: `reports_m5_full/paired_intervals.json` (blend vs `seasonal_naive` −0.2718 [−0.3000, −0.2461]; blend vs `lgbm_pool_storecat` −0.00147 [−0.00208, −0.00084]; blend vs `lgbm_pool_dept` −0.02481 [−0.04428, −0.00938]; blend vs `lgbm_pool_store` −0.00087 [−0.00615, +0.00361], seed 3646, spanning zero — a near-tie; 41,957 valid nodes, 2,000 resamples)
- Full evaluation report (embedded interactive figures):
  `reports_m5_full/report.html` — also served by the showcase API at
  `/projects/02-demand-forecasting/report`
- Interactive figure payloads: `reports_m5_full/figures/`
- Live-demo payload: `reports_m5_full/demo_payload.json` (schema v4,
  forecast-workbench)
- Demo catalog: committed `reports_m5_full/catalog_meta.json` (48 series — 24
  top-volume + 24 hardest-intermittent, balanced across store/category cells);
  the backing `reports_m5_full/catalog_forecasts.parquet` is local-only and
  gitignored (`*.parquet`), and non-refit demo columns carry over from earlier
  recursive pooled fits per `catalog_meta.json`
- Data: full panel sha-pinned in `data_m5/` (PROVENANCE.md, Nixtla
  `datasetsforecast` mirror); story: `story.yaml`

## Limits

- The −0.00087 WRMSSE edge of the `convex_ensemble` over `lgbm_pool_store` has paired node-bootstrap 95% CI `[−0.00615, +0.00361]` (seed 3646, spanning zero — a near-tie; the `-0.2718` edge over `seasonal_naive` has CI `[-0.3000, -0.2461]`).
- `reports_m5_full/catalog_forecasts.parquet` is local-only and gitignored (`*.parquet`); the Forecast workbench serves the committed 48-series `demo_payload.json` catalog subset rather than all 30,490 panel series.

## Links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting/README.md) —
  design summary, final numbers, reproduce commands
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/02-demand-forecasting/DESIGN.md) —
  requirements, options considered, protocol decisions, changelog
- Dataset card: [Walmart M5 (Nixtla mirror)](../data-registry/m5-nixtla-mirror.md)
- Drift response runbook: [drift-response.md](../runbooks/drift-response.md)
- Source: `projects/02-demand-forecasting/src/demand_forecasting/`
