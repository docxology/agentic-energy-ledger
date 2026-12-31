"""Source the real shell helper from a nested caller in a separate Bash process."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

HELPER = Path("scripts/shell/bash_utils.sh")


@pytest.mark.parametrize("initial", ["unset", "alias", "stale", "relative"])
def test_shell_root(tmp_path: Path, initial: str) -> None:
    root = tmp_path / "ledger checkout"
    other = tmp_path / "other checkout"
    for checkout in (root, other):
        (checkout / HELPER).parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).resolve().parents[1] / HELPER, checkout / HELPER)

    alias = tmp_path / "working link"
    alias.symlink_to(root, target_is_directory=True)
    env = {"PATH": os.environ["PATH"], "CDPATH": str(other)}
    if initial != "unset":
        env["REPO_ROOT"] = {"alias": str(alias), "stale": str(other), "relative": "."}[initial]

    caller = root / "scripts" / "shell" / "caller script.sh"
    caller.write_text(
        """set -euo pipefail
SCRIPT_DIR="caller directory"
source "$1"
printf '%s\\n' "$REPO_ROOT" "$SCRIPT_DIR" "$PWD" "$CDPATH"
bash -uc 'printf "%s\\n" "$PROJECT_ROOT"'
""",
        encoding="utf-8",
    )
    result = subprocess.run(
        ["bash", str(caller), str(HELPER)], cwd=root, env=env, text=True, capture_output=True, timeout=10
    )
    assert result.returncode == 0, result.stderr
    expected = str(alias if initial == "alias" else root)
    assert result.stdout.splitlines() == [expected, "caller directory", str(root), str(other), expected]
