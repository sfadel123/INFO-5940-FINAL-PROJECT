"""No live model, external requests or personal data in these transport checks."""
import asyncio
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import time

from fastapi.testclient import TestClient
import httpx

from travel_planner.main import create_demo
from travel_planner.coordinator import SampleTrips
from travel_planner.web import routes


def test_slow_preview_sends_progress_and_finishes(tmp_path, monkeypatch):
    clock = time.monotonic
    start = clock()
    monkeypatch.setattr(routes, "monotonic", lambda: (clock() - start) * 100)

    def slow(self, *args, **kwargs):
        time.sleep(1)
        return {"activities": []}, "id"

    monkeypatch.setattr(SampleTrips, "preview", slow)
    with TestClient(create_demo(tmp_path / "trip.db")) as client:
        client.get("/sample/session")
        response = client.post("/sample/trips/stream", json={
            "destination": "Paris", "zone": "Europe/Paris", "start": "2031-02-01",
            "end": "2031-02-02", "party_size": 2, "interests": ["art"],
            "budget_style": "flexible", "lodging_booked": True, "use_live_sources": True,
        })
        events = [json.loads(line) for line in response.iter_lines()]
        assert events[0]["type"] == "ack" and events[-1]["type"] == "result"
        assert any(e["type"] == "phase" for e in events)
        assert len({e["request_id"] for e in events}) == 1


def test_review_bridge_keeps_read_open_and_reports_disconnect():
    spec = spec_from_file_location("review_preview", Path(__file__).parents[2] / "scripts/review_preview.py")
    bridge = module_from_spec(spec)
    spec.loader.exec_module(bridge)
    bridge.HEARTBEAT = 0.005

    class Upstream:
        async def aiter_lines(self):
            yield '{"type":"ack","request_id":"one"}'
            await asyncio.sleep(0.04)
            yield '{"type":"phase","request_id":"one","message":"resumed"}'
            raise httpx.ReadError("private details")

    async def collect():
        return [json.loads(line) async for line in bridge.frames(Upstream())]

    events = asyncio.run(collect())
    assert events[0]["type"] == "ack" and len(events) >= 4
    assert events[-2]["message"] == "resumed"
    assert events[-1]["type"] == "error" and "private" not in str(events)
    assert {event["request_id"] for event in events} == {"one"}


def test_review_photo_route_precedes_static_fallback():
    spec = spec_from_file_location("review_preview", Path(__file__).parents[2] / "scripts/review_preview.py")
    bridge = module_from_spec(spec)
    spec.loader.exec_module(bridge)
    with TestClient(bridge.app, base_url="http://127.0.0.1:8050") as client:
        image = client.get("/static/photos/stop-11.jpg")
        assert image.status_code == 200 and image.headers["content-type"] == "image/jpeg"
        assert client.get("/static/photos/photos.json").status_code == 404
