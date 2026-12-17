# NAB (Numenta Anomaly Benchmark)

- **Canonical source:** https://github.com/numenta/NAB (Numenta research
  benchmark; citation: Ahmad, Lavin, Purdy & Agha (2017), "Unsupervised
  real-time anomaly detection for streaming data", *Neurocomputing*
  262:134–147)
- **Commit pin:** `ea702d75cc2258d9d7dd35ca8e5e2539d71f3140`
- **Direct files:** all 58 per-series CSVs across the seven NAB families
  (`artificialNoAnomaly`, `artificialWithAnomaly`, `realAWSCloudwatch`,
  `realAdExchange`, `realKnownCause`, `realTraffic`, `realTweets`) plus
  `labels/combined_windows.json` (sha256
  `1e1fbc4601321aad8d0f8b3784c8134299379f68f6c1f7777565f8ffd57ab6b1`), each
  verified with sha256 against
  `projects/03-anomaly-detection/manifests/nab_v2_split.json` and mirrored in
  `data-registry/imports/nab.json`
- **License/terms:** research benchmark; cite the Ahmad et al. (2017) paper in
  derived work
- **Used by:** Project 03 — **primary real-data track (`nab_v2`)**: 58 series
  split by name before any v2 detector code existed into **12 development
  series** (31 windows, the 12 series consumed by archived protocol v1) and
  **46 sealed series** (40 series with 85 windows; 6 anomaly-free series that
  carry only false pages). The seeded synthetic telemetry generator and NSL-KDD
  stay strictly as non-headline plumbing probes.
- **Size:** 58 series, 116 labelled anomaly windows total (31 DEV, 85 SEALED),
  scored after NAB-native probation of `min(floor(0.15 * n), 750)` rows per
  series (0 windows clipped, 0 dropped).

## Snapshot policy

| Field | Value |
|---|---|
| Snapshot date | 2026-12-17 |
| Upstream commit | `ea702d75cc2258d9d7dd35ca8e5e2539d71f3140` |
| Labels sha256 | `1e1fbc4601321aad8d0f8b3784c8134299379f68f6c1f7777565f8ffd57ab6b1` |
| Split manifest | `projects/03-anomaly-detection/manifests/nab_v2_split.json` (sha256 `04f0736297a0a83a00311fe3eacb844b842ecb91b2c41b9f8ba42da8f0258586`) |
| Format | CSV per series (`timestamp,value`), labels as JSON windows |
| Probation | NAB-native `min(floor(0.15 * n), 750)` rows per series |
| Checksums | pinned per file in `projects/03-anomaly-detection/manifests/nab_v2_split.json` and mirrored in `data-registry/imports/nab.json` |

## Access

Via Project 03's `nab-v2-seal`, `nab-v2-dev`, `nab-v2-sealed`, and
`nab-v2-report` CLI commands (`anomaly_detection.nab_corpus`,
`anomaly_detection.nab_v2_select`, `anomaly_detection.nab_v2_sealed`). The
single guarded read on the 46 sealed series is committed at
`projects/03-anomaly-detection/reports/nab_v2/sealed_verdict.json` (summarized
in `reports/nab_v2/headline.json`): mixed verdict — operational gates G2
(range-F1 `0.465` vs `0.207`), G3 (`1.02` vs `3.80` false pages/series-week),
and G6 (precision `0.434` vs random p97.5 `0.179`) pass, while non-inferiority
gates G4 (recall `0.645` vs `0.807`) and G5 (VUS-PR `0.340` vs `0.324`) fail.
Archived v1 outputs (12 series, 70/30 split) remain under
`projects/03-anomaly-detection/reports/archive/nab_v1/`.
