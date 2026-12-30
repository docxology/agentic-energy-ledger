#!/usr/bin/env python3
"""Thin orchestrator: the first measurement and estimation is this repository's own creation.

Reads committed prompt-free usage data (data/creation_*.json), runs ``energy_ledger.creation``, and writes the ledger,
JSON/Markdown reports, nine figures, and the figure registry under output/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

FIGURES = (
    (
        "development-cover.png",
        "Cover: the energy and information ledger of its own creation",
        "fig:cover",
        "Title, author and development version above six headline numbers (requests, tokens, central energy, wall-clock, bits "
        "gained, joules per bit) and three panels: clock time by kind, token versus energy share by category, and the "
        "belief over total energy.",
    ),
    (
        "comparison.png",
        "The creation in everyday energy units",
        "fig:comparison",
        "Horizontal range plot on a log axis: for each everyday unit, how many units the creation equals, "
        "with the assumed low-to-high band and the central estimate.",
    ),
    (
        "step_energy.png",
        "Energy of the creation by step",
        "fig:step_energy",
        "Left: stacked horizontal bars of central energy per step split by token category. "
        "Right: the assumed low-to-high band per step on a log axis.",
    ),
    (
        "token_energy_share.png",
        "Share of tokens versus share of central energy by category",
        "fig:token_energy_share",
        "Two 100 percent stacked bars comparing each token category's share of tokens with its share of central energy.",
    ),
    (
        "timeline.png",
        "Creation timeline on the clock",
        "fig:timeline",
        "Top: Gantt of steps on UTC clock time coloured by kind with one tick per model request. Bottom: cumulative central energy with the assumed band shaded.",
    ),
    (
        "resources.png",
        "Resources by kind of work",
        "fig:resources",
        "Three bar panels by step kind: wall-clock and active minutes, central energy, and implied mean power.",
    ),
    (
        "voi.png",
        "Value of information per coefficient",
        "fig:voi",
        "Horizontal bars of the expected bits gained by learning each energy coefficient exactly.",
    ),
    (
        "portfolio.png",
        "Information portfolio",
        "fig:portfolio",
        "Bits gained per question, measured versus assumption-conditional, against each question's log2 ceiling.",
    ),
    (
        "posterior.png",
        "Monte-Carlo distribution of total energy and the belief update",
        "fig:posterior",
        "Left: histogram of log10 total joules with decade edges, median and 95 percent interval. "
        "Right: prior versus posterior bars over four energy decades.",
    ),
)


def _register_figures(registry: Path) -> None:
    """Register figures with the template FigureManager so manuscript labels bind to files (skipped if absent)."""
    root = next((p for p in ROOT.parents if (p / "infrastructure").is_dir() and (p / "pyproject.toml").is_file()), None)
    if root is None:
        return
    sys.path.insert(0, str(root))
    from infrastructure.documentation.figure_manager import FigureManager

    fm = FigureManager(registry_file=str(registry))
    fm.figures, fm.counter = {}, 0
    for filename, caption, label, alt in FIGURES:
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
    from energy_ledger.figures import (
        comparison_figure,
        cover_figure,
        portfolio_figure,
        posterior_figure,
        resources_figure,
        step_energy_figure,
        timeline_figure,
        token_energy_share_figure,
        voi_figure,
    )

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
                "questions": {
                    q.qid: {"basis": q.basis, "bits": q.bits, "posterior": q.posterior} for q in result.questions
                },
                "nominal": result.nominal,
                "evpi_bits": result.evpi,
                "timing_by_threshold": {str(k): v for k, v in result.thresholds.items()},
            },
            indent=2,
        )
    )
    fig = out / "figures"
    import yaml

    cfg = yaml.safe_load((ROOT / "manuscript" / "config.yaml").read_text())
    meta = {
        "title": cfg["paper"]["title"],
        "subtitle": cfg["paper"]["subtitle"],
        "author": cfg["authors"][0]["name"],
        "affiliation": f"{cfg['authors'][0]['affiliation']}  ·  ORCID {cfg['authors'][0]['orcid']}",
        "version": cfg["paper"]["version"],
        "date": cfg["paper"]["date"],
        "license": cfg["metadata"]["license"],
        "repo": cfg["publication"]["github_repository"],
        "doi": cfg["publication"].get("doi", ""),
    }
    cover_figure(result, fig / "development-cover.png", meta)
    comparison_figure(result, fig / "comparison.png")
    step_energy_figure(result, fig / "step_energy.png")
    token_energy_share_figure(result, fig / "token_energy_share.png")
    timeline_figure(result, fig / "timeline.png")
    posterior_figure(result, fig / "posterior.png")
    resources_figure(result, fig / "resources.png")
    voi_figure(result, fig / "voi.png")
    portfolio_figure(result, fig / "portfolio.png")
    _register_figures(fig / "figure_registry.json")
    print(f"bits gained: {result.bits_gained:.3f}; total central J: {result.report.totals.joules_central:,.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
