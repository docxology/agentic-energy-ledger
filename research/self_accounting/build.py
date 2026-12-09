"""Rebuild the self-accounting ledger + report from committed prompt-free usage data.

Question: is the build session's token energy dominated (>50% of joules) by output tokens, rather than by
input/cache tokens? Hypotheses: output_dominated | input_dominated. Prior: uniform (1 bit). The posterior is the
Monte-Carlo probability over the energy-coefficient bands (see infrastructure/ledger/uncertainty.py), so the bits
gained are a function of coefficient uncertainty only. There is no measurable ground truth, so no log score.

Usage: uv run python research/self_accounting/build.py
"""

from __future__ import annotations

import json
from pathlib import Path

from infrastructure.ledger import (
    Belief, EnergyModel, Ledger, build_report, probability, render_markdown, report_json, usage_from_json,
)

HERE = Path(__file__).parent
spec = json.loads((HERE / "steps.json").read_text())
usages = usage_from_json((HERE / "usage.json").read_text())
model = EnergyModel()

ledger_path = HERE / "ledger.jsonl"
ledger_path.unlink(missing_ok=True)
led = Ledger(ledger_path)
hyps = ["output_dominated", "input_dominated"]
led.append("question", {"text": spec["question"], "hypotheses": hyps, "prior": {h: 0.5 for h in hyps}}, ts=spec["t0"])
for s in spec["steps"]:
    led.append("step", {"name": s["name"], "start": s["start"], "end": s["end"], "local_joules": 0.0,
                        "local_method": "not-measured (agent step)", "command": "(agent session)", "exit_code": None},
               ts=s["end"])

p_out = probability(usages, model, lambda parts: parts["output"] > 0.5 * sum(parts.values()), n=20000, seed=20261209)
post = Belief.of({"output_dominated": p_out, "input_dominated": 1 - p_out})
led.append("belief", {"step": spec["analysis_step"], "before": {h: 0.5 for h in hyps}, "after": dict(post.p),
                      "note": f"Monte-Carlo P(output>50% of joules)={p_out:.4f}, n=20000"}, ts=spec["steps"][-1]["end"])

rep = build_report(led, usages, model)
(HERE / "REPORT.md").write_text(render_markdown(rep))
(HERE / "report.json").write_text(report_json(rep))
print(render_markdown(rep))
