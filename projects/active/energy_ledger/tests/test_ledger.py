"""Real-behaviour tests for energy_ledger (no mocks, no monkeypatching)."""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from energy_ledger import (
    Band,
    Belief,
    EnergyModel,
    Ledger,
    LedgerError,
    LocalMeter,
    TokenUsage,
    build_report,
    entropy_reduction,
    landauer_joules_per_bit,
    log_score_gain,
    parse_transcript,
    probability,
    render_markdown,
    report_json,
)
from energy_ledger.models import Step

T0 = 1_800_000_000.0
SRC = Path(__file__).resolve().parents[1] / "src"


def _line(mid: str, model: str, t: float, inp: int, out: int, cw: int = 0, cr: int = 0, **extra) -> str:
    ts = datetime.fromtimestamp(t, UTC).isoformat().replace("+00:00", "Z")
    msg = {
        "id": mid,
        "model": model,
        "usage": {
            "input_tokens": inp,
            "output_tokens": out,
            "cache_creation_input_tokens": cw,
            "cache_read_input_tokens": cr,
        },
    }
    return json.dumps({"type": "assistant", "timestamp": ts, "sessionId": "s", "message": msg, **extra})


def test_landauer_300k() -> None:
    assert landauer_joules_per_bit(300) == pytest.approx(2.8700e-21, rel=1e-3)
    with pytest.raises(ValueError):
        landauer_joules_per_bit(0)


def test_entropy_and_bayes() -> None:
    p = Belief.uniform(["a", "b", "c", "d"])
    assert p.entropy_bits == pytest.approx(2.0)
    post = p.update({"a": 1.0})
    assert post.entropy_bits == pytest.approx(0.0)
    assert entropy_reduction(p, post) == pytest.approx(2.0)
    assert p.kl_bits_to(post) == pytest.approx(2.0)


def test_log_score_is_proper_overconfident_wrong_loses_bits() -> None:
    prior = Belief.uniform(["a", "b"])
    confident_wrong = Belief.of({"a": 0.99, "b": 0.01})
    assert entropy_reduction(prior, confident_wrong) > 0.9  # looks like a big gain...
    assert log_score_gain(prior, confident_wrong, "b") < -5  # ...but the proper score punishes it
    assert log_score_gain(prior, confident_wrong, "a") == pytest.approx(math.log2(0.99 / 0.5))


def test_belief_validation() -> None:
    with pytest.raises(ValueError):
        Belief.of({})
    with pytest.raises(ValueError):
        Belief.of({"a": -1})
    with pytest.raises(ValueError):
        entropy_reduction(Belief.uniform(["a"]), Belief.uniform(["b"]))


def test_band_validation_and_scaling() -> None:
    with pytest.raises(ValueError):
        Band(2, 1, 3)
    assert Band(1, 2, 3).scaled(2) == Band(2, 4, 6)


def test_chain_detects_edit_and_reorder(tmp_path: Path) -> None:
    led = Ledger(tmp_path / "l.jsonl")
    led.append("question", {"text": "q", "prior": {"a": 1.0}}, ts=1.0)
    led.append("resolution", {"truth": "a"}, ts=2.0)
    led.verify()
    lines = led.path.read_text().splitlines()
    led.path.write_text(lines[0].replace('"q"', '"tampered"') + "\n" + lines[1] + "\n")
    with pytest.raises(LedgerError):
        led.verify()
    led.path.write_text(lines[1] + "\n" + lines[0] + "\n")
    with pytest.raises(LedgerError):
        led.verify()
    with pytest.raises(LedgerError):
        led.append("bogus", {})


