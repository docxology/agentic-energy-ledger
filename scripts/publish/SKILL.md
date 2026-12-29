---
name: template-publish
description: |
  Publishing scripts for DOI-bearing project releases, optional mirror uploads,
  PyPI release validation, post-publish verification, and publication export.
  See RELEASE.md for the Ledger release and archival procedure.
---
# SKILL: template-publish

Publishing automation scripts.

Start with the [Ledger release record](../../RELEASE.md) for the archived
version and its GitHub and Zenodo release procedure.

## PyPI package checks

Use the credential-free adapter for a local package preview. The TestPyPI CLI
makes an actual sandbox transfer and requires explicit approval. The offline
verifier takes the original wheel path and SHA-256.
[Commands and locked tools](README.md#pypi-package-checks)

## Related

- [Publishing agent guide](AGENTS.md)
- [Publishing infrastructure](../../infrastructure/publishing/README.md)
