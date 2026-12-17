# Execution note — S4: NAB v2 single guarded sealed read (46 SEALED series)

Date: 2026-12-17
Stage: S4 (`nab-v2-sealed`, `read_index: 1`)
Handoff: `collaboration/designs/20261217-03-anomaly-detection-v2/03-implementation-handoff.md` §6 (S4)
Commit #2 HEAD at execution: `84116d01e2d496170c349af38df689338c243535` (clean tree verified pre-flight)

## Execution & resource evidence

- Command:
  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=2
  cd projects/03-anomaly-detection
  nice -n 10 uv run python -m anomaly_detection.cli nab-v2-sealed --n-jobs 4
  ```
- Read count: **1** (`--disclosed-reread` not passed; `sealed_read_log.json` holds exactly one `started` and one `completed` event).
- Runtime: `393.9s` (`397.21s` wall-clock).
- Combined process-tree RSS (2 s polling, `190` samples, peak `8` procs): **peak `2,463.0 MiB` (`2.41 GiB < 4 GiB` cap)**, median `2,085.7 MiB`.
- Host load (`uptime`): before `12.36 16.98 27.42`, after `11.15 24.99 29.82` (Project 14 active on Metal, 0 disruption).
- DVC freeze: set `frozen: true` on `nab_v2_dev` and ran `uv run dvc commit -f nab_v2_sealed nab_v2_dev`.

## Pre-sealed forecast (from `04-review-dev.md` §R.5) vs actual SEALED verdict

All numbers below are copied verbatim from `reports/nab_v2/sealed_verdict.json` (`read_index: 1`, `champion = c2c_subif_q4|b0.01|p2of3|s0.995|c12`, `comparator = c0_v1port`, `n_sealed = 46`, `n_with_windows = 40`, `windows_kept = 85`, 2,000 paired bootstrap draws, seed 42):

| Gate | Metric (`n`) | Pre-sealed forecast (`04-review-dev.md` §R.5) | Champion | C0 | Δ (`95% CI`) | Rule | Pass |
|---|---|---|---:|---:|---|---|---|
| **G1** | integrity | — | — | — | `split < dev < champ < read`, `started=1` | commit order + 1 read | **True** |
| **G2** | `range_f1` (`40`) | Δ ≈ +0.297, lower ≈ +0.19 (likely pass) | `0.4654` | `0.2069` | **`+0.2585`** (`[+0.1667, +0.3510]`) | `delta > 0 and ci95[0] > 0` | **True** |
| **G3** | `false_pages_per_week` (`46`) | Δ ≈ −2.82, upper ≈ −2.4 (likely pass) | `1.0165` | `3.8013` | **`−2.7848`** (`[−3.1768, −2.3558]`) | `delta <= 0 and ci95[1] <= 0` | **True** |
| **G4** | `range_recall` (`40`) | Δ ≈ +0.001, lower ≈ −0.15 (likely fail) | `0.6450` | `0.8075` | **`−0.1625`** (`[−0.2938, −0.0313]`) | `ci95[0] >= -0.05` | **False** |
| **G5** | `vus_pr` (`40`) | Δ ≈ +0.015, lower ≈ −0.021 (borderline) | `0.3396` | `0.3241` | **`+0.0155`** (`[−0.0288, +0.0637]`) | `ci95[0] >= -0.02` | **False** |
| **G6** | `range_precision` (`40`) | 0.438 vs 0.157 (likely pass) | `0.4343` | — | vs RANDOM p97.5 `0.1787` (mean `0.0464`) | `champion > p97_5` | **True** |

- **`all_pass`:** `False` (`G1, G2, G3, G6 = PASS`; `G4, G5 = FAIL`)
- **`headline_claim` (machine field):** `"negative_result"` (per `04-review-dev.md` §R.5 note, S5/S6 will report each gate separately rather than collapsing mixed operational pass + recall/VUS fail into a single word).

## SEALED aggregates across all arms (46 series / 40 with windows / 85 windows)

| Arm | Mean `F` | Precision | Recall | `FP/wk` | Pages (`fp`, outside%) | Detected | Mean `VUS-PR` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Champion** (`c2c_subif_q4\|b0.01\|p2of3\|s0.995\|c12`) | **0.4654** | **0.4343** | 0.6450 | 1.017 | 196 (134, 68.4%) | 52/85 | **0.3396** |
| Diagnostic `c0_with_champion_paging` | 0.4201 | 0.3811 | 0.5962 | **0.760** | 184 (124, 67.4%) | 51/85 | 0.3241 |
| Comparator `c0_v1port` | 0.2069 | 0.1237 | 0.8075 | 3.801 | 678 (592, 87.3%) | 68/85 | 0.3241 |
| Comparator `b_if` | 0.3113 | 0.2198 | 0.8083 | 2.938 | 499 (418, 83.8%) | 68/85 | 0.3353 |
| Comparator `b_sn` | 0.2266 | 0.1410 | 0.8187 | 3.466 | 748 (645, 86.2%) | 71/85 | 0.2188 |

### Sensitivity analyses (`reported_not_gated`)

- **Wilcoxon signed-rank p-values (champion vs C0):** `range_f1 = 0.00004`, `false_pages_per_week = 0.00000`, `range_recall = 0.02220`, `vus_pr = 0.95231`.
- **Family-stratified bootstrap:** `range_f1` Δ = `+0.2585` (`[+0.1673, +0.3450]`); `false_pages_per_week` Δ = `−2.7848` (`[−3.0985, −2.4605]`).
- **Window-level recall bootstrap (`n = 85` windows):** Δ = `−0.1882` (`[−0.3059, −0.0706]`).

### Per-family SEALED breakdown (Champion vs C0 vs C0+P)

| Family (`n`, `n_w`) | Champion `F` / `FP/wk` / `VUS` | C0 `F` / `FP/wk` / `VUS` | C0+P `F` / `FP/wk` |
|---|---|---|---|
| `artificialNoAnomaly` (`5`, `0`) | `—` / `3.18` / `—` | `—` / `5.29` / `—` | `—` / `1.88` |
| `artificialWithAnomaly` (`6`, `6`) | `0.472` / `1.47` / `0.418` | `0.165` / `5.10` / `0.285` | `0.361` / `0.59` |
| `realAWSCloudwatch` (`13`, `12`) | `0.567` / `0.78` / `0.347` | `0.239` / `4.30` / `0.386` | `0.549` / `0.62` |
| `realAdExchange` (`6`, `6`) | `0.435` / `0.44` / `0.269` | `0.235` / `1.62` / `0.347` | `0.395` / `0.26` |
| `realKnownCause` (`3`, `3`) | `0.044` / `1.12` / `0.303` | `0.137` / `3.71` / `0.173` | `0.095` / `0.49` |
| `realTraffic` (`3`, `3`) | `0.467` / `0.61` / `0.437` | `0.195` / `2.31` / `0.325` | `0.300` / `0.83` |
| `realTweets` (`10`, `10`) | `0.484` / `0.40` / `0.308` | `0.201` / `3.40` / `0.304` | `0.449` / `0.84` |

## Official NAB v2 scores (`nab_official_v2.json`, sanity: null = 0.0, perfect = 100.0 on both a and b)

| Variant | Arm | Standard | Reward Low-FP | Reward Low-FN |
|---|---|---:|---:|---:|
| **(a) SEALED 46, frozen pages (threshold=1.0)** | **Champion** | **48.46** | **40.13** | **52.70** |
| **(a)** | `c0_v1port` | 38.98 | 1.90 | 52.65 |
| **(a)** | `b_if` | 47.45 | 21.20 | 58.30 |
| **(a)** | `b_sn` | 36.70 | −3.49 | 52.31 |
| **(b) 58 series, causal 14d ECDF, test-tuned** | Champion | 0.00 | 0.00 | 19.40 |
| **(b)** | `c0_v1port` | 35.04 | 17.55 | 45.77 |
| **(b)** | `b_if` | 42.98 | 28.31 | 49.53 |
| **(b)** | `b_sn` | 43.21 | 29.02 | 49.97 |

## Artifacts & SHA-256

- `projects/03-anomaly-detection/reports/nab_v2/sealed_verdict.json` (`23,528` B): `e906140a47760fecf90127e7294abca815e89c64ff64a3849c8678cf9acea8c7`
- `projects/03-anomaly-detection/reports/nab_v2/sealed_scores.json` (`173,541` B): `d35e5e4b0b5ce9660d290d0cbed15728684ac42053cfdf33199e1ee68550a9f6`
- `projects/03-anomaly-detection/reports/nab_v2/nab_official_v2.json` (`9,264` B): `24d5de92fe70692877f5a06c25d42d844428cf9bb344062f427924750cb3c441`
- `projects/03-anomaly-detection/reports/nab_v2/sealed_read_log.json` (`1,586` B): `e55cf563dc6b7a448bf6abd2787d3ac5a211db454cd857d09e369a2df6ba291f`
