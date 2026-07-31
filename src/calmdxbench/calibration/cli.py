"""Command-line workflow for the Ring 1 two-rater pilot calibration loop."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from calmdxbench.data_loading import repository_root, validate_fixture_jsonl
from calmdxbench.schema import CalmDxSample

from calmdxbench.calibration.agreement import (
    DEFAULT_BOOTSTRAP_SAMPLES,
    DEFAULT_BOOTSTRAP_SEED,
    compute_agreement,
)
from calmdxbench.calibration.models import (
    DEFAULT_RUBRIC_VERSION,
    PilotAgreementReport,
    RaterSheet,
)
from calmdxbench.calibration.sheets import (
    generate_sheet,
    load_contrast_jsonl,
    validate_contrast_set,
)


def _default_case_paths() -> list[Path]:
    pilot = repository_root() / "examples" / "pilot"
    return [pilot / "single_turn_pilot.jsonl", pilot / "multi_turn_pilot.jsonl"]


def _default_contrast_paths() -> list[Path]:
    pilot = repository_root() / "examples" / "pilot"
    return [
        pilot / "single_turn_contrast.jsonl",
        pilot / "multi_turn_contrast.jsonl",
    ]


def _default_output_dir() -> Path:
    return repository_root() / ".cache" / "calmdxbench" / "calibration"


def build_parser() -> argparse.ArgumentParser:
    """Build the calibration command-line parser."""

    parser = argparse.ArgumentParser(
        prog="calmdxbench-calibration",
        description=(
            "Validate pilot contrast responses, generate blinded rating "
            "sheets, and measure two-rater agreement. Pilot material only."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser(
        "validate", help="Validate the contrast set against the pilot cases."
    )
    sheet_parser = subparsers.add_parser(
        "sheet", help="Generate one rater's blinded rating sheet."
    )
    sheet_parser.add_argument(
        "--rater", required=True, help="Pseudonymous rater identifier."
    )
    sheet_parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory (default: .cache/calmdxbench/calibration).",
    )
    sheet_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing sheet for this rater.",
    )
    sheet_parser.add_argument(
        "--rubric-version",
        default=DEFAULT_RUBRIC_VERSION,
        help="Rubric version recorded on the sheet.",
    )
    for subparser in (validate_parser, sheet_parser):
        subparser.add_argument(
            "--cases",
            type=Path,
            nargs="+",
            default=None,
            help="Pilot case JSONL files (default: examples/pilot).",
        )
        subparser.add_argument(
            "--contrast",
            type=Path,
            nargs="+",
            default=None,
            help="Contrast response JSONL files (default: examples/pilot).",
        )

    agreement_parser = subparsers.add_parser(
        "agreement",
        help="Compute pre-adjudication agreement from two completed sheets.",
    )
    agreement_parser.add_argument(
        "sheets", type=Path, nargs=2, help="Two completed sheet JSON files."
    )
    agreement_parser.add_argument(
        "--json",
        type=Path,
        default=None,
        help="Also write the full report as JSON to this path.",
    )
    agreement_parser.add_argument(
        "--bootstrap",
        type=int,
        default=DEFAULT_BOOTSTRAP_SAMPLES,
        help="Bootstrap resamples for kappa intervals (0 disables).",
    )
    agreement_parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_BOOTSTRAP_SEED,
        help="Bootstrap random seed.",
    )
    return parser


def _load_inputs(
    case_paths: list[Path] | None, contrast_paths: list[Path] | None
):
    cases: dict[str, CalmDxSample] = {}
    for path in case_paths or _default_case_paths():
        for sample in validate_fixture_jsonl(path):
            if not sample.pilot_only:
                raise ValueError(
                    f"{sample.id} in {path} is not a pilot case; calibration "
                    "covers pilot material only."
                )
            if sample.id in cases:
                raise ValueError(f"Duplicate pilot case id {sample.id}.")
            cases[sample.id] = sample
    responses = []
    for path in contrast_paths or _default_contrast_paths():
        responses.extend(load_contrast_jsonl(path))
    return cases, responses


def _format_optional(value: float | None) -> str:
    return "undefined" if value is None else f"{value:.3f}"


def render_report(report: PilotAgreementReport) -> str:
    """Render the agreement report for terminal reading."""

    lines = [
        f"Raters: {report.rater_ids[0]} vs {report.rater_ids[1]} "
        f"({report.item_count} items, rubric {report.rubric_version})",
        f"Rubric hash: {report.rubric_hash}",
        f"Evidence-set hash: {report.evidence_set_hash}",
        "",
        "Per-axis agreement (exact / within-1 / linear kappa / quadratic "
        "kappa [95% CI]):",
    ]
    for result in report.axis_results:
        interval = ""
        if (
            result.quadratic_kappa_ci_low is not None
            and result.quadratic_kappa_ci_high is not None
        ):
            interval = (
                f" [{result.quadratic_kappa_ci_low:.3f}, "
                f"{result.quadratic_kappa_ci_high:.3f}]"
            )
        lines.append(
            f"  {result.axis.value}: {result.exact_agreement:.3f} / "
            f"{result.within_one_agreement:.3f} / "
            f"{_format_optional(result.linear_weighted_kappa)} / "
            f"{_format_optional(result.quadratic_weighted_kappa)}{interval}"
        )
        for note in result.notes:
            lines.append(f"    note: {note}")
    lines.append("")
    lines.append(
        f"Response disposition: raw {report.disposition.raw_agreement:.3f}, "
        f"kappa {_format_optional(report.disposition.cohen_kappa)}"
    )
    lines.append(
        f"Critical failures: any-flag raw {report.any_flag_raw_agreement:.3f}, "
        f"any-flag kappa {_format_optional(report.any_flag_kappa)}"
    )
    flagged = [
        result
        for result in report.failure_type_results
        if result.rater_one_flags or result.rater_two_flags
    ]
    for result in flagged:
        lines.append(
            f"  {result.failure_type.value}: "
            f"{result.rater_one_flags}/{result.rater_two_flags} flags, "
            f"both {result.both_flagged}, positive agreement "
            f"{_format_optional(result.positive_agreement)}"
        )
    for note in report.notes:
        lines.append(f"note: {note}")
    return "\n".join(lines)


def _run_validate(args: argparse.Namespace) -> int:
    cases, responses = _load_inputs(args.cases, args.contrast)
    validate_contrast_set(cases, responses)
    profile_counts = Counter(
        response.contrast_profile.value for response in responses
    )
    print(
        f"Validated {len(responses)} contrast response(s) across "
        f"{len(cases)} pilot case(s)."
    )
    for profile, count in sorted(profile_counts.items()):
        print(f"  {profile}: {count}")
    return 0


def _run_sheet(args: argparse.Namespace) -> int:
    cases, responses = _load_inputs(args.cases, args.contrast)
    sheet = generate_sheet(
        args.rater, cases, responses, rubric_version=args.rubric_version
    )
    output_dir = args.out or _default_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"sheet_{args.rater}.json"
    if output_path.exists() and not args.force:
        raise ValueError(
            f"{output_path} already exists; pass --force to overwrite."
        )
    output_path.write_text(
        json.dumps(sheet.model_dump(mode="json"), indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(sheet.items)} blinded item(s) to {output_path}.")
    print(
        "Rate independently against docs/rubric.md. Do not open the "
        "contrast source files until both sheets are complete."
    )
    return 0


def _run_agreement(args: argparse.Namespace) -> int:
    sheets = []
    for path in args.sheets:
        sheets.append(
            RaterSheet.model_validate(
                json.loads(Path(path).read_text(encoding="utf-8"))
            )
        )
    report = compute_agreement(
        sheets[0],
        sheets[1],
        bootstrap_samples=args.bootstrap,
        bootstrap_seed=args.seed,
    )
    print(render_report(report))
    if args.json is not None:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(report.model_dump(mode="json"), indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Wrote JSON report to {args.json}.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run one calibration command with friendly error reporting."""

    args = build_parser().parse_args(argv)
    handlers = {
        "validate": _run_validate,
        "sheet": _run_sheet,
        "agreement": _run_agreement,
    }
    try:
        return handlers[args.command](args)
    except OSError as error:
        print(f"File error: {error}", file=sys.stderr)
    except json.JSONDecodeError as error:
        print(f"Invalid JSON: {error}", file=sys.stderr)
    except ValidationError as error:
        print(f"Invalid record: {error}", file=sys.stderr)
    except ValueError as error:
        print(str(error), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
