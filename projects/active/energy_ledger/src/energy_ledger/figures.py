"""Matplotlib figures (headless). Colour-blind-safe (Okabe-Ito) palette, direct labels, 150 dpi, alt-text in registry."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402

from energy_ledger.creation import BIN_LABELS, EDGES, CreationResult  # noqa: E402
from energy_ledger.models import TOKEN_CATEGORIES, TokenUsage  # noqa: E402

DPI = 150
CAT_COLOURS = {"input": "#56B4E9", "cache_write": "#009E73", "cache_read": "#CC79A7", "output": "#D55E00"}
CAT_LABELS = {"input": "uncached input", "cache_write": "cache write", "cache_read": "cache read", "output": "output"}
INK, GREY, BLUE, ORANGE = "#222222", "#9A9A9A", "#0072B2", "#E69F00"
plt.rcParams.update(
    {
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.titlesize": 10,
        "figure.dpi": DPI,
        "axes.edgecolor": "#555555",
    }
)


def _step_rows(r: CreationResult) -> list[dict]:
    """Per attributed step: central joules by category, band, and token counts."""
    rows = []
    for s in r.steps:
        reqs = [u for u in r.usages if s["start"] <= u.timestamp < s["end"]]
        if not reqs:
            continue
        cat = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
        toks = TokenUsage()
        lo = hi = 0.0
        for u in reqs:
            for c, j in r.model.central_by_category(u.model, u.usage).items():
                cat[c] += j
            b = r.model.joules(u.model, u.usage)
            lo, hi, toks = lo + b.low, hi + b.high, toks + u.usage
        rows.append(
            {
                "name": s["name"],
                "cat": cat,
                "central": sum(cat.values()),
                "low": lo,
                "high": hi,
                "tokens": toks,
                "n": len(reqs),
                "start": s["start"],
                "end": s["end"],
            }
        )
    return rows


def _save(fig: plt.Figure, out: Path) -> Path:
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def step_energy_figure(r: CreationResult, out: Path) -> Path:
    """Left: central energy per step stacked by token category. Right: the assumed low-high band on a log axis."""
    rows = _step_rows(r)
    n = len(rows)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 0.42 * n + 1.9), sharey=True, gridspec_kw={"width_ratios": [1.25, 1]})
    for i, row in enumerate(rows):
        left = 0.0
        for c in TOKEN_CATEGORIES:
            w = row["cat"][c] / 1e3
            a.barh(
                i,
                w,
                left=left,
                color=CAT_COLOURS[c],
                edgecolor="white",
                linewidth=0.5,
                label=CAT_LABELS[c] if i == 0 else None,
            )
            left += w
        a.text(left + 0.6, i, f"{row['central'] / 1e3:,.0f} kJ", va="center", fontsize=8, color=INK)
        b.hlines(i, row["low"] / 1e3, row["high"] / 1e3, color=GREY, lw=4, capstyle="round")
        b.plot(row["central"] / 1e3, i, "o", color=BLUE, ms=6, zorder=3)
    a.set_yticks(range(n), [r_["name"] for r_ in rows])
    a.invert_yaxis()
    a.set_xlabel("central energy (kJ)")
    a.set_title("Central estimate by token category")
    h, lab = a.get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(0.3, -0.02), fontsize=8.5)
    b.set_xscale("log")
    b.set_xlabel("energy (kJ), log scale")
    b.set_title("Assumed band (grey) and central (dot)")
    b.grid(axis="x", alpha=0.25)
    fig.suptitle("Energy of this repository's creation, by step", fontweight="bold", y=1.0)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return _save(fig, out)


def token_energy_share_figure(r: CreationResult, out: Path) -> Path:
    """Share of tokens versus share of central energy by category: where the tokens are vs where the joules are."""
    tok = dict.fromkeys(TOKEN_CATEGORIES, 0)
    en = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
    for u in r.usages:
        for c in TOKEN_CATEGORIES:
            tok[c] += getattr(u.usage, c)
        for c, j in r.model.central_by_category(u.model, u.usage).items():
            en[c] += j
    shares = {
        "tokens": {c: tok[c] / sum(tok.values()) for c in tok},
        "energy (central)": {c: en[c] / sum(en.values()) for c in en},
    }
    fig, ax = plt.subplots(figsize=(8.2, 2.6))
    for y, (name, sh) in enumerate(shares.items()):
        left = 0.0
        for c in TOKEN_CATEGORIES:
            ax.barh(
                y, sh[c], left=left, color=CAT_COLOURS[c], edgecolor="white", label=CAT_LABELS[c] if y == 0 else None
            )
            if sh[c] > 0.045:
                ax.text(
                    left + sh[c] / 2,
                    y,
                    f"{sh[c]:.0%}",
                    ha="center",
                    va="center",
                    fontsize=8.5,
                    color="white",
                    fontweight="bold",
                )
            left += sh[c]
    ax.set_yticks([0, 1], list(shares))
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.18), fontsize=8)
    ax.set_title("Cache reads dominate the token count; the energy split depends on the assumed coefficients")
    fig.tight_layout()
    return _save(fig, out)


def timeline_figure(r: CreationResult, out: Path) -> Path:
    """Cumulative output tokens and cumulative energy (central, with band) over the session, steps shaded."""
    us = sorted(r.usages, key=lambda u: u.timestamp)
    t0 = r.steps[0]["start"]
    xs, outtok, cen, lo, hi = [0.0], [0], [0.0], [0.0], [0.0]
    for u in us:
        b = r.model.joules(u.model, u.usage)
        xs.append((u.timestamp - t0) / 60)
        outtok.append(outtok[-1] + u.usage.output)
        cen.append(cen[-1] + b.central)
        lo.append(lo[-1] + b.low)
        hi.append(hi[-1] + b.high)
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.2]})
    for ax in (a, b):
        for i, s in enumerate(r.steps):
            if i % 2 == 0:
                ax.axvspan((s["start"] - t0) / 60, (s["end"] - t0) / 60, color="#F0F0F0", lw=0)
    a.step(xs, [o / 1e3 for o in outtok], where="post", color=ORANGE, lw=2)
    a.set_ylabel("cumulative output\ntokens (thousands)")
    a.set_title("Cumulative work over the creation session (grey bands alternate steps)")
    b.fill_between(
        xs, [x / 1e3 for x in lo], [x / 1e3 for x in hi], step="post", color=GREY, alpha=0.35, label="assumed band"
    )
    b.step(xs, [x / 1e3 for x in cen], where="post", color=BLUE, lw=2, label="central")
    b.set_ylabel("cumulative energy (kJ)")
    b.set_xlabel("minutes since first step")
    b.legend(frameon=False, loc="upper left")
    for ax in (a, b):
        ax.grid(alpha=0.2)
    fig.tight_layout()
    return _save(fig, out)


def _bits_axis(ax: Axes, r: CreationResult) -> None:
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
    for x, b in zip(xs, BIN_LABELS, strict=True):
        ax.text(x + 0.2, r.posterior[b] + 0.012, f"{r.posterior[b]:.2f}", ha="center", fontsize=8)
    ax.set_xticks(list(xs), BIN_LABELS, fontsize=8)
    ax.set_ylabel("probability")
    ax.set_title(f"Belief over total energy: {r.bits_gained:.2f} bits gained")
    ax.legend(frameon=False)


def posterior_figure(r: CreationResult, out: Path) -> Path:
    """Left: Monte-Carlo distribution of total joules with decade edges and 95% interval. Right: prior vs posterior."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.3, 1]})
    logs = [math.log10(x) for x in r.samples if x > 0]
    a.hist(logs, bins=60, color=BLUE, zorder=3)
    for e in EDGES:
        a.axvline(math.log10(e), color=INK, lw=0.8, ls=":")
    p = r.samples_percentiles
    a.axvspan(math.log10(p["p2.5"]), math.log10(p["p97.5"]), color=ORANGE, alpha=0.22, label="95% interval", zorder=1)
    a.axvline(math.log10(p["p50"]), color=ORANGE, lw=2.5, label="median", zorder=4)
    a.set_xlabel("log10 total energy (J), Monte-Carlo over assumed coefficient bands")
    a.set_ylabel("draws")
    a.set_title("Where the declared assumptions put the total")
    a.legend(frameon=False)
    _bits_axis(b, r)
    fig.tight_layout()
    return _save(fig, out)
