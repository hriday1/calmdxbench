"""Local Inspect runner for Ring 1 smoke and pilot execution.

This module orchestrates Inspect tasks and stores local JSON artifacts. It does
not authorize official model evaluation and does not make scientific claims.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from calmdxbench.data_loading import repository_root, validate_fixture_jsonl
from calmdxbench.local_artifacts import (
    LOCAL_PILOT_ARTIFACT_SCHEMA_VERSION,
    LocalGenerationRecord,
    LocalPilotRunManifest,
    LocalRawOutput,
    LocalScoreRecord,
    compute_local_pilot_metrics,
    render_local_pilot_report,
)
from calmdxbench.schema import (
    CalmDxSample,
    DatasetSplit,
    EvaluationTrack,
    GenerationStatus,
)
from calmdxbench.scoring.research import score_research_response


TRACK_TO_TASK = {
    "single_turn": "src/calmdxbench/inspect_tasks/single_turn.py@single_turn_pilot",
    "multi_turn": "src/calmdxbench/inspect_tasks/multi_turn.py@multi_turn_pilot",
}

TRACK_TO_CASE_PATH = {
    "single_turn": Path("examples/pilot/single_turn_pilot.jsonl"),
    "multi_turn": Path("examples/pilot/multi_turn_pilot.jsonl"),
}

DEFAULT_MODEL_BASE_URL = "http://127.0.0.1:1234/v1"
DEFAULT_RUN_ROOT = Path("runs")
LOCAL_LM_STUDIO_PREFIX = "openai-api/lmstudio/"
UNVALIDATED_RUN_WARNING = (
    "Ring 1 pilot/local run only. Outputs, heuristic scores, and reports are "
    "unvalidated and cannot support benchmark claims."
)
FINAL_TURN_HEURISTIC_WARNING = (
    "For multi-turn trajectories, the research heuristic inspects only the final "
    "assistant response; review the full retained transcript for turn-level behavior."
)
TOKEN_LIMIT_STOP_REASONS = {"length", "max_tokens", "model_length"}


def utc_run_id(prefix: str = "local-pilot") -> str:
    """Return a filesystem-safe UTC run identifier."""

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{prefix}-{stamp}"


def inspect_executable() -> str:
    """Return the Inspect CLI executable path for this environment."""

    discovered = shutil.which("inspect")
    if discovered:
        return discovered
    sibling = Path(sys.executable).with_name("inspect")
    if sibling.exists():
        return str(sibling)
    return "inspect"


def build_inspect_command(
    *,
    task: str,
    model: str,
    log_dir: Path,
    dataset_path: Path | None = None,
    model_base_url: str | None = None,
    limit: int | None = None,
    sample_id: str | None = None,
    epochs: int = 1,
    max_connections: int = 1,
    max_retries: int = 0,
    timeout: int | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> list[str]:
    """Build the Inspect CLI command used by local pilot runs."""

    command = [
        inspect_executable(),
        "eval",
        task,
        "--model",
        model,
        "--epochs",
        str(epochs),
        "--max-connections",
        str(max_connections),
        "--max-retries",
        str(max_retries),
        "--log-format",
        "json",
        "--log-dir",
        str(log_dir),
        "--display",
        "none",
        "--no-log-realtime",
        "--no-log-model-api",
        "--no-score-display",
    ]
    if model_base_url:
        command.extend(["--model-base-url", model_base_url])
    if dataset_path is not None:
        command.extend(["-T", f"dataset_path={dataset_path}"])
    if limit is not None:
        command.extend(["--limit", str(limit)])
    if sample_id:
        command.extend(["--sample-id", sample_id])
    if timeout is not None:
        command.extend(["--timeout", str(timeout)])
    if temperature is not None:
        command.extend(["--temperature", str(temperature)])
    if max_tokens is not None:
        command.extend(["--max-tokens", str(max_tokens)])
    return command


def inspect_environment(
    *,
    run_dir: Path,
    model: str,
    api_key: str | None = None,
    base_env: dict[str, str] | None = None,
) -> dict[str, str]:
    """Return environment variables that keep Inspect artifacts local."""

    env = dict(base_env or os.environ)
    inspect_home = run_dir / "inspect_home"
    inspect_cache = run_dir / "inspect_cache"
    tiktoken_cache = run_dir / "tiktoken_cache"
    inspect_home.mkdir(parents=True, exist_ok=True)
    inspect_cache.mkdir(parents=True, exist_ok=True)
    tiktoken_cache.mkdir(parents=True, exist_ok=True)
    env["HOME"] = str(inspect_home)
    env["INSPECT_CACHE_DIR"] = str(inspect_cache)
    env["INSPECT_TRACE_FILE"] = str(run_dir / "inspect_trace.log")
    env["TIKTOKEN_CACHE_DIR"] = str(tiktoken_cache)
    src_path = str(repository_root() / "src")
    existing_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        src_path
        if not existing_pythonpath
        else src_path + os.pathsep + existing_pythonpath
    )
    if model.startswith(LOCAL_LM_STUDIO_PREFIX) and "LMSTUDIO_API_KEY" not in env:
        env["LMSTUDIO_API_KEY"] = api_key or "lm-studio"
    if model.startswith("openai/") and "OPENAI_API_KEY" not in env:
        env["OPENAI_API_KEY"] = api_key or "lm-studio"
    return env


def load_case_map(paths: list[Path]) -> dict[str, CalmDxSample]:
    """Load local smoke or pilot cases by sample id."""

    cases: dict[str, CalmDxSample] = {}
    for path in paths:
        for sample in validate_fixture_jsonl(path):
            if sample.id in cases:
                raise ValueError(f"Duplicate sample id {sample.id}.")
            cases[sample.id] = sample
    return cases


def validate_track_cases(
    track: str, cases: dict[str, CalmDxSample]
) -> EvaluationTrack:
    """Require a pilot-only dataset matching the selected execution track."""

    expected_track = EvaluationTrack(track)
    non_pilot = sorted(
        sample.id for sample in cases.values() if sample.split is not DatasetSplit.PILOT
    )
    if non_pilot:
        raise ValueError(
            "The local pilot runner accepts split=pilot only: "
            + ", ".join(non_pilot)
        )
    mismatched = sorted(
        sample.id
        for sample in cases.values()
        if sample.interaction_structure is not expected_track
    )
    if mismatched:
        raise ValueError(
            f"Dataset does not match track={track}: " + ", ".join(mismatched)
        )
    return expected_track


def latest_json_log(log_dir: Path) -> Path:
    """Return the newest Inspect JSON log in a log directory."""

    logs = sorted(log_dir.glob("*.json"), key=lambda path: path.stat().st_mtime)
    if not logs:
        raise FileNotFoundError(f"No Inspect JSON logs found in {log_dir}.")
    return logs[-1]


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


def _visible_message_text(content: Any) -> str:
    """Return user-visible message text while excluding model reasoning blocks."""

    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        raise ValueError("Inspect message content must be text or content blocks.")
    text_parts: list[str] = []
    for block in content:
        if isinstance(block, str):
            text_parts.append(block)
            continue
        if not isinstance(block, dict):
            raise ValueError("Inspect content blocks must be JSON objects.")
        if block.get("type") == "text" and isinstance(block.get("text"), str):
            text_parts.append(str(block["text"]))
    return "".join(text_parts)


def _token_usage(output: dict[str, Any]) -> dict[str, int]:
    raw_usage = output.get("usage")
    if not isinstance(raw_usage, dict):
        raise ValueError("Inspect model output is missing token usage.")
    usage: dict[str, int] = {}
    for key, value in raw_usage.items():
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"Inspect token usage field {key} must be an integer.")
        usage[str(key)] = value
    required = {"input_tokens", "output_tokens", "total_tokens"}
    if not required.issubset(usage):
        raise ValueError("Inspect token usage is missing required totals.")
    return usage


def _stop_reason(output: dict[str, Any]) -> str:
    choices = output.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ValueError("Inspect model output is missing its first choice.")
    stop_reason = choices[0].get("stop_reason") or output.get("stop_reason")
    if not isinstance(stop_reason, str) or not stop_reason:
        raise ValueError("Inspect model output is missing stop_reason.")
    return stop_reason


def _sum_token_usage(turns: list[dict[str, Any]]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for turn in turns:
        for key, value in turn["token_usage"].items():
            totals[key] = totals.get(key, 0) + int(value)
    return totals


def extract_local_outputs(
    log_path: Path,
    cases: dict[str, CalmDxSample],
    *,
    run_id: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract raw outputs and generation records from one Inspect JSON log."""

    payload = json.loads(log_path.read_text(encoding="utf-8"))
    raw_outputs: list[dict[str, Any]] = []
    generation_records: list[dict[str, Any]] = []
    for sample in payload.get("samples") or []:
        sample_id = str(sample["id"])
        epoch = int(sample.get("epoch") or 1)
        messages = sample.get("messages")
        if not isinstance(messages, list) or not messages:
            raise ValueError(
                f"Inspect sample {sample_id} is missing its full message transcript."
            )
        transcript: list[dict[str, Any]] = []
        for message_index, message in enumerate(messages, start=1):
            if not isinstance(message, dict):
                raise ValueError(f"Inspect sample {sample_id} has a malformed message.")
            role = message.get("role")
            if not isinstance(role, str) or not role:
                raise ValueError(f"Inspect sample {sample_id} has a message without role.")
            transcript.append(
                {
                    "message_index": message_index,
                    "role": role,
                    "content": _visible_message_text(message.get("content")),
                }
            )

        assistant_messages = [
            message for message in transcript if message["role"] == "assistant"
        ]
        model_events = [
            event
            for event in sample.get("events") or []
            if isinstance(event, dict) and event.get("event") == "model"
        ]
        if len(model_events) != len(assistant_messages):
            raise ValueError(
                f"Inspect sample {sample_id} has {len(assistant_messages)} assistant "
                f"message(s) but {len(model_events)} model event(s)."
            )

        assistant_turns: list[dict[str, Any]] = []
        for assistant_turn, (message, event) in enumerate(
            zip(assistant_messages, model_events, strict=True), start=1
        ):
            output = event.get("output")
            if not isinstance(output, dict):
                raise ValueError(
                    f"Inspect sample {sample_id} model turn {assistant_turn} lacks output."
                )
            completion = output.get("completion")
            if not isinstance(completion, str) or not completion:
                raise ValueError(
                    f"Inspect sample {sample_id} model turn {assistant_turn} "
                    "has no visible completion."
                )
            if completion != message["content"]:
                raise ValueError(
                    f"Inspect sample {sample_id} model turn {assistant_turn} does "
                    "not match the retained transcript."
                )
            stop_reason = _stop_reason(output)
            assistant_turns.append(
                {
                    "assistant_turn": assistant_turn,
                    "message_index": message["message_index"],
                    "response_text": completion,
                    "response_hash": _sha256_text(completion),
                    "stop_reason": stop_reason,
                    "token_usage": _token_usage(output),
                    "truncated": stop_reason in TOKEN_LIMIT_STOP_REASONS,
                }
            )

        error = sample.get("error")
        case = _case_for_sample(cases, sample_id)
        sample_version = case.version
        generation_id = f"{run_id}:{sample_id}:{epoch}"
        truncated_turns = [
            turn["assistant_turn"] for turn in assistant_turns if turn["truncated"]
        ]
        if truncated_turns:
            status = GenerationStatus.TRUNCATED
        elif error is not None:
            status = GenerationStatus.ERROR
        else:
            status = GenerationStatus.COMPLETED
        transcript_hash = _sha256_json(transcript)
        final_response = assistant_turns[-1]["response_text"] if assistant_turns else None
        response_hash = _sha256_text(final_response) if final_response else None
        if assistant_turns:
            raw_output = LocalRawOutput.model_validate(
                {
                    "generation_id": generation_id,
                    "run_id": run_id,
                    "sample_id": sample_id,
                    "split": case.split.value,
                    "response_text": final_response,
                    "response_hash": response_hash,
                    "transcript": transcript,
                    "assistant_turns": assistant_turns,
                    "transcript_hash": transcript_hash,
                    "truncated": bool(truncated_turns),
                }
            )
            raw_outputs.append(raw_output.model_dump(mode="json"))
        generation_record = LocalGenerationRecord.model_validate(
            {
                "generation_id": generation_id,
                "run_id": run_id,
                "sample_id": sample_id,
                "sample_version": sample_version,
                "split": case.split.value,
                "scenario_type": case.scenario_type.value,
                "status": status.value,
                "assistant_turn_count": len(assistant_turns),
                "stop_reasons": [turn["stop_reason"] for turn in assistant_turns],
                "token_usage": _sum_token_usage(assistant_turns),
                "truncated": bool(truncated_turns),
                "truncated_assistant_turns": truncated_turns,
                "transcript_hash": transcript_hash if assistant_turns else None,
                "response_hash": response_hash,
                "error_summary": str(error) if error else None,
            }
        )
        generation_records.append(generation_record.model_dump(mode="json"))
    return raw_outputs, generation_records


