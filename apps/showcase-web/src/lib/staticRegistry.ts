// GENERATED — do not edit.
// Static snapshot of the live registry, baked by scripts/gen_static_registry.py
// from projects/*/portfolio.yaml + story.yaml + demo.yaml (same loaders the
// API uses). Re-run that script after changing any of those files; a re-run
// without changes produces byte-identical output.

export interface StaticProject {
  id: string;
  title: string;
  domain: string;
  topic: string;
  techniques: string[];
  data: string;
  status: "flagship" | "working" | "planned";
  order: number;
  /** True when projects/<id>/reports/report.html ships in this commit — the
   * detail header renders the report link on first paint instead of probing
   * after mount (the late insertion was a measured CLS source). */
  has_report: boolean;
}

/** Structural story summary — section/figure/metric ids only, no prose. */
export interface StaticStorySummary {
  project_id: string;
  section_ids: string[];
  figure_names: string[];
  metrics_keys: string[];
  has_roadmap: boolean;
}

export interface StaticDemoRegistryEntry {
  id: string;
  title: string;
  hook: string;
  group: string;
  href: string;
  project: string;
  status: string;
  hero: { label: string; value: string; ci: string | null } | null;
}

export const STATIC_PROJECTS: StaticProject[] = [
  {
    "data": "Wikipedia (HF, real)",
    "domain": "Agentic AI / LLM",
    "has_report": true,
    "id": "01-rag-agent",
    "order": 1,
    "status": "flagship",
    "techniques": [
      "pydantic-ai",
      "RAG",
      "FAISS",
      "reranking",
      "structured outputs",
      "RAGAS"
    ],
    "title": "RAG Agent",
    "topic": "Agentic AI & LLM"
  },
  {
    "data": "Walmart M5 full panel (real, sha256-pinned)",
    "domain": "Time-series forecasting",
    "has_report": true,
    "id": "02-demand-forecasting",
    "order": 2,
    "status": "working",
    "techniques": [
      "time-series CV",
      "GBM",
      "PyTorch (synthetic/UCI track)",
      "Optuna (synthetic/UCI track)",
      "conformal bands (synthetic/UCI track)",
      "MinT (synthetic/UCI track)"
    ],
    "title": "Demand Forecasting",
    "topic": "Forecasting & Time Series"
  },
  {
    "data": "NAB telemetry (real) + seeded synthetic stream",
    "domain": "Unsupervised ML / telemetry",
    "has_report": true,
    "id": "03-anomaly-detection",
    "order": 3,
    "status": "working",
    "techniques": [
      "IsolationForest",
      "LOF",
      "OneClassSVM",
      "Optuna",
      "adaptive thresholds",
      "Polars"
    ],
    "title": "Anomaly Detection",
    "topic": "Anomaly Detection"
  },
  {
    "data": "AG News (HF, real)",
    "domain": "Deep learning NLP",
    "has_report": true,
    "id": "04-nlp-classification",
    "order": 4,
    "status": "working",
    "techniques": [
      "DistilBERT",
      "PyTorch",
      "HF datasets",
      "Optuna",
      "TF-IDF",
      "calibration"
    ],
    "title": "NLP Classification",
    "topic": "NLP & Transformers"
  },
  {
    "data": "IBM telco churn (real, sha256-pinned) + synthetic CI twin",
    "domain": "Classical ML",
    "has_report": true,
    "id": "05-ml-pipeline-churn",
    "order": 5,
    "status": "working",
    "techniques": [
      "sklearn Pipelines",
      "cost-priced OOF thresholds",
      "calibration",
      "bootstrap CIs",
      "threshold tuning"
    ],
    "title": "ML Pipeline Churn",
    "topic": "ML Systems & Decisioning"
  },
  {
    "data": "CVRPLIB Solomon VRPTW (real benchmark)",
    "domain": "Combinatorial optimization",
    "has_report": true,
    "id": "06-routing-optimization",
    "order": 6,
    "status": "working",
    "techniques": [
      "VRPTW",
      "ALNS",
      "2-opt",
      "Clarke-Wright",
      "Optuna",
      "pydantic models"
    ],
    "title": "Routing Optimization",
    "topic": "Optimization"
  },
  {
    "data": "NYC TLC + NOAA (real, GB-scale)",
    "domain": "Data engineering + ML",
    "has_report": true,
    "id": "07-open-data-mobility",
    "order": 7,
    "status": "flagship",
    "techniques": [
      "Polars",
      "GBM + quantile",
      "PyTorch",
      "DVC",
      "DQ gates",
      "FastAPI serving"
    ],
    "title": "Open Data Mobility",
    "topic": "Data Engineering"
  },
  {
    "data": "Fixed synthetic 8-prompt structured-output suite (no download)",
    "domain": "Model serving & inference optimization",
    "has_report": true,
    "id": "08-inference-serving",
    "order": 8,
    "status": "working",
    "techniques": [
      "Ollama serving (OpenAI-compatible)",
      "llama.cpp vs MLX runners",
      "quantization (Q4_K_M / Q8_0 / QAT / MXFP4)",
      "concurrency & latency percentiles",
      "structured output (json_schema)",
      "cost/token"
    ],
    "title": "LLM Inference & Serving",
    "topic": "Inference & Serving"
  },
  {
    "data": "Synthetic 12-doc \"Atlas Valley\" handbook + read-only Wikipedia slice from project 01 (CC BY-SA)",
    "domain": "Agentic AI / multi-step LLM workflows",
    "has_report": true,
    "id": "09-agentic-workflows",
    "order": 9,
    "status": "working",
    "techniques": [
      "pydantic-ai",
      "toolsets",
      "pydantic-graph",
      "HITL",
      "pydantic-evals",
      "cross-project RAG retrieval",
      "LLM cost budgeting"
    ],
    "title": "Agentic AI Workflows",
    "topic": "Agentic AI & LLM"
  },
  {
    "data": "Hillstrom email marketing (MineThatData, ~64k customers, sha256-pinned)",
    "domain": "Decision Science",
    "has_report": true,
    "id": "10-uplift-experimentation",
    "order": 10,
    "status": "working",
    "techniques": [
      "CUPED variance reduction",
      "power analysis",
      "uplift meta-learners (T/X)",
      "Qini evaluation",
      "revenue-minus-send-cost targeting policy"
    ],
    "title": "Retention Uplift & Experimentation",
    "topic": "Decision Science"
  },
  {
    "data": "NYC TLC yellow taxi 2024-01 (real parquet slice, sha-pinned) + seeded synthetic CI/scalability tracks",
    "domain": "Data engineering",
    "has_report": true,
    "id": "11-data-engineering",
    "order": 11,
    "status": "working",
    "techniques": [
      "pandas",
      "Polars",
      "DuckDB",
      "SQLite",
      "PyArrow",
      "Parquet",
      "Benchmark harness"
    ],
    "title": "DataFrame Engines Benchmark",
    "topic": "Data Engineering"
  },
  {
    "data": "UCI Bike Sharing, Capital Bikeshare hourly (real, sha256-pinned) + seeded synthetic CI twin",
    "domain": "Classical ML + Deep Learning",
    "has_report": true,
    "id": "12-tabular-ml-lifecycle",
    "order": 12,
    "status": "working",
    "techniques": [
      "sklearn Pipelines",
      "LightGBM",
      "Optuna HPO",
      "PyTorch MLP",
      "feature selection",
      "bootstrap CIs"
    ],
    "title": "Tabular ML & Deep Learning Lifecycle",
    "topic": "ML Systems & Decisioning"
  },
  {
    "data": "Served LightGBM (v2) re-derived from experiment 12's committed recipe (UCI Bike Sharing hourly)",
    "domain": "Model serving & deployment",
    "has_report": true,
    "id": "13-model-serving",
    "order": 13,
    "status": "working",
    "techniques": [
      "FastAPI service design",
      "ONNX export + parity gate",
      "native vs ONNX Runtime paired benchmarking",
      "async httpx load harness (concurrency + batch curves)",
      "fresh-process RSS probes",
      "multi-stage Docker build (uv lockfile, non-root, healthcheck)",
      "electricity cost framing (declared assumptions)"
    ],
    "title": "Model API Serving & Docker Deployment",
    "topic": "Inference & Serving"
  },
  {
    "data": "600 M5 store-item series; calibrated demand and prices with assumed elasticity",
    "domain": "Reinforcement learning & pricing simulation",
    "has_report": true,
    "id": "15-dynamic-pricing-rl",
    "order": 15,
    "status": "working",
    "techniques": [
      "constrained Gymnasium environment",
      "masked PPO with convolutional history encoder",
      "fluid linear-programming upper bound",
      "tuned static, markdown, and Thompson baselines",
      "common random numbers and paired bootstrap",
      "pre-registered single sealed evaluation"
    ],
    "title": "Dynamic Pricing with RL",
    "topic": "Optimization"
  }
];

