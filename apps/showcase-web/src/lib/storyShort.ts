// GENERATED — do not edit.
// Map of project id → story.yaml `short_version`, baked by
// scripts/gen_story_short.py (same loader the showcase API uses). This is the
// single plain-text source for card/SEO/social short copy
// (portfolio_core.story.ProjectStory.short_version); lib/impact.ts reads it.
// README/docs copies are checked by scripts/check_short_copy.py, not written here.
// Re-run that script after changing any story.yaml; a re-run without changes
// produces byte-identical output.

export const STORY_SHORT: Record<string, string | null> = {
  "01-rag-agent": "Cited QA over 593 Wikipedia articles. Recall@5 0.946. final_v3: F1 0.9091, precision 0.952, one unsupported answer; final_v4_rerun (same 120 questions, fresh answers) scored F1 0.8466. Judge agreement: 30/30 after seven audit corrections; pre-correction labels not committed.",
  "02-demand-forecasting": "M5 full panel: 30,490 series, one scored test origin (final 28 days) with official 42,840-node WRMSSE. Pooled LightGBM ensemble: 0.6211 vs seasonal-naive 0.8929 (−30.4%); level 95% CI [0.5588, 0.6974]; quiet days favor the floor.",
  "03-anomaly-detection": "Across 12 NAB series (9 with scored incidents), IsolationForest touches 16 of 17 incidents and fires 1,609 alerts. Burst-merging and daily caps cut that to 80 pages. Detector averaging halves 66 pages to 35 at equal recall (0.604). NAB standard score 51.45 (null 0, perfect 100).",
  "04-nlp-classification": "AG News: committed reference selects the cascade; replication selects transformer instead (validation macro-F1 0.9602 → 0.9577; fresh 0.9529 → 0.9519). Reference: 22/1,000 fresh reviews, $0.023671 cloud-equivalent. License: research purposes.",
  "05-ml-pipeline-churn": "On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (95% CI -$508 to -$353). That is the weakest baseline; the logistic-regression arm at 0.450 costs $655, a stronger comparator.",
  "06-routing-optimization": "Routing planner for 56 Solomon 100-customer problems with time windows. Hand-written search finds feasible plans with mean gap 4.2% above best-known distance in ~1 s each, averaging ~3.7 more vehicles; small cases solved optimally in local runs only.",
  "07-open-data-mobility": "Next-hour NYC taxi demand, built on 41.2M 2024 yellow-taxi trips and public weather: on the strict Oct–Dec holdout the served GBM cuts error 8.4% vs aligned last-week and 15.0% vs yesterday (MAE 4.68 vs 5.11 / 5.50); the 90% band hit 90.8% coverage (no-borough zones excepted).",
  "08-inference-serving": "One laptop, seven LLM serving setups, 760 requests, zero failures; the re-measurement gate returned STOP. The 4-bit MoE records 0.81 s p95 latency (0.63 s median) at about $0.12 per 1M output tokens (electricity only). Reuse the harness to re-measure target hardware.",
  "09-agentic-workflows": "Plan-act-review workflow with typed outcomes and deadlines. Runs: 15/15 fixed tasks, 13/13 unseen answers, 5/6 refusals. Live hosted re-run: 13/13 answers and 6/6 refusals; five repeats: pass^5 = 17/19. Two tasks missed budgets; h08's deadline miss also failed the refusal grader.",
  "10-uplift-experimentation": "On 42,613 customers (Men's E-Mail vs No E-Mail) from the 64,000-row Hillstrom dataset, uplift targeting beat random targeting by +$2,812 (+70%) at a 25% send budget, CI [+$718, +$4,767]; at $0.01 per email, mailing everyone still wins. Targeting pays when sending is costly.",
  "11-data-engineering": "Ten data tasks over 2.96M NYC taxi trips, parity-checked on pandas, Polars, DuckDB and stdlib sqlite: Polars 19x, DuckDB 15x pandas; sqlite's from-files workflow is ~29x slower, with loading not timed separately; parity catches 1,658 dropped trips. NYC TLC 2024-01.",
  "12-tabular-ml-lifecycle": "Real UCI Capital Bikeshare hourly demand (17,379 rows): the validation-selected\nLightGBM reaches 23.8 test MAE vs 73.0 for the seasonal-naive floor (v2 recipe:\ntimestamp lags, `atemp` kept). The 49.2/hour gain has hourly 95% CI 44.4-54.0\nand week-block sensitivity 33.0-63.8.",
  "13-model-serving": "Project 12's v2 LightGBM (23.7636 test MAE) serves via one FastAPI schema,\nnative or ONNX, behind a 1e-4-plus-float32-term parity gate (measured 2.6e-4\nfails the bare 1e-4 alone). 2.0 ms p50 native, ~1,012 req/s knee, 28k-41k\nrows/s batched; image 1,060 MB, 292 MB ONNX-only.",
  "15-dynamic-pricing-rl": "Masked PPO for constrained pricing on 600 M5-calibrated series reaches 0.5120 sealed mean profit, but trails tuned static B1 by -1.86% (paired 95% CI [-0.0114, -0.0080]); zero violations across all executable policies."
};
