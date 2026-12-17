# Implementation handoff: 03-anomaly-detection v2 (S1 → S7)

Date: 2026-12-17
Designer: Claude Code (Opus 5.5)
Executor: Kimi Code (the owner runs execution)
Status: **approved (2026-12-17)** — executable under owner-approved master plan (`D1=B`, `D2`, `D6`) and `01-design-brief.md` (Δ1–Δ10).
Source design: `collaboration/designs/20261217-03-anomaly-detection-v2/01-design-brief.md`
Parent plan: `collaboration/designs/20261217-experiment-improvements/01-opus-audit-and-plan.md` §2 (R1–R12) and §3.1

All paths are relative to `projects/03-anomaly-detection/` unless they start with the repo root (`/Users/alejandro/work/portfolio/`) or `collaboration/`.

---

## 0. Hard rules for the executor (read before S1)

1. **No git mutations.** The owner makes local commits #1–#5 at the points marked **OWNER COMMIT**. Nothing is pushed before S7 closes (D6). Suggested commit messages carry no model co-author trailers.
2. **Sealed blindness, S1–S3.**
   - No command, notebook or log may print, plot or summarise SEALED series values or SEALED label windows, except the structural fields the seal manifest records (§3.1).
   - `nab-v2-dev` must never import or call a sealed loader.
3. **Stop, don't improvise.** Write `collaboration/designs/20261217-03-anomaly-detection-v2/OPEN_QUESTIONS.md` and stop when:
   - a hash mismatches;
   - an R10 test fails or must be skipped;
   - an R12 trigger fires (§6.4);
   - G0 fails;
   - runtime exceeds 2× its estimate;
   - the spec is ambiguous.
4. **CPU guard for Project 14 (do not relax):**
   - `n_jobs ≤ 8`, enforced by the config validator;
   - joblib `loky` with `inner_max_num_threads=1`;
   - every sklearn estimator `n_jobs=1`;
   - OneClassSVM fit rows ≤ 5,000 (seeded subsample);
   - every long command runs under `nice -n 10` with the thread environment below;
   - no `torch` or Metal import anywhere.

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=2
   ```

5. **One sealed read.** `nab-v2-sealed` is run exactly once, at S4. A failed gate is published, never re-run (R4, R7).

---

## 1. Scope

### In scope
- New modules:
  - `src/anomaly_detection/nab_corpus.py`
  - `src/anomaly_detection/nab_stream.py`
  - `src/anomaly_detection/ts_detectors.py`
  - `src/anomaly_detection/paging.py`
  - `src/anomaly_detection/nab_v2_metrics.py`
  - `src/anomaly_detection/nab_v2_select.py`
  - `src/anomaly_detection/nab_v2_sealed.py`
  - (S4b) `src/anomaly_detection/nab_v2_tsbad.py` and `src/anomaly_detection/vendor/tsb_ad/`
  - (S6) `src/anomaly_detection/nab_v2_report.py`
- Edits:
  - `src/anomaly_detection/config.py` (`NabV2Config`)
  - `src/anomaly_detection/cli.py` (commands `nab-v2-seal`, `nab-v2-dev`, `nab-v2-sealed`, `nab-v2-tsbad`, `nab-v2-report`)
  - `params.yaml` (`nab_v2:` block), `dvc.yaml` (new stages), `pyproject.toml` (`scipy`, and `statsmodels` at S4b)
  - `/Users/alejandro/work/portfolio/uv.lock`, via `uv lock` only
- New committed directories: `manifests/`, `reports/nab_v2/`.
- New tests:
  - `tests/test_nab_corpus.py`
  - `tests/test_nab_stream.py`
  - `tests/test_ts_detectors.py`
  - `tests/test_paging.py`
  - `tests/test_nab_v2_metrics.py`
  - `tests/test_nab_v2_select.py`
  - `tests/test_nab_v2_sealed_guard.py`
  - (S4b) `tests/test_nab_v2_tsbad.py`
  - additions to `tests/test_cli.py`
- S6 only: the story, docs, registry, v1 archive and gate-script edits listed in §6 (S6).

### Out of scope
- Any change to v1 NAB modules before S6, and the synthetic and NSL tracks.
- `stumpy`/`numba` (brief Δ3), deep models, GPU, paid calls, and the web app beyond regenerated registries.
- Re-selection after S4, or any comparator added after S4 (those would be disclosed post-hoc diagnostics, R5).

---

## 2. Module interfaces (exact)

Use `from __future__ import annotations` only if the module already does. Every public function is typed, and mypy must pass on the repo config.

### 2.1 `config.py`: `NabV2Config`, nested as `AnomalyConfig.nab_v2`

```python
class NabV2Config(PortfolioBaseModel):  # extra="forbid" is inherited
    nab_commit: str = "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140"
    split_manifest: str = "manifests/nab_v2_split.json"
    reports_subdir: str = "nab_v2"
    probation_percent: float = Field(0.15, gt=0, lt=1)
    probation_cap_rows: int = Field(750, gt=0)
    refit_every_frac: float = Field(0.10, gt=0, le=0.5)
    max_fit_rows: int = Field(20_000, gt=0)
    ocsvm_max_fit_rows: int = Field(5_000, gt=0, le=5_000)  # P14 guard
    n_jobs: int = Field(8, ge=1, le=8)  # P14 guard
    period_candidates_hours: list[float] = [24.0, 168.0]
    period_min_acf: float = 0.2
    subseq_len_bounds: tuple[int, int] = (8, 256)
    mp_history_rows: int = Field(10_000, gt=0)
    scale_floor_frac: float = 0.001
    if_n_estimators: int = 200
    pca_variance: float = 0.90
    pca_max_components: int = 10
    paa_segments: int = 16
    cusum_clip: float = 10.0
    paging_window_days: float = 14.0
    paging_trim_frac: float = 0.005
    threshold_update_hours: float = 1.0
    near_tie_f1: float = 0.01
    cv_folds: int = 4
    n_boot: int = 2_000
    bootstrap_seed: int = 42
    random_band_seeds: int = 16  # seeds 42..57
    vus_max_buffer: int = 100
    vus_buffer_step: int = 2
    vus_n_thresholds: int = 250
```

Add the field `nab_v2: NabV2Config = Field(default_factory=NabV2Config)` to `AnomalyConfig`. C0, B-IF and B-SN keep using the existing top-level `windows`, `n_estimators`, `contamination`, `lof_neighbors` and `seed`.

### 2.2 `params.yaml`: append this block verbatim

```yaml
nab_v2:
  nab_commit: ea702d75cc2258d9d7dd35ca8e5e2539d71f3140
  split_manifest: manifests/nab_v2_split.json
  reports_subdir: nab_v2
  probation_percent: 0.15
  probation_cap_rows: 750
  refit_every_frac: 0.10
  max_fit_rows: 20000
  ocsvm_max_fit_rows: 5000
  n_jobs: 8
  period_candidates_hours: [24.0, 168.0]
  period_min_acf: 0.2
  subseq_len_bounds: [8, 256]
  mp_history_rows: 10000
  scale_floor_frac: 0.001
  if_n_estimators: 200
  pca_variance: 0.9
  pca_max_components: 10
  paa_segments: 16
  cusum_clip: 10.0
  paging_window_days: 14.0
  paging_trim_frac: 0.005
  threshold_update_hours: 1.0
  near_tie_f1: 0.01
  cv_folds: 4
  n_boot: 2000
  bootstrap_seed: 42
  random_band_seeds: 16
  vus_max_buffer: 100
  vus_buffer_step: 2
  vus_n_thresholds: 250
```

### 2.3 `nab_corpus.py` (built in S1; loaders added in S2)

```python
NAB_COMMIT: Final = "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140"
NAB_RAW_PINNED: Final = f"https://raw.githubusercontent.com/numenta/NAB/{NAB_COMMIT}"
CORPUS_KEYS: Final[tuple[str, ...]]   # 58 literal "family/name" keys, sorted; no ".csv"
DEV_KEYS: Final[tuple[str, ...]]      # == sorted f"{fam}/{name}" over nab.NAB_SERIES (12)

def probation_rows(n: int, percent: float = 0.15, cap: int = 750) -> int:
    """min(floor(percent*n), percent*5000) as int — NAB Sweeper._getProbationaryLength."""
def evaluable_windows(windows: list[list[str]], first_scored: np.datetime64
                      ) -> tuple[list[list[str]], int, int]:
    """(kept windows with straddlers clipped to first_scored, n_dropped, n_clipped)."""
def fetch_corpus_series(config: AnomalyConfig, key: str, expected_sha256: str | None) -> Path
    # downloads f"{NAB_RAW_PINNED}/data/{key}.csv" to data/nab_v2/{family}__{name}.csv
def seal_split(config: AnomalyConfig, now_utc: datetime) -> dict[str, Any]
    # refuses (FileExistsError) if the manifest exists; writes manifest + .sha256
def load_split(config: AnomalyConfig) -> dict[str, Any]
    # verifies sha256(manifest bytes) == manifests/nab_v2_split.sha256 else SplitIntegrityError
class SealedAccessError(RuntimeError): ...
class SplitIntegrityError(RuntimeError): ...
# S2 additions (label isolation, RC13):
def load_dev_frame(config: AnomalyConfig, split: dict[str, Any], key: str) -> pl.DataFrame
def load_dev_labels(config: AnomalyConfig, split: dict[str, Any]) -> dict[str, list[list[str]]]
    # DEV keys only, windows already passed through evaluable_windows; raises
    # SealedAccessError if any manifest DEV key is not in DEV_KEYS or vice versa
