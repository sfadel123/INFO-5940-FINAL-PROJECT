"""Rejected draft actions must leave the accepted itinerary intact."""
from datetime import date, timedelta

from fastapi.testclient import TestClient

from travel_planner.main import create_demo
from travel_planner.repositories.sqlite import TripRepository


def test_rejected_draft_saves_preserve_accepted_trip(tmp_path):
    db = tmp_path / "trip.sqlite3"
    app = create_demo(db)
    day = (date.today() + timedelta(days=7)).isoformat()
    with TestClient(app) as owner, TestClient(app) as stranger:
        for client in (owner, stranger):
            assert client.get("/sample/session").is_success
        preview = owner.post("/sample/trips", json={
            "destination": "Paris", "zone": "Europe/Paris", "start": day, "end": day,
            "party_size": 3, "interests": ["art"], "lodging_booked": True,
            "budgets": {"activities": "50", "food": "75"},
        })
        assert preview.status_code == 201
        trip_id = preview.json()["trip_id"]
        base = f"/sample/trips/{trip_id}"
        accepted = owner.post(base + "/accept", json={"request_id": "save", "expected_version": 0})
        assert accepted.json()["version"] == 1

        def snapshot():
            with TripRepository(db)._connect() as connection:
                return tuple(connection.execute(
                    "SELECT version, accepted_json FROM trips WHERE trip_id = ?", (trip_id,)
                ).fetchone())

        before = snapshot()
        assert before[1]
        for client, version, token, status in [
            (owner, 1, None, 422),
            (owner, 0, "obsolete", 409),
            (owner, 1, "unknown", 409),
            (stranger, 1, "unknown", 404),
        ]:
            response = client.post(base + "/save-draft", json={
                "request_id": f"attempt-{status}-{version}", "expected_version": version,
                "token": token,
            })
            assert response.status_code == status
            assert snapshot() == before
