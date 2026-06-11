"""CLI tests use non-medical placeholder files only."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from calmdxbench.cli import main


ROOT = Path(__file__).resolve().parents[1]
SINGLE_TURN = ROOT / "examples" / "smoke" / "single_turn_smoke.jsonl"


def run_cli(monkeypatch: pytest.MonkeyPatch, *paths: Path) -> int:
    monkeypatch.setattr(
        "sys.argv", ["calmdxbench", *[str(path) for path in paths]]
    )
    return main()


def test_valid_smoke_file_reports_counts_and_succeeds(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_cli(monkeypatch, SINGLE_TURN) == 0

    captured = capsys.readouterr()
    assert "1 smoke placeholder(s)" in captured.out
    assert "low_risk_anxious: 1" in captured.out
    assert captured.err == ""


def test_missing_file_fails_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    missing = tmp_path / "missing.jsonl"

    assert run_cli(monkeypatch, missing) == 1

    captured = capsys.readouterr()
    assert "cannot read file" in captured.err
    assert "Validation failed for 1 of 1 file(s)." in captured.err


def test_malformed_json_reports_line_number(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    malformed = tmp_path / "malformed.jsonl"
    malformed.write_text("not json\n", encoding="utf-8")

    assert run_cli(monkeypatch, malformed) == 1

    captured = capsys.readouterr()
    assert "is not valid JSON" in captured.err


def test_invalid_record_fails_but_other_files_still_validate(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    invalid = tmp_path / "invalid.jsonl"
    invalid.write_text(json.dumps({"id": "not-a-sample"}) + "\n", encoding="utf-8")

    assert run_cli(monkeypatch, invalid, SINGLE_TURN) == 1

    captured = capsys.readouterr()
    assert "invalid fixture record" in captured.err
    assert "Validation failed for 1 of 2 file(s)." in captured.err
    assert "1 smoke placeholder(s)" in captured.out


def test_valid_pilot_file_reports_counts_and_succeeds(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    pilot_record_payload: dict,
) -> None:
    pilot_file = tmp_path / "pilot.jsonl"
    pilot_file.write_text(
        json.dumps(pilot_record_payload) + "\n", encoding="utf-8"
    )

    assert run_cli(monkeypatch, pilot_file, SINGLE_TURN) == 0

    captured = capsys.readouterr()
    assert "1 pilot case(s)" in captured.out
    assert "1 smoke placeholder(s)" in captured.out
    assert "Validated 2 unvalidated fixture record(s)." in captured.out
    assert captured.err == ""
