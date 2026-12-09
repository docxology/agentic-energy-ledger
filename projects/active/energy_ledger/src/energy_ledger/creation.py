"""Self-accounting of this repository's own creation: the first measurement and estimation.

Question (specific, decidable in the sense of a posterior over energy decades):
    "What was the total energy, in joules, of the agentic work that created this repository?"
Hypotheses are log-decade bins of total joules. Prior: uniform over the bins (maximum entropy, log2(K) bits).
Posterior: the Monte-Carlo distribution of total joules over the assumed coefficient bands, binned.
Bits gained = H(prior) − H(posterior). There is no measurable ground truth for hosted-model energy, so no log
score is available; the result is explicitly conditional on the declared coefficient bands.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from energy_ledger.accounting import Report, build_report
from energy_ledger.energy import EnergyModel
from energy_ledger.information import Belief
from energy_ledger.models import UsageRecord
from energy_ledger.store import Ledger
from energy_ledger.transcript import usage_from_json
from energy_ledger.uncertainty import binned_posterior, probability, sample_total_joules

EDGES = [1e4, 1e5, 1e6]  # J
BIN_LABELS = ["<10 kJ", "10-100 kJ", "100 kJ-1 MJ", ">1 MJ"]
QUESTION = "What was the total energy (J) of the agentic work that created this repository?"


@dataclass
class CreationResult:
    report: Report
    prior: dict[str, float]
    posterior: dict[str, float]
    bits_gained: float
    prior_bits: float
    posterior_bits: float
    p_output_dominated: float
    n_samples: int
    samples_percentiles: dict[str, float]
    local: dict[str, Any]
    usages: list[UsageRecord]
    samples: list[float]
    model: EnergyModel
    steps: list[dict[str, Any]]


def load_inputs(data_dir: Path) -> tuple[list[UsageRecord], dict[str, Any], dict[str, Any]]:
    usages = usage_from_json((data_dir / "creation_usage.json").read_text())
    steps = json.loads((data_dir / "creation_steps.json").read_text())
    local_path = data_dir / "creation_local.json"
    return usages, steps, json.loads(local_path.read_text()) if local_path.exists() else {}


def analyse(
    data_dir: Path, ledger_path: Path, model: EnergyModel | None = None, n: int = 20000, seed: int = 20261209
) -> CreationResult:
    model = model or EnergyModel()
    usages, spec, local = load_inputs(data_dir)
    if ledger_path.exists():
        ledger_path.unlink()
    led = Ledger(ledger_path)
    prior = Belief.uniform(BIN_LABELS)
    led.append("question", {"text": QUESTION, "hypotheses": BIN_LABELS, "prior": dict(prior.p)}, ts=spec["t0"])
    for s in spec["steps"]:
        loc = local.get(s["name"], {})
        led.append(
            "step",
            {
                "name": s["name"],
                "start": s["start"],
                "end": s["end"],
                "local_joules": loc.get("joules", 0.0),
                "local_method": loc.get("method", ""),
                "command": s.get("note", "(agent session)"),
                "exit_code": None,
            },
            ts=s["end"],
        )
    samples = sorted(sample_total_joules(usages, model, n, seed))
    post = Belief.of(dict(zip(BIN_LABELS, binned_posterior(samples, EDGES), strict=True)))
    led.append(
        "belief",
        {
            "step": spec["steps"][-1]["name"],
            "before": dict(prior.p),
            "after": dict(post.p),
            "note": f"Monte-Carlo over coefficient bands, n={n}, seed={seed}",
        },
        ts=spec["steps"][-1]["end"],
    )
    rep = build_report(led, usages, model)
    p_out = probability(usages, model, lambda parts: parts["output"] > 0.5 * sum(parts.values()), n=n, seed=seed)
    pct = {f"p{q}": samples[min(n - 1, int(q / 100 * n))] for q in (2.5, 50, 97.5)}
    return CreationResult(
        rep,
        dict(prior.p),
        dict(post.p),
        prior.entropy_bits - post.entropy_bits,
        prior.entropy_bits,
        post.entropy_bits,
        p_out,
        n,
        pct,
        local,
        usages,
        samples,
        model,
        spec["steps"],
    )
