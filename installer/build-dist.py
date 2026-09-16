from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

from common import REPO_ROOT, InstallerError, read_version, validate_skill_source


INCLUDED_PATHS = (
    ".gitignore",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.md",
    "SECURITY.md",
    "VERSION",
    "adapters",
    "docs",
    "installer",
    "skill",
)
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", "dist"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def iter_release_files() -> list[Path]:
    files: list[Path] = []
    for item in INCLUDED_PATHS:
        path = REPO_ROOT / item
        if not path.exists():
            continue
        if path.is_file():
            files.append(path)
            continue
        files.extend(
            candidate
            for candidate in path.rglob("*")
            if candidate.is_file()
            and not any(part in EXCLUDED_PARTS for part in candidate.relative_to(REPO_ROOT).parts)
            and candidate.suffix not in EXCLUDED_SUFFIXES
        )
    return sorted(set(files))


def build_archive(output: Path) -> dict:
    validation = validate_skill_source()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = iter_release_files()
    checksums: dict[str, str] = {}

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive_name = path.relative_to(REPO_ROOT).as_posix()
            archive.write(path, archive_name)
            checksums[archive_name] = hashlib.sha256(path.read_bytes()).hexdigest()

        manifest = {
            "name": "Knowledge-Mastery-CoCreators",
            "skill": validation["name"],
            "version": validation["version"],
            "files": checksums,
        }
        archive.writestr(
            "release-manifest.json",
            json.dumps(manifest, ensure_ascii=True, indent=2) + "\n",
        )

    archive_digest = hashlib.sha256(output.read_bytes()).hexdigest()
    return {
        "archive": str(output),
        "version": validation["version"],
        "files": len(files),
        "sha256": archive_digest,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build the source distribution archive for Knowledge-Mastery-CoCreators."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "dist" / "Knowledge-Mastery-CoCreators.zip",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = build_archive(args.output.resolve())
    except InstallerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        print(f"Built: {result['archive']}")
        print(f"Version: {result['version']}")
        print(f"Files: {result['files']}")
        print(f"SHA-256: {result['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
