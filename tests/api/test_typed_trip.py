from datetime import date, timedelta

from fastapi.testclient import TestClient

from travel_planner.main import create_demo
from travel_planner.repositories.sqlite import TripRepository


def test_local_sample_preview_and_accept(tmp_path):
    database = tmp_path / "sample.sqlite3"
    app = create_demo(database)
    day = (date.today() + timedelta(days=7)).isoformat()
    payload = {
        "destination": "Paris", "zone": "Europe/Paris", "start": day, "end": day,
        "party_size": 2, "interests": ["galleries"], "lodging_booked": False,
        "budgets": {"activities": "50", "food": "75", "lodging": "100"},
    }
    with TestClient(app) as browser, TestClient(app) as other_browser:
        assert "Sample walkthrough" not in browser.get("/").text
        assert browser.get("/static/app.js").status_code == 200
        assert browser.post("/sample/trips", json=payload).status_code == 401
        assert browser.get("/sample/session").status_code == 200
        response = browser.post("/sample/trips", json=payload)
        assert response.status_code == 201, response.text
        trip_id = response.json()["trip_id"]
        accept_url = f"/sample/trips/{trip_id}/accept"
        command = {"request_id": "test-request", "expected_version": 0}
        other_browser.get("/sample/session")
        assert other_browser.post(accept_url, json=command).status_code == 404
        result = browser.post(accept_url, json=command)
        assert result.status_code == 200
        assert result.json()["version"] == 1
        assert browser.post(accept_url, json=command).json() == result.json()
        assert browser.post(accept_url, json={**command, "request_id": "other"}).status_code == 409
        assert browser.post("/sample/trips", json={**payload, "party_size": 0}).status_code == 422
    with TripRepository(database)._connect() as db:
        row = db.execute("SELECT accepted_json FROM trips WHERE trip_id = ?", (trip_id,)).fetchone()
    assert "Sample cultural walk" in row["accepted_json"]


def test_qwen_sample_choice_survives_acceptance(tmp_path):
    class GalleryModel:
        def generate(self, messages, **kwargs):
            assert "sample-gallery" in kwargs["schema"]["properties"]["activity_id"]["enum"]
            assert "galleries" in messages[1]["content"]
            return {"activity_id": "sample-gallery"}

    day = (date.today() + timedelta(days=7)).isoformat()
    app = create_demo(tmp_path / "qwen.sqlite3", model=GalleryModel())
    with TestClient(app) as browser:
        browser.get("/sample/session")
        preview = browser.post("/sample/trips", json={
            "destination": "Paris", "zone": "Europe/Paris", "start": day, "end": day,
            "party_size": 2, "interests": ["galleries"], "lodging_booked": False,
            "budgets": {"activities": "50", "food": "75", "lodging": "100"},
            "use_qwen": True,
        })
        assert preview.status_code == 201, preview.text
        data = preview.json()
        assert data["plan"]["title"] == "Sample gallery visit"
        result = browser.post(
            f"/sample/trips/{data['trip_id']}/accept",
            json={"request_id": "qwen-sample", "expected_version": 0},
        )
        assert result.json()["plan"] == data["plan"]


def test_saved_exports_and_private_report_survive_restart(tmp_path):
    database = tmp_path / "persistent.sqlite3"
    day = (date.today() + timedelta(days=7)).isoformat()
    payload = dict(destination="Paris", zone="Europe/Paris", start=day, end=day,
                   party_size=2, interests=["art"], lodging_booked=True,
                   budgets=dict(activities="100", food="100", lodging="100"))
    with TestClient(create_demo(database)) as browser:
        browser.get("/sample/session")
        cookie = browser.cookies.get("sample_session")
        result = browser.post("/sample/trips", json=payload).json()
        base = "/sample/trips/" + result["trip_id"]
        assert browser.get(base + "/export/ics?version=0").status_code == 409
        assert browser.post(base + "/accept", json=dict(request_id="save", expected_version=0)).status_code == 200
        cmd = dict(request_id="report", expected_version=1, index=0, rating=5, favorite=True,
                   completed=True, feedback="private comments")
        assert browser.post(base + "/report", json=cmd).status_code == 200
    with TestClient(create_demo(database)) as browser:
        browser.cookies.set("sample_session", cookie, path="/sample")
        records = browser.get("/sample/saved").json()
        assert records[0]["report"]["feedback"] == "private comments"
        response = browser.get(base + "/export/ics?version=1")
        assert response.status_code == 200 and "BEGIN:VEVENT" in response.text
        assert response.headers["Content-Disposition"].startswith("attachment")
        assert "private comments" not in response.text
        assert "private comments" not in browser.get(base + "/export/html?version=1").text
    with TestClient(create_demo(database)) as other:
        other.get("/sample/session")
        assert other.get(base + "/export/ics?version=1").status_code == 404
        assert other.get("/sample/saved").json() == []
