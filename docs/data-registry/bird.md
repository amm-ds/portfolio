# BIRD Dev (2024-06-27 Clean Re-Release)

- **Source:** `https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip` (`https://bird-bench.github.io`)
- **Access date:** 2026-12-14
- **License:** CC BY-SA 4.0 (attribution: Li et al., NeurIPS 2023, *Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs*)
- **Archive SHA-256:** `cdd6d19faeb45a23970b98d3ef6c40a87987c95459c2cf12076897a60cf5a630` (`346,207,293` bytes; ETag `04B4AF221C9186361F09B16ABFD917EC`; `1.7 GiB` extracted)
- **Split:** `dev` (sealed out-of-distribution transfer set): `1,534` rows across `11` databases (0 DB overlap with Spider)
- **Download command:**
  ```bash
  curl -fSL -o projects/14-llm-finetuning/data/archives/bird_dev.zip \
    https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip
  ```
- **What we commit:** split item IDs (`data/splits.json`), SHA-256 seal hashes (`reports/seal.json`), per-row binary/status scores (`reports/sealed_rows.jsonl`), and one deterministically selected worked example with attribution (`reports/examples.json`). Raw SQLite databases stay git-ignored.
