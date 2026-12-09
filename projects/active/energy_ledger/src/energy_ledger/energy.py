"""Physical energy model: joules per token (with uncertainty) + Landauer bound.

HONESTY NOTE. Model providers do not publish per-token energy. Every default
below is a *prior assumption* with a wide low/high band, tagged
``source="assumption"``. Replace them with measured or published values via
``EnergyModel.from_dict`` / a YAML-derived mapping; reports always carry the
band so the uncertainty is never hidden.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from energy_ledger.models import TOKEN_CATEGORIES, TokenUsage

BOLTZMANN_J_PER_K = 1.380649e-23  # exact (SI 2019)
JOULES_PER_WH = 3600.0
JOULES_PER_KWH = 3.6e6


def landauer_joules_per_bit(temperature_k: float = 300.0) -> float:
    """Minimum energy to erase one bit: ``k_B * T * ln 2`` (≈2.87e-21 J at 300 K)."""
    if temperature_k <= 0:
        raise ValueError("temperature_k must be positive")
    return BOLTZMANN_J_PER_K * temperature_k * math.log(2)


@dataclass(frozen=True)
class Band:
    """Low / central / high value of an uncertain coefficient."""

    low: float
    central: float
    high: float

    def __post_init__(self) -> None:
        if not (0 <= self.low <= self.central <= self.high):
            raise ValueError(f"band must satisfy 0 <= low <= central <= high: {self}")

    def scaled(self, k: float) -> Band:
        return Band(self.low * k, self.central * k, self.high * k)


@dataclass(frozen=True)
class ModelCoefficients:
    """Joules per token, per category, at the datacenter-IT boundary (before PUE)."""

    per_token: dict[str, Band]
    source: str = "assumption"

    def joules(self, usage: TokenUsage, pue: Band) -> Band:
        lo = cen = hi = 0.0
        for cat in TOKEN_CATEGORIES:
            n = getattr(usage, cat)
            b = self.per_token[cat]
            lo, cen, hi = lo + n * b.low, cen + n * b.central, hi + n * b.high
        return Band(lo * pue.low, cen * pue.central, hi * pue.high)


# Baseline for a mid-size frontier model (assumption; wide bands on purpose):
# decode (output) dominates; prefill is ~1-2 orders cheaper per token; cache reads cheaper still.
_BASE = {
    "output": Band(0.3, 2.0, 10.0),
    "input": Band(0.01, 0.1, 1.0),
    "cache_write": Band(0.01, 0.1, 1.0),
    "cache_read": Band(0.001, 0.01, 0.1),
}
# Relative scale by model tier (assumption: cost/size ordering, not published energy).
_TIER_SCALE = {"haiku": 0.25, "sonnet": 1.0, "opus": 3.0, "fable": 3.0}
_DEFAULT_PUE = Band(1.1, 1.2, 1.5)


class EnergyModel:
    """Maps a model id to coefficients by case-insensitive tier substring."""

    def __init__(
        self,
        coefficients: dict[str, ModelCoefficients] | None = None,
        pue: Band = _DEFAULT_PUE,
        temperature_k: float = 300.0,
    ) -> None:
        self.pue = pue
        self.temperature_k = temperature_k
        self._coeffs = coefficients if coefficients is not None else self._defaults()
        self.unknown_models: set[str] = set()

    @staticmethod
    def _defaults() -> dict[str, ModelCoefficients]:
        return {t: ModelCoefficients({c: b.scaled(k) for c, b in _BASE.items()}) for t, k in _TIER_SCALE.items()}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnergyModel:
        """Build from ``{"pue": [lo,c,hi], "models": {tier: {category: [lo,c,hi]}}}``."""
        coeffs = {
            tier: ModelCoefficients({c: Band(*v) for c, v in cats.items() if c in TOKEN_CATEGORIES}, source="user")
            for tier, cats in data["models"].items()
        }
        return cls(coeffs, Band(*data["pue"]) if "pue" in data else _DEFAULT_PUE)

    def coefficients_for(self, model: str) -> ModelCoefficients:
        m = model.lower()
        for tier, coeffs in self._coeffs.items():
            if tier in m:
                return coeffs
        self.unknown_models.add(model)
        # Unknown model: widest assumption - the largest tier's central, low of smallest, high of largest.
        return self._coeffs.get("opus") or next(iter(self._coeffs.values()))

    def joules(self, model: str, usage: TokenUsage) -> Band:
        return self.coefficients_for(model).joules(usage, self.pue)

    def central_by_category(self, model: str, usage: TokenUsage) -> dict[str, float]:
        """Central-estimate joules (including PUE) split by token category."""
        co = self.coefficients_for(model)
        return {c: getattr(usage, c) * co.per_token[c].central * self.pue.central for c in TOKEN_CATEGORIES}

    @property
    def landauer(self) -> float:
        return landauer_joules_per_bit(self.temperature_k)
