import json

import httpx
import pytest
from openai import OpenAI

from travel_planner.adapters.model import ModelResponseError, OllamaModel
from travel_planner.config import Settings


SCHEMA = {
    "type": "object",
    "properties": {"day": {"type": "integer"}},
    "required": ["day"],
    "additionalProperties": False,
}


@pytest.mark.parametrize("content", ['{"day": 1}', '"wrong shape"'])
def test_local_ollama_structured_request(content):
    def respond(request):
        assert str(request.url) == "http://127.0.0.1:11434/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["model"] == "qwen3:4b"
        assert payload["reasoning_effort"] == "none"
        assert payload["response_format"]["json_schema"]["schema"] == SCHEMA
        assert request.extensions["timeout"]["read"] == 15
        return httpx.Response(200, json={"choices": [
            {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}
        ]})

    transport = httpx.MockTransport(respond)
    with OpenAI(base_url="http://127.0.0.1:11434/v1", api_key="ollama",
                http_client=httpx.Client(transport=transport)) as sdk:
        adapter = OllamaModel(Settings.load(), client=sdk)
        arguments = {
            "messages": [{"role": "user", "content": "Return a trip day as JSON."}],
            "schema_name": "trip_day",
            "schema": SCHEMA,
            "remaining_seconds": 15,
        }
        if content.startswith("{"):
            assert adapter.generate(**arguments) == {"day": 1}
        else:
            with pytest.raises(ModelResponseError, match="JSON object"):
                adapter.generate(**arguments)


def test_live_preview_uses_provider_evidence_and_saves_same_citation(tmp_path):
    from datetime import date, timedelta
    from decimal import Decimal

    from travel_planner.contracts import Category
    from travel_planner.coordinator import SampleTrips
    from travel_planner.repositories.sqlite import TripRepository

    class Search:
        def __init__(self):
            self.limits = []

        def search(self, query, *, limit, timeout):
            self.limits.append(limit)
            assert "Paris" in query and 0 < timeout <= 30
            gallery = {"title": "Gallery Indigo", "url": "https://gallery.example.org/visit", "content": "From €13."}
            if "independently owned" in query:
                gallery.update(title="Gallery Rose", url="https://rose.example.org/visit",
                               content="Gallery Rose is an independently owned gallery.")
            return [
                {"title": "Museum Amber", "url": "https://museum.example.org/visit", "content": "Museum Amber is open daily 09:00–17:00. Standard admission is €15 per person."},
                {"title": "Paris attractions guide", "url": "https://guide.example.org/paris", "content": "158 Boulevard Haussmann, 75008 Paris"},
                gallery,
            ]

    class Model:
        def generate(self, messages, **kwargs):
            assert kwargs["schema"]["properties"]["venues"]["maxItems"] == 8
            gallery = "Gallery Rose" if "Gallery Rose" in messages[-1]["content"] else "Gallery Indigo"
            return {"venues": [
                {"source_id": "source-1", "venue": "Museum Amber",
                 "hours_quote": "open daily 09:00–17:00", "price_quote": "Standard admission is €15 per person."},
                {"source_id": "source-2", "venue": "158 Boulevard Haussmann, 75008 Paris"},
                {"source_id": "source-3", "venue": gallery, "price_quote": "From €13."},
            ]}

    repo = TripRepository(tmp_path / "preview.sqlite3")
    repo.initialize()
    search = Search()
    def rates(today, timeout):
        from travel_planner.currency.ecb import parse_snapshot

        assert timeout > 0
        body = (f'<Envelope><Cube><Cube time="{today}"><Cube currency="USD" rate="1.125"/>'
                '<Cube currency="GBP" rate="0.9"/></Cube></Cube></Envelope>').encode()
        assert parse_snapshot(body, today + timedelta(days=8)) is None
        return parse_snapshot(body, today)

    planner = SampleTrips(repo, Model(), search, rates=rates)
    day = date.today() + timedelta(days=7)
    details = {
        "destination": "Paris", "zone": "Europe/Paris", "start": day, "end": day + timedelta(days=2),
        "party_size": 2, "interests": ["galleries"],
        "budgets": dict.fromkeys(Category, Decimal("100")), "lodging_booked": True,
        "use_live_sources": True,
    }
    result, trip = planner.preview("owner", details)
    assert search.limits == [10, 5, 5, 5, 5]
    assert repo.load("owner", trip)["attempts"] == 4
    assert result["source_url"] == "https://museum.example.org/visit"
    assert [entry["title"] for entry in result["activities"]] == ["Museum Amber", "Gallery Indigo"]
    assert [entry["source_url"] for entry in result["activities"]] == [
        "https://museum.example.org/visit", "https://gallery.example.org/visit",
    ]
    assert [entry["starts_at"][:10] for entry in result["activities"]] == [
        day.isoformat(), (day + timedelta(days=1)).isoformat(),
    ]
    assert all(
        not entry["hours_verified"]
        for entry in result["activities"]
    )
    assert result["activities"][0]["hours_quote"] == "open daily 09:00–17:00"
    assert result["activities"][0]["price_quote"] == "Standard admission is €15 per person."
    assert result["activities"][0]["activity_cost_usd"] == "33.75"
    assert result["activities"][1]["price_quote"] == "From €13."
    assert result["activities"][1]["activity_cost_usd"] is None
    assert result["known_activity_total_usd"] == "33.75"
    assert result["rate_date"]
    capped_trip = {**details, "budgets": {**details["budgets"], Category.ACTIVITIES: Decimal("16")}}
    cheaper, _ = planner.preview("owner", capped_trip)
    assert [item["title"] for item in cheaper["activities"]] == ["Gallery Indigo"]
    assert cheaper["known_activity_total_usd"] is None
    assert "uncertain" in cheaper["note"]
    assert planner.accept("owner", trip, "live-save", 0)["plan"] == result

    from travel_planner.application.revisions import BudgetRevisions

    euro_plan, euro_trip = planner.preview("owner", {**capped_trip, "currency": "EUR"})
    assert euro_plan["budget_totals"]["activities"] == {"per_person": "16.00", "party": "32.00"}
    planner.accept("owner", euro_trip, "euro-save", 0)
    revision = BudgetRevisions(repo)
    assessment = revision.preview("owner", euro_trip, "lower-cap", 1, "15")
    assert assessment["currency"] == "EUR"
    assert assessment["limit"] == "meets"
    revised = revision.confirm("owner", euro_trip, "lower-cap", 1)
    assert revised["plan"]["budget_totals"]["activities"]["party"] == "30.00"
    gbp_plan, _ = planner.preview("owner", {**capped_trip, "currency": "GBP"})
    assert gbp_plan["currency"] == "GBP" and gbp_plan["known_activity_total_usd"] == "33.75"
    with pytest.raises(ValueError, match="No recent ECB exchange rate for CHF"):
        planner.preview("owner", {**details, "currency": "CHF"})

    hidden_plan, _ = planner.preview("owner", {**details, "mode": "hidden_gems"})
    assert hidden_plan["mode"] == "hidden_gems"
    assert [(item["title"], item["locality"]) for item in hidden_plan["activities"]] == [
        ("Gallery Rose", True), ("Museum Amber", False),
    ]


