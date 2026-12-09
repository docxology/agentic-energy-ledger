"""A portfolio of questions the work answered, each scored in bits.

Two honest classes, never mixed silently:

* ``measured``: the evidence is an exact measurement of the thing asked (token shares, wall-clock). The posterior is a
  point mass on the measured bin, so entropy reduction equals the proper log-score gain log2(1/prior[truth]).
* ``assumption-conditional``: the evidence is propagated through declared assumptions (energy coefficients, idle
  threshold); the posterior is a distribution and bits are conditional on those assumptions.

Priors here were declared *after* the session happened (``prior_before_evidence=False``), so the bit counts measure
the value relative to a uniform prior over arbitrary bins, not a pre-registered surprise. Bits across questions are
summed only as a nominal total: the outcomes are correlated (energy depends on tokens), so the sum is an upper bound.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from energy_ledger.information import Belief, entropy_reduction, log_score_gain


@dataclass(frozen=True)
class QuestionResult:
    qid: str
    text: str
    hypotheses: tuple[str, ...]
    prior: dict[str, float]
    posterior: dict[str, float]
    basis: str  # "measured" | "assumption-conditional"
    bits_entropy: float
    bits_log_score: float | None  # only when a truth bin exists (measured)
    prior_before_evidence: bool = False

    @property
    def bits(self) -> float:
        """The number to quote: proper log score when resolved, else entropy reduction."""
        return self.bits_log_score if self.bits_log_score is not None else self.bits_entropy


def bin_index(x: float, edges: Sequence[float]) -> int:
    return sum(x >= e for e in edges)


def labels_for(edges: Sequence[float], unit: str, fmt: str = "{:g}") -> list[str]:
    e = [fmt.format(x) for x in edges]
    return [f"<{e[0]}{unit}", *[f"{a}-{b}{unit}" for a, b in zip(e, e[1:], strict=False)], f">{e[-1]}{unit}"]


def measured_question(
    qid: str, text: str, labels: Sequence[str], edges: Sequence[float], value: float
) -> QuestionResult:
    prior = Belief.uniform(list(labels))
    truth = labels[bin_index(value, edges)]
    post = Belief.of({h: 1.0 if h == truth else 0.0 for h in labels})
    return QuestionResult(
        qid,
        text,
        tuple(labels),
        dict(prior.p),
        dict(post.p),
        "measured",
        entropy_reduction(prior, post),
        log_score_gain(prior, post, truth),
    )


def conditional_question(qid: str, text: str, labels: Sequence[str], posterior: Sequence[float]) -> QuestionResult:
    prior = Belief.uniform(list(labels))
    post = Belief.of(dict(zip(labels, posterior, strict=True)))
    return QuestionResult(
        qid,
        text,
        tuple(labels),
        dict(prior.p),
        dict(post.p),
        "assumption-conditional",
        entropy_reduction(prior, post),
        None,
    )


def nominal_total(results: Sequence[QuestionResult]) -> dict[str, float]:
    m = sum(r.bits for r in results if r.basis == "measured")
    c = sum(r.bits for r in results if r.basis != "measured")
    return {"measured_bits": m, "conditional_bits": c, "nominal_total_bits": m + c}
