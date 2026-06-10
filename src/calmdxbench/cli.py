"""Small local validation command for calmdxbench JSONL smoke examples."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from calmdxbench.data_loading import scenario_counts, validate_smoke_jsonl


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""

    parser = argparse.ArgumentParser(
        prog="calmdxbench",
        description="Validate local calmdxbench smoke-test JSONL files.",
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="One or more local smoke-test JSONL files.",
    )
    return parser


def main() -> int:
    """Validate files, print concise scenario counts, and report failures."""

    args = build_parser().parse_args()
    total = 0
    failed_paths: list[Path] = []
    for path in args.paths:
        try:
            samples = validate_smoke_jsonl(path)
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
            print(f"{path}: invalid smoke record: {error}", file=sys.stderr)
            failed_paths.append(path)
            continue
        total += len(samples)
        print(f"{path}: {len(samples)} smoke placeholder(s)")
        for scenario_type, count in sorted(scenario_counts(samples).items()):
            print(f"  {scenario_type}: {count}")
    print(f"Validated {total} unvalidated smoke placeholder(s).")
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
