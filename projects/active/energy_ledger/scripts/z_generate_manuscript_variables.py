#!/usr/bin/env python3
"""Thin orchestrator: derive ``{{TOKEN}}`` values from analysis outputs and inject them into the manuscript."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _template_root(start: Path) -> Path | None:
    return next(
        (p for p in start.parents if (p / "infrastructure").is_dir() and (p / "pyproject.toml").is_file()), None
    )


def main() -> int:
    root = _template_root(ROOT)
    if root is not None:
        sys.path.insert(0, str(root))
    from energy_ledger.creation import analyse
    from energy_ledger.manuscript_variables import build_variables, save_variables

    from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree

    result = analyse(ROOT / "data", ROOT / "output" / "data" / "creation_ledger.jsonl")
    variables = build_variables(result)
    path = save_variables(variables, ROOT / "output" / "data" / "manuscript_variables.json")
    write_resolved_manuscript_tree(ROOT, variables)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
