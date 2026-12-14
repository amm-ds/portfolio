# Model Card — 14-llm-finetuning LoRA Adapter

**Status:** Skeleton (WP-1). Metrics, adapter hashes, and forgetting results will be populated in WP-6 after the sealed read.

- **Base model:** `Qwen/Qwen3.5-4B` (revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`, Apache-2.0)
- **Method:** LoRA SFT via `mlx-lm` (plus execution-feedback DPO if adopted on Spider dev under gate H5)
- **Training data:** Spider 1.0 `train_spider` + `train_others` (CC BY-SA 4.0)
- **Evaluation data:** Spider 1.0 test (sealed) and BIRD dev (sealed OOD)
- **Intended use:** Portfolio benchmark case study for SQLite text-to-SQL generation; not a production database agent.
