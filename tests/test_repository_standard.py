"""Repository-standard sanity tests and release identity mapping for agentic-energy-ledger."""

from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def _toml(rel: str) -> dict:
    return tomllib.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_required_docs_exist() -> None:
    for rel in (
        "docs/README.md",
        "docs/repository-standard.md",
        "docs/documentation-index.md",
        "docs/verification.md",
        "docs/manuscript/config.yaml",
        "docs/manuscript/references.bib",
        "docs/api/README.md",
    ):
        assert (ROOT / rel).is_file(), rel


def test_manuscript_sections_exist() -> None:
    text = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "files:" in text


def test_release_identity_matches_nested_package_and_root_metadata() -> None:
    root_version = _toml("pyproject.toml")["project"]["version"]
    nested_version = _toml("projects/active/energy_ledger/pyproject.toml")["project"]["version"]
    assert root_version == nested_version == "0.1.0"
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert 'version: "0.1.0"' in citation or "version: 0.1.0" in citation
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [0.1.0]" in changelog or "## 0.1.0" in changelog
    profile = (ROOT / "compliance_profile.yaml").read_text(encoding="utf-8")
    assert "embedded_template_identity:" in profile
    assert "package_metadata: projects/active/energy_ledger/pyproject.toml" in profile
