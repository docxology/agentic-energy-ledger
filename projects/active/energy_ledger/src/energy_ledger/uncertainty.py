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

from energy_ledger.energy import Band, EnergyModel
from energy_ledger.models import TOKEN_CATEGORIES, UsageRecord


def draw_band(rng: random.Random, b: Band) -> float:
    """Draw one coefficient value from its declared band.

    Log-uniform for strictly positive bands (scale-free over orders of
    magnitude). A band with a zero lower bound cannot be log-sampled; it uses a
    triangular prior on [low, high] with mode at ``central`` (uniform when
    central == low), and a point mass only when low == central == high.
    """
    if b.high <= b.low:
        return float(b.central)
    if b.low <= 0:
        return rng.triangular(b.low, b.high, b.central)
    return math.exp(rng.uniform(math.log(b.low), math.log(b.high)))


def _draw(rng: random.Random, b: Band) -> float:
    return draw_band(rng, b)


def _draw_total(rng: random.Random, usages: list[UsageRecord], model: EnergyModel) -> dict[str, float]:
    """One correlated draw: a single coefficient per (tier, category), shared by every request of that tier."""
    pue = _draw(rng, model.pue)
    counts: dict[tuple[int, str], int] = {}
    bands: dict[tuple[int, str], Band] = {}
    for u in usages:
        co = model.coefficients_for(u.model)
        for cat in TOKEN_CATEGORIES:
            key = (id(co), cat)
            counts[key] = counts.get(key, 0) + getattr(u.usage, cat)
            bands[key] = co.per_token[cat]
    parts = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
    for key in sorted(counts, key=lambda k: (k[1], k[0])):
        parts[key[1]] += counts[key] * _draw(rng, bands[key]) * pue
    return parts


def sample_total_joules(usages: list[UsageRecord], model: EnergyModel, n: int = 20000, seed: int = 0) -> list[float]:
    """Monte-Carlo draws of total joules over the coefficient bands (reproducible)."""
    rng = random.Random(seed)
    return [sum(_draw_total(rng, usages, model).values()) for _ in range(n)]


def binned_posterior(samples: list[float], edges: list[float]) -> list[float]:
    """Fraction of samples in ``(-inf,e0), [e0,e1), ..., [e_last,inf)``: len(edges)+1 bins."""
    counts = [0] * (len(edges) + 1)
    for x in samples:
        counts[sum(x >= e for e in edges)] += 1
    return [c / len(samples) for c in counts]


def probability(
    usages: list[UsageRecord],
    model: EnergyModel,
    predicate: Callable[[Mapping[str, float]], bool],
    n: int = 4000,
    seed: int = 0,
) -> float:
    """P(predicate) where ``parts`` maps token category -> joules in one coefficient draw."""
    rng = random.Random(seed)
    return sum(bool(predicate(_draw_total(rng, usages, model))) for _ in range(n)) / n
