"""Everyday energy equivalents, so joules can be felt. Reference constants are round public values, declared here."""

from __future__ import annotations

from dataclasses import dataclass

JOULES_PER_KWH = 3.6e6


@dataclass(frozen=True)
class Unit:
    key: str
    label: str
    joules: float
    basis: str


UNITS: tuple[Unit, ...] = (
    Unit("aa", "AA alkaline cell", 9.4e3, "about 2.6 Wh of stored energy"),
    Unit("phone", "smartphone battery", 5.4e4, "about 15 Wh"),
    Unit("laptop", "laptop battery", 2.16e5, "about 60 Wh"),
    Unit("kettle", "litre of water boiled", 3.35e5, "4186 J/(kg K) x 80 K, 20 to 100 C"),
    Unit("food", "food Calorie (kcal)", 4184.0, "thermochemical kilocalorie"),
    Unit("brain", "human brain, one day", 1.73e6, "about 20 W for 24 h"),
    Unit("gallon", "US gallon of gasoline", 1.213e8, "33.7 kWh gasoline-gallon equivalent (EPA)"),
    Unit("home", "US household electricity, one day", 1.04e8, "about 29 kWh per day"),
    Unit("ev", "electric-car battery pack", 2.16e8, "about 60 kWh"),
)


def equivalents(joules: float) -> dict[str, float]:
    return {u.key: joules / u.joules for u in UNITS}


def fmt(x: float) -> str:
    if x >= 100:
        return f"{x:,.0f}"
    if x >= 1:
        return f"{x:.1f}"
    return f"{x:.3f}" if x >= 0.001 else f"{x:.1e}"
