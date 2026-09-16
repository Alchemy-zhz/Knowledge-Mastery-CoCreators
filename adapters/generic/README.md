# Generic Adapter

Install to a directory controlled by the user:

```bash
python installer/install.py --target generic --dest /path/to/agent/skills
```

The resulting layout is:

```text
<destination>/
└── knowledge-mastery-cocreators/
    ├── SKILL.md
    ├── workflows/
    ├── templates/
    └── references/
```

Loading is manual unless the target product documents its own discovery mechanism. If the host cannot read `SKILL.md` from disk, paste its contents into the system/developer instructions or the agent's reusable prompt configuration.