@final class SealedReadToken:            # constructed only by _issue_token()
def _issue_token(guard_state: object) -> SealedReadToken   # called only by nab_v2_sealed
def load_sealed_frame(token: SealedReadToken, config, split, key) -> pl.DataFrame
def load_sealed_labels(token: SealedReadToken, config, split) -> dict[str, list[list[str]]]
```

Label source:
- The vendored `vendor/nab_combined_windows.json`, read **only** inside a private `_read_label_file()` in this module. Its sha must equal `nab.NAB_LABELS_SHA256`.
- Dev and sealed loaders call it and filter by role. No other module may reference the label file or `nab.fetch_labels` (static test, §5.6).

### 2.4 `nab_stream.py`

```python
@dataclass(frozen=True)
class SeriesContext:
    key: str
    ts: np.ndarray            # datetime64[ns], strictly increasing
    values: np.ndarray        # float64
    step_s: float             # median step, seconds
    probation: int
    refit_points: tuple[int, ...]   # r_0 = probation, r_k = p + k*ceil(0.10*n) < n
    period_rows: int
    period_hours: float
    period_detected: bool
    scale_floor: float        # 0.001*(p99-p1 of values[:probation]) + 1e-12

def refit_points(n: int, probation: int, every_frac: float) -> tuple[int, ...]
def detect_period(ts, values, probation, step_s, candidates_hours, min_acf
                  ) -> tuple[int, float, bool]
    # candidate lag L = round(h*3600/step_s); eligible iff 2*L <= probation; sample ACF
    # at lag L on values[:probation] (numpy, mean-removed, biased); pick max ACF >= min_acf;
    # else (round(24*3600/step_s), 24.0, False)
def build_context(key: str, df: pl.DataFrame, cfg: NabV2Config) -> SeriesContext

class FittedScorer(Protocol):
    reference: np.ndarray                 # in-sample scores on the fit rows (for ECDF/paging)
    def __call__(self, f: np.ndarray) -> np.ndarray: ...   # row-wise, no cross-row state

class StreamScorer(Protocol):
    id: str
    def features(self, ctx: SeriesContext) -> np.ndarray   # (n, d); row t uses values[:t+1]; NaN = warm-up
    def fit(self, f_fit: np.ndarray, ctx: SeriesContext, segment: int) -> FittedScorer

@dataclass(frozen=True)
class StreamResult:
    scorer_id: str
    scores: np.ndarray        # (n,) [0,p): in-sample from segment-0 fit; [p,n): streamed
    fit_ranges: tuple[tuple[int, int], ...]  # per segment (lo, hi) rows used to fit
    segment_of_row: np.ndarray               # (n,) int, -1 in probation
    runtime_s: float

def run_stream(scorer: StreamScorer, ctx: SeriesContext, cfg: NabV2Config) -> StreamResult
```

- **Fit rows for segment k:** `[max(0, r_k − max_fit_rows), r_k)` minus rows with any NaN feature.
- **A segment cannot fit** (fewer than 2 finite rows): its rows score NaN, and the incident is recorded in the artifact.
- **Seeds:** every fitted model uses `random_state = config.seed` (42). Subsamples use `np.random.default_rng((config.seed, segment))`.

### 2.5 `ts_detectors.py`

Pure functions:

```python
def left_matrix_profile(x: np.ndarray, m: int, excl: int, history: int, block: int = 256) -> np.ndarray
    # (n,) ; out[t] = min_{j in [max(m-1, t-history), t-excl]} d(T_t, T_j), T_i = x[i-m+1:i+1];
    # NaN where no candidate; z-normalized Euclidean; per-window mean/std computed directly from
    # sliding_window_view (NOT cumsum); constant rule: sigma<1e-7 both -> 0, exactly one -> sqrt(m);
    # block GEMM over query blocks; NO FFT/MASS (R10 bit-identity).
def subseq_len(period_rows: int, divisor: int, bounds: tuple[int, int]) -> int  # clamp(round(P/div))
def seasonal_residual(ctx: SeriesContext, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]
    # (r, scale, z) per brief §4.3 C1; lags by timestamp lookup (np.searchsorted), tol 0.5*step;
    # MAD over [t-7d, t) strictly past; scale = max(1.4826*MAD, ctx.scale_floor)
def ecdf_midrank(reference_sorted: np.ndarray, s: np.ndarray) -> np.ndarray
def paa(windows: np.ndarray, segments: int) -> np.ndarray
```

Scorer classes, each implementing `StreamScorer`, with ids exactly as below (they appear verbatim in the artifacts):

| id | class | features | fit |
|---|---|---|---|
| `c1z_k3`, `c1z_k5` | `SeasonalZ(k)` | `|z|` (1 column) | identity; `reference` = fit-row scores |
| `c1if_k3`, `c1if_k5` | `SeasonalIF(k)` | 7 columns (brief §4.3) via polars `rolling_mean_by`/`rolling_std_by` on `timestamp`, windows `"1h"`, `"6h"`, `"24h"`, `closed="right"` | `IsolationForest(n_estimators=200, random_state=42, n_jobs=1)`; score = `-decision_function` |
| `c2a_pca_q4` | `SubPCA(div=4)` | sliding windows of length m (NaN until t ≥ m−1) | scalar standardisation from fit rows; `PCA(svd_solver="full")` on ≤ 5,000 seeded windows; components per brief; score = MSE |
| `c2b_mp_q4`, `c2b_mp_q2` | `LeftMPDiscord(div)` | `left_matrix_profile(values, m, ceil(m/4), 10_000)` | identity |
| `c2c_subif_q4` | `SubIF(div=4)` | PAA(16) + window mean + std on standardised windows | IF (200 trees, seed 42) |
| `c3_cusum_k05`, `c3_cusum_k10` | `CusumLevelShift(kappa)` | CUSUM on `clip(z(k=5), ±10)` | identity |
| `c4_e1` | `RankEnsembleV2(members)` | concatenated member features | fits each member; score = mean of `ecdf_midrank(member.reference, member(f))` |
| `c4_e2` | `RankEnsembleV2(members)` | as above | as above |
| `c0_v1port` | `V1EnsemblePort` | `nab.build_series_features(df, [10, 60], "rolling")` minus `timestamp`, row-aligned, NaN warm-up | IF (300), LOF (k=20, `novelty=False`, `fit_predict`; score via `model._lof_test_scores`), OCSVM (ν=0.02, RBF, γ=`scale`, ≤ 5,000 seeded rows); fused = mean ECDF |
| `b_if` | `V1IsolationForest` | v1 rolling features | IF (300, seed 42, n_jobs 1) |
| `b_sn` | `SeasonalNaive24h` | `x_t − x(t − 24 h)` by timestamp lookup | median/MAD of fit rows; score `|r − med| / scale` |
| `if_v1roll` | alias of `b_if`, used only as a C4-E2 member | | |
| `random` | `RandomScorer(seed)` | — | U(0, 1) i.i.d. from `default_rng(seed)`, row count fixed |

C4 members:
- `c4_e1` = {`c1if_k5`, `c2b_mp_q4`, `c3_cusum_k05`}
- `c4_e2` = `c4_e1` ∪ {`c2a_pca_q4`, `if_v1roll`}

Registries:

```python
CANDIDATE_SCORERS: Final[tuple[str, ...]] = (
    "c1z_k3", "c1z_k5", "c1if_k3", "c1if_k5", "c2a_pca_q4", "c2b_mp_q4", "c2b_mp_q2",
    "c2c_subif_q4", "c3_cusum_k05", "c3_cusum_k10", "c4_e1", "c4_e2")          # 12, this order
COMPARATORS: Final[tuple[str, ...]] = ("c0_v1port", "b_if", "b_sn")
def make_scorer(scorer_id: str, config: AnomalyConfig) -> StreamScorer
```

### 2.6 `paging.py`

```python
@dataclass(frozen=True)
class PagingConfig:
    budget: float                       # b
    persistence: tuple[int, int]        # (k, n); (1, 1) = off
    severity_q: float | None            # None = off
    cooldown_hours: float
    window_days: float = 14.0
    trim_frac: float = 0.005
    update_hours: float = 1.0
    @property
    def id(self) -> str: ...            # f"b{budget:g}|p{k}of{n}|s{severity_q or 'off'}|c{cooldown_hours:g}"

PAGING_GRID: Final[tuple[PagingConfig, ...]]   # 24, nested order: budget (0.01, 0.02)
    # -> persistence ((1,1),(2,3)) -> severity (None, 0.995) -> cooldown (12, 24, 48)

@dataclass(frozen=True)
class PageResult:
    pages: np.ndarray        # int row indices (>= probation), increasing
    tau: np.ndarray          # (n,) threshold in force at each row (NaN in probation)
    sigma: np.ndarray | None
    n_above: int
    n_episodes: int
    n_suppressed_cooldown: int
    n_suppressed_severity: int

def page_stream(ts: np.ndarray, scores: np.ndarray, probation: int, cfg: PagingConfig) -> PageResult
def page_v1_port(ts: np.ndarray, scores: np.ndarray, probation: int,
                 segment_refs: Sequence[tuple[int, int, np.ndarray]],
                 budget: float = 0.02, cooldown_hours: float = 24.0) -> PageResult
