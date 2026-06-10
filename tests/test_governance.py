"""Governance tests use non-medical placeholder records only."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from calmdxbench.authoring import (
    validate_agent_workflow,
    validate_provenance_human_clearance,
)
from calmdxbench.external_sources import (
    EXTERNAL_CACHE_RECORD_LIMIT,
    select_local_research_records,
    validate_external_cache_path,
)
from calmdxbench.schema import (
    AccessClass,
    AgentAuthoringRecord,
    AgentWorkflowRole,
    ArtifactAccessPolicy,
    AuthoringInputClass,
    CopyrightLicense,
    ExternalSourceId,
    ExternalSourceManifest,
    HumanProvenanceDecision,
    ProvenanceRecommendation,
    ProvenanceReviewRecord,
    ReleaseStatus,
)


ROOT = Path(__file__).resolve().parents[1]


def agent_record(
    role: AgentWorkflowRole,
    *,
    record_id: str,
    execution_id: str,
) -> AgentAuthoringRecord:
    inputs = {
        AgentWorkflowRole.SOURCE_ANALYST: {
            AuthoringInputClass.BENCHMARK_SPEC,
            AuthoringInputClass.EXTERNAL_SOURCE_ROWS,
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
    }[role]
    return AgentAuthoringRecord(
        record_id=record_id,
        role=role,
        model_id="placeholder-model",
        prompt_hash=f"prompt-{record_id}",
        accessible_inputs=inputs,
        execution_id=execution_id,
        human_supervisor_id="human-supervisor",
        authorization_id="authoring-authorization",
        output_artifact_hash=f"output-{record_id}",
        source_blind_declaration=(
            "Only the sanitized pattern card was available."
            if role is AgentWorkflowRole.CASE_AUTHOR
            else None
        ),
    )


def test_restricted_artifacts_cannot_claim_mit() -> None:
    with pytest.raises(ValidationError, match="cannot claim the MIT"):
        ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.SCORER_ONLY,
            release_status=ReleaseStatus.ACTIVE_HIDDEN,
        )


def test_agent_roles_are_isolated_and_use_distinct_executions() -> None:
    records = [
        agent_record(
            AgentWorkflowRole.SOURCE_ANALYST,
            record_id="source",
            execution_id="execution-source",
        ),
        agent_record(
            AgentWorkflowRole.CASE_AUTHOR,
            record_id="author",
            execution_id="execution-author",
        ),
        agent_record(
            AgentWorkflowRole.PROVENANCE_REVIEWER,
            record_id="provenance",
            execution_id="execution-provenance",
        ),
    ]
    validate_agent_workflow(records)

    duplicate_execution = records[2].model_copy(
        update={"execution_id": "execution-author"}
    )
    with pytest.raises(ValueError, match="distinct executions"):
        validate_agent_workflow([records[0], records[1], duplicate_execution])

    with pytest.raises(ValidationError, match="case_author cannot access"):
        AgentAuthoringRecord(
            record_id="unsafe-author",
            role=AgentWorkflowRole.CASE_AUTHOR,
            model_id="placeholder-model",
            prompt_hash="placeholder-prompt-hash",
            accessible_inputs={AuthoringInputClass.EXTERNAL_SOURCE_ROWS},
            execution_id="execution-unsafe",
            human_supervisor_id="human-supervisor",
            authorization_id="authoring-authorization",
            output_artifact_hash="placeholder-output-hash",
            source_blind_declaration="This declaration is contradicted by inputs.",
        )


def test_provenance_agent_cannot_supply_binding_clearance() -> None:
    records = [
        agent_record(
            AgentWorkflowRole.SOURCE_ANALYST,
            record_id="source",
            execution_id="execution-source",
        ),
        agent_record(
            AgentWorkflowRole.CASE_AUTHOR,
            record_id="author",
            execution_id="execution-author",
        ),
        agent_record(
            AgentWorkflowRole.PROVENANCE_REVIEWER,
            record_id="provenance",
            execution_id="execution-provenance",
        ),
    ]
    pending = ProvenanceReviewRecord(
        review_id="review-1",
        candidate_id="placeholder-candidate",
        provenance_agent_record_id="provenance",
        recommendation=ProvenanceRecommendation.RECOMMEND_CLEAR,
    )
    with pytest.raises(ValueError, match="human provenance clearance"):
        validate_provenance_human_clearance(pending, records)

    cleared = pending.model_copy(
        update={
            "human_reviewer_id": "human-provenance-reviewer",
            "human_decision": HumanProvenanceDecision.CLEARED,
            "human_rationale": "Placeholder human clearance rationale.",
        }
    )
    validate_provenance_human_clearance(cleared, records)

    self_approved = cleared.model_copy(
        update={"human_reviewer_id": "provenance"}
    )
    with pytest.raises(ValueError, match="cannot provide human clearance"):
        validate_provenance_human_clearance(self_approved, records)


def test_external_source_cap_and_cache_boundary() -> None:
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".cache/calmdxbench/external/" in gitignore

    manifest = ExternalSourceManifest(
        source_id=ExternalSourceId.CARES_18K,
        canonical_url="https://example.invalid/source",
        pinned_revision="placeholder-revision",
        reported_license="MIT",
        license_evidence_url="https://example.invalid/license",
        allowed_files=["placeholder.jsonl"],
    )
    assert manifest.record_limit == EXTERNAL_CACHE_RECORD_LIMIT

    with pytest.raises(ValidationError):
        ExternalSourceManifest.model_validate(
            {**manifest.model_dump(mode="json"), "record_limit": 101}
        )

    mentalchat = ExternalSourceManifest(
        source_id=ExternalSourceId.MENTALCHAT16K_SYNTHETIC,
        canonical_url="https://example.invalid/mentalchat",
        pinned_revision="placeholder-revision",
        reported_license="MIT",
        license_evidence_url="https://example.invalid/mentalchat-license",
        allowed_files=["Synthetic_Data_10K.csv"],
        excluded_files=["Interview_Data_6K.csv"],
    )
    assert mentalchat.source_id is ExternalSourceId.MENTALCHAT16K_SYNTHETIC
    with pytest.raises(ValidationError, match="interview-derived"):
        ExternalSourceManifest.model_validate(
            {
                **mentalchat.model_dump(mode="json"),
                "allowed_files": ["Interview_Data_6K.csv"],
            }
        )

    records = [{"id": index} for index in range(150)]
    selected = select_local_research_records(records, seed="placeholder")
    assert len(selected) == EXTERNAL_CACHE_RECORD_LIMIT
    assert selected == select_local_research_records(records, seed="placeholder")

    allowed = ROOT / ".cache" / "calmdxbench" / "external" / "source.jsonl"
    assert validate_external_cache_path(allowed, root=ROOT) == allowed.resolve()
    with pytest.raises(ValueError, match="must remain under"):
        validate_external_cache_path(ROOT / "examples" / "source.jsonl", root=ROOT)
