import socket
import pytest
from travel_planner.config import ProviderSettings


def test_offline(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic")
    assert ProviderSettings.load().provider == "local"
    with pytest.raises(PermissionError):
        socket.getaddrinfo("api.openai.com", 443)
    with pytest.raises(PermissionError):
        socket.create_connection(("192.0.2.1", 443))


@pytest.mark.parametrize("provider,enabled,live", [
    ("unknown","0","0"), ("local","1","0"), ("openai","0","1"),
    ("openai","1","1"), ("local","yes","0")])
def test_fail_closed(monkeypatch, provider, enabled, live):
    monkeypatch.setenv("TRAVEL_INFERENCE_PROVIDER", provider)
    monkeypatch.setenv("TRAVEL_HOSTED_ENABLED", enabled)
    monkeypatch.setenv("TRAVEL_HOSTED_LIVE_TEST", live)
    with pytest.raises(ValueError):
        ProviderSettings.load()
