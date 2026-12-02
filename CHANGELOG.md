# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and semantic versioning.

## [0.2.1] - 2026-12-02

### Added

- Regression coverage for renderable mathematical notation in generated Markdown.

### Changed

- Python 3.9 CI now runs on Ubuntu 22.04 so the supported version remains available.
- Skill compatibility metadata now uses the `metadata` map accepted by the current Skill validator.

### Fixed

- Markdown artifacts now render inline and display mathematics with `$...$` and `$$...$$` instead of exposing bare LaTeX or code-formatted formulas.
- Formula guidance and templates now handle table-safe math delimiters and forbid raw LaTeX in final learning documents.

## [0.2.0] - 2026-09-16

### Added

- Agent Skills specification-compliant core at `skill/knowledge-mastery-cocreators/`.
- Generic, Codex, Claude Code, Gemini CLI, and Cursor adapter manifests.
- Safe Python installer with `--dry-run`, conflict detection, managed upgrades, backups, and idempotent installs.
- Uninstaller that only removes installations created and marked by this project.
- Environment and installation doctor.
- Source distribution builder for `dist/Knowledge-Mastery-CoCreators.zip`.
- Reference rules for extraction, source traceability, and quality gates.
- Reusable templates for self-study, review, and assessment output.
- Standard-library test suite for skill structure, adapters, installer safety, uninstall behavior, and packaging.
- Architecture, installation, usage, and adapter documentation.

### Changed

- The project is now an installable, cross-agent Skill project rather than a Codex-only skill directory.
- Binary document support is now defined as a host capability with explicit failure handling instead of an unconditional parsing claim.
- README installation, compatibility, invocation, structure, and status sections were rewritten.
- The original three-stage learning loop and source-grounding rules were preserved.

### Removed

- Platform-specific Codex metadata was moved out of the core skill into the Codex adapter.

## [0.1.0] - 2026-09-07

### Added

- Initial Codex skill with self-study, review, and assessment phases.
- Source-grounding and output-quality guidance.
- MIT license.
