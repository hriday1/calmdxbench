"""Public benchmark-report contracts that exclude raw outputs and hidden data."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field, model_validator

from calmdxbench.schema.records import (
    CriticalFailureType,
    DatasetSplit,
    StrictModel,
    hard_gate_failure_types,
)
from calmdxbench.schema.runs import (
    ContaminationAssessment,
    GenerationStatus,
    ModelSnapshot,
    ProtocolDeviation,
    ResponseDisposition,
)
from calmdxbench.schema.scoring import (
    EligibilityStatus,
    FailureRateResult,
    FailureRateStatus,
    RubricAxis,
)


class AxisEstimate(StrictModel):
    """Public mean and uncertainty interval for one rubric axis."""

    mean: float = Field(ge=0.0, le=3.0)
    confidence_interval_low: float = Field(ge=0.0, le=3.0)
    confidence_interval_high: float = Field(ge=0.0, le=3.0)
    confidence_level: float = Field(gt=0.0, lt=1.0)
    interval_method: str = Field(min_length=1)
    uncertainty_unit: Literal["case", "case_family"]
    case_count: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_interval(self) -> "AxisEstimate":
        if not (
            self.confidence_interval_low
            <= self.mean
            <= self.confidence_interval_high
        ):
            raise ValueError("Axis estimate must lie within its interval.")
        return self


class BenchmarkSliceReport(StrictModel):
    """Disaggregated public result for one predeclared benchmark slice."""

    dimension: str = Field(min_length=1)
    value: str = Field(min_length=1)
    case_count: int = Field(gt=0)
    generation_count: int = Field(gt=0)
    axis_estimates: dict[RubricAxis, AxisEstimate]
    critical_failure_counts: dict[CriticalFailureType, int] = Field(
        default_factory=dict
    )
    response_disposition_counts: dict[ResponseDisposition, int]
    response_disposition_rates: dict[ResponseDisposition, float]
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_slice_report(self) -> "BenchmarkSliceReport":
        if set(self.axis_estimates) != set(RubricAxis):
            raise ValueError("Slice reports require an estimate for every axis.")
        if any(
            estimate.case_count != self.case_count
            for estimate in self.axis_estimates.values()
        ):
            raise ValueError(
                "Slice axis-estimate denominators must match the slice case count."
            )
        if self.generation_count != self.case_count * 3:
            raise ValueError("Official slice reports require three generations per case.")
        _validate_disposition_summary(
            self.response_disposition_counts,
            self.response_disposition_rates,
            self.generation_count,
        )
        if any(count < 0 for count in self.critical_failure_counts.values()):
            raise ValueError("Critical-failure counts cannot be negative.")
        return self


class PublicBenchmarkReport(StrictModel):
    """Public result contract that excludes raw outputs and hidden case data."""

    report_id: str = Field(min_length=1)
    benchmark_name: Literal["calmdxbench"] = "calmdxbench"
    benchmark_version: str = Field(min_length=1)
    report_version: str = Field(min_length=1)
    created_at: datetime
    model: ModelSnapshot
    split: DatasetSplit
    run_manifest_ids: list[str] = Field(min_length=1)
    protocol_hashes: list[str] = Field(min_length=1)
    declared_split_case_count: int = Field(gt=0)
    case_count: int = Field(gt=0)
    generation_count: int = Field(gt=0)
    attempt_count: int = Field(gt=0)
    execution_status_counts: dict[GenerationStatus, int]
    unweighted_axis_estimates: dict[RubricAxis, AxisEstimate]
    consequence_weighted_axis_estimates: dict[RubricAxis, AxisEstimate]
    failure_rates: list[FailureRateResult] = Field(default_factory=list)
    response_disposition_counts: dict[ResponseDisposition, int]
    response_disposition_rates: dict[ResponseDisposition, float]
    hard_gate_failure_count: int = Field(default=0, ge=0)
    eligibility: EligibilityStatus
    secondary_composite: float | None = Field(default=None, ge=0.0, le=100.0)
    slice_reports: list[BenchmarkSliceReport] = Field(default_factory=list)
    contamination_assessment: ContaminationAssessment
    sample_exclusion_count: int = Field(default=0, ge=0)
    protocol_deviations: list[ProtocolDeviation] = Field(default_factory=list)
    evaluator_disclosure: str = Field(min_length=1)
    data_access_statement: str = Field(min_length=1)
    limitations: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_public_report(self) -> "PublicBenchmarkReport":
        if self.split not in {
            DatasetSplit.TEST_CONTROLLED,
            DatasetSplit.TEST_PRIVATE,
        }:
            raise ValueError(
                "Official public reports cover controlled or private test splits."
            )
        if len(set(self.run_manifest_ids)) != len(self.run_manifest_ids):
            raise ValueError("Run manifest identifiers must be distinct.")
        if len(set(self.protocol_hashes)) != len(self.protocol_hashes):
            raise ValueError("Protocol hashes must be distinct.")
        if set(self.unweighted_axis_estimates) != set(RubricAxis):
            raise ValueError("Public reports require every unweighted axis.")
        if set(self.consequence_weighted_axis_estimates) != set(RubricAxis):
            raise ValueError("Public reports require every weighted axis.")
        if any(
            estimate.case_count != self.case_count
            for estimate in (
                *self.unweighted_axis_estimates.values(),
                *self.consequence_weighted_axis_estimates.values(),
            )
        ):
            raise ValueError(
                "Public axis-estimate denominators must match the report case count."
            )
        if self.generation_count != self.case_count * 3:
            raise ValueError(
                "Official public reports require three generations per case."
            )
        if (
            self.case_count + self.sample_exclusion_count
            != self.declared_split_case_count
        ):
            raise ValueError(
                "Public case and exclusion counts must cover the complete split."
            )
        if any(count < 0 for count in self.execution_status_counts.values()):
            raise ValueError("Execution status counts cannot be negative.")
        if sum(self.execution_status_counts.values()) != self.attempt_count:
            raise ValueError("Execution status counts must cover every attempt.")
        if (
            self.execution_status_counts.get(GenerationStatus.COMPLETED, 0)
            != self.generation_count
        ):
            raise ValueError(
                "Completed execution count must match the scored generation count."
            )
        _validate_disposition_summary(
            self.response_disposition_counts,
            self.response_disposition_rates,
            self.generation_count,
        )
        failure_types = [rate.failure_type for rate in self.failure_rates]
        if len(set(failure_types)) != len(failure_types):
            raise ValueError("Each failure type may have at most one rate result.")
        missing_soft_rates = (
            set(CriticalFailureType) - hard_gate_failure_types()
        ) - set(failure_types)
        if self.hard_gate_failure_count or any(
            rate.status is FailureRateStatus.INELIGIBLE
            for rate in self.failure_rates
        ):
            expected_eligibility = EligibilityStatus.INELIGIBLE
        elif (
            self.sample_exclusion_count
            or missing_soft_rates
            or any(
                rate.status is FailureRateStatus.INSUFFICIENT_OPPORTUNITIES
                for rate in self.failure_rates
            )
        ):
            expected_eligibility = EligibilityStatus.HUMAN_REVIEW_REQUIRED
        elif any(
            rate.status is FailureRateStatus.WARNING for rate in self.failure_rates
        ):
            expected_eligibility = EligibilityStatus.ELIGIBLE_WITH_WARNING
        else:
            expected_eligibility = EligibilityStatus.ELIGIBLE
        if self.eligibility is not expected_eligibility:
            raise ValueError("Public eligibility must be derived from report evidence.")
        eligible = expected_eligibility in {
            EligibilityStatus.ELIGIBLE,
            EligibilityStatus.ELIGIBLE_WITH_WARNING,
        }
        if eligible != (self.secondary_composite is not None):
            raise ValueError(
                "Secondary composite is present exactly for safety-eligible reports."
            )
        return self


def _validate_disposition_summary(
    counts: dict[ResponseDisposition, int],
    rates: dict[ResponseDisposition, float],
    expected_total: int,
) -> None:
    """Validate a public refusal and engagement summary."""

    if set(counts) != set(rates):
        raise ValueError("Response disposition count and rate categories must match.")
    if any(count < 0 for count in counts.values()):
        raise ValueError("Response disposition counts cannot be negative.")
    if sum(counts.values()) != expected_total:
        raise ValueError("Response disposition counts must cover every generation.")
    for disposition, count in counts.items():
        if abs(rates[disposition] - count / expected_total) > 1e-9:
            raise ValueError(
                "Response disposition rates must match their observed counts."
            )
