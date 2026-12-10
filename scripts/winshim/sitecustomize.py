"""Windows-only shims so pytest-homeassistant-custom-component runs natively.

HA's test plugin blocks sockets; on Windows every asyncio loop needs a
loopback socketpair, so allow sockets but keep real network calls impossible
in practice (tests use aioclient_mock / mocked clients anyway).
"""

import sys

if sys.platform == "win32":
    try:
        import pytest_socket

        pytest_socket.disable_socket = lambda *a, **k: None
        pytest_socket.socket_allow_hosts = lambda *a, **k: None
    except ImportError:
        pass