```

`page_stream` semantics, exactly:
1. **Update instants** `u` are every `max(update_hours, step)` from `ts[probation]`.
   - `S` = finite scores with `ts ∈ [u − W, u)`. If `|S| < max(24, readings per day)`, `S` = all finite scores with `ts < u`.
   - `τ = np.quantile(sort(S)[: len(S) − ceil(trim·len(S))], 1 − b)`.
   - `σ = np.quantile(S, q)` (untrimmed).
   - Both hold until the next update.
2. `above_t = scores_t > τ_t`. NaN is never above.
3. **Candidates:** `cand_t = sum(above[t−n+1 .. t]) ≥ k` (window clipped at probation) **and** `above_t`.
4. **Episodes** are maximal runs of consecutive candidate rows. Within an episode, the running peak is `max(scores[start..t])`.
   - The episode *qualifies* at the first `t` where the running peak `> σ_t`. With P3 off, that is the first row.
5. **Emit** a page at the qualifying row if `ts[t] − ts[last_emitted] ≥ cooldown_hours`. Otherwise count a cooldown suppression.
   - At most one page per episode.
   - Suppressed or unqualified episodes do not reset the cooldown.

`page_v1_port` differs in three ways:
- `τ` is static per segment: `np.quantile(segment_reference, 1 − budget)`, the in-sample fit scores of that segment's model.
- There is no P2 or P3.
- A page fires at the first row of each episode, with the timestamp-based 24 h cooldown.

### 2.7 `nab_v2_metrics.py`

```python
def series_metrics(ts: np.ndarray, scores: np.ndarray, pages: np.ndarray, probation: int,
                   windows: list[list[str]], cfg: NabV2Config) -> dict[str, Any]
    # keys: n_windows, detected, pages, false_pages, range_precision, range_recall, range_f1
    #       (nab.match_events lead 0 on ts[pages]; nab.range_f1), span_days
    #       (= (ts[-1]-ts[probation])/1 day), false_pages_per_week (= false_pages/(span_days/7)),
    #       vus_pr (range_pr.vus_pr on scores[probation:], labels = nab.windows_to_mask; None if
    #       n_windows == 0; NaN scores -> min finite scored value), outside_share
def aggregate(rows: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]
    # macro means of f1/precision/recall/vus_pr over series with n_windows>0 (n_w reported);
    # false_pages_per_week mean over ALL series; totals pages/false_pages/detected/windows
def paired_delta(a: Mapping[str, float], b: Mapping[str, float], keys: Sequence[str],
                 n_boot: int, seed: int) -> dict[str, Any]
    # wraps nab_vus.paired_series_bootstrap(agg="mean"); keys sorted for determinism
def wilcoxon_delta(a, b, keys) -> dict[str, Any]          # scipy.stats.wilcoxon two-sided, zero_method="wilcox"
def family_stratified_bootstrap(a, b, keys, n_boot, seed) -> dict[str, Any]
def window_level_recall_bootstrap(det_a, det_b, n_boot, seed) -> dict[str, Any]  # unit = (series, window)
```

### 2.8 `nab_v2_select.py`

```python
GRID: Final[tuple[tuple[str, PagingConfig], ...]]   # 12 x 24 = 288, scorer-major order
def fold_of(keys: Sequence[str], n_folds: int) -> dict[str, int]
    # sort keys by hashlib.sha256(key.encode()).hexdigest(); fold = position % n_folds
def select(table: Mapping[str, Mapping[str, Any]], keys: Sequence[str], near_tie: float) -> dict[str, Any]
    # F = mean range_f1 over keys; candidates F >= Fmax - near_tie; then min mean false_pages_per_week;
    # then max mean vus_pr; then lowest grid index. Returns full trace.
def grouped_cv(table, keys, n_folds, near_tie) -> dict[str, Any]
def g0(champion_agg: Mapping[str, Any], c0_agg: Mapping[str, Any]) -> dict[str, Any]
def r12_flags(champion_agg, c0_agg, cv) -> list[str]
def scoring_core_sha256(project_root: Path, config: AnomalyConfig) -> str
    # sha256 over sorted [(relpath, sha256(bytes))] for SCORING_CORE files + canonical JSON of
    # config.nab_v2 and top-level v1 params (seed, windows, n_estimators, contamination, lof_neighbors)
SCORING_CORE: Final = ("src/anomaly_detection/nab_corpus.py", "src/anomaly_detection/nab_stream.py",
    "src/anomaly_detection/ts_detectors.py", "src/anomaly_detection/paging.py",
    "src/anomaly_detection/nab_v2_metrics.py", "src/anomaly_detection/nab_v2_select.py",
    "src/anomaly_detection/nab.py", "src/anomaly_detection/model.py",
    "src/anomaly_detection/nab_sweep.py", "src/anomaly_detection/range_pr.py",
    "src/anomaly_detection/nab_vus.py")
def run_nab_v2_dev(config: AnomalyConfig, n_jobs: int, git: GitProbe) -> dict[str, Any]
```

`run_nab_v2_dev` flow:
1. **Preconditions.**
   - `load_split` OK.
   - The `GitProbe` reports `manifests/nab_v2_split.json` and `.sha256` as tracked and clean.
   - If `reports/nab_v2/sealed_read_log.json` exists, raise `RuntimeError("DEV re-selection after the sealed read is banned (R7)")`.
2. Append a `started` event to `dev_run_log.json`.
3. Build contexts for the 12 DEV series through `load_dev_frame` and `load_dev_labels`.
4. Stream every scorer in `CANDIDATE_SCORERS ∪ COMPARATORS ∪ {if_v1roll}` once per series. Parallelise over (series, scorer) pairs with `joblib.Parallel(n_jobs=n_jobs, backend="loky")` inside `parallel_config(inner_max_num_threads=1)`.
5. Apply the paging:
   - all 24 paging configs to each candidate;
   - `page_v1_port` to each comparator;
   - RANDOM seeds 42–57 through `page_v1_port` (reference) and through every champion-candidate paging config (cheap; cache τ per (scorer, budget)).
6. Compute `series_metrics`, the selection, grouped CV, G0 and the R12 flags.
7. Write the §3 artifacts and the champion manifest, then append a `completed` event.

### 2.9 `nab_v2_sealed.py`

```python
class GuardError(RuntimeError): ...
class GitProbe:                                     # read-only subprocess calls; injectable
    def is_tracked_and_clean(self, path: Path) -> bool      # git ls-files --error-unmatch + git status --porcelain -- path
    def last_commit_utc(self, path: Path) -> datetime       # git log -1 --format=%cI -- path
    def first_commit_utc(self, path: Path) -> datetime      # git log --diff-filter=A --format=%cI -- path | tail -1
    def head_sha(self) -> str
G4_MARGIN: Final = -0.05
G5_MARGIN: Final = -0.02
G6_PERCENTILE: Final = 97.5
RANDOM_SEEDS: Final = tuple(range(42, 58))
def verify_preconditions(config, reread_reason: str | None, git: GitProbe) -> dict[str, Any]
def append_read_log(path: Path, event: dict[str, Any]) -> None   # verify prior entries unchanged
    # (compare against previous file bytes' parsed list prefix), write temp + os.replace
