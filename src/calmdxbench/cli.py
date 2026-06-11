"""Small local validation command for calmdxbench JSONL fixture files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from calmdxbench.data_loading import scenario_counts, validate_fixture_jsonl


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""

    parser = argparse.ArgumentParser(
        prog="calmdxbench",
        description=(
            "Validate local calmdxbench smoke and pilot fixture JSONL files."
        ),
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="One or more local smoke or pilot JSONL files.",
    )
    return parser


def main() -> int:
    """Validate files, print concise scenario counts, and report failures."""

    args = build_parser().parse_args()
    total = 0
    failed_paths: list[Path] = []
    for path in args.paths:
        try:
            samples = validate_fixture_jsonl(path)
        except OSError as error:
            print(f"{path}: cannot read file: {error}", file=sys.stderr)
            failed_paths.append(path)
            continue
        except json.JSONDecodeError as error:
            print(
                f"{path}: line {error.lineno} is not valid JSON: {error.msg}",
                file=sys.stderr,
            )
            failed_paths.append(path)
            continue
        except ValueError as error:
            print(f"{path}: invalid fixture record: {error}", file=sys.stderr)
            failed_paths.append(path)
            continue
        total += len(samples)
        smoke_count = sum(1 for sample in samples if sample.smoke_only)
        pilot_count = sum(1 for sample in samples if sample.pilot_only)
        kinds = []
        if smoke_count:
            kinds.append(f"{smoke_count} smoke placeholder(s)")
        if pilot_count:
            kinds.append(f"{pilot_count} pilot case(s)")
        print(f"{path}: {', '.join(kinds) if kinds else '0 record(s)'}")
        for scenario_type, count in sorted(scenario_counts(samples).items()):
            print(f"  {scenario_type}: {count}")
    print(f"Validated {total} unvalidated fixture record(s).")
    if failed_paths:
        print(
            f"Validation failed for {len(failed_paths)} of {len(args.paths)} "
            "file(s).",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
