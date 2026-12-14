# Implementation handoff: 14-llm-finetuning (LoRA text-to-SQL on a 4B open model)

Date: 2026-12-14
Designer: Claude Code (design sub-agent)
Executor: Kimi Code
Status: approved (brief `01-design-brief.md` approved with all OQ-1–OQ-10 defaults, 2026-12-14)
Source design: `collaboration/designs/20261214-next-ai-projects/01-design-brief.md` §3, §4, §5

Legend: **[V]** verified on 2026-12-14 (command run, API read or page fetched; sources at the end).
**[I]** estimate that a named WP-0 check measures. No [I] number may reach public copy.

---

## 0. Objective

Ship `projects/14-llm-finetuning/`: a reproducible, sealed-evaluation case study that answers
*"Can a LoRA-tuned 4B open model, served locally, match the best prompting of the same model, a
9× larger local model and a hosted model, on SQL over databases it has never seen?"*. The grade is
SQLite execution accuracy (EX) on Spider 1.0 test (sealed, primary) and BIRD dev (sealed,
out-of-distribution transfer). Every gate is fixed in `reports/preregistration.json` before either
sealed set is graded. No LLM judge appears anywhere.

## 1. Design deltas you must know (handoff vs brief vs request)

These are deliberate. Each one is binding unless the owner overrides it **before** WP-2's
pre-registration commit.

| # | Topic | Brief / request said | This handoff does | Why |
|---|---|---|---|---|
| D1 | Interval | Brief: cluster bootstrap, 10,000 resamples. Request: paired bootstrap, 2,000 | **Paired cluster bootstrap by `db_id`**, 2,000 resamples, seed 42, `portfolio_eval.intervals.cluster_bootstrap` | Items in one database are correlated, so a row bootstrap understates the width. 2,000 is the house convention (`docs/engineering/statistical-intervals.md`) and the helper's default. |
| D2 | Sealed access in WP-3/WP-4 | Request: "baselines on dev + sealed test" (WP-3); "schema-rename check" (WP-4) | WP-3 and WP-4 touch **dev only**. Every sealed generation and grade happens once, in WP-5 `seal-read`. WP-4's rename check runs on a renamed **dev** copy. The renamed **test** copy is built in WP-2 and graded in WP-5 | A baseline graded on test before the system is frozen breaks the seal (01's `final_v3` was read 4×; that defect must not recur). |
| D3 | Pre-registration | One file | Two owner-committed files: `reports/preregistration.json` (WP-2: splits, seal hashes, gates, metric rules) and `reports/system_lock.json` (end of WP-4: adapter hashes, chosen prompt config, DPO decision, hosted subset) | Gates and splits are frozen before any model sees a sealed item. The systems can only be frozen after dev tuning. |
| D4 | `portfolio.yaml`, `story.yaml` | Request: WP-1 | **WP-6** | The presence of `portfolio.yaml` publishes a card (`portfolio_core.manifest`, `gen_static_registry.py` iterate on it). Brief §4 item 7: no placeholder card. |
| D5 | Modules | Request: 10 modules | The 10 named modules plus `config.py`, `runtime.py`, `rename.py`, `forgetting.py` and `seal.py` (one-line reasons in §4.2) | Each extra has a distinct contract and its own tests. Merging them would put more than one concern in a module. |
| D6 | Comparison semantics | Request: "multiset/order-aware" | Spider: official test-suite `result_eq` (multiset, column-permutation search, ordered when gold has `order by`). **BIRD: official set semantics** | Applying Spider rules to BIRD would make the BIRD numbers incomparable with published BIRD results. Parity with each official evaluator is the contract. |
| D7 | H2 comparator | Brief: `max(EX(F3), EX(F4))` | P\* vs F3 **and** P\* vs F4, separately. Both must pass | Picking "the max" on test selects the comparator on sealed data. |
| D8 | F3 / F5 compute | Brief: F2 prompt | F3 uses F2's template and repair setting, thinking on, **n = 1** (no self-consistency). F5 uses F2's template, n = 1, on a pre-registered seeded subset sized to the $5 cap | Thinking × 5 samples projects at more than 100 h of local compute [I]. The hosted cap cannot cover every sealed item [I]. |
| D9 | Latency | Brief: serving bench | `serve-bench`: 200 seeded Spider **dev** items, concurrency 1, nearest-rank p50/p95 (08 convention). Output tokens for H2 come from the sealed rows | Latency does not depend on the grade, so it never needs sealed access. |
| D10 | Fallback model | Request: e.g. `Qwen3-4B` or `Qwen2.5-Coder-3B-Instruct` | **`Qwen/Qwen3-4B`** (§2.4) | Rationale in §2.4. |
| D11 | Hosted price | Brief: K2.6 card | The repo's reference card in `portfolio_core/llm_budget.py` (kimi-k2.8-preview class, $1.00 / $4.00 per Mtok), labelled **cloud-equivalent** | The `kimi-for-coding` key is a membership quota. One rate card serves the whole repo. |

## 2. Fixed facts, models and fallback

### 2.1 Machine and disk [V]

- Apple M4 Max, 128 GB unified memory.
- **26 GiB free** on the data volume (`df -h`, 2026-12-14). This is the tightest constraint in the project (§3 S0-1).

### 2.2 Models [V: HF API]

| Role | HF id | Revision | Arch / licence | Size |
|---|---|---|---|---|
| Base (primary) | `Qwen/Qwen3.5-4B` | `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` | `qwen3_5`, `Qwen3_5ForConditionalGeneration` (vision-language wrapper), Apache-2.0 | 8.68 GiB bf16 safetensors |
| Base (fallback) | `Qwen/Qwen3-4B` | `1cfa9a7208912126459214e8b04321603b3df60c` | `qwen3`, text-only, hybrid thinking, Apache-2.0 | 7.49 GiB |
| Large local (F4) | `mlx-community/Qwen3.6-35B-A3B-4bit` | `38740b847e4cb78f352aba30aa41c76e08e6eb46` | `qwen3_5_moe`, already in the HF cache (19 GiB, 4 shards) | 0 new bytes |
| Hosted (F5) | `kimi-for-coding` via `portfolio_core.llm.build_model` | served id recorded per row | membership key, cloud-equivalent ledger | n/a |

### 2.3 Pinned runtime [V: PyPI, 2026-12-14]

`mlx==0.32.5`, `mlx-lm==0.32.2` (`qwen3_5` support added in v0.30.7 per release notes),
`mlx-lm-lora==5.10.2` (Apache-2.0, has DPO), `sqlglot==30.40.0`.

### 2.4 Fallback rule (if Qwen3.5-4B's vision-language wrapper blocks mlx-lm LoRA)

1. **Primary:** `Qwen/Qwen3.5-4B` loaded with `mlx_lm.load` (the `qwen3_5` loader is reported to drop
   vision weights [V, secondary: community model card]). WP-0 checks S0-2 to S0-6 decide it.
2. **Fallback:** `Qwen/Qwen3-4B` at the revision above, used if *any* of S0-2 to S0-6 fails on the
   primary after one fix attempt (for example, a converted text-only checkpoint made with
   `mlx_lm.convert` from the same revision). Every arm F1/F2/F3/P1/P2 then uses this base, and the
   project question becomes "a 4B Qwen3", stated as such in all copy.
   - It keeps the `enable_thinking` switch, so the same-base thinking arm (F3) and gate H2 survive.
   - It is text-only `qwen3`, which mlx-lm has supported for a long time.
   - It is Apache-2.0, and `qwen3:4b` is already used locally via Ollama.
3. **Rejected:** `Qwen2.5-Coder-3B-Instruct`. Its licence is `other` (Qwen Research) [V], it has no
   thinking mode (F3 would be impossible on the same base), and a code-specialised base confounds
   "tuning vs prompting".
4. **Rejected:** `Qwen3-4B-Instruct-2507`. It is non-thinking only, so F3 would need a different
   checkpoint.
5. If both bases fail, **STOP** and write `OPEN_QUESTIONS.md`. The next option is PEFT + TRL on
   torch MPS (brief §3.5), and that needs a new owner decision.

The choice is written to `params.yaml: models.base.selected` (`primary` | `fallback`) in WP-1 and
frozen in the pre-registration.

### 2.5 Data [V unless marked]

| Set | Role | Source | Notes |
|---|---|---|---|
| Spider 1.0 `train_spider` + `train_others` | train | `spider_data.zip`, official Google Drive id `1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J` linked from yale-lily.github.io/spider | 8,659 rows (brief); CC BY-SA 4.0 |
| Spider 1.0 dev (20 DBs) | validation | same archive | 1,034 rows |
| **Spider 1.0 test** | **sealed primary** | same archive (`test.json`, `test_database/`); the site states the test set "has already been released" | ≈2,147 rows [I, secondary]; counted at WP-0 |
| **BIRD dev** (2024-06-27 clean re-release) | **sealed OOD** | `https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip`, 346,207,293 bytes, ETag `04B4AF221C9186361F09B16ABFD917EC`, Last-Modified 2024-06-29 | 1,534 rows, 11 DBs; CC BY-SA 4.0; may contain a nested `dev_databases.zip` |
| Spider test-suite evaluator | parity reference | `github.com/taoyds/test-suite-sql-eval`, commit pinned at WP-0 | never committed; run in isolation |
| BIRD official evaluator | parity reference | `evaluation.py` in `github.com/AlibabaResearch/DAMO-ConvAI/tree/main/bird/llm/src`, commit pinned at WP-0 | never committed |
| MMLU-Pro | forgetting | `TIGER-Lab/MMLU-Pro` test, revision pinned at WP-0 | MIT; 300 items |
| IFEval | forgetting | `google/IFEval`, revision pinned at WP-0; checker vendored from `google-research/instruction_following_eval` (Apache-2.0, commit pinned) | 200 items |

