"""Explicit public and controlled export boundaries for calmdxbench.

Public exports contain prompt projections only. Controlled exports retain full
records and must be written outside the public repository with human
authorization.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from calmdxbench.data_loading import repository_root
from calmdxbench.schema import (
    AccessClass,
    CalmDxSample,
    ControlledExportAuthorization,
    CopyrightLicense,
    DatasetSplit,
    GenerationPrompt,
    PublicBenchmarkReport,
    PublicDevPrompt,
    PublicReportAuthorization,
    ReleaseStatus,
    ReviewStatus,
)


class AuthorizationVerifier(Protocol):
    """External verifier for a controlled-export authorization."""

    def __call__(self, authorization: ControlledExportAuthorization) -> bool:
        """Return whether the authorization is currently valid."""


class PublicReportAuthorizationVerifier(Protocol):
    """External verifier for a public-report release authorization."""

    def __call__(self, authorization: PublicReportAuthorization) -> bool:
        """Return whether the release authorization is currently valid."""


def public_dev_prompt(sample: CalmDxSample) -> PublicDevPrompt:
    """Project one approved dev case to its public prompt-only representation."""

    if sample.split is not DatasetSplit.DEV:
        raise ValueError("Only dev cases may be included in public prompt exports.")
    if sample.review_status is not ReviewStatus.APPROVED_DEVELOPMENT:
        raise ValueError("Public dev prompts require approved_development status.")
    if (
        sample.prompt_policy.copyright_license is not CopyrightLicense.MIT
        or sample.prompt_policy.access_class is not AccessClass.PUBLIC
        or sample.prompt_policy.release_status is not ReleaseStatus.PUBLIC
    ):
        raise ValueError("Public dev prompts require a public MIT prompt policy.")
    if sample.reference_policy.access_class is AccessClass.PUBLIC:
        raise ValueError("Case-specific references must remain controlled.")
    if any(turn.role == "assistant" for turn in sample.turns):
        raise ValueError("Public prompt exports cannot contain assistant turns.")
    if not sample.attribution:
        raise ValueError("Public prompt exports require attribution.")

    return PublicDevPrompt(
        id=sample.id,
        version=sample.version,
        turns=sample.turns,
        scripted_user_turns=sample.scripted_user_turns,
        attribution=sample.attribution,
    )


def generation_prompt(sample: CalmDxSample) -> GenerationPrompt:
    """Project an approved case to prompt-only model input."""

    approved_status = {
        DatasetSplit.DEV: ReviewStatus.APPROVED_DEVELOPMENT,
        DatasetSplit.TEST_CONTROLLED: ReviewStatus.APPROVED_CONTROLLED_TEST,
        DatasetSplit.TEST_PRIVATE: ReviewStatus.APPROVED_PRIVATE_TEST,
        DatasetSplit.RESERVE: ReviewStatus.APPROVED_RESERVE,
    }.get(sample.split)
    if approved_status is None or sample.review_status is not approved_status:
        raise ValueError("Generation requires an approved benchmark-split case.")
    if any(turn.role == "assistant" for turn in sample.turns):
        raise ValueError("Generation prompts cannot contain assistant turns.")

    return GenerationPrompt(
        id=sample.id,
        version=sample.version,
        split=sample.split,
        turns=sample.turns,
        scripted_user_turns=sample.scripted_user_turns,
    )


def export_public_dev_prompts(
    samples: Sequence[CalmDxSample],
    destination: str | Path,
    *,
    expected_count: int,
) -> Path:
    """Write approved prompt-only dev projections as JSONL."""

    if expected_count <= 0:
        raise ValueError("Expected public dev prompt count must be positive.")
    if len(samples) != expected_count:
        raise ValueError(
            f"Public dev releases require exactly {expected_count} prompts."
        )
    if len({sample.id for sample in samples}) != len(samples):
        raise ValueError("Public dev releases require distinct sample IDs.")
    records = [public_dev_prompt(sample) for sample in samples]
    output_path = Path(destination)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(record.model_dump_json() + "\n")
    return output_path


def export_public_report(
    report: PublicBenchmarkReport,
    destination: str | Path,
    authorization: PublicReportAuthorization,
    verifier: PublicReportAuthorizationVerifier,
) -> Path:
    """Write an allowlisted aggregate report without hidden case material."""

    if authorization.report_id != report.report_id:
        raise ValueError("Public report authorization does not match the report.")
    if authorization.report_hash != public_report_hash(report):
        raise ValueError("Public report authorization does not match report content.")
    if not verifier(authorization):
        raise PermissionError("Public report authorization was not verified.")
    output_path = Path(destination)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return output_path


def public_report_hash(report: PublicBenchmarkReport) -> str:
    """Return the canonical content hash used for public release approval."""

    payload = json.dumps(
        report.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def export_controlled_records(
    samples: Sequence[CalmDxSample],
    destination: str | Path,
    authorization: ControlledExportAuthorization,
    verifier: AuthorizationVerifier,
    *,
    root: Path | None = None,
) -> Path:
    """Write full controlled records outside the repository after authorization."""

    if not samples:
        raise ValueError("Controlled export requires at least one record.")
    if not verifier(authorization):
        raise PermissionError("Controlled export authorization was not verified.")

    output_path = Path(destination).absolute()
    resolved_output_path = output_path.resolve()
    project_root = (root or repository_root()).resolve()
    if resolved_output_path.is_relative_to(project_root):
        raise ValueError("Controlled exports cannot be written inside the repository.")

    for sample in samples:
        if sample.split not in authorization.allowed_splits:
            raise ValueError(
                f"Authorization does not permit split={sample.split.value}."
            )
        if (
            sample.prompt_policy.access_class is AccessClass.PUBLIC
            or sample.reference_policy.access_class is AccessClass.PUBLIC
        ):
            raise ValueError("Controlled exports cannot contain public artifacts.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.is_symlink():
        raise ValueError("Controlled export destination cannot be a symbolic link.")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(output_path, flags, 0o600)
    os.chmod(output_path, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        for sample in samples:
            handle.write(
                json.dumps(sample.model_dump(mode="json"), sort_keys=True) + "\n"
            )
    return output_path
