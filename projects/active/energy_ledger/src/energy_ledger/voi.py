"""Value of information in bits: which coefficient is worth measuring first?

Total joules = PUE * sum_{tier,category} n[tier,cat] * eps[tier,cat]. Learning one coefficient exactly (it is drawn
from its band, then revealed) leaves the others uncertain. The expected posterior entropy over the decade bins, averaged
over the revealed value, subtracted from the current posterior entropy, is the expected bits that measurement adds
(expected value of perfect information, EVPI, in bits). The ranking says what a local-LLM calibration should target.
"""

from __future__ import annotations

import math
import random
from collections import defaultdict

from energy_ledger.energy import Band, EnergyModel
from energy_ledger.models import TOKEN_CATEGORIES, UsageRecord
from energy_ledger.uncertainty import binned_posterior


def _log_draw(rng: random.Random, b: Band) -> float:
    if b.low <= 0 or b.high <= b.low:
        return float(b.central)
    return float(math.exp(rng.uniform(math.log(b.low), math.log(b.high))))


def aggregate(usages: list[UsageRecord], model: EnergyModel) -> dict[tuple[str, str], tuple[int, Band]]:
    """(tier-key, category) -> (total tokens, coefficient band). One entry per shared coefficient."""
    tot: dict[tuple[str, str], int] = defaultdict(int)
    band: dict[tuple[str, str], Band] = {}
    for u in usages:
        co = model.coefficients_for(u.model)
        tier = next((k for k, v in model._coeffs.items() if v is co), u.model)  # noqa: SLF001
        for c in TOKEN_CATEGORIES:
            tot[(tier, c)] += getattr(u.usage, c)
            band[(tier, c)] = co.per_token[c]
    return {k: (n, band[k]) for k, n in tot.items()}


def _entropy(p: list[float]) -> float:
    return -sum(x * math.log2(x) for x in p if x > 0)


def _total(rng: random.Random, agg: dict, pue: Band, fixed: dict[object, float]) -> float:
    pue_v = fixed["pue"] if "pue" in fixed else _log_draw(rng, pue)
    s = 0.0
    for k, (n, b) in agg.items():
        s += n * (fixed[k] if k in fixed else _log_draw(rng, b))
    return s * pue_v


def evpi_bits(
    usages: list[UsageRecord], model: EnergyModel, edges: list[float], outer: int = 60, inner: int = 600, seed: int = 0
) -> dict[str, float]:
    """Expected bits added by learning each coefficient (and PUE) exactly. Keys: 'tier/category' or 'pue'."""
    agg = aggregate(usages, model)
    rng = random.Random(seed)
    base = [_total(rng, agg, model.pue, {}) for _ in range(outer * inner)]
    h0 = _entropy(binned_posterior(base, edges))
    out: dict[str, float] = {}
    targets: list[tuple[str, object, Band]] = [("pue", "pue", model.pue)] + [
        (f"{k[0]}/{k[1]}", k, b) for k, (_, b) in agg.items()
    ]
    for name, key, band in targets:
        hs = []
        for _ in range(outer):
            v = _log_draw(rng, band)
            samples = [_total(rng, agg, model.pue, {key: v}) for _ in range(inner)]
            hs.append(_entropy(binned_posterior(samples, edges)))
        out[name] = max(0.0, h0 - sum(hs) / len(hs))
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))
