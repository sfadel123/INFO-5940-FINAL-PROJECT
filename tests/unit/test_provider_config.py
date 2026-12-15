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


def test_private_project_key(tmp_path,monkeypatch):
    import travel_planner.config as config
    file = tmp_path/"private"/"openai.key"
    monkeypatch.setattr(config,"pilot_key_path",lambda:file)
    with pytest.raises(FileNotFoundError):
        config.load_pilot_key()
    with pytest.raises(ValueError):
        config.save_pilot_key("not a key")
    value = "sk-proj-"+"x"*30
    config.save_pilot_key(value)
    assert config.load_pilot_key()==value
    assert file.stat().st_mode & 0o077 == 0
    file.chmod(0o644)
    with pytest.raises(RuntimeError):
        config.load_pilot_key()
