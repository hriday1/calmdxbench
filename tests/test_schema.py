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
