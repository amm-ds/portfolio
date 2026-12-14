# LLM Fine-Tuning for Text-to-SQL

**Status:** Scaffolded (WP-1). Sealed evaluation and results pending WP-2–WP-5.

## What it is

A reproducible, sealed-evaluation LoRA fine-tuning case study asking whether a
LoRA-tuned 4B open model (`Qwen/Qwen3.5-4B`, trained locally with `mlx-lm`)
matches or beats the best prompting of the same base model, the same model in
thinking mode, a 9× larger local model (`Qwen3.6-35B-A3B-4bit`), and a capped
hosted reference (`kimi-for-coding`) on SQLite execution accuracy over unseen
databases (Spider 1.0 test and BIRD dev).

## Why

Text-to-SQL is graded deterministically by executing generated SQL against real
SQLite databases — no LLM-as-a-judge circularity and no manual labelling. Every
adoption gate (`H1`–`H5`) is frozen in `reports/preregistration.json` before
any model sees a sealed test item.

## Quickstart

```bash
uv sync --all-packages --dev
uv run pytest projects/14-llm-finetuning -q
```

To run Apple Silicon MLX training/inference locally:

```bash
uv sync --all-packages --dev --extra mlx
```

## Results

TBD — sealed read happens once in WP-5 after `reports/preregistration.json` and
`reports/system_lock.json` are committed.

## Limits

- Single-database execution accuracy (EX), not test-suite database fuzzing.
- Spider 1.0 has been public since 2018; contamination is probed via verbatim
  match rate and a schema-renamed sealed copy.
- Hosted reference spend is a cloud-equivalent estimate capped at `$5.00`.

## Reproduce

See `dvc.yaml` and `params.yaml`. Offline unit tests require no network and no
model weights.

## Common errors

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: mlx_lm` | `[mlx]` extra not installed (darwin arm64 only) | `uv sync --all-packages --dev --extra mlx` |
