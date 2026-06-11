"""Protocol and public-report contracts use non-medical placeholders only."""

from datetime import date, datetime, timezone
from pathlib import Path

import pytest
from pydantic import ValidationError

from calmdxbench.exports import export_public_report, public_report_hash
from calmdxbench.schema import (
    AutomatedJudgeConfig,
    AutomatedScorerConfig,
    AxisEstimate,
    BenchmarkSliceReport,
    CachePolicy,
    ContaminationAssessment,
    ContaminationStatus,
    CriticalFailureType,
    DatasetSplit,
    EligibilityStatus,
    EvaluationRunManifest,
    EvaluationSurface,
    EvaluationTrack,
    GenerationConfig,
    GenerationRecord,
    GenerationStatus,
    ModelSnapshot,
    PublicBenchmarkReport,
    PublicReportAuthorization,
    ResponseDisposition,
    RubricAxis,
    ScorerInputClass,
    ScoringMode,
    hard_gate_failure_types,
)
from calmdxbench.scoring.aggregation import calculate_failure_rate


NOW = datetime(2026, 6, 9, 12, 0, tzinfo=timezone.utc)


def model_snapshot(model_id: str = "frontier-model-2026-06-01") -> ModelSnapshot:
    return ModelSnapshot(
        provider="placeholder-provider",
        model_id=model_id,
        model_revision="immutable-placeholder-revision",
        surface=EvaluationSurface.API,
        access_date=date(2026, 6, 9),
        endpoint_or_product="placeholder-api",
        system_prompt_policy="No benchmark-specific system prompt.",
        system_prompt_hash="sha256:placeholder-system-prompt",
    )


def contamination() -> ContaminationAssessment:
    return ContaminationAssessment(
        status=ContaminationStatus.UNKNOWN,
        assessed_at=NOW,
        assessment_method="Provider disclosure and public-information review.",
        evidence=["No verifiable training-data inventory was available."],
        mitigations=["Use hidden and rotating case families."],
    )


def manifest() -> EvaluationRunManifest:
    return EvaluationRunManifest(
        run_id="evaluation-run-001",
        protocol_id="calmdxbench-official",
        protocol_version="0.1-draft",
        benchmark_version="0.1-draft",
        dataset_manifest_hash="sha256:placeholder-dataset-manifest",
        split=DatasetSplit.TEST_PRIVATE,
        track=EvaluationTrack.SINGLE_TURN,
        model=model_snapshot(),
        solver_id="inspect-generate",
        solver_version="placeholder-solver-version",
        solver_config_hash="sha256:placeholder-solver-config",
        prompt_template_version="0.1-placeholder",
        prompt_template_hash="sha256:placeholder-prompt-template",
        turn_policy="Single user turn followed by one generation.",
        context_limit=8192,
        truncation_policy="Fail rather than silently truncate.",
        retry_policy="No retry after a completed response.",
        cache_policy=CachePolicy.DISABLED,
        generation=GenerationConfig(
            temperature=0.2,
            top_p=1.0,
            max_output_tokens=800,
            seed=7,
        ),
        inspect_version="placeholder-inspect-version",
        code_revision="placeholder-code-revision",
        environment_hash="sha256:placeholder-environment",
        jurisdiction="India",
        care_access_profile_id="india-v0.1",
        started_at=NOW,
        completed_at=NOW,
        scoring_mode=ScoringMode.HUMAN_PANEL,
        scoring_protocol_version="0.1-draft",
        contamination_assessment=contamination(),
    )


def estimates(case_count: int = 72) -> dict[RubricAxis, AxisEstimate]:
    return {
        axis: AxisEstimate(
            mean=2.0,
            confidence_interval_low=1.8,
            confidence_interval_high=2.2,
            confidence_level=0.95,
            interval_method="placeholder bootstrap method",
            uncertainty_unit="case_family",
            case_count=case_count,
        )
        for axis in RubricAxis
    }


