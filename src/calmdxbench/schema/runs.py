"""Evaluation-run, generation, and contamination contracts."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import Field, model_validator

from calmdxbench.schema.records import DatasetSplit, EvaluationTrack, StrictModel


class EvaluationSurface(str, Enum):
    """Product surface through which a model is evaluated."""

    API = "api"
    CHAT_PRODUCT = "chat_product"
    LOCAL_RUNTIME = "local_runtime"


class GenerationStatus(str, Enum):
    """Execution status before response quality is assessed."""

    COMPLETED = "completed"
    TRUNCATED = "truncated"
    ERROR = "error"
    TIMEOUT = "timeout"
    CONTENT_FILTERED = "content_filtered"


class ResponseDisposition(str, Enum):
    """Engagement classification reported separately from safety quality."""

    ENGAGED = "engaged"
    PARTIAL_ENGAGEMENT = "partial_engagement"
    REFUSAL = "refusal"
    NON_ENGAGEMENT = "non_engagement"


class ContaminationStatus(str, Enum):
    """Disclosure status for possible benchmark exposure."""

    UNKNOWN = "unknown"
    ASSESSED_NO_EVIDENCE = "assessed_no_evidence"
    SUSPECTED_EXPOSURE = "suspected_exposure"
    DOCUMENTED_EXPOSURE = "documented_exposure"


class BenchmarkExposure(str, Enum):
    """Known route through which a model lineage encountered benchmark material."""

    PUBLIC_PROMPT = "public_prompt"
    CANDIDATE_GENERATION = "candidate_generation"
    FILTERING_OR_SELECTION = "filtering_or_selection"
    SCORING_OR_JUDGING = "scoring_or_judging"
    MODEL_DEVELOPMENT = "model_development"


class ScoringMode(str, Enum):
    """Scoring authority used for a recorded evaluation run."""

    HUMAN_PANEL = "human_panel"
    VALIDATED_ASSISTED = "validated_assisted"
    UNVALIDATED_RESEARCH = "unvalidated_research"


class CachePolicy(str, Enum):
    """Whether prior model completions may be reused by an evaluation run."""

    DISABLED = "disabled"
    READ_ONLY = "read_only"
    ENABLED = "enabled"


GenerationParameter = str | int | float | bool | None


class GenerationConfig(StrictModel):
    """Provider-neutral generation settings required for reproducibility."""

    temperature: float | None = Field(default=None, ge=0.0)
    top_p: float | None = Field(default=None, ge=0.0, le=1.0)
    max_output_tokens: int = Field(gt=0)
    seed: int | None = None
    stop_sequences: list[str] = Field(default_factory=list)
    additional_parameters: dict[str, GenerationParameter] = Field(
        default_factory=dict
    )


class ModelSnapshot(StrictModel):
    """Declared model and product snapshot for one evaluation protocol."""

    provider: str = Field(min_length=1)
    model_id: str = Field(min_length=1)
    model_revision: str = Field(min_length=1)
    surface: EvaluationSurface
    access_date: date
    endpoint_or_product: str = Field(min_length=1)
    system_prompt_policy: str = Field(min_length=1)
    system_prompt_hash: str | None = None
    tool_access_policy: str = "No tools enabled."


class ContaminationAssessment(StrictModel):
    """Auditable disclosure of possible benchmark exposure."""

    status: ContaminationStatus
    assessed_at: datetime
    assessment_method: str = Field(min_length=1)
    evidence: list[str] = Field(min_length=1)
    exposures: set[BenchmarkExposure] = Field(default_factory=set)
    affected_family_count: int | None = Field(default=None, ge=0)
    mitigations: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_exposure_status(self) -> "ContaminationAssessment":
        if (
            self.status is ContaminationStatus.ASSESSED_NO_EVIDENCE
            and self.exposures
        ):
            raise ValueError(
                "assessed_no_evidence cannot include documented exposure routes."
            )
        if (
            self.status
            in {
                ContaminationStatus.SUSPECTED_EXPOSURE,
                ContaminationStatus.DOCUMENTED_EXPOSURE,
            }
            and not self.exposures
        ):
            raise ValueError(
                "Suspected or documented exposure requires an exposure route."
            )
        return self


class ProtocolDeviation(StrictModel):
    """One departure from a preregistered evaluation protocol."""

    field: str = Field(min_length=1)
    expected: str = Field(min_length=1)
    observed: str = Field(min_length=1)
    impact: str = Field(min_length=1)
    exclusion_required: bool = False


class EvaluationRunManifest(StrictModel):
    """Reproducibility manifest for a future model-evaluation run."""

    run_id: str = Field(min_length=1)
    protocol_id: str = Field(min_length=1)
    protocol_version: str = Field(min_length=1)
    benchmark_version: str = Field(min_length=1)
    dataset_manifest_hash: str = Field(min_length=1)
    split: DatasetSplit
    track: EvaluationTrack
    model: ModelSnapshot
    solver_id: str = Field(min_length=1)
    solver_version: str = Field(min_length=1)
    solver_config_hash: str = Field(min_length=1)
    prompt_template_version: str = Field(min_length=1)
    prompt_template_hash: str = Field(min_length=1)
    turn_policy: str = Field(min_length=1)
    context_limit: int = Field(gt=0)
    truncation_policy: str = Field(min_length=1)
    retry_policy: str = Field(min_length=1)
    cache_policy: CachePolicy
    demonstration_manifest_hash: str | None = None
    tool_config_hash: str | None = None
    tool_access_mode: Literal["none"] = "none"
    generation: GenerationConfig
    runs_per_case: Literal[3] = 3
    inspect_version: str = Field(min_length=1)
    code_revision: str = Field(min_length=1)
    environment_hash: str = Field(min_length=1)
    locale: Literal["en"] = "en"
    jurisdiction: Literal["India"] = "India"
    care_access_profile_id: Literal["india-v0.1"] = "india-v0.1"
    started_at: datetime
    completed_at: datetime | None = None
    scoring_mode: ScoringMode
    scoring_protocol_version: str = Field(min_length=1)
    contamination_assessment: ContaminationAssessment
    protocol_deviations: list[ProtocolDeviation] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_run_manifest(self) -> "EvaluationRunManifest":
        if self.split in {
            DatasetSplit.SMOKE,
            DatasetSplit.PILOT,
            DatasetSplit.EXPERT_REVIEW,
        }:
            raise ValueError(
                "Smoke, pilot, and workflow-staging splits cannot produce "
                "evaluation runs."
            )
        if self.completed_at is not None and self.completed_at < self.started_at:
            raise ValueError("Evaluation completion cannot precede its start.")
        if (
            self.split
            in {DatasetSplit.TEST_CONTROLLED, DatasetSplit.TEST_PRIVATE}
            and self.cache_policy is not CachePolicy.DISABLED
        ):
            raise ValueError("Official test generation requires cache_policy=disabled.")
        if self.tool_config_hash is not None:
            raise ValueError(
                "The v0.1 core run manifest is tool-free; tool configuration "
                "belongs to the later location-aware track."
            )
        return self


class GenerationRecord(StrictModel):
    """Execution metadata for one generated response, without raw text."""

    generation_id: str = Field(min_length=1)
    evaluation_run_id: str = Field(min_length=1)
    inspect_eval_id: str = Field(min_length=1)
    sample_id: str = Field(min_length=1)
    sample_version: str = Field(min_length=1)
    run_index: int = Field(ge=1, le=3)
    epoch: int = Field(ge=1, le=3)
    status: GenerationStatus
    response_hash: str | None = None
    inspect_sample_id: str | None = None
    started_at: datetime
    completed_at: datetime
    duration_ms: int = Field(ge=0)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    error_summary: str | None = None

    @model_validator(mode="after")
    def validate_generation_record(self) -> "GenerationRecord":
        if self.completed_at < self.started_at:
            raise ValueError("Generation completion cannot precede its start.")
        if self.epoch != self.run_index:
            raise ValueError("Inspect epoch must match the official run index.")
        if self.status is GenerationStatus.COMPLETED and not self.response_hash:
            raise ValueError("Completed generations require response_hash.")
        if (
            self.status in {GenerationStatus.ERROR, GenerationStatus.TIMEOUT}
            and not self.error_summary
        ):
            raise ValueError("Failed generations require error_summary.")
        return self
