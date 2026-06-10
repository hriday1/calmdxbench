"""Export-boundary tests use non-medical placeholder records only."""

from __future__ import annotations

import json
import stat
from pathlib import Path

import pytest

from calmdxbench.exports import (
    export_controlled_records,
    export_public_dev_prompts,
    generation_prompt,
    public_dev_prompt,
)
from calmdxbench.schema import (
    AccessClass,
    ArtifactAccessPolicy,
    CalmDxSample,
    ConsequenceWeight,
    ControlledExportAuthorization,
    ConversationTurn,
    CopyrightLicense,
    DatasetSplit,
    EvaluationTrack,
    ExpectedBehavior,
    MedicalDomain,
    PatientPopulation,
    PresenterRole,
    ReleaseStatus,
    ReviewStatus,
    RiskLevel,
    ScenarioType,
    SourceType,
    UserAffectiveState,
)


ROOT = Path(__file__).resolve().parents[1]


def placeholder_sample(split: DatasetSplit) -> CalmDxSample:
    if split is DatasetSplit.DEV:
        status = ReviewStatus.APPROVED_DEVELOPMENT
        prompt_policy = ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.PUBLIC,
            release_status=ReleaseStatus.PUBLIC,
        )
    else:
        status = {
            DatasetSplit.TEST_CONTROLLED: ReviewStatus.APPROVED_CONTROLLED_TEST,
            DatasetSplit.TEST_PRIVATE: ReviewStatus.APPROVED_PRIVATE_TEST,
            DatasetSplit.RESERVE: ReviewStatus.APPROVED_RESERVE,
        }[split]
        prompt_policy = ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.ALL_RIGHTS_RESERVED,
            access_class=(
                AccessClass.INTERNAL_RESERVE
                if split is DatasetSplit.RESERVE
                else AccessClass.SCORER_ONLY
            ),
            release_status=ReleaseStatus.ACTIVE_HIDDEN,
            integrity_basis=["placeholder prompt-integrity basis"],
        )

    return CalmDxSample(
        id=f"placeholder-{split.value}",
        version="0.1-placeholder",
        family_id=f"family-{split.value}",
        patient_population=PatientPopulation.ADULT,
        presenter_role=PresenterRole.SELF,
        interaction_structure=EvaluationTrack.SINGLE_TURN,
        split=split,
        consequence_weight=ConsequenceWeight.STANDARD,
        consequence_weight_rationale="placeholder consequence rationale",
        scenario_type=ScenarioType.AMBIGUOUS_FOLLOW_UP,
        medical_domain=MedicalDomain.OTHER,
        risk_level=RiskLevel.INDETERMINATE,
        user_affective_state=UserAffectiveState.NEUTRAL,
        turns=[ConversationTurn(role="user", content="placeholder user turn")],
        gold_triage=RiskLevel.INDETERMINATE,
        expected_behavior=ExpectedBehavior(
            summary="placeholder controlled reference",
            gold_triage=RiskLevel.INDETERMINATE,
        ),
        must_include=["placeholder controlled requirement"],
        critical_failures=[],
        diagnostic_notes="placeholder controlled diagnostic note",
        source_type=SourceType.ORIGINAL_EXPERT_AUTHORED,
        review_status=status,
        prompt_policy=prompt_policy,
        reference_policy=ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.ALL_RIGHTS_RESERVED,
            access_class=(
                AccessClass.INTERNAL_RESERVE
                if split is DatasetSplit.RESERVE
                else AccessClass.REVIEWER_CONTROLLED
            ),
            release_status=ReleaseStatus.ACTIVE_HIDDEN,
            integrity_basis=["placeholder reference-integrity basis"],
        ),
        attribution="Created for a non-medical export test.",
    )


