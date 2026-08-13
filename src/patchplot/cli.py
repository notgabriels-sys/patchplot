from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .build import BuildError, build_patchplot
from .check import check_plan


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    arguments = parser.parse_args(argv)

    if arguments.command == "check":
        report = check_plan(arguments.source)
        if arguments.json:
            print(json.dumps(report.as_dict(), ensure_ascii=False, sort_keys=True))
        elif report.ok:
            plan = report.plan
            assert plan is not None
            print(
                f"OK: declared live rig for {plan.show.artist!s} contains "
                f"{len(plan.stations)} station(s) and {len(plan.inputs)} input(s)."
            )
            print(f"Status: {report.public_status}.")
        else:
            for error in report.errors:
                print(f"ERROR: {error}")
        return 0 if report.ok else 1

    if arguments.command == "build":
        try:
            result = build_patchplot(arguments.source, arguments.output)
        except BuildError as error:
            print(f"ERROR: {error}")
            return 1
        print(f"Built Patchplot packet: {result.output_dir}")
        print(f"Status: {check_plan(arguments.source).public_status}.")
        return 0

    parser.error(f"unsupported command: {arguments.command}")
    return 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="patchplot",
        description="Validate a declared live rig and build a static artist-side patch packet.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="validate a local patch-plot TOML file")
    check_parser.add_argument("source", type=Path, help="path to a patch-plot TOML file")
    check_parser.add_argument("--json", action="store_true", help="print a machine-readable report")

    build_parser = subparsers.add_parser("build", help="build a new static patch packet")
    build_parser.add_argument("source", type=Path, help="path to a patch-plot TOML file")
    build_parser.add_argument("--output", required=True, type=Path, help="new output directory")
    return parser


if __name__ == "__main__":
    raise SystemExit(main())
