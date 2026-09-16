# Tests

Run the complete suite with:

```bash
python -m unittest discover -s tests -v
```

The suite uses only the Python standard library.

## Coverage

- `test-skill`: Agent Skills frontmatter, required resources, relative links, three-stage preservation, and core/agent separation.
- `test-installer`: dry-run behavior, idempotent install, managed upgrade, unmanaged-directory protection, safe uninstall, adapter consistency, and archive creation.

The tests use temporary directories. They do not install into a real agent's user configuration.