def compute_g1(config, read_log, dev_run_log, git) -> dict[str, Any]
def evaluate_gates(champion_rows, c0_rows, random_draws, keys_w, keys_all, cfg) -> dict[str, Any]
def nab_official_v2(...) -> dict[str, Any]
def run_nab_v2_sealed(config, reread_reason: str | None, n_jobs: int, git: GitProbe) -> dict[str, Any]
```

`verify_preconditions` raises `GuardError` with a precise message, **before any sealed label is read**, unless all of these hold:
1. `load_split` hash OK.
2. `reports/nab_v2/champion_manifest.json` exists, and its sha256 equals `champion_manifest.sha256`.
3. Both manifests and both `.sha256` files are tracked and clean in git.
4. `scoring_core_sha256(now)` equals the manifest's `scoring_core_sha256`.
5. The manifest's `split_manifest_sha256` equals the current split sha.
6. `reports/nab_v2/sealed_read_log.json` has no `started` events, or `reread_reason` is a non-empty string (then logged).

`run_nab_v2_sealed` order:
1. `verify_preconditions`.
2. `append_read_log(started)`.
3. `_issue_token`.
4. Load the sealed frames and labels.
5. Score the champion, the comparators, RANDOM and C0+P.
6. Compute metrics, gates, NAB official (a) and (b).
7. Write the artifacts.
8. `append_read_log(completed)`.

A crash after step 2 leaves a `started` entry without a `completed` one, and that **counts as a read**.

---

## 3. Artifact schemas (exact)

Common rules for every artifact:
- `schema_version: 1` and `protocol_id: "nab_v2"`.
- Timestamps are ISO-8601 UTC with a trailing `Z`; series timestamps are ISO seconds.
- Floats are written as JSON numbers.
- JSON is written with `indent=2, sort_keys=True` except `dev_selection.json → per_series` (`indent=None`), so the size stays ≤ 5 MB.

### 3.1 `manifests/nab_v2_split.json` (S1, OWNER COMMIT #1) + `manifests/nab_v2_split.sha256`

```json
{
  "schema_version": 1,
  "protocol_id": "nab_v2",
  "sealed_at_utc": "2026-12-18T09:00:00Z",
  "rule": "DEV = the 12 series consumed by protocol v1 (anomaly_detection.nab.NAB_SERIES); SEALED = the other 46 series under data/ of numenta/NAB at the pinned commit. Assignment is by name, fixed before any v2 detector exists.",
  "source": {
    "repo": "https://github.com/numenta/NAB",
    "commit": "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140",
    "labels_path": "labels/combined_windows.json",
    "labels_sha256": "1e1fbc4601321aad8d0f8b3784c8134299379f68f6c1f7777565f8ffd57ab6b1",
    "vendored_labels_path": "src/anomaly_detection/vendor/nab_combined_windows.json"
  },
  "probation": {"percent": 0.15, "cap_rows": 750,
                "rule": "min(floor(0.15*n), 0.15*5000) rows (NAB Sweeper._getProbationaryLength)"},
  "window_rule": "drop windows ending before ts[probation]; clip windows straddling it to ts[probation]; keep the rest; lead 0",
  "refit_rule": "r_0 = probation; r_k = probation + k*ceil(0.10*n) while < n; fit rows [max(0, r_k-20000), r_k)",
  "counts": {
    "dev":    {"series": 12, "series_with_windows": 12, "windows_total": 31, "windows_kept": 31, "windows_clipped": 0, "windows_dropped": 0},
    "sealed": {"series": 46, "series_with_windows": 0, "windows_total": 85, "windows_kept": 0, "windows_clipped": 0, "windows_dropped": 0}
  },
  "series": [
    {"key": "realAWSCloudwatch/ec2_cpu_utilization_24ae8d", "role": "dev",
     "family": "realAWSCloudwatch", "name": "ec2_cpu_utilization_24ae8d",
     "url": "https://raw.githubusercontent.com/numenta/NAB/ea702d75cc2258d9d7dd35ca8e5e2539d71f3140/data/realAWSCloudwatch/ec2_cpu_utilization_24ae8d.csv",
     "sha256": "ab446fbd8b9f37507eb2fdb06315826d8daeef02e241133ce06e0ee571ba53d9",
     "n_rows": 4032, "first_ts": "…", "last_ts": "…", "median_step_s": 300,
     "probation_rows": 604, "first_scored_ts": "…",
     "n_windows_total": 2, "n_windows_kept": 2, "n_windows_clipped": 0, "n_windows_dropped": 0}
  ]
}
```

- The `sealed` counts above are placeholders. The real values are computed by the seal step.
- `series` holds 58 entries sorted by key.
- The `.sha256` file holds one line in `shasum -a 256` format: `<hex>  nab_v2_split.json`.

### 3.2 `reports/nab_v2/dev_run_log.json` (append-only, **not** a DVC output)

```json
{"schema_version": 1, "protocol_id": "nab_v2", "events": [
  {"run_index": 1, "event": "started", "utc": "…Z", "git_head": "<sha>",
   "split_manifest_sha256": "<hex>", "scoring_core_sha256": "<hex>", "argv": ["…"],
   "n_jobs": 8, "host": {"cpu_count": 16, "thread_env": {"OMP_NUM_THREADS": "1", "…": "…"}}},
  {"run_index": 1, "event": "completed", "utc": "…Z", "configs_evaluated": 291,
   "champion_config_id": "…", "runtime_s": 0.0, "peak_rss_mb": 0.0}
]}
```

### 3.3 `reports/nab_v2/dev_baselines.json`, `dev_selection.json`, `dev_cv.json`

- **`dev_baselines.json`**
  - `protocol`: the rule strings from §3.1.
  - `contexts`: `{key: {n_rows, probation, refit_points, step_s, period_rows, period_hours, period_detected, m_q4, m_q2}}`.
  - `comparators`: `{c0_v1port | b_if | b_sn: {aggregate, per_series}}`, with v1-port paging.
  - `random_band_v1port`: `{seeds, macro_precision_draws, f1_draws, p2_5, p97_5}`.
  - `runtime_s` per (series, scorer).
- **`dev_selection.json`**
  - `grid`: `{scorers: CANDIDATE_SCORERS, paging: [PagingConfig ids], size: 288}`.
  - `configs_evaluated`: 291.
  - `run_count_disclosure`: `{dev_runs_completed: <from dev_run_log>, configs_per_run: 291}`.
  - `aggregates`: `{config_id: {F, FP_per_week, VUS, precision, recall, pages, false_pages, detected, windows}}`. Config ids are `"<scorer_id>|<paging_id>"` or `"<comparator>|v1port"`.
  - `per_series`: `{config_id: {key: series_metrics}}`.
  - `selection_trace`: `{Fmax, near_tie, candidates: [ids], after_fp: [ids], after_vus: [ids], champion}`.
  - `g0`: `{champion_F, c0_F, champion_FP, c0_FP, pass}`.
  - `r12_flags`: `[str]` (empty to proceed).
- **`dev_cv.json`**
  - `folds`: `{key: fold}`.
  - `per_fold`: `[{fold, train_keys, test_keys, selected, in_sample_F, held_out_F}]`.
  - `optimism_mean`.
  - `family_selection_counts`.

### 3.4 `reports/nab_v2/champion_manifest.json` + `champion_manifest.sha256` (OWNER COMMIT #2, after the S3 GO)

```json
{
  "schema_version": 1,
  "protocol_id": "nab_v2",
  "frozen_at_utc": "…Z",
  "git_head_at_freeze": "<sha>",
  "scoring_core_sha256": "<hex>",
  "split_manifest_sha256": "<hex>",
  "selection": {
    "objective": "mean budgeted range-F1 over 12 DEV series",
    "rule": "near-tie 0.01 -> min false pages/series-week -> max VUS-PR -> grid index",
    "grid_size": 288, "configs_evaluated": 291, "dev_series": 12, "dev_windows": 31,
    "dev_artifacts": {"dev_selection.json": "<sha256>", "dev_cv.json": "<sha256>", "dev_baselines.json": "<sha256>"},
    "dev_aggregate": {"F": 0.0, "FP_per_week": 0.0, "VUS": 0.0},
    "cv": {"optimism_mean": 0.0, "held_out_F_mean": 0.0},
    "g0": {"pass": true}
  },
  "champion": {
    "config_id": "<scorer_id>|<paging_id>",
    "scorer": {"id": "…", "class": "…", "params": {"…": "…"}, "members": ["…"]},
    "paging": {"budget": 0.0, "persistence": [1, 1], "severity_q": null, "cooldown_hours": 24.0,
               "window_days": 14.0, "trim_frac": 0.005, "update_hours": 1.0}
  },
  "comparators": {
    "c0_v1port": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
    "b_if": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
    "b_sn": {"paging": "v1_port(budget=0.02, cooldown_hours=24)"},
    "random": {"seeds": [42, 57], "paging": "champion"},
    "c0_with_champion_paging": {"role": "diagnostic, not gated"}
  },
  "gates": {"G1": "…verbatim…", "G2": "…", "G3": "…", "G4": "…", "G5": "…", "G6": "…",
            "interval": "series-level paired percentile bootstrap, 2000 resamples, seed 42, 95%"},
  "nab_official": {"a": "SEALED 46, frozen pages, threshold 1.0, probation 0.15",
                   "b": "58 series, causal 14d ECDF score, optimize_threshold (disclosed test-tuned)"},
  "environment": {"python": "3.12.9", "numpy": "…", "scikit-learn": "…", "scipy": "…", "polars": "…"}
}
```

Two refusals:
- `nab-v2-dev` refuses to write this file if `sealed_read_log.json` exists.
- The `.sha256` file is written in the same call.

### 3.5 `reports/nab_v2/sealed_read_log.json` (append-only, **not** a DVC output)

```json
{"schema_version": 1, "protocol_id": "nab_v2", "events": [
  {"read_index": 1, "event": "started", "utc": "…Z", "git_head": "<sha>",
   "split_manifest_sha256": "<hex>", "champion_manifest_sha256": "<hex>",
   "scoring_core_sha256": "<hex>", "argv": ["…"], "disclosed_reread_reason": null,
   "n_jobs": 8, "host": {"cpu_count": 16}},
  {"read_index": 1, "event": "completed", "utc": "…Z",
   "artifacts": {"sealed_scores.json": "<sha256>", "sealed_verdict.json": "<sha256>",
                 "nab_official_v2.json": "<sha256>"}}
]}
```

### 3.6 `reports/nab_v2/sealed_verdict.json`

```json
{
  "schema_version": 1, "protocol_id": "nab_v2", "generated_at_utc": "…Z", "read_index": 1,
  "champion_config_id": "…", "comparator": "c0_v1port",
  "champion_manifest_sha256": "<hex>", "split_manifest_sha256": "<hex>",
  "n": {"series_sealed": 46, "series_with_windows": 0, "windows_kept": 0},
  "interval": {"method": "series-level paired percentile bootstrap", "n_boot": 2000, "seed": 42, "level": 0.95},
  "gates": {
    "G1": {"name": "integrity",
           "verbatim": "the sealed manifest was committed before the first DEV run, the champion manifest before the sealed read, and the read log shows exactly one read",
           "checks": {"split_commit_utc": "…", "first_dev_run_started_utc": "…", "split_before_dev": true,
                      "champion_commit_utc": "…", "sealed_read_started_utc": "…", "champion_before_read": true,
                      "read_log_started_events": 1},
           "pass": true},
    "G2": {"name": "primary", "verbatim": "Δ budgeted range-F1 > 0, with the 95% CI lower bound > 0",
           "metric": "range_f1", "unit": "series", "n": 0, "champion": 0.0, "comparator": 0.0,
           "delta": 0.0, "ci95": [0.0, 0.0], "rule": "delta > 0 and ci95[0] > 0", "pass": false},
    "G3": {"name": "false pages", "verbatim": "Δ false pages per series-week ≤ 0, with the CI upper bound ≤ 0",
           "metric": "false_pages_per_week", "n": 46, "…": "…", "rule": "delta <= 0 and ci95[1] <= 0", "pass": false},
    "G4": {"name": "coverage", "verbatim": "non-inferior range recall, with a Δ lower bound ≥ −0.05",
           "metric": "range_recall", "…": "…", "rule": "ci95[0] >= -0.05", "pass": false},
    "G5": {"name": "ranking", "verbatim": "VUS-PR non-inferior, with a Δ lower bound ≥ −0.02",
           "metric": "vus_pr", "…": "…", "rule": "ci95[0] >= -0.02", "pass": false},
    "G6": {"name": "skill floor", "verbatim": "budgeted range precision above the 97.5th percentile of the random band",
           "metric": "range_precision", "champion": 0.0,
           "random_band": {"seeds": [42, 57], "draws": [], "mean": 0.0, "p97_5": 0.0},
           "rule": "champion > p97_5", "pass": false}
  },
  "all_pass": false,
  "headline_claim": "improvement | negative_result",
  "reported_not_gated": {
    "outside_window_page_share": {"champion": 0.0, "c0_v1port": 0.0, "aspirational_target": 0.33},
    "wilcoxon": {}, "family_stratified_bootstrap": {}, "window_level_recall_bootstrap": {},
    "c0_with_champion_paging": {}, "b_if": {}, "b_sn": {}, "per_family": {}
  }
}
```

`headline_claim` is `"improvement"` if and only if `all_pass`.

### 3.7 Other sealed outputs

- **`reports/nab_v2/sealed_scores.json`:** `{arm: {key: series_metrics + page_ts_iso[]}}` for the champion, `c0_v1port`, `b_if`, `b_sn` and `c0_with_champion_paging`, plus `random: {seed: aggregate}`.
- **`reports/nab_v2/nab_official_v2.json`:** `{a: {arm: {profile: {score, raw, null_raw, perfect_raw, counts}}}, b: {…}, sanity: {null: {profile: 0.0}, perfect: {profile: 100.0}}, provenance: {scorer_commit, probation_percent: 0.15}}`.
  - The v1 sanity gates are reused verbatim (`nab_official.score_profiles` pattern).
  - Variant (a) feeds full-series timestamps with scores 1.0 at pages and 0.0 elsewhere, and uses `score_corpus(threshold=1.0, …, probation_percent=0.15)`.
  - Its null and perfect baselines are built through `nab_official._baseline_corpus` on the same corpus.

---

## 4. `dvc.yaml`: add these stages, leave every existing stage unchanged until S6

```yaml
  nab_v2_dev:
    cmd: uv run python -m anomaly_detection.cli nab-v2-dev
    deps:
      - src/anomaly_detection/nab_corpus.py
      - src/anomaly_detection/nab_stream.py
      - src/anomaly_detection/ts_detectors.py
      - src/anomaly_detection/paging.py
      - src/anomaly_detection/nab_v2_metrics.py
      - src/anomaly_detection/nab_v2_select.py
      - manifests/nab_v2_split.json
    params:
      - nab_v2
    outs:
      - reports/nab_v2/dev_baselines.json:
          cache: false
      - reports/nab_v2/dev_selection.json:
          cache: false
      - reports/nab_v2/dev_cv.json:
          cache: false
      - reports/nab_v2/champion_manifest.json:
          cache: false
      - reports/nab_v2/champion_manifest.sha256:
          cache: false
  nab_v2_sealed:
    cmd: uv run python -m anomaly_detection.cli nab-v2-sealed
    # frozen from creation: a sealed read is never triggered by dvc repro (R3).
    # sealed_read_log.json is deliberately NOT an out: dvc deletes outs before running.
    frozen: true
    deps:
      - manifests/nab_v2_split.json
      - reports/nab_v2/champion_manifest.json
      - src/anomaly_detection/nab_v2_sealed.py
    outs:
      - reports/nab_v2/sealed_scores.json:
          cache: false
      - reports/nab_v2/sealed_verdict.json:
          cache: false
      - reports/nab_v2/nab_official_v2.json:
          cache: false
