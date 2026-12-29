# Versioning and releases

The current Ledger release is [v0.1.0](../releases/v0.1.0.md).
Keep the root and project `pyproject.toml`, `codemeta.json` and `CITATION.cff`
versions in sync with the newest released `CHANGELOG.md` heading. The separate
`tool.template.platform_version` identifies the rendering platform.

Follow the [release record](../../RELEASE.md#creating-a-new-version) to refresh
derived outputs and archival metadata. Run the [verification checks](../verification.md),
add release notes under `docs/releases/` and tag only with maintainer
authorization. Never move or delete tags or minted DOIs.
