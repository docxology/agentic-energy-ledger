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


def _step_records(events: list[dict[str, Any]]) -> list[tuple[int, Step]]:
    return [(e["seq"], Step(**e["data"])) for e in events if e["kind"] == "step"]


def load_steps(ledger: Ledger) -> list[Step]:
    return [step for _, step in _step_records(ledger.events())]


def _belief_step_index(records: list[tuple[int, Step]], event: dict[str, Any]) -> int | None:
    """Resolve a named belief against rows sorted by start time, then ledger order."""
    name, timestamp = event["data"].get("step"), event["ts"]
    matches = [i for i, (_, step) in enumerate(records) if step.name == name]
    if len(matches) == 1:
        return matches[0]
    # A belief entered between begin and end can precede its step record.
    for i in reversed(matches):
        step = records[i][1]
        if step.start <= timestamp < step.end:
            return i
    # After run/end, prefer the latest completed step already on the ledger.
    completed = [
        (records[i][1].end, records[i][0], i)
        for i in matches
        if records[i][1].end <= timestamp and records[i][0] < event["seq"]
    ]
    return max(completed)[2] if completed else None


def _belief(d: dict[str, float]) -> Belief:
    return Belief.of(d)


def validate_semantics(ledger: Ledger) -> None:
    """Validate the semantic event chain: questions, beliefs and resolutions must agree.

    The hash chain only proves the ledger was not edited. This check rejects a
    ledger whose beliefs or resolutions do not belong to the active question, or
    whose consecutive beliefs change hypotheses, so an invalid ledger cannot
    pass ``verify`` and then fail at report time.
    """
    active_hypotheses: set[str] | None = None
    active_belief: Belief | None = None
    for ev in ledger.events():
        kind, data = ev["kind"], ev["data"]
        if kind == "question":
            prior = _belief(data["prior"])
            declared = data.get("hypotheses")
            if declared is not None and set(declared) != set(prior.p):
                raise ValueError("question hypotheses must match the prior keys")
            active_hypotheses = set(prior.p)
            active_belief = prior
        elif kind == "belief":
            after = _belief(data["after"])
            if active_belief is not None:
                if set(after.p) != set(active_belief.p):
                    raise ValueError("belief hypotheses must match the active question")
                before = _belief(data["before"]) if data.get("before") is not None else active_belief
                if set(before.p) != set(after.p):
                    raise ValueError("belief before and after must share hypotheses")
            active_belief = after
        elif kind == "resolution":
            truth = data.get("truth")
            if active_hypotheses is not None and truth not in active_hypotheses:
                raise ValueError(f"resolution truth {truth!r} is not a hypothesis of the active question")


def build_report(ledger: Ledger, usages: list[UsageRecord], model: EnergyModel) -> Report:
    ledger.verify()
    validate_semantics(ledger)
    events = ledger.events()
    records = sorted(_step_records(events), key=lambda record: record[1].start)
    steps = [step for _, step in records]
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

    question_indices = [i for i, e in enumerate(events) if e["kind"] == "question"]
    q_idx = question_indices[-1] if question_indices else None
    q = events[q_idx] if q_idx is not None else None
    q_data = q["data"] if q else None
    bits_e = bits_l = None
    if q_data and q_idx is not None:
        prior = _belief(q_data["prior"])
        belief_events = [
            (i, e) for i, e in enumerate(events) if i > q_idx and e["kind"] == "belief"
        ]
        final = prior
        for _, event in belief_events:
            data = event["data"]
            before = _belief(data["before"]) if data.get("before") is not None else final
            final = _belief(data["after"])
            step_idx = _belief_step_index(records, event)
            if step_idx is not None:
                row = rows[step_idx]
                row.bits_gained = (row.bits_gained or 0.0) + entropy_reduction(before, final)
        if belief_events:
            bits_e = entropy_reduction(prior, final)
            # Corrective events: the latest resolution recorded after the final belief wins.
            final_belief_idx = belief_events[-1][0]
            resolutions = [
                e for i, e in enumerate(events) if i > final_belief_idx and e["kind"] == "resolution"
            ]
            if resolutions:
                bits_l = log_score_gain(prior, final, resolutions[-1]["data"]["truth"])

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
