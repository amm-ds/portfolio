# Group A result — projects 02 and 12

HEAD at preflight: `2c23aa20dffaa1005a6872148194beac64df0434`.

## Items

| item | status | files changed | evidence |
|---|---|---|---|
| A1-1 | done | `m5_full.py`, `tests/test_m5_full_payload.py`, `m5_full_report.py` | Writer now uses `Path(raw_dir).parent / "PROVENANCE.md"`; focused writer-path test passed. `evaluation_metadata.json` sha256 stayed `f981e22b…76052`. The report keeps its compatibility replacement with an O1 comment. |
| A1-2 | done | `m5_full_figures.py`, `story.yaml`, five regenerated figure JSON/HTML pairs | All `x`, `y`, and `error_y` arrays in all five JSONs compared equal with the pre-regeneration backups. New whisker and best-single-on-test subtitles verified; pooling `xaxis2` and sample row-2/3 axis theme fields verified. |
| A1-3 | done | `m5_full_report.py`, regenerated `report.html` | Heading is `Figure: E9 0.6211 blend and carried-over catalog members`; grep for `wave-32 catalog curves` returned no match. `test_readme_numbers.py`: 11 passed, including `test_served_report_html_has_current_protocol_and_e9_curves`. |
| A1-4 | done (reverted) | `m5_full_payload.py` restored; generated `demo_payload.json` untouched | Regeneration changed both `curve_provenance` and `groups.ensemble.rule`, so the payload was restored earlier. Closeout restored the source too: modified sha256 `a626e39a962dbd15cc09626859ff2520258cd73a7186c95bcf46ee3b7e79c9ff`; restored sha256 `15fcf471602a9abc18fdb4e7563d482eaaba10b1ebf0bff51cc96d1a37347359`, matching the recovery copy. No pre-edit source backup existed; because preflight showed the source unmodified, the HEAD blob was used as the recovery original and saved under `artifacts/20261202-execution-plan-scratch/group-close/`. |
| A1-5 | done | `README.md`, `docs/projects/02-demand-forecasting.md`, `tests/test_readme_numbers.py` | Both surfaces now point to `paired_intervals.json` and deny an interval only for the `lgbm_pool_store` edge. Grep for both stale phrases returned no match; 11 drift-guard tests passed. |
| A1-6 | done | `portfolio.yaml` | PyTorch, Optuna, conformal bands, and MinT are tagged `(synthetic/UCI track)`. H must regenerate `staticRegistry.ts`. |
| A2-7 | done | `projects/12-tabular-ml-lifecycle/story.yaml` | Copy now reads `23.4` and `23.6` test scores, matching committed 23.441 and 23.571. |
| A2-8 | done | `stages.py`, `tests/test_stages.py`, project 12 `story.yaml`, `README.md`, docs page | Hourly/day/week intervals match `evaluate_core` in the unit test and the approved CLI reproduced every expected value. Full project 12 suite: 44 passed. CLI output below. |

### A2-8 approved CLI output

```json
{
  "day": {"block_hours": 24, "hi": 52.2949720842433, "lo": 29.695298037794323, "n_boot": 2000, "point": 40.301874797126175, "seed": 47, "significant_95": true},
  "hourly": {"hi": 44.79905349698362, "lo": 35.99427566639565, "n_boot": 2000, "point": 40.301874797126175, "seed": 46, "significant_95": true},
  "metric": "lag_24h_mae_minus_lightgbm_mae",
  "source": "data/models/lightgbm.pkl + data/features_test.parquet",
  "week": {"block_hours": 168, "hi": 47.086625104838, "lo": 33.0400477455613, "n_blocks": 8, "n_boot": 2000, "point": 40.301874797126175, "seed": 48, "significant_95": true}
}
```

## Gates

| command (repo root unless noted) | exit | result |
|---|---:|---|
| `uv run ruff check projects/02-demand-forecasting projects/12-tabular-ml-lifecycle` | 0 | All checks passed. |
| `uv run ruff format --check projects/02-demand-forecasting projects/12-tabular-ml-lifecycle` | 1, then 0 | First run found one payload line; after the scoped formatting edit, 91 files already formatted. |
| `uv run mypy projects/02-demand-forecasting/src projects/12-tabular-ml-lifecycle/src` | 0 | Success: no issues in 46 source files. |
| combined closeout command `uv run pytest projects/02-demand-forecasting projects/12-tabular-ml-lifecycle -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 262 passed, 4 warnings in 352.10 s; importlib resolved the former collection collision. |
| `uv run pytest projects/12-tabular-ml-lifecycle -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 44 passed in 10.85 s. |
| `uv run pytest projects/02-demand-forecasting -q -o addopts="" --import-mode=importlib -p no:cacheprovider` | 0 | 218 passed, 4 warnings in 346.25 s. |
| `uv run python scripts/lint_story_language.py` | 0 | 14 stories, 0 errors, 0 warnings. |
| `uv run python scripts/check_headline_numbers.py --check` | 0 | 24 claims, 0 findings; no unknown drift. |
| `uv run python scripts/check_docs.py` | 0 | `check-docs: OK`. |

## Protected paths

The full protected-path output contains only the two documented pre-existing diffs:

```text
 projects/02-demand-forecasting/dvc.yaml | 17 ++++++++++++-
 projects/03-anomaly-detection/dvc.yaml  | 42 +++++++++++++++++++++++++++++++++
 2 files changed, 58 insertions(+), 1 deletion(-)
```

Diff hashes at preflight and Group A close were identical:

- 02 `dvc.yaml`: `28cecb53389ca433d2d8611684f5278fc2b50ddad80828539d6d449400d44e59`
- 03 `dvc.yaml`: `229bb43db40c5a77f081f1b65ddf57ec84609eb1832230347c3a1e292c137faa`
- `CONSOLIDATED.md`: `a0b0a899d6603cff6ed0ead3f7d2414e1a76dd942cf7ad2c30ac257efd8ce18a`

Excluding the two expected `dvc.yaml` exceptions, the protected-path check output was empty.

## Requests for H

- Regenerate `apps/showcase-web/src/lib/staticRegistry.ts` for A1-6.
- No `short_version`, root README, `DOCS_FIGURES`, or new PNG request from Group A.

## Closeout resolutions

- A1-4 source drift was reverted under the owner's closeout decision; the committed payload stayed unchanged.
- Scoped pytest commands now use `--import-mode=importlib`, matching the repository's intentional shared test basenames. No test packaging change is needed.
