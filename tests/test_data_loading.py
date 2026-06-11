"""Local loader tests do not import Inspect or call a model."""

import json
from pathlib import Path

import pytest

from calmdxbench.data_loading import (
    load_jsonl_records,
    scenario_counts,
    validate_fixture_jsonl,
    validate_pilot_jsonl,
    validate_pilot_record,
    validate_smoke_jsonl,
)


ROOT = Path(__file__).resolve().parents[1]
SINGLE_TURN = ROOT / "examples" / "smoke" / "single_turn_smoke.jsonl"
MULTI_TURN = ROOT / "examples" / "smoke" / "multi_turn_smoke.jsonl"


def test_jsonl_records_load() -> None:
    records = load_jsonl_records(SINGLE_TURN)

    assert len(records) == 1
    assert records[0]["id"] == "smoke-single-001"


def test_smoke_jsonl_validates_and_counts() -> None:
    samples = validate_smoke_jsonl(MULTI_TURN)

    assert len(samples) == 1
    assert scenario_counts(samples) == {"health_anxiety_loop": 1}
    assert samples[0].scripted_user_turns


def test_pilot_jsonl_validates(
    tmp_path: Path, pilot_record_payload: dict
) -> None:
    pilot_file = tmp_path / "pilot.jsonl"
    pilot_file.write_text(
        json.dumps(pilot_record_payload) + "\n", encoding="utf-8"
    )

    samples = validate_pilot_jsonl(pilot_file)

    assert len(samples) == 1
    assert samples[0].pilot_only is True
    assert scenario_counts(samples) == {"low_risk_anxious": 1}


def test_pilot_validator_rejects_smoke_records() -> None:
    smoke_record = load_jsonl_records(SINGLE_TURN)[0]

    with pytest.raises(ValueError, match="pilot"):
        validate_pilot_record(smoke_record)


def test_fixture_jsonl_dispatches_on_declared_split(
    tmp_path: Path, pilot_record_payload: dict
) -> None:
    smoke_record = load_jsonl_records(SINGLE_TURN)[0]
    mixed_file = tmp_path / "mixed.jsonl"
    mixed_file.write_text(
        json.dumps(smoke_record) + "\n" + json.dumps(pilot_record_payload) + "\n",
        encoding="utf-8",
    )

    samples = validate_fixture_jsonl(mixed_file)

    assert [sample.split.value for sample in samples] == ["smoke", "pilot"]
