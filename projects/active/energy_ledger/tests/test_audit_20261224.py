"""Regression tests for the 2026-12-24 deep audit findings (issue #30)."""

from __future__ import annotations

import math
import random
from pathlib import Path

import pytest

from energy_ledger.accounting import build_report, validate_semantics
from energy_ledger.cli import main
from energy_ledger.energy import Band, EnergyModel
from energy_ledger.figures import cover_energy_tile
from energy_ledger.models import Step, StepTotals, TokenUsage, UsageRecord
from energy_ledger.store import Ledger
from energy_ledger.uncertainty import draw_band, sample_total_joules
from energy_ledger.voi import evpi_bits

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
T0 = 1_800_000_000.0


def _usage(model: str = "claude-sonnet-5-5", output: int = 10) -> UsageRecord:
    return UsageRecord(model=model, timestamp=T0 + 1, usage=TokenUsage(output=output), message_id="m1")


def _q_ledger(path: Path) -> Ledger:
    led = Ledger(path)
    led.append("question", {"text": "q", "hypotheses": ["a", "b"], "prior": {"a": 0.5, "b": 0.5}}, ts=T0)
    led.append("step", Step("s", T0 - 1, T0 + 10).__dict__, ts=T0 + 10)
    return led


def test_latest_corrective_resolution_wins(tmp_path: Path) -> None:
    led = _q_ledger(tmp_path / "l.jsonl")
    led.append("belief", {"step": "s", "before": {"a": 0.5, "b": 0.5}, "after": {"a": 0.9, "b": 0.1}})
    led.append("resolution", {"truth": "a"})
    led.append("resolution", {"truth": "b"})
    rep = build_report(led, [], EnergyModel())
    assert rep.bits_log_score == pytest.approx(math.log2(0.1 / 0.5))


def test_latest_question_is_used(tmp_path: Path) -> None:
    led = _q_ledger(tmp_path / "l.jsonl")
    led.append("belief", {"step": "s", "before": {"a": 0.5, "b": 0.5}, "after": {"a": 0.9, "b": 0.1}})
    led.append("question", {"text": "q2", "hypotheses": ["c", "d"], "prior": {"c": 0.5, "d": 0.5}})
    led.append("belief", {"step": "s", "before": {"c": 0.5, "d": 0.5}, "after": {"c": 0.75, "d": 0.25}})
    led.append("resolution", {"truth": "c"})
    rep = build_report(led, [], EnergyModel())
    assert rep.question is not None and rep.question["text"] == "q2"
    assert rep.bits_log_score == pytest.approx(math.log2(0.75 / 0.5))