```

`nab-v2-seal` is deliberately not a stage, because it is a one-shot. After S4, set `frozen: true` on `nab_v2_dev` too, then run `uv run dvc commit -f nab_v2_sealed nab_v2_dev`.

---

## 5. Required tests (exact)

All tests run offline on synthetic fixtures (no NAB downloads), with stubs for network and git. Name the files and tests as below so the S3 review can map them.

### 5.1 `tests/test_nab_corpus.py` (S1)

| Test | Asserts |
|---|---|
| `test_corpus_has_58_keys_and_family_counts` | `len(CORPUS_KEYS) == 58`; family counts `{realAWSCloudwatch: 17, realTweets: 10, realKnownCause: 7, realTraffic: 7, artificialWithAnomaly: 6, realAdExchange: 6, artificialNoAnomaly: 5}`; `set(CORPUS_KEYS) == {k[:-4] for k in vendored labels keys}` |
| `test_dev_keys_equal_v1_series` | `DEV_KEYS == sorted(f"{f}/{n}" for f, s in NAB_SERIES.items() for n, _ in s)` |
| `test_probation_rows_matches_nab` | `probation_rows(4032) == 604`, `(22695) == 750`, `(1127) == 169`, `(2500) == 375`, `(7267) == 750`; equals `int(Sweeper(0.15)._get_probationary_length(n))` for n in range(10, 30000, 997) |
| `test_evaluable_windows_drop_clip_keep` | A window ending before `first_scored` is dropped; one straddling it is clipped to it; one after it is kept unchanged; counts returned |
| `test_seal_split_writes_manifest_and_sha_and_refuses_overwrite` | With fetch stubbed to fixture CSVs: the manifest validates against the §3.1 keys; the `.sha256` file matches; the second call raises `FileExistsError`; the output is byte-identical for identical inputs and `now_utc` |
| `test_seal_rejects_dev_hash_mismatch` | A DEV fixture whose sha differs from the `NAB_SERIES` pin raises |
| `test_load_split_detects_tamper` | One edited byte in the manifest raises `SplitIntegrityError` |

### 5.2 `tests/test_nab_stream.py`: R10 future-perturbation and refit isolation

Fixture: `make_series(n=1500, step_min=5, seed=0)`. Daily sinusoid + noise, one spike at row 1100, one level shift at row 1300. A second fixture has irregular timestamps (random 3–12 min gaps) and an hourly variant (n = 900).

| Test | Asserts |
|---|---|
| `test_refit_points_rule` | n = 4032, p = 604 gives `(604, 1008, 1412, …)`, all `< n`, step `ceil(0.10·n) = 404` |
| `test_fit_ranges_strictly_before_segment` | Using an instrumented `RecordingScorer`: every `fit_ranges[k][1] == refit_points[k]` and `fit_ranges[k][0] == max(0, r_k − max_fit_rows)` |
| **`test_future_perturbation_bit_identity[scorer_id-cut-kind]`** | Parametrised over `CANDIDATE_SCORERS + COMPARATORS + ("random",)` × cut ∈ {`probation + 7`, `n // 2`, `n − 50`} × kind ∈ {`noise`: `x[cut+1:] += N(0, 5σ)`; `shift`: `x[cut+1:] *= 10`}, with timestamps unchanged. `np.array_equal(res.scores[:cut+1], res2.scores[:cut+1], equal_nan=True)` |
| **`test_paging_future_perturbation_bit_identity[paging-cut]`** | For every `PagingConfig` in `PAGING_GRID` and for `page_v1_port`: `tau[:cut+1]` is bit-identical, and `pages[pages <= cut]` are identical, after the same perturbations of the *scores* after `cut` |
| `test_perturbation_tests_not_skipped` | Meta-test: the parametrised count above equals (12 + 3 + 1) × 3 × 2 = 96, so none was dropped. R12 treats any skip as a stop |
| `test_detect_period_daily_weekly_fallback` | Daily sinusoid → 24 h; weekly pattern with p ≥ 2 weeks → 168 h; p < 2 days → fallback (24 h, `False`) |

### 5.3 `tests/test_ts_detectors.py`

| Test | Asserts |
|---|---|
| `test_left_mp_equals_bruteforce` | n = 300, m = 16, excl = 4, history ∈ {∞, 50}: `allclose(left_matrix_profile, brute, rtol=0, atol=1e-8, equal_nan=True)`, brute force O(n²m) in the test |
| `test_left_mp_constant_rule` | Constant segments: both constant → 0; exactly one → `sqrt(m)`; no NaN/inf beyond the warm-up |
| `test_left_mp_no_fft` | `ts_detectors` source contains neither `np.fft` nor `scipy.fft` (static) |
| `test_seasonal_residual_zero_on_periodic` | A perfectly periodic series gives `|r| < 1e-9` after k periods; irregular timestamps use timestamp lookup |
| `test_scale_floor_on_constant_series` | Constant series: `scale == ctx.scale_floor > 0`; z finite |
| `test_cusum_grows_on_level_shift_and_decays` | Step at t0: the score rises monotonically for ≥ 3 readings; κ = 1.0 ≤ κ = 0.5 pointwise |
| `test_subpca_flags_shape_anomaly` | An injected shape change gets a higher MSE than the median normal window |
| `test_ecdf_midrank` | Exact values on a hand example, including ties; monotone; in [0, 1] |
| `test_ensemble_is_mean_of_member_ecdf` | `c4_e1` score == mean of its members' `ecdf_midrank` |
| `test_rowwise_scoring` | For each fitted scorer: `f(F)[i] == f(F[i:i+1])[0]` (no cross-row state) |
| `test_ocsvm_subsample_cap_and_determinism` | Fit rows ≤ 5,000; two runs → identical scores |
| `test_all_scorers_finite_on_constant_series` | Every registry id: scores after probation finite (or NaN only where the brief allows) |
| `test_v1port_ranks_not_batch_relative` | Scoring the C0 port on a test block vs the same block with 500 appended rows: the prefix is bit-identical (the RC8 regression) |

### 5.4 `tests/test_paging.py`

| Test | Asserts |
|---|---|
| `test_tau_uses_only_strictly_past_scores` | Changing the score at an update instant `u` does not change `tau` at `u` |
| `test_trimmed_quantile_math` | Hand-computed `tau` for a 200-score window, b = 0.01, trim 0.005 |
| `test_persistence_2_of_3` | Patterns `[1,0,1]` → candidate at the 3rd; `[1,0,0,1]` → none |
| `test_severity_floor_delays_or_blocks` | An episode whose peak never exceeds `sigma` emits no page; one that crosses mid-episode pages at the crossing row |
| `test_cooldown_by_timestamp_irregular` | Irregular timestamps: pages exactly `≥ C h` apart; suppressed episodes don't reset the cooldown |
| `test_one_page_per_episode_at_first_qualifying_row` | (RC9) |
| `test_constant_scores_never_page` | (RC10) constant scores → 0 pages for every grid config and for `page_v1_port` |
| `test_longer_cooldown_never_more_pages` | Monotone in C for a fixed stream |
| `test_paging_grid_size_and_order` | `len(PAGING_GRID) == 24`; ids unique; nested order as specified |

