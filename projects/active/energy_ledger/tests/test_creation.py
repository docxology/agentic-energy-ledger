"""Self-accounting analysis, figures, manuscript variables and thin scripts (real data, real files)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from energy_ledger.creation import BIN_LABELS, analyse
from energy_ledger.figures import posterior_figure, step_energy_figure
from energy_ledger.manuscript_variables import build_variables, save_variables
from energy_ledger.uncertainty import binned_posterior, sample_total_joules

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def result(tmp_path_factory: pytest.TempPathFactory):
    return analyse(ROOT / "data", tmp_path_factory.mktemp("l") / "ledger.jsonl", n=2000, seed=7)


def test_binned_posterior_partitions_probability() -> None:
    b = binned_posterior([1.0, 5e4, 2e5, 2e6, 3e6], [1e4, 1e5, 1e6])
    assert b == [0.2, 0.2, 0.2, 0.4] and sum(b) == pytest.approx(1.0)


def test_sampling_is_seeded_and_bounded_by_bands(result) -> None:
    from energy_ledger.transcript import usage_from_json
    from energy_ledger.energy import EnergyModel

    usages = usage_from_json((ROOT / "data" / "creation_usage.json").read_text())
    a = sample_total_joules(usages, EnergyModel(), 200, 3)
    assert a == sample_total_joules(usages, EnergyModel(), 200, 3)
    lo, hi = result.report.totals.joules_low, result.report.totals.joules_high
    assert lo * 0.99 <= min(a) and max(a) <= hi * 1.01  # draws never leave the declared band


def test_creation_result_is_consistent(result) -> None:
    assert set(result.prior) == set(BIN_LABELS) == set(result.posterior)
    assert result.prior_bits == pytest.approx(2.0)
    assert 0.0 <= result.bits_gained <= 2.0 + 1e-9
    assert result.report.totals.requests > 0
    assert sum(result.posterior.values()) == pytest.approx(1.0)
    p = result.samples_percentiles
    assert p["p2.5"] <= p["p50"] <= p["p97.5"]
    jb = result.report.joules_per_bit
    assert jb and jb["low"] < jb["central"] < jb["high"]


def test_figures_and_variables_written(result, tmp_path: Path) -> None:
    assert step_energy_figure(result, tmp_path / "a.png").stat().st_size > 1000
    assert posterior_figure(result, tmp_path / "b.png").stat().st_size > 1000
    v = build_variables(result)
    assert v["BITS_GAINED"] == f"{result.bits_gained:.2f}" and v["N_REQUESTS"] == str(result.report.totals.requests)
    assert json.loads(save_variables(v, tmp_path / "v" / "v.json").read_text())["MODELS"]
    assert all(isinstance(x, str) for x in v.values())


def test_analysis_script_end_to_end(tmp_path: Path) -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    work = tmp_path / "proj"
    (work / "scripts").mkdir(parents=True)
    (work / "scripts" / "creation_analysis.py").write_text((ROOT / "scripts" / "creation_analysis.py").read_text())
    (work / "src").mkdir()
    (work / "data").mkdir()
    for f in (ROOT / "data").glob("creation_*.json"):
        (work / "data" / f.name).write_text(f.read_text())
    r = subprocess.run(
        [sys.executable, str(work / "scripts" / "creation_analysis.py")],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        cwd=work,
    )
    assert r.returncode == 0, r.stderr
    assert "bits gained" in r.stdout
    assert (work / "output" / "figures" / "posterior.png").exists()
    assert json.loads((work / "output" / "data" / "creation_report.json").read_text())["total"]["requests"] > 0
