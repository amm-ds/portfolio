# Open Questions & Recorded Deviations (`20261214-next-ai-projects`)

## Recorded Deviations

### Project 14 (`14-llm-finetuning`)

- **R5 (QLoRA 4-bit ablation) not run — owner approved option (b) (`03a-wp4-addendum.md` §3, 2026-12-15):**
  - `params.yaml: compute_cuts` remains frozen and empty (`[]`) as pre-registered in `b0009a75`.
  - `R5` (`quantized_base: 4bit`, `adoptable: false`) is reported-only and has no 4-bit base checkpoint id configured in `params.yaml`.
  - Recorded explicitly in `projects/14-llm-finetuning/reports/dev/sft_runs.json` as:
    `{"R5": {"run": false, "reason": "no 4-bit base id configured; reported-only; not adoptable"}}`.
  - Must be stated honestly in the WP-6 case-study copy ("QLoRA ablation not run").
