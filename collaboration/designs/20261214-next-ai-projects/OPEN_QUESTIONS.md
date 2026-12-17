# Open Questions & Recorded Deviations (`20261214-next-ai-projects`)

## Recorded Deviations

### Project 14 (`14-llm-finetuning`)

- **R5 (QLoRA 4-bit ablation) not run — owner approved option (b) (`03a-wp4-addendum.md` §3, 2026-12-15):**
  - `params.yaml: compute_cuts` remains frozen and empty (`[]`) as pre-registered in `b0009a75`.
  - `R5` (`quantized_base: 4bit`, `adoptable: false`) is reported-only and has no 4-bit base checkpoint id configured in `params.yaml`.
  - Recorded explicitly in `projects/14-llm-finetuning/reports/dev/sft_runs.json` as:
    `{"R5": {"run": false, "reason": "no 4-bit base id configured; reported-only; not adoptable"}}`.
  - Must be stated honestly in the WP-6 case-study copy ("QLoRA ablation not run").

- **Base model switched to pre-registered fallback `Qwen/Qwen3-4B` (`1cfa9a7208912126459214e8b04321603b3df60c`) — owner approved Option 1 (2026-12-16, strictly pre-seal):**
  - **Trigger:** On full Spider train schemas (mean ~750 tokens, p90 2,129), `Qwen/Qwen3.5-4B`'s 24 GatedDeltaNet layers lack a backward Metal VJP in `mlx-lm==0.32.2` and fall back to a pure-Python per-token loop (`gated_delta_ops`), taking 64.71 s/step (`28.19 GB` peak) at `bs=1, L=2048` and projecting to **72.3 h/run** (25.4 h/run even after Cut 4), breaching the 10 h per-run STOP limit (handoff §8 / addendum §6).
  - **Verification of pre-registered fallback `Qwen/Qwen3-4B` (`1cfa9a72`):** Pure dense GQA transformer with `enable_thinking` preserved (`False` vs `True` verified). Measured `bs=4, L=512`: `4.09 s` (`10.88 GB`); `bs=4, L=1024`: `8.79 s` (`12.73 GB`); `bs=2, L=2048`: `10.37 s` (`12.57 GB`) — **12.5× faster** and **2.6× lower GPU RAM** than `Qwen3.5-4B`, projecting to ~6–7 h per full 2-epoch run (well under the 10 h limit).
  - **Protocol integrity:** Zero sealed splits have been read (`system_lock.json` does not exist; `sealed_access.json` contains only `prepare`/`rename` entries). `params.yaml` updated to `models.base.selected: fallback`, `reports/preregistration.json` regenerated pre-seal, and `F1`/`F2`/`F3` on Spider dev re-run on `Qwen/Qwen3-4B` before `train_sft`.
  - **Long-prompt SFT NaN guard:** In `_build_sft_dataset`, prompts exceeding `max_seq_length=2048` with sampled column values fall back to `include_values=False`, and rows still exceeding `2048` tokens (~0.96% of Spider train) are omitted so `mask_prompt: true` never truncates away completion tokens (`NaN` loss).

- **Cut 4 applied after R1 exceeded the 10 h per-run limit — owner approved (2026-12-17, strictly pre-seal):**
  - **Trigger:** R1 (`rank=16`, `lr=1e-4`, 2 epochs, `max_seq_length=2048`, `iters=4,247`) completed cleanly at `79.30%` Spider dev EX (`+4.64 pp` over F2 `74.66%`), taking **12.18 h** (`43,848.5 s`) under host load average ~9.6, exceeding the handoff §8 10 h per-run limit.
  - **Action:** Stopped R2 (~250 steps in), recorded `"4"` in `params.yaml: compute_cuts`, regenerated `reports/preregistration.json` pre-seal, and implemented Cut 4 (`epochs=1`, `max_seq_length=1536`) in `train_lora.py` and `runners.py` for R2–R4 while preserving completed R1 via `DONE.json` (and fixing the ANSI table parser for `mlx-lm 0.32` logs so `train_loss_curve` and `val_loss_curve` are populated for R1–R4).
  - **Protocol integrity:** Zero sealed splits have been read (`system_lock.json` does not exist). R1 remains a valid adoptable 2-epoch candidate; R2–R4 run under pre-registered Cut 4.
