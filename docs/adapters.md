# Adapter Status

## Compatibility Matrix

| Adapter | Status | Installer behavior | Agent runtime discovery | Invocation |
| --- | --- | --- | --- | --- |
| Generic | `manual` | Verified to an explicit `--dest` | Not claimed | Load `SKILL.md` manually |
| Codex | `designed` | Covered by tests | Not tested in live Codex by this repository | `$knowledge-mastery-cocreators` |
| Claude Code | `designed` | Covered by tests | Not tested in live Claude Code by this repository | `/knowledge-mastery-cocreators` |
| Gemini CLI | `designed` | Covered by tests | Not tested in live Gemini CLI by this repository | Automatic activation |
| Cursor | `designed` | Covered by tests | Not tested in live Cursor by this repository | `/knowledge-mastery-cocreators` |

Status definitions:

- `verified`: tested in the real product.
- `designed`: implemented from the product's published mechanism, but not runtime-verified here.
- `manual`: generic manual loading only.
- `unsupported`: no reliable mechanism known.

No adapter is currently marked `verified` for live agent runtime discovery.

## Codex

Published mechanism:

- user: `~/.agents/skills`
- project: `.agents/skills`
- optional metadata: `agents/openai.yaml`
- Agent Skills standard: supported

Reference: [Build skills](https://learn.chatgpt.com/docs/build-skills)

## Claude Code

Published mechanism:

- user: `~/.claude/skills`
- project: `.claude/skills`
- invocation: `/skill-name`
- Agent Skills standard: supported

Reference: [Extend Claude with skills](https://code.claude.com/docs/en/skills)

## Gemini CLI

Published mechanism:

- user: `~/.gemini/skills`
- workspace: `.gemini/skills`
- aliases: `~/.agents/skills` and `.agents/skills`
- management: `/skills list`, `gemini skills list`
- Agent Skills standard: supported

Reference: [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/)

## Cursor

Published mechanism:

- user: `~/.cursor/skills`
- project: `.cursor/skills`
- invocation: `/skill-name`
- Agent Skills standard: supported
- compatibility paths include `.agents`, `.claude`, and `.codex` skills directories

Reference: [Cursor Agent Skills](https://cursor.com/docs/skills)

## Generic

Use the generic adapter when a product has no documented discovery path:

```bash
python installer/install.py --target generic --dest /path/to/skills
```

Then either:

- configure that path as a skill root, if the product supports one, or
- load or paste `SKILL.md` into the agent's reusable instruction mechanism.

The generic adapter is honest about its boundary: installation works, but automatic activation is not claimed.

## Adding an Adapter

1. Create `adapters/<id>/adapter.json`.
2. Add the adapter to `adapters/catalog.json`.
3. Add platform-specific files under the adapter only.
4. Add a short adapter README.
5. Update this matrix.
6. Add tests for path resolution and overlay files.
7. Mark it `verified` only after testing the real product.