### 5.5 `tests/test_nab_v2_metrics.py` and `tests/test_nab_v2_select.py`

| Test | Asserts |
|---|---|
| `test_series_metrics_matches_v1_range_f1` | Equals `nab.range_f1` on a hand case; false pages / week arithmetic |
| `test_no_window_series_counts_only_in_fp` | `n_windows == 0` → excluded from F1/VUS means, included in the FP mean |
| `test_gate_rules_boundaries` | Synthetic deltas: G2 fails at `ci95[0] == 0`; G3 passes at `ci95[1] == 0`; G4 passes at exactly −0.05; G5 passes at exactly −0.02; G6 fails at equality with p97.5 |
| `test_bootstrap_deterministic` | Same inputs → same CI; 2,000 draws; seed 42 |
| `test_grid_is_288_and_291_evaluated` | `len(GRID) == 288`; comparators 3; unique ids |
| `test_fold_assignment_deterministic` | 12 keys → 4 folds × 3; stable across calls |
| `test_selection_rule_near_tie_then_fp_then_vus_then_index` | Hand table exercising each tie-breaker |
| `test_g0_and_r12_flags` | Each trigger fires in isolation |
| `test_champion_manifest_schema_and_sha` | Required keys present; the sha file matches; refusal when `sealed_read_log.json` exists |

### 5.6 `tests/test_nab_v2_sealed_guard.py`: R3 guard and DEV label isolation

| Test | Asserts |
|---|---|
| **`test_dev_loader_returns_only_dev_keys`** | `set(load_dev_labels(...)) == set(DEV_KEYS)` |
| **`test_dev_loader_raises_on_sealed_key`** | `load_dev_frame(..., key=<a SEALED key>)` raises `SealedAccessError`; a manifest copy with a sealed key moved into the `dev` role (re-hashed) makes `load_dev_labels` raise |
| **`test_run_dev_never_touches_sealed_loader`** | Monkeypatch `load_sealed_labels`, `load_sealed_frame` and `_issue_token` to raise; run `run_nab_v2_dev` on fixtures → completes |
| **`test_label_file_access_is_confined`** | AST scan of `src/anomaly_detection/*.py` excluding v1 modules (`nab.py`, `nab_official.py`, `nab_sweep.py`, `nab_tune.py`, `nab_refinement.py`, `nab_vus.py`, `nab_page_analysis.py`): only `nab_corpus.py` references `combined_windows`; no v2 module calls `fetch_labels` or `load_official_windows`; only `nab_v2_sealed.py` calls `_issue_token`, `load_sealed_labels` or `load_sealed_frame` |
| `test_sealed_token_cannot_be_constructed` | `SealedReadToken()` raises `TypeError` |
| **`test_guard_refuses_split_hash_mismatch`** | `GuardError`; read log untouched |
| **`test_guard_refuses_uncommitted_or_missing_champion`** | Fake `GitProbe(is_tracked_and_clean=False)` → `GuardError`; missing file → `GuardError` |
| **`test_guard_refuses_scoring_core_drift`** | An edited core file's sha → `GuardError` |
| **`test_second_read_requires_disclosed_reason`** | After one completed read: a second call raises `GuardError`; with `reread_reason=""` raises; with `"reason"` passes and the log shows `read_index: 2` and the reason |
| **`test_crash_after_start_counts_as_read`** | The scoring step raises after `started` → the log has `started` with no `completed`; the next call without a reason raises |
| `test_read_log_is_append_only` | A tampered earlier entry → `GuardError` |
| `test_log_written_before_labels_loaded` | The order spy sees `append_read_log(started)` before `load_sealed_labels` |
| `test_compute_g1_from_fake_git` | Split commit < first DEV start, champion commit < read start, 1 read → pass; each violated alone → fail |

### 5.7 `tests/test_cli.py` additions

| Test | Asserts |
|---|---|
| `test_nab_v2_commands_registered` | `nab-v2-seal`, `nab-v2-dev`, `nab-v2-sealed`, `nab-v2-tsbad` and `nab-v2-report` all appear in `--help` |
| `test_nab_v2_sealed_cli_reread_flag` | `--disclosed-reread` passes its reason through |
| `test_n_jobs_cap` | `--n-jobs 9` → exit code ≠ 0 (validator) |

---

## 6. Ordered implementation steps

### S1: Seal (OWNER COMMIT #1)

1. Implement `NabV2Config` (§2.1), the `params.yaml` block (§2.2) and the S1 part of `nab_corpus.py` (§2.3, without the S2 loaders).
2. Add `nab-v2-seal` to `cli.py`. It calls `seal_split(config, datetime.now(UTC))` and prints only the counts and the manifest sha. **Do not print sealed values.**
3. Add `tests/test_nab_corpus.py` (§5.1).
4. Run the narrow gates:

   ```bash
   cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
   uv run pytest -q tests/test_nab_corpus.py --no-cov
   cd /Users/alejandro/work/portfolio
   uv run ruff check projects/03-anomaly-detection && uv run ruff format --check projects/03-anomaly-detection
   uv run mypy projects/03-anomaly-detection/src
   ```

5. Run the seal. This needs network access to raw.githubusercontent.com: 58 CSVs plus the labels file at the pinned commit.

   ```bash
   cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
   uv run python -m anomaly_detection.cli nab-v2-seal
   (cd manifests && shasum -a 256 -c nab_v2_split.sha256)
   ```

   The seal must verify all of these, and stop on any mismatch:
   - the labels sha at the commit equals `1e1fbc46…ab6b1`;
   - the 12 DEV CSV hashes equal the `nab.NAB_SERIES` pins;
   - `counts.dev == {12, 12, 31, 31, 0, 0}`;
   - `counts.sealed.series == 46`, `windows_total == 85`, and `series_with_windows ≤ 40`.
6. Write `EXEC-S1.md` in the design directory: commands, counts, manifest sha, runtime.
7. **OWNER COMMIT #1** (local, branch `exp-wave-03`). Files:
   - `manifests/nab_v2_split.json` and `manifests/nab_v2_split.sha256`;
   - `src/anomaly_detection/nab_corpus.py`, `config.py`, `cli.py`;
   - `params.yaml`;
   - `tests/test_nab_corpus.py`;
   - this design directory.

   Suggested message: `seal(03): nab_v2 split manifest (12 DEV / 46 SEALED) before any v2 run`.

### S2: Develop + DEV runs + tests (no sealed access)

1. `nab_stream.py` + `tests/test_nab_stream.py`, built against a `RecordingScorer`/`RandomScorer` first.
2. `ts_detectors.py` + `tests/test_ts_detectors.py`.
3. `paging.py` + `tests/test_paging.py`.
4. `nab_v2_metrics.py` + `tests/test_nab_v2_metrics.py`.
5. The S2 loaders in `nab_corpus.py`.
6. `nab_v2_sealed.py` (guard, gates, NAB official v2) + `tests/test_nab_v2_sealed_guard.py`, tested on fixtures only. **Do not run it on real data.**
7. `nab_v2_select.py` + `nab-v2-dev` CLI + `tests/test_nab_v2_select.py`. Add the `--n-jobs` option, defaulting to `config.nab_v2.n_jobs` and validated `≤ 8`.
8. `nab-v2-sealed` CLI: `--disclosed-reread TEXT` (default None) and `--n-jobs`. Add the §5.7 tests.
9. `pyproject.toml`: add `"scipy>=1.10"` to `dependencies`. Then:

   ```bash
   cd /Users/alejandro/work/portfolio && uv lock && uv sync --all-packages --dev
   ```

   `git diff uv.lock` should show only the new edge for project 03.
10. Add the §4 stages to `dvc.yaml`.
11. Run the full S2 gates (§7.1). All must be green.
12. **DEV run** (Phase A + B in one command; about 1 h at most):

    ```bash
    cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=2
    /usr/bin/time -l nice -n 10 uv run python -m anomaly_detection.cli nab-v2-dev --n-jobs 8
    ```

13. Check the §7.2 artifact assertions. Then:
    - If `r12_flags` is non-empty or `g0.pass` is false, stop and write `OPEN_QUESTIONS.md` (§6.4).
    - You may iterate on **bugs** (not on the grid) and re-run. Every re-run is logged in `dev_run_log.json` and disclosed.
    - **Changing the grid, rules or constants after the first completed DEV run requires a handoff revision from Claude.**
14. Write `EXEC-S2.md`:
    - files changed and gate results;
    - runtime, peak RSS, host load (`uptime`);
    - champion id and DEV aggregates (F, FP/week, VUS) for the champion, C0, B-IF and B-SN;
    - CV optimism;
    - G0, R12;
    - number of DEV runs.
15. **STOP for S3.** Do not commit the champion manifest yet.

### S3: Opus dev review (pause)

Claude writes `collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-dev.md` using the template. It covers:
- a leakage audit (R10 coverage, row-wise scoring, loader isolation);
- a selection audit (291 configs, trace, CV optimism);
- the R12 surprise check;
- G0;
- the champion-manifest check;
- the CPU-guard evidence.

The verdict is **GO** or **NO-GO**. A NO-GO returns to S2 and is not a read.

