# DESIGN — 14-llm-finetuning (LoRA Text-to-SQL)

Design brief: `collaboration/designs/20261214-next-ai-projects/01-design-brief.md`
Implementation handoff: `collaboration/designs/20261214-next-ai-projects/03-implementation-handoff-14.md`

## Core Decisions & Handoff Deltas (D1–D11)

- **D1 (Intervals):** Paired cluster bootstrap by `db_id`, 2,000 resamples, seed 42 (`portfolio_eval.intervals.cluster_bootstrap`).
- **D2 (Seal discipline):** WP-3 and WP-4 use Spider dev only. Every sealed generation and grade happens once in WP-5 `seal_read`.
- **D3 (Two-step lock):** `reports/preregistration.json` (WP-2: splits, seal hashes, gates) and `reports/system_lock.json` (WP-4: adapter hashes, prompt selection, DPO decision) are both owner-committed before `seal_read`.
- **D4 (No placeholder card):** `portfolio.yaml` and `story.yaml` are added only in WP-6 once real sealed metrics exist.
- **D5 (Modular layout):** One concern per module under `src/llm_finetuning/`.
- **D6 (Parity semantics):** Spider uses `spider_test_suite` (multiset + column permutation + ordered iff `order by` in gold); BIRD uses official `bird_set` semantics.
- **D7 (H2 comparator):** `P*` vs `F3` and `P*` vs `F4` are evaluated separately; both must pass.
- **D8 (Compute bounds):** `F3` and `F5` use `n = 1`; `F5` runs on a pre-registered seeded subset sized to the `$5.00` cap.
- **D9 (Latency):** `serve-bench` runs on 200 seeded Spider dev items at concurrency 1, nearest-rank p50/p95.
- **D10 (Base model):** Primary `Qwen/Qwen3.5-4B` (`851bf6e8`) passed all WP-0 checks (`0` vision tensors, thinking off/on, 50-step LoRA, DPO without fusing); fallback `Qwen/Qwen3-4B` not needed.
- **D11 (Hosted pricing):** Cloud-equivalent reference card (`$1.00/$4.00` per Mtok) from `portfolio_core.llm_budget`.

## Changelog

- **2026-12-14 (WP-0):** Pre-flight smoke gate passed 12/12 on `Qwen/Qwen3.5-4B` (`reports/preflight.json`).
- **2026-12-14 (WP-1):** Package scaffolded with typed strict modules and offline deterministic test suite.
