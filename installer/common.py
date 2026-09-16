from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
SKILL_SOURCE = REPO_ROOT / "skill" / "knowledge-mastery-cocreators"
ADAPTERS_ROOT = REPO_ROOT / "adapters"
CATALOG_PATH = ADAPTERS_ROOT / "catalog.json"
VERSION_PATH = REPO_ROOT / "VERSION"
MANAGED_MARKER = ".kmc-managed.json"
SKILL_NAME = "knowledge-mastery-cocreators"


class InstallerError(RuntimeError):
    """Raised for invalid targets or unsafe installation changes."""


def read_version() -> str:
    if not VERSION_PATH.is_file():
        raise InstallerError(f"Version file not found: {VERSION_PATH}")
    version = VERSION_PATH.read_text(encoding="utf-8").strip()
    if not version:
        raise InstallerError(f"Version file is empty: {VERSION_PATH}")
    return version


def read_skill_frontmatter(path: Path = SKILL_SOURCE / "SKILL.md") -> dict[str, str]:
    if not path.is_file():
        raise InstallerError(f"SKILL.md not found: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise InstallerError(f"SKILL.md must start with YAML frontmatter: {path}")

    try:
        end = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise InstallerError(f"SKILL.md frontmatter is not closed: {path}") from exc

    values: dict[str, str] = {}
    for raw_line in lines[1:end]:
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and value and not raw_line.startswith((" ", "\t")):
            values[key] = value

    for required in ("name", "description"):
        if not values.get(required):
            raise InstallerError(f"SKILL.md is missing required frontmatter field: {required}")
    return values


def validate_skill_source() -> dict[str, Any]:
    frontmatter = read_skill_frontmatter()
    if frontmatter["name"] != SKILL_NAME:
        raise InstallerError(
            f"Skill name mismatch: expected {SKILL_NAME!r}, found {frontmatter['name']!r}"
        )
    if SKILL_SOURCE.name != frontmatter["name"]:
        raise InstallerError(
            f"Skill directory must match frontmatter name: {SKILL_SOURCE.name!r} != {frontmatter['name']!r}"
        )
    return {
        "name": frontmatter["name"],
        "version": read_version(),
        "description": frontmatter["description"],
    }


def load_catalog() -> dict[str, Any]:
    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InstallerError(f"Adapter catalog not found: {CATALOG_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise InstallerError(f"Invalid adapter catalog JSON: {exc}") from exc

    if catalog.get("schema_version") != 1:
        raise InstallerError("Unsupported adapter catalog schema_version")
    if catalog.get("skill_name") != SKILL_NAME:
        raise InstallerError("Adapter catalog skill_name does not match the core skill")
    return catalog


def list_targets() -> list[str]:
    return [entry["id"] for entry in load_catalog()["adapters"]]


def load_adapter(target: str) -> dict[str, Any]:
    adapter_entry = next(
        (entry for entry in load_catalog()["adapters"] if entry["id"] == target),
        None,
    )
    if adapter_entry is None:
        available = ", ".join(list_targets())
        raise InstallerError(f"Unknown target {target!r}. Available targets: {available}")

    manifest_path = (ADAPTERS_ROOT / adapter_entry["manifest"]).resolve()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InstallerError(f"Adapter manifest not found: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise InstallerError(f"Invalid adapter manifest {manifest_path}: {exc}") from exc

    if manifest.get("id") != target:
        raise InstallerError(f"Adapter id mismatch in {manifest_path}")
    manifest["_manifest_dir"] = str(manifest_path.parent)
    return manifest


def resolve_install_root(
    target: str,
    scope: str,
    project_root: Path | None,
    destination: Path | None,
) -> Path:
    if scope not in {"user", "project", "custom"}:
        raise InstallerError(f"Unsupported scope: {scope}")

    adapter = load_adapter(target)

    if destination is not None:
        return destination.expanduser().resolve()

    path_value = adapter.get("scope_paths", {}).get(scope)
    if not path_value:
        if target == "generic":
            raise InstallerError("The generic target requires --dest <directory>")
        raise InstallerError(f"Adapter {target!r} does not support scope {scope!r}")

    if scope == "project":
        root = (project_root or Path.cwd()).expanduser().resolve()
        return (root / path_value).resolve()

    return Path(os.path.expandvars(path_value)).expanduser().resolve()


def hash_tree(root: Path, excluded_names: set[str] | None = None) -> str:
    excluded_names = excluded_names or set()
    if not root.is_dir():
        raise InstallerError(f"Directory not found: {root}")

    digest = hashlib.sha256()
    paths = (item for item in root.rglob("*") if item.is_file())
    for path in sorted(paths, key=lambda item: item.relative_to(root).as_posix()):
        relative = path.relative_to(root)
        if any(part in excluded_names for part in relative.parts):
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def read_marker(skill_dir: Path) -> dict[str, Any] | None:
    marker_path = skill_dir / MANAGED_MARKER
    if not marker_path.is_file():
        return None
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if marker.get("skill") != SKILL_NAME:
        return None
    return marker


def _safe_relative_destination(value: str) -> Path:
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise InstallerError(f"Unsafe adapter destination path: {value}")
    return relative


def _adapter_overlay_files(adapter: dict[str, Any]) -> list[tuple[Path, Path]]:
    adapter_dir = Path(adapter["_manifest_dir"])
    files: list[tuple[Path, Path]] = []
    for item in adapter.get("files", []):
        source = (adapter_dir / _safe_relative_destination(item["source"])).resolve()
        destination_relative = _safe_relative_destination(item["destination"])
        if not source.is_file():
            raise InstallerError(f"Adapter file not found: {source}")
        files.append((source, destination_relative))
    return files


def expected_installed_digest(adapter: dict[str, Any]) -> str:
    files: dict[str, bytes] = {}
    for path in sorted(item for item in SKILL_SOURCE.rglob("*") if item.is_file()):
        relative = path.relative_to(SKILL_SOURCE).as_posix()
        if MANAGED_MARKER in Path(relative).parts:
            continue
        files[relative] = path.read_bytes()

    for source, destination in _adapter_overlay_files(adapter):
        files[destination.as_posix()] = source.read_bytes()

    digest = hashlib.sha256()
    for relative, content in sorted(files.items()):
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(content)
        digest.update(b"\0")
    return digest.hexdigest()


def _overlay_adapter_files(adapter: dict[str, Any], staged_skill: Path) -> None:
    for source, destination_relative in _adapter_overlay_files(adapter):
        destination = (staged_skill / destination_relative).resolve()

        if staged_skill.resolve() not in destination.parents:
            raise InstallerError(f"Adapter output escapes the skill directory: {destination}")

        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _next_backup_path(skill_dir: Path, kind: str) -> Path:
    base = skill_dir.parent / f".{SKILL_NAME}.{kind}-{_utc_stamp()}"
    candidate = base
    counter = 1
    while candidate.exists():
        counter += 1
        candidate = Path(f"{base}-{counter}")
    return candidate


def install_skill(
    *,
    target: str,
    scope: str = "user",
    project_root: Path | None = None,
    destination: Path | None = None,
    dry_run: bool = False,
    upgrade: bool = False,
    force: bool = False,
    log: Callable[[str], None] = print,
) -> dict[str, Any]:
    validation = validate_skill_source()
    adapter = load_adapter(target)
    root = resolve_install_root(target, scope, project_root, destination)
    skill_dir = root / SKILL_NAME
    source_digest = hash_tree(SKILL_SOURCE)
    expected_digest = expected_installed_digest(adapter)

    if skill_dir.exists() or skill_dir.is_symlink():
        if skill_dir.is_symlink():
            raise InstallerError(
                f"Refusing to replace a symlink: {skill_dir}. Remove it manually after inspecting it."
            )
        if not skill_dir.is_dir():
            raise InstallerError(f"Installation path exists and is not a directory: {skill_dir}")

        marker = read_marker(skill_dir)
        if marker is None:
            if not force:
                raise InstallerError(
                    f"Unmanaged directory already exists: {skill_dir}. "
                    "Inspect it, then use --force to back it up and replace it."
                )
            action = "replace-unmanaged"
        else:
            current_digest = hash_tree(skill_dir, excluded_names={MANAGED_MARKER})
            if current_digest == expected_digest and marker.get("version") == validation["version"]:
                result = {
                    "action": "already-installed",
                    "target": target,
                    "scope": scope,
                    "path": str(skill_dir),
                    "version": validation["version"],
                }
                log(f"Already installed and up to date: {skill_dir}")
                return result
            if not upgrade and not force:
                raise InstallerError(
                    f"An older or modified installation exists: {skill_dir}. Use --upgrade."
                )
            action = "upgrade"
    else:
        action = "install"

    result = {
        "action": action,
        "target": target,
        "adapter_status": adapter.get("status"),
        "scope": scope,
        "path": str(skill_dir),
        "version": validation["version"],
        "dry_run": dry_run,
    }

    if dry_run:
        log(f"[dry-run] Would {action.replace('-', ' ')}: {skill_dir}")
        return result

    root.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=f".{SKILL_NAME}.install-", dir=root))
    staged_skill = stage_root / SKILL_NAME
    backup_path: Path | None = None

    try:
        shutil.copytree(SKILL_SOURCE, staged_skill)
        _overlay_adapter_files(adapter, staged_skill)
        staged_digest = hash_tree(staged_skill)
        if staged_digest != expected_digest:
            raise InstallerError("Internal error: staged installation digest does not match expected digest")

        marker = {
            "schema_version": 1,
            "skill": SKILL_NAME,
            "version": validation["version"],
            "target": target,
            "scope": scope,
            "core_digest": source_digest,
            "installed_digest": expected_digest,
            "installed_at": datetime.now(timezone.utc).isoformat(),
        }
        (staged_skill / MANAGED_MARKER).write_text(
            json.dumps(marker, ensure_ascii=True, indent=2) + "\n",
            encoding="utf-8",
        )

        if skill_dir.exists():
            backup_path = _next_backup_path(skill_dir, "backup")
            os.replace(skill_dir, backup_path)

        try:
            os.replace(staged_skill, skill_dir)
        except Exception:
            if backup_path is not None and backup_path.exists() and not skill_dir.exists():
                os.replace(backup_path, skill_dir)
            raise
    finally:
        if stage_root.exists():
            shutil.rmtree(stage_root, ignore_errors=True)

    if backup_path is not None:
        result["backup"] = str(backup_path)

    log(f"{action.replace('-', ' ').title()}: {skill_dir}")
    if backup_path is not None:
        log(f"Previous version backed up to: {backup_path}")
    return result


def uninstall_skill(
    *,
    target: str,
    scope: str = "user",
    project_root: Path | None = None,
    destination: Path | None = None,
    dry_run: bool = False,
    log: Callable[[str], None] = print,
) -> dict[str, Any]:
    load_adapter(target)
    root = resolve_install_root(target, scope, project_root, destination)
    skill_dir = root / SKILL_NAME

    if not skill_dir.exists():
        log(f"Not installed: {skill_dir}")
        return {"action": "not-installed", "path": str(skill_dir), "dry_run": dry_run}
    if skill_dir.is_symlink():
        raise InstallerError(
            f"Refusing to move a symlink: {skill_dir}. Remove it manually after inspecting it."
        )
    if not skill_dir.is_dir():
        raise InstallerError(f"Installation path is not a directory: {skill_dir}")

    marker = read_marker(skill_dir)
    if marker is None:
        raise InstallerError(
            f"Refusing to uninstall an unmanaged directory: {skill_dir}. "
            "This installer only removes directories it created."
        )

    result = {
        "action": "uninstall",
        "target": target,
        "scope": scope,
        "path": str(skill_dir),
        "version": marker.get("version"),
        "dry_run": dry_run,
    }
    if dry_run:
        log(f"[dry-run] Would uninstall and back up: {skill_dir}")
        return result

    backup_path = _next_backup_path(skill_dir, "uninstalled")
    os.replace(skill_dir, backup_path)
    result["backup"] = str(backup_path)
    log(f"Uninstalled: {skill_dir}")
    log(f"Recoverable backup retained at: {backup_path}")
    return result


def inspect_installation(skill_dir: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(skill_dir),
        "exists": skill_dir.exists(),
        "managed": False,
        "status": "not-installed",
    }
    if not skill_dir.exists():
        return result
    if skill_dir.is_symlink():
        result["status"] = "symlink"
        return result

    marker = read_marker(skill_dir)
    if marker is None:
        result["status"] = "unmanaged"
        return result

    result["managed"] = True
    result["version"] = marker.get("version")
    result["target"] = marker.get("target")
    result["core_digest"] = marker.get("core_digest")
    result["installed_digest"] = marker.get("installed_digest")
    try:
        result["current_digest"] = hash_tree(skill_dir, excluded_names={MANAGED_MARKER})
    except InstallerError:
        result["status"] = "invalid"
        return result

    source_version = read_version()
    if result["version"] != source_version:
        result["status"] = "different-version"
    elif result["current_digest"] != marker.get("installed_digest"):
        result["status"] = "modified"
    else:
        result["status"] = "installed"
    return result


def command_available(command: str | None) -> bool:
    return bool(command and shutil.which(command))
