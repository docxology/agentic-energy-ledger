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
        tiers = coefficients if coefficients is not None else self._defaults()
        self._coeffs: dict[str, ModelCoefficients] = {}
        for tier, coeffs in tiers.items():
            if not isinstance(tier, str) or not tier.strip():
                raise ValueError("model tier names must be non-empty strings")
            key = tier.lower()
            if key in self._coeffs:
                raise ValueError(f"duplicate model tier ignoring case: {tier!r}")
            self._coeffs[key] = coeffs
        if not self._coeffs:
            raise ValueError("energy model requires at least one coefficient tier")
        self._fallback = self._widest_fallback()
        self.unknown_models: set[str] = set()

    @staticmethod
    def _defaults() -> dict[str, ModelCoefficients]:
        return {t: ModelCoefficients({c: b.scaled(k) for c, b in _BASE.items()}) for t, k in _TIER_SCALE.items()}

    def _widest_fallback(self) -> ModelCoefficients:
        """Unknown-model policy: per category, min low, max high, and max central across all tiers."""
        per_token: dict[str, Band] = {}
        for cat in TOKEN_CATEGORIES:
            bands = [co.per_token[cat] for co in self._coeffs.values()]
            low = min(b.low for b in bands)
            high = max(b.high for b in bands)
            central = max(b.central for b in bands)
            per_token[cat] = Band(low, min(max(central, low), high), high)
        return ModelCoefficients(per_token, source="widest-fallback")

    @staticmethod
    def _parse_band(value: Any, label: str) -> Band:
        if not isinstance(value, (list, tuple)) or len(value) != 3:
            raise ValueError(f"{label}: expected a 3-element [low, central, high] band, got {value!r}")
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in value):
            raise ValueError(f"{label}: band values must be numbers, got {value!r}")
        try:
            return Band(*value)
        except ValueError as exc:
            raise ValueError(f"{label}: {exc}") from exc

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnergyModel:
        """Build from ``{"pue": [lo,c,hi], "models": {tier: {category: [lo,c,hi]}}}``."""
        if not isinstance(data, dict) or "models" not in data:
            raise ValueError("energy model must be a mapping containing 'models'")
        models = data["models"]
        if not isinstance(models, dict) or not models:
            raise ValueError("'models' must be a non-empty mapping of tier -> categories")
        coeffs: dict[str, ModelCoefficients] = {}
        for tier, cats in models.items():
            if not isinstance(cats, dict):
                raise ValueError(f"model tier {tier!r} must be a mapping of category -> [lo, c, hi]")
            missing = [c for c in TOKEN_CATEGORIES if c not in cats]
            unknown = [c for c in cats if c not in TOKEN_CATEGORIES]
            if missing:
                raise ValueError(f"model tier {tier!r} is missing categories: {', '.join(missing)}")
            if unknown:
                raise ValueError(f"model tier {tier!r} has unknown categories: {', '.join(map(str, unknown))}")
            coeffs[tier] = ModelCoefficients(
                {c: cls._parse_band(cats[c], f"{tier}.{c}") for c in TOKEN_CATEGORIES}, source="user"
            )
        pue = cls._parse_band(data["pue"], "pue") if "pue" in data else _DEFAULT_PUE
        return cls(coeffs, pue)

    def coefficients_for(self, model: str) -> ModelCoefficients:
        m = model.lower()
        for tier, coeffs in self._coeffs.items():
            if tier in m:
                return coeffs
        self.unknown_models.add(model)
        # Unknown model: widest assumption - min low, max central, max high across every configured tier.
        return self._fallback

    def joules(self, model: str, usage: TokenUsage) -> Band:
        return self.coefficients_for(model).joules(usage, self.pue)

    def central_by_category(self, model: str, usage: TokenUsage) -> dict[str, float]:
        """Central-estimate joules (including PUE) split by token category."""
        co = self.coefficients_for(model)
        return {c: getattr(usage, c) * co.per_token[c].central * self.pue.central for c in TOKEN_CATEGORIES}

    @property
    def landauer(self) -> float:
        return landauer_joules_per_bit(self.temperature_k)