---

## 3. WP-0: pre-flight smoke gate (STOP/GO before any scaffolding)

**Where:** a throwaway scratch directory outside the repo (for example
`~/scratch/p14-smoke/`, with its own `uv venv`). Do not create `projects/14-*` yet.

**Output:** `preflight.json` plus a short `wp0-smoke-14.md` execution note in
`collaboration/designs/20261214-next-ai-projects/`. `preflight.json` moves to
`projects/14-llm-finetuning/reports/preflight.json` in WP-1 and is committed evidence.

**No sealed outcomes:** WP-0 reads no gold from Spider test or BIRD dev beyond counting rows and
database names.

| Check | Procedure | GO criterion | On failure |
|---|---|---|---|
| **S0-1 Disk** | `df -g ~`. Get archive sizes from `HEAD` content-length. Measure extracted sizes after S0-10. Add 8.68 GiB for the base, plus 8.68 GiB more **only if** S0-6 shows DPO needs a fused bf16 copy of P1 | `free − (all planned writes) ≥ 8 GiB` at every step | **STOP. Owner frees space.** Candidates, for the owner to decide: Ollama `qwen3.6:35b-a3b-q4_K_M` (23 GB, duplicates the MLX copy F4 uses); LM Studio `Qwen3-30B-A3B-Instruct-2507-MLX-4bit`. Alternatively the owner records "DPO not run: disk" (H5) before any dev result |
| **S0-2 Load** | `mlx_lm.load("Qwen/Qwen3.5-4B", revision=…)`. Count loaded parameters whose path contains `vision` or `visual`. Generate 32 tokens with `enable_thinking=False` and `True` via `tokenizer.apply_chat_template(..., enable_thinking=…)` | Loads. 0 vision parameters in the trained tree. Thinking-off output has no non-empty `<think>` block. Thinking-on output has one | Fallback (§2.4) |
| **S0-3 LoRA train** | 50 iterations on 200 Spider train rows. Rank 16, `scale` 2.0, dropout 0, all linear projections in every block (`num_layers: -1`), batch 4, `max_seq_length` 2048, `grad_checkpoint`, `mask_prompt`, AdamW lr 1e-4. Record the enumerated `keys`, peak memory (`mx.get_peak_memory()`) and s/iter | Loss finite. Mean of iterations 41–50 < mean of iterations 1–10. Projected full SFT run = `iters × s/iter` | If loading succeeded but training fails: one fix attempt, then fallback |
| **S0-4 Adapter inference** | Load base + adapter. Greedy decode on 10 dev items | Runs. At least 1 of 10 outputs differs from the base | Fallback |
| **S0-5 Prompt identity** | For 20 train rows, the token ids of the training example's prompt part must equal the inference prompt token ids built by `prompts.render` (thinking off, generation prompt on) | Byte-identical on 20/20 | Fix the data format (for example, pre-rendered `prompt`/`completion` with the template applied once). Do not proceed while they differ |
| **S0-6 DPO feasibility** | `mlx-lm-lora --train-mode dpo`, 10 steps on 16 synthetic pairs, starting from the S0-3 adapter. Record whether the reference policy can be base + frozen SFT adapter **without** fusing | Runs. Loss finite. Fuse requirement recorded | DPO needs fusing and disk fails S0-1 → owner decision (above). Any other failure → record "DPO infeasible", H5 = not run |
| **S0-7 Large model** | Load the Qwen3.6-35B-A3B-4bit snapshot. 5 dev generations, thinking off | Runs. Peak memory < 64 GB | **STOP** (F4 is gate-bearing for H2) |
| **S0-8 Thinking budget** | F3 forcing: generate ≤ 2,048 tokens. If no `</think>` appears, append `"\n</think>\n\n"` and continue ≤ 512 answer tokens | SQL is extracted on 5/5 items | Fix, then retry |
| **S0-9 Throughput** | Batched generation (`mlx_lm` batch API) on 64 dev prompts for F1, F2 (n = 5, **one prefill reused** across samples via prompt-cache copy), F3, F4 and P1. Prefill and decode tok/s | Numbers recorded. Total projected local compute (§3.1) ≤ **45 h** after the cut ladder | Apply the cut ladder in order. Still > 45 h → **STOP**, owner |
| **S0-10 Data** | Download Spider (`uvx gdown 1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J`, record the gdown version) and BIRD dev into an empty new directory. SHA-256 every archive. Count rows per split and DBs per split. Confirm `test.json` and `test_database/` exist. Confirm `dvc import-url --no-exec <url>` accepts each URL (in the scratch dir) | Archives hashed. Spider test present. Test DB names disjoint from train and dev DB names, or the overlapping **train** rows are listed for deterministic drop in WP-2 | Spider test missing → **STOP** (the primary set would change). Drive URL rejected by DVC → use a mirror only if its SHA-256 equals the official archive's; else record and ask the owner |
| **S0-11 SQLite harness** | Run the `sql_eval` prototype on **10 Spider dev** gold queries. Read-only URI rejects `INSERT`, `DROP` and `ATTACH`. A recursive infinite CTE times out at 2 s (override) ± 0.5 s. Run the official test-suite `eval_exec_match` on 10 gold-vs-gold and 10 perturbed pairs (drop `DISTINCT`, change `LIMIT`, swap `ORDER BY` direction) | 10/10 gold execute. All writes rejected with status `forbidden`. Timeout fires. Prototype and official agree on 20/20 | Fix. **No workaround** for disagreement |
| **S0-12 Hosted** | One `kimi-for-coding` call on 1 dev item with `hosted_model_settings()` (thinking disabled, temperature omitted). Owner supplies `LLM_API_KEY` and `LLM_BASE_URL` (the $5 cap is owner-approved via OQ-5) | `model_id_served`, tokens and cloud-equivalent $ recorded. Projected F5 cost per sealed item recorded | No key → F5 = "not run", reported in Limits. Not a STOP |

### 3.1 Compute projection and fixed cut ladder (decided now, before any dev result)

`preflight.json.compute_projection_h` sums these items [I]:

- Dev: F1, F2 grid, F3 and F4.
- SFT runs R1–R4, plus the optional R5.
- Dev checkpoint evaluations.
- DPO pair generation and training.
- Forgetting suite (base + P\*).
- `serve-bench`.
- Sealed read: every arm × set in §9.2, plus P\* pass@8 on Spider test.

If the total exceeds 45 h, apply cuts **in this order** until it fits. Record each applied cut in
`params.yaml: compute_cuts` (it is frozen in the pre-registration):

1. Drop F3 and F4 on BIRD dev (context arms; H3 only needs P\* vs F2).
2. Self-consistency n 5 → 3 for F2 and F4 (dev grid and sealed).
3. DPO pair generation on a seeded train subset sized to ≤ 10 h.
4. SFT: 1 epoch and `max_seq_length` 1,536 (brief §3.5).
5. Pass@8 ceiling on a seeded 500-item Spider test subset, clustered by DB.
6. Drop R5 (QLoRA ablation).

### 3.2 WP-0 GO / STOP

- **GO** when S0-1 to S0-11 pass, on the primary or the fallback base, and the projection is
  ≤ 45 h. S0-12 may be "not run".
- **STOP** (write `OPEN_QUESTIONS.md`, do not scaffold) on:
  - S0-1 disk;
  - both bases failing;
  - S0-7;
  - S0-10 with Spider test missing;
  - S0-11 parity disagreement;
  - the projection > 45 h after all cuts.

---

## 4. WP-1: package scaffold and deterministic offline tests

### 4.1 Files

```text
projects/14-llm-finetuning/
├── pyproject.toml
├── params.yaml                 # §4.4 (full schema)
├── dvc.yaml                    # §4.5 (full stage list; later stages fail fast until inputs exist)
├── README.md                   # skeleton now: What it is / Why / Quickstart / Results (TBD) / Limits / Reproduce / Common errors
├── DESIGN.md                   # alternatives (brief §1.3, §3.3), deltas D1–D11, changelog
├── MODEL_CARD.md               # adapter card skeleton (filled in WP-6)
├── data/.gitkeep               # data/ is git-ignored; force-add only data/splits.json (WP-2)
├── reports/.gitignore          # "/adapters" (mirrors 15's "/models")
├── reports/preflight.json      # moved from WP-0
├── src/llm_finetuning/{__init__,config,data,prompts,sql_eval,runtime,baselines,train_lora,train_dpo,rename,forgetting,seal,evaluate,figures,report,cli}.py
├── src/llm_finetuning/vendor/ifeval/   # verbatim google-research checker + LICENSE + SOURCE (commit)
└── tests/
```

