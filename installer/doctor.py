from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from pathlib import Path

from common import (
    InstallerError,
    command_available,
    inspect_installation,
    list_targets,
    load_adapter,
    read_version,
    resolve_install_root,
    validate_skill_source,
)


def check_target(
    target: str,
    *,
    scope: str,
    project_root: Path,
    destination: Path | None,
) -> dict:
    adapter = load_adapter(target)
    result = {
        "target": target,
        "display_name": adapter.get("display_name", target),
        "adapter_status": adapter.get("status", "unknown"),
        "command": adapter.get("command"),
        "command_found": command_available(adapter.get("command")),
    }
    if target == "generic" and destination is None:
        result["status"] = "skipped"
        result["note"] = "Use --dest to check a generic installation."
        return result
    try:
        root = resolve_install_root(target, scope, project_root, destination)
        result["skills_root"] = str(root)
        result.update(inspect_installation(root / "knowledge-mastery-cocreators"))
    except InstallerError as exc:
        result["status"] = "error"
        result["error"] = str(exc)
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check the local environment and Knowledge-Mastery-CoCreators installations."
    )
    parser.add_argument(
        "--target",
        action="append",
        choices=list_targets(),
        help="Check one target. Repeat to check several. Defaults to all.",
    )
    parser.add_argument("--scope", choices=("user", "project", "custom"), default="user")
    parser.add_argument(
        "--project",
        type=Path,
        default=Path.cwd(),
        help="Project root used by --scope project.",
    )
    parser.add_argument("--dest", type=Path, help="Explicit skills root for generic checks.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable output.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    targets = args.target or list_targets()
    explicit_targets = bool(args.target)

    report: dict = {
        "system": platform.platform(),
        "python": platform.python_version(),
        "python_executable": sys.executable,
        "git": shutil.which("git"),
        "source": {},
        "targets": [],
    }

    exit_code = 0
    try:
        report["source"] = validate_skill_source()
        report["source"]["version_file"] = read_version()
    except InstallerError as exc:
        report["source"] = {"status": "error", "error": str(exc)}
        exit_code = 1

    for target in targets:
        result = check_target(
            target,
            scope=args.scope,
            project_root=args.project,
            destination=args.dest,
        )
        report["targets"].append(result)

        if result["status"] in {"error", "unmanaged", "modified", "different-version", "symlink", "invalid"}:
            exit_code = 1
        if explicit_targets and result["status"] == "not-installed":
            exit_code = 1
        if explicit_targets and target != "generic" and not result.get("command_found"):
            exit_code = 1

    if args.json:
        print(json.dumps(report, ensure_ascii=True, indent=2))
        return exit_code

    print(f"System: {report['system']}")
    print(f"Python: {report['python']} ({report['python_executable']})")
    print(f"Git: {report['git'] or 'not found'}")
    if "error" in report["source"]:
        print(f"Skill source: ERROR - {report['source']['error']}")
    else:
        print(
            f"Skill source: OK - {report['source']['name']} "
            f"v{report['source']['version']}"
        )

    for result in report["targets"]:
        print(
            f"[{result['target']}] {result['status']} "
            f"({result.get('adapter_status', 'unknown')})"
        )
        if result.get("skills_root"):
            print(f"  Path: {result['skills_root']}")
        if result.get("version"):
            print(f"  Installed version: {result['version']}")
        if result.get("command"):
            print(
                f"  Command: {result['command']} "
                f"({'found' if result['command_found'] else 'not found'})"
            )
        if result.get("error"):
            print(f"  Error: {result['error']}")
        if result.get("note"):
            print(f"  Note: {result['note']}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
