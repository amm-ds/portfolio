"""Pydantic configuration for the anomaly-detection showcase.

All tunables live in :class:`AnomalyConfig` (playbook: constants only in
pydantic config models). Relative paths resolve against the project root so
the CLI behaves the same from any working directory.
"""

from datetime import date
from pathlib import Path
from typing import Final, Literal

from portfolio_core.schemas import PortfolioBaseModel, RunConfig
from pydantic import Field, field_validator

PROJECT_ROOT = Path(__file__).resolve().parents[2]
V1_ARCHIVE_SUBDIR: Final[str] = "archive/nab_v1"

ModelName = Literal["isolation_forest", "lof", "ocsvm"]

ALLOWED_MODELS: tuple[str, ...] = ("isolation_forest", "lof", "ocsvm")
SIGNALS: tuple[str, ...] = ("cpu", "mem", "latency_ms")


class NabV2Config(PortfolioBaseModel):
    """Configuration for the NAB v2 causal streaming protocol."""

    nab_commit: str = "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140"
    split_manifest: str = "manifests/nab_v2_split.json"
    reports_subdir: str = "nab_v2"
    probation_percent: float = Field(default=0.15, gt=0, lt=1)
    probation_cap_rows: int = Field(default=750, gt=0)
    refit_every_frac: float = Field(default=0.10, gt=0, le=0.5)
    max_fit_rows: int = Field(default=20_000, gt=0)
    ocsvm_max_fit_rows: int = Field(default=5_000, gt=0, le=5_000)
    n_jobs: int = Field(default=8, ge=1, le=8)
    period_candidates_hours: list[float] = Field(default_factory=lambda: [24.0, 168.0])
    period_min_acf: float = 0.2
    subseq_len_bounds: tuple[int, int] = (8, 256)
    mp_history_rows: int = Field(default=10_000, gt=0)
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
    random_band_seeds: int = 16
    vus_max_buffer: int = 100
    vus_buffer_step: int = 2
    vus_n_thresholds: int = 250


class AnomalyConfig(RunConfig):
    """Run configuration for the telemetry anomaly-detection pipeline."""

    n: int = Field(default=20_000, gt=0, description="Number of synthetic telemetry rows.")
    anomaly_rate: float = Field(
        default=0.02, gt=0, lt=0.5, description="Injected anomaly fraction in the data."
    )
    contamination: float = Field(
        default=0.02,
        gt=0,
        lt=0.5,
        description="Assumed anomaly fraction used by detectors and the scoring threshold.",
    )
    models: list[ModelName] = Field(default=["isolation_forest", "lof", "ocsvm"])
    windows: list[int] = Field(
        default=[10, 60],
        min_length=1,
        description="Rolling-window sizes (in rows) for aggregate features.",
    )
    train_frac: float = Field(default=0.7, gt=0, lt=1, description="Time-ordered train split.")
    max_null_rate: float = Field(default=0.01, ge=0, lt=1, description="DQ gate per column.")
    n_estimators: int = Field(default=300, gt=0, description="IsolationForest trees.")
    lof_neighbors: int = Field(default=20, gt=0, description="LOF neighborhood size.")
    hpo_trials: int = Field(default=30, gt=0, description="Optuna trials per detector family.")
    data_source: Literal["nab", "synthetic"] = Field(
        default="nab",
        description=(
            "Primary data track for real runs: NAB real series (default) or the seeded "
            "synthetic telemetry generator (CI/fast path, used by the test-suite)."
        ),
    )
    ocsvm_nu: float | None = Field(
        default=None,
        gt=0,
        lt=0.5,
        description="OneClassSVM nu; defaults to ``contamination`` when unset.",
    )
    calibration_min_context: int = Field(
        default=30,
        gt=0,
        description=(
            "Minimum non-anomalous train scores per hour-of-week context bucket "
            "for conformal calibration (nab-refine); thinner buckets fall back "
            "to the series-global calibration."
        ),
    )
    snapshot_date: date = Field(
        default=date(2024, 1, 1), description="Snapshot date recorded on the dataset contract."
    )
    nab_v2: NabV2Config = Field(default_factory=NabV2Config)

    @field_validator("windows")
    @classmethod
    def _windows_positive(cls, v: list[int]) -> list[int]:
        if any(w <= 0 for w in v):
            raise ValueError("rolling windows must be positive")
        return v

    def resolve(self, path: str | Path) -> Path:
        """Resolve ``path`` against the project root unless already absolute."""
        p = Path(path)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def data_path(self) -> Path:
        """Directory for datasets and fitted models."""
        return self.resolve(self.data_dir)

    @property
    def reports_path(self) -> Path:
        """Directory for HTML/JSON evaluation artifacts."""
        return self.resolve(self.reports_dir)

    @property
    def raw_path(self) -> Path:
        return self.data_path / "raw.parquet"

    @property
    def features_path(self) -> Path:
        return self.data_path / "features.parquet"

    @property
    def contract_path(self) -> Path:
        return self.data_path / "dataset_contract.json"

    @property
    def models_dir(self) -> Path:
        return self.data_path / "models"

    @property
    def tuned_models_dir(self) -> Path:
        return self.data_path / "models_tuned"

    @property
    def dq_report_path(self) -> Path:
        return self.reports_path / "dq_report.html"

    @property
    def eval_dir(self) -> Path:
        # Canonical location: the showcase API serves reports/metrics.json and
        # reports/report.html at the project reports root.
        return self.reports_path

    @property
    def figures_dir(self) -> Path:
        return self.reports_path / "figures"

    @property
    def nab_v2_reports_path(self) -> Path:
        return self.reports_path / self.nab_v2.reports_subdir

    @property
    def nab_v2_split_path(self) -> Path:
        return self.resolve(self.nab_v2.split_manifest)
