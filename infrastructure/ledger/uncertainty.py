"""Monte-Carlo propagation of coefficient uncertainty into a decision probability.

Sampling is log-uniform within each [low, high] band (scale-free prior over
orders of magnitude), seeded for reproducibility. The returned probability is
the fraction of draws in which ``predicate(parts)`` holds - a genuine,
reproducible posterior for questions about the *energy accounting itself*.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Mapping

from infrastructure.ledger.energy import Band, EnergyModel
from infrastructure.ledger.models import TOKEN_CATEGORIES, UsageRecord


def _draw(rng: random.Random, b: Band) -> float:
    if b.low <= 0 or b.high <= b.low:
        return b.central
    return math.exp(rng.uniform(math.log(b.low), math.log(b.high)))


def probability(
    usages: list[UsageRecord],
    model: EnergyModel,
    predicate: Callable[[Mapping[str, float]], bool],
    n: int = 4000,
    seed: int = 0,
) -> float:
    """P(predicate) where ``parts`` maps token category -> joules in one coefficient draw."""
    rng = random.Random(seed)
    hits = 0
    for _ in range(n):
        tier_draw: dict[tuple[int, str], float] = {}
        pue = _draw(rng, model.pue)
        parts = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
        for u in usages:
            co = model.coefficients_for(u.model)
            for cat in TOKEN_CATEGORIES:
                key = (id(co), cat)  # one shared draw per (tier, category): errors are correlated, not independent
                if key not in tier_draw:
                    tier_draw[key] = _draw(rng, co.per_token[cat])
                parts[cat] += getattr(u.usage, cat) * tier_draw[key] * pue
        hits += bool(predicate(parts))
    return hits / n
