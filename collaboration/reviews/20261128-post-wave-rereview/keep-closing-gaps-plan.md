# Keep closing the gap to 9.0 — plan (pending owner approval)

Governing: `keep-closing-gaps-message.md`. Sources in order: each project's `collaboration/reviews/20261128-post-wave-rereview/NN-*.md` "Remaining gaps (ranked)" section; `collaboration/reviews/20261127-grade-review-all/gaps-to-9.md`; `OPEN_QUESTIONS.md`.

Key state fact: those reports were written after the 2026-11-28 remaining-fixes wave but **before** the gap wave I executed (groups A–H, per the A–H result files in `../20261128-re-review-remaining-fixes/`). So many listed gaps are already closed. Each group re-checks every gap against the current tree and reports per item: **done in wave (skipped)** / **fixed now** / **blocked**. No editing before approval.

## Hard constraints (unchanged)
No commits/pushes; no `dvc repro`, `seal_read`, hosted/paid calls, benchmarks, `dvc.lock` edits, `_meta` restamps; no committed metric/sealed/RL value changes (`sealed_access.json`, `test_episodes.json` byte-identical); leave 08's `bench_run_repeat.json` alone; Part B items (new runs and DVC/provenance lock decisions) stay with the owner; if a gap needs a new run, a lock change, or a metric change → write it to `OPEN_QUESTIONS.md` and skip it. No grades-report edits.

## File ownership (same as the approved gap plan)
- **A (02 + 12)** owns root `README.md`.
- **E (06 + 11)** owns `docs/index.md`, `docs/projects/index.md`, `apps/showcase-web/src/lib/cardCopy.ts`, `apps/showcase-web/src/diagrams/engineBenchmark.ts`.
- **G (08 + 05)** owns `docs/llms.txt`.
- Only the central close-out runs `gen_story_short`, `gen_static_registry`, and the diagram generators.

## Groups and per-project gap inventory to check

