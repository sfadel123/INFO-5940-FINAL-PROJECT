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


def test_home_and_interview_share_live_controls(tmp_path):
    with TestClient(create_demo(tmp_path / "isolated.sqlite3")) as client:
        page = client.get("/").text
        for control in ("interview", "dictate", "voice-file", "conversation",
                        "confirm-interview", "progress", "stop-preview", "manual-trip"):
            assert page.count(f'id="{control}"') == 1
        for asset in ("dm.ttf", "man.ttf", "rome-hero.png"):
            assert client.get("/static/brand/" + asset).status_code == 200
        assert client.get("/static/brand/app.js").status_code == 404
        assert "Where are we off to?" in page
        assert "Cultural Travel Planner" not in page
        script = client.get("/static/app.js").text
        for path in ("/sample/interview", "/sample/interview/preview", "/sample/voice"):
            assert path in script
        assert "Discuss stop " not in script
