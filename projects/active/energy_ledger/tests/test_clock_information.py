"""Clock-time accounting, question portfolio, value of information, and the figures/variables built on them."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from energy_ledger.creation import analyse, prose_words
from energy_ledger.energy import EnergyModel
from energy_ledger.figures import cover_figure, portfolio_figure, resources_figure, timeline_figure, voi_figure
from energy_ledger.manuscript_variables import build_variables
from energy_ledger.models import TokenUsage, UsageRecord
from energy_ledger.questions import bin_index, conditional_question, labels_for, measured_question, nominal_total
from energy_ledger.timing import by_kind, step_timings, totals_by_threshold
from energy_ledger.voi import aggregate, evpi_bits

ROOT = Path(__file__).resolve().parents[1]


def _u(t: float, out: int = 10) -> UsageRecord:
    return UsageRecord(model="claude-sonnet-5", timestamp=t, usage=TokenUsage(input=1, output=out), message_id=f"m{t}")


STEPS = [{"name": "a", "kind": "planning", "start": 0.0, "end": 400.0}, {"name": "b", "start": 400.0, "end": 500.0}]


def test_gaps_split_into_active_and_waiting() -> None:
    us = [_u(10), _u(40), _u(300), _u(310), _u(420)]
    a, b = step_timings(STEPS, us, idle_threshold=120)
    assert (a.active_s, a.waiting_s, a.requests) == (40.0, 260.0, 4)
    assert a.unobserved_s == pytest.approx(400 - 300)
    assert b.kind == "software" and b.requests == 1 and b.active_s == 0 and b.utilisation == 0.0
    wide = totals_by_threshold(STEPS, us)
    assert wide[60.0]["active_s"] <= wide[120.0]["active_s"] <= wide[300.0]["active_s"]
    assert by_kind([a, b])["planning"]["requests"] == 4


def test_questions_log_score_and_conditional() -> None:
    labels = labels_for([10, 20], "x")
    assert labels == ["<10x", "10-20x", ">20x"] and bin_index(15, [10, 20]) == 1
    m = measured_question("Q", "t", labels, [10, 20], 15)
    assert m.bits == pytest.approx(math.log2(3)) and m.basis == "measured" and not m.prior_before_evidence
    c = conditional_question("C", "t", labels, [0.5, 0.5, 0.0])
    assert c.bits_log_score is None and c.bits == pytest.approx(math.log2(3) - 1)
    n = nominal_total([m, c])
    assert n["nominal_total_bits"] == pytest.approx(m.bits + c.bits)


def test_evpi_ranks_dominant_coefficient_and_is_seeded() -> None:
    us = [_u(float(i), out=5000) for i in range(20)]
    agg = aggregate(us, EnergyModel())
    assert all(n >= 0 for n, _ in agg.values())
    e = evpi_bits(us, EnergyModel(), [1e1, 1e2, 1e3], outer=8, inner=60, seed=1)
    assert e == evpi_bits(us, EnergyModel(), [1e1, 1e2, 1e3], outer=8, inner=60, seed=1)
    assert list(e.values()) == sorted(e.values(), reverse=True) and all(v >= 0 for v in e.values())


def test_prose_words_ignores_tables_code_and_tokens(tmp_path: Path) -> None:
    (tmp_path / "01_a.md").write_text("# T\nOne two {{TOK}} three.\n| a | b |\n```\ncode words here\n```\nfour $x$\n")
    (tmp_path / "99_references.md").write_text("ignored words")
    assert prose_words(tmp_path) == 4  # One, two, three, four (single letters skipped)


@pytest.fixture(scope="module")
def result(tmp_path_factory: pytest.TempPathFactory):
    return analyse(ROOT / "data", tmp_path_factory.mktemp("l") / "ledger.jsonl", n=1500, seed=5)


def test_result_carries_clock_and_information(result) -> None:
    assert result.default_timing["wall_s"] > 0 and result.words > 500
    assert {q.qid for q in result.questions} == {"Q1", "Q2", "Q3", "Q4"}
    assert set(result.kind_joules) == {"planning", "software", "ops", "manuscript"}
    assert sum(result.kind_joules.values()) == pytest.approx(result.report.totals.joules_central, rel=1e-6)
    assert {k.split("/")[1] for k in list(result.evpi)[:2]} == {"cache_read", "output"}


def test_new_figures_and_variables(result, tmp_path: Path) -> None:
    for fn in (timeline_figure, resources_figure, voi_figure, portfolio_figure):
        out = fn(result, tmp_path / f"{fn.__name__}.png")
        assert out.exists() and out.stat().st_size > 5000
    v = build_variables(result)
    for k in ("WALL_MIN", "ACTIVE_PCT", "BITS_NOMINAL", "CLOCK_TABLE", "KIND_TABLE", "QUESTION_TABLE", "VOI_TOP"):
        assert v[k]
    assert all(isinstance(x, str) for x in v.values())


def test_cover_figure_and_zenodo_metadata(result, tmp_path: Path) -> None:
    import json

    meta = {
        "title": "T",
        "subtitle": "S",
        "author": "Daniel Friedman",
        "affiliation": "Active Inference Institute",
        "version": "0.1.0",
        "date": "2026-12-09",
        "license": "Apache-2.0",
        "repo": "o/r",
    }

    assert cover_figure(result, tmp_path / "c.png", meta).stat().st_size > 10000
    z = json.loads((ROOT / ".zenodo.json").read_text())
    assert z["creators"][0]["name"] == "Friedman, Daniel" and z["license"] == "apache-2.0"
    assert json.loads((ROOT / "codemeta.json").read_text())["author"][0]["familyName"] == "Friedman"


def test_comparisons_and_figure(result, tmp_path: Path) -> None:
    from energy_ledger.comparisons import UNITS, equivalents, fmt
    from energy_ledger.figures import comparison_figure

    eq = equivalents(1.213e8)
    assert eq["gallon"] == pytest.approx(1.0) and eq["home"] > 1  # a gasoline gallon exceeds a household-day
    assert len({u.key for u in UNITS}) == len(UNITS)
    assert fmt(1234.5) == "1,234" or fmt(1234.5) == "1,235"
    assert fmt(2.34) == "2.3" and fmt(0.0123) == "0.012" and "e" in fmt(1e-6)
    assert comparison_figure(result, tmp_path / "c.png").stat().st_size > 5000
    v = build_variables(result)
    assert "gasoline" in v["COMPARE_TABLE"] and v["EQ_GALLON"]
