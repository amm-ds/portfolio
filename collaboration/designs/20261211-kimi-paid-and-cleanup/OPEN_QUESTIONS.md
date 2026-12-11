# Open questions — 2026-12-11 Kimi paid round & DVC cleanup

Logged per `03-implementation-handoff.md` rules **R-b step 3** (real staleness findings from Class A re-runs) and **R-c step 5** (semantic source changes after historical paid runs). No finding below was patched or papered over.

## OQ-DVC-1: Class A stages with real output drift on `dvc repro -s` (reverted per R-b step 3)

| Stage | Observed drift on re-run | Action taken |
|---|---|---|
| `02-demand-forecasting:evaluate` | `reports/reconciliation.json` changed (`shrinkage`: `0.0 → 0.1`, `incoherence_after`: `26.927 → 24.258`, `store_mae_after`: `24.034 → 24.008`), `metrics.json` gained `.analysis`, and DVC cleaning `reports/figures/` deleted 6 `hpo_*.json` figures. | Reverted `reports/` & `dvc.lock` for `evaluate`; left known-stale. |
| `02-demand-forecasting:serving` | Committed `reports/models/serving/` was built from the UCI Online Retail II dataset (`series_id: "Denmark|10002"`, `model.joblib` 191 KB); `dvc.yaml`'s `serving` stage builds from the synthetic panel (`series_id: "store_0|product_0"`, `model.joblib` 385 KB). | Reverted `reports/models/serving/` & `dvc.lock` for `serving`; left known-stale. |
| `03-anomaly-detection:evaluate` | `metrics.json` had 0 numeric diffs, but DVC cleaning `reports/figures/` deleted `nab_page_shares.json` and `nab_tune_surface.json` (written by other stages), `eda_signals_overview.json` dropped the `injected anomaly` trace, and `telemetry_flags.json` switched to Plotly 6 `bdata` encoding. | Reverted `reports/` & `dvc.lock` for `evaluate`; left known-stale. |
| `09-agentic-workflows:evaluate` | Running `cli evaluate` (dev split only) dropped `.detail.heldout` from `reports/metrics.json` (which was populated by a separate `evaluate --heldout` pass). | Reverted `reports/` & `dvc.lock` for `evaluate`; left known-stale. |
| `12-tabular-ml-lifecycle:evaluate` (& downstream `report`) | Model training (`prepare`, `eda`, `features`, `train`, including the PyTorch MLP) was 100% bit-identical, but `cli evaluate` dropped `.previous_runs` (the preserved v1 comparison block) from `reports/metrics.json`, causing `tests/test_sensitivity.py::test_committed_sensitivity_artifact_shape` to fail. | Reverted `reports/` & `dvc.lock` for `evaluate`/`report`; verified 44/44 tests pass; left `evaluate` & `report` known-stale. |
| `15-dynamic-pricing-rl:calibrate` | `cli calibrate` overwrote `data/splits.json` (`content_sha256`: `44110f1d… → 65352106…`), removing `.episodes` and `.sealed_evaluation.{test,stress_mean_m1_5,stress_mean_m3_5}` (25,817 lines deleted). | Reverted `data/splits.json`, `data/calibration.json`, and `dvc.lock` for `calibrate` immediately; left `calibrate` known-stale. |

## OQ-DVC-2: Class C / Never-re-run stages with semantic source changes (left known-stale per R-c step 5)

| Stage | Producing commit | Semantic diff since producing commit |
|---|---|---|
| `01-rag-agent:evaluate_kimi` | `b13b877b` (2026-11-07) | Major upgrades to `src/rag_agent/{agent,verify,evaluate,chunking}.py` (verify-then-answer loop, S3 structure chunking, R6 evidence gate). Historical challenger superseded by `final_v3`/`final_v4`/`final_v5`. |
| `09-agentic-workflows:run` | `d4317641` | `efbb55f7` (`fix(09): enforce typed terminal outcomes and deadlines`) semantically modified `workflow.py` system prompts and terminal outcome handling, plus P2 `--arm` addition. |
| `09-agentic-workflows:evaluate_kimi` | `b13b877b` | Same `efbb55f7` semantic changes to `workflow.py` plus P2 `--arm` addition. |

## OQ-DVC-3: `registry/telco-churn.dvc` checksum mismatch

`git log -p -- registry/telco-churn.dvc` shows a single commit (`e27840ca`, 2026-10-15) that created the file with `frozen: true` and `md5: d41d8cd98f00b204e9800998ecf8427e` (the empty-string md5) on a remote GitHub URL dep plus unpulled `telco-churn` out. Left untouched per handoff line 228 awaiting owner decision.

## OQ-P1-1: `build_final_v5.py` stopped at `unanswerable_12` (`ADJACENT_TOPICS` exhausted by `final_v3`)

Per `03-implementation-handoff.md` P1 step 1, `scripts/build_final_v5.py` was copied from `build_final_v3.py` changing only output names, `SEED = 4242`, and adding `data/golden_final_v3.json` to the overlap validator (plus a 1-line substantive-chunk guard in `_pair_allowed` after `SEED=4242` hit an empty-chunk article at `multi_6`).

- **Completed and checkpointed in `reports/final_v5_drafts/`:** `68/68` single-hop + `24/24` multi-hop + `12/28` unanswerable (`104/120` questions accepted, localhost-only `127.0.0.1`).
- **Why it hit the explicit STOP rule (`slot unanswerable_12 failed 3 attempts`):** `ADJACENT_TOPICS` contains only 30 hardcoded topics, 28 of which were already used to generate `data/golden_final_v3.json` with deterministic `temperature = 0`. When `build_final_v5.py` prompts `qwen3.6:35b-a3b-q4_K_M` on those same topics, the overlap validator correctly rejects duplicates (`jaccard 0.880–1.000`, `cosine 0.996–1.000` vs `golden_final_v3.json`).
- **Decision needed from owner:** Approve supplying 30 fresh non-overlapping `ADJACENT_TOPICS` in `scripts/build_final_v5.py` (disjoint from `final_v3`'s 30 topics and from the 12 corpus topics) and resuming from the existing 104/120 checkpoint (remaining 16 unanswerable questions + answerability pass take ~6 min locally at $0). Also note: P1 step 3 ($6.50 paid run) already pauses for owner review of `reports/final_v5_review_sample.md` and commit **C6**.

