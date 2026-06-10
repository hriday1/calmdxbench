"""Small local validation command for calmdxbench JSONL smoke examples."""

from __future__ import annotations

import argparse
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
    """Validate files and print concise scenario counts."""

    args = build_parser().parse_args()
    total = 0
    for path in args.paths:
        samples = validate_smoke_jsonl(path)
        total += len(samples)
        print(f"{path}: {len(samples)} smoke placeholder(s)")
        for scenario_type, count in sorted(scenario_counts(samples).items()):
            print(f"  {scenario_type}: {count}")
    print(f"Validated {total} unvalidated smoke placeholder(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