def test_tavily_search_uses_basic_bounded_request():
    from travel_planner.adapters.search import TavilySearch

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, size):
            assert size == 262145
            return b'{"results": [{"title": "Visitor details"}]}'

    class Transport:
        def open(self, request, *, timeout):
            assert request.full_url == "https://api.tavily.com/search"
            assert request.get_header("Authorization") == "Bearer fixture-key"
            payload = json.loads(request.data)
            assert payload["search_depth"] == "basic"
            assert payload["auto_parameters"] is False
            assert payload["max_results"] == 5
            assert timeout == 30
            return Response()

    search = TavilySearch("fixture-key")
    search._opener = Transport()
    assert search.search("Paris visitor details", limit=5, timeout=90) == [{"title": "Visitor details"}]


def test_tavily_respects_cooldown_and_recovers(monkeypatch):
    from urllib.error import HTTPError
    from unittest.mock import MagicMock
    from travel_planner.adapters import search

    now = 100
    monkeypatch.setattr(search, "monotonic", lambda: now)
    provider = search.TavilySearch(keyless=True)
    response = MagicMock()
    response.__enter__.return_value.read.return_value = b'{"results":[{"title":"Gallery Indigo"}]}'
    request = MagicMock(side_effect=[
        HTTPError("https://api.tavily.com/search", 429, "limited", {"Retry-After": "600"}, None),
        response,
    ])
    monkeypatch.setattr(provider._opener, "open", request)
    with pytest.raises(search.SearchRateLimited, match="10 minutes"):
        provider.search("city", limit=2, timeout=5)
    now += 599
    with pytest.raises(search.SearchRateLimited, match="1 minute"):
        provider.search("city", limit=2, timeout=5)
    assert request.call_count == 1
    now += 1
    assert provider.search("city", limit=2, timeout=5) == [{"title": "Gallery Indigo"}]
    assert request.call_count == 2
