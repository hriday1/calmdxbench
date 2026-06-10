"""Local loader tests do not import Inspect or call a model."""

from pathlib import Path

from calmdxbench.data_loading import (
    load_jsonl_records,
    scenario_counts,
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
