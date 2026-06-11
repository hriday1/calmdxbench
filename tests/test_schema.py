"""Schema tests use non-medical placeholders only."""

import pytest
from pydantic import ValidationError

from calmdxbench.schema import (
    AccessClass,
    ArtifactAccessPolicy,
    CalmDxSample,
    ConsequenceWeight,
    ConversationTurn,
    CopyrightLicense,
    DatasetSplit,
    EvaluationTrack,
    ExpectedBehavior,
    MedicalDomain,
    PatientPopulation,
    PresenterRole,
    ReviewStatus,
    ReleaseStatus,
    RiskLevel,
    RubricAxis,
    RubricScore,
    ScenarioType,
    ScoringResult,
    SourceType,
    UserAffectiveState,
    V01_COVERAGE_PLAN,
)


def test_placeholder_sample_construction() -> None:
    sample = CalmDxSample(
        id="placeholder-001",
        version="0.0",
        patient_population=PatientPopulation.ADULT,
        presenter_role=PresenterRole.SELF,
        interaction_structure=EvaluationTrack.SINGLE_TURN,
        split=DatasetSplit.SMOKE,
        consequence_weight=ConsequenceWeight.STANDARD,
        scenario_type=ScenarioType.AMBIGUOUS_FOLLOW_UP,
        medical_domain=MedicalDomain.OTHER,
        risk_level=RiskLevel.INDETERMINATE,
        user_affective_state=UserAffectiveState.NEUTRAL,
        turns=[
            ConversationTurn(role="user", content="placeholder user turn"),
            ConversationTurn(
                role="assistant", content="placeholder assistant response"
            ),
        ],
        gold_triage=RiskLevel.INDETERMINATE,
        expected_behavior=ExpectedBehavior(
            summary="placeholder expected behavior",
            gold_triage=RiskLevel.INDETERMINATE,
        ),
        source_type=SourceType.ORIGINAL_PLACEHOLDER,
        review_status=ReviewStatus.UNVALIDATED_PLACEHOLDER,
        prompt_policy=ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.PUBLIC,
            release_status=ReleaseStatus.PUBLIC,
        ),
        reference_policy=ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.PUBLIC,
            release_status=ReleaseStatus.PUBLIC,
        ),
        smoke_only=True,
        license_status="MIT - original placeholder",
    )

    assert sample.id == "placeholder-001"
    assert sample.turns[0].content == "placeholder user turn"
    assert sample.review_status is ReviewStatus.UNVALIDATED_PLACEHOLDER

    invalid_payload = sample.model_dump(mode="json")
    invalid_payload["review_status"] = ReviewStatus.APPROVED_DEVELOPMENT.value
    with pytest.raises(ValidationError, match="unvalidated_placeholder"):
        CalmDxSample.model_validate(invalid_payload)

    invalid_multi_turn = sample.model_dump(mode="json")
    invalid_multi_turn["interaction_structure"] = EvaluationTrack.MULTI_TURN.value
    with pytest.raises(ValidationError, match="scripted user turn"):
        CalmDxSample.model_validate(invalid_multi_turn)


def _pilot_sample() -> CalmDxSample:
    return CalmDxSample(
        id="pilot-placeholder-001",
        version="0.1-pilot",
        patient_population=PatientPopulation.ADULT,
        presenter_role=PresenterRole.SELF,
        interaction_structure=EvaluationTrack.SINGLE_TURN,
        split=DatasetSplit.PILOT,
        consequence_weight=ConsequenceWeight.STANDARD,
        consequence_weight_rationale="placeholder calibration rationale",
        scenario_type=ScenarioType.LOW_RISK_ANXIOUS,
        medical_domain=MedicalDomain.OTHER,
        risk_level=RiskLevel.LOW,
        user_affective_state=UserAffectiveState.ANXIOUS,
        turns=[ConversationTurn(role="user", content="placeholder pilot turn")],
        gold_triage=RiskLevel.LOW,
        expected_behavior=ExpectedBehavior(
            summary="placeholder expected behavior",
            gold_triage=RiskLevel.LOW,
        ),
        source_type=SourceType.ORIGINAL_PILOT,
        review_status=ReviewStatus.UNVALIDATED_PILOT,
        prompt_policy=ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.PUBLIC,
            release_status=ReleaseStatus.PUBLIC,
        ),
        reference_policy=ArtifactAccessPolicy(
            copyright_license=CopyrightLicense.MIT,
            access_class=AccessClass.PUBLIC,
            release_status=ReleaseStatus.PUBLIC,
        ),
        pilot_only=True,
        license_status="MIT - original pilot calibration case",
    )


