from fastapi.testclient import TestClient
from travel_planner.main import create_demo


def test_voice_session_format_and_size(tmp_path):
    with TestClient(create_demo(tmp_path / "voice.sqlite")) as client:
        headers = {"Content-Type": "audio/pcm"}
        assert client.post("/sample/voice", content=b"", headers=headers).status_code == 401
        client.get("/sample/session")
        assert client.post("/sample/voice", content=b"").status_code == 415
        for length, status in [(100, 422), (8001, 422), (960002, 413)]:
            assert client.post("/sample/voice", content=bytes(length), headers=headers).status_code == status
        headers["Origin"] = "https://example.org"
        assert client.post("/sample/voice", content=bytes(16000), headers=headers).status_code == 403


def test_voice_controls_match_the_script(tmp_path):
    with TestClient(create_demo(tmp_path / "voice.sqlite")) as client:
        html = client.get("/").text
        for selector in ("dictate", "voice-status", "voice-notice", "voice-file", "voice-file-label", "voice-level"):
            assert f'id="{selector}"' in html
        assert isinstance(client.get("/sample/voice").json()["ready"], bool)
