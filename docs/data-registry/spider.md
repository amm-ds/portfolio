# Spider 1.0 (Yale Semantic Parsing and Text-to-SQL)

- **Source:** Official Spider 1.0 archive (`spider_data.zip`, Google Drive ID `1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J`, linked from `https://yale-lily.github.io/spider`)
- **Access date:** 2026-12-14
- **License:** CC BY-SA 4.0 (attribution: Yu et al., EMNLP 2018, *Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task*)
- **Archive SHA-256:** `00636695dabed6b5f4b8328a16b13e069a2f16591d5efcce57660669c85b121b` (`205,747,204` bytes; `1.7 GiB` extracted)
- **Splits (0 DB overlap across all splits):**
  - `train_spider` + `train_others`: `8,659` rows across `146` databases
  - `dev`: `1,034` rows across `20` databases
  - `test` (sealed primary): `2,147` rows across `40` databases
- **Download command:**
  ```bash
  uvx gdown 1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J -O projects/14-llm-finetuning/data/archives/spider_data.zip
  ```
- **What we commit:** split item IDs (`data/splits.json`), SHA-256 seal hashes (`reports/seal.json`), per-row binary/status scores (`reports/sealed_rows.jsonl`), and up to 3 deterministically selected worked examples with attribution (`reports/examples.json`). Raw databases and full question/SQL dumps stay git-ignored.

## Auxiliary forgetting sets (HF-revision pinned in `params.yaml`)

| Dataset | Source | License | Sampled size | Role |
|---|---|---|---|---|
| MMLU-Pro | `TIGER-Lab/MMLU-Pro` (test) | MIT | 300 (stratified by category) | General-knowledge forgetting check |
| IFEval | `google/IFEval` | Apache-2.0 | 200 | Instruction-following forgetting check |