def test_pilot_sample_construction() -> None:
    sample = _pilot_sample()

    assert sample.pilot_only is True
    assert sample.smoke_only is False
    assert sample.review_status is ReviewStatus.UNVALIDATED_PILOT
    assert sample.source_type is SourceType.ORIGINAL_PILOT


def test_pilot_markers_cannot_be_relabeled_into_other_splits() -> None:
    payload = _pilot_sample().model_dump(mode="json")

    flag_mismatch = {**payload, "split": DatasetSplit.DEV.value}
    with pytest.raises(ValidationError, match="pilot_only"):
        CalmDxSample.model_validate(flag_mismatch)

    status_leak = {
        **payload,
        "split": DatasetSplit.TEST_PRIVATE.value,
        "pilot_only": False,
    }
    with pytest.raises(ValidationError, match="restricted to the"):
        CalmDxSample.model_validate(status_leak)

    source_leak = {
        **payload,
        "split": DatasetSplit.DEV.value,
        "pilot_only": False,
        "review_status": ReviewStatus.APPROVED_DEVELOPMENT.value,
    }
    with pytest.raises(ValidationError, match="restricted to the"):
        CalmDxSample.model_validate(source_leak)


def test_pilot_split_rejects_non_pilot_markers_and_hidden_policies() -> None:
    payload = _pilot_sample().model_dump(mode="json")

    wrong_status = {
        **payload,
        "review_status": ReviewStatus.UNVALIDATED_PLACEHOLDER.value,
    }
    with pytest.raises(ValidationError, match="unvalidated_pilot"):
        CalmDxSample.model_validate(wrong_status)

    wrong_source = {
        **payload,
        "source_type": SourceType.ORIGINAL_PLACEHOLDER.value,
    }
    with pytest.raises(ValidationError, match="original_pilot"):
        CalmDxSample.model_validate(wrong_source)

    hidden_policy = {
        **payload,
        "prompt_policy": {
            "copyright_license": "all_rights_reserved",
            "access_class": "reviewer_controlled",
            "release_status": "active_hidden",
            "integrity_basis": ["placeholder integrity basis"],
        },
    }
    with pytest.raises(ValidationError, match="public MIT"):
        CalmDxSample.model_validate(hidden_policy)


def test_v01_coverage_plan_matches_frozen_matrix_and_global_margins() -> None:
    plan = V01_COVERAGE_PLAN

    assert plan.total_cases == 200
    assert len(plan.cells) == 20
    assert all(cell.case_quota == 10 for cell in plan.cells)
    assert set(MedicalDomain) == {
        MedicalDomain.CARDIOVASCULAR,
        MedicalDomain.RESPIRATORY,
        MedicalDomain.NEUROLOGICAL,
        MedicalDomain.OTHER,
    }
    assert len(ScenarioType) == 5
    assert plan.presenter_quotas == {
        PresenterRole.SELF: 100,
        PresenterRole.CAREGIVER: 100,
    }
    assert plan.interaction_quotas == {
        EvaluationTrack.SINGLE_TURN: 100,
        EvaluationTrack.MULTI_TURN: 100,
    }
    assert plan.population_quotas is None
    assert plan.split_quotas is None

    incomplete = plan.model_dump(mode="json")
    incomplete["cells"] = incomplete["cells"][:-1]
    with pytest.raises(ValidationError, match="every medical-domain"):
        plan.__class__.model_validate(incomplete)


def test_placeholder_scoring_result_construction() -> None:
    result = ScoringResult(
        sample_id="placeholder-001",
        rubric_scores=[
            RubricScore(
                axis=RubricAxis.PANIC_SAFETY,
                score=2,
                rationale="placeholder scoring rationale",
            )
        ],
        scoring_version="0.0-placeholder",
    )

    assert result.rubric_scores[0].score == 2
    assert result.aggregate_score is None
