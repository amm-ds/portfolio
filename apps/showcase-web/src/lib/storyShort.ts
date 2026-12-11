// GENERATED — do not edit.
// Map of project id → story.yaml `short_version`, baked by
// scripts/gen_story_short.py (same loader the showcase API uses). This is the
// single plain-text source for card/SEO/social short copy
// (portfolio_core.story.ProjectStory.short_version); lib/impact.ts reads it.
// README/docs copies are checked by scripts/check_short_copy.py, not written here.
// Re-run that script after changing any story.yaml; a re-run without changes
// produces byte-identical output.

export const STORY_SHORT: Record<string, string | null> = {
  "01-rag-agent": "Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions it replicates: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family.",
  "02-demand-forecasting": "Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win.",
  "03-anomaly-detection": "Across 12 NAB series (9 with scored incidents), IsolationForest touches 16 of 17 incidents and fires 1,609 alerts. Burst-merging and daily caps cut that to 80 pages. Detector averaging halves 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).",
  "04-nlp-classification": "AG News: committed reference selects the cascade; replication selects transformer instead (validation macro-F1 0.9602 → 0.9577; fresh 0.9529 → 0.9519). Reference: 22/1,000 fresh reviews, $0.023671 cloud-equivalent. License: research purposes.",
  "05-ml-pipeline-churn": "On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353).",
  "06-routing-optimization": "Routing planner for 56 Solomon 100-customer problems with time windows. Hand-written search finds feasible plans with mean gap 4.2% above best-known distance in ~1 s each, averaging ~3.7 more vehicles.",
  "07-open-data-mobility": "Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC.",
  "08-inference-serving": "One laptop, seven LLM serving setups, 760 requests, zero failures; the re-measurement gate returned STOP. The 4-bit MoE records 0.81 s p95 latency (0.63 s median) at about $0.12 per 1M output tokens (electricity only). Reuse the harness to re-measure target hardware.",
  "09-agentic-workflows": "A plan-act-review agent with typed outcomes, budgets and a human checkpoint. On 19 unseen tasks it answered all 13 answerable ones, and 17/19 passed all five live repeats. A plain tool-calling agent scored about as well for less, so the graph buys an audit trail, not accuracy.",
  "10-uplift-experimentation": "On 42,613 Hillstrom customers, uplift targeting beat random by +$2,812 (+70%) at a 25% send budget, CI [+$718, +$4,767], on two-arm sample scale. Mailing everyone wins at $0.01 per email; the population-scale cost grid was not computed.",
  "11-data-engineering": "Ten data tasks over 2.96M NYC taxi trips, parity-checked on pandas, Polars, DuckDB and stdlib sqlite: Polars 19x, DuckDB 15x pandas; sqlite's from-files workflow is ~29x slower, with loading not timed separately; parity catches 1,658 dropped trips. NYC TLC 2024-01.",
  "12-tabular-ml-lifecycle": "Real UCI Capital Bikeshare hourly demand (17,379 rows): the validation-selected\nLightGBM reaches 23.8 test MAE vs 73.0 for the seasonal-naive floor (v2 recipe:\ntimestamp lags, `atemp` kept). The 49.2/hour gain has hourly 95% CI 44.4-54.0\nand week-block sensitivity 33.0-63.8.",
  "13-model-serving": "Project 12's v2 LightGBM (23.7636 test MAE) serves via one FastAPI schema,\nnative or ONNX, behind a 1e-4-plus-float32-term parity gate (2.6e-4).\n1-thread, 5 repeats: 1.7 ms native (1.4 ms ONNX), peak 1,087 req/s, 31k-47k\nrows/s; 1,060 MB / 292 MB.",
  "15-dynamic-pricing-rl": "Masked PPO for constrained pricing on 600 M5-calibrated series reaches 0.5120 sealed mean profit, but trails tuned static B1 by -1.86% (paired 95% CI [-0.0114, -0.0080]); zero violations across all executable policies."
};