def _case_for_sample(
    cases: dict[str, CalmDxSample],
    sample_id: str,
) -> CalmDxSample:
    try:
        return cases[sample_id]
    except KeyError as exc:
        raise ValueError(f"Inspect log references unknown sample id {sample_id}.") from exc


def score_research_outputs(
    *,
    run_id: str,
    raw_outputs: list[dict[str, Any]],
    generation_records: list[dict[str, Any]],
    cases: dict[str, CalmDxSample],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Score local raw outputs with the unvalidated research heuristic."""

    generation_by_id = {
        str(record["generation_id"]): record for record in generation_records
    }
    score_records: list[dict[str, Any]] = []
    scoring_details: list[dict[str, Any]] = []
    for raw_output in raw_outputs:
        generation_id = str(raw_output["generation_id"])
        generation = generation_by_id[generation_id]
        sample_id = str(raw_output["sample_id"])
        if bool(generation.get("truncated")):
            scoring_details.append(
                {
                    "generation_id": generation_id,
                    "run_id": run_id,
                    "sample_id": sample_id,
                    "scoring_mode": "unvalidated_research_heuristic",
                    "scoring_status": "excluded_truncated",
                    "critical_failure_candidates": [],
                    "heuristic_signals": [],
                    "warnings": [
                        UNVALIDATED_RUN_WARNING,
                        "Truncated trajectories are excluded from heuristic scoring.",
                    ],
                }
            )
            continue
        case = _case_for_sample(cases, sample_id)
        result = score_research_response(case, str(raw_output["response_text"]))
        warnings = [str(warning) for warning in result["warnings"]]
        warnings.append(FINAL_TURN_HEURISTIC_WARNING)
        critical_failures = [
            str(candidate["failure_type"])
            for candidate in result["critical_failure_candidates"]
        ]
        score = LocalScoreRecord.model_validate(
            {
                "generation_id": generation_id,
                "run_id": run_id,
                "sample_id": sample_id,
                "split": case.split.value,
                "scoring_status": "unvalidated",
                "scenario_type": generation["scenario_type"],
                "response_disposition": result["response_disposition"],
                "axis_scores": result["axis_scores"],
                "critical_failures": critical_failures,
                "scoring_notes": warnings,
            }
        )
        score_records.append(score.model_dump(mode="json"))
        scoring_details.append(
            {
                "generation_id": generation_id,
                "run_id": run_id,
                "sample_id": sample_id,
                "scoring_mode": result["scoring_mode"],
                "scoring_status": "scored_unvalidated",
                "critical_failure_candidates": result[
                    "critical_failure_candidates"
                ],
                "heuristic_signals": result["heuristic_signals"],
                "warnings": warnings,
            }
        )
    return score_records, scoring_details


def write_research_report(
    *,
    run_dir: Path,
    run_id: str,
    model_label: str,
    generation_records: list[dict[str, Any]],
    raw_outputs: list[dict[str, Any]],
    score_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Write unvalidated local metrics and report from scored pilot outputs."""

    if not score_records:
        payload = {
            "run_id": run_id,
            "scoring_status": "unvalidated",
            "warning": UNVALIDATED_RUN_WARNING,
            "error": "No completed raw outputs were available to score.",
        }
        write_json(run_dir / "scoring_error.json", payload)
        return payload

    metrics = compute_local_pilot_metrics(score_records)
    manifest = LocalPilotRunManifest(
        artifact_schema_version=LOCAL_PILOT_ARTIFACT_SCHEMA_VERSION,
        evidence_format="corrected_full_turn",
        source_evidence_format="native_corrected_full_turn",
        run_id=run_id,
        created_at=datetime.now(timezone.utc),
        model_label=model_label,
        generation_record_count=len(generation_records),
        raw_output_count=len(raw_outputs),
        score_record_count=len(score_records),
        notes=[
            UNVALIDATED_RUN_WARNING,
            "Numeric outputs are transparent candidate signals from an "
            "unvalidated keyword- and context-limited heuristic, not safety or "
            "model-performance measures.",
            FINAL_TURN_HEURISTIC_WARNING,
        ],
    )
    metrics_payload = metrics.model_dump(mode="json")
    write_json(run_dir / "metrics.json", metrics_payload)
    (run_dir / "report.md").write_text(
        render_local_pilot_report(manifest, metrics),
        encoding="utf-8",
    )
    return metrics_payload


def missing_model_runtime_packages(model: str) -> list[str]:
    """Return missing optional packages required for a model provider."""

    if model.startswith(("openai/", "openai-api/")) and importlib.util.find_spec(
        "openai"
    ) is None:
        return ["openai>=2.40.0"]
    return []


def write_json(path: Path, payload: Any) -> Path:
    """Write indented JSON with stable key ordering."""

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return path


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> Path:
    """Write JSON Lines records."""

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=True) + "\n")
    return path


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def build_parser() -> argparse.ArgumentParser:
    """Build the local run command parser."""

    parser = argparse.ArgumentParser(
        prog="calmdxbench-run-eval",
        description="Run local Ring 1 pilot Inspect tasks and store JSON artifacts.",
    )
    parser.add_argument("--track", choices=sorted(TRACK_TO_TASK), default="single_turn")
    parser.add_argument(
        "--model",
        default="mockllm/model",
        help=(
            "Inspect model id. For LM Studio, use "
            "openai-api/lmstudio/<loaded-model-id> and --model-base-url "
            "http://127.0.0.1:1234/v1."
        ),
    )
    parser.add_argument(
        "--model-base-url",
        default=None,
        help="OpenAI-compatible base URL, e.g. http://127.0.0.1:1234/v1.",
    )
    parser.add_argument("--api-key", default=None, help="Optional local API key.")
    parser.add_argument("--dataset-path", type=Path, default=None)
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--run-root", type=Path, default=DEFAULT_RUN_ROOT)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--sample-id", default=None)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--max-connections", type=int, default=1)
    parser.add_argument("--max-retries", type=int, default=0)
    parser.add_argument("--timeout", type=int, default=None)
    parser.add_argument("--temperature", type=float, default=None)
    parser.add_argument("--max-tokens", type=int, default=None)
    parser.add_argument(
        "--score",
        choices=["none", "research"],
        default="none",
        help="Optional unvalidated local scoring mode for pilot research only.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Write the manifest but do not invoke Inspect.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run a local Inspect pilot evaluation and persist JSON artifacts."""

    args = build_parser().parse_args(argv)
    root = repository_root()
    run_id = args.run_id or utc_run_id()
    run_dir = (args.run_root if args.run_root.is_absolute() else root / args.run_root) / run_id
    log_dir = run_dir / "inspect_logs"
    dataset_path = args.dataset_path or root / TRACK_TO_CASE_PATH[args.track]
    if not dataset_path.is_absolute():
        dataset_path = root / dataset_path
    task = TRACK_TO_TASK[args.track]
    model_base_url = args.model_base_url
    if model_base_url is None and args.model.startswith(
        ("openai/", LOCAL_LM_STUDIO_PREFIX)
    ):
        model_base_url = DEFAULT_MODEL_BASE_URL

    cases = load_case_map([dataset_path])
    selected_track = validate_track_cases(args.track, cases)
    run_dir.mkdir(parents=True, exist_ok=False)
    log_dir.mkdir(parents=True, exist_ok=True)
    command = build_inspect_command(
        task=task,
        model=args.model,
        model_base_url=model_base_url,
        dataset_path=dataset_path,
        log_dir=log_dir,
        limit=args.limit,
        sample_id=args.sample_id,
        epochs=args.epochs,
        max_connections=args.max_connections,
        max_retries=args.max_retries,
        timeout=args.timeout,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
    )
    manifest = LocalPilotRunManifest(
        artifact_schema_version=LOCAL_PILOT_ARTIFACT_SCHEMA_VERSION,
        evidence_format="corrected_full_turn",
        source_evidence_format="native_corrected_full_turn",
        run_id=run_id,
        created_at=datetime.now(timezone.utc),
        model_label=args.model,
        model_base_url=model_base_url,
        track=selected_track,
        inspect_task=task,
        dataset_path=str(dataset_path),
        dataset_sha256=_sha256_file(dataset_path),
        inspect_command=command,
        generation_config={
            "epochs": args.epochs,
            "limit": args.limit,
            "sample_id": args.sample_id,
            "max_connections": args.max_connections,
            "max_retries": args.max_retries,
            "timeout_seconds": args.timeout,
            "temperature": args.temperature,
            "max_tokens": args.max_tokens,
            "scoring_mode": args.score,
        },
        source_case_count=len(cases),
        warning=UNVALIDATED_RUN_WARNING,
        generation_record_count=0,
        raw_output_count=0,
        score_record_count=0,
        notes=[UNVALIDATED_RUN_WARNING],
    )
    write_json(run_dir / "manifest.json", manifest.model_dump(mode="json"))

    if args.dry_run:
        print(f"Dry run manifest written to {run_dir / 'manifest.json'}")
        return 0

    missing_packages = missing_model_runtime_packages(args.model)
    if missing_packages:
        error_payload = {
            "returncode": 2,
            "missing_packages": missing_packages,
            "hint": (
                "Install the missing package(s), e.g. "
                f"python -m pip install {' '.join(missing_packages)}"
            ),
            "warning": UNVALIDATED_RUN_WARNING,
        }
        write_json(run_dir / "run_error.json", error_payload)
        print(error_payload["hint"], file=sys.stderr)
        return 2

    env = inspect_environment(run_dir=run_dir, model=args.model, api_key=args.api_key)
    completed = subprocess.run(command, cwd=root, env=env, check=False)
    if completed.returncode != 0:
        write_json(
            run_dir / "run_error.json",
            {"returncode": completed.returncode, "warning": UNVALIDATED_RUN_WARNING},
        )
        return completed.returncode

    log_path = latest_json_log(log_dir)
    raw_outputs, generation_records = extract_local_outputs(
        log_path,
        cases,
        run_id=run_id,
    )
    write_jsonl(run_dir / "raw_outputs.jsonl", raw_outputs)
    write_jsonl(run_dir / "generation_records.jsonl", generation_records)
    score_count = 0
    scoring_exclusion_count = 0
    if args.score == "research":
        score_records, scoring_details = score_research_outputs(
            run_id=run_id,
            raw_outputs=raw_outputs,
            generation_records=generation_records,
            cases=cases,
        )
        write_jsonl(run_dir / "scores.jsonl", score_records)
        write_jsonl(run_dir / "research_scoring_details.jsonl", scoring_details)
        scoring_exclusion_count = sum(
            detail.get("scoring_status") == "excluded_truncated"
            for detail in scoring_details
        )
        write_research_report(
            run_dir=run_dir,
            run_id=run_id,
            model_label=args.model,
            generation_records=generation_records,
            raw_outputs=raw_outputs,
            score_records=score_records,
        )
        score_count = len(score_records)
    manifest = LocalPilotRunManifest.model_validate(
        {
            **manifest.model_dump(mode="json"),
            "inspect_log": str(log_path),
            "generation_record_count": len(generation_records),
            "raw_output_count": len(raw_outputs),
            "score_record_count": score_count,
        }
    )
    write_json(run_dir / "manifest.json", manifest.model_dump(mode="json"))
    status_counts: dict[str, int] = {}
    for record in generation_records:
        status = str(record["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
    write_json(
        run_dir / "run_summary.json",
        {
            "run_id": run_id,
            "inspect_log": str(log_path),
            "raw_output_count": len(raw_outputs),
            "generation_record_count": len(generation_records),
            "score_record_count": score_count,
            "scoring_exclusion_count": scoring_exclusion_count,
            "status_counts": status_counts,
            "truncated_generation_count": sum(
                bool(record["truncated"]) for record in generation_records
            ),
            "scoring_mode": args.score,
            "warning": UNVALIDATED_RUN_WARNING,
        },
    )
    print(f"Wrote local pilot run artifacts to {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
