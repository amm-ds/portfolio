# 03a. WP-4 addendum: make `train-sft` safe to run for ~20 h

Status: approved (R5 option b accepted by owner, 2026-12-15). Designer: Claude. Implementer: Kimi. Date: 2026-12-15.
Parent contract: `03-implementation-handoff-14.md` §8 (WP-4). This addendum only closes gaps found
while reading `runners.py` before the first `train-sft` run. Nothing here changes a gate, a
split, a seed, a search space or the pre-registration.

## 1. Why this exists

`dvc repro train_sft` is R1 → R4 at 4,288 steps each (`ceil(2 × 8,576 / 4)`), about 5 h per run
from the S0-3 rate (222 s / 50 steps), so ~20 h in total. It cannot run under the harness's
2-hour background limit and must be launched detached by the owner. Reading the code against §8
found the gaps below. The first three can silently corrupt the selection or the evidence.

## 2. Gaps and required changes

| # | Gap (file:line at the time of writing) | Risk | Required change |
|---|---|---|---|
| G1 | `runners.py:498` treats an existing `adapters.safetensors` as "run complete". `mlx_lm lora` writes that file at every `save_every`. | A killed run leaves a partial adapter that the next `dvc repro` evaluates as a finished run, and that can win selection. | A run is complete only when `reports/adapters/sft/<id>/DONE.json` exists. It is written after training exits 0, with `{iters, wall_s, peak_mem_gb, config_sha256}`. If the adapter dir exists without `DONE.json`, delete it and retrain **from scratch**. Do not use `resume_adapter_file`: restarting the cosine schedule mid-run would make the run differ from an uninterrupted one. |
| G2 | `runners.py:503–527` evaluates only the final adapter, and `checkpoints` has one entry. §8.1 requires full Spider dev EX (greedy) at **every 0.5 epoch**. | Selection by `lora.selection` cannot pick an earlier checkpoint, and the report claims a curve it does not have. | After training, evaluate each saved checkpoint (`<step>_adapters.safetensors`) on the full dev set. Stage each into a temp adapter dir with the run's `adapter_config.json`, and delete it after evaluation. Record all points in `checkpoints[{step, epoch, dev_ex}]`. Include the train-loss and val-loss curves parsed from the training log. |
| G3 | `runners.py:539–549`: `selected.adapter_path` is the run dir and the hash is of the final `adapters.safetensors`. | If an intermediate checkpoint wins, the recorded path and hash point to the wrong weights. | Copy the winning checkpoint to `reports/adapters/sft/selected/adapters.safetensors` (+ `adapter_config.json`). `selected` must hold `{run, checkpoint_step, adapter_path: ".../selected", adapter_sha256}` for that copy. The `lock` and `seal_read` hash checks then verify the weights actually used. |
| G4 | `runners.py:470–472` skips every run with `quantized_base` set, so **R5 never runs** even though `compute_cuts` is empty. | An unrecorded deviation from §8.1 ("R5 unless cut"). | See §3. Do not edit `compute_cuts`. |
| G5 | `runners.py:502–507` uses `capture_output=True`. | No log for ~5 h, and no loss curve to parse. | Stream stdout and stderr to `reports/adapters/sft/<id>/train.log` (line-buffered). Print one progress line to the console per report interval. |
| G6 | `run_dpo_stage` samples from a hard-coded 1,500-item train subset (`runners.py:~607`). §8.2 specifies 8 samples for **every** train question, with a seeded subset only under cut 3 (> 10 h). | An unrecorded cut: fewer pairs and a different method than registered. | Use all 8,576 train questions unless the **measured** generation time projects above `dpo.max_generation_hours` (10 h). Measure on 64 questions first (the S0-9 method). Only then apply cut 3: take a seeded subset sized to ≤ 10 h and write `{cut: 3, n_questions, projected_h}` into `dpo.json`. My estimate is ~1–2 h for the full set, so the cut should not trigger. |
| G7 | `cli.py:169` `dev-checks` only prints. | WP-4 step 3 (forgetting, rename-dev, serve-bench) does not exist. | Implement per §8.3. `forgetting.py` and `rename.py` already exist: wire them in. Outputs: `reports/forgetting.json`, `reports/dev/rename_dev.json`, `reports/serve_bench.json`. |
| G8 | The handoff verification names `tests/test_train_selection.py` and `tests/test_seal.py`. The repo has `tests/test_train_seal_eval_cli.py`. | The verification command fails or runs nothing. | Add `tests/test_train_selection.py` (G1–G3 cases below). Keep `test_seal.py` if it exists, or split it out of the combined file, so §8's command runs as written. |