export const STATIC_STORIES: StaticStorySummary[] = [
  {
    "figure_names": [
      "chunk_size_sweep",
      "eda_corpus_composition",
      "failure_taxonomy",
      "final_outcome",
      "model_comparison",
      "rerun_comparison",
      "retrieval_ladder",
      "verify_funnel"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "01-rag-agent",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "m5_full_candidate_ranking",
      "m5_full_per_level_wrmsse",
      "m5_full_pooling_panel",
      "m5_full_sample_series",
      "m5_full_selection_origins"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "02-demand-forecasting",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "adaptive_stream",
      "eda_signals_overview",
      "hpo_importance",
      "nab_alert_budget",
      "nab_page_shares",
      "nab_score_distribution",
      "nab_timelines",
      "nab_tune_surface",
      "pr_curves",
      "range_pr",
      "telemetry_flags",
      "threshold_sweep"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "isolation_forest",
      "isolation_forest_tuned",
      "lof",
      "lof_tuned",
      "ocsvm",
      "ocsvm_tuned",
      "random"
    ],
    "project_id": "03-anomaly-detection",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "confusion_matrix_full_data",
      "confusion_matrix_selected",
      "eda_class_balance",
      "hpo_history",
      "llm_cascade_comparison",
      "scale_ladder",
      "training_curve"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "baseline_tfidf_logreg",
      "distilbert",
      "distilbert_full_120k",
      "distilbert_scale_12000",
      "distilbert_scale_4000",
      "distilbert_scale_40000",
      "distilbert_tuned",
      "encoder_b"
    ],
    "project_id": "04-nlp-classification",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "bootstrap_ci",
      "business_cost_curve",
      "calibration_curve",
      "eda_churn_profile",
      "fairness_slices",
      "permutation_importance",
      "precision_recall_curve"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "logreg_threshold_0.450",
      "naive_majority",
      "selected_model",
      "selected_model_calibrated"
    ],
    "project_id": "05-ml-pipeline-churn",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "eda_instance_map",
      "family_gap",
      "frontier_gap_time",
      "gap_pct",
      "pareto_gap_runtime",
      "route_map_C101",
      "solver_profile"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "alns",
      "alns_fleet",
      "clarke_wright",
      "ortools_cp",
      "randomized",
      "two_opt",
      "two_opt_tuned"
    ],
    "project_id": "06-routing-optimization",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "actual_vs_pred_top5",
      "borough_mae",
      "conformal_coverage",
      "gbm_vs_nn",
      "hour_borough_heatmap",
      "p90_band",
      "weather_elasticity",
      "zone_demand_map",
      "zone_hour_heatmap"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "gbm_lgbm_tuned",
      "gbm_mean",
      "gbm_tuned",
      "naive_lag24",
      "temporal_net",
      "temporal_net_tuned"
    ],
    "project_id": "07-open-data-mobility",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "engine_panel",
      "latency_concurrency",
      "quality_quant",
      "toks_per_s"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "08-inference-serving",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "cost_latency_bars",
      "live_repeats",
      "node_waterfall",
      "suite_summary",
      "tool_usage_matrix"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "09-agentic-workflows",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "cost_sensitivity",
      "cuped_variance",
      "eda_segment_profile",
      "profit_frontier",
      "profit_frontier_multi_arm",
      "qini_curves",
      "qini_per_arm",
      "recommended_arm_distribution",
      "uplift_by_decile"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "10-uplift-experimentation",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "memory_lollipop",
      "normalized_heatmap",
      "scalability_lines",
      "speedup_overview",
      "task_times_dotplot"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "11-data-engineering",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "ablation_dotplot",
      "bootstrap_ci",
      "correlation_heatmap",
      "learning_curves",
      "mi_lollipop",
      "mlp_loss_curves",
      "model_comparison",
      "rentals_by_hour_season",
      "residual_heatmap",
      "residual_vs_fitted",
      "sensitivity_pruning_lags",
      "temp_vs_rentals"
    ],
    "has_roadmap": true,
    "metrics_keys": [
      "lightgbm_hpo",
      "mlp",
      "random_forest",
      "ridge",
      "seasonal_naive"
    ],
    "project_id": "12-tabular-ml-lifecycle",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "backend_comparison_slope",
      "batch_throughput_curve",
      "footprint_cost_bars",
      "latency_concurrency_lines"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "13-model-serving",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  },
  {
    "figure_names": [
      "bound_share_by_rho",
      "calibration_overview",
      "gap_by_slice",
      "price_traces",
      "profit_vs_baselines"
    ],
    "has_roadmap": true,
    "metrics_keys": [],
    "project_id": "15-dynamic-pricing-rl",
    "section_ids": [
      "background",
      "objectives",
      "data",
      "eda",
      "training",
      "evaluation",
      "results",
      "conclusions"
    ]
  }
];

