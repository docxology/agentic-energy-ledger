# Versioning and releases

Development builds use YYYY.MM.DD. For a new development date, update the root
and project package versions, both lockfiles, the two manuscript versions and
the intended versions in their publication sections. Update the development
version in the compliance profile, the root citation, CodeMeta and Zenodo files
and the planned changelog entry. The Template platform has its own version.

The current development version is 2026.12.29. For reproducible work,
record the Git commit as well. The development build has no DOI.

The most recent public edition is [v0.1.0](../releases/v0.1.0.md). The
[project citation](../../projects/active/energy_ledger/CITATION.cff), project
CodeMeta and Zenodo files describe that edition. Keep its DOI and record in
the publication history until another edition is published. Generate the
development cover separately to preserve the archived HTML reader.

Follow the [release record](../../RELEASE.md#creating-a-new-version) to refresh
derived outputs and archival metadata. Run the [verification checks](../verification.md),
add release notes under `docs/releases/` and tag only with maintainer
authorization. Never move or delete tags or minted DOIs.
