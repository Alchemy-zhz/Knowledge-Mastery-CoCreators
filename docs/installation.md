# Installation

## Current Distribution

The project currently supports source installation from this repository and the generated ZIP archive. It is not published to PyPI or npm, and `npx skills` is not claimed as an installation method.

## Requirements

- Python 3.9 or newer
- Git only when cloning this repository

The installer uses the Python standard library.

## Clone

```bash
git clone https://github.com/Alchemy-zhz/Knowledge-Mastery-CoCreators.git
cd Knowledge-Mastery-CoCreators
```

## Install for an Agent

```bash
python installer/install.py --target codex
python installer/install.py --target claude-code
python installer/install.py --target gemini-cli
python installer/install.py --target cursor
```

Generic installation requires an explicit skills root:

```bash
python installer/install.py --target generic --dest /path/to/skills
```

## User and Project Scope

User scope installs for the current OS user. Project scope installs below the project supplied with `--project`.

| Target | User root | Project root |
| --- | --- | --- |
| Generic | `--dest` required | `--dest` required |
| Codex | `~/.agents/skills` | `.agents/skills` |
| Claude Code | `~/.claude/skills` | `.claude/skills` |
| Gemini CLI | `~/.gemini/skills` | `.gemini/skills` |
| Cursor | `~/.cursor/skills` | `.cursor/skills` |

Example:

```bash
python installer/install.py \
  --target codex \
  --scope project \
  --project /path/to/course-project
```

The resulting directory is always:

```text
<skills-root>/knowledge-mastery-cocreators/
```

## Preview Before Installing

```bash
python installer/install.py --target codex --dry-run
```

Dry-run reports the intended action and path without creating or changing files.

## Existing Installations

The installer does not silently overwrite an existing directory.

Managed installation:

```bash
python installer/install.py --target codex --upgrade
```

Unmanaged directory:

1. Inspect the directory.
2. Back it up or move it if you want to preserve it.
3. Only then use `--force` if you want the installer to back up and replace it.

```bash
python installer/install.py --target codex --force
```

## Uninstall

```bash
python installer/uninstall.py --target codex
```

The uninstaller only moves a directory containing the managed marker created by this installer. The installation is moved to a timestamped `.knowledge-mastery-cocreators.uninstalled-*` directory in the same skills root for recovery.

Preview:

```bash
python installer/uninstall.py --target codex --dry-run
```

## Doctor

```bash
python installer/doctor.py
python installer/doctor.py --target codex
python installer/doctor.py --target generic --dest /path/to/skills
```

The doctor checks the Python environment, source version, agent command availability, installation roots, managed marker, installed version, and obvious path conflicts.

## ZIP Distribution

Build:

```bash
python installer/build-dist.py
```

Default output:

```text
dist/Knowledge-Mastery-CoCreators.zip
```

Extract the archive and run the included installer. The archive also includes `release-manifest.json` with a SHA-256 checksum for each packaged file.

## Platform Verification

Installation path design is based on published platform documentation. The repository's installer tests are verified. Live discovery inside each agent product is not currently claimed as verified. See [Adapter Status](adapters.md).
