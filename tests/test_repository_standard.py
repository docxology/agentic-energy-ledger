"""Repository-standard sanity tests and release identity mapping for agentic-energy-ledger."""

import json
import re
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlsplit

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
    for directory in (ROOT, ROOT / "projects/active/energy_ledger"):
        codemeta = json.loads((directory / "codemeta.json").read_text(encoding="utf-8"))
        assert codemeta["version"] == root_version
    notes = (ROOT / "docs/releases" / f"v{root_version}.md").read_text(encoding="utf-8")
    assert notes.splitlines()[0] == f"# v{root_version} — 2026-12-09"
    guide = (ROOT / "docs/guides/versioning-and-releases.md").read_text(encoding="utf-8")
    assert f"v{root_version}" in guide
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert 'version: "0.1.0"' in citation or "version: 0.1.0" in citation
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [0.1.0]" in changelog or "## 0.1.0" in changelog
    profile = (ROOT / "compliance_profile.yaml").read_text(encoding="utf-8")
    assert "embedded_template_identity:" in profile
    assert "package_metadata: projects/active/energy_ledger/pyproject.toml" in profile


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
