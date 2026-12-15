"""Shared fixtures are local and synthetic."""

import pytest


@pytest.fixture(autouse=True)
def isolate_search_credentials(monkeypatch, tmp_path):
    from travel_planner import tavily_config
    for name in ("TAVILY_API_KEY", "TRAVEL_TAVILY_KEYLESS", "TRAVEL_CACHED_ONLY",
                 "TRAVEL_REQUIRE_AUTHENTICATED"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tavily_config, "key_path", lambda: tmp_path / "private" / "tavily.key")

# Install before collection, including imports that predate fixture setup.
import os
import socket
import ipaddress

for name in list(os.environ):
    if name.startswith(("OPENAI_", "TRAVEL_INFERENCE_", "TRAVEL_HOSTED_")):
        os.environ.pop(name)


def deny_external(event, args):
    if event not in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        return
    if event == "socket.getaddrinfo":
        host = args[0]
    else:
        if args[0].family == socket.AF_UNIX:
            return
        host = args[1][0]
    if host in (None, "localhost", b"localhost"):
        return
    try:
        if ipaddress.ip_address(host).is_loopback:
            return
    except ValueError:
        pass
    raise PermissionError("Offline suite blocks external traffic")


import sys
sys.addaudithook(deny_external)