def test_transcript_dedupes_streamed_lines_and_skips_garbage(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(
        "\n".join(
            [
                _line("m1", "claude-sonnet-5-5", T0, 2, 10, cw=100),
                _line("m1", "claude-sonnet-5-5", T0 + 1, 2, 573, cw=100),  # same request, final usage
                _line(
                    "m2", "claude-haiku-5-5", T0 + 5, 7, 20, cr=1000, isSidechain=True, advisorModel="claude-opus-5-5"
                ),
                "not json",
                json.dumps({"type": "user", "message": {"content": "hi"}}),
            ]
        )
    )
    recs = parse_transcript([f])
    assert [r.message_id for r in recs] == ["m1", "m2"]
    assert recs[0].usage.output == 573 and recs[0].usage.cache_write == 100
    assert recs[1].sidechain and recs[1].advisor_model == "claude-opus-5-5"


def _ledger_with_steps(tmp_path: Path) -> Ledger:
    led = Ledger(tmp_path / "l.jsonl")
    led.append("question", {"text": "Does X hold?", "hypotheses": ["yes", "no"], "prior": {"yes": 0.5, "no": 0.5}})
    led.append("step", Step("explore", T0, T0 + 10, local_joules=5.0, local_method="cpu-time-estimate").__dict__)
    led.append("step", Step("build", T0 + 10, T0 + 20).__dict__)
    return led


def test_cli_report_deduplicates_overlapping_inputs(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    ledger = _ledger_with_steps(tmp_path)
    model = "claude-sonnet-5-5"
    transcript = tmp_path / "session.jsonl"
    transcript.write_text(
        "\n".join(
            [
                _line("first", model, T0 + 1, 5, 50),
                _line("second", model, T0 + 11, 7, 20),
            ]
        )
    )
    export = tmp_path / "usage.json"
    args = ["--ledger", str(ledger.path)]
    assert main([*args, "export-usage", "--transcripts", str(transcript), "--out", str(export)]) == 0
    capsys.readouterr()

    command = [*args, "report", "--format", "json"]
    assert main([*command, "--usage-json", str(export)]) == 0
    expected = json.loads(capsys.readouterr().out)
    assert expected["total"]["requests"] == 2
    assert expected["total"]["tokens"][model]["output"] == 70

    assert main([*command, "--usage-json", str(export), str(export), "--transcripts", str(transcript)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == expected


def test_cli_report_keeps_distinct_records_with_empty_ids(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    ledger = _ledger_with_steps(tmp_path)
    export = tmp_path / "unidentified.json"
    rows = [
        {"message_id": "", "model": "claude-sonnet-5-5", "timestamp": T0 + i, "usage": {"output": i}}
        for i in (1, 2)
    ]
    export.write_text(json.dumps(rows))
    assert main(["--ledger", str(ledger.path), "report", "--usage-json", str(export), "--format", "json"]) == 0
    total = json.loads(capsys.readouterr().out)["total"]
    assert total["requests"] == 2
    assert total["tokens"]["claude-sonnet-5-5"]["output"] == 3


def test_report_attributes_tokens_to_step_windows(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(
        "\n".join(
            [
                _line("a", "claude-sonnet-5-5", T0 + 1, 10, 100),
                _line("b", "claude-opus-5-5", T0 + 12, 0, 50, cr=500),
                _line("c", "claude-sonnet-5-5", T0 + 99, 1, 1),  # outside every step
            ]
        )
    )
    led = _ledger_with_steps(tmp_path)
    rep = build_report(led, parse_transcript([f]), EnergyModel())
    by = {s.name: s for s in rep.steps}
    assert by["explore"].requests == 1 and by["build"].requests == 1 and by["(unattributed)"].requests == 1
    assert by["explore"].tokens["claude-sonnet-5-5"].output == 100
    assert rep.totals.requests == 3
    assert sum(t.total for t in rep.totals.tokens.values()) == 10 + 100 + 50 + 500 + 2
    s = by["explore"]
    assert s.joules_low < s.joules_central < s.joules_high
    # sonnet central: 10*0.1 + 100*2.0 = 201 J IT-side, x PUE 1.2
    assert s.joules_central == pytest.approx(201 * 1.2)
    assert rep.totals.local_joules == 5.0


def test_opus_costs_more_than_haiku_and_unknown_model_flagged() -> None:
    m, u = EnergyModel(), TokenUsage(output=1000)
    assert m.joules("claude-haiku-5-5", u).central < m.joules("claude-sonnet-5-5", u).central
    assert m.joules("claude-sonnet-5-5", u).central < m.joules("claude-opus-5-5", u).central
    m.joules("mystery-9", u)
    assert m.unknown_models == {"mystery-9"}


def test_bits_per_joule_and_markdown(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(_line("a", "claude-sonnet-5-5", T0 + 1, 10, 100, advisorModel="claude-opus-5-5"))
    led = _ledger_with_steps(tmp_path)
    led.append("belief", {"step": "explore", "before": {"yes": 0.5, "no": 0.5}, "after": {"yes": 0.9, "no": 0.1}})
    led.append("resolution", {"truth": "yes"})
    rep = build_report(led, parse_transcript([f]), EnergyModel())
    assert rep.bits_entropy == pytest.approx(1 - Belief.of({"yes": 0.9, "no": 0.1}).entropy_bits)
    assert rep.bits_log_score == pytest.approx(math.log2(0.9 / 0.5))
    jb = rep.joules_per_bit
    assert jb and jb["low"] < jb["central"] < jb["high"] and jb["x_landauer_central"] > 1e18
    md = render_markdown(rep)
    assert "Landauer" in md and "assumptions" in md and "advisor" in md
    assert json.loads(report_json(rep))["bits_log_score"] == pytest.approx(rep.bits_log_score)


def test_report_refuses_tampered_ledger(tmp_path: Path) -> None:
    led = _ledger_with_steps(tmp_path)
    led.path.write_text(led.path.read_text().replace("Does X hold?", "Edited"))
    with pytest.raises(LedgerError):
        build_report(led, [], EnergyModel())


def test_monte_carlo_is_reproducible_and_decisive(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(_line("a", "claude-sonnet-5-5", T0, 1000, 100_000, cr=100))
    recs = parse_transcript([f])
    out_dom = lambda parts: parts["output"] > 0.5 * sum(parts.values())  # noqa: E731
    p1 = probability(recs, EnergyModel(), out_dom, n=500, seed=3)
    assert p1 == probability(recs, EnergyModel(), out_dom, n=500, seed=3)
    assert p1 > 0.95
    assert probability(recs, EnergyModel(), lambda p: False, n=50) == 0.0


def test_local_meter_measures_real_work() -> None:
    with LocalMeter() as m:
        sum(i * i for i in range(2_000_000))
    r = m.result
    assert r and r.cpu_seconds > 0 and r.joules >= 0 and r.method in {"rapl", "cpu-time-estimate"}


def test_cli_end_to_end(tmp_path: Path) -> None:
    led = tmp_path / "x" / "l.jsonl"
    f = tmp_path / "s.jsonl"

    def run(*a: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "energy_ledger", "--ledger", str(led), *a],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "PYTHONPATH": str(SRC)},
        )

    assert run("question", "--text", "Is it?", "--hypotheses", "yes,no").returncode == 0
    step = run("run", "--name", "compute", "--", sys.executable, "-c", "print(sum(range(10**6)))")
    assert step.returncode == 0 and "J local" in step.stdout
    t = Ledger(led).of_kind("step")[0]["data"]["start"]
    f.write_text(_line("a", "claude-sonnet-5-5", t + 0.0001, 5, 50))
    assert run("belief", "--step", "compute", "--after", '{"yes":0.8,"no":0.2}').returncode == 0
    assert run("resolve", "--truth", "yes").returncode == 0
    assert run("verify").returncode == 0
    r = run("report", "--transcripts", str(f), "--format", "json")
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert data["bits_log_score"] == pytest.approx(math.log2(0.8 / 0.5))
    assert run("end").returncode == 2  # no open step
    assert run("belief", "--step", "s", "--after", "{}").returncode == 1  # bad belief -> error exit


def test_cli_in_process_begin_end_and_custom_energy_model(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    led, t = str(tmp_path / "l.jsonl"), tmp_path
    assert main(["--ledger", led, "question", "--text", "q", "--hypotheses", "a,b", "--prior", '{"a":3,"b":1}']) == 0
    assert main(["--ledger", led, "begin", "think"]) == 0
    assert main(["--ledger", led, "end"]) == 0
    assert main(["--ledger", led, "belief", "--step", "think", "--after", '{"a":0.99,"b":0.01}']) == 0
    (t / "em.json").write_text(
        json.dumps(
            {
                "pue": [1, 1, 1],
                "models": {
                    "sonnet": {
                        "input": [1, 1, 1],
                        "cache_write": [1, 1, 1],
                        "cache_read": [1, 1, 1],
                        "output": [2, 2, 2],
                    }
                },
            }
        )
    )
    (t / "s.jsonl").write_text(
        _line("a", "claude-sonnet-5-5", Ledger(led).of_kind("step")[0]["data"]["start"] + 1e-6, 1, 3)
    )
    out = t / "r.md"
    assert (
        main(
            [
                "--ledger",
                led,
                "report",
                "--transcripts",
                str(t),
                "--energy-model",
                str(t / "em.json"),
                "--out",
                str(out),
            ]
        )
        == 0
    )
    assert "| think | 1 |" in out.read_text() and "7 J" in out.read_text()  # 1*1 + 3*2 = 7 J exactly
    capsys.readouterr()
    assert main(["--ledger", led, "verify"]) == 0
    assert "ledger OK" in capsys.readouterr().out
    assert main(["--ledger", led, "end"]) == 2


def test_usage_json_roundtrip_has_no_prompt_content(tmp_path: Path) -> None:
    from energy_ledger import usage_from_json, usage_to_json

    f = tmp_path / "s.jsonl"
    f.write_text(_line("a", "claude-sonnet-5-5", T0, 3, 4, cw=5, cr=6, effort="high", secret="PROMPT-TEXT"))
    recs = parse_transcript([f])
    blob = usage_to_json(recs)
    assert "PROMPT-TEXT" not in blob
    assert usage_from_json(blob) == recs


def test_run_step_records_metered_command(tmp_path: Path) -> None:
    from energy_ledger import run_step

    led = Ledger(tmp_path / "l.jsonl")
    ok = run_step(led, "ok", [sys.executable, "-c", "sum(range(10**6))"])
    bad = run_step(led, "bad", [sys.executable, "-c", "raise SystemExit(4)"])
    assert ok.exit_code == 0 and ok.local_joules >= 0 and bad.exit_code == 4
    assert [e["data"]["name"] for e in led.of_kind("step")] == ["ok", "bad"]
    led.verify()


def test_parse_transcript_skips_malformed_line_shapes(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(
        "\n".join(
            [
                _line("ok", "claude-sonnet-5-5", T0, 1, 2),
                json.dumps({"type": "assistant", "message": "not-a-dict", "timestamp": "2026-01-01T00:00:00Z"}),
                json.dumps([1, 2, 3]),
                json.dumps("scalar"),
                json.dumps(
                    {
                        "type": "assistant",
                        "message": {"id": "m", "usage": "bad"},
                        "timestamp": "2026-01-01T00:00:00Z",
                    }
                ),
            ]
        )
    )
    assert [r.message_id for r in parse_transcript([f])] == ["ok"]


def test_energy_tiers_match_case_insensitively_and_reject_collisions() -> None:
    categories = ("input", "cache_write", "cache_read", "output")
    large = {key: [10, 20, 30] for key in categories}
    small = {key: [1, 2, 3] for key in categories}
    model = EnergyModel.from_dict({"models": {"Sonnet": large, "haiku": small}})
    for name in ("claude-sonnet-4", "CLAUDE-SONNET-4"):
        coeffs = model.coefficients_for(name)
        assert coeffs.source == "user"
        assert coeffs.per_token["output"] == Band(10, 20, 30)
    assert not model.unknown_models
    assert model.coefficients_for("unknown").per_token["output"] == Band(1, 20, 30)
    assert model.unknown_models == {"unknown"}
    with pytest.raises(ValueError, match="duplicate model tier"):
        EnergyModel.from_dict({"models": {"Sonnet": large, "SONNET": small}})
    for invalid in ("", "  ", 3):
        with pytest.raises(ValueError, match="non-empty strings"):
            EnergyModel.from_dict({"models": {invalid: large}})


def test_energy_model_from_dict_validates_documented_shape() -> None:
    good = {
        "pue": [1, 1, 1],
        "models": {
            "sonnet": {
                "input": [1, 1, 1],
                "cache_write": [1, 1, 1],
                "cache_read": [1, 1, 1],
                "output": [2, 2, 2],
            }
        },
    }
    assert EnergyModel.from_dict(good).joules("claude-sonnet-5-5", TokenUsage(output=1)).central == pytest.approx(2.0)
    bad_cases = [
        {"models": {"sonnet": {"output": [1, 1, 1]}}},  # missing categories
        {
            "models": {
                "sonnet": {
                    "input": [1, 1, 1],
                    "cache_write": [1, 1, 1],
                    "cache_read": [1, 1, 1],
                    "output": [1, 1, 1],
                    "extra": [1, 1, 1],
                }
            }
        },  # unknown category
        {
            "models": {
                "sonnet": {
                    "input": [1, 1],
                    "cache_write": [1, 1, 1],
                    "cache_read": [1, 1, 1],
                    "output": [1, 1, 1],
                }
            }
        },  # wrong-length band
        {
            "models": {
                "sonnet": {
                    "input": [3, 1, 1],
                    "cache_write": [1, 1, 1],
                    "cache_read": [1, 1, 1],
                    "output": [1, 1, 1],
                }
            }
        },  # non-monotonic band
        {"pue": [1, 1], "models": good["models"]},  # wrong-length pue
    ]
    for bad in bad_cases:
        with pytest.raises(ValueError):
            EnergyModel.from_dict(bad)


def test_cli_energy_model_validation_error_is_clean(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    model = tmp_path / "m.json"
    model.write_text(json.dumps({"models": {"sonnet": {"output": [1, 1, 1]}}}))
    assert main(["--ledger", str(tmp_path / "l.jsonl"), "report", "--energy-model", str(model)]) == 1
    err = capsys.readouterr().err
    assert "error:" in err and "missing categories" in err


def test_cli_run_preserves_literal_double_dash(tmp_path: Path) -> None:
    from energy_ledger.cli import main

    led = Ledger(tmp_path / "l.jsonl")
    assert (
        main(
            [
                "--ledger",
                str(led.path),
                "run",
                "--name",
                "x",
                "--",
                sys.executable,
                "-c",
                "pass",
                "--",
                "foo",
            ]
        )
        == 0
    )
    command = led.of_kind("step")[0]["data"]["command"]
    assert command.startswith(sys.executable) and command.endswith(" -c pass -- foo")


def test_concurrent_ledger_appends_keep_chain_valid(tmp_path: Path) -> None:
    led_path = tmp_path / "c.jsonl"
    code = (
        "import sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from energy_ledger import Ledger\n"
        "led = Ledger(sys.argv[2])\n"
        "for i in range(40):\n"
        "    led.append('step', {'i': i})\n"
    )
    procs = [subprocess.Popen([sys.executable, "-c", code, str(SRC), str(led_path)]) for _ in range(4)]
    for proc in procs:
        assert proc.wait(timeout=120) == 0
    led = Ledger(led_path)
    events = led.events()
    assert len(events) == 160
    assert [e["seq"] for e in events] == list(range(160))
    led.verify()


def test_cli_run_and_error_paths(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    led = str(tmp_path / "l.jsonl")
    assert main(["--ledger", led, "run", "--name", "x", "--", sys.executable, "-c", "pass"]) == 0
    assert main(["--ledger", led, "run", "--name", "y", "--", sys.executable, "-c", "raise SystemExit(5)"]) == 5
    f = tmp_path / "t.jsonl"
    f.write_text(_line("a", "claude-sonnet-5-5", T0, 1, 2))
    assert main(["--ledger", led, "export-usage", "--transcripts", str(f), "--out", str(tmp_path / "u.json")]) == 0
    assert main(["--ledger", led, "question", "--text", "q", "--hypotheses", "a,b"]) == 0
    assert main(["--ledger", led, "report", "--usage-json", str(tmp_path / "u.json"), "--format", "json"]) == 0
    assert '"requests"' in capsys.readouterr().out
    assert (
        main(["--ledger", str(tmp_path / "missing.jsonl"), "report", "--energy-model", str(tmp_path / "nope.json")])
        == 1
    )


def test_verify_reports_malformed_events_as_ledger_error(tmp_path: Path) -> None:
    led = Ledger(tmp_path / "l.jsonl")
    led.append("question", {"text": "q", "prior": {"a": 1.0}}, ts=1.0)
    ev = json.loads(led.path.read_text().strip())
    del ev["hash"]
    led.path.write_text(json.dumps(ev) + "\n")
    with pytest.raises(LedgerError, match="ledger event 0 is malformed"):
        led.verify()
    led.path.write_text("{not json}\n")
    with pytest.raises(LedgerError, match="malformed"):
        led.verify()
    led.path.write_text("[1, 2]\n")
    with pytest.raises(LedgerError, match="malformed"):
        led.verify()


def test_cli_verify_reports_malformed_ledger_cleanly(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    p = tmp_path / "bad.jsonl"
    p.write_text(json.dumps({"seq": 0}) + "\n")
    assert main(["--ledger", str(p), "verify"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error:") and "malformed" in err and "Traceback" not in err


def test_parse_transcript_skips_bad_timestamp_and_message_id(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    msg = {"id": "m1", "model": "claude-sonnet-5-5", "usage": {"input_tokens": 1, "output_tokens": 2}}
    f.write_text(
        "\n".join(
            [
                _line("ok", "claude-sonnet-5-5", T0, 1, 2),
                json.dumps({"type": "assistant", "timestamp": None, "message": msg}),
                json.dumps({"type": "assistant", "timestamp": 1700000000, "message": msg}),
                json.dumps({"type": "assistant", "timestamp": "2026-01-01T00:00:00Z", "message": {**msg, "id": ["m1"]}}),
                json.dumps({"type": "assistant", "timestamp": "2026-01-01T00:00:00Z", "message": {**msg, "id": None}}),
            ]
        )
    )
    assert [r.message_id for r in parse_transcript([f])] == ["ok"]


def test_report_keeps_duplicate_step_names(tmp_path: Path) -> None:
    f = tmp_path / "s.jsonl"
    f.write_text(
        "\n".join(
            [
                _line("a", "claude-sonnet-5-5", T0 + 1, 10, 100),
                _line("b", "claude-sonnet-5-5", T0 + 12, 5, 50),
            ]
        )
    )
    led = Ledger(tmp_path / "l.jsonl")
    led.append("step", Step("build", T0, T0 + 10, local_joules=50.0).__dict__)
    led.append("step", Step("build", T0 + 10, T0 + 20, local_joules=80.0).__dict__)
    rep = build_report(led, parse_transcript([f]), EnergyModel())
    assert [(s.name, s.seconds, s.local_joules, s.requests) for s in rep.steps] == [
        ("build", 10.0, 50.0, 1),
        ("build", 10.0, 80.0, 1),
    ]
    assert rep.totals.seconds == 20.0 and rep.totals.local_joules == 130.0 and rep.totals.requests == 2


def test_belief_bits_follow_duplicate_step_windows_and_completed_runs(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "events.jsonl")
    prior = {"a": 0.5, "b": 0.5}
    first = {"a": 0.75, "b": 0.25}
    final = {"a": 0.9, "b": 0.1}
    ledger.append("question", {"text": "q", "prior": prior}, ts=0)
    ledger.append("step", Step("build", 10, 20, local_joules=50).__dict__, ts=20)
    ledger.append("belief", {"step": "build", "after": first}, ts=15)
    # At the next start, the second step is still open and will be recorded later.
    ledger.append("belief", {"step": "build", "after": final}, ts=20)
    ledger.append("step", Step("build", 20, 40, local_joules=80).__dict__, ts=40)
    report = build_report(ledger, [], EnergyModel())
    steps = json.loads(report_json(report))["steps"]
    assert [s["local_joules"] for s in steps] == [50, 80]
    gain1 = entropy_reduction(Belief.of(prior), Belief.of(first))
    gain2 = entropy_reduction(Belief.of(first), Belief.of(final))
    assert [s["bits_gained"] for s in steps] == pytest.approx([gain1, gain2])
    assert report.bits_entropy == pytest.approx(gain1 + gain2)

    # A delayed correction belongs to the last completed occurrence, even if it loses bits.
    ledger.append("belief", {"step": "build", "before": final, "after": prior}, ts=45)
    corrected = build_report(ledger, [], EnergyModel())
    assert [s.bits_gained for s in corrected.steps] == pytest.approx([gain1, -gain1])
    assert corrected.bits_entropy == pytest.approx(0)


def test_duplicate_steps_use_event_order_for_equal_end_times(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "events.jsonl")
    ledger.append("question", {"text": "q", "prior": {"a": 0.5, "b": 0.5}}, ts=0)
    ledger.append("step", Step("build", 20, 40).__dict__, ts=40)
    ledger.append("step", Step("build", 10, 40).__dict__, ts=40)
    ledger.append("belief", {"step": "build", "after": {"a": 1, "b": 0}}, ts=41)
    # This backfilled row was not on the ledger at the time of the belief.
    ledger.append("step", Step("build", 30, 41).__dict__, ts=45)
    report = build_report(ledger, [], EnergyModel())
    assert [(s.seconds, s.bits_gained) for s in report.steps] == [(30, 1.0), (20, None), (11, None)]


def test_cli_malformed_inputs_are_clean_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from energy_ledger.cli import main

    led = str(tmp_path / "l.jsonl")
    bad_usage = tmp_path / "u.json"
    bad_usage.write_text(json.dumps({"a": 1}))
    assert main(["--ledger", led, "report", "--usage-json", str(bad_usage)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error:") and "list" in err and "Traceback" not in err
    assert main(["--ledger", led, "question", "--text", "q", "--hypotheses", "a,b", "--prior", '{"a":"x","b":1}']) == 1
    err = capsys.readouterr().err
    assert err.startswith("error:") and "Traceback" not in err
    assert main(["--ledger", led, "run", "--name", "x", "--"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error:") and "command" in err and "Traceback" not in err


def test_usage_from_json_validates_shape() -> None:
    from energy_ledger import usage_from_json

    good = {
        "message_id": "a",
        "model": "m",
        "timestamp": 1.0,
        "usage": {"input": 1, "cache_write": 0, "cache_read": 0, "output": 2, "thinking": 0},
    }
    assert usage_from_json(json.dumps([good]))[0].usage.total == 3
    bad = [
        "{",
        json.dumps({"a": 1}),
        json.dumps([1]),
        json.dumps([{**good, "extra": 1}]),
        json.dumps([{k: v for k, v in good.items() if k != "model"}]),
        json.dumps([{**good, "usage": "bad"}]),
        json.dumps([{**good, "usage": {**good["usage"], "bogus": 1}}]),
        json.dumps([{**good, "usage": {**good["usage"], "input": "1"}}]),
        json.dumps([{**good, "message_id": 5}]),
    ]
    for blob in bad:
        with pytest.raises(ValueError):
            usage_from_json(blob)


def test_belief_rejects_non_numeric_and_non_finite_probabilities() -> None:
    with pytest.raises(ValueError):
        Belief.of({"a": "x", "b": 1})
    with pytest.raises(ValueError):
        Belief.of({"a": math.nan})
    with pytest.raises(ValueError):
        Belief.of([1, 2])  # type: ignore[arg-type]
