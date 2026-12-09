"""Manuscript ``{{TOKEN}}`` values derived only from generated analysis outputs (no hand-typed results)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from energy_ledger.comparisons import UNITS, equivalents, fmt
from energy_ledger.creation import BIN_LABELS, CreationResult
from energy_ledger.energy import JOULES_PER_WH
from energy_ledger.models import TOKEN_CATEGORIES, TokenUsage


def _num(x: float, digits: int = 3) -> str:
    return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:.{digits}g}"


def _step_table(r: CreationResult) -> str:
    head = (
        "| step | req. | input | cache wr. | cache rd. | output | central J | band J |\n"
        "|"
        + "-" * 34
        + "|"
        + "-" * 6
        + ":|"
        + "-" * 8
        + ":|"
        + "-" * 11
        + ":|"
        + "-" * 13
        + ":|"
        + "-" * 9
        + ":|"
        + "-" * 10
        + ":|"
        + "-" * 20
        + "|"
    )
    rows = []
    for s in r.report.steps:
        if not s.requests:
            continue
        t = sum(s.tokens.values(), TokenUsage())
        rows.append(
            f"| {s.name} | {s.requests} | {t.input:,} | {t.cache_write:,} | {t.cache_read:,} | {t.output:,} | "
            f"{s.joules_central:,.0f} | {s.joules_low:,.0f} to {s.joules_high:,.0f} |"
        )
    return "\n".join([head, *rows])


def _clock_table(r: CreationResult) -> str:
    head = (
        "| step | kind | wall min | active min | active | req. |\n|"
        + "-" * 34
        + "|"
        + "-" * 12
        + "|"
        + "-" * 9
        + ":|"
        + "-" * 11
        + ":|"
        + "-" * 8
        + ":|"
        + "-" * 6
        + ":|"
    )
    rows = [
        f"| {t.name} | {t.kind} | {t.wall_s / 60:.1f} | {t.active_s / 60:.1f} | {t.utilisation:.0%} | {t.requests} |"
        for t in r.timings
        if t.requests
    ]
    return "\n".join([head, *rows])


def _kind_table(r: CreationResult) -> str:
    head = (
        "| kind | wall min | active min | central kJ | share of kJ |\n|"
        + "-" * 14
        + "|"
        + "-" * 9
        + ":|"
        + "-" * 11
        + ":|"
        + "-" * 12
        + ":|"
        + "-" * 12
        + ":|"
    )
    tot = sum(r.kind_joules.values()) or 1.0
    rows = []
    for k in ("planning", "software", "ops", "manuscript"):
        ts = [t for t in r.timings if t.kind == k]
        rows.append(
            f"| {k} | {sum(t.wall_s for t in ts) / 60:.1f} | {sum(t.active_s for t in ts) / 60:.1f} | "
            f"{r.kind_joules.get(k, 0.0) / 1e3:,.0f} | {r.kind_joules.get(k, 0.0) / tot:.0%} |"
        )
    return "\n".join([head, *rows])


def _question_table(r: CreationResult) -> str:
    head = (
        "| id | question | basis | bins | bits |\n|"
        + "-" * 5
        + "|"
        + "-" * 38
        + "|"
        + "-" * 24
        + "|"
        + "-" * 6
        + ":|"
        + "-" * 7
        + ":|"
    )
    rows = [f"| {q.qid} | {q.text} | {q.basis} | {len(q.hypotheses)} | {q.bits:.2f} |" for q in r.questions]
    return "\n".join([head, *rows])


def _compare_table(r: CreationResult) -> str:
    t = r.report.totals
    head = (
        "| unit | J per unit | basis | low | central | high |\n|"
        + "-" * 36
        + "|"
        + "-" * 11
        + ":|"
        + "-" * 42
        + "|"
        + "-" * 9
        + ":|"
        + "-" * 9
        + ":|"
        + "-" * 9
        + ":|"
    )
    rows = []
    for u in sorted(UNITS, key=lambda u: u.joules):
        e = [equivalents(x)[u.key] for x in (t.joules_low, t.joules_central, t.joules_high)]
        rows.append(f"| {u.label} | {u.joules:,.4g} | {u.basis} | {fmt(e[0])} | {fmt(e[1])} | {fmt(e[2])} |")
    return "\n".join([head, *rows])


def _timing_vars(r: CreationResult) -> dict[str, str]:
    d = r.default_timing
    wall_m, act_m = d["wall_s"] / 60, d["active_s"] / 60
    kj = r.report.totals.joules_central / 1e3
    man = [t for t in r.timings if t.kind == "manuscript"]
    man_wall = sum(t.wall_s for t in man) / 60
    man_kj = r.kind_joules.get("manuscript", 0.0) / 1e3
    kw = max(r.words, 1) / 1000
    tokens = sum(u.usage.total for u in r.usages)
    nom, ms = r.nominal, [q for q in r.questions if q.basis == "measured"]
    v = {
        "WALL_MIN": f"{wall_m:.1f}",
        "ACTIVE_MIN": f"{act_m:.1f}",
        "ACTIVE_PCT": f"{d['active_fraction']:.0%}",
        "ACTIVE_PCT_60": f"{r.thresholds[60.0]['active_fraction']:.0%}",
        "ACTIVE_PCT_300": f"{r.thresholds[300.0]['active_fraction']:.0%}",
        "MEAN_POWER_W": f"{r.report.totals.joules_central / max(d['active_s'], 1):.0f}",
        "MANUSCRIPT_WORDS": f"{r.words:,}",
        "KJ_PER_KWORD": f"{kj / kw:,.0f}",
        "MIN_PER_KWORD": f"{wall_m / kw:.1f}",
        "TOK_PER_WORD": f"{tokens / max(r.words, 1):,.0f}",
        "MAN_ONLY_KJ": f"{man_kj:,.0f}",
        "MAN_ONLY_MIN": f"{man_wall:.1f}",
        "MAN_ONLY_PCT": f"{man_kj / max(kj, 1e-9):.0%}",
        "CLOCK_TABLE": _clock_table(r),
        "KIND_TABLE": _kind_table(r),
        "QUESTION_TABLE": _question_table(r),
        "BITS_MEASURED": f"{nom['measured_bits']:.1f}",
        "BITS_CONDITIONAL": f"{nom['conditional_bits']:.1f}",
        "BITS_NOMINAL": f"{nom['nominal_total_bits']:.1f}",
        "BITS_PER_MJ": f"{nom['nominal_total_bits'] / max(kj, 1e-9) * 1e3:.1f}",
        "BITS_PER_MIN": f"{nom['nominal_total_bits'] / max(wall_m, 1e-9):.2f}",
        "BITS_PER_KWORD": f"{nom['nominal_total_bits'] / kw:.1f}",
        "J_PER_NOMINAL_BIT": _num(r.report.totals.joules_central / max(nom["nominal_total_bits"], 1e-9)),
        "N_MEASURED_Q": str(len(ms)),
        "Q2_BITS": f"{r.questions[1].bits:.2f}",
        "Q3_BITS": f"{r.questions[2].bits:.2f}",
        "Q4_BITS": f"{r.questions[3].bits:.2f}",
    }
    ev = list(r.evpi.items())
    top, second = ev[0], ev[1]
    v.update(
        {
            "VOI_TOP": f"`{top[0]}`",
            "VOI_TOP_BITS": f"{top[1]:.2f}",
            "VOI_SECOND": f"`{second[0]}`",
            "VOI_SECOND_BITS": f"{second[1]:.2f}",
            "VOI_REST_BITS": f"{sum(b for _, b in ev[2:]):.2f}",
        }
    )
    return v


def build_variables(r: CreationResult) -> dict[str, str]:
    t = r.report.totals
    toks = {m: u for m, u in t.tokens.items()}
    total = sum(u.total for u in toks.values())
    jb = r.report.joules_per_bit or {}
    v: dict[str, Any] = {
        "N_REQUESTS": t.requests,
        "N_STEPS": len([s for s in r.report.steps if s.requests]),
        "MODELS": ", ".join(f"`{m}`" for m in sorted(toks)),
        "TOK_INPUT": f"{sum(u.input for u in toks.values()):,}",
        "TOK_CACHE_WRITE": f"{sum(u.cache_write for u in toks.values()):,}",
        "TOK_CACHE_READ": f"{sum(u.cache_read for u in toks.values()):,}",
        "TOK_OUTPUT": f"{sum(u.output for u in toks.values()):,}",
        "TOK_THINKING": f"{sum(u.thinking for u in toks.values()):,}",
        "TOK_TOTAL": f"{total:,}",
        "J_LOW": _num(t.joules_low),
        "J_CENTRAL": _num(t.joules_central),
        "J_HIGH": _num(t.joules_high),
        "WH_CENTRAL": _num(t.joules_central / JOULES_PER_WH),
        "WH_LOW": _num(t.joules_low / JOULES_PER_WH),
        "WH_HIGH": _num(t.joules_high / JOULES_PER_WH),
        "J_LOCAL": _num(t.local_joules),
        "P_LOW": _num(r.samples_percentiles["p2.5"]),
        "P_MED": _num(r.samples_percentiles["p50"]),
        "P_HIGH": _num(r.samples_percentiles["p97.5"]),
        "PRIOR_BITS": f"{r.prior_bits:.2f}",
        "POST_BITS": f"{r.posterior_bits:.2f}",
        "BITS_GAINED": f"{r.bits_gained:.2f}",
        "J_PER_BIT": _num(jb.get("central", float("nan"))),
        "J_PER_BIT_LOW": _num(jb.get("low", float("nan"))),
        "J_PER_BIT_HIGH": _num(jb.get("high", float("nan"))),
        "LANDAUER_RATIO": f"{jb.get('x_landauer_central', float('nan')):.2e}",
        "LANDAUER_J": f"{r.report.landauer_j_per_bit:.3e}",
        "P_OUTPUT_DOMINATED": f"{r.p_output_dominated:.2f}",
        "MC_SAMPLES": f"{r.n_samples:,}",
        "ADVISORS": ", ".join(f"`{m}`" for m in r.report.advisor_models) or "none",
        "LOCAL_METHOD": next(iter({d.get("method", "n/a") for d in r.local.values()} or {"n/a"})),
    }
    en = dict.fromkeys(TOKEN_CATEGORIES, 0.0)
    tk = dict.fromkeys(TOKEN_CATEGORIES, 0)
    for u in r.usages:
        for c, j in r.model.central_by_category(u.model, u.usage).items():
            en[c] += j
        for c in TOKEN_CATEGORIES:
            tk[c] += getattr(u.usage, c)
    for c in TOKEN_CATEGORIES:
        v[f"SHARE_TOK_{c.upper()}"] = f"{tk[c] / max(1, sum(tk.values())):.1%}"
        v[f"SHARE_J_{c.upper()}"] = f"{en[c] / max(1e-9, sum(en.values())):.1%}"
    v["DURATION_MIN"] = f"{(r.usages[-1].timestamp - r.steps[0]['start']) / 60:.0f}"
    v["STEP_TABLE"] = _step_table(r)
    v.update(_timing_vars(r))
    v["COMPARE_TABLE"] = _compare_table(r)
    eq = equivalents(r.report.totals.joules_central)
    v.update(
        {
            "EQ_GALLON": fmt(eq["gallon"]),
            "EQ_GALLON_MILL": f"{eq['gallon'] * 1000:.1f}",
            "EQ_PHONE": fmt(eq["phone"]),
            "EQ_LAPTOP": fmt(eq["laptop"]),
            "EQ_AA": fmt(eq["aa"]),
            "EQ_KETTLE": fmt(eq["kettle"]),
            "EQ_HOME_MIN": f"{eq['home'] * 24 * 60:.0f}",
            "EQ_EV_PCT": f"{eq['ev'] * 100:.1f}",
        }
    )
    for label, key in zip(BIN_LABELS, ("B1", "B2", "B3", "B4"), strict=True):
        v[f"POST_{key}"] = f"{r.posterior[label]:.3f}"
    return {k: str(x) for k, x in v.items()}  # injection requires strings


def save_variables(v: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(v, indent=2, sort_keys=True))
    return path