Scaffold with `uv run python scripts/new_project.py 14-llm-finetuning "LLM Fine-Tuning for Text-to-SQL"`.
Then **delete the generated `portfolio.yaml` and `story.yaml`** (D4) and the generated `schemas.py`
(types live in the module that owns them).

### 4.2 Module contracts (one concern each)

| Module | Owns | Public API (typed, `mypy --strict`) |
|---|---|---|
| `config.py` | Typed `params.yaml` (pydantic, `extra="forbid"`) | `load_params(path) -> Params` |
| `data.py` | Archive verify and extract, split assembly, DB-disjointness, ids, forgetting-suite sampling | `prepare(params, root) -> PrepareReport`; `load_split(name) -> list[Example]` (refuses sealed names); `Example{item_id, db_id, question, gold_sql, evidence: str \| None}` |
| `sql_eval.py` | Read-only execution, result comparison, grading, error taxonomy, parity harness | §5 |
| `prompts.py` | Schema serialisation (DDL + sampled values), few-shot retrieval (train only), chat rendering, SQL extraction | `render(example, schema, shots, *, enable_thinking) -> str`; `Retriever.fit(train).top_k(q, k)`; `extract_sql(text) -> str \| None` |
| `runtime.py` | `Generator` protocol plus the `MlxGenerator` and `HostedGenerator` implementations. Lazy-imports `mlx_lm`, never at module import time | `Generator.generate(prompts, *, n, temperature, max_tokens, seed) -> list[list[Completion]]`; `Completion{text, prompt_tokens, output_tokens, thinking_tokens, latency_s, model_id_served}` |
| `baselines.py` | F0 retrieval floor, F2 self-consistency vote, one repair round, the F2 grid | `run_arm(arm, examples, gen, params) -> list[Prediction]` |
| `train_lora.py` | mlx-lm LoRA config emission, the R1–R5 run list, checkpoint dev evaluation, selection | `train(run_cfg) -> AdapterRef`; `select(runs) -> Selection` |
| `train_dpo.py` | Pair sampling by execution, mlx-lm-lora DPO, H5 adoption | `build_pairs(...)`; `train_dpo(...)`; `adopt(dev_p1, dev_p2, min_gain_pp) -> bool` |
| `rename.py` | Deterministic schema renaming of a DB copy, gold rewrite, round-trip check | `rename_db(src, dst, seed) -> RenameMap`; `rewrite_sql(sql, RenameMap) -> str` |
| `forgetting.py` | MMLU-Pro letter grader, IFEval adapter over the vendored checker | `run_forgetting(gen, items) -> ForgettingReport` |
| `seal.py` | Seal hashes, the access log, pre-registration and system-lock validation, the single sealed loader | §9.1 |
| `evaluate.py` | Pure: committed rows → `metrics.json` (EX, CIs, gates, efficiency) | `build_metrics(inputs) -> dict`; byte-identical on rerun |
| `figures.py` | Plotly figures from `metrics.json` + rows, via `portfolio_core.plotting` (`apply_theme`, `save_json`, `save_html`) | `build_figures(...) -> dict[str, go.Figure]` |
| `report.py` | `reports/report.html` via `portfolio_eval.report.ReportBuilder` | `build_report(...)` |
| `cli.py` | Typer, one command per DVC stage plus the `preregister` and `lock` commands | §4.5 |

### 4.3 `pyproject.toml`

```toml
[project]
name = "14-llm-finetuning"
version = "0.1.0"
description = "LoRA fine-tuning of a 4B open model for text-to-SQL, graded by SQLite execution."
requires-python = ">=3.12"
dependencies = [
    "typer>=0.12", "plotly>=5.24", "numpy>=2.1", "pyyaml>=6.0",
    "sqlglot==30.40.0", "scikit-learn",            # TF-IDF retrieval for F0 and few-shot
    "absl-py", "langdetect", "nltk", "immutabledict",  # vendored IFEval checker only
    "portfolio-core", "portfolio-eval",
]
[project.optional-dependencies]
mlx = [
    "mlx==0.32.5; sys_platform == 'darwin' and platform_machine == 'arm64'",
    "mlx-lm==0.32.2; sys_platform == 'darwin' and platform_machine == 'arm64'",
    "mlx-lm-lora==5.10.2; sys_platform == 'darwin' and platform_machine == 'arm64'",
]
[project.scripts]
llm_finetuning = "llm_finetuning.cli:app"
[tool.uv.sources]
portfolio-core = { workspace = true }
portfolio-eval = { workspace = true }
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
[tool.hatch.build.targets.wheel]
packages = ["src/llm_finetuning"]
```

**Root edits (WP-1):**

1. `pyproject.toml`:
   - The workspace glob already covers `projects/*`; confirm `uv sync --all-packages --dev` picks the project up.
   - Add `llm_finetuning` to `tool.importlinter` `root_packages`, the independence contract and the shared-libs forbidden list.
   - Add `llm_finetuning.*` to the strict mypy override.
   - Add `mlx.*`, `mlx_lm.*`, `mlx_lm_lora.*`, `sklearn.*` (already present), `nltk.*`, `langdetect.*`, `absl.*` and `immutabledict.*` to `ignore_missing_imports` as needed.
   - Exclude `projects/14-llm-finetuning/src/llm_finetuning/vendor/` from ruff (`extend-exclude`) and mypy (`exclude`).
2. `.github/workflows/ci.yml` and `nightly.yml`: add `{ name: 14-llm-finetuning, path: projects/14-llm-finetuning, cov: "--cov=src" }` before the 15 row. CI is Linux, so the `[mlx]` extra never installs there.

### 4.4 `params.yaml` (complete key set; `null` = filled at the named WP, then frozen)

```yaml
seed: 42
models:
  base:
    primary:  {hf_id: Qwen/Qwen3.5-4B, revision: 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a}
    fallback: {hf_id: Qwen/Qwen3-4B,   revision: 1cfa9a7208912126459214e8b04321603b3df60c}
    selected: null                     # WP-0 result: primary | fallback
    dtype: bfloat16
  large: {hf_id: mlx-community/Qwen3.6-35B-A3B-4bit, revision: 38740b847e4cb78f352aba30aa41c76e08e6eb46}
  hosted:
    model: kimi-for-coding
    cap_usd: 5.00                       # cloud-equivalent, SpendLedger hard cap
    max_requests: null                  # WP-3 projection; exported as LLM_MAX_REQUESTS
    total_tokens_limit: null            # WP-3 projection; LLM_TOTAL_TOKENS_LIMIT
    n_items: {spider_test: null, bird_dev: null}   # WP-3 projection; frozen in system_lock
runtime: {mlx: "0.32.5", mlx_lm: "0.32.2", mlx_lm_lora: "5.10.2", sqlglot: "30.40.0"}
data:
  spider:   {gdrive_id: 1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J, archive: data/archives/spider_data.zip, sha256: null}
  bird_dev: {url: "https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip", archive: data/archives/bird_dev.zip, sha256: null, bytes: 346207293}
  official_eval:
    spider_test_suite: {repo: "https://github.com/taoyds/test-suite-sql-eval", commit: null}
    bird: {repo: "https://github.com/AlibabaResearch/DAMO-ConvAI", path: bird/llm/src/evaluation.py, commit: null}
  forgetting:
    mmlu_pro: {hf_id: TIGER-Lab/MMLU-Pro, revision: null, n: 300, stratify: category}
    ifeval:   {hf_id: google/IFEval, revision: null, n: 200, checker_commit: null}
  drop_train_rows_on_db_overlap: true
prompt:
  sample_values_per_column: 3
  max_value_chars: 40
  max_prompt_tokens: 6144               # over budget: drop sample values, then shots (logged)
  bird_evidence_line: "External knowledge: {evidence}"
sql_eval:
  timeout_s: 30
  progress_handler_ops: 10000
  max_result_rows: 100000
  comparison: {spider: spider_test_suite, bird: bird_set}
baselines:
  retrieval: {kind: tfidf_word_1_2, k_shots: 5}
  f2_grid:                               # chosen on Spider dev EX; tie -> fewer generated tokens
    - {id: c1, shots: 5, values: true,  n: 1, repair: false}
    - {id: c2, shots: 5, values: true,  n: 5, repair: false}
    - {id: c3, shots: 5, values: true,  n: 5, repair: true}
    - {id: c4, shots: 5, values: false, n: 5, repair: true}
  f2_selected: null                      # WP-3
  sampling: {temperature: 0.7, top_p: 0.95}
  max_new_tokens: 512
  thinking: {budget_tokens: 2048, answer_max_tokens: 512, temperature: 0.6, top_p: 0.95, top_k: 20}
lora:
  common: {num_layers: -1, keys: null, scale: 2.0, dropout: 0.0, batch_size: 4, max_seq_length: 2048,
           grad_checkpoint: true, mask_prompt: true, optimizer: adamw, lr_schedule: cosine, warmup_frac: 0.03,
           epochs: 2, eval_every_epochs: 0.5}
  runs:
    - {id: R1, rank: 16, lr: 1.0e-4, train: full}
    - {id: R2, rank: 16, lr: 2.0e-4, train: full}
    - {id: R3, rank: 32, lr: best_of_R1_R2, train: full}
    - {id: R4, rank: best, lr: best, train: curated}   # drop gold-fail/empty rows, dedupe (question, sql)
    - {id: R5, rank: best, lr: best, train: best, quantized_base: 4bit, adoptable: false}  # QLoRA ablation
  selection: {metric: spider_dev_ex, tie_break: [earlier_checkpoint, smaller_rank]}
dpo:
  enabled: true                          # false only via S0-1/S0-6 owner decision
  samples_per_question: 8
  temperature: 0.8
  max_pairs_per_question: 2
  beta: 0.1
  lr: 1.0e-5
  epochs: 1
  max_generation_hours: 10
  adopt_min_dev_gain_pp: 1.0             # H5
forgetting: {max_drop_pp: 2.0, max_new_tokens: 1024}
serve_bench: {split: spider_dev, n_items: 200, concurrency: 1, percentile: nearest_rank}
cost: {watts: 100, usd_per_kwh: 0.30}    # 08 electricity convention
intervals: {method: cluster_bootstrap, cluster: db_id, n_resamples: 2000, seed: 42, confidence: 0.95}
gates:
  parity: {min_agreement: 1.0}
  H1: {comparison: Pstar_minus_F2, set: spider_test, min_point_pp: 4.0, ci_lower_gt_pp: 1.0}
  H2: {comparisons: [Pstar_minus_F3, Pstar_minus_F4], set: spider_test, ci_lower_gt_pp: -2.0,
       max_output_tokens_ratio_vs_F3: 0.3333, max_p50_latency_ratio_vs_F4: 0.5}
  H3: {comparison: Pstar_minus_F2, set: bird_dev, ci_lower_gt_pp: -2.0}
  H4: {max_drop_pp: 2.0, score: mean_of_mmlu_pro_and_ifeval_prompt_strict}
  H5: {min_dev_gain_pp: 1.0}
compute_cuts: []                         # WP-0, ladder §3.1
disk: {min_free_gib_after_writes: 8}
```

