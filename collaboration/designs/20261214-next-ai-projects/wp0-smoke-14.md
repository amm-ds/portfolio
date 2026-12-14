# WP-0 Smoke Gate Report: 14-llm-finetuning

Date: 2026-12-14 · Host: Apple M4 Max (128 GB RAM) · Verdict: **GO (primary base `Qwen/Qwen3.5-4B`)**

All 11 required checks (`S0-1`–`S0-11`) passed on the primary base model `Qwen/Qwen3.5-4B` (`851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`). No fallback to `Qwen/Qwen3-4B` is needed.

| Check | Result | Measured evidence |
|---|---|---|
| **S0-1 Disk** | **PASS** | `13 GiB` free (`>= 8 GiB`) after downloading/extracting Spider (`1.7 GiB`), BIRD dev (`1.7 GiB`), `Qwen/Qwen3.5-4B` (`8.68 GiB`), and the pinned MLX venv. Important finding from `S0-6`: `mlx_lm_lora` defaults `"fuse": True`, which writes an 8.7 GiB fused model; setting `fuse: false` keeps only the ~130 MB adapter and preserves the `13 GiB` margin. |
| **S0-2 Load & thinking** | **PASS** | `426` parameter tensors, **`0` vision tensors**, `7.83 GB` peak RAM. `enable_thinking=False` emits clean SQL with no `<think>` block; `enable_thinking=True` emits reasoning. |
| **S0-3 LoRA 50 steps** | **PASS** | `32.465M / 4,205.750M` (`0.772%`) trainable params, `val loss 3.176 → 0.282` (step 25) / `0.468` (step 50), `train loss 1.562 → 0.428`, `221.9 s` total wall time. |
| **S0-4 Adapter inference** | **PASS** | Base + adapter loaded cleanly; `10/10` Spider dev outputs changed vs base. |
| **S0-5 Prompt identity** | **PASS** | `20/20` token-identical between `prompt`/`completion` training JSONL and inference `apply_chat_template`. |
| **S0-6 DPO feasibility** | **PASS** | `mlx_lm_lora.train --train-mode dpo` ran 10 steps in `35.6 s` directly from `--resume-adapter-file` without a pre-fused reference model (`val loss 1.624 → 0.000`, `acc 0.000 → 1.000`, `18.09 GB` peak RAM). Must set `fuse: false` in config to avoid writing an 8.7 GiB fused copy. |
| **S0-7 Large model (F4)** | **PASS** | `mlx-community/Qwen3.6-35B-A3B-4bit` (`38740b84`) loaded in `7.97 s`, `18.37 GB` peak RAM (`< 64 GB`), `5/5` SQL generations. |
| **S0-8 Thinking budget** | **PASS** | `5/5` SQL extracted under `2,048` token cap + `\n</think>\n\n` forcing. |
| **S0-9 Throughput** | **PASS** | Batched: `4B off` `0.166 s/item` (`233.8` gen tok/s, `12.41 GB`); `4B on` `7.699 s/item` (`267.5` gen tok/s); `35B off` `0.181 s/item` (`220.2` gen tok/s, `23.98 GB`). Projected total local compute `~43.5 h <= 45 h` (0 cuts required; Cut 1 available if schema-length overhead pushes > 45 h). |
| **S0-10 Data** | **PASS** | Spider `00636695...`: `8,659` train (`146` DBs), `1,034` dev (`20` DBs), `2,147` sealed test (`40` DBs), **`0` DB overlap** across all splits. BIRD dev `cdd6d19f...`: `1,534` rows (`11` DBs). |
| **S0-11 SQLite & parity** | **PASS** | `10/10` Spider dev gold OK; `INSERT`/`DROP`/`ATTACH` rejected (`forbidden`); recursive CTE timed out at `2.00 s` exact; **`20/20`** agreement with official `test-suite-sql-eval` (`e97acc54`). |
| **S0-12 Hosted (F5)** | **PASS** | `kimi-for-coding` (`model_id_served: "kimi-for-coding"`, `1.3 s`, `61` in / `16` out tokens, `$0.000125` cloud-equivalent, returned `SELECT COUNT(*) FROM singer;`). |

Machine-readable artifact saved at `~/scratch/p14-smoke/preflight.json` (to be copied to `projects/14-llm-finetuning/reports/preflight.json` in WP-1).
