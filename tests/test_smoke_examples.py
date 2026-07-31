"""Repository hygiene tests for smoke and pilot example material."""

from pathlib import Path

import yaml

from calmdxbench.data_loading import validate_pilot_jsonl, validate_smoke_jsonl
from calmdxbench.schema import ReviewStatus, SourceType


ROOT = Path(__file__).resolve().parents[1]
SMOKE_FILES = sorted((ROOT / "examples" / "smoke").glob("*.jsonl"))
PILOT_FILES = sorted((ROOT / "examples" / "pilot").glob("*_pilot.jsonl"))
PILOT_CONTRAST_FILES = sorted(
    (ROOT / "examples" / "pilot").glob("*_contrast.jsonl")
)
PUBLIC_TEXT_FILES = [
    ROOT / "README.md",
    ROOT / "AGENTS.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "data" / "README.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "examples").glob("**/*.md")),
    ROOT / "examples" / "prior_art_inspired" / "scenario_ideas.yaml",
]


def test_smoke_examples_are_unvalidated_placeholders() -> None:
    assert SMOKE_FILES
    for path in SMOKE_FILES:
        samples = validate_smoke_jsonl(path)
        assert samples
        for sample in samples:
            assert sample.review_status is ReviewStatus.UNVALIDATED_PLACEHOLDER
            assert sample.source_type in {
                SourceType.ORIGINAL_PLACEHOLDER,
            }
            assert sample.smoke_only is True
            assert "validated" not in sample.tags


def test_pilot_examples_are_unvalidated_discovery_material() -> None:
    assert (ROOT / "examples" / "pilot" / "README.md").exists()
    for path in PILOT_FILES:
        samples = validate_pilot_jsonl(path)
        assert samples
        for sample in samples:
            assert sample.pilot_only is True
            assert sample.review_status is ReviewStatus.UNVALIDATED_PILOT
            assert sample.source_type is SourceType.ORIGINAL_PILOT
            assert "validated" not in sample.tags


def test_pilot_contrast_responses_are_pilot_only_mit_material() -> None:
    from calmdxbench.calibration import load_contrast_jsonl

    assert PILOT_CONTRAST_FILES
    for path in PILOT_CONTRAST_FILES:
        responses = load_contrast_jsonl(path)
        assert responses
        for response in responses:
            assert response.pilot_only is True
            assert "MIT" in response.license_status


def test_prior_art_planning_file_contains_no_samples() -> None:
    path = ROOT / "examples" / "prior_art_inspired" / "scenario_ideas.yaml"
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert payload["status"] == "design ideas only; no benchmark samples"
    assert payload["benchmark_name"] == "calmdxbench"
    assert payload["ideas"]
    assert all("what_to_learn" in idea for idea in payload["ideas"])
    assert all("reuse_status" in idea for idea in payload["ideas"])


def test_mit_license_exists() -> None:
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")

    assert license_text.startswith("MIT License")
    assert "calmdxbench contributors" in license_text
    assert "Permission is hereby granted, free of charge" in license_text


def test_public_name_casing_is_consistent() -> None:
    banned = ("calmDxbench", "CalmDxBench", "calmDxBench", "CalmDXBench", "Calmdxbench")
    for path in PUBLIC_TEXT_FILES:
        text = path.read_text(encoding="utf-8")
        assert "calmdxbench" in text, f"{path} omits the public benchmark name"
        for variant in banned:
            assert variant not in text, f"{path} contains invalid casing {variant}"
