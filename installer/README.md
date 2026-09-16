# Installer

The installer copies the canonical skill to an adapter-defined root and records a managed-install marker. It never edits an agent's configuration file.

## Requirements

- Python 3.9 or newer
- No third-party Python packages

## Install

```bash
python installer/install.py --target codex
python installer/install.py --target claude-code
python installer/install.py --target gemini-cli
python installer/install.py --target cursor
python installer/install.py --target generic --dest /path/to/skills
```

Project scope:

```bash
python installer/install.py --target codex --scope project --project .
python installer/install.py --target claude-code --scope project --project .
python installer/install.py --target gemini-cli --scope project --project .
python installer/install.py --target cursor --scope project --project .
```

## Safe Preview

```bash
python installer/install.py --target codex --dry-run
```

## Upgrade

An existing managed installation is not overwritten by default:

```bash
python installer/install.py --target codex --upgrade
```

The previous directory is moved to a timestamped `.knowledge-mastery-cocreators.backup-*` directory next to the installed skill.

An unmanaged directory is protected. Use `--force` only after inspecting it:

```bash
python installer/install.py --target codex --force
```

## Uninstall

```bash
python installer/uninstall.py --target codex
python installer/uninstall.py --target codex --dry-run
```

The uninstaller only moves directories containing this installer's marker. It retains a timestamped `.knowledge-mastery-cocreators.uninstalled-*` recovery directory.

## Doctor

```bash
python installer/doctor.py
python installer/doctor.py --target codex
python installer/doctor.py --target generic --dest /path/to/skills
```

## Distribution Archive

```bash
python installer/build-dist.py
```

The default output is `dist/Knowledge-Mastery-CoCreators.zip`.

## Windows and Shell Wrappers

```powershell
.\installer\install.ps1 --target codex --dry-run
```

```bash
sh installer/install.sh --target codex --dry-run
```
