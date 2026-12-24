"""Bits of uncertainty about a question: Shannon entropy, KL gain, proper log score.

Two complementary measures (both in bits):

* ``entropy_reduction`` = H(prior) - H(posterior). Cheap, but a belief can be
  made "sharper" by overconfidence without being right.
* ``log_score_gain`` = log2(posterior[truth] / prior[truth]) once the question
  resolves. This is a *proper* scoring rule: confidently wrong beliefs lose bits.
  It is the measure to trust; entropy reduction is the running estimate.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

_EPS = 1e-12


def _normalise(p: Mapping[str, float]) -> dict[str, float]:
    if not isinstance(p, Mapping):
        raise ValueError("belief must be a mapping of hypothesis to probability")
    if not p:
        raise ValueError("belief needs at least one hypothesis")
    for h, v in p.items():
        if not isinstance(h, str):
            raise ValueError("hypothesis keys must be strings")
        if isinstance(v, bool) or not isinstance(v, int | float):
            raise ValueError(f"probability for {h!r} must be a number")
        if not math.isfinite(v):
            raise ValueError(f"probability for {h!r} must be finite")
        if v < 0:
            raise ValueError("probabilities must be non-negative")
    z = sum(p.values())
    if z <= 0:
        raise ValueError("probabilities must not all be zero")
    return {h: v / z for h, v in p.items()}


@dataclass(frozen=True)
class Belief:
    """A probability distribution over mutually exclusive hypotheses."""

    p: Mapping[str, float]

    @classmethod
    def of(cls, p: Mapping[str, float]) -> Belief:
        return cls(_normalise(p))

    @classmethod
    def uniform(cls, hypotheses: list[str]) -> Belief:
        return cls.of({h: 1.0 for h in hypotheses})

    @property
    def entropy_bits(self) -> float:
        return -sum(v * math.log2(v) for v in self.p.values() if v > 0)

    @property
    def max_entropy_bits(self) -> float:
        return math.log2(len(self.p))

    def update(self, likelihood: Mapping[str, float]) -> Belief:
        """Bayes: posterior ∝ prior × P(evidence | h). Missing hypotheses get likelihood 0."""
        return Belief.of({h: v * likelihood.get(h, 0.0) for h, v in self.p.items()})

    def kl_bits_to(self, other: Belief) -> float:
        """D_KL(other ‖ self): bits learned moving from this prior to ``other``."""
        return sum(q * math.log2(q / max(self.p.get(h, 0.0), _EPS)) for h, q in other.p.items() if q > 0)


def entropy_reduction(prior: Belief, posterior: Belief) -> float:
    if set(prior.p) != set(posterior.p):
        raise ValueError("prior and posterior must share hypotheses")
    return prior.entropy_bits - posterior.entropy_bits


def log_score_gain(prior: Belief, posterior: Belief, truth: str) -> float:
    """Bits gained on the realised answer; negative when the update moved away from truth."""
    if truth not in prior.p:
        raise ValueError(f"unknown hypothesis: {truth}")
    return math.log2(max(posterior.p[truth], _EPS)) - math.log2(max(prior.p[truth], _EPS))
