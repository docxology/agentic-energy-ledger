#!/usr/bin/env python3
"""Thin orchestrator: first measurement/estimation = this repository's own creation.

Reads committed prompt-free usage data (data/creation_*.json), runs the ledger analysis in
``energy_ledger.creation``, writes output/data/creation_report.json, the ledger, and two figures.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _register_figures(registry: Path) -> None:
    """Register figures with the template's FigureManager so manuscript labels bind to files (skipped standalone)."""
    root = next((p for p in ROOT.parents if (p / "infrastructure").is_dir() and (p / "pyproject.toml").is_file()), None)
    if root is None:
        return
    sys.path.insert(0, str(root))
    from infrastructure.documentation.figure_manager import FigureManager

    fm = FigureManager(registry_file=str(registry))
    fm.figures, fm.counter = {}, 0
    for filename, caption, label, alt in (
        (
            "step_energy.png",
            "Energy per step with assumed band",
            "fig:step_energy",
            "Horizontal ranges show the low-to-high assumed energy band per step on a log axis; dots mark the central estimate.",
        ),
        (
            "posterior.png",
            "Prior and posterior belief over the energy decade",
            "fig:posterior",
            "Paired bars compare a uniform prior with the Monte-Carlo posterior over four energy decades.",
        ),
    ):
        fm.register_figure(
            filename=filename,
            caption=caption,
            label=label,
            section="Results",
            generated_by="creation_analysis.py",
            metadata={"alt_text": alt, "source": "energy_ledger"},
        )


def main() -> int:
    from energy_ledger.accounting import render_markdown, report_json
    from energy_ledger.creation import analyse
    from energy_ledger.figures import posterior_figure, step_energy_figure

    out = ROOT / "output"
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    result = analyse(ROOT / "data", out / "data" / "creation_ledger.jsonl")
    (out / "data" / "creation_report.json").write_text(report_json(result.report))
    (out / "data" / "creation_report.md").write_text(render_markdown(result.report))
    (out / "data" / "creation_posterior.json").write_text(
        json.dumps(
            {
                "prior": result.prior,
                "posterior": result.posterior,
                "bits_gained": result.bits_gained,
                "p_output_dominated": result.p_output_dominated,
                "percentiles_J": result.samples_percentiles,
            },
            indent=2,
        )
    )
    step_energy_figure(result, out / "figures" / "step_energy.png")
    posterior_figure(result, out / "figures" / "posterior.png")
    _register_figures(out / "figures" / "figure_registry.json")
    print(f"bits gained: {result.bits_gained:.3f}; total central J: {result.report.totals.joules_central:,.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
