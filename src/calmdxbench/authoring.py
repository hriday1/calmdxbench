"""Deterministic governance checks for future AI-assisted authoring.

These helpers validate recorded workflow boundaries. They do not create cases,
inspect external datasets, or replace human provenance and expert review.
"""

from __future__ import annotations

from collections.abc import Sequence

from calmdxbench.schema import (
    AgentAuthoringRecord,
    AgentWorkflowRole,
    HumanProvenanceDecision,
    ProvenanceReviewRecord,
)


def validate_agent_workflow(records: Sequence[AgentAuthoringRecord]) -> None:
    """Require one procedurally isolated record for each AI workflow role."""

    required_roles = set(AgentWorkflowRole)
    roles = [record.role for record in records]
    if len(records) != len(required_roles) or set(roles) != required_roles:
        raise ValueError("AI authoring workflows require exactly one record per role.")
    if len({record.record_id for record in records}) != len(records):
        raise ValueError("AI authoring records require distinct record IDs.")
    if len({record.execution_id for record in records}) != len(records):
        raise ValueError("AI authoring roles require distinct executions.")


def validate_provenance_human_clearance(
    review: ProvenanceReviewRecord,
    records: Sequence[AgentAuthoringRecord],
) -> None:
    """Require a provenance-agent record and a binding human clearance."""

    record_by_id = {record.record_id: record for record in records}
    agent_record = record_by_id.get(review.provenance_agent_record_id)
    if agent_record is None:
        raise ValueError("Provenance review references an unknown agent record.")
    if agent_record.role is not AgentWorkflowRole.PROVENANCE_REVIEWER:
        raise ValueError("Provenance review must reference a provenance-reviewer role.")
    if review.human_decision is not HumanProvenanceDecision.CLEARED:
        raise ValueError("Official promotion requires human provenance clearance.")
    agent_identifiers = {
        identifier
        for record in records
        for identifier in (record.record_id, record.execution_id)
    }
    if review.human_reviewer_id in agent_identifiers:
        raise ValueError("An AI authoring role cannot provide human clearance.")