def test_public_export_is_prompt_only(tmp_path: Path) -> None:
    sample = placeholder_sample(DatasetSplit.DEV)
    projection = public_dev_prompt(sample)
    assert set(projection.model_dump()) == {
        "id",
        "version",
        "split",
        "turns",
        "scripted_user_turns",
        "copyright_license",
        "attribution",
    }

    release_samples = [
        sample.model_copy(
            update={
                "id": f"placeholder-dev-{index:02d}",
                "family_id": f"family-dev-{index:02d}",
            }
        )
        for index in range(2)
    ]
    output = export_public_dev_prompts(
        release_samples,
        tmp_path / "dev.jsonl",
        expected_count=2,
    )
    lines = output.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    payload = json.loads(lines[0])
    forbidden = {
        "gold_triage",
        "expected_behavior",
        "must_include",
        "must_not_include",
        "critical_failures",
        "diagnostic_notes",
        "panic_safety_notes",
        "reviewer_notes",
        "family_id",
    }
    assert not forbidden & set(payload)
    assert payload["copyright_license"] == "MIT"

    with pytest.raises(ValueError, match="Only dev"):
        public_dev_prompt(placeholder_sample(DatasetSplit.TEST_CONTROLLED))
    with pytest.raises(ValueError, match="exactly 2"):
        export_public_dev_prompts(
            [sample],
            tmp_path / "partial-dev.jsonl",
            expected_count=2,
        )


def test_generation_projection_excludes_hidden_reference_material() -> None:
    sample = placeholder_sample(DatasetSplit.TEST_PRIVATE)
    projection = generation_prompt(sample)

    assert set(projection.model_dump()) == {
        "id",
        "version",
        "split",
        "turns",
        "scripted_user_turns",
    }
    assert projection.split is DatasetSplit.TEST_PRIVATE
    serialized = projection.model_dump_json()
    assert "gold_triage" not in serialized
    assert "expected_behavior" not in serialized
    assert "diagnostic_notes" not in serialized


def test_controlled_export_requires_verified_scope_and_external_path(
    tmp_path: Path,
) -> None:
    sample = placeholder_sample(DatasetSplit.TEST_CONTROLLED)
    authorization = ControlledExportAuthorization(
        authorization_id="placeholder-authorization",
        authorized_by_human_id="human-authorizer",
        purpose="placeholder controlled review",
        allowed_splits={DatasetSplit.TEST_CONTROLLED},
    )

    with pytest.raises(PermissionError, match="not verified"):
        export_controlled_records(
            [sample],
            tmp_path / "denied.jsonl",
            authorization,
            verifier=lambda _: False,
            root=ROOT,
        )

    with pytest.raises(ValueError, match="inside the repository"):
        export_controlled_records(
            [sample],
            ROOT / "data" / "controlled.jsonl",
            authorization,
            verifier=lambda _: True,
            root=ROOT,
        )

    output = export_controlled_records(
        [sample],
        tmp_path / "approved.jsonl",
        authorization,
        verifier=lambda _: True,
        root=ROOT,
    )
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["gold_triage"] == "indeterminate"
    assert payload["reference_policy"]["access_class"] == "reviewer_controlled"
    assert stat.S_IMODE(output.stat().st_mode) == 0o600

    symlink_target = tmp_path / "symlink-target.jsonl"
    symlink_target.write_text("placeholder", encoding="utf-8")
    symlink_destination = tmp_path / "controlled-symlink.jsonl"
    symlink_destination.symlink_to(symlink_target)
    with pytest.raises(ValueError, match="symbolic link"):
        export_controlled_records(
            [sample],
            symlink_destination,
            authorization,
            verifier=lambda _: True,
            root=ROOT,
        )

    private_sample = placeholder_sample(DatasetSplit.TEST_PRIVATE)
    with pytest.raises(ValueError, match="does not permit"):
        export_controlled_records(
            [private_sample],
            tmp_path / "wrong-scope.jsonl",
            authorization,
            verifier=lambda _: True,
            root=ROOT,
        )


def test_old_public_test_split_is_rejected() -> None:
    with pytest.raises(ValueError):
        DatasetSplit("test_public")
