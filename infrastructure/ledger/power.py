"""Local compute energy: Intel RAPL when readable, else CPU-seconds × assumed watts."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path

_RAPL = Path("/sys/class/powercap")
DEFAULT_WATTS_PER_CPU_SECOND = 15.0  # assumption: marginal package power per busy core


def _read_rapl_uj() -> int | None:
    total, found = 0, False
    try:
        for d in _RAPL.glob("intel-rapl:[0-9]"):  # package domains only (no sub-domain double count)
            total += int((d / "energy_uj").read_text())
            found = True
    except (OSError, ValueError):
        return None
    return total if found else None


def _cpu_seconds() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


@dataclass(frozen=True)
class LocalEnergy:
    joules: float
    method: str  # "rapl" | "cpu-time-estimate"
    wall_seconds: float
    cpu_seconds: float


class LocalMeter:
    """Context manager: ``with LocalMeter() as m: ...; m.result``."""

    def __init__(self, watts_per_cpu_second: float = DEFAULT_WATTS_PER_CPU_SECOND) -> None:
        self.watts = watts_per_cpu_second
        self.result: LocalEnergy | None = None

    def __enter__(self) -> LocalMeter:
        self._w, self._c, self._r = time.time(), _cpu_seconds(), _read_rapl_uj()
        return self

    def __exit__(self, *exc: object) -> None:
        wall, cpu, r1 = time.time() - self._w, _cpu_seconds() - self._c, _read_rapl_uj()
        if self._r is not None and r1 is not None and r1 >= self._r:  # RAPL counter wrap -> fall back
            self.result = LocalEnergy((r1 - self._r) / 1e6, "rapl", wall, cpu)
        else:
            self.result = LocalEnergy(cpu * self.watts, "cpu-time-estimate", wall, cpu)
