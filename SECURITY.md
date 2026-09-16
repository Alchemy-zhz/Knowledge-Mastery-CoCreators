# Security

## Trust Model

Agent Skills are executable instructions and may include scripts. Treat a skill from an external source like software: inspect it before installation.

This repository's core skill is instruction-only and does not fetch remote content or run bundled scripts. The installer and build tools use only the Python standard library.

## Installer Safety

The installer:

- writes only under the selected skills root
- refuses to overwrite an unmanaged directory unless `--force` is used
- backs up a replaced directory before installing
- supports `--dry-run`
- writes a managed marker so uninstall can avoid deleting unrelated directories

The uninstaller moves a managed installation to a recovery backup instead of deleting an unmanaged path.

## Reporting

Do not include private course files, API keys, or personal information in a public issue. Report a suspected installer boundary issue with:

- operating system
- exact command
- observed path
- error text
- whether `--dry-run` also shows the unsafe behavior