### A: 02 + 12 (root README.md owner)
**02** (report `02-demand-forecasting.md`, 14 ranked gaps):
1. story.yaml:162 contradicted claim (routed arm on committed selection origins beat the champion; the +0.0204 was a capped 2,000-series test-window run). Check: group A of the gap wave reported fixing the selection/test narrative. Verify the current wording matches the report's suggested replacement (rejected on test window +0.0025, CI [0.0018, 0.0031]; selection origins 0.6922 vs 0.6938).
2. README.md:104-106 node count 42,840 → 41,957 valid nodes. Verify done.
3. Reproducibility overclaim (README:85-86, :245-247; story:125, :214) → the measured <1e-6 reproduction wording. Verify done.
4. metrics.json:50 vs :113 and demo_payload.json:226 hand-edited generated artifact — either revert the ensemble.rule edit or align all three + restamp. The wave documented the disagreement in DESIGN.md; the exact disagreement fix (align or revert) may still be open → **likely remaining work**.
5. Docs pooling caveat (docs:59-61). Verify done.
6. Docs negative results (two rejected challengers). Verify done.
7. story.yaml:160 mismatched yardstick — drop the "about 1.3 times" noise-band comparison or compute the paired node bootstrap. Verify the current wording.
8. docs:100 hedge — delete "— if absent, see PROVENANCE.md". Verify.
9. README:110 and story:174 stale history — move the 0.6161/E9 history to DESIGN.md's changelog. Verify.
10. README:228 "a extended" → "an extended". Verify.
11. README:96 unbold lgbm_pool_store's stability 0.0549 (lgbm has 0.0347). Verify.
12. SOTA: add the no-hierarchical-reconciliation (MinT/ERM) limit sentence. Verify.
13. New figure: nine-origin per-origin WRMSSE line chart from committed selection data (no new run). **Likely remaining** (not in the wave's A result).
14. dvc.yaml `evaluate_m5_full` stage with `frozen: true`. Config only. **Likely remaining**.

**12** (report `12-tabular-ml-lifecycle.md`, 7 ranked gaps):
1. SOTA placement (verified Grinsztajn/TabArena/TabPFN-TS). The wave added verified placement. Verify.
2. Orphan metrics keys — compute naive_baselines and week.n_blocks inside evaluate; drop the duplicate permutation key or copy it from data/feature_selection.json; delete/commit scripts/analyse_naive_baselines.py. The wave moved these into evaluate. Verify. (Owner restamps the lock afterwards.)
3. Gain vs the best naive baseline — paired bootstrap of lag-24h MAE minus LightGBM MAE from committed lightgbm.pkl predictions (point 40.30), reported beside the 49.2 floor gap. **Possibly remaining** (the wave reported the point gain without an interval).
4. DESIGN.md:33 "measures the damage" → the early-stopping/dropout wording. Verify done.
5. Permutation copy — temp 2.75 vs atemp −0.08: say permutation can't arbitrate a collinear pair; MI decides pruning; cite analysis.permutation_val_mae_increase. Verify done.
6. Repetition/budget: the early-stopping sentence kept once per surface; training ≤ 550 words; MD5 hashes moved to a provenance note. Verify.
7. model_comparison figure: dashed reference lines for lag 24 h (64.1) and lag 1 h (65.5) + a permutation panel beside mi_lollipop. The wave added lag references; the permutation panel may be open.

### B: 13 + 15
**13** (report `13-model-serving.md`, 8 ranked gaps):
1. Stale dvc.lock — owner runs `dvc commit` (owner decision; Kimi does not touch).
2. Image breakdown additive wording (story:223-224, :229, :385, caption :397-399, docs:87-88) → mixed-units "parts do not sum". The wave fixed this; verify all locations.
3. Generated reports stale — report.html's old footprint figure + "scheduling noise" text; report.py:229/:303 false sum. The wave regenerated report.html and fixed both strings; verify.
4. Latent unit bug — `size_unit` key + branch tests + docker_slim.json in report deps. Verify done (B's wave work).
5. No SOTA/baseline section — compiled-runtime paragraph (lleaves README numbers; Treelite; Triton FIL) + the 2 ms p50 = mostly HTTP/JSON overhead. The wave added verified context; verify.
6. Overclaims: "roughly linear" batch throughput; "native leads every cell" (c=1 repeat ranges overlap); "two largest batch cells" → three; CPU saturation stated as fact; Flesch 45 on the data section. Verify done.
7. Latency chart readability: tickvals [1,4,16,64], log y-axis or p50 inset; native-specific title; re-render. Verify done.
8. Thread-matched rerun: owner decision, not started.

**15** (report `15-dynamic-pricing-rl.md`): already at 9.0 — excluded from this round (only 09 and 15 are at 9.0; this group covers 13 only).

### C: 03 + 04
**03** (report `03-anomaly-detection.md`, 7 ranked gaps):
1. OCSVM adoption contradicted (story:228, :344) → the corrected wording (+0.056 over the margin; only IF improves test range-F1 in both feature sets); add the adoption to docs:75. Verify done (C's wave work).
2. 1,609 alerts attributed to nine series → "Across 12 NAB series (9 with scored incidents)". Verify done.
3. range-F1 0.157 scope → "mean over all 12 series" (9-series mean 0.210). Verify done.
4. Detector choice made on test spans undisclosed → add the validation-at-default-point numbers (0.288 vs 0.237 etc.) and the README:115 "only the operating point is test-blind" note. Verify done.
5. NAB stages outside DVC — add `nab_sweep`, `nab_tune`, `nab_refine`, `nab_official`, `nab_page_analysis` stages with outs; expose `nab_page_analysis` as `cli nab-page-analysis`; add `_meta` provenance. **Possibly remaining** (locking is an owner decision).
6. External placement (S): compute VUS-PR (TSB-AD package) for the committed IF and ensemble scores on the nine series; add one strong univariate baseline (Sub-PCA / OLS linear baseline, arXiv 2602.00672). This is a new local run → owner decision / OPEN_QUESTIONS.md.
7. Ensemble absent from test figures + Lyu citation unlinked: add an ensemble-vs-IF budgeted-pages panel from nab_page_analysis.json (47/66 vs 19/35); link Lyu 2026 to arxiv.org/abs/2607.11969; raise the Results Flesch above 45. **Possibly remaining**.

**04** (report `04-nlp-classification.md`, 6+ ranked gaps):
1. Cascade threshold fitted on training rows — copy-only alternative: disclose the 356/400 overlap and relabel the validation row "in-sample for the full-data model" (story:224-229, :406, :486, docs:63, README:71, the llm_cascade.py:293 subtitle) + the disjointness test. Verify done. The τ refit is an owner decision.
2. Fresh numbers only in gitignored files — un-ignore and commit reports/fresh_holdout.json, or drop the uncommitted fresh numbers. Verify what the wave did (it dropped the uncommitted fresh numbers).
3. No DistilBERT-matched SOTA comparison — add a sentence citing a public DistilBERT AG News full-test result (~94.4%) and the subset's ±1.4 pp interval. **Possibly remaining** (the wave added the XLNet comparability caveat, not the DistilBERT-matched sentence).
4. int8 row in-sample — replace the absolute 0.9635/0.9637 with "int8 − fp32 = +0.0010 on the same 2,000 training rows (in-sample)". Verify done.
5. Cost column mislabels local inference — rename or zero-with-note. Verify done.
6. Cascade figure mixes runs and hides the deltas; the headline figures show the wrong model — plot the delta + CI per run on a zoomed axis. Verify done (C's wave work regenerated the figure with a separate zoomed delta axis).

### D: 01 + 10
**01** (report `01-rag-agent.md`, 7 ranked gaps):
1. dvc.yaml overlapping outputs — track individual figure files in evaluate_retrieval instead of the whole reports/figures directory, or move kimi_generation_comparison.json out. The wave did this. **Verify `uv run dvc dag` now exits 0** (the previous blocker was 04's separate overlap; check whether that is still open and record it).
2. No method-level SOTA comparison — replace the single "none exists" line with the 2–3 sentence comparison (Anthropic Contextual Retrieval, MiniCheck, Wataoka same-family bias). Verify done.
3. Copy the rerun contradicts: story.yaml:203 budget-rail wording (four in v3, seventeen in the rerun); story.yaml:193 the trade-off rewrite; story.yaml:20 "(2 in the rerun)". Verify done.
4. Mixed recall@5 denominators — name the denominator at each place. Verify done.
5. Overstatements: docs:23 "calibrated confidence" → self-reported (not calibrated); story.yaml:170 "every trace committed" → answer texts not persisted; story.yaml:103 and :253 add the Wilson-overlap note. Verify done.
6. Structure and lead: docs:183 move the judge-audit/rerun paragraph out of "Superseded"; add short Limits/Reproduce sections; the lead rewrite. Verify done.
7. Figures: wrap/shorten subtitles (figures.py:583, :661); add the v3/rerun comparison figure. Verify done.

**10** (report `10-uplift-experimentation.md`, 7 ranked gaps):
1. Headline contradiction (docs:16) — the value advantage is established (CI [−$3,617, −$48]); only the Qini ranking is open. Verify done.
2. UpliftBench/UTBoost summaries — the no-detectable-alignment wording (+0.07, CI [−0.03, +0.16]); S-learner leads on Hillstrom in that paper; UTBoost's 42,693-row set = the Womens-vs-control contrast. Verify done.
3. No S-learner arm — new run, owner decision.
4. Null dataset provenance — `scripts/stamp_metrics_meta.py:90` fallback to `data/dataset_contract.json`. Verify done (D's wave work).
5. No Limits/Reproduce section on the docs page. Verify done.
6. Decile title overclaims + chart missing from the docs page — the new title + regenerate + embed. Verify done.
7. Flaky ranking test — pin n_jobs=1/fixed random_state or widen the uplift gap; run the suite 5 times. Verify done (D pinned to one worker; 5/5 targeted runs passed).

### E: 06 + 11
**06** (report `06-routing-optimization.md`, 6 ranked gaps):
1. SOTA placement (Pecin et al. JoC 2017 proven optima; SINTEF fleet-first not comparable; HGS/PyVRP not run). Verify done.
2. Wrong glossary definition (story.yaml:411) → "published plans ranked fewest vehicles first, then distance (SINTEF convention)". Verify done.
3. Stale landing card (cardCopy.ts:57) → "small cases were solved to optimality in local runs (not committed)". Verify done.
4. Uncommitted small-case numbers — either drop the numbers or commit a small status JSON from a local run (~5 s). The wave dropped the uncommitted numbers. Verify.
5. Truck-count inconsistency and repetition — "roughly 4 extra trucks" → 3.7; "statuses are not committed" said once per surface; hero shortened; training ≤ 550 words. Verify done.
6. README internal drift: "five deterministic solvers" → six; delete the "quieter machine" sentence; DESIGN.md:157 "all seven solvers" → eight. Verify done.

**11** (report `11-data-engineering.md`, 5+ ranked gaps):
1. speedup_overview misplaces rows — `pos = tasks.index(t)`; pandas legend; a test; rebuild with build-report; re-export the PNG. Verify done.
2. The cross-engine parity check has no committed code — the committed-parity test (39 cells). Verify done.
3. "Gate" wording for cross-engine parity — replace everywhere (story:293, :377, :404, :57-58; docs:46, :69; root README:60; llms.txt:30; DESIGN:118, :122). Verify done (including the llms.txt handoff via G).
4. Conversion-dominance self-contradiction — align all surfaces to "loading is included but not timed separately". Verify done.
5. Wrong facts in the hero diagram and README (pandas 2.x → 2.3.3; 1.17 s → 1.1648 s; "four engines tie" false; Limits/Reproduce sections; Polars PDS-H after opening). Verify done.

### F: 07
Report `07-open-data-mobility.md`, 6 ranked gaps:
1. No external anchor (S) — cite Chronos-2 (arXiv 2510.15821) and the not-comparable note. Verify done. The zero-shot arm is an owner decision.
2. 168 h gains not in the committed key — `gbm_tuned_vs_168h` / `gbm_xgb_tuned_vs_168h` in aligned_naive.py; point README:77-79, docs:69-71, story:394-396 at the new keys and drop the hand arithmetic. Verify done.
3. No interval on the corrected gains — paired + zone bootstrap under `analysis.aligned_seasonal_naive.paired_intervals`; replace the "no confidence interval" sentences with the intervals. Verify done.
4. DVC wiring — `aligned_naive` writes its own file declared under `metrics:`; `evaluate` depends on it; owner runs `dvc commit aligned_naive evaluate`. **Owner decision / OPEN_QUESTIONS.md**.
5. The story hides the gate miss and leads with the weaker baseline — short_version leads with 8.4%; story:65 restores the 20% gate sentence with "Not met: 15.0% against the aligned baseline". Verify done.
6. TemporalNet sentence imprecise — "temporal_net ties aligned 24 h (5.510 vs 5.504, different row sets); temporal_net_tuned beats aligned 24 h (5.178 vs 5.504) but not aligned 168 h (5.107)". Verify done.

### G: 08 + 05
**08** (report `08-inference-serving.md`, 6 ranked gaps):
1. Cost claim rests on a hypothetical rate card — dated public prices (qwen3.6 hosted ≈ $0.89–1.00/1M vs local $0.12; gpt-oss-20b on OpenRouter ≈ $0.085–0.14/1M, cheaper than local $0.21). Verify done.
2. "Re-aggregate offline with `report`" overstated — the 19-cell/760-record rebuild test + the reworded claim + concurrency/engine record fields. Verify done.
3. No outside placement — the arXiv 2511.05502 / vllm-metal v0.28 / SiliconBench paragraph + the Ollama-specific caveat. Verify done.
4. Untested dead module — quality.py and its 3 CLI commands deleted (owner's default). Verify done.
5. "Five setups" ambiguity — "seven model builds (five model families/configurations)" or list the five explicitly once. Verify done (seven everywhere).
6. Latency caption describes data not plotted; the gate date mismatch only in story — correct the caption and note the mismatch in docs + README. Verify done.

**05** (report `05-ml-pipeline-churn.md`, 9 ranked gaps):
1. Stale interval on public surfaces ([−485, −343] → [−508, −353]) + the cardCopy test. Verify done.
2. CI stated twice in the shared rows — delete the second parenthetical; "cost-aware HPO" → "cost-priced OOF thresholds" in the root README stack cell. Verify done.
3. Ambiguous headline interval — "cost delta −$434, 95% CI −$508 to −$353" + the contract rule as the closest baseline (median margin −$23, served loses 4 of 20 splits), within the short_version cap. Verify done (note: the cap trim dropped the guidance sentence; the disclosure is in the body).
4. No literature placement — one verified sentence (holdout ROC-AUC 0.832–0.839 vs published ~0.84–0.85 for tuned XGBoost/CatBoost/LightGBM; no CatBoost or TabPFN arm run). Cite arXiv 2611.12942 and 2607.10260 only after reading their full text. **Possibly remaining** (the wave did not add this).
5. Search overclaims — "grid-searched regularization" → "a grid-searched logistic baseline"; "cost-HPO XGB" → "XGB, fixed config"; "train (cost-aware HPO)" → "train (fixed xgboost config; Optuna only with model_family: auto)"; the GridSearchCV(C) diagram as the logistic branch; llms.txt "cost-aware HPO" → "cost-priced thresholds". Verify done.
6. "No valid trial count" → "the selection artifact records zero trials and no search score"; add that the XGBoost parameters come from an earlier search whose record was not kept. Verify done.
7. The cost figure omits the named comparator — the logistic cost curve + the 0.450 frozen star + "contact everyone" + the PR legend fix + regenerate without refit. Verify done.
8. Stale DESIGN.md — the "Superseded (synthetic wave-2)" banner or update to the served XGBoost and the 7,043-row telco split. Verify done.
9. Logistic interval described but not kept — persist cost_delta_ci_logreg (evaluate.py:743 computes it) in metrics.json or a sibling report, or reword to "one retained bootstrap against contact-everyone". **Possibly remaining**.

### H: 09
Already at 9.0 — excluded from this round.

## Execution procedure (after approval)
1. Each group re-reads its project's report and checks every ranked gap against the current tree. Items already closed in the wave are reported as **skipped (closed in wave)** with the evidence. Open items get fixed.
2. Each group writes `collaboration/reviews/20261128-re-review-remaining-fixes/<group>-keep-result.md`.
3. Central close-out: regen storyShort/staticRegistry/diagram generators as needed; full gate list with exit codes recorded in `phase-corrections-gates.md` under a "keep-closing" heading; consolidated report with per-item done/skipped/blocked, the changed-files list, and the gate exit codes.
4. The `dvc dag` exit 255 blocker is checked again and recorded in `OPEN_QUESTIONS.md` if still present.

## Stop conditions
Any gap needing a new run, a lock change, or a metric change → OPEN_QUESTIONS.md and skip. No grades-report edits. No commits/pushes.
