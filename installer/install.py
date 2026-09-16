from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import InstallerError, install_skill, list_targets


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install Knowledge-Mastery-CoCreators for a supported agent target."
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
    parser.add_argument("--upgrade", action="store_true", help="Replace a managed installation.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Back up and replace an existing unmanaged directory.",
    )
    parser.add_argument("--json", action="store_true", help="Print a machine-readable result.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = install_skill(
            target=args.target,
            scope=args.scope,
            project_root=args.project,
            destination=args.dest,
            dry_run=args.dry_run,
            upgrade=args.upgrade,
            force=args.force,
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
