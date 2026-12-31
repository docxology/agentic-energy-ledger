"""Start the local measurement server for each requesting test."""

from collections.abc import Iterator

import pytest

from .loopback import FakeOllama


@pytest.fixture
def ollama() -> Iterator[FakeOllama]:
    srv = FakeOllama()
    yield srv
    srv.server.shutdown()
    srv.server.server_close()
