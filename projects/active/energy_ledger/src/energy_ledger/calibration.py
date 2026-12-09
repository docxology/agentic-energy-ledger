"""Fit measured joules/token from local-LLM runs and turn them into ledger coefficients with CIs.

Model: ``net_joules = a·prompt_tokens + b·output_tokens + c`` (a: prefill J/token, b: decode J/token,
c: fixed per-request overhead). Ordinary least squares; 95% bootstrap CI by resampling measurements.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

import numpy as np

from energy_ledger.energy import Band, EnergyModel, ModelCoefficients
from energy_ledger.localllm import Measurement


@dataclass(frozen=True)
class Fit:
    model: str
    prefill: Band  # J per prompt token
    decode: Band  # J per output token
    overhead_joules: float
    n: int
    r2: float
    source: str  # measurement rung (external / nvml / rapl / ...)


def _ols(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    return np.asarray(beta, dtype=float)


def fit_per_token(ms: list[Measurement], bootstrap: int = 2000, seed: int = 0) -> Fit:
    if len(ms) < 6:
        raise ValueError("need at least 6 measurements to fit 3 parameters with a CI")
    models = {m.model for m in ms}
    if len(models) != 1:
        raise ValueError(f"fit one model at a time, got {sorted(models)}")
    x = np.array([[m.prompt_tokens, m.output_tokens, 1.0] for m in ms])
    y = np.array([m.net_joules for m in ms])
    if np.linalg.matrix_rank(x) < 3:
        raise ValueError("design is rank-deficient: vary prompt and output lengths independently")
    beta = _ols(x, y)
    resid = y - x @ beta
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float((resid**2).sum()) / ss_tot if ss_tot > 0 else 1.0
    rng, n, boots = random.Random(seed), len(ms), []
    for _ in range(bootstrap):
        idx = [rng.randrange(n) for _ in range(n)]
        xb = x[idx]
        if np.linalg.matrix_rank(xb) == 3:
            boots.append(_ols(xb, y[idx]))
    b = np.array(boots) if boots else beta[None, :]

    def band(i: int) -> Band:
        lo, hi = np.percentile(b[:, i], [2.5, 97.5])
        c = float(beta[i])
        lo, hi = max(0.0, float(lo)), max(0.0, float(hi))
        return Band(min(lo, max(c, 0.0)), max(c, 0.0), max(hi, c, 0.0))

    srcs = {m.source for m in ms}
    return Fit(next(iter(models)), band(0), band(1), float(beta[2]), n, r2, "+".join(sorted(srcs)))


def to_coefficients(fit: Fit, cache_read_ratio: tuple[float, float, float] = (0.01, 0.1, 0.5)) -> ModelCoefficients:
    """Measured prefill/decode bands. ``cache_read`` is NOT measurable via Ollama: it is the prefill band
    scaled by an explicit assumed ratio (low, central, high), and the coefficient set is labelled accordingly."""
    lo, c, hi = cache_read_ratio
    cr = Band(fit.prefill.low * lo, fit.prefill.central * c, fit.prefill.high * hi)
    return ModelCoefficients(
        {"input": fit.prefill, "cache_write": fit.prefill, "cache_read": cr, "output": fit.decode},
        source=f"measured:{fit.source}; cache_read=assumed ratio {cache_read_ratio}",
    )


def calibrated_model(fits: list[Fit], base: EnergyModel | None = None) -> EnergyModel:
    """Local models get *measured* coefficients (matched by full model name first); others keep ``base`` tiers."""
    base = base or EnergyModel()
    coeffs = {f.model.lower(): to_coefficients(f) for f in fits}
    coeffs.update(base._coeffs)  # noqa: SLF001 - same package; measured entries stay first in lookup order
    return EnergyModel(coeffs, base.pue, base.temperature_k)


def anchor_hosted(base: EnergyModel, fit: Fit, tier: str, scale: Band) -> EnergyModel:
    """OPT-IN, explicitly assumed transfer: hosted ``tier`` = measured local per-token bands × ``scale`` band.

    ``scale`` encodes how much more energy per token the hosted model uses than the measured local one (parameter
    count, batching efficiency, hardware generation). It is a declared assumption; narrowing it needs vendor data."""
    meas = to_coefficients(fit)
    scaled = {
        c: Band(b.low * scale.low, b.central * scale.central, b.high * scale.high) for c, b in meas.per_token.items()
    }
    coeffs = dict(base._coeffs)  # noqa: SLF001
    coeffs[tier] = ModelCoefficients(scaled, source=f"anchored:{fit.model} x scale{scale}")
    return EnergyModel(coeffs, base.pue, base.temperature_k)
