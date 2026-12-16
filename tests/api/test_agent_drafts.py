from fastapi.testclient import TestClient
from travel_planner.main import create_demo, create_offline_evaluation


def test_save_and_reopen(agent_case,monkeypatch,tmp_path):
    c=agent_case
    first=c.final(("park","10:00"),("art","14:00"))
    moved=c.final(("park","11:00"),("art","14:00"))
    c.queue.extend([c.search,first,moved])
    app=create_offline_evaluation(c.transport,c.catalog)
    with TestClient(app) as client, TestClient(app) as stranger:
        assert "Offline evaluation" in client.get("/").text
        assert client.get("/sample/voice").json()=={"ready":False}
        assert client.post("/sample/voice").status_code==403
        for user in (client,stranger):
            user.get("/sample/session")
        preview=client.post("/sample/trips",json=c.details)
        assert preview.status_code==201,preview.text
        url="/sample/trips/"+preview.json()["trip_id"]
        def send(path,request,version=1,**kw):
            return client.post(url+"/"+path,json=dict(request_id=request,expected_version=version,**kw))
        assert send("accept","a",0).status_code==200
        assert "token" not in send("draft","q",message="Why stop 1?").json()
        draft=send("draft","b",message="Move stop 1 to 11:00").json()
        assert "11:00" in draft["plan"]["starts_at"]
        assert "10:00" in client.get("/sample/saved").json()[0]["plan"]["starts_at"]
        assert stranger.post(url+"/save-draft",json=dict(request_id="z",expected_version=1,
                                                          token=draft["token"])).status_code==404
        assert send("save-draft","c",token=draft["token"]).json()["version"]==2
        assert send("save-draft","d",token=draft["token"]).status_code==409
        assert client.get("/sample/saved").json()[0]["plan"]==draft["plan"]
        assert send("report","e",2,index=0,visited=True).status_code==200
        assert "protected" in send("draft","f",2,message="Remove stop 1").json()["message"]
        c.queue.extend([first]*3)
        assert "token" not in send("draft","g",2,message="Move stop 2").json()
        assert client.get("/sample/saved").json()[0]["plan"]==draft["plan"]
        assert not c.queue
    monkeypatch.delenv("TRAVEL_OFFLINE_AGENT")
    monkeypatch.delenv("TRAVEL_PROFILE")
    with TestClient(create_demo(tmp_path/"local.db")) as local:
        local.get("/sample/session")
        assert local.get("/sample/saved").json()==[]
        assert "Offline evaluation" not in local.get("/").text
        assert local.post("/sample/trips",json=dict(c.details,use_live_sources=False)).status_code==201


def test_pre_refactor_snapshots_never_enter_classic_edits():
    from travel_planner.application.working import revise
    from types import SimpleNamespace
    result=revise(SimpleNamespace(interactive_agent=True),"owner","key",{}, {}, {},
                  "Change dinner and add a tour")
    assert "Earlier trip format" in result["message"] and "plan" not in result
