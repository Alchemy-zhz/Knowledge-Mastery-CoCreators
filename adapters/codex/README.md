# Codex Adapter

```bash
python installer/install.py --target codex
python installer/install.py --target codex --scope project --project .
```

User installation target:

```text
~/.agents/skills/knowledge-mastery-cocreators
```

The adapter overlays `agents/openai.yaml` for Codex UI metadata. Invoke with `$knowledge-mastery-cocreators` or let Codex match the description automatically.

Status: `designed`, based on the published Codex Agent Skills discovery rules. It is not marked `verified` because this repository does not run a live Codex discovery test in CI.
