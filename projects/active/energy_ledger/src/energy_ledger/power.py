"""Power sources and energy integration.

Measurement quality ladder (best → weakest); every result records which rung was used:

``external``  wall-power meter / smart plug via a user command printing watts  (system boundary, best)
``nvml``      ``nvidia-smi --query-gpu=power.draw`` (GPU board only; add host power separately)
``rapl``      Intel/AMD RAPL package energy counter (CPU package only, no DRAM/GPU)
``cpu-time-estimate``  CPU-seconds × assumed watts (weakest; an assumption, not a measurement)
"""

from __future__ import annotations

import os
import shlex
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

_RAPL = Path("/sys/class/powercap")
DEFAULT_WATTS_PER_CPU_SECOND = 15.0  # assumption: marginal package power per busy core


class PowerSource(Protocol):
    """Anything that can report instantaneous power in watts."""

    name: str

    def watts(self) -> float: ...


class ConstantSource:
    """Fixed-watts source (deterministic baselines and tests)."""

    def __init__(self, watts: float, name: str = "constant") -> None:
        self._w, self.name = float(watts), name

    def watts(self) -> float:
        return self._w


class CommandSource:
    """Run a command that prints watts (e.g. a smart-plug CLI); first float on stdout wins."""

    name = "external"

    def __init__(self, command: str, timeout: float = 5.0) -> None:
        self._cmd, self._timeout = shlex.split(command), timeout

    def watts(self) -> float:
        out = subprocess.run(self._cmd, capture_output=True, text=True, timeout=self._timeout, check=True).stdout  # noqa: S603
        return float(out.split()[0])


class NvidiaSmiSource:
    """GPU board power draw summed over all GPUs (excludes CPU, DRAM, fans, PSU loss)."""

    name = "nvml"

    def watts(self) -> float:
        out = subprocess.run(  # noqa: S603
            ["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"],  # noqa: S607
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout
        return sum(float(x) for x in out.split())


def _read_rapl_uj() -> int | None:
    total, found = 0, False
    try:
        for d in _RAPL.glob("intel-rapl:[0-9]"):  # package domains only (no sub-domain double count)
            total += int((d / "energy_uj").read_text())
            found = True
    except (OSError, ValueError):
        return None
    return total if found else None


def rapl_available() -> bool:
    return _read_rapl_uj() is not None


class RaplSource:
    """Average power derived from successive RAPL counter reads."""

    name = "rapl"

    def __init__(self) -> None:
        self._last = (time.time(), _read_rapl_uj())

    def watts(self) -> float:
        t, e = time.time(), _read_rapl_uj()
        t0, e0 = self._last
        self._last = (t, e)
        if e is None or e0 is None or e < e0 or t <= t0:
            raise OSError("RAPL counter unavailable or wrapped")
        return (e - e0) / 1e6 / (t - t0)


def _cpu_seconds() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


@dataclass(frozen=True)
class LocalEnergy:
    joules: float
    method: str  # "rapl" | "cpu-time-estimate" | source name
    wall_seconds: float
    cpu_seconds: float


class LocalMeter:
    """Context manager: ``with LocalMeter() as m: ...; m.result`` (RAPL, else CPU-time estimate)."""

    def __init__(self, watts_per_cpu_second: float = DEFAULT_WATTS_PER_CPU_SECOND) -> None:
        self.watts = watts_per_cpu_second
        self.result: LocalEnergy | None = None

    def __enter__(self) -> LocalMeter:
        self._w, self._c, self._r = time.time(), _cpu_seconds(), _read_rapl_uj()
        return self

    def __exit__(self, *exc: object) -> None:
        wall, cpu, r1 = time.time() - self._w, _cpu_seconds() - self._c, _read_rapl_uj()
        if self._r is not None and r1 is not None and r1 >= self._r:  # counter wrap -> fall back
            self.result = LocalEnergy((r1 - self._r) / 1e6, "rapl", wall, cpu)
        else:
            self.result = LocalEnergy(cpu * self.watts, "cpu-time-estimate", wall, cpu)


class PowerSampler:
    """Integrate a ``PowerSource`` over a ``with`` block by trapezoid-rule sampling in a thread."""

    def __init__(self, source: PowerSource, interval: float = 0.25) -> None:
        self.source, self.interval = source, interval
        self.joules = 0.0
        self.seconds = 0.0
        self.samples = 0
        self._stop = threading.Event()
        self._prev_t = 0.0
        self._prev_w = 0.0
        self._error: BaseException | None = None

    def _tick(self) -> None:
        t, w = time.time(), self.source.watts()
        self.joules += 0.5 * (w + self._prev_w) * (t - self._prev_t)
        self._prev_t, self._prev_w, self.samples = t, w, self.samples + 1

    def _run(self) -> None:
        try:
            while not self._stop.wait(self.interval):
                self._tick()
        except BaseException as exc:  # noqa: BLE001 - surface any meter failure from the worker thread
            self._error = exc
            self._stop.set()

    def __enter__(self) -> PowerSampler:
        self._t0 = self._prev_t = time.time()
        self._prev_w = self.source.watts()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._stop.set()
        self._thread.join()
        if self._error is not None:
            raise self._error
        self._tick()  # close the final partial interval so short runs are not under-counted
        self.seconds = time.time() - self._t0


def measure_idle_watts(source: PowerSource, seconds: float = 30.0, interval: float = 0.5) -> float:
    """Mean idle power: subtract it from loaded runs so only the *marginal* energy of inference is attributed."""
    with PowerSampler(source, interval) as s:
        time.sleep(seconds)
    return s.joules / s.seconds if s.seconds > 0 else 0.0
