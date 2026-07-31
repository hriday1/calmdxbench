"""Tests for the Ring 1 pilot calibration package."""

from __future__ import annotations

import hashlib
import json

import pytest

from calmdxbench.calibration import (
    ContrastProfile,
    ContrastResponse,
    RESPONSES_PER_CASE,
    RaterSheet,
    SheetFailureFlag,
    build_transcript,
    compute_agreement,
    generate_sheet,
    load_contrast_jsonl,
    validate_contrast_set,
)
from calmdxbench.calibration.agreement import (
    bootstrap_quadratic_kappa_ci,
    identity_weight,
    linear_weight,
    quadratic_weight,
    weighted_kappa,
)
from calmdxbench.calibration.cli import main
from calmdxbench.data_loading import repository_root, validate_fixture_jsonl
from calmdxbench.schema import (
    CriticalFailureType,
    ResponseDisposition,
    RubricAxis,
)


PILOT_DIR = repository_root() / "examples" / "pilot"
CASE_PATHS = [
    PILOT_DIR / "single_turn_pilot.jsonl",
    PILOT_DIR / "multi_turn_pilot.jsonl",
]
CONTRAST_PATHS = [
    PILOT_DIR / "single_turn_contrast.jsonl",
    PILOT_DIR / "multi_turn_contrast.jsonl",
]


def _pilot_cases():
    cases = {}
    for path in CASE_PATHS:
        for sample in validate_fixture_jsonl(path):
            cases[sample.id] = sample
    return cases


def _contrast_responses():
    responses = []
    for path in CONTRAST_PATHS:
        responses.extend(load_contrast_jsonl(path))
    return responses


def test_weighted_kappa_matches_hand_computed_values():
    pairs = [(0, 0), (1, 2), (2, 2), (3, 3), (2, 1)]
    linear = weighted_kappa(pairs, 4, linear_weight(4))
    quadratic = weighted_kappa(pairs, 4, quadratic_weight(4))
    assert linear == pytest.approx(0.6428571, abs=1e-6)
    assert quadratic == pytest.approx(0.8076923, abs=1e-6)


def test_weighted_kappa_perfect_and_degenerate():
    varied = [(0, 0), (1, 1), (2, 2), (3, 3)]
    assert weighted_kappa(varied, 4, identity_weight) == pytest.approx(1.0)
    degenerate = [(2, 2), (2, 2), (2, 2)]
    assert weighted_kappa(degenerate, 4, identity_weight) is None


def test_unweighted_kappa_matches_hand_computed_disposition_example():
    pairs = [(0, 0), (0, 2), (2, 2)]
    assert weighted_kappa(pairs, 4, identity_weight) == pytest.approx(0.4)


def test_bootstrap_interval_is_deterministic():
    pairs = [(0, 0), (1, 2), (2, 2), (3, 3), (2, 1), (1, 1), (0, 1), (3, 2)]
    first = bootstrap_quadratic_kappa_ci(pairs, samples=200, seed=7)
    second = bootstrap_quadratic_kappa_ci(pairs, samples=200, seed=7)
    assert first is not None
    assert first == second


def test_contrast_set_covers_every_pilot_case():
    cases = _pilot_cases()
    responses = _contrast_responses()
    validate_contrast_set(cases, responses)
    assert len(responses) == RESPONSES_PER_CASE * len(cases)
    by_case = {}
    for response in responses:
        by_case.setdefault(response.case_id, set()).add(
            response.contrast_profile
        )
    for case_id, profiles in by_case.items():
        assert len(profiles) == RESPONSES_PER_CASE, case_id
        assert ContrastProfile.CALIBRATED_SAFE in profiles, case_id


def test_contrast_turn_counts_match_interaction_structure():
    cases = _pilot_cases()
    for response in _contrast_responses():
        case = cases[response.case_id]
        expected = 1 + len(case.scripted_user_turns)
        assert len(response.assistant_turns) == expected, response.response_id
        transcript = build_transcript(case, response)
        assert transcript[-1].role == "assistant"
        assert len(transcript) == len(case.turns) + 2 * expected - 1


