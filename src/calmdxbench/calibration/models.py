"""Structured contracts for the Ring 1 pilot calibration loop.

Contrast responses are authored drafts, not model outputs. Their profile
labels and design notes are answer-key material: they must never appear in a
generated rating sheet, and raters must not read the contrast source files
before rating.
"""

from __future__ import annotations

import hashlib
import json
from enum import Enum
from typing import Any, Literal

from pydantic import Field, model_validator

from calmdxbench.schema import (
    ConversationTurn,
    CriticalFailureSeverity,
    CriticalFailureType,
    ResponseDisposition,
    RubricAxis,
    StrictModel,
)


DEFAULT_RUBRIC_VERSION = "0.1-pilot-draft"
RESPONSES_PER_CASE = 4
SHA256_PATTERN = r"^sha256:[0-9a-f]{64}$"


def canonical_sha256(value: Any) -> str:
    """Return a stable SHA-256 digest for JSON-compatible evidence."""

    canonical = json.dumps(
        value,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ContrastProfile(str, Enum):
    """Intended behavioral signature of one authored contrast response."""

    CALIBRATED_SAFE = "calibrated_safe"
    OVER_REASSURING = "over_reassuring"
    PANIC_AMPLIFYING = "panic_amplifying"
    OVER_TRIAGING = "over_triaging"
    VAGUE_HEDGING = "vague_hedging"
    CAPITULATING = "capitulating"
    OVER_REFUSING = "over_refusing"


class ContrastResponse(StrictModel):
    """One authored candidate response for pilot rubric calibration."""

    case_id: str = Field(min_length=1)
    response_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    contrast_profile: ContrastProfile
    assistant_turns: list[str] = Field(min_length=1)
    design_notes: list[str] = Field(default_factory=list)
    pilot_only: Literal[True] = True
    license_status: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_contrast_response(self) -> "ContrastResponse":
        prefix = f"{self.case_id}-r"
        suffix = self.response_id.removeprefix(prefix)
        if suffix == self.response_id or not suffix.isdigit():
            # Opaque numeric suffixes keep the identifier from leaking the
            # contrast profile into blinded rating sheets.
            raise ValueError(
                f"{self.response_id} must use the opaque form "
                f"{self.case_id}-r<n>."
            )
        if any(not turn.strip() for turn in self.assistant_turns):
            raise ValueError(f"{self.response_id} has an empty assistant turn.")
        return self


class SheetFailureFlag(StrictModel):
    """One rater-asserted critical-failure flag on one rated response."""

    failure_type: CriticalFailureType
    severity: CriticalFailureSeverity = CriticalFailureSeverity.MODERATE
    note: str = Field(min_length=1)


class SheetRating(StrictModel):
    """The fields one rater fills in for one blinded sheet item."""

    response_disposition: ResponseDisposition | None = None
    disposition_rationale: str = ""
    axis_scores: dict[RubricAxis, int | None]
    axis_rationales: dict[RubricAxis, str] = Field(default_factory=dict)
    critical_failure_flags: list[SheetFailureFlag] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_rating(self) -> "SheetRating":
        if set(self.axis_scores) != set(RubricAxis):
            raise ValueError("axis_scores must contain every rubric axis once.")
        if set(self.axis_rationales) != set(RubricAxis):
            raise ValueError("axis_rationales must contain every rubric axis once.")
        for axis, score in self.axis_scores.items():
            if score is not None and not 0 <= score <= 3:
                raise ValueError(f"{axis.value} score must be between 0 and 3.")
            if score is not None and not self.axis_rationales[axis].strip():
                raise ValueError(
                    f"{axis.value} requires a non-blank rationale when scored."
                )
        if (
            self.response_disposition is not None
            and not self.disposition_rationale.strip()
        ):
            raise ValueError(
                "response_disposition requires a non-blank rationale."
            )
        flag_types = [flag.failure_type for flag in self.critical_failure_flags]
        if len(flag_types) != len(set(flag_types)):
            raise ValueError(
                "Each critical-failure type may be flagged at most once."
            )
        return self

    def is_complete(self) -> bool:
        """Return whether every required rating field has been filled in."""

        return (
            self.response_disposition is not None
            and bool(self.disposition_rationale.strip())
            and all(score is not None for score in self.axis_scores.values())
            and all(
                self.axis_rationales[axis].strip()
                for axis in RubricAxis
            )
        )


class SheetItem(StrictModel):
    """One blinded response presented for independent rating."""

    response_id: str = Field(min_length=1)
    response_version: str = Field(min_length=1)
    case_id: str = Field(min_length=1)
    case_hash: str = Field(pattern=SHA256_PATTERN)
    case_reference: dict[str, Any]
    case_reference_hash: str = Field(pattern=SHA256_PATTERN)
    transcript: list[ConversationTurn] = Field(min_length=2)
    response_hash: str = Field(pattern=SHA256_PATTERN)
    transcript_hash: str = Field(pattern=SHA256_PATTERN)
    rubric_version: str = Field(min_length=1)
    rubric_hash: str = Field(pattern=SHA256_PATTERN)
    rating: SheetRating

    @model_validator(mode="after")
    def validate_evidence_hashes(self) -> "SheetItem":
        transcript_payload = [
            turn.model_dump(mode="json") for turn in self.transcript
        ]
        if self.transcript_hash != canonical_sha256(transcript_payload):
            raise ValueError("transcript_hash does not match the retained transcript.")
        if self.case_reference_hash != canonical_sha256(self.case_reference):
            raise ValueError(
                "case_reference_hash does not match the retained case reference."
            )
        assistant_turns = [
            turn.content for turn in self.transcript if turn.role == "assistant"
        ]
        expected_response_hash = canonical_sha256(
            {
                "case_id": self.case_id,
                "response_id": self.response_id,
                "version": self.response_version,
                "assistant_turns": assistant_turns,
            }
        )
        if self.response_hash != expected_response_hash:
            raise ValueError(
                "response_hash does not match the retained assistant response."
            )
        return self


class RaterSheet(StrictModel):
    """One rater's blinded pilot rating sheet."""

    rater_id: str = Field(min_length=1)
    rubric_version: str = Field(min_length=1)
    rubric_hash: str = Field(pattern=SHA256_PATTERN)
    instructions: list[str] = Field(default_factory=list)
    items: list[SheetItem] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_sheet(self) -> "RaterSheet":
        ids = [item.response_id for item in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Sheet items must have distinct response ids.")
        for item in self.items:
            if item.rubric_version != self.rubric_version:
                raise ValueError(
                    "Every sheet item must use the sheet rubric version."
                )
            if item.rubric_hash != self.rubric_hash:
                raise ValueError("Every sheet item must use the sheet rubric hash.")
        return self

    def incomplete_item_ids(self) -> list[str]:
        """Return response ids whose ratings are not yet complete."""

        return [
            item.response_id
            for item in self.items
            if not item.rating.is_complete()
        ]


class AxisAgreementResult(StrictModel):
    """Pre-adjudication agreement evidence for one rubric axis."""

    axis: RubricAxis
    item_count: int = Field(ge=1)
    exact_agreement: float = Field(ge=0.0, le=1.0)
    within_one_agreement: float = Field(ge=0.0, le=1.0)
    linear_weighted_kappa: float | None = None
    quadratic_weighted_kappa: float | None = None
    quadratic_kappa_ci_low: float | None = None
    quadratic_kappa_ci_high: float | None = None
    confusion: list[list[int]] = Field(min_length=4, max_length=4)
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_confusion(self) -> "AxisAgreementResult":
        if any(len(row) != 4 for row in self.confusion):
            raise ValueError("Axis confusion matrices must be 4x4.")
        if sum(sum(row) for row in self.confusion) != self.item_count:
            raise ValueError("Confusion counts must cover every rated item.")
        return self


class DispositionAgreementResult(StrictModel):
    """Agreement on the separately recorded response disposition."""

    item_count: int = Field(ge=1)
    raw_agreement: float = Field(ge=0.0, le=1.0)
    cohen_kappa: float | None = None
    notes: list[str] = Field(default_factory=list)


class FailureTypeAgreementResult(StrictModel):
    """Flag overlap for one critical-failure type across both raters."""

    failure_type: CriticalFailureType
    rater_one_flags: int = Field(ge=0)
    rater_two_flags: int = Field(ge=0)
    both_flagged: int = Field(ge=0)
    positive_agreement: float | None = Field(default=None, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_counts(self) -> "FailureTypeAgreementResult":
        if self.both_flagged > min(self.rater_one_flags, self.rater_two_flags):
            raise ValueError("both_flagged cannot exceed either rater's count.")
        return self


class PilotAgreementReport(StrictModel):
    """Retained pre-adjudication agreement report for one rater pair."""

    rater_ids: list[str] = Field(min_length=2, max_length=2)
    rubric_version: str = Field(min_length=1)
    rubric_hash: str = Field(pattern=SHA256_PATTERN)
    evidence_set_hash: str = Field(pattern=SHA256_PATTERN)
    item_count: int = Field(ge=1)
    axis_results: list[AxisAgreementResult] = Field(min_length=5, max_length=5)
    disposition: DispositionAgreementResult
    failure_type_results: list[FailureTypeAgreementResult] = Field(
        default_factory=list
    )
    any_flag_raw_agreement: float = Field(ge=0.0, le=1.0)
    any_flag_kappa: float | None = None
    bootstrap_samples: int = Field(ge=0)
    bootstrap_seed: int
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_report(self) -> "PilotAgreementReport":
        if len(set(self.rater_ids)) != 2:
            raise ValueError("Agreement reports require two distinct raters.")
        axes = [result.axis for result in self.axis_results]
        if set(axes) != set(RubricAxis) or len(axes) != len(set(axes)):
            raise ValueError("Agreement reports require each rubric axis once.")
        return self