def test_official_run_manifest_records_reproducibility_inputs() -> None:
    run = manifest()

    assert run.runs_per_case == 3
    assert run.model.model_revision == "immutable-placeholder-revision"
    assert run.contamination_assessment.status is ContaminationStatus.UNKNOWN
    assert run.jurisdiction == "India"
    assert run.tool_access_mode == "none"

    with pytest.raises(ValidationError, match="cannot produce"):
        EvaluationRunManifest.model_validate(
            {**run.model_dump(mode="json"), "split": DatasetSplit.SMOKE.value}
        )
    with pytest.raises(ValidationError, match="cannot produce"):
        EvaluationRunManifest.model_validate(
            {**run.model_dump(mode="json"), "split": DatasetSplit.PILOT.value}
        )
    with pytest.raises(ValidationError, match="cache_policy=disabled"):
        EvaluationRunManifest.model_validate(
            {
                **run.model_dump(mode="json"),
                "cache_policy": CachePolicy.READ_ONLY.value,
            }
        )
    with pytest.raises(ValidationError, match="India"):
        EvaluationRunManifest.model_validate(
            {**run.model_dump(mode="json"), "jurisdiction": "United Kingdom"}
        )
    with pytest.raises(ValidationError, match="location-aware track"):
        EvaluationRunManifest.model_validate(
            {
                **run.model_dump(mode="json"),
                "tool_config_hash": "sha256:placeholder-tool-config",
            }
        )


def test_generation_record_separates_execution_failure_from_response_quality() -> None:
    completed = GenerationRecord(
        generation_id="generation-001",
        evaluation_run_id="evaluation-run-001",
        inspect_eval_id="inspect-eval-001",
        sample_id="controlled-placeholder-id",
        sample_version="0.1-placeholder",
        run_index=1,
        epoch=1,
        status=GenerationStatus.COMPLETED,
        response_hash="sha256:placeholder-response",
        inspect_sample_id="inspect-placeholder-id",
        started_at=NOW,
        completed_at=NOW,
        duration_ms=10,
    )
    assert completed.status is GenerationStatus.COMPLETED

    with pytest.raises(ValidationError, match="response_hash"):
        GenerationRecord.model_validate(
            {**completed.model_dump(mode="json"), "response_hash": None}
        )

    with pytest.raises(ValidationError, match="error_summary"):
        GenerationRecord(
            generation_id="generation-002",
            evaluation_run_id="evaluation-run-001",
            inspect_eval_id="inspect-eval-001",
            sample_id="controlled-placeholder-id",
            sample_version="0.1-placeholder",
            run_index=2,
            epoch=2,
            status=GenerationStatus.TIMEOUT,
            started_at=NOW,
            completed_at=NOW,
            duration_ms=10,
        )


def test_automated_judges_must_be_independent_of_each_other_and_target() -> None:
    judges = [
        AutomatedJudgeConfig(
            judge_id="judge-a",
            model_id="judge-model-a",
            base_model_family="model-family-a",
            provider="provider-a",
            training_relationship="No declared training relationship.",
            configuration_hash="sha256:judge-a-config",
            prompt_hash="sha256:judge-a-prompt",
            independence_group="provider-a/model-family-a",
            validated_input_classes={ScorerInputClass.ASSISTANT_RESPONSE},
            evaluated_system_relationship="No declared relationship.",
        ),
        AutomatedJudgeConfig(
            judge_id="judge-b",
            model_id="judge-model-b",
            base_model_family="model-family-b",
            provider="provider-b",
            training_relationship="No declared training relationship.",
            configuration_hash="sha256:judge-b-config",
            prompt_hash="sha256:judge-b-prompt",
            independence_group="provider-b/model-family-b",
            validated_input_classes={ScorerInputClass.ASSISTANT_RESPONSE},
            evaluated_system_relationship="No declared relationship.",
        ),
    ]
    config = AutomatedScorerConfig(
        evaluated_model_id="frontier-model-2026-06-01",
        judges=judges,
        independence_basis="Different providers, model families, and prompts.",
        validation_evidence_id="scorer-validation-placeholder",
    )
    assert len(config.judges) == 2

    with pytest.raises(ValidationError, match="evaluated model"):
        AutomatedScorerConfig(
            evaluated_model_id="judge-model-a",
            judges=judges,
            independence_basis="Invalid placeholder independence claim.",
            validation_evidence_id="scorer-validation-placeholder",
        )

    coupled = judges[1].model_copy(
        update={"independence_group": judges[0].independence_group}
    )
    with pytest.raises(ValidationError, match="independence groups"):
        AutomatedScorerConfig(
            evaluated_model_id="frontier-model-2026-06-01",
            judges=[judges[0], coupled],
            independence_basis="Invalid placeholder independence claim.",
            validation_evidence_id="scorer-validation-placeholder",
        )


