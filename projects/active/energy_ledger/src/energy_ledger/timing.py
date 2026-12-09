"""Clock-time accounting from request timestamps.

A model request's own latency is not in the usage record, but each request is triggered when the previous turn's tools
finished, so the gap between consecutive request timestamps approximates the active turn (model + tools). A gap longer
than ``idle_threshold`` is treated as waiting (a human, CI, a pause). The threshold is a declared assumption, so every
result is reported at several thresholds.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from energy_ledger.models import UsageRecord

THRESHOLDS = (60.0, 120.0, 300.0)  # seconds; 120 is the default


@dataclass(frozen=True)
class StepTiming:
    name: str
    kind: str
    start: float
    end: float
    wall_s: float
    active_s: float
    waiting_s: float
    unobserved_s: float  # wall time before the first / after the last request of the step
    requests: int

    @property
    def utilisation(self) -> float:
        return self.active_s / self.wall_s if self.wall_s > 0 else 0.0


def step_timings(
    steps: list[dict[str, Any]], usages: list[UsageRecord], idle_threshold: float = 120.0
) -> list[StepTiming]:
    ts = sorted(u.timestamp for u in usages)
    out = []
    for s in steps:
        inside = [t for t in ts if s["start"] <= t < s["end"]]
        active = wait = 0.0
        for a, b in zip(inside, inside[1:], strict=False):
            g = b - a
            if g <= idle_threshold:
                active += g
            else:
                wait += g
        wall = max(0.0, s["end"] - s["start"])
        out.append(
            StepTiming(
                s["name"],
                s.get("kind", "software"),
                s["start"],
                s["end"],
                wall,
                active,
                wait,
                max(0.0, wall - active - wait),
                len(inside),
            )
        )
    return out


def totals_by_threshold(steps: list[dict[str, Any]], usages: list[UsageRecord]) -> dict[float, dict[str, float]]:
    """Whole-session wall / active / waiting seconds at each threshold (sensitivity of the active-time claim)."""
    res: dict[float, dict[str, float]] = {}
    for th in THRESHOLDS:
        tm = step_timings(steps, usages, th)
        wall = sum(t.wall_s for t in tm)
        active = sum(t.active_s for t in tm)
        res[th] = {
            "wall_s": wall,
            "active_s": active,
            "waiting_s": sum(t.waiting_s for t in tm),
            "active_fraction": active / wall if wall else 0.0,
        }
    return res


def by_kind(timings: list[StepTiming]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for t in timings:
        d = out.setdefault(t.kind, {"wall_s": 0.0, "active_s": 0.0, "requests": 0})
        d["wall_s"] += t.wall_s
        d["active_s"] += t.active_s
        d["requests"] += t.requests
    return out
