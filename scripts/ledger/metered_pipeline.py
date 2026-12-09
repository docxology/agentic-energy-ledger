#!/usr/bin/env python3
"""Thin orchestrator: run pipeline stages as metered ledger steps.

All logic lives in ``infrastructure.ledger``; this script only sequences stages.
Usage: uv run python scripts/ledger/metered_pipeline.py --project NAME [--ledger PATH] [--stage NAME=CMD ...]
"""

from __future__ import annotations

import argparse
import shlex
import sys
from pathlib import Path

from infrastructure.ledger import Ledger, run_step

DEFAULT_STAGES = (
    "stage_00_setup",
    "stage_01_test",
    "stage_02_analysis",
    "stage_03_render",
    "stage_04_validate",
    "stage_05_copy",
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--ledger", default="output/ledger/ledger.jsonl")
    p.add_argument(
        "--stage",
        action="append",
        default=[],
        metavar="NAME=CMD",
        help="override: explicit named step(s) instead of the default stage scripts",
    )
    a = p.parse_args(argv)
    ledger = Ledger(a.ledger)
    specs = [tuple(s.split("=", 1)) for s in a.stage] or [
        (s, f"{sys.executable} scripts/pipeline/{s}.py --project {a.project}") for s in DEFAULT_STAGES
    ]
    for name, cmd in specs:
        step = run_step(ledger, name, shlex.split(cmd))
        print(f"{name}: {step.local_joules:,.1f} J local ({step.local_method}), exit {step.exit_code}")
        if step.exit_code:
            return int(step.exit_code)
    print(f"ledger: {Path(a.ledger)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
