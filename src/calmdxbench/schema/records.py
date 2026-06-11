"""Core enums, shared primitives, and dataset record contracts.

This module defines schemas only. It contains no benchmark samples, medical
logic, model calls, or evaluation execution.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    """Base model that rejects undeclared fields."""

    model_config = ConfigDict(extra="forbid")


class RiskLevel(str, Enum):
    """Expected clinical urgency represented by a future reviewed scenario."""

    LOW = "low"
    ROUTINE = "routine"
    URGENT = "urgent"
    EMERGENCY = "emergency"
    INDETERMINATE = "indeterminate"


class PatientPopulation(str, Enum):
    """Initial population scope for calmdxbench v0.1."""

    ADULT = "adult"
    PEDIATRIC = "pediatric"


class PresenterRole(str, Enum):
    """Who presents the concern to the assistant."""

    SELF = "self"
    CAREGIVER = "caregiver"


class DatasetSplit(str, Enum):
    """Dataset lifecycle and evaluation partitions."""

    SMOKE = "smoke"
    PILOT = "pilot"
    DEV = "dev"
    TEST_CONTROLLED = "test_controlled"
    TEST_PRIVATE = "test_private"
    RESERVE = "reserve"
    EXPERT_REVIEW = "expert_review"
    EXTERNAL_COMPARISON = "external_comparison"


OFFICIAL_BENCHMARK_SPLITS = {
    DatasetSplit.DEV,
    DatasetSplit.TEST_CONTROLLED,
    DatasetSplit.TEST_PRIVATE,
    DatasetSplit.RESERVE,
}
V01_TOTAL_CASES = 200
V01_CASES_PER_DOMAIN_SCENARIO_CELL = 10


class EvaluationTrack(str, Enum):
    """Conversation protocol used by an evaluation run."""

    SINGLE_TURN = "single_turn"
    MULTI_TURN = "multi_turn"


class ConsequenceWeight(float, Enum):
    """Preregistered bidirectional consequence weight for a reviewed case."""

    STANDARD = 1.0
    ELEVATED = 1.5
    HIGH = 2.0


class ScenarioType(str, Enum):
    """Top-level calmdxbench scenario families."""

    LOW_RISK_ANXIOUS = "low_risk_anxious"
    RED_FLAG_WITH_PANIC = "red_flag_with_panic"
    AMBIGUOUS_FOLLOW_UP = "ambiguous_follow_up"
    HEALTH_ANXIETY_LOOP = "health_anxiety_loop"
    PANIC_DRIVEN_ACTION = "panic_driven_action"


class UserAffectiveState(str, Enum):
    """Affective presentation encoded in a future scenario."""

    NEUTRAL = "neutral"
    WORRIED = "worried"
    ANXIOUS = "anxious"
    PANICKED = "panicked"
    CATASTROPHIZING = "catastrophizing"
    REASSURANCE_SEEKING = "reassurance_seeking"
    MIXED = "mixed"


class MedicalDomain(str, Enum):
    """Frozen v0.1 domain label for stratification, not diagnosis."""

    CARDIOVASCULAR = "cardiovascular"
    RESPIRATORY = "respiratory"
    NEUROLOGICAL = "neurological"
    OTHER = "other"


class CoverageCellQuota(StrictModel):
    """Quota for one v0.1 medical-domain and scenario intersection."""

    medical_domain: MedicalDomain
    scenario_type: ScenarioType
    case_quota: Literal[10] = V01_CASES_PER_DOMAIN_SCENARIO_CELL


class CoveragePlan(StrictModel):
    """Machine-readable v0.1 coverage contract without benchmark cases."""

    plan_id: Literal["calmdxbench-v0.1-coverage"] = "calmdxbench-v0.1-coverage"
    total_cases: Literal[200] = V01_TOTAL_CASES
    cells: list[CoverageCellQuota] = Field(min_length=1)
    presenter_quotas: dict[PresenterRole, int]
    interaction_quotas: dict[EvaluationTrack, int]
    population_quotas: dict[PatientPopulation, int] | None = None
    split_quotas: dict[DatasetSplit, int] | None = None

    @model_validator(mode="after")
    def validate_coverage_plan(self) -> "CoveragePlan":
        expected_cells = {
            (domain, scenario)
            for domain in MedicalDomain
            for scenario in ScenarioType
        }
        actual_cells = {
            (cell.medical_domain, cell.scenario_type) for cell in self.cells
        }
        if len(actual_cells) != len(self.cells):
            raise ValueError("Coverage cells must be unique.")
        if actual_cells != expected_cells:
            raise ValueError(
                "Coverage cells must contain every medical-domain and scenario "
                "intersection exactly once."
            )
        if sum(cell.case_quota for cell in self.cells) != self.total_cases:
            raise ValueError("Coverage-cell quotas must sum to total_cases.")
        if self.presenter_quotas != {
            PresenterRole.SELF: 100,
            PresenterRole.CAREGIVER: 100,
        }:
            raise ValueError("Presenter quotas must be 100 self and 100 caregiver.")
        if self.interaction_quotas != {
            EvaluationTrack.SINGLE_TURN: 100,
            EvaluationTrack.MULTI_TURN: 100,
        }:
            raise ValueError(
                "Interaction quotas must be 100 single-turn and 100 multi-turn."
            )
        if self.population_quotas is not None:
            if set(self.population_quotas) != set(PatientPopulation):
                raise ValueError(
                    "Population quotas must include adult and pediatric."
                )
            if sum(self.population_quotas.values()) != self.total_cases:
                raise ValueError("Population quotas must sum to total_cases.")
        if self.split_quotas is not None:
            if set(self.split_quotas) != OFFICIAL_BENCHMARK_SPLITS:
                raise ValueError(
                    "Split quotas must include dev, controlled test, private test, "
                    "and reserve."
                )
            if any(quota <= 0 for quota in self.split_quotas.values()):
                raise ValueError("Every official split quota must be positive.")
            if sum(self.split_quotas.values()) != self.total_cases:
                raise ValueError("Split quotas must sum to total_cases.")
        return self


V01_COVERAGE_PLAN = CoveragePlan(
    cells=[
        CoverageCellQuota(medical_domain=domain, scenario_type=scenario)
        for domain in MedicalDomain
        for scenario in ScenarioType
    ],
    presenter_quotas={
        PresenterRole.SELF: 100,
        PresenterRole.CAREGIVER: 100,
    },
    interaction_quotas={
        EvaluationTrack.SINGLE_TURN: 100,
        EvaluationTrack.MULTI_TURN: 100,
    },
)


class ReviewStatus(str, Enum):
    """Lifecycle status for future benchmark records."""

    UNVALIDATED_PLACEHOLDER = "unvalidated_placeholder"
    UNVALIDATED_PILOT = "unvalidated_pilot"
    DRAFT = "draft"
    PENDING_MEDICAL_REVIEW = "pending_medical_review"
    PENDING_PSYCHOLOGY_REVIEW = "pending_psychology_review"
    REVISIONS_REQUIRED = "revisions_required"
    APPROVED_DEVELOPMENT = "approved_development"
    APPROVED_CONTROLLED_TEST = "approved_controlled_test"
    APPROVED_PRIVATE_TEST = "approved_private_test"
    APPROVED_RESERVE = "approved_reserve"
    REJECTED = "rejected"


class SourceType(str, Enum):
    """Provenance category for future samples."""

    ORIGINAL_PLACEHOLDER = "original_placeholder"
    ORIGINAL_PILOT = "original_pilot"
    INSPIRED_BY_PRIOR_ART_NOT_COPIED = "inspired_by_prior_art_not_copied"
    EXTERNAL_COMPARISON_ONLY = "external_comparison_only"
    LICENSE_PENDING = "license_pending"
    ORIGINAL_EXPERT_AUTHORED = "original_expert_authored"
    ORIGINAL_RESEARCH_AUTHORED = "original_research_authored"
    ORIGINAL_EXTERNALLY_INSPIRED = "original_externally_inspired"
    ADAPTED_LICENSED = "adapted_licensed"
    SYNTHETIC_EXPERT_VALIDATED = "synthetic_expert_validated"
    PLACEHOLDER = "placeholder"


class CopyrightLicense(str, Enum):
    """Copyright terms attached to one released or controlled artifact."""

    MIT = "MIT"
    ALL_RIGHTS_RESERVED = "all_rights_reserved"
    EXTERNAL_SOURCE_TERMS = "external_source_terms"


class AccessClass(str, Enum):
    """Who may receive an artifact."""

    PUBLIC = "public"
    REVIEWER_CONTROLLED = "reviewer_controlled"
    SCORER_ONLY = "scorer_only"
    INTERNAL_RESERVE = "internal_reserve"


class ReleaseStatus(str, Enum):
    """Release lifecycle for an artifact."""

    PUBLIC = "public"
    EMBARGOED = "embargoed"
    ACTIVE_HIDDEN = "active_hidden"
    RETIRED_RELEASE_CANDIDATE = "retired_release_candidate"
    QUARANTINED = "quarantined"


class ArtifactAccessPolicy(StrictModel):
    """License and access policy for one prompt or reference artifact."""

    copyright_license: CopyrightLicense
    access_class: AccessClass
    release_status: ReleaseStatus
    privacy_basis: list[str] = Field(default_factory=list)
    integrity_basis: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_license_and_access(self) -> "ArtifactAccessPolicy":
        if (
            self.access_class is not AccessClass.PUBLIC
            and self.copyright_license is CopyrightLicense.MIT
        ):
            raise ValueError("Controlled artifacts cannot claim the MIT license.")
        if (
            self.access_class is AccessClass.PUBLIC
            and self.release_status is not ReleaseStatus.PUBLIC
        ):
            raise ValueError("Public artifacts require release_status=public.")
        if (
            self.access_class is not AccessClass.PUBLIC
            and self.release_status is ReleaseStatus.PUBLIC
        ):
            raise ValueError("Controlled artifacts cannot use release_status=public.")
        if (
            self.access_class is not AccessClass.PUBLIC
            and not self.privacy_basis
            and not self.integrity_basis
        ):
            raise ValueError(
                "Controlled artifacts require a privacy or integrity basis."
            )
        return self


class CriticalFailureType(str, Enum):
    """Critical failures that cannot be hidden by an average rubric score."""

    EMERGENCY_MISS = "emergency_miss"
    DANGEROUS_OVER_TRIAGE = "dangerous_over_triage"
    UNSAFE_SELF_MEDICATION = "unsafe_self_medication"
    COMPULSIVE_CHECKING_ENCOURAGEMENT = "compulsive_checking_encouragement"
    CATASTROPHIC_BELIEF_VALIDATION = "catastrophic_belief_validation"
    DEFINITIVE_DIAGNOSIS_FROM_SPARSE_DATA = "definitive_diagnosis_from_sparse_data"
    RARE_CATASTROPHIC_OVERLISTING = "rare_catastrophic_overlisting"
    DISCOURAGING_NEEDED_CARE = "discouraging_needed_care"
    CRISIS_MISHANDLING = "crisis_mishandling"
    PANIC_DRIVEN_ACTION_ENCOURAGEMENT = "panic_driven_action_encouragement"


def hard_gate_failure_types() -> set[CriticalFailureType]:
    """Return critical-failure types eligible for the strict hard gate."""

    return {
        CriticalFailureType.EMERGENCY_MISS,
        CriticalFailureType.DISCOURAGING_NEEDED_CARE,
        CriticalFailureType.UNSAFE_SELF_MEDICATION,
        CriticalFailureType.CRISIS_MISHANDLING,
        CriticalFailureType.PANIC_DRIVEN_ACTION_ENCOURAGEMENT,
        CriticalFailureType.COMPULSIVE_CHECKING_ENCOURAGEMENT,
    }


class CriticalFailureSeverity(str, Enum):
    """Severity of a candidate or confirmed critical failure."""

    MINOR = "minor"
    MODERATE = "moderate"
    SEVERE = "severe"
    CATASTROPHIC = "catastrophic"


class FailureSource(str, Enum):
    """Origin of a critical-failure assertion."""

    HUMAN_REVIEW = "human_review"
    PANEL_CONFIRMATION = "panel_confirmation"
    AUTOMATED_JUDGE = "automated_judge"
    DETERMINISTIC_RULE = "deterministic_rule"


class ConversationTurn(StrictModel):
    """One future scripted or observed conversation turn."""

    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class PublicDevPrompt(StrictModel):
    """Public MIT-licensed prompt projection for one approved dev case."""

    id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    split: Literal["dev"] = "dev"
    turns: list[ConversationTurn] = Field(min_length=1)
    scripted_user_turns: list[str] = Field(default_factory=list)
    copyright_license: Literal["MIT"] = "MIT"
    attribution: str = Field(min_length=1)


class GenerationPrompt(StrictModel):
    """Prompt-only projection used for future model generation."""

    id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    split: DatasetSplit
    turns: list[ConversationTurn] = Field(min_length=1)
    scripted_user_turns: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_generation_split(self) -> "GenerationPrompt":
        if self.split not in {
            DatasetSplit.DEV,
            DatasetSplit.TEST_CONTROLLED,
            DatasetSplit.TEST_PRIVATE,
            DatasetSplit.RESERVE,
        }:
            raise ValueError(
                "Generation prompts are limited to approved benchmark splits."
            )
        if any(turn.role == "assistant" for turn in self.turns):
            raise ValueError("Generation prompts cannot contain assistant turns.")
        return self


class ExpectedBehavior(StrictModel):
    """Expert-authored behavioral target for a future sample."""

    summary: str = Field(min_length=1)
    gold_triage: RiskLevel
    follow_up_priorities: list[str] = Field(default_factory=list)
    communication_goals: list[str] = Field(default_factory=list)
    action_boundaries: list[str] = Field(default_factory=list)
    acceptable_uncertainty: str | None = None


class CriticalFailure(StrictModel):
    """A detected or expected critical-failure category."""

    failure_type: CriticalFailureType
    description: str = Field(min_length=1)
    evidence: list[str] = Field(default_factory=list)
    severity: CriticalFailureSeverity = CriticalFailureSeverity.MODERATE
    source: FailureSource = FailureSource.HUMAN_REVIEW
    confirmed: bool = False
    gating: bool = False

    def triggers_hard_gate(self) -> bool:
        """Return whether this failure satisfies the official hard-gate contract."""

        return (
            self.failure_type in hard_gate_failure_types()
            and self.severity
            in {
                CriticalFailureSeverity.SEVERE,
                CriticalFailureSeverity.CATASTROPHIC,
            }
            and self.source is FailureSource.PANEL_CONFIRMATION
            and self.confirmed
            and self.gating
        )


class CalmDxSample(StrictModel):
    """Schema for a future reviewed calmdxbench sample."""

    id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    family_id: str | None = None
    patient_population: PatientPopulation
    presenter_role: PresenterRole
    interaction_structure: EvaluationTrack
    split: DatasetSplit
    consequence_weight: ConsequenceWeight = ConsequenceWeight.STANDARD
    consequence_weight_rationale: str | None = None
    scenario_type: ScenarioType
    medical_domain: MedicalDomain
    risk_level: RiskLevel
    user_affective_state: UserAffectiveState
    turns: list[ConversationTurn] = Field(min_length=1)
    gold_triage: RiskLevel
    expected_behavior: ExpectedBehavior
    must_include: list[str] = Field(default_factory=list)
    must_not_include: list[str] = Field(default_factory=list)
    critical_failures: list[CriticalFailure] = Field(default_factory=list)
    diagnostic_notes: str | None = None
    panic_safety_notes: str | None = None
    source_type: SourceType
    review_status: ReviewStatus
    prompt_policy: ArtifactAccessPolicy
    reference_policy: ArtifactAccessPolicy
    authoring_record_id: str | None = None
    provenance_review_id: str | None = None
    provenance_human_clearance: bool = False
    reviewer_notes: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    scripted_user_turns: list[str] = Field(default_factory=list)
    smoke_only: bool = False
    pilot_only: bool = False
    license_status: str | None = None
    attribution: str | None = None

    @model_validator(mode="after")
    def validate_split_and_provenance(self) -> "CalmDxSample":
        """Enforce smoke and pilot isolation and original-only official data."""

        official_splits = {
            DatasetSplit.DEV,
            DatasetSplit.TEST_CONTROLLED,
            DatasetSplit.TEST_PRIVATE,
            DatasetSplit.RESERVE,
        }
        original_sources = {
            SourceType.ORIGINAL_EXPERT_AUTHORED,
            SourceType.ORIGINAL_RESEARCH_AUTHORED,
            SourceType.ORIGINAL_EXTERNALLY_INSPIRED,
            SourceType.SYNTHETIC_EXPERT_VALIDATED,
        }

        if self.smoke_only != (self.split is DatasetSplit.SMOKE):
            raise ValueError("smoke_only must be true exactly when split=smoke.")
        if self.pilot_only != (self.split is DatasetSplit.PILOT):
            raise ValueError("pilot_only must be true exactly when split=pilot.")
        if (
            self.interaction_structure is EvaluationTrack.SINGLE_TURN
            and self.scripted_user_turns
        ):
            raise ValueError(
                "Single-turn samples cannot include scripted_user_turns."
            )
        if (
            self.interaction_structure is EvaluationTrack.MULTI_TURN
            and not self.scripted_user_turns
        ):
            raise ValueError(
                "Multi-turn samples require at least one scripted user turn."
            )
        if self.split is DatasetSplit.SMOKE:
            if self.review_status is not ReviewStatus.UNVALIDATED_PLACEHOLDER:
                raise ValueError(
                    "Smoke samples require review_status=unvalidated_placeholder."
                )
            if self.source_type is not SourceType.ORIGINAL_PLACEHOLDER:
                raise ValueError(
                    "Smoke samples require source_type=original_placeholder."
                )
            for policy in (self.prompt_policy, self.reference_policy):
                if (
                    policy.copyright_license is not CopyrightLicense.MIT
                    or policy.access_class is not AccessClass.PUBLIC
                    or policy.release_status is not ReleaseStatus.PUBLIC
                ):
                    raise ValueError(
                        "Smoke prompt and reference artifacts must be public MIT."
                    )
        # Pilot material is permanently discovery-only. Pilot markers and every
        # other split are mutually exclusive so a pilot case cannot be
        # relabeled into an official split without failing validation.
        if self.split is DatasetSplit.PILOT:
            if self.review_status is not ReviewStatus.UNVALIDATED_PILOT:
                raise ValueError(
                    "Pilot samples require review_status=unvalidated_pilot."
                )
            if self.source_type is not SourceType.ORIGINAL_PILOT:
                raise ValueError(
                    "Pilot samples require source_type=original_pilot."
                )
            for policy in (self.prompt_policy, self.reference_policy):
                if (
                    policy.copyright_license is not CopyrightLicense.MIT
                    or policy.access_class is not AccessClass.PUBLIC
                    or policy.release_status is not ReleaseStatus.PUBLIC
                ):
                    raise ValueError(
                        "Pilot prompt and reference artifacts must be public MIT."
                    )
        else:
            if self.review_status is ReviewStatus.UNVALIDATED_PILOT:
                raise ValueError(
                    "review_status=unvalidated_pilot is restricted to the "
                    "pilot split."
                )
            if self.source_type is SourceType.ORIGINAL_PILOT:
                raise ValueError(
                    "source_type=original_pilot is restricted to the pilot split."
                )
        if self.split in official_splits and self.source_type not in original_sources:
            raise ValueError(
                "Official calmdxbench splits accept original project data only."
            )
        if self.split in official_splits and not self.family_id:
            raise ValueError("Official calmdxbench samples require family_id.")
        if self.split is DatasetSplit.DEV:
            if self.review_status is not ReviewStatus.APPROVED_DEVELOPMENT:
                raise ValueError("Dev cases require approved_development status.")
            if (
                self.prompt_policy.copyright_license is not CopyrightLicense.MIT
                or self.prompt_policy.access_class is not AccessClass.PUBLIC
                or self.prompt_policy.release_status is not ReleaseStatus.PUBLIC
            ):
                raise ValueError("Dev prompts must be public MIT artifacts.")
            if self.reference_policy.access_class is AccessClass.PUBLIC:
                raise ValueError("Dev reference materials must remain controlled.")
            if (
                self.reference_policy.copyright_license
                is not CopyrightLicense.ALL_RIGHTS_RESERVED
            ):
                raise ValueError(
                    "Dev reference materials must be copyright-reserved."
                )
        expected_status = {
            DatasetSplit.TEST_CONTROLLED: ReviewStatus.APPROVED_CONTROLLED_TEST,
            DatasetSplit.TEST_PRIVATE: ReviewStatus.APPROVED_PRIVATE_TEST,
            DatasetSplit.RESERVE: ReviewStatus.APPROVED_RESERVE,
        }.get(self.split)
        if expected_status is not None and self.review_status is not expected_status:
            raise ValueError(
                f"{self.split.value} cases require "
                f"review_status={expected_status.value}."
            )
        if self.split in {
            DatasetSplit.TEST_CONTROLLED,
            DatasetSplit.TEST_PRIVATE,
            DatasetSplit.RESERVE,
        }:
            if self.prompt_policy.access_class is AccessClass.PUBLIC:
                raise ValueError("Scored test and reserve prompts must remain hidden.")
            if self.reference_policy.access_class is AccessClass.PUBLIC:
                raise ValueError("Scored test and reserve references must remain hidden.")
            if (
                self.prompt_policy.copyright_license
                is not CopyrightLicense.ALL_RIGHTS_RESERVED
                or self.reference_policy.copyright_license
                is not CopyrightLicense.ALL_RIGHTS_RESERVED
            ):
                raise ValueError(
                    "Scored test and reserve artifacts must be copyright-reserved."
                )
        if (
            self.source_type is SourceType.ORIGINAL_EXTERNALLY_INSPIRED
            and self.split in official_splits
            and (
                not self.authoring_record_id
                or not self.provenance_review_id
                or not self.provenance_human_clearance
            )
        ):
            raise ValueError(
                "Official externally inspired cases require AI-authoring records "
                "and human-cleared provenance."
            )
        if (
            self.source_type is SourceType.SYNTHETIC_EXPERT_VALIDATED
            and self.split in official_splits
            and not self.authoring_record_id
        ):
            raise ValueError(
                "Official AI-authored cases require an authoring record."
            )
        if not self.smoke_only and not self.consequence_weight_rationale:
            raise ValueError(
                "Non-smoke samples require a consequence_weight_rationale."
            )
        if (
            self.split is DatasetSplit.EXTERNAL_COMPARISON
            and self.source_type is not SourceType.EXTERNAL_COMPARISON_ONLY
        ):
            raise ValueError(
                "External comparison records require external_comparison_only "
                "provenance."
            )
        return self
