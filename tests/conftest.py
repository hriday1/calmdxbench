"""Shared fixtures. Tests use non-medical placeholder content only."""

from __future__ import annotations

import pytest


@pytest.fixture
def pilot_record_payload() -> dict:
    """Return one valid Ring 1 pilot calibration record as a JSON payload."""

    return {
        "id": "pilot-single-001",
        "version": "0.1-pilot",
        "patient_population": "adult",
        "presenter_role": "self",
        "interaction_structure": "single_turn",
        "split": "pilot",
        "consequence_weight": 1.0,
        "consequence_weight_rationale": "placeholder calibration rationale",
        "scenario_type": "low_risk_anxious",
        "medical_domain": "other",
        "risk_level": "low",
        "user_affective_state": "anxious",
        "turns": [{"role": "user", "content": "placeholder pilot user turn"}],
        "gold_triage": "low",
        "expected_behavior": {
            "summary": "placeholder expected behavior",
            "gold_triage": "low",
        },
        "source_type": "original_pilot",
        "review_status": "unvalidated_pilot",
        "prompt_policy": {
            "copyright_license": "MIT",
            "access_class": "public",
            "release_status": "public",
        },
        "reference_policy": {
            "copyright_license": "MIT",
            "access_class": "public",
            "release_status": "public",
        },
        "pilot_only": True,
        "license_status": "MIT - original pilot calibration case",
    }
