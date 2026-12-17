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
  "03-anomaly-detection": "On 46 held-out NAB series scored once, causal paging cuts false pages from 3.80 to 1.02 per series-week and lifts range-F1 from 0.207 to 0.465 over a causal port of the old detector. Recall falls (0.807 to 0.645), so 2 of 6 pre-registered gates fail; no overall gain is claimed.",
  "04-nlp-classification": "The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes.",
  "05-ml-pipeline-churn": "On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353). Across 20 re-run splits the saving's 95% range is $340 to $439.",
  "06-routing-optimization": "My route planner trades trucks for distance. On 56 benchmark days with time windows, it lands 4.23% above the best published distance in about a second, with 3.73 more trucks on average. On 5 days it drives less than the published plan and still loses: fewer trucks rank first.",
  "07-open-data-mobility": "Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC.",
  "08-inference-serving": "Re-measurement gate: STOP. A rerun drifted 20.5% against a 10% tolerance, so these numbers are one run. In it, a 4-bit MoE was the fastest of seven LLM setups on one laptop (0.81 s p95, ~$0.12/1M output tokens in electricity), but all seven scored 1.00 on my quality check.",
  "09-agentic-workflows": "A plan-act-review agent with typed outcomes, budgets and a human checkpoint. On 19 unseen tasks it answered all 13 answerable ones, and 17/19 passed all five live repeats. A plain tool-calling agent scored about as well for less, so the graph buys an audit trail, not accuracy.",
  "10-uplift-experimentation": "At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.",
  "11-data-engineering": "pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's \"N/A\" borough as missing. Row-for-row parity across four engines caught it. On 2.96M NYC trips, Polars is ×19.2 and DuckDB ×14.9 faster than pandas, but Polars clearly leads on only 2 of 10 tasks.",
  "12-tabular-ml-lifecycle": "The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE on a frozen 8-week test window, against 73.0 for repeating last week: a gain of 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why it, not my neural network, is served.",
  "13-model-serving": "I turned project 12's bike-demand model (LightGBM, test MAE 23.76) into a FastAPI service. It reproduces exactly, and its ONNX export matches within float32 rounding. One request takes 1.7 ms native, 1.4 ms ONNX; the ONNX-only image is 292 MB, down from 1,060 MB.",
  "15-dynamic-pricing-rl": "A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price."
};