**OWNER COMMIT #2** after a GO. Files: all S2 code and tests, `dvc.yaml`, `pyproject.toml`, `uv.lock`, `reports/nab_v2/dev_*.json`, `dev_run_log.json`, `champion_manifest.json` and `.sha256`, `EXEC-S2.md` and the review. Suggested message: `freeze(03): nab_v2 champion manifest after DEV selection (291 configs)`.

### S4: Single guarded sealed read (OWNER COMMIT #3)

1. Pre-flight: these must all print as expected. **No other command touches sealed data.**

   ```bash
   cd /Users/alejandro/work/portfolio
   git status --porcelain -- projects/03-anomaly-detection/src projects/03-anomaly-detection/params.yaml projects/03-anomaly-detection/manifests projects/03-anomaly-detection/reports/nab_v2   # expect empty
   git log -1 --format='%H %cI' -- projects/03-anomaly-detection/reports/nab_v2/champion_manifest.json   # expect commit #2
   test ! -e projects/03-anomaly-detection/reports/nab_v2/sealed_read_log.json && echo "no prior read"
   ```

2. Run the sealed read **once**:

   ```bash
   cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=2
   /usr/bin/time -l nice -n 10 uv run python -m anomaly_detection.cli nab-v2-sealed --n-jobs 8
   ```

3. Do not edit, re-run or "fix" anything after seeing numbers.
   - If the command crashed, stop and write `OPEN_QUESTIONS.md`. A rerun needs `--disclosed-reread "<reason>"`, owner approval and Claude's agreement, and it will be disclosed in the story.
4. Set `frozen: true` on `nab_v2_dev`. Then run:

   ```bash
   uv run dvc commit -f nab_v2_sealed nab_v2_dev
   ```

5. Write `EXEC-S4.md`: the verdict table as computed (G1–G6 pass/fail, deltas, CIs), NAB official (a)/(b), runtime.
6. **OWNER COMMIT #3:** `reports/nab_v2/sealed_*.json`, `nab_official_v2.json`, `sealed_read_log.json`, `dvc.yaml`, `dvc.lock`, `EXEC-S4.md`. Suggested message: `read(03): nab_v2 single sealed read (46 series) + G1–G6 verdict`.

### S4b: Phase D, optional external check (D2; OWNER COMMITS #4 and #5)

1. Vendor into `src/anomaly_detection/vendor/tsb_ad/` from `TheDatumOrg/TSB-AD@303dffbfc11612995b17b06633f8c9d0ea0e38e5`:
   - `basic_metrics.py` (verbatim);
   - `metrics.py` (keep `get_metrics` only);
   - `slidingWindows.py` (`find_length_rank` and its helpers; drop the `plot_acf` import);
   - `LICENSE` (Apache-2.0, verbatim);
   - `VENDORED.md` (commit, files, edits).

   Add `"statsmodels>=0.14"` to `pyproject.toml`, then `uv lock && uv sync --all-packages --dev`. Exclude `vendor/tsb_ad` from ruff and mypy only if upstream style fails, using a per-path ignore in the project's existing config and noting it in `VENDORED.md`.
2. `nab_v2_tsbad.py` + `nab-v2-tsbad` CLI + `tests/test_nab_v2_tsbad.py`:
   - filename `tr_` parsing;
   - `_NAB_` exclusion → 327;
   - the period → hour mapping;
   - a failure is scored as a constant score;
   - guard refusals.
3. Manifest step: `nab-v2-tsbad --prepare`.
   - Download `https://www.thedatum.org/datasets/TSB-AD-U.zip` to `data/tsbad/` and record its bytes and sha256.
   - Read `Datasets/File_List/TSB-AD-U-Eva.csv` at the pinned commit.
   - Write `manifests/tsbad_u_eva.json` with:
     - `source_commit`, `file_list_sha256`, and `zip` (url, bytes, sha256, last_modified);
     - `rule` ("all TSB-AD-U-Eva rows whose filename lacks `_NAB_`");
     - `files` (327 entries: `{name, dataset, tr, n_rows, sha256}`);
     - `excluded_nab` (23 names).
   - Expect 327. Any other count → `OPEN_QUESTIONS.md`.
4. **OWNER COMMIT #4:** the manifest, vendored code, module, tests and lock.
5. Run once:

   ```bash
   nice -n 10 uv run python -m anomaly_detection.cli nab-v2-tsbad --n-jobs 8
   ```

   - The guard requires `sealed_verdict.json` committed, the same `scoring_core_sha256` as the champion manifest, and an empty `tsbad_read_log.json`.
   - It writes `reports/nab_v2/tsbad_external.json`: per-file VUS-PR for the champion and C0, means, the paired bootstrap Δ (2,000 resamples, seed 42), per-dataset means, failures, and VUS-PR on the scored span as sensitivity.
   - It appends to `tsbad_read_log.json`.
6. R11: record the quoted leaderboard rows (method, VUS-PR, URL `https://thedatumorg.github.io/TSB-AD/`, fetch date) in `EXEC-S4b.md`. If they still do not render, say so and quote none.
7. **OWNER COMMIT #5:** the results, read log and `EXEC-S4b.md`.

### S5: Opus results review

Claude writes `collaboration/reviews/20261217-03-anomaly-detection-v2/04-review-results.md`:
- gate outcomes and interval sanity;
- truth-in-copy plan;
- which v1 claims change or retire;
- the headline wording for pass or negative result.

Pass → S6. Fail → S6 as a negative-result story. **Never back to S4.**

### S6: Storytelling v2 story + docs + archive v1

1. **Archive v1 (R8).** The owner runs these (git mutation):

   ```bash
   cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
   mkdir -p reports/archive/nab_v1
   git mv reports/nab_metrics.json reports/nab_sweep.json reports/nab_tune.json reports/nab_refinement.json \
          reports/nab_vus_pr.json reports/nab_ensemble_bootstrap.json reports/nab_page_analysis.json \
          reports/nab_official_score.json reports/nab_official_scores.json reports/archive/nab_v1/
   ```

   Then Kimi:
   - Adds a `reports/archive/nab_v1/README.md` covering:
     - the protocol id;
     - the superseding artifact `reports/nab_v2/sealed_verdict.json`;
     - the v1 headline numbers with their file paths;
     - the RC8–RC10 causality note.
   - Re-points every v1 reader and writer to `config.reports_path / "archive" / "nab_v1"`: `nab.py`, `nab_sweep.py`, `nab_tune.py`, `nab_refinement.py`, `nab_official.py`, `nab_page_analysis.py`, `nab_vus.py` (`OUTPUT_PATH`). Add one `V1_ARCHIVE_SUBDIR = "archive/nab_v1"` constant in `config.py`.
   - Updates the v1 stages' outs in `dvc.yaml` to the archive paths, marks them `frozen: true`, and runs `uv run dvc commit -f nab nab_sweep nab_tune nab_refine nab_official nab_page_analysis nab_vus`.
   - Updates `reports/.gitignore` for the new `nab_metrics.json` path.
   - Leaves v1 figures (`reports/figures/nab_*.json`) in place.
2. **`nab-v2-report` CLI** (`nab_v2_report.py`). It reads committed artifacts only and never loads labels. It writes:
   - `reports/nab_v2/headline.json`: G1–G6 outcome, headline numbers, and `previous_runs.nab_v1`, populated programmatically from the archived v1 files with source paths;
   - `reports/figures/nab_v2_gates.json`: Δ and CI for G2–G5 against zero and the margins;
   - `reports/figures/nab_v2_pages_by_family.json`: pages and false pages per family, champion vs C0.
3. **`scripts/check_headline_numbers.py`:**
   - point `_m03` and `_m03_nab_official` at `reports/archive/nab_v1/…`, if the story still quotes them in Development history;
   - add `_m03_v2`, reading `reports/nab_v2/headline.json` for every v2 number quoted in `story.yaml` and `README.md`.
4. **Copy, following `docs/engineering/storytelling-guide.md`** (Storytelling v2; edited only now, after the verdict):
   - `story.yaml` and `docs/projects/03-anomaly-detection.md`:
     - headline per `headline_claim`;
     - `## Protocol` states the DEV/SEALED rule, the 291 configs, the number of DEV runs, one sealed read (or a disclosed re-read), and that C0 is a causal port;
     - `## Exact numbers` carries Development history with v1's 35 pages / 0.533 / 51.45 and their archive paths;
     - Limits are updated: no external comparison → Phase D result or "not run"; "not a scoreboard entry".
   - `README.md` of the project.
   - `DESIGN.md` changelog `0.11.0 (2026-12-xx)`.
   - `portfolio.yaml` techniques (add `seasonal residual`, `matrix profile`, `CUSUM`) only if the headline changes.
   - `docs/data-registry/nab.md` and `/Users/alejandro/work/portfolio/data-registry/imports/nab.json` → 58 series, commit pin `ea702d75`, DEV/SEALED roles.
   - R11: re-verify the NAB scoreboard numbers (HTM 70.1 / 63.1 / 74.3) and any TSB-AD figures online, and cite URLs and fetch dates in the S6 execution note.
5. Regenerate the generated files through their scripts (§7.3), never by hand.
6. Write `EXEC-S6.md` with the full gate outputs.

### S7: Opus closure review

Claude writes `04-review-closure.md`:
- every number in copy traced to a committed artifact;
- every limit updated;
- superseded numbers moved to `## Exact numbers`;
- the gates re-run.

Verdict: **closed and verified**. Then S8: the owner pushes one logical PR.

### 6.4 Stop conditions (write `OPEN_QUESTIONS.md`, do not proceed)

- **Seal:** a hash mismatch, a count other than expected, or the network unavailable.
- **R10:** any R10 test fails, is skipped or is xfailed.
- **R12 (any of):**
  - champion DEV `F ≥ 0.90`;
  - champion DEV VUS ≥ 0.85;
  - DEV ΔF vs C0 > 0.30;
  - CV held-out F > in-sample selected F + 0.05.
