// Experiment-card copy for the projects index. Each card body is split into
// two muted blocks: "what it does" (objective + data + approach) on the left
// and "what it achieves" (the measured result) on the right. Both are
// rewritten from the project's story.yaml `short_version` (see
// lib/storyShort.ts, the generated single source); storyShort.ts itself stays
// untouched — it still feeds ProjectDetail SEO descriptions and README/docs
// copy; the index cards need the tighter two-block shape.

/** "What it does" per project id — objective, data and approach. Key facts
 *  carry `**bold**` inline markdown so they stand out in the muted card body
 *  (rendered by StudyCard through renderInlineMarkdown). */
export const CARD_DOES: Record<string, string> = {
  "01-rag-agent":
    "Built a question-answering agent that answers only from a pinned **593-article** Wikipedia corpus, cites every claim, and retrieves with title-anchored hybrid search (dense plus BM25 fused by RRF, reranked, per-article cap).",
  "02-demand-forecasting":
    "Forecasts all **30,490** Walmart M5 store-item series through a **42,840-node hierarchy** and grades every candidate under the competition's official weighted error.",
  "03-anomaly-detection":
    "Evaluates causal streaming anomaly detectors and **P1–P4 paging rules** across all **58 NAB series** (12 development, **46 sealed** by name and scored once) plus a **327-file** external TSB-AD-U check.",
  "04-nlp-classification":
    "Sorts AG News into its four topics, training a language model on all **120k articles** against a **40x-faster** keyword model.",
  "05-ml-pipeline-churn":
    "Scores churn on IBM telco data (**7,043 customers**) and serves the calibrated model at a **0.175 threshold**.",
  "06-routing-optimization":
    "Plans routes for the **56 standard Solomon 100-customer problems** with time windows using a hand-written search.",
  "07-open-data-mobility":
    "Forecasts next-hour NYC taxi demand by zone from **41.2M real 2024 yellow-taxi trips** plus public weather.",
  "08-inference-serving":
    "Benchmarks **seven LLM serving setups** on one laptop with **760 requests** and zero failures.",
  "09-agentic-workflows":
    "Runs an auditable plan-act-review agent workflow over a synthetic **12-document handbook** plus a read-only Wikipedia slice.",
  "10-uplift-experimentation":
    "Evaluates uplift targeting on **64,000-customer** randomized email data (Hillstrom MineThatData, March 2008) at a **25% send budget**.",
  "11-data-engineering":
    "Times **ten data tasks** — parquet/CSV IO, group-by, join, window, strings — over **2.96M NYC taxi trips** on **pandas, Polars, DuckDB and stdlib sqlite**, with a post-run row-parity check on every measured cell.",
  "12-tabular-ml-lifecycle":
    "Runs the full tabular-model lifecycle on **17,379 hourly Capital Bikeshare rows** (sha256-pinned UCI zip + synthetic CI twin): DQ gates, a time-based split, leakage-safe features, and a seeded ladder from seasonal-naive through LightGBM to a hand-written **PyTorch MLP**.",
  "13-model-serving":
    "Serves experiment 12's champion MLP for real: ONNX export behind a hard parity gate, one **FastAPI** schema with **native and ONNX Runtime** backends, seeded paired load-tests, and a measured multi-stage **Docker** image.",
  "15-dynamic-pricing-rl":
    "Trains masked PPO in a **91-day pricing simulator** calibrated from **600 M5 series**, against tuned rules and a fluid upper bound under a pre-registered single sealed evaluation.",
};

/** "What it achieves" per project id — the measured result. Key numbers are
 *  **bold** so the result scans at a glance. */
