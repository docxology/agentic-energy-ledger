"""Manuscript ``{{TOKEN}}`` values derived only from generated analysis outputs (no hand-typed results)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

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
    for label, key in zip(BIN_LABELS, ("B1", "B2", "B3", "B4"), strict=True):
        v[f"POST_{key}"] = f"{r.posterior[label]:.3f}"
    return {k: str(x) for k, x in v.items()}  # injection requires strings


def save_variables(v: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(v, indent=2, sort_keys=True))
    return path
