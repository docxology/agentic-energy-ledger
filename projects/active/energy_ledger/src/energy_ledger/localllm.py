"""Measure the energy of local LLM inference (Ollama) to anchor joules-per-token with real data.

Why: hosted-model joules/token are unpublished assumptions. A local open-weights model can be measured
at the wall (or GPU/CPU rail) with exact token counts, giving *measured* prefill and decode J/token for that
model on that machine. This is the only place in the ledger where the energy side is a measurement.

Ollama's ``/api/generate`` (``stream: false``) returns exact ``prompt_eval_count``, ``eval_count`` and
nanosecond durations, so tokens are never estimated. Marginal energy = gross − idle_power × wall time.
"""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from typing import Any

from energy_ledger.power import PowerSampler, PowerSource


@dataclass(frozen=True)
class Generation:
    model: str
    prompt_tokens: int
    output_tokens: int
    load_ns: int
    prompt_eval_ns: int
    eval_ns: int
    total_ns: int


@dataclass(frozen=True)
class Measurement:
    """One metered generation. ``net_joules`` removes idle baseline over the same wall interval."""

    model: str
    prompt_tokens: int
    output_tokens: int
    gross_joules: float
    idle_watts: float
    wall_seconds: float
    source: str
    samples: int

    @property
    def net_joules(self) -> float:
        return max(0.0, self.gross_joules - self.idle_watts * self.wall_seconds)


class OllamaClient:
    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: float = 600.0) -> None:
        self.base_url, self.timeout = base_url.rstrip("/"), timeout

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(  # noqa: S310 - base_url is user-configured (local by default)
            self.base_url + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as r:  # noqa: S310
            result: dict[str, Any] = json.loads(r.read())
        return result

    def models(self) -> list[str]:
        with urllib.request.urlopen(self.base_url + "/api/tags", timeout=10) as r:  # noqa: S310
            return [m["name"] for m in json.loads(r.read()).get("models", [])]

    def generate(
        self, model: str, prompt: str, num_predict: int, seed: int = 0, num_ctx: int | None = None
    ) -> Generation:
        opts: dict[str, Any] = {"num_predict": num_predict, "seed": seed, "temperature": 0}
        if num_ctx:
            opts["num_ctx"] = num_ctx
        d = self._post("/api/generate", {"model": model, "prompt": prompt, "stream": False, "options": opts})
        return Generation(
            model=model,
            prompt_tokens=int(d.get("prompt_eval_count", 0)),
            output_tokens=int(d.get("eval_count", 0)),
            load_ns=int(d.get("load_duration", 0)),
            prompt_eval_ns=int(d.get("prompt_eval_duration", 0)),
            eval_ns=int(d.get("eval_duration", 0)),
            total_ns=int(d.get("total_duration", 0)),
        )


def make_prompt(approx_words: int) -> str:
    """Deterministic filler prompt; actual token count is read back from the server, never assumed."""
    return " ".join(f"word{i % 97}" for i in range(approx_words)) + "\nContinue the sequence of words."


def measure_generation(
    client: OllamaClient,
    model: str,
    source: PowerSource,
    idle_watts: float,
    prompt_words: int,
    num_predict: int,
    interval: float = 0.25,
) -> Measurement:
    """Meter one generation. Call once unmetered first so model load is excluded from the measured runs."""
    t0 = time.time()
    with PowerSampler(source, interval) as sampler:
        g = client.generate(model, make_prompt(prompt_words), num_predict)
    return Measurement(
        model,
        g.prompt_tokens,
        g.output_tokens,
        sampler.joules,
        idle_watts,
        time.time() - t0,
        source.name,
        sampler.samples,
    )


def run_design(
    client: OllamaClient,
    model: str,
    source: PowerSource,
    idle_watts: float,
    prompt_words: tuple[int, ...] = (16, 128, 512, 1024),
    num_predict: tuple[int, ...] = (1, 32, 128, 256),
    repeats: int = 3,
    interval: float = 0.25,
) -> list[Measurement]:
    """Full factorial design over prompt length × output length (decorrelates prefill from decode)."""
    client.generate(model, make_prompt(4), 1)  # warm: load weights outside the metered region
    return [
        measure_generation(client, model, source, idle_watts, w, n, interval)
        for _ in range(repeats)
        for w in prompt_words
        for n in num_predict
    ]