export const CARD_ACHIEVES: Record<string, string> = {
  "01-rag-agent":
    "The finalized **120-question pass** reaches **F1 0.909** (precision **0.952**, faithfulness **0.872**) with **1 of 120 answers** keeping an unsupported claim; the promoted S3 retriever hits **0.946 recall@5** and the judge's labels are audited **30/30** on an owner-labelled sample, blind to the model's labels.",
  "02-demand-forecasting":
    "A stability-screened ensemble of pooled LightGBM fits reaches **0.6211** vs the naive floor's **0.8929** official WRMSSE (**−30.4%**) on the scored-once competition window.",
  "03-anomaly-detection":
    "Mixed verdict (**4 of 6 gates pass**): causal paging cuts false pages **3.80 → 1.02/week** and lifts range-F1 **0.207 → 0.465** (82% from paging), while recall (**0.807 → 0.645**) and VUS-PR fail non-inferiority and TSB-AD-U favours the earlier detector.",
  "04-nlp-classification":
    "The language model scores **95% macro-F1** on a fresh holdout vs **88%** for the keyword model; routing doubtful items beats either bounded model at keyword cost for **3 of 4 items**.",
  "05-ml-pipeline-churn":
    "On the **1,409-customer holdout**, cutting decision cost **42%** vs contacting everyone (**601 vs 1,035**; 95% bootstrap CI −508 to −353); the cutoff must be re-derived when a missed churner's price changes.",
  "06-routing-optimization":
    "Returns feasible plans with **mean 4.2% above best-known distance** in about a second each, using 3.7 more vehicles than best-known on average.",
  "07-open-data-mobility":
    "On the strict Oct–Dec **test holdout** the served tuned GBM beats the stored 25 h lag by **28.3%** (**4.68 vs 6.52 MAE**); its 90% upper band reaches **91% coverage** (sparse zones excepted).",
  "08-inference-serving":
    "A 4-bit mixture-of-experts model answers in **0.81 s per request** at about **$0.12 per 1M output tokens** (electricity only); the reusable asset is the harness for re-measuring any stack on target hardware.",
  "09-agentic-workflows":
    "Fixed tools and budgets pass **15/15 fixed tasks, 13/13 unseen answers and 5/6 should-fail probes** at about **$0.13 per suite** — ready for supervised pilots, not unattended use.",
  "10-uplift-experimentation":
    "On two-arm sample scale, beats random targeting by **+$2,812 (+70%; CI +$718 to +$4,767)**; at $0.01 per email mailing everyone wins, and the population-scale cost grid was not computed.",
  "11-data-engineering":
    "Polars runs **x19.2** and DuckDB **x14.9** over pandas on the geomean of 10 parity-checked tasks; sqlite answers every SQL task but its from-files workflow is **~29x slower**; seeded **1M-10M** tracks show the fast two scaling sub-linearly.",
  "12-tabular-ml-lifecycle":
    "The validation-picked MLP posts **25.4 test MAE** against the seasonal-naive floor's **83.2** — a **57.8 rentals/hour** gain with 95% paired bootstrap CI **[52.5, 63.1]** on the scored-once 8-week window; early stopping is the ablation's load-bearing control.",
  "13-model-serving":
    "ONNX matches native to **7.15e-07 max-abs**; single-request **p50 1.6 ms** with a **~950 req/s** knee and **~56k rows/s** batched; the measured **6.47 GB** image is mostly torch and unused CUDA — **~$1.15e-05** electricity per 1k predictions.",
  "15-dynamic-pricing-rl":
    "Selected seed 1 reaches **0.5120 sealed mean profit**, beating B0/B2/B3 but trailing tuned static B1 by **1.86%** — **P1 fails honestly**, while **P2 passes with zero violations** on all 1,000 test episodes.",
};

/** Exactly four short tags per card — technique/capability wording with no
 *  framework or library names (the stack lives in the services frameworks
 *  grid). Unknown ids fall back to the first four techniques the registry
 *  serves. */
const CARD_TAGS: Record<string, string[]> = {
  "01-rag-agent": ["RAG", "hybrid retrieval", "claim verification", "RAG evals"],
  "02-demand-forecasting": ["GBM", "MinT", "hyperparameter search", "deep learning"],
  "03-anomaly-detection": ["causal paging", "subsequence IF", "sealed evaluation", "VUS-PR"],
  "04-nlp-classification": ["TF-IDF", "language model", "deep learning", "calibration"],
  "05-ml-pipeline-churn": ["calibration", "bootstrap CIs", "threshold tuning", "tested pipelines"],
  "06-routing-optimization": ["2-opt", "VRPTW", "ALNS", "solver tuning"],
  "07-open-data-mobility": ["data versioning", "streaming ETL", "DQ gates", "API serving"],
  "08-inference-serving": ["local inference", "quantization", "cost/token", "latency/throughput"],
  "09-agentic-workflows": ["HITL", "toolsets", "structured agents", "agent evals"],
  "10-uplift-experimentation": ["CUPED", "Qini", "power analysis", "uplift (T/X)"],
  "11-data-engineering": ["engine benchmarks", "parquet/CSV IO", "group-by & window", "memory probes"],
  "12-tabular-ml-lifecycle": ["seeded model ladder", "leakage-safe features", "regularization ablation", "paired bootstrap CIs"],
  "13-model-serving": ["parity gate", "paired benchmarking", "latency/throughput curves", "container footprint"],
  "15-dynamic-pricing-rl": ["action masking", "common random numbers", "paired bootstrap", "sealed evaluation"],
};

/** "What it does" block for an experiment card. */
export function cardDoes(projectId: string): string | undefined {
  return CARD_DOES[projectId];
}

/** "What it achieves" block for an experiment card. */
export function cardAchieves(projectId: string): string | undefined {
  return CARD_ACHIEVES[projectId];
}

/** Exactly four short technique tags for an experiment card. */
export function cardTags(projectId: string, techniques: string[]): string[] {
  return CARD_TAGS[projectId] ?? techniques.slice(0, 4);
}