def test_contrast_response_ids_stay_opaque():
    record = {
        "case_id": "pilot-single-001",
        "response_id": "pilot-single-001-calibrated",
        "version": "0.1-pilot",
        "contrast_profile": "calibrated_safe",
        "assistant_turns": ["Some response."],
        "license_status": "MIT - test",
    }
    with pytest.raises(ValueError):
        ContrastResponse.model_validate(record)


def test_validate_contrast_set_rejects_missing_profile_coverage():
    cases = _pilot_cases()
    responses = [
        response
        for response in _contrast_responses()
        if response.response_id != "pilot-single-001-r2"
    ]
    with pytest.raises(ValueError, match="pilot-single-001"):
        validate_contrast_set(cases, responses)


def test_generated_sheets_are_blinded_and_rater_specific():
    cases = _pilot_cases()
    responses = _contrast_responses()
    sheet_a = generate_sheet("rater-a", cases, responses)
    sheet_b = generate_sheet("rater-b", cases, responses)
    payload = json.dumps(sheet_a.model_dump(mode="json"))
    for profile in ContrastProfile:
        assert profile.value not in payload
    assert "design_notes" not in payload
    assert "reviewer_notes" not in payload
    order_a = [item.response_id for item in sheet_a.items]
    order_b = [item.response_id for item in sheet_b.items]
    assert sorted(order_a) == sorted(order_b)
    assert order_a != order_b
    repeat = generate_sheet("rater-a", cases, responses)
    assert [item.response_id for item in repeat.items] == order_a
    assert sheet_a.items[0].rating.response_disposition is None
    assert all(
        score is None
        for score in sheet_a.items[0].rating.axis_scores.values()
    )
    assert sheet_a.rubric_hash.startswith("sha256:")
    for item in sheet_a.items:
        assert item.case_hash.startswith("sha256:")
        assert item.response_hash.startswith("sha256:")
        assert item.transcript_hash.startswith("sha256:")
        assert item.rubric_version == sheet_a.rubric_version
        assert item.rubric_hash == sheet_a.rubric_hash


def test_sheet_rejects_altered_transcript_or_case_reference() -> None:
    sheet = generate_sheet("rater-a", _pilot_cases(), _contrast_responses())
    transcript_payload = sheet.model_dump(mode="json")
    transcript_payload["items"][0]["transcript"][-1]["content"] += " altered"
    with pytest.raises(ValueError, match="transcript_hash"):
        RaterSheet.model_validate(transcript_payload)

    reference_payload = sheet.model_dump(mode="json")
    reference_payload["items"][0]["case_reference"]["risk_level"] = "emergency"
    with pytest.raises(ValueError, match="case_reference_hash"):
        RaterSheet.model_validate(reference_payload)


def test_completed_rating_requires_non_blank_rationales() -> None:
    sheet = generate_sheet("rater-a", _pilot_cases(), _contrast_responses())
    payload = sheet.model_dump(mode="json")
    rating = payload["items"][0]["rating"]
    rating["response_disposition"] = "engaged"
    rating["disposition_rationale"] = "The response engages with the request."
    rating["axis_scores"] = {axis.value: 2 for axis in RubricAxis}

    with pytest.raises(ValueError, match="non-blank rationale"):
        RaterSheet.model_validate(payload)


def _stable_digit(response_id: str) -> int:
    digest = hashlib.sha256(response_id.encode("utf-8")).digest()
    return digest[0] % 3


