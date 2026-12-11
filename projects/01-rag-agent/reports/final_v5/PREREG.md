# Preregistration — `final_v5` fresh sealed evaluation (Project 01, R9)

Date: 2026-12-11
Contract: `collaboration/designs/20261211-kimi-paid-and-cleanup/03-implementation-handoff.md` (P1)
Seal rule: This preregistration, `data/golden_final_v5.json`, its SHA-256 manifest, overlap report, and review sample are committed to git (commit **C6**) **before** the paid evaluation command below is ever executed.

## Sealed set manifest

- **Dataset file:** `projects/01-rag-agent/data/golden_final_v5.json`
- **SHA-256:** `c1005cdc40e7f1c01322ff068bcf4429e9c6619c990ba8cb00e715baee9a96f7`
- **Counts:** `120` questions (`68` single-hop, `24` multi-hop, `28` unanswerable)
- **Builder:** `scripts/build_final_v5.py` (`SEED = 4242`, local Ollama `qwen3.6:35b-a3b-q4_K_M`, `request_hosts: ["localhost"]`; 11 unanswerable slots redrafted pre-eval with corpus-wide `absent_terms` check matching `validate_heldout_set`: `0` problems, `$0.00` hosted spend)
- **Overlap & hygiene (`data/golden_final_v5.overlap.json`):** `658` existing questions checked (`jaccard < 0.4`, `cosine < 0.85`), sealed title overlap `0/116` (`0.0%`, threshold `<= 5%`), local gold answerability `82/92`.

## Exact evaluation command & hard cap

```bash
cd projects/01-rag-agent
set -a && . ../../.env && set +a
export LLM_COST_LIMIT_USD=6.50
uv run python -m rag_agent.cli evaluate --heldout \
  --heldout-file data/golden_final_v5.json --reports-dir reports/final_v5
```

- **Hard ledger cap:** `$6.50` cloud-equivalent (`LLM_COST_LIMIT_USD=6.50`). If hit, `BudgetExceededError` stops execution; partial results are reported as partial and never topped up.
- **Score-once rule:** Read once; never re-run because of its result.

## Cross-family judge (Step 4, free, local)

- **Model:** local Ollama `qwen3.6:35b-a3b-q4_K_M` (`qwen35moe`, digest `07d35212591fc27746f0a317c975a6d68754fb38e9053d82e25f06057af28522`), `$0.00`.
- **Phase 1 calibration (`reports/cross_family_judge_qwen36_20261211/summary.json`):** `30/30` owner agreement (`κ = 1.0`, Wilson 95% CI `[0.8865, 1.0000]`, 0 parse failures) — **PASSED** (`>= 25/30` gate).
- **Phase 2 command:** `uv run python scripts/grade_final_v4_rerun.py --model qwen3.6:35b-a3b-q4_K_M --reports-dir reports/final_v5` (writes `reports/final_v5/judge_cross_family.json` and `reports/final_v5/agreement.json`).

## Pre-stated metrics (95% CIs: Wilson for proportions; 2,000-resample question bootstrap, seed 42, for F1)

1. Answerable-positive F1, precision, and recall (same-family `kimi-for-coding` judge)
2. Correct refusals out of `28`
3. Budget-terminated rows
4. Unsupported answers
5. Retrieval `recall@5`
6. Cross-family verdict agreement and Cohen's κ against the Kimi judge, overall (`n = 120`) and on answered questions
7. Ledger spend by phase (cloud-equivalent estimates)

## Fixed gates and copy rules (locked before the read)

- **G1:** If `|F1(final_v5) - 0.9091| <= 0.03`, copy says `"replicates on a fresh sealed set"`. Otherwise copy states `final_v5` is the primary unbiased estimate and that `0.9091` was read four times. Either way, `final_v5` is cited as headline next to `0.9091` and is never hidden.
- **G2:** Cross-family agreement `>= 0.80` and `κ >= 0.60` → `"cross-family check agrees"`. Otherwise report the disagreement and keep the `"single-family"` caveat.
- **G3:** Report refusals against `24/28` (`v3`) and `11/28` (`v4`) as measured. Make no claim either way unless the Wilson intervals separate.
