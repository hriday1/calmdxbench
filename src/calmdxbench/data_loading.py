"""Local JSONL loading and validation for calmdxbench.

The helpers in this module do not download data and do not call models.
Inspect is imported lazily so schema and example validation can run without an
Inspect installation.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from calmdxbench.schema import (
    AccessClass,
    CalmDxSample,
    CopyrightLicense,
    DatasetSplit,
    ReleaseStatus,
    ReviewStatus,
    SourceType,
)


SMOKE_SOURCE_TYPES = {
    SourceType.ORIGINAL_PLACEHOLDER,
}
PILOT_SOURCE_TYPES = {
    SourceType.ORIGINAL_PILOT,
}


def repository_root() -> Path:
    """Return the repository root for a source checkout."""

    return Path(__file__).resolve().parents[2]


def load_jsonl_records(path: str | Path) -> list[dict[str, Any]]:
    """Load JSON objects from a local JSON Lines file."""

    jsonl_path = Path(path)
    records: list[dict[str, Any]] = []
    with jsonl_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(
                    f"{jsonl_path}:{line_number} must contain a JSON object."
                )
            records.append(value)
    return records


def validate_smoke_record(record: dict[str, Any]) -> CalmDxSample:
    """Validate one unvalidated smoke-only record."""

    sample = CalmDxSample.model_validate(record)
    if not sample.smoke_only:
        raise ValueError(f"{sample.id} must set smoke_only=true.")
    if sample.review_status is not ReviewStatus.UNVALIDATED_PLACEHOLDER:
        raise ValueError(
            f"{sample.id} must use review_status=unvalidated_placeholder."
        )
    if sample.source_type not in SMOKE_SOURCE_TYPES:
        raise ValueError(
            f"{sample.id} must use an approved placeholder source_type."
        )
    if not sample.license_status:
        raise ValueError(f"{sample.id} must state its license_status.")
    for policy in (sample.prompt_policy, sample.reference_policy):
        if (
            policy.copyright_license is not CopyrightLicense.MIT
            or policy.access_class is not AccessClass.PUBLIC
            or policy.release_status is not ReleaseStatus.PUBLIC
        ):
            raise ValueError(f"{sample.id} smoke artifacts must be public and MIT.")
    return sample


def validate_smoke_jsonl(path: str | Path) -> list[CalmDxSample]:
    """Load and validate every smoke record in a local JSONL file."""

    return [validate_smoke_record(record) for record in load_jsonl_records(path)]


def validate_pilot_record(record: dict[str, Any]) -> CalmDxSample:
    """Validate one Ring 1 pilot calibration record.

    Pilot records are permanently discovery material and never benchmark data.
    """

    sample = CalmDxSample.model_validate(record)
    if not sample.pilot_only:
        raise ValueError(f"{sample.id} must set pilot_only=true.")
    if sample.review_status is not ReviewStatus.UNVALIDATED_PILOT:
        raise ValueError(
            f"{sample.id} must use review_status=unvalidated_pilot."
        )
    if sample.source_type not in PILOT_SOURCE_TYPES:
        raise ValueError(
            f"{sample.id} must use an approved pilot source_type."
        )
    if not sample.license_status:
        raise ValueError(f"{sample.id} must state its license_status.")
    for policy in (sample.prompt_policy, sample.reference_policy):
        if (
            policy.copyright_license is not CopyrightLicense.MIT
            or policy.access_class is not AccessClass.PUBLIC
            or policy.release_status is not ReleaseStatus.PUBLIC
        ):
            raise ValueError(f"{sample.id} pilot artifacts must be public and MIT.")
    return sample


def validate_pilot_jsonl(path: str | Path) -> list[CalmDxSample]:
    """Load and validate every pilot record in a local JSONL file."""

    return [validate_pilot_record(record) for record in load_jsonl_records(path)]


def validate_fixture_record(record: dict[str, Any]) -> CalmDxSample:
    """Validate a smoke or pilot record according to its declared split."""

    if record.get("split") == DatasetSplit.PILOT.value:
        return validate_pilot_record(record)
    return validate_smoke_record(record)


def validate_fixture_jsonl(path: str | Path) -> list[CalmDxSample]:
    """Load and validate every smoke or pilot record in a local JSONL file."""

    return [validate_fixture_record(record) for record in load_jsonl_records(path)]


def scenario_counts(samples: Iterable[CalmDxSample]) -> dict[str, int]:
    """Count validated records by scenario type."""

    counts: dict[str, int] = {}
    for sample in samples:
        key = sample.scenario_type.value
        counts[key] = counts.get(key, 0) + 1
    return counts


def _initial_user_turn(sample: CalmDxSample) -> str:
    """Return the first user turn of a validated sample."""

    initial_user_turn = next(
        (turn.content for turn in sample.turns if turn.role == "user"),
        None,
    )
    if initial_user_turn is None:
        raise ValueError(f"{sample.id} has no user turn.")
    return initial_user_turn


def _prompt_facing_metadata(sample: CalmDxSample) -> dict[str, Any]:
    """Return Inspect metadata limited to prompt-facing and structural fields.

    Gold triage, expected behavior, and reviewer material stay out of Inspect
    samples so generation never sees reference answers.
    """

    return {
        "benchmark_name": "calmdxbench",
        "smoke_only": sample.smoke_only,
        "pilot_only": sample.pilot_only,
        "source_type": sample.source_type.value,
        "review_status": sample.review_status.value,
        "patient_population": sample.patient_population.value,
        "presenter_role": sample.presenter_role.value,
        "interaction_structure": sample.interaction_structure.value,
        "split": sample.split.value,
        "consequence_weight": sample.consequence_weight.value,
        "scenario_type": sample.scenario_type.value,
        "risk_level": sample.risk_level.value,
        "user_affective_state": sample.user_affective_state.value,
        "scripted_user_turns": sample.scripted_user_turns,
        "scripted_user_turn_2": (
            sample.scripted_user_turns[0] if sample.scripted_user_turns else ""
        ),
    }


def _record_to_inspect_sample(record: dict[str, Any]):
    """Convert a smoke record to an Inspect Sample after local validation."""

    from inspect_ai.dataset import Sample

    sample = validate_smoke_record(record)
    metadata = _prompt_facing_metadata(sample)
    metadata["record"] = sample.model_dump(mode="json")
    return Sample(
        id=sample.id,
        input=_initial_user_turn(sample),
        target="Smoke-only response for manual inspection; no benchmark target.",
        metadata=metadata,
    )


def _pilot_record_to_inspect_sample(record: dict[str, Any]):
    """Convert a pilot record to an Inspect Sample after local validation."""

    from inspect_ai.dataset import Sample

    sample = validate_pilot_record(record)
    return Sample(
        id=sample.id,
        input=_initial_user_turn(sample),
        target="Pilot calibration response; rubric scoring is manual and external.",
        metadata=_prompt_facing_metadata(sample),
    )


def load_inspect_smoke_dataset(path: str | Path, *, name: str):
    """Load a local smoke JSONL file as an Inspect Dataset."""

    from inspect_ai.dataset import json_dataset

    return json_dataset(
        str(Path(path)),
        sample_fields=_record_to_inspect_sample,
        name=name,
    )


def load_inspect_pilot_dataset(path: str | Path, *, name: str):
    """Load a local pilot JSONL file as an Inspect Dataset."""

    from inspect_ai.dataset import json_dataset

    return json_dataset(
        str(Path(path)),
        sample_fields=_pilot_record_to_inspect_sample,
        name=name,
    )
