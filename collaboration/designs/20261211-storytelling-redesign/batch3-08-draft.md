# Batch 3 draft: 08 · LLM inference and serving

Date: 2026-12-12
Designer: Claude Code (design and editorial owner)
Inputs: `docs/engineering/storytelling-guide.md`, `02-rollout-plan.md` §4 (Batch 3 → 08) and §6 (F-08a, F-08b, F-08c), exemplars `projects/01-rag-agent/story.yaml` and `projects/09-agentic-workflows/story.yaml`, and the committed 08 artifacts (`data/prompts.json`, `data/bench_run.json`, `reports/metrics.json`, `reports/remeasure_gate.json`, `reports/latency_bootstrap.json`, `reports/report.html`, `reports/figures/*.json`, `src/inference_serving/bench.py`).
Status: draft for implementer port. No repository file outside this draft was changed.

## How to read and port this draft

- §B replaces `projects/08-inference-serving/story.yaml` whole. `roadmap` differs from `HEAD` by one voice fix only (A3).
- §C replaces `docs/projects/08-inference-serving.md` whole. All 13 table lines, 3 image lines and the mermaid block are byte-identical to `HEAD`.
- §D is the containment edit for the root `README.md` and `docs/projects/index.md`, followed by `gen_story_short.py`.
- The project README (`projects/08-inference-serving/README.md`), the `67.7` surface for `check_headline_numbers.py`, is **not** edited.

## Section map and word counts

Counted with the live `lint_story_language.prose_words` parser (backticked words included).

| Section | Old words | New words | Budget | Opening move |
|---|---:|---:|---:|---|
| `background` | 181 | 217 | 220 (hard cap) | Failure: the rerun that did not hold |
| `objectives` | 231 | 481 | 700 | The naive approach (vendor tok/s) and why it fails |
| `data` | 361 | 378 | 700 | What the data is, with a real prompt and its keyword list |
| `eda` | 227 | 297 | 700 | A finding that changed the plan (thinking mode ate the token cap) |
| `training` | 358 | 562 | 700 | The obvious design (one request, tokens ÷ seconds) and why it loses |
| `evaluation` | 242 | 395 | 700 | A question ("How could these numbers mislead?") |
| `results` | 153 | 714 | 1,200 | A direct answer (fastest, and not provably best) |
| **Main thread** | **1,753** | **3,044** | 4,200 | |
| `conclusions` (incl. collapsed) | 1,181 | 2,003 | — | A lesson led by its story (the failed gate) |

Docs page: 195 → 230 lines; prose words (excluding tables, images and code) 1,412 → 1,955.

## A. Fact flags & notes

**A1. F-08a is resolved in code; one more label in the same spec is imprecise (new flag F-08d, recommend fixing in the port commit, not blocking).** `apps/showcase-web/src/diagrams/servingBenchmark.ts` now says "Seven serving setups" (B0.3), which matches the seven builds. Its `envelope` node still says "Temperature 0, bounded output tokens, reasoning disabled — every call." `params.yaml` sets `reasoning_effort: none` globally but `low` for `gpt-oss:20b`, so reasoning is not disabled on every call. Suggested label: "Temperature 0, 128 output tokens max, reasoning none (gpt-oss: low)." The story and docs prose now say none/low everywhere (the old docs said "reasoning disabled").

**A2. F-08b kept once, in Limits.** The story states the 2026-11-16 label vs 2026-10-15 `started_at` discrepancy only in the first Limits bullet. The docs page states it only in its Limits (it was previously in the Key results STOP paragraph). `reports/remeasure_gate.json` itself is unchanged and still says "committed 2026-11-16 run" and "author-reported"; that is an artifact, not public prose, and is out of scope.

**A3. F-08c voice fixes, including the owner-approved roadmap/key_concepts change.**
- `roadmap` item 2 detail: `(author reports quiet; load unrecorded)` → `(I report quiet; load unrecorded)`. That is the approved one-word swap plus the verb agreement it forces ("reports" → "report"). The other four items and every title/status are byte-identical (checked by script). If you prefer a strictly one-word change, the only grammatical alternative I see is a two-word rewrite ("by my report quiet" reads worse), so I kept this one.
- `key_concepts`: both "author reports quiet" mentions are now "I report it quiet and 128 GB". I also lightly rewrote the five concepts to the guide (no slogan, plain terms) and added a sixth, **Re-measurement gate**, because the story now turns on it (schema allows 4–7).
- Docs header `## Key results (real run, …; author-reported 128 GB, unrecorded in JSON)` → `## Key results (one run, Ollama 0.40.4, Apple-Silicon Mac; 128 GB by my own record, not in the JSON)`. "single **author run**" → "a single run of mine".
- Zero occurrences of "author", "we", "our", "the owner" or `#sec-` remain in either file.
- Out of scope, noticed: the project README says "Author run, one laptop" (`projects/08-inference-serving/README.md:55`). It is the `67.7` checker surface, so I left it; a one-word follow-up ("My run, one laptop") is safe because it does not touch `67.7`.

**A4. Correction to the old docs Limits (claim changed on purpose).** The old docs Limits said the gate returned STOP on "+20.5% one-sided **p95** drift". The gate measures **aggregate throughput** (`measured_agg_tok_per_s` 81.64 vs committed 67.73, `drift_pct` 20.5); run 1's p95 was 0.68 s, which is not +20.5% of anything. The new Limits say "drifted +20.5% in aggregate throughput".

**A5. The drift direction is part of the story now.** Both reruns were *faster* than the committed cell (+20.5%, +6.0%), on a newer Ollama under heavier load, and they disagree with each other by 12.8% of their mean (from `verdict_reason`). `evaluation` says this "suggests the newer server build helped, but the reruns cannot separate the version from the load". That is the only interpretive sentence about the gate, and it is hedged. The old copy already used the one-sided bound (+6% to +20% on tok/s, ≈ $0.10–$0.12 electricity); it is kept.

**A6. The keyword check is weaker than the old copy said, and the draft now says so with a labelled illustration.** `check_output` in `src/inference_serving/bench.py` passes an answer if it contains **any one** expected keyword (case-insensitive). The water-boiling prompt's keywords are `100` and `boil`, and the prompt itself contains "boil". `eda` uses an invented answer ("Water boils at 90 degrees at sea level"), marked "As an illustration", to show that a wrong temperature would pass. No raw answer text is committed (records hold only booleans), so I make no claim that any real answer was wrong. `eda` also notes that each request sends the schema to the server as `response_format`, so schema validity partly reflects the server honouring the request. `notes` in `bench_run.json` is empty, so the instruction-JSON fallback never fired.