## 3. R5 (QLoRA ablation): decision for the owner

`params.yaml: compute_cuts` is frozen in the pre-registration, so I recommend **not** editing it
now. `preflight.json` projected ~43.5 h with R5 included and no cuts, so R5 was in budget. The
code skips it because `params.lora.runs[R5].quantized_base: 4bit` has no checkpoint id to load.

Options:

- **(a) Run R5.** Needs a 4-bit base id and a smoke check that `mlx_lm lora` trains on it. Costs
  ~5 h and one extra download. R5 is reported-only and cannot be selected.
- **(b) Do not run R5; record it as a deviation.** Write `{"R5": {"run": false, "reason": "no 4-bit base id configured; reported-only; not adoptable"}}`
  into `sft_runs.json`, list it in `OPEN_QUESTIONS.md`, and state it in the case-study copy.
  Saves ~5 h and does not touch frozen params.

My recommendation is **(b)**. R5 is not adoptable, so it cannot change the headline, and the
honest write-up is "QLoRA ablation not run". Owner decides.

## 4. Tests required (offline, no MLX)

All in `tests/test_train_selection.py`, using fakes for the trainer and generator:

1. `DONE.json` absent + partial `adapters.safetensors` present → the dir is deleted and the run retrains.
2. `DONE.json` present → the run is skipped and its recorded numbers are reused.
3. Four checkpoints with dev EX `[.70, .74, .74, .73]` → `select` picks the 2nd (tie → earlier step), and `selected.adapter_path` points to the copied `selected/` dir whose SHA-256 equals `selected.adapter_sha256`.
4. R3 uses the better of R1/R2 learning rates, and R4 uses the best rank and lr, with ties resolved per `lora.selection.tie_break`.
5. DPO: projected time > 10 h → cut 3 is recorded in `dpo.json`; ≤ 10 h → all questions used and no cut field.
6. `cmd` for `train_sft` in `dvc.yaml` is unchanged.

## 5. Owner run sequence

1. Commit the WP-3 artifacts (`dvc.lock`, `reports/dev/`, `runners.py`, `cli.py`, `runtime.py`).
   Owner step: no git mutations by Claude.
2. Kimi implements §2 and §4. Gates: `ruff`, `mypy --strict`, `lint-imports`, `pytest -q`.
3. Decide §3 (a or b).
4. Launch detached, outside the harness, with sleep prevented:
   `cd projects/14-llm-finetuning && caffeinate -i nohup uv run dvc repro train_sft > reports/adapters/train_sft.out 2>&1 &`
   (a launchd job also works). Check `df -h` first: keep ≥ 8 GiB free.
5. After R1 finishes, check its `wall_s`. If it projects above 10 h per run, apply handoff cut 4
   (1 epoch, `max_seq_length` 1,536) **before R2** and record it in `params.yaml: compute_cuts`.
6. Pause the trading bots and recorders for `serve-bench` (§8.3) so p50/p95 latencies are not
   measured under load average ~8. Record the machine load in `serve_bench.json`.
7. `dpo` → `dev_checks` → `lock`, then the owner commits per §8.5.

## 6. STOP conditions (unchanged from §8, restated)

- Selected P1 dev EX ≤ F2 dev EX − 5.0 pp (F2 = 76.40%, so ≤ 71.40%): escalate before any seal read.
- Forgetting run fails to execute.
- Any single run projects > 10 h and cut 4 is already applied.
- Free disk < 8 GiB at any check.

## 7. Evidence at the time of writing

- Dev baselines (WP-3, uncommitted): F0 3.58%, F1 76.31%, F2 `c3` 76.40%, F3 84.43%, F4 83.08%, F5
  smoke 19/20. The +4.0 pp gate over F2 implies ~80.4% on the sealed set.
- Disk after the owner's cleanup: 114 GiB free on the data volume.
