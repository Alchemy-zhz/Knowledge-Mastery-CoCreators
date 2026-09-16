# Contributing

## Before Changing the Core

The core workflow lives only in `skill/knowledge-mastery-cocreators/`.

Preserve these behaviors unless the change is explicitly approved:

- source-grounded teaching
- the three-stage learning loop
- assessment across recall, understanding, application, and synthesis
- diagnosis followed by targeted repair and reassessment
- explicit handling of unreadable or incomplete source material

Do not add platform-specific installation paths, invocation commands, or product names to the core.

## Adapters

Adapters should contain only:

- installation paths
- discovery or loading behavior
- invocation syntax
- platform metadata overlays
- capability limits
- verification status

An adapter must not copy or fork `SKILL.md`.

Use the status labels defined in `adapters/README.md`. Only mark an adapter `verified` after testing it in a real installation of that product.

## Local Verification

Run:

```bash
python -m unittest discover -s tests -v
python installer/install.py --target generic --dest ./tmp-skills --dry-run
python installer/build-dist.py --output ./dist/Knowledge-Mastery-CoCreators.zip
```

Delete the temporary `tmp-skills` directory after manual checks if you create one.

## Style

- Keep instructions imperative and testable.
- Keep `SKILL.md` under 500 lines.
- Put detailed guidance in focused reference files.
- Prefer relative links from the skill root.
- Keep documentation honest about implementation and verification status.
- Avoid hidden writes outside the selected skill destination.
