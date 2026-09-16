# Agent Adapters

Adapters contain only platform integration data. They do not fork or duplicate the Knowledge-Mastery-CoCreators workflow.

Each adapter manifest declares:

- the platform command used for detection
- user and project installation roots
- invocation syntax
- platform-specific files that are overlaid after the core skill is copied
- known limits
- compatibility status

## Status Labels

| Status | Meaning |
| --- | --- |
| `verified` | Tested in a real installation of that agent product. |
| `designed` | Implemented from the platform's published loading mechanism, but not runtime-tested in that product by this repository. |
| `manual` | The core skill can be loaded through a generic manual method; automatic discovery is not claimed. |
| `unsupported` | No reliable integration is currently known. |

The install and uninstall mechanics are covered by automated tests. That does not turn a `designed` platform adapter into a `verified` platform runtime integration.

See [the adapter guide](../docs/adapters.md) for the current compatibility matrix and official documentation links.
