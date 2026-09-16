# Architecture

## Design Goal

Knowledge-Mastery-CoCreators separates a portable learning workflow from the mechanics each agent product uses to discover and invoke skills.

```text
                         +---------------------------+
                         |   Core Agent Skill       |
                         | SKILL.md + workflows +   |
                         | templates + references   |
                         +-------------+-------------+
                                       |
                     +-----------------+-----------------+
                     |                                   |
             +-------v--------+                  +-------v--------+
             | Agent Adapters |                  |    Installer   |
             | paths + config |                  | copy + verify  |
             +-------+--------+                  +-------+--------+
                     |                                   |
             +-------v-----------------------------------v--------+
             | Codex / Claude Code / Gemini / Cursor / Generic |
             +--------------------------------------------------+
```

## Core Skill

Canonical source:

```text
skill/knowledge-mastery-cocreators/
├── SKILL.md
├── workflows/
├── templates/
└── references/
```

The core owns:

- the three-stage learning loop
- knowledge extraction rules
- source-grounded accuracy constraints
- teaching and review structures
- four-level assessment
- gap diagnosis and repair loop
- Markdown templates
- host capability negotiation

The core does not contain product names, platform paths, invocation syntax, or optional platform metadata.

## Adapters

Each adapter is a machine-readable manifest plus a short integration guide. The manifest provides:

- user and project installation roots
- command used for environment detection
- invocation syntax
- files overlaid after the core copy
- limitations
- compatibility status

Adapters never include a second copy of the teaching workflow.

The installer consumes adapter manifests through `adapters/catalog.json`. This keeps platform additions data-driven.

## Installer

The installer:

1. Validates the source skill and version.
2. Resolves a target and scope through the adapter.
3. Stages a copy beside the final destination.
4. Overlays adapter-specific files.
5. Writes a managed marker.
6. Backs up and replaces an existing managed or explicitly forced directory.
7. Leaves user configuration files untouched.

The uninstaller uses the marker to distinguish managed installations from unrelated directories.

## Runtime Capability Boundary

The core can define rules for PDF, PPT/PPTX, DOC/DOCX, Markdown, TXT, and multiple files. It cannot independently extract all of those formats.

That boundary is explicit:

```text
Core rule support
      +
Host file-reading capability
      =
Actual course coverage
```

If the host cannot read a required source, the skill must disclose the failure rather than inventing content.

## Distribution

`installer/build-dist.py` creates a ZIP containing:

- the canonical core skill
- adapter manifests
- installer and diagnostic tools
- documentation
- license and version metadata

The package contains no course data, secrets, or user-specific configuration.

## Extension Points

Future interfaces should consume the same core:

- CLI wrappers can invoke the same workflows without changing skill instructions.
- A web UI can present phases, templates, and mastery state while reusing the core rules.
- Knowledge-check services can exchange assessment blueprints and mastery ledgers in structured form.

New capabilities should be added to the core only when they are agent-independent. Product-specific behavior belongs in an adapter.
