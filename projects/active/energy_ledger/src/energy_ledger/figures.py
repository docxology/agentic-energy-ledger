"""Matplotlib figures (headless). Colour-blind-safe palette; 150 dpi exports."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from energy_ledger.creation import BIN_LABELS, CreationResult  # noqa: E402

DPI = 150
BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#999999"


def step_energy_figure(r: CreationResult, out: Path) -> Path:
    rows = [s for s in r.report.steps if s.joules_central > 0]
    fig, ax = plt.subplots(figsize=(7.5, 0.5 * len(rows) + 1.5))
    for i, s in enumerate(rows):
        ax.hlines(i, s.joules_low, s.joules_high, color=GREY, lw=3)
        ax.plot(s.joules_central, i, "o", color=BLUE)
    ax.set_yticks(range(len(rows)), [s.name for s in rows])
    ax.set_xscale("log")
    ax.invert_yaxis()
    ax.set_xlabel("energy per step (J), assumed-coefficient band; dot = central")
    ax.set_title("Energy of this repository's creation, by step")
    fig.tight_layout()
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    return out


def posterior_figure(r: CreationResult, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    xs = range(len(BIN_LABELS))
    ax.bar(
        [x - 0.2 for x in xs],
        [r.prior[b] for b in BIN_LABELS],
        0.4,
        label=f"prior ({r.prior_bits:.2f} bits)",
        color=GREY,
    )
    ax.bar(
        [x + 0.2 for x in xs],
        [r.posterior[b] for b in BIN_LABELS],
        0.4,
        label=f"posterior ({r.posterior_bits:.2f} bits)",
        color=ORANGE,
    )
    ax.set_xticks(list(xs), BIN_LABELS)
    ax.set_ylabel("probability")
    ax.set_xlabel("total energy of creation")
    ax.set_title(f"Belief over total energy: {r.bits_gained:.2f} bits gained")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    return out