def test_cli_rejects_mismatched_belief_and_verify_rejects_bad_semantics(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    led = str(tmp_path / "l.jsonl")
    assert main(["--ledger", led, "question", "--text", "q", "--hypotheses", "a,b"]) == 0
    assert main(["--ledger", led, "belief", "--step", "s", "--after", '{"x":0.5,"y":0.5}']) == 1
    assert "do not match" in capsys.readouterr().err
    assert main(["--ledger", led, "verify"]) == 0
    capsys.readouterr()

    # A semantically invalid ledger with a valid hash chain must fail verify.
    bad = Ledger(tmp_path / "bad.jsonl")
    bad.append("question", {"text": "q", "hypotheses": ["a", "b"], "prior": {"a": 0.5, "b": 0.5}})
    bad.append("belief", {"step": "s", "before": {"a": 0.5, "b": 0.5}, "after": {"x": 0.5, "y": 0.5}})
    with pytest.raises(ValueError, match="hypotheses"):
        validate_semantics(bad)
    assert main(["--ledger", str(bad.path), "verify"]) == 1
    assert "hypotheses" in capsys.readouterr().err

    # Invalid resolution truth is rejected at append time.
    assert main(["--ledger", led, "resolve", "--truth", "z"]) == 1
    assert "hypotheses" in capsys.readouterr().err


def test_begin_creates_nested_parent_and_end_keeps_open_step_on_append_failure(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    nested = tmp_path / "new" / "sub" / "ledger.jsonl"
    assert main(["--ledger", str(nested), "begin", "x"]) == 0
    open_file = Path(str(nested.with_suffix(".open.json")))
    assert open_file.exists()
    # Turning the ledger path into a directory forces Ledger.append to fail.
    nested.mkdir(parents=True)
    assert main(["--ledger", str(nested), "end"]) == 1
    assert open_file.exists()
    capsys.readouterr()

    # On a real append path the open marker is removed after success.
    ok = tmp_path / "ok" / "ledger.jsonl"
    assert main(["--ledger", str(ok), "begin", "x"]) == 0
    assert main(["--ledger", str(ok), "end"]) == 0
    assert not Path(str(ok.with_suffix(".open.json"))).exists()
    assert Ledger(ok).of_kind("step")[0]["data"]["name"] == "x"


def test_zero_lower_bound_band_samples_uncertainty_and_evpi() -> None:
    band = Band(0.0, 0.5, 2.0)
    rng = random.Random(3)
    draws = [draw_band(rng, band) for _ in range(500)]
    assert min(draws) >= 0.0 and max(draws) <= 2.0 and min(draws) < max(draws)
    assert Band(0.0, 0.0, 0.0) == Band(0.0, 0.0, 0.0)
    assert draw_band(random.Random(1), Band(1.0, 1.5, 2.0)) >= 1.0

    model = EnergyModel.from_dict(
        {
            "pue": [1, 1, 1],
            "models": {
                "m": {
                    "input": [0, 0, 0],
                    "cache_write": [0, 0, 0],
                    "cache_read": [0, 0, 0],
                    "output": [0.0, 1.0, 2.0],
                }
            },
        }
    )
    rec = UsageRecord(model="claude-m", timestamp=T0, usage=TokenUsage(output=1), message_id="m")
    samples = sample_total_joules([rec], model, n=500, seed=1)
    assert min(samples) < max(samples)
    evpi = evpi_bits([rec], model, [0.5, 1.0, 1.5], outer=10, inner=100, seed=1)
    assert evpi["m/output"] > 0.0


def test_creation_preserves_existing_ledger_and_corrective_events(tmp_path: Path) -> None:
    from energy_ledger.creation import BIN_LABELS, analyse

    ledger_path = tmp_path / "creation_ledger.jsonl"
    first = analyse(ROOT / "data", ledger_path, n=500, seed=7)
    before = list(ledger_path.read_text().splitlines())
    led = Ledger(ledger_path)
    led.append("resolution", {"truth": BIN_LABELS[0], "note": "corrective answer"})
    corrected = list(ledger_path.read_text().splitlines())
    second = analyse(ROOT / "data", ledger_path, n=500, seed=7)
    after = list(ledger_path.read_text().splitlines())
    assert after == corrected  # existing chain and corrective event untouched, nothing duplicated
    assert len(after) == len(before) + 1
    assert second.report.bits_log_score is not None
    assert first.report.bits_log_score is None


def test_unknown_model_uses_widest_band_not_first_or_opus_entry() -> None:
    model = EnergyModel.from_dict(
        {
            "pue": [1, 1, 1],
            "models": {
                "narrow": {k: [1, 1, 1] for k in ("input", "cache_write", "cache_read", "output")},
                "wide": {k: [0, 5, 10] for k in ("input", "cache_write", "cache_read", "output")},
            },
        }
    )
    co = model.coefficients_for("mystery-unknown")
    assert co.per_token["output"] == Band(0.0, 5.0, 10.0)
    assert model.unknown_models == {"mystery-unknown"}


def test_cover_energy_tile_includes_local_joules() -> None:
    totals = StepTotals("TOTAL", joules_low=1000.0, joules_central=2000.0, joules_high=3000.0, local_joules=500.0)
    big, small = cover_energy_tile(totals)
    assert big == "2 kJ" and "2-4 kJ" in small
