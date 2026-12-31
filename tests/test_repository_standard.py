"""Repository-standard sanity tests and release identity mapping for agentic-energy-ledger."""

import json
import re
import tomllib
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _toml(rel: str) -> dict:
    return tomllib.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_default_discovery_includes_repository_and_ledger(pytestconfig: pytest.Config) -> None:
    """Each suite must be discoverable from the root without an explicit path."""
    paths = pytestconfig.getini("testpaths")
    assert set(paths) == {"tests", "projects/active/energy_ledger/tests"}
    for path in paths:
        assert any((ROOT / path).rglob("test_*.py")), path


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


def _yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


PROJECT = ROOT / "projects/active/energy_ledger"
EDITION = "0.1.0"
EDITION_DOI = "10.5281/zenodo.25024886"


def test_development_builds_and_manuscripts_share_a_calendar_version() -> None:
    version = _toml("pyproject.toml")["project"]["version"]
    assert re.fullmatch(r"[0-9]{4}\.[0-9]{1,2}\.[0-9]{1,2}", version)
    year, month, day_of_month = map(int, version.split("."))
    day = date(year, month, day_of_month)
    assert _toml("projects/active/energy_ledger/pyproject.toml")["project"]["version"] == version
    for directory, package in (
        ("", "research-project-template"),
        ("projects/active/energy_ledger/", "energy-ledger"),
    ):
        package_rows = _toml(directory + "uv.lock")["package"]
        assert [row["version"] for row in package_rows if row["name"] == package] == [version]
    companion = _yaml(ROOT / "docs/manuscript/config.yaml")
    manuscript = _yaml(PROJECT / "manuscript/config.yaml")
    assert manuscript["paper"]["date"] == day.isoformat()
    for config in (companion, manuscript):
        assert config["paper"]["version"] == version
        assert config["publication"]["intended_version"] == version
        assert config["publication"]["release_status"] == "unreleased"
        assert "doi" not in config["publication"]
    for output in "pdf", "html":
        assert companion["render"]["formats"][output] is True
    for metadata in (_yaml(ROOT / "CITATION.cff"), _json(ROOT / ".zenodo.json"), _json(ROOT / "codemeta.json")):
        assert metadata["version"] == version
        assert not {"doi", "date-released", "publication_date", "identifier"}.intersection(metadata)
    headings = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    versions = [line for line in headings if line.startswith("## ")]
    assert versions[:2] == ["## [Unreleased]", f"## [{version}] (planned)"]
    profile = _yaml(ROOT / "compliance_profile.yaml")["embedded_template_identity"]
    assert profile["development_version"] == version
    assert ROOT / profile["package_metadata"] == PROJECT / "pyproject.toml"


def test_release_identity_stays_attached_to_the_archived_edition() -> None:
    historical = _yaml(PROJECT / "manuscript/config.yaml")["publication"]
    assert historical["last_published_version"] == EDITION
    assert historical["version_doi"] == EDITION_DOI
    assert historical["version_record"] == "https://zenodo.org/records/25024886"
    cited = _yaml(ROOT / "CITATION.cff")["references"]
    edition = next(item for item in cited if item.get("doi") == EDITION_DOI)
    assert edition["commit"] == "8291a54e7040cade4ef72a8ca27a909276c52402"
    for item in (edition, _yaml(PROJECT / "CITATION.cff"), _json(PROJECT / ".zenodo.json")):
        assert item["version"] == EDITION and item["doi"] == EDITION_DOI
        assert item.get("date-released", item.get("publication_date")) == "2026-12-09"
    code = _json(PROJECT / "codemeta.json")
    assert code["version"] == EDITION and code["identifier"] == EDITION_DOI
    profile = _yaml(ROOT / "compliance_profile.yaml")["embedded_template_identity"]
    assert profile["release_version"] == EDITION
    assert all((ROOT / entry).is_file() for entry in profile["release_metadata"])
    notes = (ROOT / "docs/releases" / f"v{EDITION}.md").read_text(encoding="utf-8")
    assert notes.splitlines()[0] == f"# v{EDITION} — 2026-12-09"
    guide = (ROOT / "docs/guides/versioning-and-releases.md").read_text(encoding="utf-8")
    assert f"v{EDITION}" in guide
    assert f"## {EDITION} — 2026-12-09" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_relative_links_in_documentation_index_and_script_guides() -> None:
    pages = [ROOT / "docs/documentation-index.md", *sorted((ROOT / "scripts").rglob("*.md"))]
    missing = []
    for page in pages:
        fence = None
        for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            marker = line.lstrip()[:3]
            if marker in ("```", "~~~"):
                if fence is None:
                    fence = marker
                elif marker == fence:
                    fence = None
                continue
            if fence:
                continue
            for href in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", line):
                url = urlsplit(href)
                if url.path and not url.scheme and not url.netloc:
                    if not (page.parent / unquote(url.path)).exists():
                        missing.append(f"{page.relative_to(ROOT)}:{number} -> {href}")
    assert not missing, "\n".join(missing)


def test_kmyth_is_documented_as_an_optional_system_install() -> None:
    """Kmyth must not be declared as a submodule when no gitlink exists."""
    assert not (ROOT / ".gitmodules").exists()
    readme = (ROOT / "infrastructure/steganography/README.md").read_text(encoding="utf-8")
    agents = (ROOT / "infrastructure/steganography/AGENTS.md").read_text(encoding="utf-8")
    adapter = (ROOT / "infrastructure/steganography/kmyth_adapter.py").read_text(encoding="utf-8")
    for text in (readme, agents, adapter):
        assert "git submodule" not in text.lower()
        assert "gitlink" not in text.lower()
    assert "not bundled" in readme
    assert "PATH" in readme and "kmyth_binary_dir" in readme
