"""Local-LLM measurement + calibration against a real loopback Ollama-protocol server (see loopback)."""

from __future__ import annotations

import time

import pytest

from energy_ledger import (
    CommandSource,
    ConstantSource,
    EnergyModel,
    Fit,
    Measurement,
    OllamaClient,
    PowerSampler,
    TokenUsage,
    anchor_hosted,
    calibrated_model,
    fit_per_token,
    measure_generation,
    measure_idle_watts,
    run_design,
)
from energy_ledger.energy import Band
from energy_ledger.localllm import make_prompt
from energy_ledger.power import RaplSource, rapl_available

from .loopback import IDLE_W, J_OUT, J_PROMPT, LOAD_W, FakeOllama


def test_power_sampler_integrates_constant_power() -> None:
    with PowerSampler(ConstantSource(50.0), interval=0.02) as s:
        time.sleep(0.3)
    assert s.joules == pytest.approx(50.0 * s.seconds, rel=0.05)
    assert s.samples >= 5


def test_sampler_short_run_still_counts_final_interval() -> None:
    with PowerSampler(ConstantSource(100.0), interval=5.0) as s:  # interval >> run: only the closing tick fires
        time.sleep(0.1)
    assert s.joules == pytest.approx(10.0, rel=0.3)


def test_command_source_reads_watts_from_stdout() -> None:
    assert CommandSource("echo 42.5 W").watts() == 42.5


def test_power_sampler_propagates_meter_failure() -> None:
    class Flaky:
        name = "flaky"

        def __init__(self) -> None:
            self.n = 0

        def watts(self) -> float:
            self.n += 1
            if self.n == 2:
                raise RuntimeError("meter unavailable")
            return 100.0

    with pytest.raises(RuntimeError, match="meter unavailable"):
        with PowerSampler(Flaky(), interval=0.01):
            time.sleep(0.2)


def test_rapl_source_when_present_or_absent() -> None:
    if rapl_available():
        RaplSource()
    else:
        with pytest.raises(OSError):
            RaplSource().watts()


def test_client_lists_models_and_reads_exact_token_counts(ollama: FakeOllama) -> None:
    c = OllamaClient(ollama.url)
    assert c.models() == ["toy:1b"]
    g = c.generate("toy:1b", make_prompt(10), num_predict=7)
    assert g.output_tokens == 7 and g.prompt_tokens == len(make_prompt(10).split()) + 3


def test_idle_baseline_and_marginal_energy(ollama: FakeOllama) -> None:
    src = ollama.power()
    idle = measure_idle_watts(src, seconds=0.3, interval=0.05)
    assert idle == pytest.approx(IDLE_W, rel=0.05)
    m = measure_generation(
        OllamaClient(ollama.url), "toy:1b", src, idle, prompt_words=100, num_predict=100, interval=0.01
    )
    assert isinstance(m, Measurement) and m.gross_joules > m.net_joules > 0
    expected = (LOAD_W - IDLE_W) * (0.01 + 1e-4 * m.prompt_tokens + 1e-3 * m.output_tokens)
    assert m.net_joules == pytest.approx(expected, rel=0.35)


def test_calibration_recovers_known_per_token_energy(ollama: FakeOllama) -> None:
    src = ollama.power()
    ms = run_design(
        OllamaClient(ollama.url),
        "toy:1b",
        src,
        IDLE_W,
        prompt_words=(8, 200, 800),
        num_predict=(1, 40, 160),
        repeats=3,
        interval=0.005,
    )
    assert len(ms) == 27
    fit = fit_per_token(ms, bootstrap=300, seed=1)
    assert fit.decode.central == pytest.approx(J_OUT, rel=0.3)
    assert fit.prefill.central == pytest.approx(J_PROMPT, rel=0.6)  # tiny prefill signal; looser by design
    assert fit.decode.low <= fit.decode.central <= fit.decode.high
    assert fit.r2 > 0.9 and fit.source == "test-wall-meter"
    assert fit.decode.central > fit.prefill.central  # decode costs more per token than prefill


def test_fit_rejects_bad_designs() -> None:
    mk = lambda p, o, j: Measurement("m", p, o, j, 0.0, 1.0, "s", 3)  # noqa: E731
    with pytest.raises(ValueError, match="at least 6"):
        fit_per_token([mk(1, 1, 1.0)] * 3)
    with pytest.raises(ValueError, match="rank-deficient"):
        fit_per_token([mk(10, 10, float(i)) for i in range(8)])
    with pytest.raises(ValueError, match="one model"):
        fit_per_token([mk(i, 2 * i + 1, i) for i in range(5)] + [Measurement("other", 3, 9, 1.0, 0, 1, "s", 1)] * 2)


def test_calibrated_model_prefers_measured_and_anchor_is_explicit() -> None:
    fit = Fit("toy:1b", Band(0.01, 0.02, 0.03), Band(0.1, 0.2, 0.4), 0.0, 20, 0.99, "test")
    m = calibrated_model([fit])
    u = TokenUsage(output=1000)
    local = m.joules("toy:1b", u)
    assert local.central == pytest.approx(1000 * 0.2 * 1.2)  # measured decode band x PUE central
    assert m.joules("claude-sonnet-5-5", u).central == pytest.approx(
        EnergyModel().joules("claude-sonnet-5-5", u).central
    )
    a = anchor_hosted(EnergyModel(), fit, "sonnet", Band(1, 10, 100))
    assert a.joules("claude-sonnet-5-5", u).central == pytest.approx(1000 * 0.2 * 10 * 1.2)
    assert "anchored" in a.coefficients_for("claude-sonnet-5-5").source
