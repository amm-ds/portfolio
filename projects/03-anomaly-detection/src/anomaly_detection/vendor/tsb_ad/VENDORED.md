# Vendored TSB-AD Evaluation Utilities

- **Upstream repository:** `https://github.com/TheDatumOrg/TSB-AD`
- **Pinned commit:** `303dffbfc11612995b17b06633f8c9d0ea0e38e5` (2026-10-20)
- **License:** Apache-2.0 (`LICENSE` verbatim alongside this file)
- **Fetched:** 2026-12-17

## Vendored files and minimal edits

1. `basic_metrics.py` — verbatim from `TSB_AD/evaluation/basic_metrics.py` (imports only `sklearn`, `numpy`, `math`, `copy`; zero `torch` dependency).
2. `metrics.py` — from `TSB_AD/evaluation/metrics.py`, trimmed to keep `get_metrics` threshold-independent metrics only (`AUC-ROC`, `AUC-PR`, `VUS-ROC`, `VUS-PR`, avoiding the unvendored `affiliation` subpackage and threshold-dependent oracle F1 sweeps).
3. `slidingWindows.py` — from `TSB_AD/utils/slidingWindows.py`, dropped unused `from statsmodels.graphics.tsaplots import plot_acf` import (avoids `matplotlib` dependency).
4. `LICENSE` — verbatim Apache-2.0 license from repository root.

## Lint / type-check exclusion

Excluded `projects/03-anomaly-detection/src/anomaly_detection/vendor/tsb_ad` from root `ruff` (`extend-exclude`) and `mypy` (`exclude`) in `/pyproject.toml` so upstream code stays verbatim without style churn (same pattern as `projects/14-llm-finetuning/src/llm_finetuning/vendor`).
