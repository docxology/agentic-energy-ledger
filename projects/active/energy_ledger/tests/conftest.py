"""Shared fixtures: a real local HTTP server speaking the Ollama /api/generate protocol.

Not a mock: it is a genuine server on a loopback socket. Its work takes real wall time proportional to
token counts, and a real PowerSource reports a load wattage while it is busy, so calibration recovers the
(known) per-token energies end to end.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

IDLE_W, LOAD_W = 10.0, 100.0
T_PROMPT, T_OUT, T_FIXED = 1e-4, 1e-3, 0.01  # seconds per prompt token / output token / request
J_PROMPT, J_OUT = (LOAD_W - IDLE_W) * T_PROMPT, (LOAD_W - IDLE_W) * T_OUT  # known marginal J/token


class FakeOllama:
    def __init__(self) -> None:
        self.busy = threading.Event()
        self.requests = 0
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a: object) -> None:
                pass

            def do_GET(self) -> None:  # noqa: N802
                self._send({"models": [{"name": "toy:1b"}]})

            def do_POST(self) -> None:  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.requests += 1
                p_tok = len(body["prompt"].split()) + 3
                o_tok = int(body["options"]["num_predict"])
                outer.busy.set()
                t0 = time.perf_counter()
                time.sleep(T_FIXED + T_PROMPT * p_tok + T_OUT * o_tok)
                outer.busy.clear()
                ns = int((time.perf_counter() - t0) * 1e9)
                self._send(
                    {
                        "prompt_eval_count": p_tok,
                        "eval_count": o_tok,
                        "load_duration": 0,
                        "prompt_eval_duration": int(T_PROMPT * p_tok * 1e9),
                        "eval_duration": int(T_OUT * o_tok * 1e9),
                        "total_duration": ns,
                    }
                )

            def _send(self, obj: dict) -> None:
                b = json.dumps(obj).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def power(self) -> "BusyPower":
        return BusyPower(self)


class BusyPower:
    """A real PowerSource: idle watts normally, load watts while the server is working."""

    name = "test-wall-meter"

    def __init__(self, srv: FakeOllama) -> None:
        self._srv = srv

    def watts(self) -> float:
        return LOAD_W if self._srv.busy.is_set() else IDLE_W


@pytest.fixture
def ollama() -> Iterator[FakeOllama]:
    srv = FakeOllama()
    yield srv
    srv.server.shutdown()
    srv.server.server_close()
