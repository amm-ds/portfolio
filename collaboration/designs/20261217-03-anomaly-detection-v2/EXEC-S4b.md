# Execution note — S4b (Phase D): TSB-AD-U-Eva external non-NAB check

Date: 2026-12-17
Stage: S4b (`nab-v2-tsbad`, `read_index: 1`)
Handoff: `collaboration/designs/20261217-03-anomaly-detection-v2/03-implementation-handoff.md` §6 (S4b)
Commit #4 HEAD at execution: `cc9ace670df431f23b0689532eb1692302c5935e`

## Execution & resource evidence

- Command:
  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=2
  cd projects/03-anomaly-detection
  nice -n 10 uv run python -m anomaly_detection.cli nab-v2-tsbad --n-jobs 4
  ```
- Corpus: `327` non-NAB files (`18,045,603` total rows; `23` `_NAB_` files excluded from `TSB-AD-U-Eva.csv` at `TheDatumOrg/TSB-AD@303dffbfc11612995b17b06633f8c9d0ea0e38e5`; `TSB-AD-U.zip` = `72,900,868` bytes).
- Read count: **1** (`tsbad_read_log.json` holds exactly one `started` and one `completed` event).
- Failures: **`0 / 327`** files failed (every file scored cleanly by both frozen arms).
- Runtime: `4,146.0s` (`4,149.55s` wall-clock = `1h 09m 10s`, well below the 4 h stop cap).
- Combined process-tree RSS (2 s polling, `1,946` samples, peak `8` procs): **peak `3,202.0 MiB` (`3.13 GiB < 4 GiB` cap)**, median `2,220.1 MiB`.
- Host load (`uptime`): before `7.75 15.59 24.41`, after `92.63 87.80 95.30` (Project 14 active on Metal, 0 disruption).

## Results (vendored Apache-2.0 TSB-AD VUS-PR, no re-selection, no gate)

| Evaluation span | `n` files | Champion (`c2c_subif_q4`) mean VUS-PR | Comparator (`c0_v1port`) mean VUS-PR | Paired Δ (`95% CI`, 2,000 boot, seed 42) |
|---|---:|---:|---:|---|
| **Full series (mirrors upstream TSB-AD)** | 327 | `0.3335` | `0.3748` | **`−0.0413`** (`[−0.0661, −0.0161]`) |
| Scored span `[tr:]` sensitivity | 326 | `0.3495` | `0.3892` | **`−0.0397`** (`[−0.0657, −0.0144]`) |

### Per-dataset mean VUS-PR (22 non-NAB datasets)

| Dataset | `n` | Champion (`c2c_subif_q4`) | C0 (`c0_v1port`) | Δ |
|---|---:|---:|---:|---:|
| `UCR` | 70 | 0.0465 | 0.0853 | −0.0388 |
| `SMD` | 33 | 0.3621 | 0.5801 | −0.2180 |
| `Exathlon` | 30 | 0.8873 | 0.6347 | +0.2526 |
| `YAHOO` | 30 | 0.1560 | 0.3409 | −0.1849 |
| `OPPORTUNITY` | 27 | 0.6511 | 0.5344 | +0.1167 |
| `WSD` | 20 | 0.1157 | 0.2750 | −0.1593 |
| `SVDB` | 18 | 0.1795 | 0.2271 | −0.0476 |
| `SMAP` | 17 | 0.2926 | 0.4879 | −0.1952 |
| `IOPS` | 15 | 0.2475 | 0.3751 | −0.1276 |
| `TODS` | 13 | 0.6045 | 0.6586 | −0.0541 |
| `LTDB` | 8 | 0.4144 | 0.3570 | +0.0574 |
| `MGAB` | 8 | 0.0046 | 0.0098 | −0.0052 |
| `NEK` | 8 | 0.8292 | 0.6826 | +0.1466 |
| `Stock` | 8 | 0.7091 | 0.6418 | +0.0674 |
| `MITDB` | 7 | 0.1667 | 0.1354 | +0.0312 |
| `MSL` | 7 | 0.4742 | 0.5974 | −0.1232 |
| `SED` | 2 | 0.1133 | 0.2509 | −0.1376 |
| `TAO` | 2 | 0.9393 | 0.8997 | +0.0397 |
| `CATSv2` | 1 | 0.1411 | 0.3499 | −0.2088 |
| `Daphnet` | 1 | 0.2523 | 0.0956 | +0.1566 |
| `Power` | 1 | 0.0909 | 0.1284 | −0.0375 |
| `SWaT` | 1 | 0.1395 | 0.1322 | +0.0073 |

## R11 External leaderboard verification (fetched 2026-12-17)

- **Source URL:** `https://thedatumorg.github.io/TSB-AD/` (iframe table: `https://thedatumorg.github.io/TSB-AD/static/leaderboard/TSB-AD-U.html`, page metadata: `Last updated: October 20, 2026`, fetched `2026-12-17`).
- **Caveat (mandatory in copy):** The published leaderboard averages the full 350-file `TSB-AD-U-Eva` split (including the 23 NAB files) with benchmark-tuned methods, whereas our Phase D run evaluates the 327 non-NAB files using our frozen NAB-selected causal streaming models — indicative context only, not a direct leaderboard entry.
- **Selected published TSB-AD-U VUS-PR rows (indicative reference):**
  - `Sub-PCA` (#1): `0.42`
  - `KShapeAD` (#2): `0.40`
  - `MatrixProfile`: `0.35`
  - `IForest`: `0.30`
  - `Sub-LOF`: `0.25`
  - `Sub-OCSVM`: `0.23`
  - `Sub-IForest`: `0.22`
  - `LOF`: `0.17`

- **NAB scoreboard (`numenta/NAB@ea702d75cc2258d9d7dd35ca8e5e2539d71f3140/README.md`, verified `2026-12-17`):**
  - `ARTime`: `74.9 / 65.1 / 80.4` (Standard / Reward Low FP / Reward Low FN)
  - `Numenta HTM`: `70.5–69.7 / 62.6–61.7 / 75.2–74.2` (Note: earlier v1 copy quoted `70.1 / 63.1 / 74.3`; pinned README reports ranges `70.5–69.7 / 62.6–61.7 / 75.2–74.2`.)
  - `Random Cut Forest`: `51.7 / 38.4 / 59.7`
  - `Twitter ADVec v1.0.0`: `47.1 / 33.6 / 53.5`
  - `Windowed Gaussian`: `39.6 / 20.9 / 47.4`

## Artifacts & SHA-256

- `projects/03-anomaly-detection/manifests/tsbad_u_eva.json`: `8609e8328336d592d99dd0ed55e4632cee6705dcb48bcf8cebada7c1fd901a8c`
- `projects/03-anomaly-detection/reports/nab_v2/tsbad_external.json` (`190,870` B): `7551400f44309531b30d7d11e54a0a48f556c63d6ec5328d79b512ca6e0c1816`
- `projects/03-anomaly-detection/reports/nab_v2/tsbad_read_log.json` (`1,245` B): `b40c6be261da6587c15b52fef64ce88e7dc093a7a5fbc2a63300683bd23cf45d`
