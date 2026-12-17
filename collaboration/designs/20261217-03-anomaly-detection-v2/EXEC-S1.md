# Execution note — S1: NAB v2 split seal

Date: 2026-12-17
Stage: S1 (`nab-v2-seal`)
Handoff: `collaboration/designs/20261217-03-anomaly-detection-v2/03-implementation-handoff.md` §6 (S1)

## Commands run

1. Narrow offline tests & static checks:
   ```bash
   cd /Users/alejandro/work/portfolio
   uv run ruff check projects/03-anomaly-detection
   uv run ruff format --check projects/03-anomaly-detection
   uv run mypy projects/03-anomaly-detection/src
   cd projects/03-anomaly-detection
   uv run pytest -q tests/test_nab_corpus.py tests/test_config.py --no-cov
   ```
   - `ruff check`: `All checks passed!`
   - `ruff format --check`: `48 files already formatted`
   - `mypy`: `Success: no issues found in 23 source files`
   - `pytest`: `21 passed in 1.88s` (0 skipped)

2. Seal & checksum verification:
   ```bash
   cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
   /usr/bin/time -l uv run python -m anomaly_detection.cli nab-v2-seal
   (cd manifests && shasum -a 256 -c nab_v2_split.sha256)
   ```
   - Runtime: `20.55s` wall-clock (`1.88s` user, `0.67s` sys), peak RSS `326.3 MB` (`342,196,224` bytes).
   - `shasum -a 256 -c nab_v2_split.sha256`: `nab_v2_split.json: OK`.

## Sealed manifest summary

- Manifest path: `projects/03-anomaly-detection/manifests/nab_v2_split.json`
- Manifest sha256: `04f0736297a0a83a00311fe3eacb844b842ecb91b2c41b9f8ba42da8f0258586`
- Sidecar path: `projects/03-anomaly-detection/manifests/nab_v2_split.sha256`
- Pinned upstream commit: `ea702d75cc2258d9d7dd35ca8e5e2539d71f3140`
- Remote and vendored `combined_windows.json` sha256 verified: `1e1fbc4601321aad8d0f8b3784c8134299379f68f6c1f7777565f8ffd57ab6b1`
- All 12 DEV CSV checksums matched `anomaly_detection.nab.NAB_SERIES` pins.

| Role | Series | Series with windows | Windows total | Windows kept | Windows clipped | Windows dropped |
|---|---:|---:|---:|---:|---:|---:|
| DEV | 12 | 12 | 31 | 31 | 0 | 0 |
| SEALED | 46 | 40 | 85 | 85 | 0 | 0 |

## Sealed-blindness verification

No SEALED series values or SEALED window timestamps were printed, plotted, or inspected during S1. Only the structural counts and manifest hash were echoed.
