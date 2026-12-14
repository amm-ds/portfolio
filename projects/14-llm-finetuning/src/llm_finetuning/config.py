"""Typed configuration schema for ``params.yaml`` (strict, extra='forbid')."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ModelSpec(_StrictModel):
    hf_id: str
    revision: str


class BaseModelConfig(_StrictModel):
    primary: ModelSpec
    fallback: ModelSpec
    selected: Literal["primary", "fallback"] | None = None
    dtype: str = "bfloat16"

    def active(self) -> ModelSpec:
        if self.selected == "fallback":
            return self.fallback
        return self.primary


class HostedItemsConfig(_StrictModel):
    spider_test: int | None = None
    bird_dev: int | None = None


class HostedModelConfig(_StrictModel):
    model: str
    cap_usd: float = 5.0
    max_requests: int | None = None
    total_tokens_limit: int | None = None
    n_items: HostedItemsConfig = HostedItemsConfig()


class ModelsConfig(_StrictModel):
    base: BaseModelConfig
    large: ModelSpec
    hosted: HostedModelConfig


class RuntimeConfig(_StrictModel):
    mlx: str
    mlx_lm: str
    mlx_lm_lora: str
    sqlglot: str


class SpiderSourceConfig(_StrictModel):
    gdrive_id: str
    archive: str
    sha256: str | None = None


class BirdSourceConfig(_StrictModel):
    url: str
    archive: str
    sha256: str | None = None
    bytes: int


class RepoPinConfig(_StrictModel):
    repo: str
    commit: str | None = None
    path: str | None = None


class OfficialEvalConfig(_StrictModel):
    spider_test_suite: RepoPinConfig
    bird: RepoPinConfig


class ForgettingSourceConfig(_StrictModel):
    hf_id: str
    revision: str | None = None
    n: int
    stratify: str | None = None
    checker_commit: str | None = None


class ForgettingSourcesConfig(_StrictModel):
    mmlu_pro: ForgettingSourceConfig
    ifeval: ForgettingSourceConfig


class DataConfig(_StrictModel):
    spider: SpiderSourceConfig
    bird_dev: BirdSourceConfig
    official_eval: OfficialEvalConfig
    forgetting: ForgettingSourcesConfig
    drop_train_rows_on_db_overlap: bool = True


class PromptConfig(_StrictModel):
    sample_values_per_column: int = 3
    max_value_chars: int = 40
    max_prompt_tokens: int = 6144
    bird_evidence_line: str = "External knowledge: {evidence}"


class SqlComparisonConfig(_StrictModel):
    spider: Literal["spider_test_suite", "bird_set"] = "spider_test_suite"
    bird: Literal["spider_test_suite", "bird_set"] = "bird_set"


class SqlEvalConfig(_StrictModel):
    timeout_s: float = 30.0
    progress_handler_ops: int = 10000
    max_result_rows: int = 100000
    comparison: SqlComparisonConfig = SqlComparisonConfig()


class RetrievalConfig(_StrictModel):
    kind: str = "tfidf_word_1_2"
    k_shots: int = 5


class F2GridItem(_StrictModel):
    id: str
    shots: int
    values: bool
    n: int
    repair: bool


class SamplingConfig(_StrictModel):
    temperature: float = 0.7
    top_p: float = 0.95


class ThinkingConfig(_StrictModel):
    budget_tokens: int = 2048
    answer_max_tokens: int = 512
    temperature: float = 0.6
    top_p: float = 0.95
    top_k: int = 20


class BaselinesConfig(_StrictModel):
    retrieval: RetrievalConfig = RetrievalConfig()
    f2_grid: list[F2GridItem]
    f2_selected: str | None = None
    sampling: SamplingConfig = SamplingConfig()
    max_new_tokens: int = 512
    thinking: ThinkingConfig = ThinkingConfig()


class LoraCommonConfig(_StrictModel):
    num_layers: int = -1
    keys: list[str] | None = None
    scale: float = 2.0
    dropout: float = 0.0
    batch_size: int = 4
    max_seq_length: int = 2048
    grad_checkpoint: bool = True
    mask_prompt: bool = True
    optimizer: str = "adamw"
    lr_schedule: str = "cosine"
    warmup_frac: float = 0.03
    epochs: float = 2.0
    eval_every_epochs: float = 0.5


class LoraRunConfig(_StrictModel):
    id: str
    rank: int | str
    lr: float | str
    train: str
    quantized_base: str | None = None
    adoptable: bool = True


class LoraSelectionConfig(_StrictModel):
    metric: str = "spider_dev_ex"
    tie_break: list[str] = ["earlier_checkpoint", "smaller_rank"]


class LoraConfig(_StrictModel):
    common: LoraCommonConfig
    runs: list[LoraRunConfig]
    selection: LoraSelectionConfig = LoraSelectionConfig()


class DpoConfig(_StrictModel):
    enabled: bool = True
    fuse: bool = False
    samples_per_question: int = 8
    temperature: float = 0.8
    max_pairs_per_question: int = 2
    beta: float = 0.1
    lr: float = 1.0e-5
    epochs: float = 1.0
    max_generation_hours: float = 10.0
    adopt_min_dev_gain_pp: float = 1.0


class ForgettingConfig(_StrictModel):
    max_drop_pp: float = 2.0
    max_new_tokens: int = 1024


class ServeBenchConfig(_StrictModel):
    split: str = "spider_dev"
    n_items: int = 200
    concurrency: int = 1
    percentile: str = "nearest_rank"


class CostConfig(_StrictModel):
    watts: float = 100.0
    usd_per_kwh: float = 0.30


class IntervalsConfig(_StrictModel):
    method: str = "cluster_bootstrap"
    cluster: str = "db_id"
    n_resamples: int = 2000
    seed: int = 42
    confidence: float = 0.95


class ParityGateConfig(_StrictModel):
    min_agreement: float = 1.0


class H1GateConfig(_StrictModel):
    comparison: str = "Pstar_minus_F2"
    set: str = "spider_test"
    min_point_pp: float = 4.0
    ci_lower_gt_pp: float = 1.0


class H2GateConfig(_StrictModel):
    comparisons: list[str] = ["Pstar_minus_F3", "Pstar_minus_F4"]
    set: str = "spider_test"
    ci_lower_gt_pp: float = -2.0
    max_output_tokens_ratio_vs_F3: float = 0.3333
    max_p50_latency_ratio_vs_F4: float = 0.5


class H3GateConfig(_StrictModel):
    comparison: str = "Pstar_minus_F2"
    set: str = "bird_dev"
    ci_lower_gt_pp: float = -2.0


class H4GateConfig(_StrictModel):
    max_drop_pp: float = 2.0
    score: str = "mean_of_mmlu_pro_and_ifeval_prompt_strict"


class H5GateConfig(_StrictModel):
    min_dev_gain_pp: float = 1.0


class GatesConfig(_StrictModel):
    parity: ParityGateConfig = ParityGateConfig()
    H1: H1GateConfig = H1GateConfig()
    H2: H2GateConfig = H2GateConfig()
    H3: H3GateConfig = H3GateConfig()
    H4: H4GateConfig = H4GateConfig()
    H5: H5GateConfig = H5GateConfig()


class DiskConfig(_StrictModel):
    min_free_gib_after_writes: float = 8.0


class Params(_StrictModel):
    seed: int = 42
    models: ModelsConfig
    runtime: RuntimeConfig
    data: DataConfig
    prompt: PromptConfig = PromptConfig()
    sql_eval: SqlEvalConfig = SqlEvalConfig()
    baselines: BaselinesConfig
    lora: LoraConfig
    dpo: DpoConfig = DpoConfig()
    forgetting: ForgettingConfig = ForgettingConfig()
    serve_bench: ServeBenchConfig = ServeBenchConfig()
    cost: CostConfig = CostConfig()
    intervals: IntervalsConfig = IntervalsConfig()
    gates: GatesConfig = GatesConfig()
    compute_cuts: list[str] = []
    disk: DiskConfig = DiskConfig()


def load_params(path: Path) -> Params:
    """Load and strictly validate ``params.yaml``."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Expected mapping in {path}")
    return Params.model_validate(raw)
