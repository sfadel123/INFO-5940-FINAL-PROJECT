"""Shared fixtures are local and synthetic."""

import pytest


@pytest.fixture(autouse=True)
def isolate_search_credentials(monkeypatch, tmp_path):
    from travel_planner import tavily_config
    for name in ("TAVILY_API_KEY", "TRAVEL_TAVILY_KEYLESS", "TRAVEL_CACHED_ONLY",
                 "TRAVEL_REQUIRE_AUTHENTICATED"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tavily_config, "key_path", lambda: tmp_path / "private" / "tavily.key")
