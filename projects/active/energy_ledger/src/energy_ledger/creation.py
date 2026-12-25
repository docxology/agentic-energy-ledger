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
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from energy_ledger.accounting import Report, build_report
from energy_ledger.energy import EnergyModel
from energy_ledger.information import Belief
from energy_ledger.models import UsageRecord
from energy_ledger.questions import (
    QuestionResult,
    bin_index,
    conditional_question,
    labels_for,
    measured_question,
    nominal_total,
)
from energy_ledger.store import Ledger
from energy_ledger.timing import THRESHOLDS, StepTiming, step_timings, totals_by_threshold
from energy_ledger.transcript import usage_from_json
from energy_ledger.uncertainty import binned_posterior, probability, sample_total_joules
from energy_ledger.voi import evpi_bits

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
    timings: list[StepTiming] = field(default_factory=list)
    thresholds: dict[float, dict[str, float]] = field(default_factory=dict)
    questions: list[QuestionResult] = field(default_factory=list)
    nominal: dict[str, float] = field(default_factory=dict)
    evpi: dict[str, float] = field(default_factory=dict)
    words: int = 0
    kind_joules: dict[str, float] = field(default_factory=dict)

    @property
    def default_timing(self) -> dict[str, float]:
        return self.thresholds[120.0]


def prose_words(manuscript_dir: Path) -> int:
    """Words of manuscript prose: numbered sections only; tables, code fences, tokens and markup excluded."""
    n = 0
    for f in sorted(manuscript_dir.glob("0[0-9]_*.md")):
        fence = False
        for line in f.read_text().splitlines():
            if line.strip().startswith("```"):
                fence = not fence
                continue
            if fence or line.lstrip().startswith("|"):
                continue
            n += len(re.findall(r"[A-Za-z][A-Za-z'-]+", re.sub(r"\{\{[^}]*\}\}|\$[^$]*\$|\(\#[^)]*\)", " ", line)))
    return n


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
    led = Ledger(ledger_path)
    prior = Belief.uniform(BIN_LABELS)
    samples = sorted(sample_total_joules(usages, model, n, seed))
    post = Belief.of(dict(zip(BIN_LABELS, binned_posterior(samples, EDGES), strict=True)))
    generated: list[tuple[str, dict[str, Any], float]] = [
        (
            "question",
            {"text": QUESTION, "hypotheses": BIN_LABELS, "prior": dict(prior.p)},
            spec["t0"],
        )
    ]
    for s in spec["steps"]:
        loc = local.get(s["name"], {})
        generated.append(
            (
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
                s["end"],
            )
        )
    generated.append(
        (
            "belief",
            {
                "step": spec["steps"][-1]["name"],
                "before": dict(prior.p),
                "after": dict(post.p),
                "note": f"Monte-Carlo over coefficient bands, n={n}, seed={seed}",
            },
            spec["steps"][-1]["end"],
        )
    )
    # Never unlink an existing ledger: it is append-only and may hold corrective events. Verify that any existing
    # prefix matches what the committed inputs generate, append only missing generated events, and keep any
    # trailing corrective events intact.
    existing = led.events() if ledger_path.exists() else []
    if existing:
        led.verify()
        for ev, (kind, data, ts) in zip(existing, generated, strict=False):
            if ev["kind"] != kind or ev["data"] != data or float(ev["ts"]) != float(ts):
                raise ValueError(
                    "existing ledger does not match the current creation inputs; refusing to overwrite it"
                )
    if len(existing) < len(generated):
        for kind, data, ts in generated[len(existing) :]:
            led.append(kind, data, ts)
    rep = build_report(led, usages, model)
    p_out = probability(usages, model, lambda parts: parts["output"] > 0.5 * sum(parts.values()), n=n, seed=seed)
    pct = {f"p{q}": samples[min(n - 1, int(q / 100 * n))] for q in (2.5, 50, 97.5)}
    tm = step_timings(spec["steps"], usages, 120.0)
    th = totals_by_threshold(spec["steps"], usages)
    wall_min = th[120.0]["wall_s"] / 60
    tok = {c: sum(getattr(u.usage, c) for u in usages) for c in ("input", "cache_write", "cache_read", "output")}
    cr_share = tok["cache_read"] / max(1, sum(tok.values()))
    fr_edges = [0.25, 0.5, 0.75]
    fr_labels = labels_for([25, 50, 75], "%")
    fr_post = [0.0] * 4
    for t_ in THRESHOLDS:
        fr_post[bin_index(th[t_]["active_fraction"], fr_edges)] += 1 / len(THRESHOLDS)
    qs = [
        conditional_question("Q1", "Total energy decade (J)", BIN_LABELS, [post.p[b] for b in BIN_LABELS]),
        measured_question(
            "Q2", "Cache-read share of tokens", labels_for([50, 80, 95], "%"), [50, 80, 95], cr_share * 100
        ),
        measured_question("Q3", "Session wall-clock", labels_for([15, 60, 240], " min"), [15, 60, 240], wall_min),
        conditional_question("Q4", "Agent-active fraction of wall-clock", fr_labels, fr_post),
    ]
    kj: dict[str, float] = {}
    by_name = {s_.name: s_.joules_central for s_ in rep.steps}
    for s_ in spec["steps"]:
        kj[s_.get("kind", "software")] = kj.get(s_.get("kind", "software"), 0.0) + by_name.get(s_["name"], 0.0)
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
        tm,
        th,
        qs,
        nominal_total(qs),
        evpi_bits(usages, model, EDGES, outer=40, inner=400, seed=seed),
        prose_words(data_dir.parent / "manuscript"),
        kj,
    )
