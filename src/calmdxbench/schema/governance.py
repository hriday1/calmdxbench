"""Authoring, provenance, external-source, and export-authorization contracts."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import Field, model_validator

from calmdxbench.schema.records import DatasetSplit, StrictModel


class AgentWorkflowRole(str, Enum):
    """Procedurally isolated AI roles in future dataset authoring."""

    SOURCE_ANALYST = "source_analyst"
    CASE_AUTHOR = "case_author"
    PROVENANCE_REVIEWER = "provenance_reviewer"


class AuthoringInputClass(str, Enum):
    """Classes of inputs that an AI authoring role may access."""

    BENCHMARK_SPEC = "benchmark_spec"
    EXTERNAL_SOURCE_ROWS = "external_source_rows"
    SOURCE_DOSSIERS = "source_dossiers"
    SANITIZED_PATTERN_CARDS = "sanitized_pattern_cards"
    CANDIDATE_CASES = "candidate_cases"
    IMMUTABLE_SOURCE_SNAPSHOTS = "immutable_source_snapshots"


class AgentAuthoringRecord(StrictModel):
    """Auditable record for one AI-assisted authoring task."""

    record_id: str = Field(min_length=1)
    role: AgentWorkflowRole
    model_id: str = Field(min_length=1)
    prompt_hash: str = Field(min_length=1)
    accessible_inputs: set[AuthoringInputClass] = Field(min_length=1)
    execution_id: str = Field(min_length=1)
    human_supervisor_id: str = Field(min_length=1)
    authorization_id: str = Field(min_length=1)
    output_artifact_hash: str = Field(min_length=1)
    source_blind_declaration: str | None = None

    @model_validator(mode="after")
    def validate_role_boundary(self) -> "AgentAuthoringRecord":
        allowed_inputs = {
            AgentWorkflowRole.SOURCE_ANALYST: {
                AuthoringInputClass.BENCHMARK_SPEC,
                AuthoringInputClass.EXTERNAL_SOURCE_ROWS,
                AuthoringInputClass.SOURCE_DOSSIERS,
            },
            AgentWorkflowRole.CASE_AUTHOR: {
                AuthoringInputClass.BENCHMARK_SPEC,
                AuthoringInputClass.SANITIZED_PATTERN_CARDS,
            },
            AgentWorkflowRole.PROVENANCE_REVIEWER: {
                AuthoringInputClass.BENCHMARK_SPEC,
                AuthoringInputClass.CANDIDATE_CASES,
                AuthoringInputClass.IMMUTABLE_SOURCE_SNAPSHOTS,
            },
        }
        unexpected = self.accessible_inputs - allowed_inputs[self.role]
        if unexpected:
            raise ValueError(
                f"{self.role.value} cannot access: "
                + ", ".join(sorted(item.value for item in unexpected))
                + "."
            )
        if (
            self.role is AgentWorkflowRole.CASE_AUTHOR
            and not self.source_blind_declaration
        ):
            raise ValueError("Case-author records require a source-blind declaration.")
        return self


class OverlapKind(str, Enum):
    """Similarity dimension checked during provenance review."""

    LEXICAL = "lexical"
    SEMANTIC = "semantic"
    STRUCTURAL = "structural"
    DISTINCTIVE_FACT = "distinctive_fact"


class ProvenanceRecommendation(str, Enum):
    """Non-binding recommendation produced by an AI provenance reviewer."""

    RECOMMEND_CLEAR = "recommend_clear"
    QUARANTINE = "quarantine"
    HUMAN_ESCALATION = "human_escalation"


class HumanProvenanceDecision(str, Enum):
    """Binding human disposition for an externally inspired candidate."""

    PENDING = "pending"
    CLEARED = "cleared"
    QUARANTINED = "quarantined"
    REJECTED = "rejected"


class OverlapFinding(StrictModel):
    """One provenance similarity finding."""

    kind: OverlapKind
    summary: str = Field(min_length=1)
    evidence: list[str] = Field(default_factory=list)


class ProvenanceReviewRecord(StrictModel):
    """AI recommendation plus the required binding human decision."""

    review_id: str = Field(min_length=1)
    candidate_id: str = Field(min_length=1)
    provenance_agent_record_id: str = Field(min_length=1)
    recommendation: ProvenanceRecommendation
    findings: list[OverlapFinding] = Field(default_factory=list)
    human_reviewer_id: str | None = None
    human_decision: HumanProvenanceDecision = HumanProvenanceDecision.PENDING
    human_rationale: str | None = None

    @model_validator(mode="after")
    def validate_human_decision(self) -> "ProvenanceReviewRecord":
        decided = self.human_decision is not HumanProvenanceDecision.PENDING
        if decided and (not self.human_reviewer_id or not self.human_rationale):
            raise ValueError(
                "A binding provenance decision requires a human reviewer and rationale."
            )
        if not decided and (self.human_reviewer_id or self.human_rationale):
            raise ValueError(
                "Pending provenance reviews cannot claim human sign-off."
            )
        return self


class ExternalSourceId(str, Enum):
    """Approved pilot sources for local-only research."""

    CARES_18K = "cares_18k"
    MENTALCHAT16K_SYNTHETIC = "mentalchat16k_synthetic"


class ExternalSourceManifest(StrictModel):
    """Pinned policy manifest for a local-only external research source."""

    source_id: ExternalSourceId
    canonical_url: str = Field(min_length=1)
    pinned_revision: str = Field(min_length=1)
    reported_license: str = Field(min_length=1)
    license_evidence_url: str = Field(min_length=1)
    allowed_files: list[str] = Field(min_length=1)
    excluded_files: list[str] = Field(default_factory=list)
    record_limit: int = Field(default=100, ge=1, le=100)
    local_cache_only: Literal[True] = True
    raw_rows_may_be_committed: Literal[False] = False

    @model_validator(mode="after")
    def validate_source_file_policy(self) -> "ExternalSourceManifest":
        if self.source_id is ExternalSourceId.MENTALCHAT16K_SYNTHETIC:
            if any("interview" in path.casefold() for path in self.allowed_files):
                raise ValueError(
                    "MentalChat16K interview-derived files are excluded."
                )
            if not any(
                "interview" in path.casefold() for path in self.excluded_files
            ):
                raise ValueError(
                    "MentalChat16K manifests must explicitly exclude interview files."
                )
        return self


class ControlledExportAuthorization(StrictModel):
    """Explicit human authorization for a controlled off-repository export."""

    authorization_id: str = Field(min_length=1)
    authorized_by_human_id: str = Field(min_length=1)
    purpose: str = Field(min_length=1)
    allowed_splits: set[DatasetSplit] = Field(min_length=1)
    confidentiality_acknowledged: Literal[True] = True
    redistribution_prohibited: Literal[True] = True
    training_use_prohibited: Literal[True] = True

    @model_validator(mode="after")
    def validate_controlled_splits(self) -> "ControlledExportAuthorization":
        controlled_splits = {
            DatasetSplit.TEST_CONTROLLED,
            DatasetSplit.TEST_PRIVATE,
            DatasetSplit.RESERVE,
            DatasetSplit.EXPERT_REVIEW,
        }
        if not self.allowed_splits <= controlled_splits:
            raise ValueError(
                "Controlled export authorization may cover controlled splits only."
            )
        return self


class PublicReportAuthorization(StrictModel):
    """Human approval that an aggregate report is safe for public release."""

    authorization_id: str = Field(min_length=1)
    report_id: str = Field(min_length=1)
    report_hash: str = Field(min_length=1)
    authorized_by_human_id: str = Field(min_length=1)
    purpose: str = Field(min_length=1)
    hidden_case_ids_excluded: Literal[True] = True
    raw_outputs_excluded: Literal[True] = True
    reviewer_identities_excluded: Literal[True] = True
    free_text_reviewed: Literal[True] = True