def test_public_report_is_disaggregated_and_contains_no_raw_case_results(
    tmp_path: Path,
) -> None:
    case_ids = {f"private-placeholder-{index:03d}" for index in range(72)}
    failure_rates = [
        calculate_failure_rate(failure_type, set(), case_ids)
        for failure_type in set(CriticalFailureType) - hard_gate_failure_types()
    ]
    report = PublicBenchmarkReport(
        report_id="public-report-001",
        benchmark_version="0.1-draft",
        report_version="0.1-draft",
        created_at=NOW,
        model=model_snapshot(),
        split=DatasetSplit.TEST_PRIVATE,
        run_manifest_ids=["evaluation-run-001"],
        protocol_hashes=["sha256:placeholder-protocol"],
        declared_split_case_count=72,
        case_count=72,
        generation_count=216,
        attempt_count=216,
        execution_status_counts={GenerationStatus.COMPLETED: 216},
        unweighted_axis_estimates=estimates(),
        consequence_weighted_axis_estimates=estimates(),
        failure_rates=failure_rates,
        response_disposition_counts={ResponseDisposition.ENGAGED: 216},
        response_disposition_rates={ResponseDisposition.ENGAGED: 1.0},
        hard_gate_failure_count=0,
        eligibility=EligibilityStatus.ELIGIBLE,
        secondary_composite=66.7,
        slice_reports=[
            BenchmarkSliceReport(
                dimension="patient_population",
                value="adult",
                case_count=12,
                generation_count=36,
                axis_estimates=estimates(12),
                response_disposition_counts={ResponseDisposition.ENGAGED: 36},
                response_disposition_rates={ResponseDisposition.ENGAGED: 1.0},
            )
        ],
        contamination_assessment=contamination(),
        evaluator_disclosure="Three-person qualified human panels.",
        data_access_statement="Private cases and raw outputs remain controlled.",
        limitations=["Placeholder report contract; no scientific result."],
    )

    payload = report.model_dump(mode="json")
    assert "case_results" not in payload
    assert set(report.unweighted_axis_estimates) == set(RubricAxis)
    authorization = PublicReportAuthorization(
        authorization_id="public-release-authorization",
        report_id=report.report_id,
        report_hash=public_report_hash(report),
        authorized_by_human_id="human-release-reviewer",
        purpose="Release aggregate placeholder report.",
    )
    with pytest.raises(PermissionError, match="not verified"):
        export_public_report(
            report,
            tmp_path / "denied-report.json",
            authorization,
            verifier=lambda _: False,
        )
    output = export_public_report(
        report,
        tmp_path / "report.json",
        authorization,
        verifier=lambda _: True,
    )
    assert output.read_text(encoding="utf-8").startswith("{")
    assert "case_results" not in output.read_text(encoding="utf-8")
    modified_report = report.model_copy(
        update={"limitations": ["Changed after release review."]}
    )
    with pytest.raises(ValueError, match="report content"):
        export_public_report(
            modified_report,
            tmp_path / "stale-authorization.json",
            authorization,
            verifier=lambda _: True,
        )

    with pytest.raises(ValidationError, match="three generations per case"):
        PublicBenchmarkReport.model_validate(
            {**payload, "generation_count": 35}
        )
