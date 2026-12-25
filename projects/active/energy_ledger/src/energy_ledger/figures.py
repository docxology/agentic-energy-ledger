"""Matplotlib figures (headless). Colour-blind-safe (Okabe-Ito) palette, direct labels, 150 dpi, alt-text in registry."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from energy_ledger.comparisons import UNITS  # noqa: E402
from energy_ledger.creation import BIN_LABELS, EDGES, CreationResult  # noqa: E402
from energy_ledger.models import TOKEN_CATEGORIES, StepTotals, TokenUsage  # noqa: E402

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


KIND_COLOURS = {"planning": "#56B4E9", "software": "#0072B2", "ops": "#999999", "manuscript": "#D55E00"}


def _clock(t0: float):
    """Formatter: minutes since t0 -> UTC HH:MM."""
    base = datetime.fromtimestamp(t0, tz=UTC)
    return lambda m, _=None: (base + timedelta(minutes=float(m))).strftime("%H:%M")


def timeline_figure(r: CreationResult, out: Path) -> Path:
    """Gantt of steps on the real (UTC) clock with request ticks, plus cumulative energy on the same axis."""
    t0 = r.steps[0]["start"]
    tm = {t.name: t for t in r.timings}
    n = len(r.steps)
    fig, (a, b) = plt.subplots(
        2, 1, figsize=(10.5, 0.36 * n + 4.4), sharex=True, gridspec_kw={"height_ratios": [max(2.0, 0.36 * n), 2.0]}
    )
    for i, s in enumerate(r.steps):
        t = tm[s["name"]]
        x0, w = (s["start"] - t0) / 60, (s["end"] - s["start"]) / 60
        col = KIND_COLOURS.get(t.kind, GREY)
        a.barh(i, w, left=x0, color=col, alpha=0.28, edgecolor=col, lw=0.8)
        for u in r.usages:
            if s["start"] <= u.timestamp < s["end"]:
                a.plot([(u.timestamp - t0) / 60] * 2, [i - 0.3, i + 0.3], color=col, lw=0.7)
        a.text(
            x0 + w + 0.3,
            i,
            f"{t.wall_s / 60:.1f} min, {t.utilisation:.0%} active, {t.requests} req.",
            va="center",
            fontsize=7.5,
            color=INK,
        )
    a.set_yticks(range(n), [s["name"] for s in r.steps], fontsize=8)
    a.invert_yaxis()
    a.legend(
        handles=[Patch(color=c, alpha=0.5, label=k) for k, c in KIND_COLOURS.items()],
        frameon=False,
        ncol=4,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.01),
        fontsize=8,
        title="step kind",
        title_fontsize=8,
    )
    a.set_title("Creation on the clock: each tick is one model request (active = gaps <= 120 s)")
    us = sorted(r.usages, key=lambda u: u.timestamp)
    xs, cen, lo, hi = [0.0], [0.0], [0.0], [0.0]
    for u in us:
        j = r.model.joules(u.model, u.usage)
        xs.append((u.timestamp - t0) / 60)
        cen.append(cen[-1] + j.central)
        lo.append(lo[-1] + j.low)
        hi.append(hi[-1] + j.high)
    b.fill_between(
        xs, [x / 1e3 for x in lo], [x / 1e3 for x in hi], step="post", color=GREY, alpha=0.35, label="assumed band"
    )
    b.step(xs, [x / 1e3 for x in cen], where="post", color=BLUE, lw=2, label="central")
    b.set_ylabel("cumulative energy (kJ)")
    b.set_xlabel("clock time (UTC)")
    b.xaxis.set_major_formatter(_clock(t0))
    b.legend(frameon=False, loc="upper left")
    b.grid(alpha=0.2)
    fig.tight_layout()
    return _save(fig, out)


def resources_figure(r: CreationResult, out: Path) -> Path:
    """What each kind of work cost: wall-clock, active time, energy, and share of requests."""
    kinds = [k for k in KIND_COLOURS if any(t.kind == k for t in r.timings)]
    wall = [sum(t.wall_s for t in r.timings if t.kind == k) / 60 for k in kinds]
    act = [sum(t.active_s for t in r.timings if t.kind == k) / 60 for k in kinds]
    kj = [r.kind_joules.get(k, 0.0) / 1e3 for k in kinds]
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 2.9), sharey=True)
    cols = [KIND_COLOURS[k] for k in kinds]
    axs[0].barh(kinds, wall, color=cols, alpha=0.35)
    axs[0].barh(kinds, act, color=cols)
    axs[0].set_xlabel("minutes")
    axs[0].set_title("light = wall-clock, solid = agent-active", fontsize=8.5, fontweight="normal")
    axs[1].barh(kinds, kj, color=cols)
    axs[1].set_xlabel("central energy (kJ)")
    mw = [k / (a_ * 60) * 1e3 if a_ else 0.0 for k, a_ in zip(kj, act, strict=True)]
    axs[2].barh(kinds, mw, color=cols)
    axs[2].set_xlabel("central energy / active time (W, model-implied)")
    for ax, vals in zip(axs, (wall, kj, mw), strict=True):
        for y, v in enumerate(vals):
            ax.text(v, y, f" {v:,.0f}", va="center", fontsize=8)
        ax.margins(x=0.18)
    axs[0].invert_yaxis()
    fig.suptitle("Resources by kind of work", fontweight="bold")
    fig.tight_layout()
    return _save(fig, out)


def voi_figure(r: CreationResult, out: Path) -> Path:
    """Expected bits added by learning each coefficient exactly: what a local calibration should measure first."""
    items = list(r.evpi.items())
    fig, ax = plt.subplots(figsize=(7.5, 0.5 * len(items) + 1.2))
    ax.barh([k for k, _ in items], [v for _, v in items], color=ORANGE)
    for y, (_, v) in enumerate(items):
        ax.text(v, y, f" {v:.3f}", va="center", fontsize=8.5)
    ax.invert_yaxis()
    ax.margins(x=0.15)
    ax.set_xlabel("expected bits gained by learning this coefficient exactly (EVPI)")
    ax.set_title("Which measurement is worth most?")
    fig.tight_layout()
    return _save(fig, out)


def portfolio_figure(r: CreationResult, out: Path) -> Path:
    """Bits per question against the log2(K) ceiling; measured and assumption-conditional questions kept apart."""
    qs = r.questions
    fig, ax = plt.subplots(figsize=(8.5, 0.55 * len(qs) + 1.4))
    for y, q in enumerate(qs):
        col = BLUE if q.basis == "measured" else ORANGE
        ax.barh(y, q.bits, color=col)
        ceil = math.log2(len(q.hypotheses))
        ax.plot([ceil, ceil], [y - 0.4, y + 0.4], color=INK, lw=1.5)
        ax.text(q.bits, y, f" {q.bits:.2f}", va="center", fontsize=8.5)
    ax.set_yticks(range(len(qs)), [f"{q.qid} {q.text}" for q in qs])
    ax.invert_yaxis()
    ax.legend(
        handles=[
            Patch(color=BLUE, label="measured (log score)"),
            Patch(color=ORANGE, label="assumption-conditional (entropy)"),
            Line2D([], [], color=INK, lw=1.5, label="ceiling log2(bins)"),
        ],
        frameon=False,
        fontsize=8,
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.45, -0.18),
    )
    ax.set_xlim(0, 2.3)
    ax.set_xlabel("bits")
    ax.set_title(f"Information portfolio: nominal sum {r.nominal['nominal_total_bits']:.1f} bits (upper bound)")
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


def cover_energy_tile(t: StepTotals) -> tuple[str, str]:
    """Cover headline energy tile: hosted plus local joules, matching the report total and joules-per-bit."""
    central = t.joules_central + t.local_joules
    low = t.joules_low + t.local_joules
    high = t.joules_high + t.local_joules
    return f"{central / 1e3:,.0f} kJ", f"central ({low / 1e3:,.0f}-{high / 1e3:,.0f} kJ)"


def cover_figure(r: CreationResult, out: Path, meta: dict[str, str]) -> Path:
    """Cover: title and author block, headline numbers derived from the run, and three small summary panels."""
    t = r.report.totals
    tokens = sum(u.usage.total for u in r.usages)
    d = r.default_timing
    fig = plt.figure(figsize=(8.2, 6.4), facecolor="white")
    fig.add_artist(plt.Rectangle((0, 0.70), 1, 0.30, transform=fig.transFigure, color="#0F2A43", zorder=0))
    fig.text(0.05, 0.935, meta["title"], color="white", fontsize=19.5, fontweight="bold", va="center")
    fig.text(0.05, 0.868, meta["subtitle"], color="#CFE3F5", fontsize=9.5, va="center", wrap=True)
    fig.text(0.05, 0.802, meta["author"], color="white", fontsize=12.5, fontweight="bold", va="center")
    fig.text(0.05, 0.768, meta["affiliation"], color="#CFE3F5", fontsize=8.5, va="center")
    fig.text(
        0.05,
        0.738,
        f"v{meta['version']}  ·  {meta['date']}  ·  {meta['license']}  ·  {meta['repo']}",
        color="#CFE3F5",
        fontsize=8,
        va="center",
    )
    if meta.get("doi"):
        fig.text(0.05, 0.710, f"DOI: {meta['doi']}", color="white", fontsize=9.5, fontweight="bold", va="center")
    jb = r.report.joules_per_bit or {}
    jpb = jb.get("central")
    tiles = [
        (f"{t.requests}", "model requests"),
        (f"{tokens / 1e6:.1f} M", "tokens"),
        cover_energy_tile(t),
        (f"{d['wall_s'] / 60:.0f} min", f"wall, {d['active_fraction']:.0%} active"),
        (f"{r.bits_gained:.2f} bits", "gained, total energy"),
        (f"{jpb / 1e6:.2f} MJ" if jpb else "n/a", "per bit gained"),
    ]
    for i, (big, small) in enumerate(tiles):
        x = 0.05 + i * 0.155
        fig.text(x, 0.625, big, fontsize=13.5, fontweight="bold", color=ORANGE if i >= 4 else BLUE, va="center")
        fig.text(x, 0.585, small, fontsize=6.5, color="#444444", va="center")
    ax1 = fig.add_axes((0.07, 0.17, 0.24, 0.33))
    kinds = [k for k in KIND_COLOURS if any(x.kind == k for x in r.timings)]
    ax1.barh(
        kinds,
        [sum(x.wall_s for x in r.timings if x.kind == k) / 60 for k in kinds],
        color=[KIND_COLOURS[k] for k in kinds],
    )
    ax1.invert_yaxis()
    ax1.set_title("clock time by kind (min)", fontsize=8.5)
    ax1.tick_params(labelsize=7.5)
    ax2 = fig.add_axes((0.40, 0.17, 0.24, 0.33))
    tok = {c: sum(getattr(u.usage, c) for u in r.usages) for c in TOKEN_CATEGORIES}
    en = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
    for u in r.usages:
        for c, j in r.model.central_by_category(u.model, u.usage).items():
            en[c] += j
    for y, vals in enumerate((tok, en)):
        left, tot = 0.0, sum(vals.values())
        for c in TOKEN_CATEGORIES:
            ax2.barh(y, vals[c] / tot, left=left, color=CAT_COLOURS[c], edgecolor="white", lw=0.4)
            left += vals[c] / tot
    ax2.set_yticks([0, 1], ["tokens", "energy"], fontsize=7.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 1)
    ax2.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    ax2.tick_params(labelsize=7.5)
    ax2.set_title("tokens vs joules by category", fontsize=8.5)
    ax2.legend(
        handles=[Patch(color=CAT_COLOURS[c], label=CAT_LABELS[c]) for c in TOKEN_CATEGORIES],
        frameon=False,
        fontsize=6.5,
        ncol=2,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
    )
    ax3 = fig.add_axes((0.73, 0.17, 0.24, 0.33))
    ax3.bar(range(len(BIN_LABELS)), [r.posterior[b] for b in BIN_LABELS], color=ORANGE)
    ax3.set_xticks(range(len(BIN_LABELS)), ["<10k", "10-100k", "100k-1M", ">1M"], fontsize=7, rotation=20)
    ax3.set_ylim(0, 1)
    ax3.tick_params(labelsize=7.5)
    ax3.set_title("belief over energy (J)", fontsize=8.5)
    fig.text(
        0.05,
        0.025,
        "Tokens, joules and bits of uncertainty reduced, per step and per model. "
        "Energy rests on assumed coefficients; local calibration pending.",
        fontsize=7,
        color="#555555",
    )
    return _save(fig, out)


def comparison_figure(r: CreationResult, out: Path) -> Path:
    """How many of each everyday unit the creation equals: central dot, assumed low-to-high range, log axis."""
    t = r.report.totals
    units = sorted(UNITS, key=lambda u: u.joules)
    fig, ax = plt.subplots(figsize=(8.2, 0.42 * len(units) + 1.5))
    for y, u in enumerate(units):
        lo, c, hi = t.joules_low / u.joules, t.joules_central / u.joules, t.joules_high / u.joules
        ax.hlines(y, lo, hi, color=GREY, lw=5, capstyle="round")
        ax.plot(c, y, "o", color=BLUE, ms=7, zorder=3)
        ax.text(hi * 1.25, y, f"{c:,.3g}", va="center", fontsize=8, color=INK)
    ax.axvline(1, color=INK, lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_yticks(range(len(units)), [u.label for u in units], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("number of units (1 = one unit; grey = assumed band, dot = central)")
    ax.set_title("The creation in everyday units")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    return _save(fig, out)
