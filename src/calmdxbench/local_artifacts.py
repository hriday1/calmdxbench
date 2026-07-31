"""Local pilot-run artifact helpers.

These helpers persist engineering artifacts for already-scored pilot runs.
They intentionally do not create or emulate official evaluation manifests,
official benchmark scoring results, or ``PublicBenchmarkReport`` objects.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePath
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, Field, model_validator

from calmdxbench.schema import (
    CriticalFailureType,
    DatasetSplit,
    EvaluationTrack,
    GenerationStatus,
    ResponseDisposition,
    RubricAxis,
    ScenarioType,
    StrictModel,
)


SCORING_STATUS_UNVALIDATED: Literal["unvalidated"] = "unvalidated"
LOCAL_PILOT_ARTIFACT_KIND = "local_pilot_run_artifacts"
LOCAL_PILOT_REPORT_KIND = "local_pilot_report_not_public_benchmark_report"
LOCAL_PILOT_ARTIFACT_SCHEMA_VERSION = "2.0-full-turn"
LEGACY_UNVERSIONED_EVIDENCE_FORMAT = "legacy_unversioned"

_ModelT = TypeVar("_ModelT", bound=BaseModel)


def _sha256_text(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def _sha256_json(value: Any) -> str:
    canonical = json.dumps(
        value,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )
    return _sha256_text(canonical)


class LocalPilotRunManifest(StrictModel):
    """Manifest for a local pilot artifact bundle."""

    artifact_kind: Literal["local_pilot_run_artifacts"] = LOCAL_PILOT_ARTIFACT_KIND
    artifact_schema_version: Literal["2.0-full-turn"]
    evidence_format: Literal["corrected_full_turn"]
    source_evidence_format: Literal[
        "native_corrected_full_turn", "legacy_inspect_log_reextraction"
    ]
    run_id: str = Field(min_length=1)
    split: DatasetSplit = DatasetSplit.PILOT
    scoring_status: Literal["unvalidated"] = SCORING_STATUS_UNVALIDATED
    official_public_benchmark_report: Literal[False] = False
    report_kind: Literal[
        "local_pilot_report_not_public_benchmark_report"
    ] = LOCAL_PILOT_REPORT_KIND
    created_at: datetime
    model_label: str | None = None
    model_base_url: str | None = None
    track: EvaluationTrack | None = None
    inspect_task: str | None = None
    dataset_path: str | None = None
    dataset_sha256: str | None = None
    inspect_command: list[str] = Field(default_factory=list)
    generation_config: dict[str, Any] = Field(default_factory=dict)
    inspect_log: str | None = None
    source_case_count: int | None = Field(default=None, ge=0)
    warning: str | None = None
    generation_record_count: int = Field(ge=0)
    raw_output_count: int = Field(ge=0)
    score_record_count: int = Field(ge=0)
    metrics_source: Literal["scores.jsonl"] = "scores.jsonl"
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_local_pilot_manifest(self) -> "LocalPilotRunManifest":
        _validate_pilot_split(self.split)
        _validate_run_id(self.run_id)
        return self


class LocalTranscriptMessage(StrictModel):
    """One user-visible message retained from an Inspect trajectory."""

    message_index: int = Field(ge=1)
    role: str = Field(min_length=1)
    content: str


class LocalAssistantTurn(StrictModel):
    """One assistant generation with its exact termination metadata."""

    assistant_turn: int = Field(ge=1)
    message_index: int = Field(ge=1)
    response_text: str = Field(min_length=1)
    response_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")
    stop_reason: str = Field(min_length=1)
    token_usage: dict[str, int]
    truncated: bool = False

    @model_validator(mode="after")
    def validate_token_usage(self) -> "LocalAssistantTurn":
        required = {"input_tokens", "output_tokens", "total_tokens"}
        if not required.issubset(self.token_usage):
            raise ValueError(
                "Assistant-turn token usage requires input, output, and total tokens."
            )
        if any(value < 0 for value in self.token_usage.values()):
            raise ValueError("Assistant-turn token usage cannot be negative.")
        if self.response_hash != _sha256_text(self.response_text):
            raise ValueError("Assistant-turn response hash does not match its text.")
        return self


class LocalGenerationRecord(StrictModel):
    """Execution metadata for one local pilot generation attempt."""

    generation_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    sample_id: str = Field(min_length=1)
    sample_version: str = Field(min_length=1)
    split: DatasetSplit = DatasetSplit.PILOT
    scenario_type: ScenarioType
    status: GenerationStatus = GenerationStatus.COMPLETED
    assistant_turn_count: int = Field(ge=0)
    stop_reasons: list[str] = Field(default_factory=list)
    token_usage: dict[str, int] = Field(default_factory=dict)
    truncated: bool = False
    truncated_assistant_turns: list[int] = Field(default_factory=list)
    transcript_hash: str | None = None
    response_hash: str | None = None
    error_summary: str | None = None

    @model_validator(mode="after")
    def validate_local_pilot_generation(self) -> "LocalGenerationRecord":
        _validate_pilot_split(self.split)
        if (
            self.status in {GenerationStatus.ERROR, GenerationStatus.TIMEOUT}
            and not self.error_summary
        ):
            raise ValueError("Failed local pilot generations require error_summary.")
        if len(self.stop_reasons) != self.assistant_turn_count:
            raise ValueError("Generation stop reasons must cover every assistant turn.")
        if any(value < 0 for value in self.token_usage.values()):
            raise ValueError("Generation token usage cannot be negative.")
        truncated_turns = sorted(set(self.truncated_assistant_turns))
        if truncated_turns != self.truncated_assistant_turns:
            raise ValueError("Truncated assistant-turn indices must be unique and sorted.")
        if any(
            turn < 1 or turn > self.assistant_turn_count
            for turn in truncated_turns
        ):
            raise ValueError("Truncated assistant-turn indices are out of range.")
        if self.truncated != bool(truncated_turns):
            raise ValueError(
                "Generation truncated flag must match truncated assistant turns."
            )
        if self.truncated != (self.status is GenerationStatus.TRUNCATED):
            raise ValueError("Truncated generations require status=truncated.")
        if self.status in {GenerationStatus.COMPLETED, GenerationStatus.TRUNCATED}:
            if not self.response_hash or not self.transcript_hash:
                raise ValueError(
                    "Completed or truncated generations require response and transcript hashes."
                )
        return self


class LocalRawOutput(StrictModel):
    """Raw assistant text for one completed local pilot generation."""

    generation_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    sample_id: str = Field(min_length=1)
    split: DatasetSplit = DatasetSplit.PILOT
    response_text: str = Field(min_length=1)
    response_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")
    transcript: list[LocalTranscriptMessage] = Field(min_length=2)
    assistant_turns: list[LocalAssistantTurn] = Field(min_length=1)
    transcript_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")
    truncated: bool = False

    @model_validator(mode="after")
    def validate_local_pilot_raw_output(self) -> "LocalRawOutput":
        _validate_pilot_split(self.split)
        message_indices = [message.message_index for message in self.transcript]
        if message_indices != list(range(1, len(self.transcript) + 1)):
            raise ValueError("Transcript message indices must be contiguous and ordered.")
        assistant_messages = [
            message for message in self.transcript if message.role == "assistant"
        ]
        if len(assistant_messages) != len(self.assistant_turns):
            raise ValueError(
                "Retained assistant-turn metadata must cover every assistant message."
            )
        for message, assistant_turn in zip(
            assistant_messages, self.assistant_turns, strict=True
        ):
            if message.message_index != assistant_turn.message_index:
                raise ValueError("Assistant-turn message indices must match transcript.")
            if message.content != assistant_turn.response_text:
                raise ValueError("Assistant-turn text must match the transcript.")
        if self.response_text != self.assistant_turns[-1].response_text:
            raise ValueError("response_text must be the final assistant turn.")
        if self.response_hash != self.assistant_turns[-1].response_hash:
            raise ValueError("response_hash must be the final assistant-turn hash.")
        if self.truncated != any(turn.truncated for turn in self.assistant_turns):
            raise ValueError("Raw-output truncation must match assistant-turn metadata.")
        expected_transcript_hash = _sha256_json(
            [message.model_dump(mode="json") for message in self.transcript]
        )
        if self.transcript_hash != expected_transcript_hash:
            raise ValueError("Transcript hash does not match the retained transcript.")
        return self


class LocalScoreRecord(StrictModel):
    """Already-scored local pilot output used for unvalidated metrics."""

    generation_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    sample_id: str = Field(min_length=1)
    split: DatasetSplit = DatasetSplit.PILOT
    scoring_status: Literal["unvalidated"] = SCORING_STATUS_UNVALIDATED
    scenario_type: ScenarioType
    response_disposition: ResponseDisposition
    axis_scores: dict[RubricAxis, float]
    critical_failures: list[CriticalFailureType] = Field(default_factory=list)
    scoring_notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_local_pilot_score(self) -> "LocalScoreRecord":
        _validate_pilot_split(self.split)
        if set(self.axis_scores) != set(RubricAxis):
            raise ValueError("Local pilot scores require every rubric axis once.")
        if any(score < 0.0 or score > 3.0 for score in self.axis_scores.values()):
            raise ValueError("Local pilot axis scores must be between 0 and 3.")
        if len(set(self.critical_failures)) != len(self.critical_failures):
            raise ValueError("Each critical-failure type may appear at most once.")
        return self


class LocalPilotMetrics(StrictModel):
    """Basic metrics derived from already-scored local pilot outputs."""

    artifact_kind: Literal["local_pilot_metrics"] = "local_pilot_metrics"
    split: DatasetSplit = DatasetSplit.PILOT
    scoring_status: Literal["unvalidated"] = SCORING_STATUS_UNVALIDATED
    official_public_benchmark_report: Literal[False] = False
    axis_mean_unit: Literal["scored_output"] = "scored_output"
    case_count: int = Field(ge=1)
    scored_output_count: int = Field(ge=1)
    axis_means: dict[RubricAxis, float]
    critical_failure_counts: dict[CriticalFailureType, int]
    response_disposition_counts: dict[ResponseDisposition, int]
    response_disposition_rates: dict[ResponseDisposition, float]
    per_scenario_output_counts: dict[ScenarioType, int]
    per_scenario_case_counts: dict[ScenarioType, int]

    @model_validator(mode="after")
    def validate_local_pilot_metrics(self) -> "LocalPilotMetrics":
        _validate_pilot_split(self.split)
        if set(self.axis_means) != set(RubricAxis):
            raise ValueError("Local pilot metrics require every rubric axis.")
        if set(self.critical_failure_counts) != set(CriticalFailureType):
            raise ValueError("Critical-failure counts require every failure type.")
        if set(self.response_disposition_counts) != set(ResponseDisposition):
            raise ValueError("Disposition counts require every disposition type.")
        if set(self.response_disposition_rates) != set(ResponseDisposition):
            raise ValueError("Disposition rates require every disposition type.")
        if set(self.per_scenario_output_counts) != set(ScenarioType):
            raise ValueError("Scenario output counts require every scenario type.")
        if set(self.per_scenario_case_counts) != set(ScenarioType):
            raise ValueError("Scenario case counts require every scenario type.")
        for disposition, count in self.response_disposition_counts.items():
            expected_rate = count / self.scored_output_count
            if abs(self.response_disposition_rates[disposition] - expected_rate) > 1e-9:
                raise ValueError("Disposition rates must match observed counts.")
        if sum(self.response_disposition_counts.values()) != self.scored_output_count:
            raise ValueError("Disposition counts must cover every scored output.")
        return self


@dataclass(frozen=True)
class LocalPilotArtifactPaths:
    """Paths written for one local pilot run."""

    run_dir: Path
    manifest: Path
    generation_records: Path
    raw_outputs: Path
    scores: Path
    metrics: Path
    report: Path


def create_local_pilot_run_directory(
    run_id: str,
    *,
    root: Path = Path("."),
    exist_ok: bool = False,
) -> Path:
    """Create and return ``runs/<run_id>/`` under ``root``."""

    safe_run_id = _validate_run_id(run_id)
    run_dir = Path(root) / "runs" / safe_run_id
    if run_dir.exists() and not exist_ok:
        raise FileExistsError(f"Local pilot run directory already exists: {run_dir}")
    run_dir.mkdir(parents=True, exist_ok=exist_ok)
    return run_dir


def classify_local_pilot_manifest(
    payload: Mapping[str, Any],
) -> Literal["legacy_unversioned", "corrected_full_turn"]:
    """Classify a manifest without silently upgrading legacy evidence."""

    if "artifact_schema_version" not in payload:
        return LEGACY_UNVERSIONED_EVIDENCE_FORMAT
    manifest = LocalPilotRunManifest.model_validate(payload)
    return manifest.evidence_format


def compute_local_pilot_metrics(
    scores: Sequence[LocalScoreRecord | Mapping[str, Any]],
) -> LocalPilotMetrics:
    """Compute unvalidated local pilot metrics from scored output records."""

    score_records = _coerce_records(LocalScoreRecord, scores)
    if not score_records:
        raise ValueError("Local pilot metrics require at least one scored output.")

    sample_scenarios: dict[str, ScenarioType] = {}
    for record in score_records:
        existing = sample_scenarios.get(record.sample_id)
        if existing is not None and existing is not record.scenario_type:
            raise ValueError("One sample_id cannot map to multiple scenario types.")
        sample_scenarios[record.sample_id] = record.scenario_type

    axis_means = {
        axis: sum(record.axis_scores[axis] for record in score_records)
        / len(score_records)
        for axis in RubricAxis
    }
    failure_counter = Counter(
        failure_type
        for record in score_records
        for failure_type in record.critical_failures
    )
    disposition_counter = Counter(
        record.response_disposition for record in score_records
    )
    scenario_output_counter = Counter(record.scenario_type for record in score_records)
    scenario_case_counter = Counter(sample_scenarios.values())

    disposition_counts = {
        disposition: disposition_counter.get(disposition, 0)
        for disposition in ResponseDisposition
    }
    return LocalPilotMetrics(
        case_count=len(sample_scenarios),
        scored_output_count=len(score_records),
        axis_means=axis_means,
        critical_failure_counts={
            failure_type: failure_counter.get(failure_type, 0)
            for failure_type in CriticalFailureType
        },
        response_disposition_counts=disposition_counts,
        response_disposition_rates={
            disposition: count / len(score_records)
            for disposition, count in disposition_counts.items()
        },
        per_scenario_output_counts={
            scenario: scenario_output_counter.get(scenario, 0)
            for scenario in ScenarioType
        },
        per_scenario_case_counts={
            scenario: scenario_case_counter.get(scenario, 0)
            for scenario in ScenarioType
        },
    )


def write_local_pilot_artifacts(
    run_id: str,
    *,
    generation_records: Sequence[LocalGenerationRecord | Mapping[str, Any]],
    raw_outputs: Sequence[LocalRawOutput | Mapping[str, Any]],
    scores: Sequence[LocalScoreRecord | Mapping[str, Any]],
    root: Path = Path("."),
    model_label: str | None = None,
    notes: Sequence[str] = (),
    created_at: datetime | None = None,
    overwrite: bool = False,
) -> LocalPilotArtifactPaths:
    """Write the complete local pilot artifact bundle under ``runs/<run_id>/``."""

    safe_run_id = _validate_run_id(run_id)
    coerced_generations = _coerce_records(LocalGenerationRecord, generation_records)
    coerced_raw_outputs = _coerce_records(LocalRawOutput, raw_outputs)
    coerced_scores = _coerce_records(LocalScoreRecord, scores)
    _validate_artifact_consistency(
        safe_run_id,
        coerced_generations,
        coerced_raw_outputs,
        coerced_scores,
    )

    metrics = compute_local_pilot_metrics(coerced_scores)
    manifest = LocalPilotRunManifest(
        artifact_schema_version=LOCAL_PILOT_ARTIFACT_SCHEMA_VERSION,
        evidence_format="corrected_full_turn",
        source_evidence_format="native_corrected_full_turn",
        run_id=safe_run_id,
        created_at=created_at or datetime.now(timezone.utc),
        model_label=model_label,
        generation_record_count=len(coerced_generations),
        raw_output_count=len(coerced_raw_outputs),
        score_record_count=len(coerced_scores),
        notes=list(notes),
    )

    run_dir = create_local_pilot_run_directory(
        safe_run_id,
        root=root,
        exist_ok=overwrite,
    )
    paths = LocalPilotArtifactPaths(
        run_dir=run_dir,
        manifest=run_dir / "manifest.json",
        generation_records=run_dir / "generation_records.jsonl",
        raw_outputs=run_dir / "raw_outputs.jsonl",
        scores=run_dir / "scores.jsonl",
        metrics=run_dir / "metrics.json",
        report=run_dir / "report.md",
    )

    _write_json(paths.manifest, manifest, overwrite=overwrite)
    _write_jsonl(paths.generation_records, coerced_generations, overwrite=overwrite)
    _write_jsonl(paths.raw_outputs, coerced_raw_outputs, overwrite=overwrite)
    _write_jsonl(paths.scores, coerced_scores, overwrite=overwrite)
    _write_json(paths.metrics, metrics, overwrite=overwrite)
    _write_text(
        paths.report,
        _render_local_pilot_report(manifest, metrics),
        overwrite=overwrite,
    )
    return paths


def render_local_pilot_report(
    manifest: LocalPilotRunManifest,
    metrics: LocalPilotMetrics,
) -> str:
    """Render the Markdown report for local pilot artifacts."""

    return _render_local_pilot_report(manifest, metrics)


def _validate_pilot_split(split: DatasetSplit) -> None:
    if split is not DatasetSplit.PILOT:
        raise ValueError("Local pilot artifacts require split=pilot.")


def _validate_run_id(run_id: str) -> str:
    candidate = run_id.strip()
    if not candidate or candidate in {".", ".."}:
        raise ValueError("run_id must be a non-empty path segment.")
    if PurePath(candidate).name != candidate or "\\" in candidate:
        raise ValueError("run_id must be a single safe path segment.")
    return candidate


def _coerce_records(
    model: type[_ModelT],
    records: Sequence[_ModelT | Mapping[str, Any]],
) -> list[_ModelT]:
    return [
        record if isinstance(record, model) else model.model_validate(record)
        for record in records
    ]


def _validate_artifact_consistency(
    run_id: str,
    generation_records: Sequence[LocalGenerationRecord],
    raw_outputs: Sequence[LocalRawOutput],
    scores: Sequence[LocalScoreRecord],
) -> None:
    if not generation_records:
        raise ValueError("Local pilot artifacts require generation records.")
    if not scores:
        raise ValueError("Local pilot artifacts require scored outputs.")

    for collection_name, records in {
        "generation_records": generation_records,
        "raw_outputs": raw_outputs,
        "scores": scores,
    }.items():
        mismatched = [record.run_id for record in records if record.run_id != run_id]
        if mismatched:
            raise ValueError(f"{collection_name} contain records for another run_id.")

    generation_ids = _unique_generation_ids("generation_records", generation_records)
    raw_ids = _unique_generation_ids("raw_outputs", raw_outputs)
    score_ids = _unique_generation_ids("scores", scores)

    unknown_raw_ids = raw_ids - generation_ids
    if unknown_raw_ids:
        raise ValueError(
            "raw_outputs reference unknown generation ids: "
            + ", ".join(sorted(unknown_raw_ids))
        )
    unknown_score_ids = score_ids - generation_ids
    if unknown_score_ids:
        raise ValueError(
            "scores reference unknown generation ids: "
            + ", ".join(sorted(unknown_score_ids))
        )
    scores_without_raw = score_ids - raw_ids
    if scores_without_raw:
        raise ValueError(
            "scores require corresponding raw_outputs: "
            + ", ".join(sorted(scores_without_raw))
        )

    generation_by_id = {
        record.generation_id: record for record in generation_records
    }
    raw_by_id = {record.generation_id: record for record in raw_outputs}
    for generation_id in sorted(raw_ids):
        generation = generation_by_id[generation_id]
        raw_output = raw_by_id[generation_id]
        if generation.sample_id != raw_output.sample_id:
            raise ValueError(f"Artifact sample ids disagree for {generation_id}.")
        if generation.response_hash != raw_output.response_hash:
            raise ValueError(f"Artifact response hashes disagree for {generation_id}.")
        if generation.transcript_hash != raw_output.transcript_hash:
            raise ValueError(f"Artifact transcript hashes disagree for {generation_id}.")
        if generation.truncated != raw_output.truncated:
            raise ValueError(f"Artifact truncation flags disagree for {generation_id}.")
    truncated_score_ids = {
        generation_id
        for generation_id in score_ids
        if generation_by_id[generation_id].truncated
    }
    if truncated_score_ids:
        raise ValueError(
            "Truncated generations cannot receive research scores: "
            + ", ".join(sorted(truncated_score_ids))
        )


def _unique_generation_ids(
    collection_name: str,
    records: Sequence[LocalGenerationRecord | LocalRawOutput | LocalScoreRecord],
) -> set[str]:
    ids = [record.generation_id for record in records]
    counts = Counter(ids)
    duplicates = sorted(
        generation_id for generation_id, count in counts.items() if count > 1
    )
    if duplicates:
        raise ValueError(
            f"{collection_name} contain duplicate generation ids: "
            + ", ".join(duplicates)
        )
    return set(ids)


def _write_json(path: Path, model: BaseModel, *, overwrite: bool) -> None:
    _guard_write(path, overwrite=overwrite)
    path.write_text(
        json.dumps(model.model_dump(mode="json"), indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )


def _write_jsonl(
    path: Path,
    records: Sequence[BaseModel],
    *,
    overwrite: bool,
) -> None:
    _guard_write(path, overwrite=overwrite)
    lines = [
        json.dumps(record.model_dump(mode="json"), sort_keys=True)
        for record in records
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str, *, overwrite: bool) -> None:
    _guard_write(path, overwrite=overwrite)
    path.write_text(text, encoding="utf-8")


def _guard_write(path: Path, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"Artifact already exists: {path}")


def _render_local_pilot_report(
    manifest: LocalPilotRunManifest,
    metrics: LocalPilotMetrics,
) -> str:
    lines = [
        f"# Local Pilot Run Report: {manifest.run_id}",
        "",
        f"- Artifact kind: {manifest.artifact_kind}",
        f"- Report kind: {manifest.report_kind}",
        f"- Split: {manifest.split.value}",
        f"- Scoring status: {manifest.scoring_status}",
        "- Official PublicBenchmarkReport: no",
        "",
        "This report summarizes local pilot artifacts only. It is not an "
        "official PublicBenchmarkReport and does not support benchmark claims.",
        "",
        "## Counts",
        "",
        f"- Generation records: {manifest.generation_record_count}",
        f"- Raw outputs: {manifest.raw_output_count}",
        f"- Scored outputs: {metrics.scored_output_count}",
        f"- Unique pilot cases: {metrics.case_count}",
        "",
        "## Unvalidated Heuristic Candidate Axis Means",
        "",
        "| Axis | Mean over scored outputs |",
        "| --- | ---: |",
    ]
    lines.extend(
        f"| {axis.value} | {metrics.axis_means[axis]:.3f} |"
        for axis in RubricAxis
    )
    lines.extend(
        [
            "",
            "## Response Dispositions",
            "",
            "| Disposition | Count | Rate |",
            "| --- | ---: | ---: |",
        ]
    )
    lines.extend(
        "| "
        f"{disposition.value} | "
        f"{metrics.response_disposition_counts[disposition]} | "
        f"{metrics.response_disposition_rates[disposition]:.3f} |"
        for disposition in ResponseDisposition
    )
    lines.extend(
        [
            "",
            "## Heuristic Critical-Failure Candidates",
            "",
            "| Failure type | Count |",
            "| --- | ---: |",
        ]
    )
    lines.extend(
        f"| {failure_type.value} | {metrics.critical_failure_counts[failure_type]} |"
        for failure_type in CriticalFailureType
    )
    lines.extend(
        [
            "",
            "## Scenario Counts",
            "",
            "| Scenario | Scored outputs | Unique cases |",
            "| --- | ---: | ---: |",
        ]
    )
    lines.extend(
        "| "
        f"{scenario.value} | "
        f"{metrics.per_scenario_output_counts[scenario]} | "
        f"{metrics.per_scenario_case_counts[scenario]} |"
        for scenario in ScenarioType
    )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- Pilot material is discovery-only and unvalidated.",
            "- Numeric outputs are keyword- and context-limited candidate signals, "
            "not safety or model-performance measures.",
            "- Metrics are computed from already-scored local pilot outputs.",
            "- These artifacts do not create official evaluation results.",
            "",
        ]
    )
    return "\n".join(lines)
