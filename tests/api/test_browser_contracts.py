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
        assert 'autoMap ? stops.indexOf(a)+1' in script
        assert '"Discuss day "+(i+1)+" stop "+localNumber' in script
        assert 'title.textContent=localNumber+' in script


def test_dedicated_navigation_and_saved_selection(tmp_path):
    with TestClient(create_demo(tmp_path / "navigation.sqlite3")) as client:
        page = client.get("/").text
        script = client.get("/static/app.js").text
        for marker in ("profile-toggle", "my-trips", "manual-toggle", "trip-filters",
                       "profile", "preferences", "account-form", "saved-trips", "save"):
            assert page.count(f'id="{marker}"') == 1
        for legacy in ("load-trips", "Sample walkthrough", "Preview with Qwen", "Load saved trips"):
            assert legacy not in page and legacy not in script
        resume = script.split("async function resumeSelection()", 1)[1].split("const byId", 1)[0]
        assert 'exchange("/sample/saved")' in resume
        assert "restore.click()" in resume and "/preview" not in resume
        assert "sessionStorage.setItem" in script and "beforeunload" in script


def test_agent_chat_precedes_classic_routing(tmp_path):
    with TestClient(create_demo(tmp_path/"isolated.sqlite")) as client:
        js=client.get("/static/app.js").text.split("async function editSaved",1)[1]
        agent=js.split("const path =",1)[0]
        assert 'dataset.planner === "agent"' in agent and '"/draft"' in agent
        assert "message, focus" in agent and "toLowerCase" not in agent
        assert "Discard changes" in js and "Advisory fit" in js
