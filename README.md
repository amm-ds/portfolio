# amm-ds / portfolio

[![ci](https://github.com/amm-ds/portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/amm-ds/portfolio/actions/workflows/ci.yml)

**Data Scientist & ML Engineer.** A growing set of end-to-end case studies —
from data engineering and classical ML to agentic AI — where every project
ships with its design record, a reproducible DVC pipeline, and an evaluation
harness with honest baselines. Every headline number is read from a committed
artifact and checked in CI. Most pipelines re-run from a clean clone; the LLM
projects (01, 04, 09) need a model endpoint, 08 and 13 need comparable
hardware, and 02's full run takes about 375 CPU-hours.

🌐 **Site:** https://alejandromerida.dev ·
📚 **Docs (GitHub Pages):** https://amm-ds.github.io/portfolio/ ·
🖥️ **Local:** `make docker-up` → http://localhost:8000 (deploy: `deploy/DEPLOY.md`)

## Stack

| Tool | Role | Where |
|---|---|---|
| `pydantic` (+settings) | Typed contracts at every boundary | everywhere |
| `pydantic-ai` | Agentic AI: typed tools, structured outputs, provider abstraction | 01, 09 |
| `scikit-learn` | Classical ML: pipelines, baselines, metrics | 02, 03, 05, 07, 10, 12, 13 |
| `pytorch` | Deep learning with hand-written training loops | 02, 04, 07, 12, 13 |
| `plotly` | The single figure authoring path — every payload is built in Python through `portfolio_core.plotting` (shared theme) and exported as JSON | all |
| `apache echarts` | Showcase-web figure renderer — converts the committed plotly payloads (smaller chunks, better mobile), per-figure plotly.js fallback (ADR-0008) | `apps/showcase-web` |
| `dvc` | Pipelines + data versioning, reproduces from clean clone | all |
| `uv` | Single workspace monorepo, committed lockfile | root |
| `polars` | Lazy/streaming ETL over GB-scale open data | 03, 07, 11 |
| `lightgbm` | Gradient-boosted trees for tabular and forecasting baselines | 02, 05, 07, 12 |
| `duckdb` | In-process SQL engine in the DataFrame benchmark | 11 |
| `onnxruntime` + Docker | Exported-model serving and container images | 13 |
| `stable-baselines3` | PPO training for the pricing agent | 15 |
| `FastAPI` + `React/TypeScript` | Showcase API + web UI (no Streamlit) | `apps/` |

## Show it, don't just say it

Real artifacts from the pipelines (interactive versions in each [case study](https://alejandromerida.dev/projects/)):

| Flagship demand intelligence (41.2M trips, zone map) | Hybrid retrieval lifts recall@5 from 0.924 to 0.946 | Six of nine NAB series: 897 of 1,609 alerts vs labelled windows |
|---|---|---|
| ![NYC taxi-zone demand map](docs/assets/readme/mobility-demand-map.png) | ![RAG retrieval ladder: hybrid retrieval lifts recall@5 from 0.924 to 0.946](docs/assets/readme/rag-retrieval-ladder.png) | ![NAB telemetry: IsolationForest alerts vs labelled incident windows](docs/assets/readme/anomaly-timelines.png) |

## Projects

Fourteen projects, all working showcases on the same platform.

| # | Project | Domain | Data | Highlights |
|---|---|---|---|---|
| 01 | [RAG & Agentic AI Assistant](projects/01-rag-agent/) | Agentic AI | Wikipedia (real) | Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions it replicates: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family.<br>Stack: pydantic-ai agent, hybrid FAISS+BM25 retrieval with reranking, per-claim verification, per-phase cost metering |
| 02 | [Hierarchical Demand Forecasting](projects/02-demand-forecasting/) | Time series | Walmart M5 full panel (real) | Forecasts for all 30,490 Walmart M5 item-store series. A pooled LightGBM blend scores official WRMSSE 0.6211 (95% CI 0.5588 to 0.6974) against 0.8929 for repeating last week's sales, a 30.4% cut. On zero-sale days, last week's sales still win.<br>Stack: rolling origins scored once, global + pooled LightGBM, Tweedie arm, AutoETS, stability-screened convex ensemble |
| 03 | [Anomaly Detection over Telemetry](projects/03-anomaly-detection/) | Unsupervised ML | NAB (58 series) + TSB-AD-U + seeded synthetic CI path | On 46 held-out NAB series scored once, causal paging cuts false pages from 3.80 to 1.02 per series-week and lifts range-F1 from 0.207 to 0.465 over a causal port of the old detector. Recall falls (0.807 to 0.645), so 2 of 6 pre-registered gates fail; no overall gain is claimed.<br>Stack: event-based metrics (PR-AUC, range-F1), detector HPO, threshold sweeps |
| 04 | [NLP Classification with Transformers](projects/04-nlp-classification/) | Deep learning NLP | AG News 120k (real) | The decision flipped on a rerun. On AG News, LLM review of the 22 least-confident items per 1,000 lifted fresh macro-F1 from 0.9529 to 0.9539 ($0.023671 cloud-equivalent), then fell to 0.9519 on replication: a tie with the plain transformer. License: research purposes.<br>Stack: hand-written fine-tuning loop, selective LLM cascade (τ=0.6), calibration analysis |
| 05 | [Churn Modeling, sklearn Pipelines](projects/05-ml-pipeline-churn/) | Classical ML | IBM telco churn (real) + synthetic | On 7,043 IBM telco customers, a calibrated churn policy frozen at 0.175 costs $601 versus $1,035 for contact-everyone (cost delta −$434, 95% CI −$508 to −$353). Across 20 re-run splits the saving's 95% range is $340 to $439.<br>Stack: pipeline-embedded preprocessing, calibrated probabilities, fairness slices |
| 06 | [Routing Optimization (VRPTW)](projects/06-routing-optimization/) | Combinatorial optimization | CVRPLIB Solomon (real benchmark) | My route planner trades trucks for distance. On 56 benchmark days with time windows, it lands 4.23% above the best published distance in about a second, with 3.73 more trucks on average. On 5 days it drives less than the published plan and still loses: fewer trucks rank first.<br>Stack: hand-written ALNS vs best-known solutions, dual distance + vehicle gap |
| 07 | [Urban Mobility Demand Intelligence](projects/07-open-data-mobility/) | Data engineering + ML | NYC TLC + NOAA (real, GB-scale) | Next-hour taxi demand for 265 NYC zones from 41.2M 2024 trips plus weather. On the Oct–Dec holdout, LightGBM misses 4.51 pickups per zone-hour against 5.50 for yesterday's count (18.1% lower; my target was 20%). The 90% band covers 90.9%, except for pickups outside NYC.<br>Stack: lazy Polars ETL, zone-demand forecasting, weather elasticity, choropleths |
| 08 | [LLM Inference & Serving](projects/08-inference-serving/) | AI infrastructure | Local Ollama stack (real serving target) | Re-measurement gate: STOP. A rerun drifted 20.5% against a 10% tolerance, so these numbers are one run. In it, a 4-bit MoE was the fastest of seven LLM setups on one laptop (0.81 s p95, ~$0.12/1M output tokens in electricity), but all seven scored 1.00 on my quality check.<br>Stack: latency percentiles vs concurrency, GGUF-vs-MLX engine panel, one Q8_0-vs-QAT quantization pair |
| 09 | [Agentic Workflows](projects/09-agentic-workflows/) | Agentic AI | Synthetic 12-doc "Atlas Valley" handbook + read-only Wikipedia slice from 01 (CC BY-SA) | A plan-act-review agent with typed outcomes, budgets and a human checkpoint. On 19 unseen tasks it answered all 13 answerable ones, and 17/19 passed all five live repeats. A plain tool-calling agent scored about as well for less, so the graph buys an audit trail, not accuracy.<br>Stack: pydantic-graph Plan→Execute→Critique, HITL checkpoints, deterministic graders (no AI judge) |
| 10 | [Uplift & Experimentation](projects/10-uplift-experimentation/) | Decision science | Hillstrom email RCT (real) | At one cent per email, mailing every customer beat every targeting model I built. With a 25% send budget, uplift targeting still beat random sends on 42,613 Hillstrom customers by +$2,812 (+70%, 95% CI +$718 to +$4,767) in sample-scale revenue minus send cost.<br>Stack: CUPED, power analysis, T/X-learner uplift, Qini & value curves |
| 11 | [DataFrame Engines Benchmark](projects/11-data-engineering/) | Data engineering | NYC TLC yellow 2024-01 (real, sha-pinned) + seeded synthetic CI/scalability tracks | pandas silently dropped 1,658 taxi trips: its CSV reader read the zone table's "N/A" borough as missing. Row-for-row parity across four engines caught it. On 2.96M NYC trips, Polars is ×19.2 and DuckDB ×14.9 faster than pandas, but Polars clearly leads on only 2 of 10 tasks.<br>Stack: 10-task contract on pandas / Polars / DuckDB / sqlite, post-run parity check, median-of-5 untraced timing + traced allocation pass + fresh-process RSS probes |
| 12 | [Tabular ML & Deep Learning Lifecycle](projects/12-tabular-ml-lifecycle/) | Classical ML + deep learning | UCI Bike Sharing, Capital Bikeshare hourly (real, sha256-pinned) + seeded synthetic CI twin | The LightGBM I serve forecasts hourly Capital Bikeshare rentals with 23.8 MAE on a frozen 8-week test window, against 73.0 for repeating last week: a gain of 49.2 rentals an hour (95% CI 44.4–54.0). Fixing two lag and pruning bugs is why it, not my neural network, is served.<br>Stack: sklearn Pipelines ladder, seeded Optuna HPO (50 trials, 240 s budget), hand-written PyTorch MLP (hour embedding, Huber, early stopping), three-lens feature selection, paired bootstrap CIs |
| 13 | [Model API Serving & Docker Deployment](projects/13-model-serving/) | Model serving & deployment | Project 12's served LightGBM, re-derived from its committed v2 recipe (UCI Bike Sharing hourly) | I turned project 12's bike-demand model (LightGBM, test MAE 23.76) into a FastAPI service. It reproduces exactly, and its ONNX export matches within float32 rounding. One request takes 1.7 ms native, 1.4 ms ONNX; the ONNX-only image is 292 MB, down from 1,060 MB.<br>Stack: FastAPI contract schema (422 on malformed), ONNX export behind a 1e-4 + relative-term parity gate, seeded paired httpx load harness (concurrency + batch curves), fresh-process RSS probes, multi-stage Docker build |
| 15 | [Dynamic Pricing with RL](projects/15-dynamic-pricing-rl/) | Reinforcement learning & pricing simulation | 600 M5 store-item series (real calibration, simulated response) | A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price.<br>Stack: masked PPO with history encoder, action masks, common random numbers, fluid LP ceiling, four tuned baselines, single sealed evaluation |

Flagships (01, 07) are complete end-to-end; the rest are working showcases
built on the same platform, designed for deepening.

## Production app templates

Standalone applications include the source, UI, infrastructure, specifications,
and executable checks needed to adapt them to another domain:

- [Agent Chat](apps/agent-chat/) — typed tools and skills, provider-agnostic
  Pydantic AI, cited retrieval, session memory, human approvals, and streaming
  React chat.
- [AI Document Intelligence Workbench](apps/document-intelligence/) — page-level
  PDF analysis: one AI call per page produces cited summaries, typed entities,
  and topics, plus page-scoped cited chat with bounded history. Parser-resolved
  evidence, page-by-page progress, and JSON/Markdown reports.

## Engineering practices

- **Architecture decision records** for every platform-level choice
  ([ADRs](docs/architecture/adr/)) and a [reference architecture](docs/architecture/platform.md).
- **Contracts:** pydantic models at every boundary; hypothesis property tests on
  validators; mypy strict on shared libs.
- **Reproducibility:** committed `uv.lock`; `dvc repro` per project; dataset
  cards pin URLs + checksums in [data-registry/](docs/data-registry/).
- **Operability:** SLOs in design docs, runbooks for drift / LLM cost /
  pipeline restore ([docs/runbooks/](docs/runbooks/)).
- **Review culture:** PR template with design questions, engineering playbook
  ([docs/engineering-playbook.md](docs/engineering-playbook.md)).

## Live endpoints

The showcase app serves the pipelines' real artifacts over HTTP. Run
`make docker-up` → http://localhost:8000:

- `POST /projects/07-open-data-mobility/forecast` — zone-hour demand with a p90 band (07; optional `service: "yellow"|"green"` routes the per-service bundle, default yellow)
- `POST /projects/02-demand-forecasting/forecast` — hierarchical demand forecast (02)
- `POST /projects/05-ml-pipeline-churn/score` — churn propensity scoring (05)
- `POST /projects/06-routing-optimization/solve` — VRPTW routing solver (06)
- Per-project story / metrics / figure APIs: `GET /projects/{id}/{story,metrics,figures}`
- Opt-in RAG chat API: `POST /rag/chat` (streaming variant included), disabled by default

The 02/05/07 serving bundles are committed and cached after their first load;
06 is computed from the request. If artifacts are absent, their endpoints
return **503** with rebuild instructions. Reproduce a pipeline from its project
directory, for example `cd projects/02-demand-forecasting && uv run dvc repro`
(synthetic track only).
The standard image deliberately contains neither the RAG package nor its
retrieval index; see [deployment](deploy/DEPLOY.md) before enabling chat.

For the single-container public deploy, set the required `DOMAIN` and
`IP_HASH_SALT`, then follow the exact `IMAGE`/`TAG` build/run flow in
[deploy/DEPLOY.md](deploy/DEPLOY.md). Caddy provisions TLS and waits for API
readiness. The docs site is always live: https://amm-ds.github.io/portfolio/

## Reproduce in 3 commands

```bash
git clone https://github.com/amm-ds/portfolio.git && cd portfolio
make setup     # uv sync + pre-commit
cd projects/05-ml-pipeline-churn && uv run dvc repro  # or choose another project
```

…or open in GitHub Codespaces (`.devcontainer/`) — the environment builds itself.

The ordinary showcase endpoints need no LLM key. RAG chat is disabled by
default and there is no production mock provider; a deliberately enabled local
Project 01 uses Ollama unless `LLM_BASE_URL`/`LLM_API_KEY` configure a hosted
provider (see [.env.example](.env.example)).

## Services & engagement

Freelance ML/AI engineering across eight offerings — agentic AI & LLM
systems, machine learning, optimization, data engineering, MLOps,
interactive dashboards, full-stack engineering, and APIs & model serving. Fixed-scope pilots,
retainers, advisory. Full details:
[Services](docs/site/services.md) · every project above is a live case study
(background → objectives → data → EDA → training → evaluation → results →
conclusions, each with a naive baseline and the honest delta).

## Contact & availability

- **Start an engagement:** email [alejandromerida.dev@gmail.com](mailto:alejandromerida.dev@gmail.com?subject=Project%20inquiry%20—%20context%20and%20timeline) —
  discovery call first, written scope after (details on the
  [Contact page](https://alejandromerida.dev/contact/)).
- GitHub: [@amm-ds](https://github.com/amm-ds)
- Languages: English, Spanish.

MIT licensed. Datasets carry their own licenses — see the dataset cards.
Security vulnerabilities: [SECURITY.md](SECURITY.md) — never open a public
issue for them.
