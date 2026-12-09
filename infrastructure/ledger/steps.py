"""Run a command as a metered, ledger-recorded step."""

from __future__ import annotations

import subprocess
import time
from collections.abc import Sequence

from infrastructure.ledger.models import Step
from infrastructure.ledger.power import DEFAULT_WATTS_PER_CPU_SECOND, LocalMeter
from infrastructure.ledger.store import Ledger


def run_step(
    ledger: Ledger, name: str, cmd: Sequence[str], watts_per_cpu_second: float = DEFAULT_WATTS_PER_CPU_SECOND
) -> Step:
    """Execute ``cmd``, measure local energy, append a ``step`` event, return it (exit code kept)."""
    start = time.time()
    with LocalMeter(watts_per_cpu_second) as meter:
        rc = subprocess.run(list(cmd), check=False).returncode  # noqa: S603 - caller-supplied command by design
    r = meter.result
    if r is None:  # unreachable: __exit__ always sets result
        raise RuntimeError("meter produced no result")
    step = Step(name, start, time.time(), r.joules, r.method, " ".join(cmd), rc)
    ledger.append("step", step.__dict__)
    return step
