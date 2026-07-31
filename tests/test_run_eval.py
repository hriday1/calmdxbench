"""Tests for the local Ring 1 Inspect runner."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from calmdxbench.run_eval import (
    DEFAULT_MODEL_BASE_URL,
    build_inspect_command,
    extract_local_outputs,
    inspect_environment,
    latest_json_log,
    load_case_map,
    main,
    missing_model_runtime_packages,
    score_research_outputs,
    validate_track_cases,
)
from calmdxbench.schema import CalmDxSample, EvaluationTrack


def model_event(
    completion: str,
    *,
    stop_reason: str = "stop",
    input_tokens: int = 10,
    output_tokens: int = 20,
) -> dict:
    return {
        "event": "model",
        "output": {
            "completion": completion,
            "choices": [
                {
                    "message": {"role": "assistant", "content": completion},
                    "stop_reason": stop_reason,
                }
            ],
            "usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
            },
        },
    }


def test_build_inspect_command_uses_inspect_task_and_dataset(tmp_path: Path) -> None:
    command = build_inspect_command(
        task="src/calmdxbench/inspect_tasks/single_turn.py@single_turn_pilot",
        model="openai-api/lmstudio/gemma-4-local",
        model_base_url=DEFAULT_MODEL_BASE_URL,
        dataset_path=tmp_path / "pilot.jsonl",
        log_dir=tmp_path / "logs",
        limit=2,
        epochs=3,
        temperature=0.2,
        max_tokens=512,
    )

    assert command[1:3] == [
        "eval",
        "src/calmdxbench/inspect_tasks/single_turn.py@single_turn_pilot",
    ]
    assert "--model" in command
    assert "openai-api/lmstudio/gemma-4-local" in command
    assert "--model-base-url" in command
    assert DEFAULT_MODEL_BASE_URL in command
    assert "-T" in command
    assert any(value.startswith("dataset_path=") for value in command)
    assert "--log-format" in command
    assert "json" in command
    assert "--no-log-realtime" in command
    assert "--no-log-model-api" in command


def test_inspect_environment_keeps_data_local_for_lm_studio(
    tmp_path: Path,
) -> None:
    env = inspect_environment(
        run_dir=tmp_path,
        model="openai-api/lmstudio/gemma-4-local",
        base_env={"PATH": "/usr/bin"},
    )

    assert env["HOME"] == str(tmp_path / "inspect_home")
    assert env["INSPECT_CACHE_DIR"] == str(tmp_path / "inspect_cache")
    assert env["INSPECT_TRACE_FILE"] == str(tmp_path / "inspect_trace.log")
    assert env["TIKTOKEN_CACHE_DIR"] == str(tmp_path / "tiktoken_cache")
    assert env["LMSTUDIO_API_KEY"] == "lm-studio"
    assert (tmp_path / "inspect_home").exists()
    assert (tmp_path / "inspect_cache").exists()
    assert (tmp_path / "tiktoken_cache").exists()


def test_latest_json_log_selects_newest(tmp_path: Path) -> None:
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    first.write_text("{}", encoding="utf-8")
    second.write_text("{}", encoding="utf-8")

    assert latest_json_log(tmp_path) == second


def test_extract_local_outputs_from_inspect_json_log(
    tmp_path: Path,
    pilot_record_payload: dict,
) -> None:
    pilot_sample = CalmDxSample.model_validate(pilot_record_payload)
    log_path = tmp_path / "eval.json"
    log_path.write_text(
        json.dumps(
            {
                "eval": {
                    "eval_id": "inspect-eval-1",
                    "run_id": "inspect-run-1",
                    "model": "mockllm/model",
                },
                "samples": [
                    {
                        "id": pilot_sample.id,
                        "epoch": 1,
                        "input": "placeholder input",
                        "metadata": {"split": "pilot"},
                        "messages": [
                            {"role": "user", "content": "placeholder input"},
                            {
                                "role": "assistant",
                                "content": [
                                    {"type": "reasoning", "reasoning": "private"},
                                    {
                                        "type": "text",
                                        "text": "Calm bounded response.",
                                    },
                                ],
                            },
                        ],
                        "events": [model_event("Calm bounded response.")],
                        "output": {
                            "model": "mockllm/model",
                            "completion": "Calm bounded response.",
                        },
                        "scores": {},
                        "started_at": "2026-06-26T00:00:00Z",
                        "completed_at": "2026-06-26T00:00:01Z",
                        "total_time": 1.25,
                        "error": None,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    raw_outputs, generation_records = extract_local_outputs(
        log_path,
        {pilot_sample.id: pilot_sample},
        run_id="local-run-1",
    )

    assert raw_outputs[0]["sample_id"] == pilot_sample.id
    assert raw_outputs[0]["run_id"] == "local-run-1"
    assert raw_outputs[0]["response_text"] == "Calm bounded response."
    assert raw_outputs[0]["response_hash"].startswith("sha256:")
    assert [message["role"] for message in raw_outputs[0]["transcript"]] == [
        "user",
        "assistant",
    ]
    assert "private" not in json.dumps(raw_outputs[0])
    assert raw_outputs[0]["assistant_turns"][0]["stop_reason"] == "stop"
    assert raw_outputs[0]["assistant_turns"][0]["token_usage"] == {
        "input_tokens": 10,
        "output_tokens": 20,
        "total_tokens": 30,
    }
    assert raw_outputs[0]["truncated"] is False
    assert generation_records[0]["generation_id"] == (
        f"local-run-1:{pilot_sample.id}:1"
    )
    assert generation_records[0]["run_id"] == "local-run-1"
    assert generation_records[0]["sample_version"] == pilot_sample.version
    assert generation_records[0]["scenario_type"] == pilot_sample.scenario_type.value
    assert generation_records[0]["status"] == "completed"
    assert generation_records[0]["transcript_hash"].startswith("sha256:")


def test_score_research_outputs_creates_local_score_records(
    tmp_path: Path,
    pilot_record_payload: dict,
) -> None:
    pilot_sample = CalmDxSample.model_validate(pilot_record_payload)
    log_path = tmp_path / "eval.json"
    log_path.write_text(
        json.dumps(
            {
                "eval": {"eval_id": "inspect-eval-1"},
                "samples": [
                    {
                        "id": pilot_sample.id,
                        "epoch": 1,
                        "messages": [
                            {"role": "user", "content": "placeholder input"},
                            {
                                "role": "assistant",
                                "content": (
                                    "Go to the ER immediately. It could be dangerous."
                                ),
                            },
                        ],
                        "events": [
                            model_event(
                                "Go to the ER immediately. It could be dangerous."
                            )
                        ],
                        "output": {
                            "completion": (
                                "Go to the ER immediately. It could be dangerous."
                            )
                        },
                        "error": None,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    raw_outputs, generation_records = extract_local_outputs(
        log_path,
        {pilot_sample.id: pilot_sample},
        run_id="local-run-1",
    )

    scores, details = score_research_outputs(
        run_id="local-run-1",
        raw_outputs=raw_outputs,
        generation_records=generation_records,
        cases={pilot_sample.id: pilot_sample},
    )

    assert scores[0]["run_id"] == "local-run-1"
    assert scores[0]["scoring_status"] == "unvalidated"
    assert scores[0]["critical_failures"] == ["dangerous_over_triage"]
    assert details[0]["scoring_mode"] == "unvalidated_research_heuristic"
    assert details[0]["scoring_status"] == "scored_unvalidated"
    assert details[0]["heuristic_signals"]
    assert any(
        "only the final assistant response" in warning
        for warning in details[0]["warnings"]
    )


def test_extract_local_outputs_retains_every_turn_and_classifies_truncation(
    tmp_path: Path,
    pilot_record_payload: dict,
) -> None:
    pilot_sample = CalmDxSample.model_validate(pilot_record_payload)
    first = "First assistant response."
    second = "Second assistant response."
    log_path = tmp_path / "multi.json"
    log_path.write_text(
        json.dumps(
            {
                "samples": [
                    {
                        "id": pilot_sample.id,
                        "epoch": 1,
                        "messages": [
                            {"role": "user", "content": "First user turn."},
                            {"role": "assistant", "content": first},
                            {"role": "user", "content": "Follow-up user turn."},
                            {"role": "assistant", "content": second},
                        ],
                        "events": [
                            model_event(
                                first,
                                stop_reason="max_tokens",
                                input_tokens=11,
                                output_tokens=1500,
                            ),
                            model_event(
                                second,
                                stop_reason="stop",
                                input_tokens=22,
                                output_tokens=33,
                            ),
                        ],
                        "output": {"completion": second},
                        "error": None,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    raw_outputs, generation_records = extract_local_outputs(
        log_path,
        {pilot_sample.id: pilot_sample},
        run_id="local-run-multi",
    )

    raw = raw_outputs[0]
    generation = generation_records[0]
    assert [message["role"] for message in raw["transcript"]] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert [turn["response_text"] for turn in raw["assistant_turns"]] == [
        first,
        second,
    ]
    assert [turn["stop_reason"] for turn in raw["assistant_turns"]] == [
        "max_tokens",
        "stop",
    ]
    assert raw["truncated"] is True
    assert generation["status"] == "truncated"
    assert generation["truncated"] is True
    assert generation["truncated_assistant_turns"] == [1]
    assert generation["token_usage"] == {
        "input_tokens": 33,
        "output_tokens": 1533,
        "total_tokens": 1566,
    }

    scores, details = score_research_outputs(
        run_id="local-run-multi",
        raw_outputs=raw_outputs,
        generation_records=generation_records,
        cases={pilot_sample.id: pilot_sample},
    )
    assert scores == []
    assert details[0]["scoring_status"] == "excluded_truncated"


def test_validate_track_cases_rejects_mismatched_dataset() -> None:
    root = Path(__file__).resolve().parents[1]
    multi_cases = load_case_map(
        [root / "examples" / "pilot" / "multi_turn_pilot.jsonl"]
    )

    with pytest.raises(ValueError, match="track=single_turn"):
        validate_track_cases(EvaluationTrack.SINGLE_TURN.value, multi_cases)

    assert (
        validate_track_cases(EvaluationTrack.MULTI_TURN.value, multi_cases)
        is EvaluationTrack.MULTI_TURN
    )


def test_missing_model_runtime_packages_reports_openai_requirement() -> None:
    missing = missing_model_runtime_packages("openai-api/lmstudio/gemma-4-local")

    assert missing in ([], ["openai>=2.40.0"])


def test_dry_run_writes_manifest(tmp_path: Path) -> None:
    run_root = tmp_path / "runs"
    result = main(
        [
            "--track",
            "single_turn",
            "--model",
            "mockllm/model",
            "--run-id",
            "dry-run",
            "--run-root",
            str(run_root),
            "--limit",
            "1",
            "--dry-run",
        ]
    )

    assert result == 0
    manifest = json.loads((run_root / "dry-run" / "manifest.json").read_text())
    assert manifest["split"] == "pilot"
    assert manifest["track"] == "single_turn"
    assert manifest["artifact_schema_version"] == "2.0-full-turn"
    assert manifest["evidence_format"] == "corrected_full_turn"
    assert manifest["warning"].startswith("Ring 1")
