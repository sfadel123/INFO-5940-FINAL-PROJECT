import json
from unittest.mock import MagicMock
from urllib.error import HTTPError

import pytest
from fastapi.testclient import TestClient
from hypothesis import given, strategies as st

from travel_planner import tavily_config as config
from travel_planner.adapters.search import AccessDenied, ProviderUnavailable, TavilySearch
from travel_planner.coordinator import SampleTrips
from travel_planner.main import create_demo


def status(database, **options):
    with TestClient(create_demo(database, **options)) as client:
        response = client.get("/sample/search-status")
        assert response.headers["cache-control"] == "no-store"
        return response.json()


def test_isolated_restart_and_priority(tmp_path, monkeypatch, caplog):
    config.save_key("synthetic-private")
    assert config.key_path().stat().st_mode & 0o777 == 0o600
    assert config.key_path().parent.stat().st_mode & 0o777 == 0o700
    monkeypatch.setenv("TRAVEL_TAVILY_KEYLESS", "1")
    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED", "1")
    for db in ["first", "first", "isolated"]:
        monkeypatch.chdir(tmp_path)
        assert status(tmp_path / db) == dict(mode="authenticated", last_result="untested", strict=True)
    class TraceSearch(TavilySearch):
        pass
    provider = TraceSearch()
    assert provider.mode == "authenticated"
    provider._opener.open = MagicMock()
    provider._opener.open.return_value.__enter__.return_value.read.return_value = b'{"results":[]}'
    provider.search("fixture", limit=1, timeout=5)
    request = provider._opener.open.call_args.args[0]
    assert request.get_header("Authorization") == "Bearer synthetic-private"
    assert not request.has_header("X-tavily-access-mode")
    assert status(tmp_path / "test", search=provider)["last_result"] == "success"
    monkeypatch.setenv("TAVILY_API_KEY", "override")
    assert config.load_key() == ("override", "environment")
    monkeypatch.setenv("TAVILY_API_KEY", "")
    with pytest.raises(config.ConfigurationError):
        config.resolve()
    assert "synthetic-private" not in caplog.text


def test_missing_explicit_modes_and_strict_guard(tmp_path, monkeypatch):
    db = tmp_path / "test"
    with pytest.raises(config.ConfigurationError):
        TavilySearch()
    assert status(db)["mode"] == "missing"
    monkeypatch.setenv("TRAVEL_TAVILY_KEYLESS", "1")
    assert status(db)["mode"] == "keyless"
    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED", "1")
    for client in (None, TavilySearch(keyless=True), object()):
        with pytest.raises(config.ConfigurationError):
            create_demo(db, search=client)
    monkeypatch.setenv("TRAVEL_CACHED_ONLY", "1")
    with pytest.raises(config.ConfigurationError):
        create_demo(db)
    monkeypatch.delenv("TRAVEL_REQUIRE_AUTHENTICATED")
    assert status(db)["mode"] == "cached-only"


@pytest.mark.parametrize("unsafe", ["file", "directory", "symlink"])
def test_unsafe_files_fail_closed(unsafe, monkeypatch):
    monkeypatch.setenv("TRAVEL_TAVILY_KEYLESS", "1")
    config.save_key("synthetic-private")
    path = config.key_path()
    if unsafe == "file":
        path.chmod(0o644)
    elif unsafe == "directory":
        path.parent.chmod(0o755)
    else:
        other = path.rename(path.with_suffix(".other"))
        path.symlink_to(other)
    with pytest.raises(config.ConfigurationError):
        config.resolve()


@pytest.mark.parametrize("code", [401, 403])
def test_denial_is_final_and_redacted(tmp_path, code):
    provider = TavilySearch("synthetic-private")
    provider._opener.open = MagicMock(side_effect=HTTPError("fixture", code, "synthetic-private", {}, None))
    with pytest.raises(AccessDenied) as exc:
        provider.search("fixture", limit=1, timeout=2)
    report = status(tmp_path / "test", search=provider)
    assert report["last_result"] == "denied"
    assert "synthetic-private" not in str(exc.value) + json.dumps(report)
    assert provider._opener.open.call_count == 1


def test_strict_discovery_never_replays(monkeypatch):
    planner = SampleTrips(None, require_live=True)
    monkeypatch.setattr(planner, "check_details", lambda details: None)
    preview = MagicMock(side_effect=ProviderUnavailable("outage"))
    monkeypatch.setattr(planner, "_live_preview", preview)
    with pytest.raises(ProviderUnavailable):
        planner.preview("owner", {"use_live_sources": True})
    assert preview.call_count == 1


@given(st.text(min_size=1, max_size=64))
def test_header_validation(value):
    if value.isascii() and value.isprintable() and " " not in value:
        assert config.validate_key(value) == value
    else:
        with pytest.raises(config.ConfigurationError):
            config.validate_key(value)


def test_setup_cli_restart_from_other_directory(tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parents[2] / "scripts" / "configure_tavily.py"
    env = dict(os.environ, HOME=str(tmp_path), TAVILY_API_KEY="synthetic-setup")

    def invoke(*options):
        result = subprocess.run([sys.executable, script, *options], cwd=tmp_path, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True)
        assert "synthetic-setup" not in result.stdout + result.stderr
        return result

    assert invoke().returncode == 0
    del env["TAVILY_API_KEY"]
    assert "private file" in invoke("--check").stdout
    assert invoke().returncode != 0
    env["TRAVEL_CACHED_ONLY"] = "1"
    assert invoke("--verify").returncode != 0


def test_auth_probe_separate_from_search(capsys):
    provider = TavilySearch("synthetic-private")
    provider._opener.open = MagicMock()
    response = provider._opener.open.return_value.__enter__.return_value
    response.status = 200
    response.read.return_value = b'{"key":{"name":"private-account"},"account":{}}'
    assert provider.verify_authentication() is None
    request = provider._opener.open.call_args.args[0]
    assert request.full_url == "https://api.tavily.com/usage"
    assert request.get_method() == "GET"
    assert request.get_header("Authorization") == "Bearer synthetic-private"
    assert provider.last_result == "untested"
    assert provider._opener.open.call_count == 1
    assert capsys.readouterr() == ("", "")


def test_auth_probe_fails_closed():
    from travel_planner.adapters.search import SearchError
    provider = TavilySearch(keyless=True)
    provider._opener.open = MagicMock()
    with pytest.raises(AccessDenied):
        provider.verify_authentication()
    provider._opener.open.assert_not_called()
    provider = TavilySearch("synthetic-private")
    provider._opener.open = MagicMock()
    response = provider._opener.open.return_value.__enter__.return_value
    response.status = 200
    response.read.return_value = b'{"error":"private-account"}'
    with pytest.raises(SearchError) as error:
        provider.verify_authentication()
    assert "private-account" not in str(error.value)