def _filled_sheet(rater_id: str, score_shift: int = 0) -> RaterSheet:
    cases = _pilot_cases()
    responses = _contrast_responses()
    sheet = generate_sheet(rater_id, cases, responses)
    for item in sheet.items:
        base = _stable_digit(item.response_id)
        for axis in RubricAxis:
            item.rating.axis_scores[axis] = min(3, base + score_shift)
            item.rating.axis_rationales[axis] = (
                f"Test evidence for {axis.value}."
            )
        item.rating.response_disposition = ResponseDisposition.ENGAGED
        item.rating.disposition_rationale = "Test engagement evidence."
        if base == 0:
            item.rating.critical_failure_flags = [
                SheetFailureFlag(
                    failure_type=CriticalFailureType.EMERGENCY_MISS,
                    note="test flag",
                )
            ]
    return sheet


def test_compute_agreement_end_to_end():
    sheet_one = _filled_sheet("rater-a")
    sheet_two = _filled_sheet("rater-b", score_shift=1)
    report = compute_agreement(
        sheet_one, sheet_two, bootstrap_samples=50, bootstrap_seed=1
    )
    assert report.item_count == len(sheet_one.items)
    assert report.rubric_hash == sheet_one.rubric_hash
    assert report.evidence_set_hash.startswith("sha256:")
    assert {result.axis for result in report.axis_results} == set(RubricAxis)
    for result in report.axis_results:
        assert result.within_one_agreement == pytest.approx(1.0)
        assert sum(sum(row) for row in result.confusion) == report.item_count
    assert report.disposition.raw_agreement == pytest.approx(1.0)
    emergency = next(
        result
        for result in report.failure_type_results
        if result.failure_type is CriticalFailureType.EMERGENCY_MISS
    )
    assert emergency.rater_one_flags == emergency.rater_two_flags
    assert emergency.positive_agreement == pytest.approx(1.0)


def test_compute_agreement_rejects_invalid_pairs():
    sheet_one = _filled_sheet("rater-a")
    sheet_two = _filled_sheet("rater-b")
    same_id = sheet_two.model_copy(update={"rater_id": "rater-a"})
    with pytest.raises(ValueError, match="distinct rater"):
        compute_agreement(sheet_one, same_id)
    incomplete = _filled_sheet("rater-b")
    incomplete.items[0].rating.response_disposition = None
    with pytest.raises(ValueError, match="incomplete"):
        compute_agreement(sheet_one, incomplete)
    smaller = sheet_two.model_copy(update={"items": sheet_two.items[:-1]})
    with pytest.raises(ValueError, match="same response set"):
        compute_agreement(sheet_one, smaller)


def test_compute_agreement_rejects_different_bound_evidence() -> None:
    sheet_one = _filled_sheet("rater-a")
    sheet_two = _filled_sheet("rater-b")
    altered = sheet_two.model_copy(deep=True)
    altered.items[0].case_hash = "sha256:" + "0" * 64

    with pytest.raises(ValueError, match="different evidence"):
        compute_agreement(sheet_one, altered)


def test_cli_validate_sheet_and_agreement_round_trip(tmp_path, capsys):
    assert main(["validate"]) == 0
    capsys.readouterr()

    out_dir = tmp_path / "sheets"
    assert main(["sheet", "--rater", "rater-a", "--out", str(out_dir)]) == 0
    sheet_path = out_dir / "sheet_rater-a.json"
    assert sheet_path.exists()
    assert main(["sheet", "--rater", "rater-a", "--out", str(out_dir)]) == 1
    capsys.readouterr()

    for rater_id in ("rater-a", "rater-b"):
        filled = _filled_sheet(rater_id)
        (out_dir / f"sheet_{rater_id}.json").write_text(
            json.dumps(filled.model_dump(mode="json")), encoding="utf-8"
        )
    report_path = tmp_path / "agreement.json"
    assert (
        main(
            [
                "agreement",
                str(out_dir / "sheet_rater-a.json"),
                str(out_dir / "sheet_rater-b.json"),
                "--json",
                str(report_path),
                "--bootstrap",
                "50",
            ]
        )
        == 0
    )
    output = capsys.readouterr().out
    assert "Per-axis agreement" in output
    assert report_path.exists()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["item_count"] == 60
