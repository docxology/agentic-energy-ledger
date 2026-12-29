"""Self-accounting analysis, figures, manuscript variables and thin scripts (real data, real files)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from energy_ledger.creation import BIN_LABELS, analyse
from energy_ledger.figures import posterior_figure, step_energy_figure, timeline_figure, token_energy_share_figure
from energy_ledger.manuscript_variables import build_variables, save_variables
from energy_ledger.uncertainty import binned_posterior, sample_total_joules

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def result(tmp_path_factory: pytest.TempPathFactory):
    return analyse(ROOT / "data", tmp_path_factory.mktemp("l") / "ledger.jsonl", n=2000, seed=7)


def test_binned_posterior_partitions_probability() -> None:
    b = binned_posterior([1.0, 5e4, 2e5, 2e6, 3e6], [1e4, 1e5, 1e6])
    assert b == [0.2, 0.2, 0.2, 0.4] and sum(b) == pytest.approx(1.0)


def test_refresh_creation_data_usage_matches_parser() -> None:
    script = ROOT / "scripts" / "refresh_creation_data.py"
    out = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, check=True).stdout
    assert "--end-now" not in out
    assert "--transcripts" in out and "--new-step" in out and "--kind" in out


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
    assert token_energy_share_figure(result, tmp_path / "c.png").stat().st_size > 1000
    assert timeline_figure(result, tmp_path / "d.png").stat().st_size > 1000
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
    (work / "manuscript").mkdir()
    (work / "manuscript" / "config.yaml").write_text((ROOT / "manuscript" / "config.yaml").read_text())
    (work / "manuscript" / "02_x.md").write_text("Some words here.\n")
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
    figures = {p.name for p in (work / "output" / "figures").glob("*.png")}
    registry = json.loads((ROOT / "output" / "figures" / "figure_registry.json").read_text())
    assert len(figures) == 9
    assert "nine figures" in (work / "scripts" / "creation_analysis.py").read_text()
    assert figures == {entry["filename"] for entry in registry.values()}
    assert json.loads((work / "output" / "data" / "creation_report.json").read_text())["total"]["requests"] > 0


def test_category_energy_sums_to_total_central(result) -> None:
    for u in result.usages[:5]:
        parts = result.model.central_by_category(u.model, u.usage)
        assert sum(parts.values()) == pytest.approx(result.model.joules(u.model, u.usage).central)
        assert set(parts) == {"input", "cache_write", "cache_read", "output"}


def test_variables_include_shares_and_step_table(result) -> None:
    v = build_variables(result)
    assert v["STEP_TABLE"].startswith("| step |") and v["STEP_TABLE"].count("\n") >= 3
    toks = sum(int(v[k].replace(",", "")) for k in ("TOK_INPUT", "TOK_CACHE_WRITE", "TOK_CACHE_READ", "TOK_OUTPUT"))
    assert f"{toks:,}" == v["TOK_TOTAL"]
    assert float(v["SHARE_J_OUTPUT"].rstrip("%")) + float(v["SHARE_J_CACHE_READ"].rstrip("%")) <= 100.1
    assert int(v["DURATION_MIN"]) > 0


def test_refresh_script_updates_usage_and_extends_steps(tmp_path: Path) -> None:
    import shutil

    work = tmp_path / "proj"
    shutil.copytree(ROOT / "scripts", work / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (work / "src").mkdir()
    (work / "data").mkdir()
    (work / "data" / "creation_steps.json").write_text(
        json.dumps({"t0": 1.0, "steps": [{"name": "a", "start": 1.0, "end": 2.0}]})
    )
    tr = tmp_path / "t.jsonl"
    ts = "2026-12-09T18:44:15.000Z"
    msg = {
        "id": "m1",
        "model": "claude-sonnet-5-5",
        "usage": {
            "input_tokens": 3,
            "output_tokens": 5,
            "cache_creation_input_tokens": 7,
            "cache_read_input_tokens": 11,
        },
    }
    tr.write_text(json.dumps({"type": "assistant", "timestamp": ts, "sessionId": "s", "message": msg}) + "\n")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    cmd = [sys.executable, str(work / "scripts" / "refresh_creation_data.py"), "--transcripts", str(tr)]
    r = subprocess.run([*cmd, "--new-step", "b"], capture_output=True, text=True, check=False, env=env, cwd=work)
    assert r.returncode == 0, r.stderr
    spec = json.loads((work / "data" / "creation_steps.json").read_text())
    assert [s["name"] for s in spec["steps"]] == ["a", "b"] and spec["steps"][1]["start"] == 2.0
    assert json.loads((work / "data" / "creation_usage.json").read_text())[0]["usage"]["cache_read"] == 11
    empty = tmp_path / "e.jsonl"
    empty.write_text("")
    bad = subprocess.run(
        [sys.executable, str(work / "scripts" / "refresh_creation_data.py"), "--transcripts", str(empty)],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        cwd=work,
    )
    assert bad.returncode == 1
