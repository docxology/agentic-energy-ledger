#!/usr/bin/env python3
"""Thin orchestrator: meter reproducible local commands and attribute their energy to creation steps.

Usage: measure_local.py --out data/creation_local.json --step NAME -- CMD... [--step NAME2 -- CMD2...]
Method is RAPL when readable, else a CPU-time estimate (an assumption); recorded per step.
These are re-measurements of the reproducible commands at refresh time, not the original runs.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def main(argv: list[str]) -> int:
    from energy_ledger import LocalMeter

    out = Path(argv[argv.index("--out") + 1])
    rest = argv[argv.index("--out") + 2 :]
    groups: list[tuple[str, list[str]]] = []
    while rest:
        assert rest[0] == "--step", rest[0]
        name, cmd = rest[1], []
        rest = rest[3:]  # drop "--step NAME --"
        while rest and rest[0] != "--step":
            cmd.append(rest.pop(0))
        groups.append((name, cmd))
    result: dict[str, dict[str, object]] = json.loads(out.read_text()) if out.exists() else {}
    for name, cmd in groups:
        with LocalMeter() as m:
            rc = subprocess.run(cmd, check=False, capture_output=True).returncode  # noqa: S603
        r = m.result
        assert r is not None
        prev = result.get(name, {"joules": 0.0, "wall_seconds": 0.0, "cpu_seconds": 0.0, "commands": []})
        result[name] = {
            "joules": float(prev["joules"]) + r.joules,
            "method": r.method,  # type: ignore[arg-type]
            "wall_seconds": float(prev["wall_seconds"]) + r.wall_seconds,  # type: ignore[arg-type]
            "cpu_seconds": float(prev["cpu_seconds"]) + r.cpu_seconds,  # type: ignore[arg-type]
            "commands": [*prev["commands"], {"cmd": " ".join(cmd), "exit": rc}],  # type: ignore[misc]
        }
        print(f"{name}: {' '.join(cmd)[:60]} -> {r.joules:.1f} J ({r.method}), exit {rc}")
    out.write_text(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