**A7. Values added from committed artifacts** (new to the story, not new measurements; all are in the ledger):
- `reports/remeasure_gate.json`: run 1 81.64 tok/s and p95 0.68 s; run 2 71.80 tok/s and p95 0.84 s; 12.8% inter-run disagreement; load averages 17.07 / 13.85 / 13.34; committed models deleted and gate model re-downloaded.
- `reports/latency_bootstrap.json`: c=1 p95 intervals for the six non-headline builds (gpt-oss [1.31, 1.78] etc.). Used to say the fastest build's interval does not overlap the runner-up's.
- `reports/report.html` cost table: electricity for `gemma4:31b-mlx` ($0.4435) and `gemma4:31b-it-qat` ($0.8477), which were not in the old copy; all seven are now in Exact numbers and the results table.
- `data/bench_run.json`: the first record (qwen3.6 c=1, water-boiling, 53 tokens, 0.80 s); qwen3.6 emits identical lengths across repeats and the same 1,810 output tokens in all four cells; the water-boiling records for the Gemma engine pair (Q8_0: 40 tokens, 5.25–8.60 s; MLX: 39 tokens, 1.81–3.22 s); the qwen3.6 c=8 mean latency 6.58 s (derived from the 40 records; the cell's mean TTFT is 5.73 s).
- `data/prompts.json`: the speed-of-light prompt and its keywords `299` / `300,000` / `300000`.
- Derived from committed cells: MoE vs dense Qwen 32B at c=8, 50.24 / 9.37 = 5.4× ("more than 5×"); at c=1 the p95 ranking and the tok/s ranking of all seven builds are identical (used to defuse the tokenizer caveat for the *ranking* only).

**A8. Deliberately not used: `data/bench_run_repeat.json`.** It exists locally but is gitignored and untracked, and the owner chose on 2026-11-26 (`collaboration/designs/20261126-wave8-round3-article-fixes/OPEN_QUESTIONS.md`) to remove every claim that depends on it. Nothing in this draft cites it.

**A9. Fence decisions.**
- **Kept `08-serving-benchmark`** (`background`, required by `diagramSpecs.test.ts`). Facts match the artifacts except the A1 label.
- **Kept `auto-08-inference-serving-1`** (`objectives`). Labels (cell = model/quant/rung · 40 requests; per-cell metrics; packaging-confound and one-runner-quant rules; verdict from recorded trade-offs) are accurate.
- **Dropped `auto-08-inference-serving-2`** (`data`). Its envelope node says "reasoning off", the same inaccuracy as A1, and the `data` section reads fine without it. The spec stays registered.
- **Dropped `auto-08-inference-serving-3`** (`training`). Its first node says "five serving setups", the stale count F-08a fixed in the hand-built spec. The spec stays registered. If you would rather keep a training diagram, regenerating this spec with "seven builds" is a small code task.
- **Kept `auto-08-inference-serving-4`** (Exact numbers). Its labels are file paths and counts (760 requests, 19 cells, 8 prompts), all accurate. The old fence carried 2 extra spaces of indentation inside the block scalar; I removed them. CommonMark allows up to 3, so rendering should not change, but confirm it on the screenshot.

**A10. Structure changes worth a look.**
- `## Results summary` and `## What the evidence shows` became `## What I would reuse` (lessons as "If you … do …, because …"). `## Measured alternatives` is new (load scaling for the four main builds, and the quant and engine pairs at full precision).
- The bootstrap and drift-bound sentences moved from `data` to Exact numbers and Limits; `data` now tells provenance only.
- The evidence-lineage tour ("Follow the raw request records…"), the serving-grid tour ("Follow the serving-grid diagram from left to right"), the measurement-contract tour ("Its first node defines…"), and the dictionary sentences ("Synthetic means made locally.", "Pydantic is a Python library for data checks.", "Deterministic means…", "Latency is the time a request takes.", "MLX and llama.cpp are runners, the software that serves a model.") are gone.
- Docs: `## What the numbers say` is now the opening section and tells the STOP scene in "I". The four old bullets became four short paragraphs, and the slogan "Single-user p95 is the honest interactive SLO; the serving layer's job is keeping that slope shallow" was replaced by a specific claim. The "Every project in this portfolio serves LLMs through one local Ollama endpoint (ADR-0004 …)" paragraph moved to the top of `## Architecture`, so the opening has no ADR ID. Outside placement, `OLLAMA_NUM_PARALLEL`, tokenizer and GSM8K notes moved from Key results into Limits, so each caveat appears once in Key results or once in Limits plus the story. No `## Development history` was added: no superseded run is committed for 08. No inbound `#anchor` links point at this page (checked `docs/`, root and project READMEs, `apps/showcase-web/src`, `scripts/`), so the heading renames are safe.

**A11. Background word count is 217 of the hard 220.** Any port-time wording change there must stay net-neutral, or the lint errors. If you need room, "One compact model was clearly the quickest" → "One compact model was quickest" frees two words.

## B. Full `story.yaml`

````yaml
project_id: 08-inference-serving
short_version: "Re-measurement gate: STOP. A rerun drifted 20.5% against a 10% tolerance, so these numbers are one run. In it, a 4-bit MoE was the fastest of seven LLM setups on one laptop (0.81 s p95, ~$0.12/1M output tokens in electricity), but all seven scored 1.00 on my quality check."
figure_captions:
  quality_quant: "The three extra Gemma 31B builds at one request in flight: 4-bit QAT and 8-bit Q8_0 on llama.cpp, and the MLX build. Each passes the schema check and the keyword check on all 40 answers with zero failures, like every cell in the run, so this table rules out broken output and does not compare quality."
  latency_concurrency: "p95 latency for the four main builds at 1, 2, 4 and 8 requests in flight, with whiskers from p50 to p99. The Qwen MoE rises from 0.81 s to 7.80 s, and on every build p95 at eight requests is 5.5 to 9.6 times its single-request value. One machine, one run."
  toks_per_s: "Mean time to first token and aggregate output tok/s (total output tokens over cell wall time) for the four main builds at 1, 2, 4 and 8 requests in flight. The Qwen MoE leads at every level, about 7× the dense Qwen 32B at one request, and its throughput falls from 67.7 to 50.2 tok/s while its first-token wait grows from 0.07 s to 5.7 s."
  engine_panel: "Gemma 31B at one request: the MLX build (compression not recorded) reaches 18.8 tok/s and 2.47 s p95, against 6.4 tok/s and 7.12 s for the 8-bit Q8_0 build on llama.cpp, about 2.9× the throughput. Runner and compression change together, so this compares two packages, not two engines."
roadmap:
- status: shipped
  title: Standardize the task across all arms
  detail: 8 schema-checked prompts with keyword checklists.
- status: shipped
  title: Commit the full measurement grid
  detail: 760 requests on one laptop (I report quiet; load unrecorded), zero failures.
- status: shipped
  title: Catch a silent config error pre-run
  detail: Thinking hit the 128-token cap; reasoning is none/low by model.
- status: shipped
  title: Re-derive cell metrics offline
  detail: A test re-derives percentiles, tokens, and rates for 19 cells (wall time stored).
- status: next
  title: Validate the choice on shipping hardware
  detail: 'Gate: quiet target hardware, matched-quant runners, and a graded task.'
key_concepts:
- '**Latency percentiles:** p50 is the median response time, p95 the time within which 95% of responses finish, and p99 the 99th-percentile time. With 40 requests per cell, p99 is the slowest one.'
- '**Re-measurement gate:** a rule fixed before the rerun: if the headline cell''s throughput moves more than 10% from the committed value, the result is not called reproduced and the rest of the grid is not rerun.'
- '**Packaging confound:** the runner and the compression format change together, so the 2.9× gap compares two complete builds rather than two engines.'
- '**Bounded-task quality guardrail:** a schema check and a keyword check that every build passes. They rule out broken output, but they cannot rank builds or prove that compression never hurts quality.'
- '**Measurement portability:** absolute results describe one laptop (I report it quiet and 128 GB; load and memory are not in bench_run.json) and one serving stack, so the harness should be rerun on the hardware that will ship.'
- '**Electricity-only cost:** the $0.12-per-1M estimate uses measured tok/s and declared power assumptions. It excludes metered wall power, hardware and input tokens.'
sections:
- id: background
  text_md: |
    Before I published this benchmark, I ran its headline measurement again, and it did not hold. My rule, written in advance, allowed the rerun's throughput to differ by 10%. It came back 20.5% faster, on a newer Ollama build with other heavy jobs on the laptop, so the gate returned STOP. Everything below describes one original run that I could not reproduce.

    That run sent 760 requests to seven local builds of open-weight models on a MacBook, at rising load, and none failed.

    ```diagram 08-serving-benchmark
    ```

    Every published number is computed from these stored per-request records and can be checked without rerunning a model.

    The fastest build was a compressed mixture-of-experts model that uses fewer than a tenth of its parameters for each token. With one request at a time, its 95th-percentile response time was **0.81 s** (95% bootstrap interval 0.77 to 1.01 s), and it produced about 7× the tokens per second of a dense model of similar size. But every build passed my answer checks perfectly, so the run shows which build is fastest, not which answers best.

    **In plain terms:** One compact model was clearly the quickest on this laptop, but I could not reproduce the measurement, and my answer check could not tell the models apart. Reuse the harness, not the numbers.
  figures: []
  metrics_keys: []
- id: objectives
  text_md: |
    I wanted to choose a model, a runner and a compression level for one small structured task on my own laptop. The quick way is to read published tokens-per-second figures and take the top one. Those figures come from other hardware and other prompts, usually with a single user, and a local server can look fine for one person and stall for several. So I fixed what every measurement had to contain before running any model.

    The unit is a cell: one build at one level of concurrency, answering the question set five times, which gives 40 requests. Each cell is judged on four separate records, and the verdict is read across them rather than from a blended score.

    ```diagram auto-08-inference-serving-1
    ```

    Nothing in the contract folds speed, quality and cost into one number, so a trade-off stays visible.

    **Speed for one user and for several.** Each cell records the median, 95th and 99th percentile response times, the wait before the first token arrives (time to first token, TTFT), and output tokens per second. Load rises in four steps, from one to eight requests in flight, because a build that is quick alone can slow badly once requests queue.

    **Answers that keep the format.** Every request must return the same small structured answer, every error is counted, and a keyword check confirms the answer names the expected fact. I set these as a floor that a fast build must not break, not as a ranking.

    **Cost in electricity, with dated comparisons.** Local inference has no API bill, so I priced energy: measured speed times a declared power draw and electricity price. Hosted prices are quoted from public pages with the date I checked them, not from an invented rate card.

    **Comparisons that do not overclaim.** When a runner and a compression format change together, the comparison is labelled as a combination. Compression levels are compared on one runner only, so that one thing changes at a time.

    **A rerun before trust.** The plan required re-measuring the headline cell later and comparing its throughput with the committed value. Drift beyond 10% meant STOP: the result is not called reproduced, and the rest of the grid is not rerun. That is the rule that fired.

    The table sets each part of the contract against the committed run.

    | Contract | What is recorded | Committed run |
    |---|---|---|
    | No failures | errors per cell | 0 of 760 requests |
    | Answer format | schema-valid rate | 1.00 in all 19 cells |
    | Expected fact | keyword rate | 1.00 in all 19 cells |
    | Speed, one request | p50 / p95 / p99, TTFT, tok/s | fastest p95 0.81 s (Qwen MoE) |
    | Speed under load | the same at 1, 2, 4 and 8 in flight | fastest p95 rises to 7.80 s at 8 |
    | Cost | electricity per 1M output tokens | about $0.12 for the fastest build |
    | Reproducibility | headline throughput within ±10% on rerun | STOP: run 1 at +20.5% |
  figures: []
  metrics_keys: []
- id: data
  text_md: |
    The task is eight general-knowledge questions I wrote for this benchmark, so nothing is downloaded and no dataset licence applies; the models carry their own licences. Each question comes with a short list of acceptable keywords. One asks, *"Approximately how fast does light travel in vacuum? One sentence, confidence, citation."* Its answer passes the keyword check if it contains 299, 300,000 or 300000, so either common way of writing the speed counts.

    Every answer must fit one schema: a sentence, a confidence score between zero and one, and a citation. The request around it is identical for every call: temperature 0, at most 128 output tokens, and reasoning set to `none`, except for gpt-oss, which needs `low`. Fixing the task this tightly is what makes timings comparable across builds, because every build is asked for the same short, bounded output.

    Each request lands in a raw record with its latency, time to first token, output tokens, both check results and any error. The first of the 760 records is the water-boiling question sent to the fastest build, answered in 53 tokens and 0.80 s, passing both checks.

    With temperature at zero, that build's answers repeated exactly. It wrote the same 53 tokens for the water-boiling question in all five repeats, and the same total output at every load level, so its slowdown under load is a matter of timing, not of longer answers.

    The raw records are the source of truth. The cell aggregates, the report and every chart are computed from them offline, and a test recomputes the percentiles, token totals and rates of all 19 cells from the records and checks them against the published values. The one input taken from the stored cells instead is wall time, which the aggregate throughput divides by.

    The builds come from three model families. Gemma appears in four builds, so that runner and compression can each be compared, and the fastest build, Qwen's mixture-of-experts model, is the Qwen MoE from here on.

    | Arm | Builds | Requests in flight | Cells |
    |---|---|---|---:|
    | Main grid | Qwen MoE, gpt-oss, Gemma 31B on MLX, dense Qwen 32B | 1, 2, 4, 8 | 16 |
    | Extra Gemma 31B builds | 8-bit and 4-bit QAT on llama.cpp, MLX build | 1 | 3 |
    | **Total** | 7 builds | | **19 cells, 760 requests** |
  figures: []
  metrics_keys: []
- id: eda
  text_md: |
    The first smoke test turned up a configuration problem that looked like a broken model. The Qwen MoE thinks before it answers by default, and its hidden reasoning used up the whole 128-token budget, so its cell returned no valid answers at all. Timing it in that state would have measured how fast it fills a budget with reasoning, not how fast it answers. Setting reasoning to `none` for that model, and to `low` for gpt-oss, and repeating the affected runs fixed it. Every committed cell ran with that setting.

    After that change, the checks stopped finding anything. In the committed run, all 760 answers fit the schema and contained an expected keyword, a rate of 1.00 in every one of the 19 cells. The table of the three extra Gemma builds shows the same tie: each passes both checks on all 40 answers.

    A tie this complete says the check is easy, not that the builds are equal. The keyword check passes an answer that contains any one of its keywords, ignoring case. For the water-boiling question the keywords are "100" and "boil", and the question itself says "boil", so an answer that echoes the question passes whatever temperature it gives. As an illustration, "Water boils at 90 degrees at sea level" would pass. The format check is loose in a similar way: each request hands the schema to the server as its required response format, so a valid layout shows that the request was honoured, not that the answer is right.

    I kept both checks, because they still do one job: they rule out a build that wins on speed by breaking the format or dropping the fact. They cannot rank builds by quality, and that limit decides how the results can be read.
  figures: [quality_quant]
  metrics_keys: []
- id: training
  text_md: |
    Nothing is trained here. What I built is the measuring harness, and its main design question was how to create load. The simplest benchmark sends one request, waits for it, and divides tokens by seconds. That number says nothing about requests that overlap, which is the situation a server exists for.

    ### Load is capped at the client, and one clock covers the cell

    The harness shuffles a cell's 40 requests with a fixed seed and uses an asyncio semaphore to keep one, two, four or eight of them in flight. Each request streams its answer, so the harness sees the first token arrive as well as the last. A single clock spans the whole cell, which gives aggregate throughput: total output tokens divided by the cell's wall time. In the excerpt, the clock starts before the first request is released and stops after the last one returns.

    ```python
    semaphore = asyncio.Semaphore(concurrency)
    rng = random.Random(seed)
    jobs = [(p, rep) for rep in range(cfg.repeats) for p in PROMPTS]
    rng.shuffle(jobs)

    async def guarded(prompt: BenchPrompt, rep: int) -> RequestRecord:
        async with semaphore:
            return await chat_once(
                client, cfg, model, prompt, rep,
                reasoning_effort=reasoning_effort, notes=notes,
            )

    start = time.perf_counter()
    records = list(await asyncio.gather(*(guarded(p, rep) for p, rep in jobs)))
    wall_time_s = time.perf_counter() - start
    cell = build_cell(
        records, model=model, engine=engine,
        concurrency=concurrency, wall_time_s=wall_time_s,
    )
    return cell, records
    ```

    Excerpt from [bench.py](https://github.com/amm-ds/portfolio/blob/main/projects/08-inference-serving/src/inference_serving/bench.py).

    More load did not buy more throughput. For gpt-oss, the dense Qwen 32B and Gemma on MLX, aggregate tokens per second stayed flat as load rose, and for the Qwen MoE it fell about 26%.

    The extra time went into waiting to start. With eight requests in flight, a Qwen MoE request took 6.6 s on average, and 5.7 s of that passed before its first token arrived. That pattern fits a server that decodes one request at a time, but this run does not isolate the cause, and the server's parallel-request setting was not recorded.

    The throughput chart shows both effects together: first-token waits climb with load while throughput barely moves.

    ### The runner comes with the download

    I wanted to compare the two runners Ollama offers on Apple silicon, llama.cpp and MLX, on the same model. This Ollama build has no switch for that. It picks the runner from the model file, so the harness asks the server which runner actually loaded each model and records the answer. The price of that design is that a runner comparison is also a file comparison. The registry has no MLX build of the Qwen MoE, and an earlier attempt to convert it failed on its switch-expert weights, so that cell is recorded as missing rather than forced. For Gemma an MLX build exists, but its compression level is not recorded, so the only available pair changes runner and compression together.

    ### Compression is compared on one runner

    To see what compression alone buys, two Gemma 31B builds run on the same llama.cpp runner: an 8-bit build and a 4-bit build made with quantization-aware training (QAT), which trains the model to tolerate low-precision weights.

    At one request, the QAT build produced 9.8 tokens per second against 6.4 for the 8-bit build, about 53% more, and both passed every check. The speed gain is measured. The quality tie is the saturated check again, so it does not show that the smaller build answers as well.

    ### Active parameters set the pace

    The Qwen MoE and the dense Qwen 32B are close in total size, but the MoE runs only about 3B parameters per token. It produced about 7× the dense model's tokens per second with one request in flight and still more than 5× with eight. That fits the much smaller active set, though the two are not matched on compression either, so it compares builds rather than isolating architecture.
  figures: [toks_per_s]
  metrics_keys: []
- id: evaluation
  text_md: |
    How could these numbers mislead? Four ways matter here, and the first of them actually happened.

    **The run might not repeat.** The plan was to re-measure the headline cell, the Qwen MoE with one request in flight, and compare its throughput with the committed 67.7 tokens per second, allowing 10% either way.

    The first rerun came back 20.5% faster and failed the gate. A second rerun passed at 6.0%, but the two reruns disagreed with each other by about 13%, so that pass showed an unstable host, not a repeatable result.

    The host had changed under the benchmark. Ollama had moved from 0.40.4 to 0.40.17, every committed model had been deleted and the test model downloaded again, and the machine was carrying sustained heavy load from other jobs. Getting faster under heavier load suggests the newer server build helped, but the reruns cannot separate the version from the load.

    By the rule I set in advance, that meant STOP. The remaining cells were never rerun, and the committed numbers describe one original run. Both reruns were faster, by 6% to 20%, so I read that range as a one-sided bound: on this hardware, throughput may be that much higher than committed and electricity cost that much lower.

    **A percentile from 40 requests is coarse.** With nearest-rank percentiles, the 99th percentile is simply the slowest request in the cell, and the bootstrap interval on the headline p95 reaches up to that slowest request. The intervals still separate the fastest build from the runner-up at one request, but they cannot rank builds whose intervals overlap.

    **The grader might invent differences.** One deterministic parser scores every answer with the same rules. A human grader's standards could drift across hundreds of answers, and a model judge would add another unmeasured model, so neither is used. The cost is the weakness the exploration found: an identical check that every build passes.

    **The arithmetic might be wrong.** Aggregates are computed offline from the raw records, and a test recomputes every published cell from them, so an error in the percentile or throughput code would fail that test before it reached a chart.

    The latency chart shows the cost of load that a single-user number hides: on every build, p95 with eight requests in flight is 5.5 to 9.6 times its single-request value.
  figures: [latency_concurrency]
  metrics_keys: []
- id: results
  text_md: |
    On this run, the Qwen MoE was the fastest build at every load level I tried, and nothing in the run says it is the best one.

    With one request in flight, its median response took 0.63 s and 95% of responses finished within **0.81 s** (95% bootstrap interval 0.77 to 1.01 s). It produced 67.7 output tokens per second, about 7× the dense Qwen 32B and nearly twice gpt-oss, the runner-up (one run, see Limits).

    Tokens per second is not a perfectly fair yardstick across model families, because each model splits text into tokens its own way. Response time has no such problem, and at one request it ranks the seven builds in exactly the same order as throughput does, so the ranking does not depend on how tokens are counted.

    **It stayed fastest under load, but not fast.** With eight requests in flight its p95 rose to 7.80 s, still ahead of gpt-oss at 9.04 s and far ahead of the dense Qwen at 31.27 s. A sub-second answer is a single-user result on this laptop, not a property of the model.

    **Fastest cannot mean best here.** Every build, the slowest included, scored 1.00 on both answer checks, so the ranking is a speed ranking among builds that all cleared a low bar. Choosing the MoE for real traffic assumes its answers are good enough for the task, and this run does not test that. A graded task that some builds can fail is the next step on the roadmap.

    **The runner gap is large but not clean.** For Gemma at one request, the MLX build produced about 2.9× the tokens per second of the 8-bit build on llama.cpp, 18.8 against 6.4.

    The difference is speed, not wordiness. Asked the water-boiling question, both builds wrote answers of almost the same length, but the llama.cpp build never finished in under 5 s, while the MLX build never took longer than 3.2 s.

    That does not make MLX the faster runner. The MLX build's compression level is not recorded, the llama.cpp build is 8-bit, and the registry offers no pair with matching compression, so the 2.9× compares two complete packages. It says which combination to pick on this laptop, not which runner is faster. The runner chart sets the two builds side by side, throughput and tail latency.

    **Electricity is cheap, and that settles less than it seems.** Local inference has no API bill. At its measured speed, and with the declared power draw and electricity price, the MoE's output costs about $0.12 per million tokens in electricity.

    When I checked hosted prices on 2026-11-29, the same Qwen model started at $0.40 per million output tokens in the LiteLLM catalog, above my electricity cost, but gpt-oss started at $0.085 on OpenRouter, below its local $0.21. So local wins on one model and loses on the other, before counting the laptop, input tokens or metered power, none of which the estimate includes.

    The table lists all seven builds at one request in flight, where every build was measured, with the eight-request p95 where that was measured too. Electricity uses each build's best measured throughput.

    | Build | Runner | p95, 1 request | Output tok/s, 1 request | p95, 8 requests | Electricity per 1M output tokens |
    |---|---|---:|---:|---:|---:|
    | **Qwen MoE (qwen3.6:35b-a3b, Q4_K_M)** | llama.cpp | **0.81 s** | **67.7** | **7.80 s** | **$0.12** |
    | gpt-oss 20B (MoE, MXFP4) | llama.cpp | 1.64 s | 36.8 | 9.04 s | $0.21 |
    | Gemma 31B, MLX build | MLX | 2.47 s | 18.8 | — | $0.44 |
    | Gemma 31B (`gemma4:31b`) | MLX | 2.52 s | 17.6 | 16.06 s | $0.45 |
    | Gemma 31B, 4-bit QAT | llama.cpp | 4.69 s | 9.8 | — | $0.85 |
    | Dense Qwen 32B | llama.cpp | 5.06 s | 9.6 | 31.27 s | $0.83 |
    | Gemma 31B, 8-bit Q8_0 | llama.cpp | 7.12 s | 6.4 | — | $1.30 |

    **In plain terms:** For one user on this kind of laptop, the compact MoE model is the setup to try first, at pennies per million tokens. Before relying on it, rerun the harness on the machine that will serve and add a task that grades the answers.
  figures: [engine_panel]
  metrics_keys: []
- id: conclusions
  text_md: |
    ## What I would reuse

    The most useful step in this project was a test I failed. I had a clean grid, zero failures and a clear winner, and a rerun of one cell under a rule written in advance showed that I could not reproduce it on the same laptop. Without the gate, this page would present a single run as a measurement of the hardware. If you publish a benchmark, rerun its headline cell under a tolerance you fixed beforehand, because one run cannot show how far its own numbers move.

    **Record the host with the timings.** My run file stores the Ollama version and the platform, but not memory, load or the server's parallel-request setting. So "a quiet 128 GB machine" rests on my own note, and the parallel setting cannot be reconstructed at all. The gate file, written later, does record load averages, which is how I know the rerun host was busy. If you benchmark on a machine that does other work, write its load, memory and server settings into the same record as the timings.

    **Check defaults that change what you measure.** The reasoning default turned a speed test into a test of how quickly a model fills its token budget with hidden reasoning. If a model can think before answering, set its reasoning budget explicitly and read one answer by hand before timing anything.

    **A check every arm passes is a floor, not a ranking.** The schema and keyword checks earned their place by ruling out broken output, but once every build scored 1.00 they could no longer separate anything. If quality matters to the choice, include at least one task that some builds fail.

    **Keep the raw requests.** Because every request is stored, I could re-derive all 19 cells, bootstrap the percentiles and price the electricity without running a model again. That record is the part of this project that transfers; the absolute values do not.

    ## Limits

    - **Re-measurement stopped:** the hand-assembled `reports/remeasure_gate.json` records `STOP`. Run 1 measured 81.64 tok/s against the committed 67.73, a drift of +20.5%, beyond the ±10% tolerance; run 2 passed at +6.0% (71.80 tok/s), and the two runs disagree by 12.8% relative to their mean. The host moved from Ollama 0.40.4 to 0.40.17, the committed models had been deleted and the gate model re-downloaded, and the machine carried sustained co-tenant load (load averages 17.07, 13.85 and 13.34). Per E10, the rest of the grid was not run. The committed results therefore describe the original run, not a successfully reproduced result on the re-measurement host. The gate file labels the committed run 2026-11-16, but the raw record's `started_at` is 2026-10-15; the latter is the run date.
    - **One host, state partly unrecorded:** all measurements come from one Apple-silicon MacBook with macOS 26.5 arm64 and Ollama 0.40.4. I report it as a quiet 128 GB machine, but load and memory are not recorded in `bench_run.json`, so absolute latencies are single-host snapshots rather than portable service levels.
    - **Outside placement:** [arXiv:2511.05502](https://arxiv.org/abs/2511.05502) reports MLX's highest sustained throughput among five Apple-Silicon runtimes under its settings, with Ollama behind. [vllm-metal v0.28](https://vllm.ai/blog/2026-09-22-vllm-metal-v0-28-0) provides scheduled concurrent serving, and [SiliconBench](https://neurips.cc/virtual/2026/poster/139658) tests nine engines through concurrency 16. Different hardware, models, and tasks prevent a like-for-like comparison. Flat or falling throughput here may be Ollama-specific; this run does not test a batching server.
    - **Cost completeness:** the $0.12-per-1M estimate is electricity only at declared assumptions (100 W, $0.30/kWh); hardware and input tokens are excluded. Hosted output prices checked 2026-11-29 start at `$0.40/1M` for Qwen3.6-35B-A3B in the [LiteLLM catalog](https://models.litellm.ai/models/qwen3.6-35b-a3b), above local electricity, and `$0.085/1M` for gpt-oss-20b on [OpenRouter](https://openrouter.ai/openai/gpt-oss-20b/pricing), below the local `$0.21` estimate. These are prices, not matched-task benchmarks. Wall power was not measured; Project 13's separate 65 W assumption is also unmeasured.
    - **Engine causality:** packaging and quantization confound engine differences. No same-quant cross-runner pair exists for these models; the missing MLX tag and failed conversion attempt were recorded rather than forced.
    - **Quality saturation and token accounting:** every cell scored `1.00` on both bounded checks, and mean output length by cell was `34–45` tokens. The keyword check passes an answer containing any one listed keyword, and the schema is also sent to the server as the required response format. This saturated check does not compare answer quality. Output tok/s is not like-for-like across tokenizers.
    - **Unrecorded parallelism:** `OLLAMA_NUM_PARALLEL` was not recorded, so the server-side parallel-request setting cannot be reconstructed.
    - **Coarse percentiles:** with `n = 40` per cell, p99 is the maximum observation and the p95 bootstrap upper bound equals the cell maximum. The `2.9×` and `+53%` ratio bounds assume similar drift on both cells.
    - **Removed quality path:** the untested, unused GSM8K quality-eval and quant-pair code was deleted; it produced none of this article's results.
    - **Unproven repeats:** re-measurement on quiet, dedicated hardware waits for access. Quantization-matched engine isolation waits for suitable builds.

    The charts and the full cell table are in the [full evaluation report](https://amm-ds.github.io/portfolio/projects/08-inference-serving/).

    ## Exact numbers

    The committed grid is the 2026-10-15 `--full` run on one Apple-silicon MacBook (128 GB unified memory by my own record; host load and memory are not recorded in `bench_run.json`), shared by the central and graphics processors, with macOS 26.5 on the arm64 processor architecture. `Ollama` 0.40.4 is the serving stack. The evidence path below runs from the committed raw inputs to the published files without another run.

    ```diagram auto-08-inference-serving-4
    ```

    The first reference table maps each model name to its architecture, quantization, and runner.

    | model | architecture | quant | runner |
    |---|---|---|---|
    | qwen3.6:35b-a3b-q4_K_M | 3B-active MoE | Q4_K_M | llama.cpp |
    | gpt-oss:20b | MoE | MXFP4 | llama.cpp |
    | gemma4:31b | dense | not recorded | MLX |
    | qwen3:32b (`--full`) | dense | not recorded | llama.cpp |
    | gemma4 q8_0 / -qat (`--full`) | dense | Q8_0 / QAT-int4 | llama.cpp |

    No committed artifact establishes precision for the plain `gemma4:31b` or `qwen3:32b` tags, or for the separate `gemma4:31b-mlx` build. gpt-oss uses MXFP4, a compact 4-bit floating-point format.

    All 19 cells derived from the raw record have schema-valid rate `1.00`, keyword quality rate `1.00`, and zero failures. The next table keeps selected cells, rounded to 4 decimals; all `19` cells remain in `reports/metrics.json`: p50/p95/p99 latency in seconds, mean TTFT in seconds, and aggregate tok/s.

    | cell | c=1 | c=2 | c=4 | c=8 |
    |---|---|---|---|---|
    | qwen3.6:35b-a3b-q4_K_M p50 / p95 / p99 | 0.6315 / 0.8114 / 1.0078 | 1.3988 / 1.8211 / 2.0091 | 3.4733 / 3.8625 / 3.9619 | 7.1800 / 7.7998 / 7.9760 |
    | qwen3.6 mean TTFT | 0.0712 | 0.7331 | 2.5054 | 5.7291 |
    | qwen3.6 aggregate tok/s | 67.73 | 63.58 | 52.26 | 50.24 |
    | qwen3:32b p50 / p95 / p99 | 3.4228 / 5.0589 / 5.8823 | 6.7456 / 8.5239 / 9.2255 | 14.2829 / 16.3139 / 16.8144 | 28.6865 / 31.2659 / 32.3851 |
    | qwen3:32b aggregate tok/s | 9.56 | 10.01 | 9.59 | 9.37 |
    | gemma4:31b-mlx c=1 p50 / p95 / p99 | 1.8084 / 2.4748 / 3.2160 | — | — | — |
    | gemma4:31b-mlx c=1 tok/s | 18.79 | — | — | — |
    | gemma4:31b-it-q8_0 c=1 p50 / p95 / p99 | 5.1557 / 7.1172 / 8.5988 | — | — | — |
    | gemma4:31b-it-q8_0 c=1 tok/s | 6.43 | — | — | — |
    | gemma4:31b-it-qat c=1 p50 / p95 / p99 | 3.4758 / 4.6887 / 4.9065 | — | — | — |
    | gemma4:31b-it-qat c=1 tok/s | 9.83 | — | — | — |

    The per-cell bootstrap (`reports/latency_bootstrap.json`, 2,000 resamples, seed 42) bounds the headline qwen3.6 c=1 p95 at 0.81 s [0.77, 1.01] and its p50 at 0.63 s [0.61, 0.68]. At c=1, the p95 intervals for the other builds are gpt-oss:20b [1.31, 1.78], gemma4:31b-mlx [2.20, 3.22], gemma4:31b [2.30, 2.68], qwen3:32b [4.36, 5.88], gemma4:31b-it-qat [4.39, 4.91], and gemma4:31b-it-q8_0 [6.38, 8.60]. The re-measurement gate's `+6.0%` to `+20.5%` (`+6%` to `+20%`, one-sided) run-to-run drift bounds aggregate throughput (`67.7` tok/s) and electricity (`≈ $0.10–$0.12/1M`).

    The re-measurement gate, as recorded in `reports/remeasure_gate.json`:

    | Gate run | Ollama | Aggregate tok/s | p95 (s) | Drift vs committed 67.73 | Verdict |
    |---|---|---:|---:|---:|---|
    | Committed run | 0.40.4 | 67.73 | 0.81 | — | — |
    | Run 1 | 0.40.17 | 81.64 | 0.68 | +20.5% | fail |
    | Run 2 | 0.40.17 | 71.80 | 0.84 | +6.0% | pass |
    | **Gate** | | | | tolerance ±10% | **STOP** |

    Electricity per 1M output tokens at each build's best measured aggregate throughput (`reports/report.html`, 100 W, $0.30/kWh): qwen3.6:35b-a3b-q4_K_M $0.1230 (67.7 tok/s), gpt-oss:20b $0.2085 (40.0), gemma4:31b-mlx $0.4435 (18.8), gemma4:31b $0.4496 (18.5), qwen3:32b $0.8327 (10.0), gemma4:31b-it-qat $0.8477 (9.8), gemma4:31b-it-q8_0 $1.2953 (6.4).

    The tables also preserve a missing combination. The registry has no MLX tag for qwen3.6:35b-a3b; an earlier conversion attempt failed on switch-expert weights, the parameters used by this `MoE` design. The cell is recorded as missing, not silently omitted. Engine comparisons remain engine-plus-packaging comparisons.

    ## Measured alternatives

    Load scaling for the four main builds, from the committed cells (p95 at eight requests in flight over p95 at one; aggregate tok/s at one and at eight):

    | Build | p95 c=8 / c=1 | tok/s c=1 → c=8 |
    |---|---:|---|
    | qwen3.6:35b-a3b-q4_K_M | 9.6× | 67.7 → 50.2 (−26%) |
    | gemma4:31b (MLX) | 6.4× | 17.6 → 18.5 |
    | qwen3:32b | 6.2× | 9.6 → 9.4 |
    | gpt-oss:20b | 5.5× | 36.8 → 40.0 |

    Quantization on one runner (llama.cpp, c=1): gemma4:31b-it-qat (QAT-int4) reaches `9.83` tok/s versus `6.43` for gemma4:31b-it-q8_0, a `53%` throughput gain, with both bounded checks at 1.00. Engine pair (c=1): gemma4:31b-mlx reaches 18.79 tok/s and 2.47 s p95 versus 6.43 tok/s and 7.12 s for gemma4:31b-it-q8_0, about 2.9×, with quantization confounded.

    ## Protocol

    - **Cell construction:** model × quant × concurrency rung (1/2/4/8), with 5 suite repeats = 40 requests. Async HTTPX streaming receives tokens as they arrive. Requests go to `/v1/chat/completions` with `json_schema` enforcing the answer structure, semaphore pacing, and a cooldown pause between cells. Quant and engine arms run only at concurrency 1. The runner is read from `/api/ps`.
    - **Request envelope:** temperature `0`, `max_tokens` `128`, `reasoning_effort` `none` (gpt-oss: `low`), all set in `params.yaml`.
    - **Metric definitions:** nearest-rank p50/p95/p99 latency selects observed response times at each percentile. With `n = 40`, p99 is the maximum observation. TTFT is averaged across requests. Aggregate tok/s uses total output over cell wall time. Schema-valid rate, keyword quality rate, and failures are recorded per cell; the keyword rule is `check_output` in `src/inference_serving/bench.py` (any listed keyword, case-insensitive).
    - **Cost estimate:** divide `1M` tokens by measured tok/s to obtain hours, then multiply by declared `0.1 kW` draw and `$0.30/kWh`. Hosted comparisons use dated public prices, not a hypothetical rate card. The bounded default (3 models × 3 rungs) targets under 45 minutes; `--full` adds qwen3:32b, concurrency 2, and the quant/engine cells.
    - **Quoted examples:** the speed-of-light and water-boiling prompts and their keyword lists are in `data/prompts.json`. The first raw record (qwen3.6 c=1, water-boiling, 53 tokens, 0.80 s), the five water-boiling records per Gemma engine-pair build, and the qwen3.6 c=8 mean latency (6.58 s) and mean TTFT (5.73 s) come from `data/bench_run.json`. The gate runs and host state are in `reports/remeasure_gate.json`; the bootstrap intervals in `reports/latency_bootstrap.json`; the per-build electricity table in `reports/report.html`; hosted prices were checked on 2026-11-29 at the linked pages.

    **In plain terms:** On one laptop, in one run I could not reproduce, a compact 4-bit model was the fastest of seven setups and every setup passed the same easy answer check. The harness and its raw records are ready to rerun on the machine that will actually serve.
  figures: []
  metrics_keys: []
````

## C. Full `docs/projects/08-inference-serving.md`

````markdown
# 08 · LLM Inference & Serving

**Domain:** LLM Systems · **Data:** fixed 8-prompt structured-output
benchmark (synthetic task, no download) · **Status:** working showcase on
the standard platform

> Re-measurement gate: STOP. A rerun drifted 20.5% against a 10% tolerance, so
> these numbers are one run. In it, a 4-bit MoE was the fastest of seven LLM
> setups on one laptop (0.81 s p95, ~$0.12/1M output tokens in electricity),
> but all seven scored 1.00 on my quality check.
>
> Anyone deciding between local and cloud LLM serving usually gets vendor
> rate cards, not measurements of the stack they would actually run.
> Headline: on this laptop the 4-bit MoE is the fastest setup at ~$0.12 per 1M output tokens
> with single-digit-second p95 through concurrency 8 — measured on the real
> endpoint, 760 requests, zero failures; the re-measurement gate returned STOP.
>
> [Case study source and figure specs on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving)

## What the numbers say

Before I published this benchmark, I ran its headline measurement again, and
it did not hold. My rule, written in advance, allowed the rerun's throughput to
differ by 10%. It came back 20.5% faster, on a newer Ollama build with other
heavy jobs on the laptop, so the gate returned STOP and I did not rerun the
rest of the grid. Every number on this page describes one original run that I
could not reproduce.

That run sent 760 requests to seven local builds of open-weight models on one
MacBook, at one, two, four and eight requests in flight, and none failed. The
task was eight short general-knowledge questions I wrote myself, each answered
in the same small structured format, so the measurements describe that task,
not production traffic.

The fastest build was a 4-bit mixture-of-experts model that uses about 3B of
its 35B parameters per token. With one request at a time, 95% of its answers
finished within 0.81 s, and it produced about 7× the tokens per second of a
dense 32B model. Every build also passed both of my answer checks on every
request, so the run shows which build is fastest, not which answers best.

Load did not buy throughput. Aggregate tok/s is flat for gemma4, gpt-oss and
qwen3:32b and falls for the qwen3.6 MoE (67.7 → 50.2) as concurrency rises.
The extra time goes into waiting for the first token: at concurrency 8 the MoE's
mean time to first token is 5.7 s. This run does not isolate memory bandwidth,
batching, or another cause.

p95 grows roughly in step with concurrency on every arm. The c=8/c=1 p95 ratios
are 5.5× (gpt-oss), 6.2× (qwen3:32b), 6.4× (gemma4 MLX), and 9.6× (qwen3.6
MoE), so a sub-second single-user p95 says little about eight users sharing the
same laptop.

Reasoning defaults turned out to be a serving concern. qwen3.6 defaults to
thinking mode, which silently burned the entire 128-token budget (0 valid
answers) in a smoke test. `reasoning_effort: none` (per-model override, `low`
for gpt-oss) bounds the decode and took the schema-valid rate to 1.00.

## Key results (one run, Ollama 0.40.4, Apple-Silicon Mac; 128 GB by my own record, not in the JSON)

On this run, qwen3.6:35b-a3b-q4_K_M was the fastest build at every concurrency
level, and nothing in the run says it is the best one.

Full run: 19 cells, **760 requests, zero failures, schema-valid rate 1.00 and
keyword-quality 1.00 in every cell** (8 fixed prompts x 5 repeats per cell,
`temperature 0`, `max_tokens 128`, `reasoning_effort` `none`, `low` for
gpt-oss). These numbers are a single run of mine on one machine: host memory
and load were not recorded in `data/bench_run.json`. The raw full-grid record
is committed at
[`data/bench_run.json`](https://github.com/amm-ds/portfolio/blob/main/projects/08-inference-serving/data/bench_run.json)
(760 requests, 2026-10-15). An offline test re-derives latency percentiles,
token totals, and rates for all 19 published cells from those raw records (cell
wall time is taken from the stored cell); `report` only re-renders the cells
already stored in the run. A per-cell bootstrap over the 40 committed request
latencies (`reports/latency_bootstrap.json`, 2,000 resamples, seed 42) bounds
the headline qwen3.6 c=1 p95 at **0.81 s [0.77, 1.01]** (p50 0.63 s [0.61,
0.68]), while the re-measurement gate's +6.0% to +20.5% (+6% to +20%, one-sided)
run-to-run drift bounds aggregate throughput (67.7 tok/s) and the electricity
figure (≈ $0.10–$0.12/1M). With n=40, the p95 bootstrap upper bound equals the
cell maximum, so it is coarse. The 2.9× and +53% ratio bounds assume similar
drift on both cells. Regenerate on your hardware with
`bench --full && report` and compare cell-for-cell.

**Re-measurement verdict: STOP.** The hand-assembled
`reports/remeasure_gate.json` re-measures the headline cell's aggregate
throughput. Run 1 measured 81.64 tok/s against the committed 67.73, a drift of
+20.5%, beyond the ±10% tolerance; run 2 passed at +6.0% (71.80 tok/s), but the
two runs disagree by 12.8% relative to their mean. The host moved from Ollama
0.40.4 to 0.40.17, the committed models had been deleted and the gate model
re-downloaded, and the machine carried sustained co-tenant load; per E10, the
rest of the grid was not run. The committed results are therefore not a
successfully reproduced result on that host.

**Fastest is not best here.** Every cell scored 1.00 on both bounded checks, so
the checks cannot rank the builds. The keyword check passes an answer that
contains any one listed keyword, case-insensitive: the water-boiling prompt
accepts "100" or "boil", and the question itself says "boil". The schema is
also sent to the server as the required response format. Choosing the MoE for
real traffic assumes its answers are good enough, which this run does not test.

Each cell shows p95 latency in seconds / aggregate output tok/s for that
model at the given concurrency; the bold row is the fastest arm at every
concurrency. This is a cross-model grid, not a run ladder, so there is no Δ
column.

| model | runner | c=1 | c=4 | c=8 |
|---|---|---|---|---|
| **qwen3.6:35b-a3b-q4_K_M (MoE) ← best** | **llamacpp** | **0.81 s / 67.7** | **3.86 s / 52.3** | **7.80 s / 50.2** |
| gpt-oss:20b (MXFP4) | llamacpp | 1.64 s / 36.8 | 4.80 s / 39.5 | 9.04 s / 40.0 |
| gemma4:31b (dense) | mlx | 2.52 s / 17.6 | 8.28 s / 18.4 | 16.06 s / 18.5 |
| qwen3:32b (dense, --full) | llamacpp | 5.06 s / 9.6 | 16.31 s / 9.6 | 31.27 s / 9.4 |

The latency chart shows that no build keeps its single-user p95 under load.

![p95 rises roughly linearly with concurrency on every arm (c=8/c=1 ratio 5.5–9.6×); whiskers span p50–p99. Lines connect measured rungs and do not add measurements between them.](../assets/projects/08-inference-serving/latency_concurrency.png){ width="100%" }

The throughput chart shows first-token waits climbing with load while
aggregate tok/s stays flat or falls.

![Mean time to first token and aggregate output throughput for the primary models at measured concurrency rungs 1, 2, 4, and 8.](../assets/projects/08-inference-serving/toks_per_s.png){ width="100%" }

Engine panel (gemma4:31b family, concurrency 1): **MLX (unrecorded
quantization) reaches 2.9x the tok/s of GGUF Q8_0 on llama.cpp** (18.8 vs 6.4)
with p95 2.47 s vs 7.12 s. Answer length does not explain it: on the
water-boiling prompt, both builds wrote about 40 tokens, but the Q8_0 build
never finished in under 5 s, while the MLX build never took longer than 3.2 s.
Quant is confounded, though (the registry has no same-quant cross-runner pair),
so this reads as engine+packaging, not a pure runner race. The two engines ran
differently compressed model files, so the number identifies the best
combination on this laptop, not which engine is intrinsically faster.

The engine panel puts that pair side by side.

![MLX (unrecorded quantization) beats GGUF Q8_0 on llama.cpp by 2.9x on tok/s (18.8 vs 6.4) with p95 2.47 s vs 7.12 s at concurrency 1.](../assets/projects/08-inference-serving/engine_panel.png){ width="100%" }

Quality-vs-quant (same llama.cpp runner, concurrency 1): **QAT-int4 holds
1.00 schema-valid and 1.00 keyword quality while running 53% faster than
Q8_0** (9.8 vs 6.4 tok/s). The speed gap is measured; the quality result is a
bounded schema/keyword tie, not evidence that quantization never hurts
quality on other tasks.

The benchmark setup, in one table:

| dimension | setup |
|---|---|
| task | fixed structured output: validated pydantic `Answer` (one sentence + confidence + citation) over 8 fixed prompts |
| harness | asyncio + httpx streaming against Ollama `/v1/chat/completions`, `json_schema` response_format, semaphore concurrency 1/2/4/8, 5 repeats/cell, cooldown between cells |
| metrics | nearest-rank p50/p95/p99, TTFT, aggregate + per-request tok/s, schema-valid rate, keyword quality rate, failures |
| engines | llama.cpp (GGUF) vs MLX (safetensors) — auto-selected by Ollama 0.40.4 from the artifact, verified via `/api/ps` `runner` (no override env on this build) |
| models | qwen3.6:35b-a3b-q4_K_M, gemma4:31b, gpt-oss:20b; `--full` adds qwen3:32b, gemma4:31b-it-q8_0 / -qat / -mlx |

## Cost

API cost is **$0** (local inference). Amortized electricity at the measured
best tok/s (declared assumptions: 100 W system draw, $0.30/kWh): qwen3.6 MoE
**$0.12 per 1M output tokens**; gpt-oss:20b $0.21; gemma4:31b $0.45;
qwen3:32b $0.83; gemma4:31b-it-q8_0 $1.30. Dated hosted output prices checked
2026-11-29 start at **$0.40/1M** for Qwen3.6-35B-A3B in the [LiteLLM provider
catalog](https://models.litellm.ai/models/qwen3.6-35b-a3b) and **$0.085/1M**
for gpt-oss-20b on [OpenRouter](https://openrouter.ai/openai/gpt-oss-20b/pricing).
The local qwen3.6 arm is therefore cheaper on electricity alone, but hosted
gpt-oss-20b is cheaper than its local $0.21 estimate. These are output-token
prices, not matched-task benchmarks; the local figures exclude hardware and
input tokens.

## Architecture

Every project in this portfolio serves LLMs through one local Ollama
endpoint (ADR-0004 — no redundant gateway, see the project's DESIGN.md), and
this benchmark is where that stack gets measured. An async load driver
exercises models, quantizations, runners, and concurrency levels on a fixed
structured-output task with validated schemas.

The bench harness pipeline moves one fixed prompt suite through an async
load driver into the Ollama endpoint, validates every answer into the
`Answer` schema, aggregates per-cell metrics, and renders report plus
figures:

```mermaid
graph LR
    S[prompt suite] --> D[async load driver]
    D -->|concurrency 1-8| E[Ollama endpoint]
    E -->|llama.cpp / MLX| A[validated Answer schema]
    A --> M[cell metrics]
    M -->|p50, p95, tok/s| R[report + figures]
```

- **Benchmark harness** (`src/inference_serving/bench.py`) — async load
  driver over Ollama's OpenAI-compatible endpoint; fixed prompt suite;
  per-(model, engine, concurrency) cells with semaphore concurrency;
  runner auto-detection via `/api/ps`; `json_schema` response_format with a
  one-shot fallback to instruction-based JSON (surfaced as a run note).
- **Aggregation** (`build_cell`, pure) — nearest-rank percentiles, aggregate
  and per-request tok/s, schema-valid/quality rates, failures; unit-tested
  from fixture records.
- **Report** (`report.py` + `figures.py`) — themed plotly figures with
  takeaways (latency-vs-concurrency, tok/s bars, quality-vs-quant, engine
  panel), headline + cost tables, `metrics.json`, `report.html` — all offline
  from `data/bench_run.json`.
- **Config** (`BenchConfig` mirrors `params.yaml`, ADR-0002) — models, arms,
  concurrency levels, cost assumptions; bounded default vs `--full` cell plan.

## Where things live

- Code + design: [projects/08-inference-serving](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving) —
  CLI `prepare | bench [--full] | report`, DVC stages in `dvc.yaml`
- Options & rationale: [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/08-inference-serving/DESIGN.md)

## Limits

- **Re-measurement stopped.** The committed re-measure gate returned `STOP`: run 1 drifted +20.5% in aggregate throughput against a ±10% tolerance after the host moved to Ollama 0.40.17 under co-tenant load, so absolute latencies are single-host snapshots rather than portable SLAs. The gate file labels the committed run 2026-11-16, but the raw record's `started_at` is 2026-10-15; the latter is the run date.
- **One host, state partly unrecorded.** All measurements come from one local Apple-Silicon host (`Ollama 0.40.4`). I report it as a quiet 128 GB machine, but host memory and load are not in `data/bench_run.json`, and `OLLAMA_NUM_PARALLEL` was not recorded, so the server-side parallel-request setting cannot be reconstructed.
- **Saturated quality check.** Quality checks (`json_schema` + keyword checklists) saturate at 100% across arms and act as a correctness guardrail rather than a broad capability benchmark. Output tok/s is not like-for-like across tokenizers.
- **Engine causality.** Packaging and quantization confound engine differences; no same-quant cross-runner pair exists, and the missing MLX build for qwen3.6 is recorded as a data point, not forced.
- **Cost completeness.** Electricity only, at declared assumptions; hardware, input tokens and metered wall power are excluded.
- **Outside placement.** [Shrivastava et al. (arXiv:2511.05502)](https://arxiv.org/abs/2511.05502) report the highest sustained throughput for MLX among five Apple-Silicon runtimes under their settings, with Ollama behind. [vllm-metal v0.28](https://vllm.ai/blog/2026-09-22-vllm-metal-v0-28-0) adds scheduled concurrent serving on Apple Silicon, while [SiliconBench](https://neurips.cc/virtual/2026/poster/139658) evaluates nine engines through concurrency 16 with speed, memory, and fidelity checks. Their hardware, models, and tasks differ, so they are context rather than a like-for-like baseline. The flat or falling throughput here may be Ollama-specific; this run does not test a batching server.
- **Removed quality path.** The untested, unused GSM8K quality-eval and quant-pair path was removed; it produced none of these results.

## Reproduce

```bash
cd projects/08-inference-serving
ollama pull qwen3.6:35b-a3b-q4_K_M gemma4:31b gpt-oss:20b   # bench arms
ollama pull qwen3:32b gemma4:31b-it-q8_0 gemma4:31b-it-qat gemma4:31b-mlx  # --full arms
uv run python -m inference_serving.cli prepare
uv run python -m inference_serving.cli bench      # bounded (<45 min)
uv run python -m inference_serving.cli bench --full
uv run python -m inference_serving.cli report     # offline → reports/
```

Tests are fully offline (fixture math + fake-server ASGI integration):
`uv run pytest projects/08-inference-serving/tests`
````

## D. `short_version` (README & index sync)

Exact new `short_version` (273 characters, ≤ 280). It leads with STOP and ends on the saturated check:

```text
Re-measurement gate: STOP. A rerun drifted 20.5% against a 10% tolerance, so these numbers are one run. In it, a 4-bit MoE was the fastest of seven LLM setups on one laptop (0.81 s p95, ~$0.12/1M output tokens in electricity), but all seven scored 1.00 on my quality check.
```

1. **Root `README.md`**, Projects table row 08 (`README.md:57`): in the Highlights cell, replace everything before `<br>Stack:` with the string above. Keep `<br>Stack: latency percentiles vs concurrency, GGUF-vs-MLX engine panel, one Q8_0-vs-QAT quantization pair |` unchanged.
2. **`docs/projects/index.md`**, row 08 (`docs/projects/index.md:20`): in the "Impact in one line" cell, replace everything before `<br>Pinned:` with the string above. Leave `<br>Pinned: measured latency/throughput frontier across engines, quants, concurrency` untouched; it is still accurate.
3. Run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

The docs page blockquote in §C already opens with this exact string (`check_short_copy.docs_opening_blockquote(...).contains(short_version)` → True on the scratch copy).

Optional code follow-ups, separate from the prose port: the A1 label in `servingBenchmark.ts` (F-08d), and the one-word README voice fix in A3.

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Rubric item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** | `background` opens on the failure the plan recommends: "Before I published this benchmark, I ran its headline measurement again, and it did not hold." No number in the first sentence. The rule (10%), the miss (20.5%) and the consequence (one unreproduced run) follow in three sentences. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: one-request timing hides overlap → client-side semaphore and one clock per cell → the MoE at c=8 spends 5.7 of 6.6 s waiting to start, and throughput is flat or −26%. Runner chosen by artifact → no switch → the harness records the `/api/ps` runner, and the missing MLX MoE is recorded, not forced. Runner confound → compression compared on one runner → QAT +53%, quality tie flagged. `eda`: thinking mode ate the 128-token cap → `none`/`low` → 1.00 everywhere. `evaluation`: four threats, each with its control; the first is an actual failure (STOP). |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: the speed-of-light prompt and its keyword list; the first raw record (53 tokens, 0.80 s); identical lengths across repeats. `eda`: the thinking-mode smoke failure; the water-boiling keywords, plus a labelled illustration. `training`: the c=8 MoE first-token wait; the code excerpt. `evaluation`: the two gate runs and the host state. `results`: the Gemma MLX vs Q8_0 water-boiling records; hosted prices checked 2026-11-29. `conclusions`: the failed gate; the run file vs gate file host records. Protocol names every source file. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass** | Checked per paragraph by script and by hand. Model-name digits (32B, 31B, "8-bit" as a build name) are not counted, per rule 3. Only the two headline paragraphs exceed 4: `background` (0.81, 95%, 0.77, 1.01, 7×) and `results` (0.63, 95%, 0.81, 0.77, 1.01, 67.7, 7×). |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | STOP: full in `evaluation` and Limits; `background` tells it as the story; `results` has the pointer "(one run, see Limits)". Saturated check: full in `eda`, consequence in `results`, pointer in `training` ("the saturated check again"), Limits. Packaging confound: full in `results`, mechanism in `training`, Limits. Tokenizer: `results`, Limits. Parallel setting: pointer in `training`, lesson in `conclusions`, Limits. Date label (F-08b): Limits only. |
| 6 | Each card adds a consequence, not a repeat | **Pass** | Cards in 3 of 8 sections. `background`: what transfers is the harness, not the numbers. `results`: try the MoE first for one user, then rerun on the serving machine and add a graded task. `conclusions`: one unreproduced run, harness ready to rerun. Numeric tokens per card: 0, 0, 1. No intervals or run codes. |
| 7 | Every number accounted for | **Pass** | E.3: 0 numeric tokens absent from either file; 3 old code-span strings absent even as text, all with a disposition. All 13 table lines, 3 image lines and the mermaid block of the docs page are byte-identical. |

### E.2 Scratch lint and gate pre-checks

I assembled §B as `story.yaml` under a scratch `proj/08-inference-serving/` outside the repo, with a copy of `portfolio.yaml`:

- `uv run python scripts/lint_story_language.py --projects-root <scratch>/proj`: **0 errors, 1 warning**: `results [numeric-density] 4.7` (advisory cap 4). Justification: the headline paragraph is the allowed exception (7 values), and the lint over-counts names, because `_NUMERIC_TOKEN_RE` reads "p95" as `5`, "8-bit" as `8` and "Qwen 32B" as `32B`. Without those name artifacts the section is about 4.0. Every other section is at or under 4.0. `bold-openers` 0, `plural-voice` 0, `card-numbers` 0, `formulaic-transition` 0, `figure-id-in-prose` 0, `long-sentence` 0.
- `portfolio_core.story.load_story` on the scratch copy: **schema valid**; `short_version` **273** characters; 6 `key_concepts` (schema 4–7); every roadmap `detail` ≤ 90 characters.
- `roadmap` diffed against `HEAD`: one changed string (A3); everything else is byte-identical.
- Figures unchanged: `eda` → `quality_quant`, `training` → `toks_per_s`, `evaluation` → `latency_concurrency`, `results` → `engine_panel`; 4 captions, one per rendered figure.
- Diagram fences: `08-serving-benchmark` (`background`), `auto-08-inference-serving-1` (`objectives`), `auto-08-inference-serving-4` (Exact numbers). Each is used once, and all are registered.
- Docs page (§C): 13/13 table lines, 3/3 image lines and the mermaid block are byte-identical (checked by script); the opening blockquote contains `short_version` (`check_short_copy` helper → True).
- Protected strings: `check_headline_numbers.py` `_m08` = `67.7`, surface `README.md` (the project README) only. That file is unchanged and still contains `67.7`; `check_headline_numbers.py --check` on the current tree reports 25 claims, 0 findings. `67.7` also appears 11× in the new `story.yaml` and 4× on the new docs page.
- No "author", "we", "our", "the owner" or `#sec-` in either new file.

Not run, because they need the files in place: `gen_story_short.py --check`, `check_short_copy.py --check` (README and index rows), `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, `npm test` / `npm run build`. Those are the port gates.

### E.3 Truth ledger (guide § 10.2)

Method: I extracted every numeric token (`\d[\d,]*(\.\d+)?`) and every backticked span from the `HEAD` `story.yaml` (124 distinct numeric tokens, 80 distinct code spans) and the `HEAD` docs page (100 numeric, 30 code spans), then searched for each in the new file.

**`story.yaml`: numeric tokens absent: 0.**

**`story.yaml`: code-span strings absent even as plain text (3).**

| Old span | Disposition |
|---|---|
| `n=40` | Formatting variant: `n = 40` (Limits, Protocol) |
| " cells across concurrency " | Extraction artifact: the regex paired the closing tick of the old `19` span with the opening tick of `1/2/4/8` in the old background. Both values are kept. |
| "; " | Extraction artifact of the same kind, from the old span `Ollama 0.40.4` broken across a line. The version is kept. |

**`story.yaml`: de-backticked (text kept, backticks removed per rule 5), 33 spans:** `$0.12`, `0.63`, `0.63 s`, `0.81`, `0.81 s`, `1/2/4/8`, `128 GB`, `2.47`, `26%`, `32B`, `3B`, `4`, `67.73`, `7.12`, `7.80`, `760`, `7×`, `8`, `LLM`, `[0.77, 1.01]`, `c=1`, `gemma4:31b-it-q8_0`, `gemma4:31b-it-qat`, `gpt-oss:20b`, `p50`, `p95`, `p99`, `qwen3.6`, `qwen3.6:35b-a3b-q4_K_M`, `report`, `tok/s`, `~$0.12`, `±10%`. Identifiers keep their backticks in Limits, Exact numbers and Protocol where they are code (`bench_run.json`, `reports/remeasure_gate.json`, `OLLAMA_NUM_PARALLEL`, `--full`, `/v1/chat/completions`, `json_schema`, `params.yaml`).

**Docs page: numeric tokens absent: 0. Code spans absent: 0.**

**Claims changed on purpose:**
- Docs Limits: "+20.5% one-sided p95 drift" → "+20.5% in aggregate throughput" (A4, a correction).
- Docs Key results: "reasoning disabled" → "`reasoning_effort` `none`, `low` for gpt-oss" (A1).
- Voice: "author-reported", "author run", "author reports" and "We measured" → first person (A3). Roadmap: one string (A3).
- The old `background` card's "answered about 6× faster at p95" (5.06 / 0.81 = 6.2) is dropped; the story uses the p95 values and the 7× throughput ratio instead. Nothing contradicts it.
- The old docs slogan "Single-user p95 is the honest interactive SLO; the serving layer's job is keeping that slope shallow" → "a sub-second single-user p95 says little about eight users sharing the same laptop".
- The old docs "In plain words: …" engine sentence is merged into the engine paragraph; its claim (best combination, not an intrinsically faster engine) is kept.
- F-08b date discrepancy: now once per file, in Limits (A2).
- Removed: 2 bold section openers, 7 "(X →)" `#sec-` transitions, the diagram and figure tours in 5 sections, and the dictionary sentences listed in A10.

**Values added from committed artifacts:** see A7.

**Diagram fences:** kept `08-serving-benchmark`, `auto-08-inference-serving-1` and `auto-08-inference-serving-4` (re-indented); removed `auto-08-inference-serving-2` ("reasoning off") and `auto-08-inference-serving-3` ("five serving setups"). Both removed specs stay registered (A9).
