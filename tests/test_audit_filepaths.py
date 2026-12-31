"""Exercise the filepath auditor as a CLI, including its report-writing boundary."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

AUDIT = Path(__file__).resolve().parents[1] / "scripts" / "audit" / "audit_filepaths.py"


def run_audit(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(AUDIT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=90,
    )


def test_help_describes_only_repository_scope(tmp_path: Path) -> None:
    result = run_audit(tmp_path, "--help")
    assert result.returncode == 0, result.stderr
    assert "repository-wide" in result.stdout.lower()
    assert "--project" not in result.stdout


@pytest.mark.parametrize("selector", [("--project", "active/energy_ledger"), ("--project=unknown",)])
def test_project_selector_fails_before_writing(tmp_path: Path, selector: tuple[str, ...]) -> None:
    report = tmp_path / "audit results" / "report.json"
    result = run_audit(tmp_path, "--format", "json", "--output", str(report), *selector)
    assert result.returncode == 2, result.stderr
    assert "--project" in result.stderr
    assert not report.parent.exists()


def test_repository_audit_returns_findings_and_writes_json(tmp_path: Path) -> None:
    report = tmp_path / "audit results" / "report.json"
    result = run_audit(tmp_path, "-f", "json", "-o", str(report), "-v")
    assert report.is_file(), result.stderr
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["total_files"] > 0
    actionable = data["severity_flags"]["red"] + data["severity_flags"]["yellow"]
    assert result.returncode == (1 if actionable else 0)
