"""Join usage records, steps, energy model and beliefs into a per-step report."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from energy_ledger.energy import JOULES_PER_WH, EnergyModel
from energy_ledger.information import Belief, entropy_reduction, log_score_gain
from energy_ledger.models import Step, StepTotals, TokenUsage, UsageRecord
from energy_ledger.store import Ledger

UNATTRIBUTED = "(unattributed)"


@dataclass
class Report:
    steps: list[StepTotals]
    question: dict[str, Any] | None
    bits_entropy: float | None
    bits_log_score: float | None
    unknown_models: list[str]
    advisor_models: list[str]
    totals: StepTotals = field(default_factory=lambda: StepTotals("TOTAL"))
    landauer_j_per_bit: float = 0.0

    @property
    def joules_per_bit(self) -> dict[str, float | None] | None:
        bits = self.bits_log_score if self.bits_log_score is not None else self.bits_entropy
        if not bits or bits <= 0:
            return None
        t = self.totals
        j = t.joules_central + t.local_joules
        return {
            "low": (t.joules_low + t.local_joules) / bits,
            "central": j / bits,
            "high": (t.joules_high + t.local_joules) / bits,
            "x_landauer_central": j / bits / self.landauer_j_per_bit,
        }


def load_steps(ledger: Ledger) -> list[Step]:
    return [Step(**e["data"]) for e in ledger.of_kind("step")]


def _belief(d: dict[str, float]) -> Belief:
    return Belief.of(d)


def build_report(ledger: Ledger, usages: list[UsageRecord], model: EnergyModel) -> Report:
    ledger.verify()
    steps = sorted(load_steps(ledger), key=lambda s: s.start)
    # Keep one row per step record so repeated step names never overwrite each other.
    rows = [StepTotals(s.name, s.seconds, local_joules=s.local_joules) for s in steps]
    unattributed = StepTotals(UNATTRIBUTED)
    for u in usages:
        idx = next((i for i, s in enumerate(steps) if s.start <= u.timestamp < s.end), None)
        row = rows[idx] if idx is not None else unattributed
        row.requests += 1
        row.tokens[u.model] = row.tokens.get(u.model, TokenUsage()) + u.usage
        b = model.joules(u.model, u.usage)
        row.joules_low += b.low
        row.joules_central += b.central
        row.joules_high += b.high

    q = next(iter(ledger.of_kind("question")), None)
    q_data = q["data"] if q else None
    bits_e = bits_l = None
    if q_data:
        prior = _belief(q_data["prior"])
        beliefs = [e["data"] for e in ledger.of_kind("belief")]
        for b in beliefs:  # attribute entropy reduction to the step that produced each belief
            row = next((r for r in rows if r.name == b.get("step")), None)
            if row is not None:
                before = _belief(b.get("before") or q_data["prior"])
                row.bits_gained = (row.bits_gained or 0.0) + entropy_reduction(before, _belief(b["after"]))
        if beliefs:
            final = _belief(beliefs[-1]["after"])
            bits_e = entropy_reduction(prior, final)
            res = next(iter(ledger.of_kind("resolution")), None)
            if res:
                bits_l = log_score_gain(prior, final, res["data"]["truth"])

    all_rows = [*rows, unattributed]
    tot = StepTotals("TOTAL")
    for r in all_rows:
        tot.seconds += r.seconds
        tot.requests += r.requests
        tot.joules_low += r.joules_low
        tot.joules_central += r.joules_central
        tot.joules_high += r.joules_high
        tot.local_joules += r.local_joules
        for m, t in r.tokens.items():
            tot.tokens[m] = tot.tokens.get(m, TokenUsage()) + t
    return Report(
        [r for r in all_rows if r.requests or r.seconds or r.local_joules or r.name != UNATTRIBUTED],
        q_data,
        bits_e,
        bits_l,
        sorted(model.unknown_models),
        sorted({u.advisor_model for u in usages if u.advisor_model}),
        tot,
        model.landauer,
    )


def render_markdown(r: Report) -> str:
    def j(x: float) -> str:
        return f"{x:,.0f} J ({x / JOULES_PER_WH:.2f} Wh)"

    out = ["# Agentic energy & information ledger", ""]
    if r.question:
        out += [f"**Question:** {r.question['text']}", ""]
    out += [
        "| step | requests | tokens by model (in/cw/cr/out) | energy low–central–high (J) | local J | bits |",
        "|---|---:|---|---|---:|---:|",
    ]
    for s in [*r.steps, r.totals]:
        tk = (
            "; ".join(f"{m}: {t.input}/{t.cache_write}/{t.cache_read}/{t.output}" for m, t in sorted(s.tokens.items()))
            or "–"
        )
        bits = "–" if s.bits_gained is None else f"{s.bits_gained:+.3f}"
        out.append(
            f"| {s.name} | {s.requests} | {tk} | {s.joules_low:,.0f} – {s.joules_central:,.0f} – "
            f"{s.joules_high:,.0f} | {s.local_joules:,.1f} | {bits} |"
        )
    t = r.totals
    out += [
        "",
        f"**Total (central):** {j(t.joules_central + t.local_joules)}; "
        f"band {j(t.joules_low + t.local_joules)} … {j(t.joules_high + t.local_joules)}",
    ]
    if r.bits_entropy is not None:
        out.append(f"**Entropy reduction:** {r.bits_entropy:.3f} bits (running estimate; gameable by overconfidence)")
    if r.bits_log_score is not None:
        out.append(f"**Log-score gain on resolved truth:** {r.bits_log_score:+.3f} bits (proper score)")
    jb = r.joules_per_bit
    if jb:
        out.append(
            f"**Energy per bit:** {jb['central']:.3g} J/bit (band {jb['low']:.3g}–{jb['high']:.3g}); "
            f"≈ {jb['x_landauer_central']:.3g}× the Landauer limit ({r.landauer_j_per_bit:.3g} J/bit)"
        )
    if r.unknown_models:
        out.append(f"**Warning:** no coefficients for {r.unknown_models}; fell back to the largest tier.")
    if r.advisor_models:
        out.append(
            f"**Note:** advisor model(s) {r.advisor_models} were configured; their tokens are not separately "
            "reported in the transcript `usage` and are NOT counted (lower bound)."
        )
    out.append("**Energy coefficients are assumptions, not vendor measurements; see `src/energy_ledger/energy.py`.**")
    return "\n".join(out) + "\n"


def report_json(r: Report) -> str:
    def row(s: StepTotals) -> dict[str, Any]:
        return {
            "name": s.name,
            "seconds": s.seconds,
            "requests": s.requests,
            "tokens": {m: t.to_dict() for m, t in s.tokens.items()},
            "joules": {"low": s.joules_low, "central": s.joules_central, "high": s.joules_high},
            "local_joules": s.local_joules,
            "bits_gained": s.bits_gained,
        }

    return json.dumps(
        {
            "steps": [row(s) for s in r.steps],
            "total": row(r.totals),
            "question": r.question,
            "bits_entropy": r.bits_entropy,
            "bits_log_score": r.bits_log_score,
            "joules_per_bit": r.joules_per_bit,
            "landauer_j_per_bit": r.landauer_j_per_bit,
            "unknown_models": r.unknown_models,
            "advisor_models": r.advisor_models,
        },
        indent=2,
    )