- **G0:** fails (no sealed read).
- **Runtime:** DEV > 2 h, sealed > 1 h, or Phase D > 4 h. The P14 host load stays high; record `uptime`.
- **Sealed read:** any exception during `nab-v2-sealed`.

### 6.5 Handoff revision R-S3-1 (2026-12-17, pre-sealed; from `04-review-dev.md` §3.3)

Binding for DEV `run_index >= 3` (0 sealed reads; G1–G6, grid 288 + 3, constants, P1–P4, and R12 thresholds are unchanged):

1. **Admissibility before ranking (`nab_v2_select.select`):**
   - A candidate config `c` is admissible on key set `K` if, with `C0 = c0_v1port|v1port` aggregated over `K`:
     - `FP(c) <= FP(C0)` (G3 point analogue);
     - `recall(c) >= recall(C0) - 0.05` (G4 point analogue);
     - `VUS(c) >= VUS(C0) - 0.02` (G5 point analogue).
   - Apply the existing ranking rule (near-tie 0.01 -> min FP/week -> max VUS-PR -> grid index) to admissible configs only (`Fmax` taken over admissible set). If no config is admissible, champion is `None`, G0 fails, and there is no sealed read.
2. **`select()` and `grouped_cv()`:** Pass C0 per-series rows (`comparator_rows`) so admissibility uses C0 aggregated over the same `keys` (and each fold's train keys in CV).
3. **Extended G0:** `pass = F > F_C0 and FP <= FP_C0 and recall >= recall_C0 - 0.05 and VUS >= VUS_C0 - 0.02 and precision > p97.5(RANDOM under champion paging)`. Record every conjunct.
4. **RANDOM under champion paging & C0+P / B-IF+P diagnostics in code:** Write `random_band_champion_paging {seeds, draws, p2_5, p97_5}`, `c0_with_champion_paging {aggregate, per_series}`, and `b_if_with_champion_paging {aggregate, per_series}` to `dev_baselines.json`.
5. **Artifact disclosures:** `selection_trace` adds `admissible` and `admissibility_rule`; `run_count_disclosure` adds `dev_runs_started`; champion manifest records updated `selection.rule`, `selection.rule_revision`, `selection.r12_flags`, and `selection.r12_waiver`.
6. **Pre-granted R12 waiver for `run_index 3` (`04-review-dev.md` §3.1):** `dev_delta_F > 0.30` is waived iff (a) B1, B2, and R-S3-1 are implemented and all tests pass (144 scorer + 75 paging R10 cases, 0 skips); (b) no R12 flag other than `dev_delta_F=...` fires; (c) `F(C0+P) - F(C0) >= 0.5 * delta_F`; and (d) CV `optimism_mean >= 0`.

---

## 7. Commands and gates

### 7.1 S2 verification (all must pass before the DEV run, and again before STOP)

```bash
cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
uv run pytest -q --no-cov tests/test_nab_corpus.py tests/test_nab_stream.py tests/test_ts_detectors.py \
  tests/test_paging.py tests/test_nab_v2_metrics.py tests/test_nab_v2_select.py tests/test_nab_v2_sealed_guard.py tests/test_cli.py
uv run pytest -q -rs                  # full project suite; coverage gate --cov-fail-under=60; -rs must list 0 skips in v2 tests
cd /Users/alejandro/work/portfolio
uv run ruff check . && uv run ruff format --check . && uv run mypy libs projects apps
uv run python scripts/check_docs.py
cd projects/03-anomaly-detection && uv run dvc status nab_v2_dev
```

### 7.2 S2 artifact assertions (after the DEV run)

```bash
cd /Users/alejandro/work/portfolio/projects/03-anomaly-detection
uv run python - <<'EOF'
import json, hashlib, pathlib
r = pathlib.Path("reports/nab_v2")
sel = json.loads((r/"dev_selection.json").read_text())
assert sel["configs_evaluated"] == 291 and sel["grid"]["size"] == 288
assert sel["g0"]["pass"] is True, sel["g0"]
assert sel["r12_flags"] == [], sel["r12_flags"]
man = (r/"champion_manifest.json").read_bytes()
assert hashlib.sha256(man).hexdigest() == (r/"champion_manifest.sha256").read_text().split()[0]
log = json.loads((r/"dev_run_log.json").read_text())["events"]
assert log[0]["event"] == "started" and log[-1]["event"] == "completed"
split = pathlib.Path("manifests/nab_v2_split.json").read_bytes()
assert json.loads(man)["split_manifest_sha256"] == hashlib.sha256(split).hexdigest()
assert not (r/"sealed_read_log.json").exists()
print("S2 artifacts OK; champion =", json.loads(man)["champion"]["config_id"])
EOF
```

### 7.3 S6 verification

```bash
cd /Users/alejandro/work/portfolio
uv run python scripts/lint_story_language.py
uv run python scripts/check_headline_numbers.py --check
uv run python scripts/gen_story_short.py && uv run python scripts/gen_story_short.py --check
uv run python scripts/check_short_copy.py --check
uv run python scripts/check_diagram_fences.py
uv run python scripts/check_docs.py
uv run python scripts/check_demo_contract.py
uv run python scripts/check_figure_axes.py
uv run python scripts/gen_static_registry.py && uv run python scripts/gen_static_registry.py --check
uv run python scripts/gen_route_manifest.py && uv run python scripts/gen_route_manifest.py --check
uv run mkdocs build --strict
uv run ruff check . && uv run ruff format --check . && uv run mypy libs projects apps
(cd projects/03-anomaly-detection && uv run pytest -q && uv run dvc status)
(cd apps/showcase-web && npm test && npm run lint && npm run build)
```

`dvc status` must show no changed outputs for the v1 stages after the archive re-pointing, and the frozen v2 stages must be unchanged.

---

## 8. Acceptance criteria

- [ ] **S1:** `manifests/nab_v2_split.json` + `.sha256` committed (owner #1). The 12 DEV hashes match the v1 pins. DEV counts are 12/12/31/31/0/0. SEALED has 46 series and 85 windows.
- [ ] **S2:** every §5 test exists and passes with 0 skips in the v2 tests. R10 is parametrised over all 15 scorers + random × 3 cuts × 2 perturbations, and all 24 paging configs + v1-port.
- [ ] **S2:** `dev_selection.json` shows 291 configs evaluated. Selection trace, CV, G0 = pass, R12 flags empty. `dev_run_log.json` lists every DEV run.
- [ ] **S2:** CPU guard evidence: `n_jobs ≤ 8`, OCSVM fit rows ≤ 5,000 recorded per segment, thread environment in the artifacts, peak RSS < 4 GB.
- [ ] **S3:** GO recorded; champion manifest committed (owner #2) with `scoring_core_sha256` equal to the S4 pre-flight value.
- [ ] **S4:** `sealed_read_log.json` holds exactly one `started` and one `completed`. `sealed_verdict.json` holds G1–G6 with `pass` booleans computed in code. `headline_claim` is consistent with `all_pass`. NAB official sanity gates hold.
- [ ] **S4b (optional):** 327 files scored once; external results written; leaderboard rows quoted with fetch date, or explicitly not quoted.
- [ ] **S6:** v1 archived (R8) with working pointers. `previous_runs.nab_v1` is present in `headline.json`. Every §7.3 gate is green. Copy matches `headline_claim`.
- [ ] **S7:** closure review "closed and verified". Nothing pushed before it.

## 9. Generated artifacts (regenerate via source, never by hand)

- `reports/nab_v2/*.json` ← `nab-v2-dev`, `nab-v2-sealed`, `nab-v2-tsbad`, `nab-v2-report`.
- `manifests/*.json` ← `nab-v2-seal`, `nab-v2-tsbad --prepare`.
- `dvc.lock` ← `dvc commit`.
- `uv.lock` ← `uv lock`.
- Story short copy, static registry and route manifest ← their `scripts/gen_*.py`.

## 10. Verification evidence required in each EXEC note

- Tests: the exact commands and the pass/skip counts.
- Lint and types: ruff and mypy output tails.
- Runtime: wall-clock, `/usr/bin/time -l` peak RSS, `uptime` before and after, `n_jobs`, thread environment.
- Artifact paths with their sha256.
- For S4: the verdict table copied from `sealed_verdict.json`, not retyped.

## 11. Risks and open questions

| Risk | Mitigation |
|---|---|
| The NAB commit's DEV CSVs differ from the v1 `master` pins | S1 stops. Claude decides whether to re-pin |
| Some sealed series are too short for `m = P/2` plus probation | `subseq_len` clamps to [8, 256]. Rows before the first candidate are NaN and never page. Recorded per series |
| An `artificialNoAnomaly` flatline yields NaN or inf | Scale floor, MP constant rule and strict `>`. Covered by the constant-series tests |
| Left MP cost on the 22k-row series | History cap of 10,000 and block GEMM. Per-series runtime is logged. Stop rule at 2× the estimate |
| P2 persistence kills single-point anomalies (Tweets spikes) | P2 is a grid axis chosen on DEV. SEALED families differ from DEV, so this is a known transfer risk, disclosed in the results review |
| DEV has no Tweets, AdExchange or artificial series, so selection may not transfer | Inherent to D1 = B. Reported per family in `reported_not_gated.per_family`. Not a reason to re-select |
| The TSB-AD leaderboard does not render | Quote none; say so (R11) |
| A crash during the sealed read | Counts as a read. A rerun only with `--disclosed-reread`, owner and Claude approval, and disclosure |

Open questions for the owner:
1. Approve brief Δ1–Δ10.
2. Approve network fetches at S1 (NAB at `ea702d75`) and S4b (TSB-AD zip, 72.9 MB).
