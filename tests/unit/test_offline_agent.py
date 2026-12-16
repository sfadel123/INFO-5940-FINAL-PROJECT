import json
import httpx
import pytest
from travel_planner.application.inference import plan_offline
from travel_planner.adapters.openai_responses import OfflineResponses, ModelResponseError
from travel_planner.config import HOSTED_MODEL


class Tools:
    def get_trip_context(self, args):
        return {"status":"ok","data":"test"}

    def validate_itinerary(self, args):
        return {"status":"ok"}


def call(i="a", name="get_trip_context", **args):
    return dict(type="function_call",name=name,call_id=i,
                arguments=json.dumps(args or {"section":"all"}))


def test_transport(monkeypatch):
    with pytest.raises(ValueError):
        OfflineResponses(httpx.MockTransport(lambda r:None))
    monkeypatch.setenv("TRAVEL_PROFILE","evaluation")
    monkeypatch.setenv("TRAVEL_OFFLINE_AGENT","1")
    with pytest.raises(ValueError):
        OfflineResponses(None)
    events=[]
    def handler(req):
        body=json.loads(req.content)
        assert len(body["tools"])==6 and all(t["strict"] for t in body["tools"])
        events.append(body["input"])
        return httpx.Response(200,json=dict(status="completed",model=HOSTED_MODEL,output=queue.pop(0)))
    agent=OfflineResponses(httpx.MockTransport(handler))
    for bad in [[call(name="save_trip")],[call(owner="another")],[call(),call()],
                [dict(type="message",content=[dict(type="refusal")])],
                [call(str(i),"research",query=str(i),language="en",purpose="activity") for i in range(13)]]:
        queue=[bad]
        with pytest.raises(ModelResponseError):
            plan_offline(agent, Tools(), {})
    queue=[[call()],[call("b")]]
    with pytest.raises(ModelResponseError):
        plan_offline(agent, Tools(), {})
    assert events[-1][-1]["call_id"]=="a"
    with pytest.raises(ModelResponseError,match="input requires review"):
        plan_offline(agent, Tools(), {"email":"private@example.org"})


def test_deadline_and_eight_turns(agent_case):
    case=agent_case
    clock=iter([0,91])
    with pytest.raises(ModelResponseError,match="deadline"):
        plan_offline(case.offline[0],Tools(),{},clock=lambda:next(clock))
    assert not case.inputs

    class Research(Tools):
        def research(self,args):
            return {"status":"ok"}

    case.queue.extend(call(str(i),"research",query=str(i),purpose="activity",language="es") for i in range(9))
    with pytest.raises(ModelResponseError,match="turn limit"):
        plan_offline(case.offline[0],Research(),{})
    assert len(case.inputs)==8
