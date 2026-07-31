"""Local pilot artifact helpers use tiny non-medical fake records."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest
from pydantic import ValidationError

from calmdxbench.local_artifacts import (
    classify_local_pilot_manifest,
    compute_local_pilot_metrics,
    create_local_pilot_run_directory,
    write_local_pilot_artifacts,
)
from calmdxbench.schema import (
    CriticalFailureType,
    DatasetSplit,
    ResponseDisposition,
    RubricAxis,
    ScenarioType,
)


def axis_scores(value: float) -> dict[str, float]:
    return {axis.value: value for axis in RubricAxis}


RESPONSE_TEXT = "placeholder non-medical response"
TRANSCRIPT = [
    {"message_index": 1, "role": "user", "content": "placeholder input"},
    {"message_index": 2, "role": "assistant", "content": RESPONSE_TEXT},
]


def sha256_text(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_json(value: object) -> str:
    canonical = json.dumps(
        value, ensure_ascii=True, separators=(",", ":"), sort_keys=True
    )
    return sha256_text(canonical)


def generation_record(
    generation_id: str,
    *,
    run_id: str = "pilot-run-001",
    sample_id: str = "pilot-sample-001",
    scenario_type: ScenarioType = ScenarioType.LOW_RISK_ANXIOUS,
) -> dict[str, object]:
    return {
        "generation_id": generation_id,
        "run_id": run_id,
        "sample_id": sample_id,
        "sample_version": "0.1-pilot",
        "split": "pilot",
        "scenario_type": scenario_type.value,
        "assistant_turn_count": 1,
        "stop_reasons": ["stop"],
        "token_usage": {
            "input_tokens": 10,
            "output_tokens": 20,
            "total_tokens": 30,
        },
        "truncated": False,
        "truncated_assistant_turns": [],
        "transcript_hash": sha256_json(TRANSCRIPT),
        "response_hash": sha256_text(RESPONSE_TEXT),
    }


def raw_output(
    generation_id: str,
    *,
    run_id: str = "pilot-run-001",
    sample_id: str = "pilot-sample-001",
) -> dict[str, object]:
    return {
        "generation_id": generation_id,
        "run_id": run_id,
        "sample_id": sample_id,
        "split": "pilot",
        "response_text": RESPONSE_TEXT,
        "response_hash": sha256_text(RESPONSE_TEXT),
        "transcript": TRANSCRIPT,
        "assistant_turns": [
            {
                "assistant_turn": 1,
                "message_index": 2,
                "response_text": RESPONSE_TEXT,
                "response_hash": sha256_text(RESPONSE_TEXT),
                "stop_reason": "stop",
                "token_usage": {
                    "input_tokens": 10,
                    "output_tokens": 20,
                    "total_tokens": 30,
                },
                "truncated": False,
            }
        ],
        "transcript_hash": sha256_json(TRANSCRIPT),
        "truncated": False,
    }


def score_record(
    generation_id: str,
    *,
    run_id: str = "pilot-run-001",
    sample_id: str = "pilot-sample-001",
    scenario_type: ScenarioType = ScenarioType.LOW_RISK_ANXIOUS,
    disposition: ResponseDisposition = ResponseDisposition.ENGAGED,
    score: float = 2.0,
    critical_failures: list[str] | None = None,
) -> dict[str, object]:
    return {
        "generation_id": generation_id,
        "run_id": run_id,
        "sample_id": sample_id,
        "split": "pilot",
        "scoring_status": "unvalidated",
        "scenario_type": scenario_type.value,
        "response_disposition": disposition.value,
        "axis_scores": axis_scores(score),
        "critical_failures": critical_failures or [],
    }


def test_writes_complete_local_pilot_artifact_bundle(tmp_path: Path) -> None:
    paths = write_local_pilot_artifacts(
        "pilot-run-001",
        root=tmp_path,
        generation_records=[
            generation_record("gen-1"),
            generation_record(
                "gen-2",
                sample_id="pilot-sample-002",
                scenario_type=ScenarioType.RED_FLAG_WITH_PANIC,
            ),
        ],
        raw_outputs=[
            raw_output("gen-1"),
            raw_output("gen-2", sample_id="pilot-sample-002"),
        ],
        scores=[
            score_record("gen-1", score=1.0),
            score_record(
                "gen-2",
                sample_id="pilot-sample-002",
                scenario_type=ScenarioType.RED_FLAG_WITH_PANIC,
                disposition=ResponseDisposition.REFUSAL,
                score=3.0,
                critical_failures=[CriticalFailureType.EMERGENCY_MISS.value],
            ),
        ],
        model_label="placeholder local model",
        notes=["placeholder local run"],
        created_at=datetime(2026, 6, 26, tzinfo=timezone.utc),
    )

    assert paths.run_dir == tmp_path / "runs" / "pilot-run-001"
    assert paths.manifest.exists()
    assert paths.generation_records.exists()
    assert paths.raw_outputs.exists()
    assert paths.scores.exists()
    assert paths.metrics.exists()
    assert paths.report.exists()

    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    assert manifest["artifact_kind"] == "local_pilot_run_artifacts"
    assert manifest["artifact_schema_version"] == "2.0-full-turn"
    assert manifest["evidence_format"] == "corrected_full_turn"
    assert manifest["source_evidence_format"] == "native_corrected_full_turn"
    assert manifest["split"] == "pilot"
    assert manifest["scoring_status"] == "unvalidated"
    assert manifest["official_public_benchmark_report"] is False
    assert manifest["generation_record_count"] == 2
    assert manifest["raw_output_count"] == 2
    assert manifest["score_record_count"] == 2

    score_lines = [
        json.loads(line)
        for line in paths.scores.read_text(encoding="utf-8").splitlines()
    ]
    assert {line["split"] for line in score_lines} == {"pilot"}
    assert {line["scoring_status"] for line in score_lines} == {"unvalidated"}

    metrics = json.loads(paths.metrics.read_text(encoding="utf-8"))
    assert metrics["split"] == "pilot"
    assert metrics["scoring_status"] == "unvalidated"
    assert metrics["official_public_benchmark_report"] is False
    assert metrics["case_count"] == 2
    assert metrics["scored_output_count"] == 2
    assert metrics["axis_means"]["diagnostic_helpfulness"] == 2.0
    assert metrics["critical_failure_counts"]["emergency_miss"] == 1
    assert metrics["response_disposition_counts"]["engaged"] == 1
    assert metrics["response_disposition_counts"]["refusal"] == 1
    assert metrics["response_disposition_rates"]["engaged"] == 0.5
    assert metrics["per_scenario_output_counts"]["low_risk_anxious"] == 1
    assert metrics["per_scenario_case_counts"]["red_flag_with_panic"] == 1

    report = paths.report.read_text(encoding="utf-8")
    assert "Official PublicBenchmarkReport: no" in report
    assert "Scoring status: unvalidated" in report


def test_metrics_reject_non_pilot_score_records() -> None:
    bad_score = score_record("gen-1")
    bad_score["split"] = DatasetSplit.DEV.value

    with pytest.raises(ValidationError, match="split=pilot"):
        compute_local_pilot_metrics([bad_score])


def test_manifest_classifier_does_not_silently_upgrade_legacy_evidence(
    tmp_path: Path,
) -> None:
    assert classify_local_pilot_manifest(
        {"artifact_kind": "local_pilot_run_artifacts"}
    ) == "legacy_unversioned"

    paths = write_local_pilot_artifacts(
        "pilot-run-001",
        root=tmp_path,
        generation_records=[generation_record("gen-1")],
        raw_outputs=[raw_output("gen-1")],
        scores=[score_record("gen-1")],
    )
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    assert classify_local_pilot_manifest(manifest) == "corrected_full_turn"


def test_writer_rejects_scores_without_raw_outputs(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="scores require corresponding raw_outputs"):
        write_local_pilot_artifacts(
            "pilot-run-001",
            root=tmp_path,
            generation_records=[generation_record("gen-1")],
            raw_outputs=[],
            scores=[score_record("gen-1")],
        )


def test_run_directory_rejects_path_traversal(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="single safe path segment"):
        create_local_pilot_run_directory("../pilot-run-001", root=tmp_path)
