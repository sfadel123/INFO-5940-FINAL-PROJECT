"""Check the served interface contract separately from actual browser acceptance."""
from fastapi.testclient import TestClient

from travel_planner.main import create_demo


def test_preview_disclosures_in_served_assets(tmp_path):
    with TestClient(create_demo(tmp_path / "isolated.sqlite3")) as client:
        assert 'id="status" role="status"' in client.get("/").text
        script = client.get("/static/app.js").text
        for message in (
            "Planning can take a few minutes",
            "unlocated or unchecked",
            "Research sources",
            "activity.link_status",
            "Hours unverified",
            "Main course only",
            "Partial spending estimate",
            "Walking estimates use straight-line distance",
            "Travel time unknown",
        ):
            assert message in script