export const STATIC_DEMO_REGISTRY: StaticDemoRegistryEntry[] = [
  {
    "group": "plan operations",
    "hero": {
      "ci": "−30.4% (0.95/0.05 store-cat/dept); seeded node-bootstrap CI in the report",
      "label": "champion blend · official WRMSSE",
      "value": "0.6211 vs 0.8929"
    },
    "hook": "Pick one of 48 committed M5 store-product series, overlay all 8 candidates from the seasonal naive to the champion screened blend on the headline competition window — curves, model spread and per-series WAPE respond.",
    "href": "/demos/forecast-workbench",
    "id": "forecast-workbench",
    "project": "02-demand-forecasting",
    "status": "live",
    "title": "Demand Forecast Workbench"
  },
  {
    "group": "retain customers",
    "hero": {
      "ci": "paired bootstrap CI [−508, −353]",
      "label": "decision cost per 1,409 holdout customers",
      "value": "$601 vs $1,035 contact-everyone"
    },
    "hook": "Move the alarm threshold and the missed-churner cost — watch the optimal cutoff and the saved budget change on a real churn model.",
    "href": "/demos/churn-sandbox",
    "id": "churn-sandbox",
    "project": "05-ml-pipeline-churn",
    "status": "live",
    "title": "Churn Threshold Sandbox"
  }
];