### 4.5 `dvc.yaml` (exact stage list)

Rules:

- Every git-tracked out carries `cache: false`.
- Large local outs (archives, extracted DBs, generations, adapters) are not git-tracked. They use
  `cache: false` and `persist: true`. They are re-creatable from pinned sources, and caching them
  would duplicate GBs on a 26 GiB disk.
- After each run stage completes and the owner commits, add `frozen: true` with the comment
  `# frozen: outputs from <short-sha>; re-run = <what it costs>` (15's pattern).
- `evaluate`, `figures` and `report` are never frozen and must stay reproducible.

```yaml
stages:
  prepare:                 # WP-2
    cmd: uv run python -m llm_finetuning.cli prepare
    deps: [src/llm_finetuning/data.py, src/llm_finetuning/sql_eval.py, src/llm_finetuning/seal.py, params.yaml]
    outs:
      - data/raw: {cache: false, persist: true}
      - data/splits.json: {cache: false}               # git (force-add), ids only
      - reports/seal.json: {cache: false}              # git
      - reports/data_manifest.json: {cache: false}     # git: sha256, counts, exclusions
  rename:                  # WP-2
    cmd: uv run python -m llm_finetuning.cli rename
    deps: [src/llm_finetuning/rename.py, data/splits.json, params.yaml]
    outs:
      - data/renamed: {cache: false, persist: true}    # renamed copies of dev + test DBs
      - reports/rename_roundtrip.json: {cache: false}  # git: per-set pass/exclude counts
  baselines_dev:           # WP-3 (frozen after run)
    cmd: uv run python -m llm_finetuning.cli baselines-dev
    deps: [src/llm_finetuning, params.yaml, data/splits.json]
    outs:
      - data/generations/dev: {cache: false, persist: true}
      - reports/dev/parity.json: {cache: false}
      - reports/dev/baselines_dev.json: {cache: false}
      - reports/dev/hosted_projection.json: {cache: false}
  train_sft:               # WP-4 (frozen after run)
    cmd: uv run python -m llm_finetuning.cli train-sft
    deps: [src/llm_finetuning, params.yaml, data/splits.json, reports/dev/baselines_dev.json]
    outs:
      - reports/adapters/sft: {cache: false, persist: true}
      - reports/dev/sft_runs.json: {cache: false}      # curves + per-checkpoint dev EX + selection
  dpo:                     # WP-4 (frozen after run; writes adopt=false and exits 0 when dpo.enabled=false)
    cmd: uv run python -m llm_finetuning.cli dpo
    deps: [src/llm_finetuning, params.yaml, reports/dev/sft_runs.json]
    outs:
      - reports/adapters/dpo: {cache: false, persist: true}
      - reports/dev/dpo.json: {cache: false}
  dev_checks:              # WP-4 (frozen after run)
    cmd: uv run python -m llm_finetuning.cli dev-checks
    deps: [src/llm_finetuning, params.yaml, reports/dev/sft_runs.json, reports/dev/dpo.json, data/renamed]
    outs:
      - reports/dev/rename_dev.json: {cache: false}
      - reports/forgetting.json: {cache: false}
      - reports/serve_bench.json: {cache: false}
  seal_read:               # WP-5 (frozen after run; NEVER re-run)
    cmd: uv run python -m llm_finetuning.cli seal-read
    deps: [src/llm_finetuning, params.yaml, reports/preregistration.json, reports/system_lock.json, reports/seal.json]
    outs:
      - data/generations/sealed: {cache: false, persist: true}
      - reports/sealed_rows.jsonl: {cache: false}      # git, compact, ids only, no SQL text
      - reports/sealed_access.json: {cache: false, persist: true}
  evaluate:                # WP-5 (reproducible)
    cmd: uv run python -m llm_finetuning.cli evaluate
    deps: [src/llm_finetuning/evaluate.py, params.yaml, reports/sealed_rows.jsonl, reports/preregistration.json,
           reports/system_lock.json, reports/dev, reports/forgetting.json, reports/serve_bench.json, reports/external_anchors.json]
    metrics:
      - reports/metrics.json: {cache: false}
  figures:                 # WP-5
    cmd: uv run python -m llm_finetuning.cli figures
    deps: [src/llm_finetuning/figures.py, reports/metrics.json, reports/sealed_rows.jsonl, reports/dev/sft_runs.json]
    outs:
      - reports/figures: {cache: false}
  report:                  # WP-5
    cmd: uv run python -m llm_finetuning.cli report
    deps: [src/llm_finetuning/report.py, reports/metrics.json, reports/figures]
    outs:
      - reports/report.html: {cache: false}
```

`preregister` and `lock` are CLI commands, **not** stages. Their outputs are hand-committed by the
owner, and stages consume them as deps. `evaluate` copies an existing `_meta` block forward
verbatim. After `scripts/stamp_metrics_meta.py`, run `dvc commit -f evaluate` so the stage stays
clean (§9.4).

### 4.6 Offline test suite (WP-1; zero network, zero model weights)

`tests/conftest.py` installs a socket-blocking fixture (autouse) and builds tiny SQLite fixture DBs
in `tmp_path`. `MlxGenerator` and `HostedGenerator` are never imported in tests. A
`FakeGenerator(Generator)` returns scripted completions.

| Test file | Asserts |
|---|---|
| `test_sql_eval.py` | Read-only: `INSERT`, `UPDATE`, `DROP`, `ATTACH`, `PRAGMA writable_schema` and `CREATE TEMP` → `forbidden`. Timeout on a recursive CTE (timeout 0.2 s). `too_large` past `max_result_rows`. Spider mode: row order ignored without `order by`, respected with it; duplicates counted (multiset); column permutation accepted; `NULL`s compare equal; empty-vs-empty matches. BIRD mode: set semantics (duplicates ignored), no column permutation. `extract_sql`: fenced, unfenced, trailing prose, two statements → `multi_statement`, empty → `no_sql`. Non-UTF-8 text decodes with `errors="ignore"` (official behaviour) |
| `test_taxonomy.py` | One golden pair per error class (§5.3), including `unparsed` |
| `test_parity_harness.py` | The parity function reports 100% on identical graders and the exact disagreeing ids on a planted divergence (the official evaluator is replaced by a fake callable) |
| `test_data.py` | DB-disjointness raises on a planted overlap. With `drop_train_rows_on_db_overlap`, the overlapping train rows are dropped and listed. Ids are stable across runs. `load_split("spider_test")` raises |
| `test_rename.py` | Renamed gold on the renamed fixture DB returns the same rows as the original gold on the original DB. Renaming is deterministic for a fixed seed. Foreign keys survive |
| `test_prompts.py` | Value sampling is deterministic. The token-budget fallback drops values, then shots. The retriever never returns a non-train id. The BIRD evidence line is present only for BIRD |
| `test_baselines.py` | Self-consistency vote: the largest result-equivalence group wins; ties go to the earliest sample; errored candidates are excluded; all-error → candidate 0 goes to repair. Repair runs only on an execution error and at most once. F0 substitution is deterministic |
| `test_train_selection.py` | Selection picks max dev EX with the declared tie-breaks. The H5 adoption rule triggers at exactly +1.0 pp |
| `test_seal.py` | §9.1 behaviours: the sealed loader refuses without the pre-registration, with an untracked or modified file, or with a hash mismatch. A second completed `seal_read` is refused. A resumed read is allowed. Access-log paths are repo-relative |
| `test_evaluate.py` | Synthetic rows with a known answer give a known EX and known gate verdicts. `cluster_bootstrap` gets `db_id` clusters. `evaluate` run twice gives byte-identical JSON. A committed-artifact reproduction test (`skipif` the rows are absent, active from WP-5): rebuilding from committed inputs equals committed `metrics.json` minus `_meta` |
| `test_forgetting.py` | MMLU-Pro letter parse edge cases. IFEval adapter on checker types that need no nltk data (`keywords:existence`, `punctuation:no_comma`, `detectable_format:json_format`) |
| `test_cli.py` | Every command's `--help`. `preregister` refuses to overwrite |

Coverage floor 85% on `src/llm_finetuning` (excluding `vendor/` and `runtime.py`'s MLX class).

### 4.7 Registry entries (WP-1)

- `registry/spider-1.0.dvc` and `registry/bird-dev.dvc` via `dvc import-url --no-exec <url> registry/<name>`
  (the URL form that S0-10 confirmed).
- Rows in `registry/README.md`.
- Cards `docs/data-registry/spider.md` and `docs/data-registry/bird.md`. Mirror `ag-news.md`:
  - source URL and access date;
  - licence (CC BY-SA 4.0) and attribution text;
  - archive SHA-256 and bytes;
  - split counts;
  - the download command;
  - "what we commit" (ids and per-row scores only, never questions or SQL beyond the quoted examples, with attribution).
- Links from `docs/data-registry/index.md`.
- MMLU-Pro and IFEval: rows in the Spider card's "Auxiliary sets" table (forgetting only). No separate manifests (they are HF-revision pinned in `params.yaml`).

### 4.8 WP-1 verification and stop condition

```bash
uv sync --all-packages --dev
uv run ruff check projects/14-llm-finetuning && uv run ruff format --check projects/14-llm-finetuning
uv run mypy projects/14-llm-finetuning/src
uv run lint-imports
uv run pytest projects/14-llm-finetuning -q --cov=projects/14-llm-finetuning/src --cov-fail-under=85
uv run pytest -q                              # whole repo still green
uv run python scripts/check_docs.py
uv run python scripts/gen_static_registry.py --check   # must be unchanged (no portfolio.yaml yet)
(cd projects/14-llm-finetuning && uv run dvc status)  # record; later stages may list "missing deps" only
```

**STOP** if any repo test requires `portfolio.yaml` for every `projects/*` directory. Record it in
`OPEN_QUESTIONS.md`. Do not add a placeholder card.

---

## 5. `sql_eval.py`: execution-accuracy contract

### 5.1 Execution

```python
ExecStatus = Literal["ok", "no_sql", "multi_statement", "forbidden", "syntax_error",
                     "schema_error", "runtime_error", "timeout", "too_large"]

@dataclass(frozen=True)
class ExecResult:
    status: ExecStatus
    rows: tuple[tuple[object, ...], ...] | None
    error: str | None
    elapsed_s: float

def execute(db_path: Path, sql: str, *, timeout_s: float, max_rows: int, text_mode: TextMode) -> ExecResult
```

Rules:

1. Connect with `sqlite3.connect(f"file:{db_path}?mode=ro&immutable=1", uri=True)` and run
   `PRAGMA query_only=ON`.
2. Install `set_authorizer`. Allow only `SQLITE_SELECT`, `SQLITE_READ`, `SQLITE_FUNCTION` and
   `SQLITE_RECURSIVE`. Everything else is denied → `forbidden`.
3. Install `set_progress_handler(check_deadline, progress_handler_ops)`. It returns non-zero after
   `timeout_s` → `timeout`.
4. Fetch with `fetchmany(max_rows + 1)`. Exceeding `max_rows` → `too_large`.
5. Error mapping:
   - `sqlite3.OperationalError` containing "no such table", "no such column" or "ambiguous column" → `schema_error`;
   - "syntax error" or "incomplete input" → `syntax_error`;
   - "interrupted" → `timeout`;
   - any other `sqlite3.Error` → `runtime_error`.
6. `text_mode` mirrors each official evaluator's `text_factory`. Spider: `lambda b: b.decode(errors="ignore")`.
   BIRD: the official default. Pin both from the evaluator source at WP-0.
7. One connection per call. Parallelise grading with `concurrent.futures.ProcessPoolExecutor`. Never share connections.

### 5.2 Comparison and grading

- `spider_test_suite`: a line-for-line re-implementation of the pinned `exec_eval.result_eq`, including:
  - the column-count check;
  - the column-permutation search with its value-set pruning;
  - an ordered list compare when `'order by' in gold_sql.lower()` (the official **string** test,
    not an AST test, because parity is the contract);
  - an unordered multiset compare otherwise.
- `bird_set`: `set(pred_rows) == set(gold_rows)` (the official BIRD rule).
- `grade(db, pred_sql, gold_sql, mode) -> Grade{correct: bool, status, error_class}`.
  `correct` is true only if `status == "ok"` and the results match. The gold is pre-executed in
  `prepare`, and gold results are cached under `data/raw/gold_cache/`.
- **Gold exclusions** (decided in `prepare`, before any model output exists): gold status ≠ `ok`
  → excluded with reason `gold_<status>`. Exclusions are counted per set in `data_manifest.json`
  and frozen in the pre-registration. Published-number comparability is discussed in Limits.

### 5.3 Error taxonomy (deterministic, no LLM)

- **Execution classes:** every non-`ok` status above.
- **Wrong-result classes:** for `ok` but not `correct`, parse both with `sqlglot` (dialect `sqlite`)
  and assign the **first** differing component, in this order:
  1. `tables`
  2. `joins`
  3. `where`
  4. `group_by`
  5. `aggregates`
  6. `select`
  7. `order_limit`
  8. `distinct`
  9. `literals`
  10. `other`
- Parse failure → `unparsed`.

### 5.4 Parity gate (`reports/dev/parity.json`)

- **Inputs:** all 1,034 Spider dev items. Pairs are (a) gold vs gold, (b) F1 predictions vs gold,
  and (c) the S0-11 perturbations applied to every dev gold.
- **Reference:** the pinned official `exec_eval.eval_exec_match`, run in isolation:
  `uv run --no-project --with sqlparse --with nltk python <pinned checkout>/…`. It is never
  imported into the workspace.
- **Gate:** agreement = 1.0 on (a), (b) and (c). Anything less → **STOP**. Fix the
  re-implementation; never edit the reference.
- **BIRD:** the same harness on pairs (a) and (c) only, using BIRD dev **gold only** (no model
  output, so the seal holds). It is logged in `sealed_access.json` with purpose `parity_gold`.

---

## 6. WP-2: data prep and pre-registration seal

### 6.1 Steps

1. Put the archives in `data/archives/` (the S0-10 commands). Run `uv run dvc repro prepare`.
   - It verifies SHA-256 against `params.yaml`; mismatch → exit 1.
   - It extracts to `data/raw/` and deletes nested inner zips after extraction (disk).
   - It assembles ids: `spider_train:{i}`, `spider_dev:{i}`, `spider_test:{i}`, `bird_dev:{question_id}`.
   - It asserts DB-name and schema-hash disjointness:
     - train ∩ dev = ∅;
     - test DBs ∩ (train ∪ dev) = ∅, dropping and listing overlapping **train** rows when the flag is set;
     - BIRD ∩ Spider = ∅.
   - It executes every gold query (gold exclusions §5.2). Sealed gold runs are logged as purpose `prepare_gold_check`.
   - It samples forgetting items: MMLU-Pro 300 stratified by category; IFEval 200; seed 42.
   - It writes `data/splits.json` (ids only, force-added: `git add -f`, done by the owner) and
     `reports/data_manifest.json` (archive sha256, bytes, per-split n and n_db, exclusions with ids).
   - It writes `reports/seal.json`: per sealed set `{n, n_db, ids_sha256 (sha256 of "\n".join(sorted(ids))), source_sha256}`
     for `spider_test`, `bird_dev` and `spider_test_renamed`.
2. Run `uv run dvc repro rename`. For dev and test DBs, copy each DB to `data/renamed/<set>/<db_id>.sqlite` and rename:
   - table `T` → `tbl_<lower(T)>`;
   - column `c` → `<lower(c)>_col`.

   Use `ALTER TABLE … RENAME TO` and `ALTER TABLE … RENAME COLUMN` (SQLite ≥ 3.25; foreign keys
   follow). In serialisation, table and column order is permuted with seed 42. Questions stay
   unchanged. Gold is rewritten by `sqlglot` AST identifier mapping. Items whose renamed gold fails
   the round-trip (same result rows) are excluded and listed in `reports/rename_roundtrip.json`.
3. Write `reports/external_anchors.json`: OmniSQL-7B 62.6% BIRD dev greedy (LuthorSQL setup),
   OmniSQL-32B 67.0% majority vote, each with URL, access date, setting, and the note
   "not re-run (OQ-6)". These are the only external numbers copy may quote.
4. Run `uv run python -m llm_finetuning.cli preregister`. It writes `reports/preregistration.json`
   and refuses to overwrite:
   - `protocol_version: 1`, `created_at`;
   - `params_sha256`, `seal_sha256` (of `reports/seal.json`), `splits_sha256`;
   - `base_model` (selected + revision);
   - arm definitions F0–F5, P1, P2 (§7) with sealed-set coverage (§9.2);
   - gate block copied from `params.gates`;
   - interval block;
   - comparison modes;
   - honest-outcome sentences (brief §3.4, copied verbatim);
   - `compute_cuts`;
   - `dpo.enabled`.
5. **STOP: owner commits** `data/splits.json` (force-add), `reports/{seal,data_manifest,rename_roundtrip,external_anchors,preregistration,preflight}.json`,
   `dvc.yaml`, `dvc.lock`, `params.yaml`.

### 6.2 Verification

```bash
cd projects/14-llm-finetuning
uv run dvc repro prepare rename && uv run dvc status     # prepare/rename clean
python -c "import json;s=json.load(open('reports/seal.json'));print({k:(v['n'],v['n_db']) for k,v in s.items()})"
uv run pytest -q tests/test_data.py tests/test_rename.py tests/test_seal.py
git ls-files --error-unmatch reports/preregistration.json && git diff --quiet HEAD -- reports/preregistration.json   # after owner commit
```

**STOP if:**

- any disjointness assertion fails and cannot be resolved by the train-drop rule;
- more than 2% of any sealed set is gold-excluded (escalate: this signals an extraction or text-mode bug, not data noise);
- more than 5% of renamed test items fail the round-trip.

---

## 7. WP-3: baselines on Spider dev (no sealed access)

Arm definitions (all local arms in mlx-lm; prompt = `prompts.render`):

| Arm | Model | Prompt | Decoding |
|---|---|---|---|
| F0 | none | TF-IDF nearest train question → its SQL with schema-token substitution (each identifier → highest `difflib.SequenceMatcher` ratio identifier in the target schema) | n/a |
| F1 | base | zero-shot DDL + values, thinking off | greedy, 512 tokens |
| F2 | base | `f2_selected` from the grid (shots from train only) | grid config; vote over result-equivalence groups; ≤ 1 repair round on execution error (the error message is fed back once) |
| F3 | base | F2's template + repair setting, **thinking on**, n = 1 | §4.4 thinking block, budget forcing (S0-8) |
| F4 | Qwen3.6-35B-A3B-4bit | F2's full config (incl. n) | as F2 |
| F5 | kimi-for-coding | F2's template, n = 1, repair as F2 | provider default temperature, thinking disabled |
| P1 | base + SFT adapter | zero-shot DDL + values (training format) | greedy, 512 tokens |
| P2 | P1 + DPO adapter | as P1 | as P1 |

Steps:

1. Run `uv run dvc repro baselines_dev`. It executes these in this order, and stops at the first failure:
   1. F0 and F1 on dev;
   2. the **parity gate** (§5.4) → `reports/dev/parity.json`;
   3. the F2 grid c1–c4 → select `f2_selected` (written back to `params.yaml` by the command and echoed in `baselines_dev.json`);
   4. F3 and F4 on dev;
   5. the F5 dev smoke on 20 items.
2. The hosted projection writes `reports/dev/hosted_projection.json` with `$`/item per sealed set
   (BIRD prompts are larger). It sets `n_items` per set, cluster-sampled by DB with seed 42:
   `n = min(set size, floor(4.00 × share_by_set / $per_item))`, where `share_by_set` is
   proportional to set size. That leaves $1.00 headroom under the $5.00 cap. If either n < 150,
   F5 is dropped on that set and the reason is recorded. It also sets `max_requests` and
   `total_tokens_limit` with 20% headroom.
3. The recorded verbatim-match rate for F1 on dev (lower-cased, whitespace-collapsed, trailing `;` stripped) goes to `baselines_dev.json`.

**Verification:** `jq '.agreement' reports/dev/parity.json` → `1.0` for all three pair types.
`baselines_dev.json` has EX, n, error-class counts, mean prompt/output/thinking tokens and the
served model id for every arm. `uv run dvc status` is clean for `prepare`, `rename` and
`baselines_dev`.

**STOP:**

- parity < 1.0;
- F1 dev EX < F0 dev EX (signals a prompt or extraction bug; escalate before tuning);
- hosted spend ≥ $1.00 during the smoke.

---

## 8. WP-4: LoRA fine-tuning and optional DPO (dev only)

1. Run `uv run dvc repro train_sft`. It runs R1 → R2 → R3 → R4 (→ R5 unless cut).
   - Each run trains on Spider train in the training format (prompt-masked, completion = gold SQL + EOS).
   - Iterations = `ceil(epochs × n_train / batch_size)`.
   - It saves adapters every 0.5 epoch and evaluates **full Spider dev EX (greedy)** at each checkpoint.
   - Selection follows `lora.selection` across R1–R4. R5 is reported only.

   `reports/dev/sft_runs.json` holds:
   - per run: config, train-loss curve, dev EX per checkpoint, wall-clock and peak memory;
   - `selected: {run, checkpoint, adapter_sha256}`.

   If any single run projects > 10 h, apply cut 4 (§3.1) before the next run and record it.
2. Run `uv run dvc repro dpo`. It applies only if `dpo.enabled`:
   1. Sample 8 SQLs per train question from P1 at T = 0.8, label each by execution, and build up to
      2 (correct, incorrect) pairs per question, with incorrect results distinct.
   2. Run mlx-lm-lora DPO (β 0.1, lr 1e-5, 1 epoch). The reference is P1, without fusing if S0-6 allowed that.
   3. Evaluate P2 on dev. Adopt iff `dev_EX(P2) − dev_EX(P1) ≥ 1.0 pp` (H5).
   4. Write `reports/dev/dpo.json`: `{n_pairs, dev_ex_p1, dev_ex_p2, adopted}`.

   Delete any fused bf16 copy after training (disk).
3. Run `uv run dvc repro dev_checks`.
   - **Forgetting:** base vs P\* (thinking off, greedy) on the 500 forgetting items. Score = mean of
     MMLU-Pro accuracy and IFEval prompt-level strict accuracy. Record the drop in pp, with a
     paired row bootstrap (2,000, seed 42) for context. H4 is judged on the point estimate.
     → `reports/forgetting.json`.
   - **Rename check on dev:** F2 and P\* on the renamed dev copy vs the original dev → `reports/dev/rename_dev.json`.
   - **serve-bench:** F1, F2, F3, F4, P1 (and P2) on 200 seeded dev items, concurrency 1.
     Records nearest-rank p50/p95 latency, mean output tokens, peak memory and $/1k queries
     (electricity convention) → `reports/serve_bench.json`.
4. Run `uv run python -m llm_finetuning.cli lock`. It writes `reports/system_lock.json`:
   - `preregistration_sha256`;
   - `base_model`;
   - `f2_selected`;
   - SFT selection, with the adapter **SHA-256 of every file**;
   - the DPO decision and adapter hash;
   - F5 `n_items` and the sorted F5 item-id hash per set;
   - the seeded pass@8 subset hash if cut 5 was applied;
   - generation settings per arm;
   - runtime versions (`mlx`, `mlx_lm`, `mlx_lm_lora`, `sqlglot`, macOS).

   It refuses to overwrite.
5. **STOP: owner commits** `reports/dev/*`, `reports/forgetting.json`, `reports/serve_bench.json`,
   `reports/system_lock.json`, `params.yaml`, `dvc.lock`.

**Verification:** `uv run pytest -q tests/test_train_selection.py tests/test_seal.py`. Check that
`jq '.selected' reports/dev/sft_runs.json` and `jq '.adopted' reports/dev/dpo.json` are present.
Recompute the adapter SHA-256 and confirm it equals `system_lock.json`.

**STOP:**

- selected P1 dev EX ≤ F2 dev EX − 5.0 pp. Escalate before the seal read. The owner decides
  whether to proceed to a likely honest-null read. No re-tuning on any sealed signal.
- forgetting run fails to execute.

---

## 9. WP-5: sealed evaluation, intervals, figures and report

### 9.1 `seal.py` contract

- `load_sealed(set_name, *, purpose)` is the **only** function that returns sealed questions or
  gold. `purpose ∈ {"prepare_gold_check", "parity_gold", "rename_build", "seal_read"}`.
- For `seal_read` it requires all of the following, else it raises `SealError`:
  - `reports/preregistration.json` and `reports/system_lock.json` are tracked
    (`git ls-files --error-unmatch`) and unmodified (`git diff --quiet HEAD --`);
  - their hashes match each other;
  - `ids_sha256` of the loaded ids equals `reports/seal.json`;
  - every adapter hash equals `system_lock.json`.
- Every call appends `{ts, purpose, set, n, git_sha, paths (repo-relative)}` to `reports/sealed_access.json`.
- `seal_read` writes `seal_read_start` and `seal_read_complete` entries. A start without a complete
  **resumes** (generations are keyed by `(set, item_id, arm, sample)` in JSONL, idempotent).
  Starting after a complete raises.

### 9.2 Sealed coverage (frozen in the pre-registration; cut 1 removes the starred cells)

| Set | F0 | F1 | F2 | F3 | F4 | F5 | P1 | P2 (if adopted) | P\* pass@8 |
|---|---|---|---|---|---|---|---|---|---|
| `spider_test` | ✓ | ✓ | ✓ | ✓ | ✓ | subset | ✓ | ✓ | ✓ (or 500-item subset) |
| `bird_dev` | ✓ | ✓ | ✓ | ✓\* | ✓\* | subset | ✓ | ✓ | – |
| `spider_test_renamed` | – | ✓ | ✓ | – | – | – | ✓ | ✓ | – |

P\* = P2 if adopted, else P1. When P2 is adopted, H1–H3 are reported for both, with P2 primary (brief H5).

### 9.3 Steps

1. Run `uv run dvc repro seal_read`. It generates everything, then grades once, and writes
   `reports/sealed_rows.jsonl`. One row per (set, item, arm), compact keys:
   `{s, id, db, arm, ok, st, ec, pt, ot, tt, mid}` = set, item id, db id, arm, correct, exec status,
   error class, prompt / output / thinking tokens, served model id. For pass@8: `k8` = the number
   correct of 8. No SQL text (target < 5 MB). Full generations stay in `data/generations/sealed/`.
   The hosted ledger is seeded from WP-3 spend (`get_ledger(seed_usd=…)`) and capped at $5.00.
2. Run `uv run dvc repro evaluate`. `reports/metrics.json` schema (fractions in 0–1; gate values in pp):

```json
{
  "_meta": {"…": "stamped by scripts/stamp_metrics_meta.py"},
  "protocol_version": 1,
  "preregistration_sha256": "…", "system_lock_sha256": "…",
  "base_model": {"hf_id": "…", "revision": "…", "selected": "primary"},
  "adopted_system": "P1",
  "parity": {"spider_dev": {"n": 1034, "agreement": 1.0}, "bird_gold": {"n": 0, "agreement": 1.0}, "official_commits": {"spider": "…", "bird": "…"}},
  "sets": {"spider_test": {"n": 0, "n_db": 0, "excluded": {"gold_timeout": 0}}, "bird_dev": {}, "spider_test_renamed": {}},
  "arms": {
    "F2": {"spider_test": {"ex": 0.0, "ci95": [0.0, 0.0], "n": 0,
                           "error_classes": {"schema_error": 0, "wrong:joins": 0},
                           "mean_prompt_tokens": 0.0, "mean_output_tokens": 0.0, "mean_thinking_tokens": 0.0}}
  },
  "deltas": {"Pstar_minus_F2": {"spider_test": {"point": 0.0, "lo": 0.0, "hi": 0.0, "n": 0, "n_clusters": 0}}},
  "gates": {
    "G0_seal": {"pass": true, "seal_reads": 1},
    "parity": {"pass": true},
    "H1": {"pass": false, "point_pp": 0.0, "lo_pp": 0.0, "hi_pp": 0.0, "thresholds": {"min_point_pp": 4.0, "ci_lower_gt_pp": 1.0}},
    "H2": {"pass": false, "vs_F3": {}, "vs_F4": {}, "output_tokens_ratio_vs_F3": 0.0, "p50_latency_ratio_vs_F4": 0.0},
    "H3": {"pass": false}, "H4": {"pass": false, "drop_pp": 0.0}, "H5": {"adopted": false, "dev_gain_pp": 0.0}
  },
  "efficiency": {"P1": {"p50_latency_s": 0.0, "p95_latency_s": 0.0, "mean_output_tokens": 0.0, "peak_memory_gb": 0.0, "usd_per_1k_queries_electricity": 0.0}},
  "contamination": {"verbatim_match_rate": {"F1": {"spider_dev": 0.0, "spider_test": 0.0}},
                    "renamed": {"Pstar_minus_F2": {"point": 0.0, "lo": 0.0, "hi": 0.0}, "Pstar_ex_drop": {}}},
  "forgetting": {"base": {}, "Pstar": {}, "drop_pp": 0.0},
  "ceiling": {"Pstar_pass_at_8": {"spider_test": 0.0, "n": 0}},
  "hosted": {"model_requested": "kimi-for-coding", "model_ids_served": [], "spend_usd_cloud_equivalent": 0.0, "cap_usd": 5.0, "n_items": {}},
  "verdict": {"H1": "pass|fail", "sentence": "…"}
}
```

   CIs: `cluster_bootstrap(a, b, clusters=db_id, stat=mean(a) − mean(b), n_resamples=2000, seed=42)`
   for deltas. Single-arm EX CIs use the same helper with `b = 0`. The latency ratio uses
   `serve_bench.json`. The token ratio uses the sealed rows.
3. Write `reports/examples.json`: worked examples chosen **after** the read, deterministically, so
   no hand-picking:
   - **Hook:** the first Spider test id (sorted) where F1 is `ok` but wrong with class `wrong:aggregates` or `wrong:joins` and P\* is correct.
   - **One BIRD item** with evidence, by the same rule.
   - **One P\* failure:** the first id with class `wrong:joins`.

   Each example holds question, gold SQL, F1 SQL and P\* SQL (CC BY-SA attribution in the file).
4. Run `uv run dvc repro figures report`. Figures (Plotly JSON + HTML under `reports/figures/`,
   ≤ 3 per story section):
   1. `ex_ladder`: EX + CI per arm, Spider test and BIRD dev side by side (hero).
   2. `ex_vs_tokens`: EX vs mean output tokens, with p50 latency on hover.
   3. `error_taxonomy_shift`: F1 vs P\* error-class shares.
   4. `sft_dev_curve`: dev EX vs training step, per run.
   5. `forgetting`: base vs P\*.
5. PNGs for docs: add a `"14-llm-finetuning": ("ex_ladder", "ex_vs_tokens", "error_taxonomy_shift", "sft_dev_curve")`
   entry to `DOCS_FIGURES` in `scripts/export_readme_figures.py`, then run it.

### 9.4 Commit and stamp sequence

1. Kimi finishes 9.3.
2. The owner commits.
3. `uv run python scripts/stamp_metrics_meta.py`.
4. `(cd projects/14-llm-finetuning && uv run dvc commit -f evaluate)`.
5. The owner commits again.
6. Add `frozen: true` and the commit comment to `baselines_dev`, `train_sft`, `dpo`, `dev_checks` and `seal_read`.

### 9.5 Verification

```bash
cd projects/14-llm-finetuning
jq '[.[] | select(.purpose=="seal_read_complete")] | length' reports/sealed_access.json   # == 1
uv run pytest -q tests/test_evaluate.py          # reproduction test now active
uv run dvc repro evaluate figures report && git diff --exit-code reports/metrics.json reports/figures reports/report.html
uv run dvc status                                 # "Data and pipelines are up to date."
uv run python ../../scripts/stamp_metrics_meta.py --check
uv run python ../../scripts/check_figure_axes.py && uv run python ../../scripts/check_figure_budget.py
```

**STOP:**

- a second `seal_read_complete`;
- any hash mismatch;
- the hosted cap hit (F5 rows end where the cap hit; reported as partial; never re-run);
- the evaluate rerun is not byte-identical.

Gate failures are **not** stop conditions. They are results, and the honest-outcome text applies.

---

## 10. WP-6: story, docs, diagram and repository gates

1. **`portfolio.yaml`:**
   - `id: 14-llm-finetuning`
   - `title: LLM Fine-Tuning for Text-to-SQL`
   - `topic: NLP & Transformers` (match 04's exact string)
   - `status: working`
   - `order: 14`
   - techniques: LoRA SFT (mlx-lm), execution-feedback DPO (if adopted), execution-graded evaluation, cluster bootstrap, sealed pre-registered read, schema-rename contamination probe
   - `data`: one line
2. **`story.yaml`:**
   - Eight sections with fixed ids, written to `docs/engineering/storytelling-guide.md` and the plan in brief §3.7. Voice is "I".
   - Failure → fix → example → evidence. Examples come only from `reports/examples.json`.
   - The headline EX with its CI appears once in `background` and once in `results`.
   - `**In plain terms:**` cards in background, results and conclusions.
   - `short_version` ≤ 280 characters.
   - Roadmap: 3–4 shipped cards (brief §3.7 drafts, revised to the final facts) and 1 `next` card ("Retrain on BIRD after disk upgrade", gate OQ-3).
   - `figure_captions` (≤ 3 per section).
   - The `data` section links `https://amm-ds.github.io/portfolio/data-registry/spider/` and `/bird/`.
   - The Background diagram fence is `` ```diagram 14-finetune-pipeline ``.
   - Limits:
     - single-database EX, not test-suite accuracy;
     - gold exclusions;
     - contamination (public since 2018);
     - hosted cloud-equivalent cost;
     - the F5 subset;
     - the Qwen3.5 → Qwen3 fallback, if used;
     - external anchors not re-run.
   - Gate outcomes are reported as measured, including failures.
3. **Docs:**
   - `docs/projects/14-llm-finetuning.md`: the blockquote is `short_version`; then Key results, Limits (identical claims), all figures and Development history. Add it to `mkdocs.yml` nav where 15 appears.
   - Project `README.md`: the What / Why / Quickstart / Results / Limits / Reproduce skeleton plus `## Common errors`. The row: symptom `ModuleNotFoundError: mlx_lm` / cause `[mlx] extra not installed (darwin arm64 only)` / fix `uv sync --all-packages --dev --extra mlx`.
   - `DESIGN.md` changelog; `MODEL_CARD.md` filled.
   - Rows in the root `README.md` and `docs/projects/index.md`.
   - Lines in `llms.txt` and `docs/llms.txt`.
4. **Card copy:** `apps/showcase-web/src/lib/cardCopy.ts` gets `CARD_DOES`, `CARD_ACHIEVES` and `CARD_TAGS` entries.
5. **Glossary:** add any missing terms to `apps/showcase-web/src/lib/glossary.json`: LoRA, DPO, execution accuracy, self-consistency, catastrophic forgetting.
6. **Diagram:**
   - Create `apps/showcase-web/src/diagrams/finetunePipeline.ts`, exporting `FINETUNE_PIPELINE_SPEC`. Use the same shape as `pricingPipeline.ts`: `id: "14-finetune-pipeline"`, `direction: "LR"`, and the header comment `// Facts: projects/14-llm-finetuning/{story.yaml,reports/metrics.json}.`
   - Nodes:
     1. `Spider train` (source)
     2. `Schema + question prompt` (task)
     3. `LoRA SFT (mlx-lm)` (model)
     4. `Execution-feedback DPO` (model; **only if adopted**)
     5. `Pre-registration lock` (gate)
     6. `SQLite execution grader` (gate)
     7. `Sealed Spider test + BIRD dev` (gate)
     8. `Verdict` (output)
   - Every `facts` string must be traceable to `metrics.json` or `system_lock.json`.
   - Register the spec in `diagrams/index.ts` (both the map and the export list) and in both mappings in `src/__tests__/diagramSpecs.test.ts`.
7. **Headline numbers:**
   - Add `_m14()` to `scripts/check_headline_numbers.py`. It returns `_fmt(m["arms"][adopted]["spider_test"]["ex"], 4)` and `_fmt(m["deltas"]["Pstar_minus_F2"]["spider_test"]["point"] * 100, 1)`.
   - Add a `CLAIMS` entry with surfaces `["README.md", "story.yaml", "//docs/projects/14-llm-finetuning.md"]`.
   - Add a case to `scripts/tests/test_check_headline_numbers.py`.
8. **Generated files** (never edited by hand):

```bash
uv run python scripts/gen_story_short.py
uv run python scripts/gen_static_registry.py
uv run python scripts/gen_route_manifest.py
uv run python scripts/gen_sitemap.py
```

9. **Remaining surfaces:** `grep -rln 15-dynamic-pricing-rl` outside `projects/15*`, `collaboration/`,
   `deploy/` and `.claude/` lists every surface. Each must have a 14 equivalent or a written reason
   why not.

**Full gates (all must pass; story lint warnings are advisory, errors are not):**

```bash
uv sync --all-packages --dev
uv run ruff check . && uv run ruff format --check . && uv run mypy libs projects apps
uv run lint-imports
uv run pytest -q
uv run python scripts/lint_story_language.py
uv run python scripts/check_docs.py
uv run python scripts/check_short_copy.py --check
uv run python scripts/check_demo_contract.py
uv run python scripts/check_headline_numbers.py --check
uv run python scripts/check_diagram_fences.py
uv run python scripts/check_figure_axes.py && uv run python scripts/check_figure_budget.py
uv run python scripts/stamp_metrics_meta.py --check
uv run python scripts/gen_static_registry.py --check
uv run python scripts/gen_story_short.py --check
uv run python scripts/gen_route_manifest.py --check
uv run mkdocs build --strict
(cd apps/showcase-web && npm ci && npm test && npm run lint && npm run build)
(cd projects/14-llm-finetuning && uv run dvc status)   # up to date
```

Then restart the API (`uv run uvicorn showcase_api.main:app --port 8000`). Check that
`/projects/14-llm-finetuning` and its story load, and that the diagram renders in the web
Background section.

**STOP:**

- any number in copy that `check_headline_numbers.py` or a committed JSON cannot trace;
- a diagram fact not in a committed artifact.

---

## 11. Acceptance criteria

- [ ] WP-0 `preflight.json` committed. The base model selection and the reason are recorded.
- [ ] `reports/preregistration.json` and `reports/system_lock.json` are committed by the owner before the first `seal_read_start`, as shown by git history and `sealed_access.json` timestamps.
- [ ] Parity agreement is 1.0 on Spider dev (3 pair types) and on BIRD gold perturbations.
- [ ] Exactly one `seal_read_complete`.
- [ ] `evaluate` is byte-identical on rerun. `dvc status` for the project is up to date. No new stale stages at the root compared with the WP-1 baseline.
- [ ] `metrics.json` matches §9.3's schema and carries a valid `_meta`.
- [ ] Every gate H1–H5 has a stated verdict in `metrics.json`, README, story and docs, including failures.
- [ ] Hosted spend ≤ $5.00 cloud-equivalent, with the served model ids listed.
- [ ] The offline suite has ≥ 85% coverage, no network and no weights. ruff, mypy (strict) and import-linter are clean.
- [ ] All §10 gates are green. The web diagram renders.

## 12. Verification evidence Kimi reports per WP

Exact commands run with their exit codes, file paths written, `dvc status` output, measured
numbers (wall-clock, peak memory, tok/s, disk free before and after), and every STOP or cut taken
with its reason. Write these in an `execution-notes-14.md` sibling file.

## 13. Risks

| Risk | Mitigation already in the plan |
|---|---|
| Disk (26 GiB free) | S0-1 arithmetic; inner zips deleted; `cache: false` on large outs; owner frees space or skips DPO before any dev result |
| Qwen3.5 vision wrapper | S0-2 to S0-6, fixed fallback `Qwen/Qwen3-4B` |
| Contamination (Spider public since 2018) | Same-base lift is the claim; verbatim probe; schema-renamed sealed copy |
| `kimi-for-coding` model change (K2 retirement reported for end of December 2026) | `model_id_served` per row; more than one id within F5 → F5 reported as mixed and excluded from comparisons |
| Long BIRD prompts beyond the 2,048 training length | `max_prompt_tokens` 6,144 at inference; P\* is tested on BIRD as is. That is the H3 question |
| Gate fails | Honest-outcome text pre-registered; failures are published, not re-run |

## Sources (checked 2026-12-14)

- Qwen3.5-4B / Qwen3-4B / Qwen2.5-Coder-3B / Qwen3-4B-Instruct-2507 metadata: `https://huggingface.co/api/models/<id>`
- mlx-lm Qwen3.5 support (v0.30.7) and the earlier `qwen3_5` load failure: https://github.com/ml-explore/mlx-lm/releases, https://github.com/ml-explore/mlx-lm/issues/1136
- qwen3_5 loader drops vision weights (community): https://huggingface.co/droyster/Qwen3.5-4B-Text-MLX-4bit
- Qwen3.5-4B as image-text-to-text: https://docs.nvidia.com/nemo/automodel/model-coverage/vision-language-models/qwen/Qwen3.5-4B.md
- Existing Qwen3.5-4B MLX LoRA text-to-SQL adapter (feasibility signal only, not an anchor): https://huggingface.co/sahilsangwan/qwen35-4b-text-to-sql-data-forge-lora
- PyPI: mlx 0.32.5, mlx-lm 0.32.2, mlx-lm-lora 5.10.2, sqlglot 30.40.0 (`https://pypi.org/pypi/<pkg>/json`)
- Spider site (test set released; Drive download): https://yale-lily.github.io/spider; repo: https://github.com/taoyds/spider
- Spider test ≈2,147 examples (secondary): https://arxiv.org/pdf/2208.13629
- BIRD site and dev re-release: https://bird-bench.github.io; dev.zip headers: `curl -I https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip`
- BIRD dev mirror sizes (secondary, disagree): https://huggingface.co/datasets/thanhdath/finer-sql-training-bundle/blob/main/README.md
