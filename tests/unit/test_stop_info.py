import json

from fastapi.testclient import TestClient

from travel_planner.application.stop_info import PHOTOS, describe
from travel_planner.application.trip_views import saved_view
from travel_planner.main import create_demo


def test_city_and_name_must_match():
    stop = {"title": "Fontana di Trevi"}
    intro = describe(stop, "Rome, Italy", {})
    assert not intro["example"] and intro["photo"]["title"] == "Trevi Fountain"
    assert "fountain" in intro["description"]
    assert describe(stop, "Paris", {})["example"]
    assert describe(dict(stop, category="food"), "Rome", {})["example"]


def test_existing_itineraries_get_examples_without_mutating_saved_data():
    data = dict(destination="Madrid", start="2027-01-10", end="2027-01-11", zone="Europe/Madrid")
    stops = [{"title": "Museo del Prado"}, {"title": "Cooking class"},
             {"title": "Local bakery", "category": "food"}, {"title": "Other"}]
    row = dict(trip_id="a", version=1, preferences_json=json.dumps(data),
               accepted_json=json.dumps({"activities": stops}))
    items = saved_view(row)["plan"]["activities"]
    assert all(i["intro"]["example"] and i["intro"]["description"] for i in items)
    assert [i["intro"]["photo"]["title"] for i in items[:3]] == ["Museum", "Cooking school", "Bakery"]
    assert json.loads(row["accepted_json"])["activities"] == stops


def test_attributed_jpeg_routes(tmp_path):
    with TestClient(create_demo(tmp_path / "photos.db")) as client:
        for photo in PHOTOS.values():
            assert photo["author"] and photo["license"] and photo["url"].startswith("https://commons.wikimedia.org/")
            response = client.get("/static/photos/" + photo["file"])
            assert response.headers["content-type"] == "image/jpeg"
            assert response.content.startswith(b"\xff\xd8")
        assert client.get("/static/photos/photos.json").status_code == 404
