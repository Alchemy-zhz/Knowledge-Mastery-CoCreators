from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import InstallerError, list_targets, uninstall_skill


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Uninstall an installation created by Knowledge-Mastery-CoCreators."
    )
    parser.add_argument("--target", required=True, choices=list_targets())
    parser.add_argument("--scope", choices=("user", "project", "custom"), default="user")
    parser.add_argument(
        "--project",
        type=Path,
        default=Path.cwd(),
        help="Project root used by --scope project.",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        help="Explicit skills root. Required for --target generic.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Show the planned change only.")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable result.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = uninstall_skill(
            target=args.target,
            scope=args.scope,
            project_root=args.project,
            destination=args.dest,
            dry_run=args.dry_run,
            log=(lambda _message: None) if args.json else print,
        )
    except InstallerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
