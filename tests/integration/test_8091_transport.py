"""Exercise the actual adapters against isolated HTTP replies and a disposable ledger."""
from datetime import date, datetime
import json
from threading import Lock
from types import SimpleNamespace

import httpx
import pytest

from scripts.interactive_gpt import activate, Ledger
from travel_planner.adapters import live_trial
from travel_planner.adapters.interactive import InteractiveAgent
from travel_planner.adapters.model import ModelResponseError
from travel_planner.application.conversation import interpret
from travel_planner.application.discovery import DiscoveryTools, interactive_schema
from travel_planner.config import HOSTED_MODEL
from travel_planner.contracts import TravelerTurn, Proposal
from travel_planner.repositories.inference_ledger import Denied


def wire(tmp_path, monkeypatch, case="ok", adapter=InteractiveAgent, *, reply=None, search=None):
    captured, events = [], []
    budget = activate(Ledger(tmp_path/"isolated"),"a"*64,40 if search else 1)
    monkeypatch.setenv("TAVILY_API_KEY","offline")
    # The real operator requires a TTY and the private ledger. Only test instances
    # substitute that guard. All per-request admission and settlement still run.
    monkeypatch.setattr(adapter,"check_scope",lambda self:None)
    model = adapter(budget,None) if adapter is InteractiveAgent else adapter(budget)
    model.record_validation = lambda **k:events.append(k)
    monkeypatch.setattr(live_trial,"load_pilot_key",lambda:"offline")
    client = httpx.Client
    def dispatch(request):
        assert request.method=="POST" and request.headers["authorization"]=="Bearer offline"
        if str(request.url)==live_trial.SEARCH:
            query=json.loads(request.content)
            assert search and query["search_depth"]=="basic" and query["max_results"]<=10
            return httpx.Response(200,json={"results":search(query["query"])})
        assert request.headers["x-client-request-id"]==events[-1]["client_id"]
        assert request.headers["content-type"]=="application/json"
        body=json.loads(request.content)
        captured.append(body)
        if str(request.url)==live_trial.COUNT:
            if case=="count":
                return httpx.Response(429)
            return httpx.Response(200,json={"input_tokens":1993 if case=="over" else 2071})
        assert str(request.url)==live_trial.RESPONSES
        assert captured[-2]=={k:v for k,v in body.items() if k not in
                              ("store","service_tier","background","max_output_tokens")}
        assert body["store"] is False and body["background"] is False
        assert body["model"]==HOSTED_MODEL and body["truncation"]=="disabled"
        if callable(case) and case(body):
            return httpx.Response(503,json={"error":{"message":"PRIVATE"}})
        if case=="schema":
            return httpx.Response(400,json={"error":{"code":"invalid_function_parameters","message":"SECRET"}})
        if case=="timeout":
            raise httpx.ReadTimeout("SECRET")
        if case=="failed":
            return httpx.Response(200,json={"status":"failed","error":{"message":"SECRET"}})
        if case=="invalid":
            return httpx.Response(200,content=b"SECRET")
        inputs=2072 if case=="overrun" else 2071
        outputs=2000 if case=="overrun" else 406
        usage=dict(input_tokens=inputs,input_tokens_details={"cached_tokens":inputs+1 if case=="bad" else 0},
                   output_tokens=outputs,total_tokens=inputs+outputs)
        output=[dict(type="message",content=[dict(type="output_text",text=reply(body) if reply else "OK")])]
        return httpx.Response(200,json=dict(status="completed",model=HOSTED_MODEL,
            usage=None if case=="usage" else usage,output=[] if case=="empty" else output))
    monkeypatch.setattr(httpx,"Client",lambda **kw:client(transport=httpx.MockTransport(dispatch),**kw))
    trips=SimpleNamespace(model=model,now=datetime.now,model_slot=Lock())
    return trips,captured,events


def check_schema(node, root):
    if isinstance(node,list):
        for value in node:
            check_schema(value,root)
    if isinstance(node,dict):
        if node.get("type")=="object":
            assert node["additionalProperties"] is False
            assert set(node["required"])==set(node["properties"])
        if "$ref" in node:
            assert node["$ref"].split("/")[-1] in root.get("$defs",{})
        for value in node.values():
            check_schema(value,root)


def test_estimated_input_is_not_the_bill(tmp_path,monkeypatch):
    trips,requests,events=wire(tmp_path,monkeypatch,"over")
    assert interpret(trips,"Could we visit Nara and explore gardens together?",None)=="OK"
    assert len(requests)==2
    assert trips.model.budget.totals()["spent"]==3380250
    trips.model.budget.preflight()


def test_wire(tmp_path,monkeypatch):
    trips,requests,events=wire(tmp_path,monkeypatch)
    assert interpret(trips,"SECRET",None)=="OK"
    body=requests[-1]
    assert "text" not in body and body["parallel_tool_calls"] is False
    assert [t["name"] for t in body["tools"]]==["update_trip"]
    tools=SimpleNamespace(known={"venue_id"},visible={"source_id"},context={"needs":{"n1":{}}},
                          prefs=SimpleNamespace(start=date(2031,2,1),end=date(2031,2,2)))
    menu=[dict(type="function",name=name,strict=True,parameters=interactive_schema(contract,tools),
               description=description) for name,(contract,description) in DiscoveryTools.capabilities(tools).items()]
    assert {f["name"] for f in menu}=={"research","read_source","register_venue","submit_candidates",
        "inspect_venue","check_geography","calculate_costs","validate_itinerary"}
    for phase,schema,functions in [("edit",TravelerTurn.wire_schema(),[]),
                                    ("decision",interactive_schema(Proposal,tools),menu),
                                    ("proposal",interactive_schema(Proposal,tools),menu)]:
        trips.model.structured([dict(role="user",content="SECRET")],schema,phase,30,functions,
                               require_tool=phase=="decision")
        fmt=requests[-1]["text"]["format"]
        assert fmt["type"]=="json_schema" and fmt["strict"] and fmt["name"]==phase
        assert (requests[-1].get("tool_choice")=="required")== (phase=="decision")
        check_schema(fmt["schema"],fmt["schema"])
    for payload in requests[1::2]:
        for tool in payload["tools"]:
            assert tool["type"]=="function" and tool["strict"] and tool["description"]
            check_schema(tool["parameters"],tool["parameters"])
    assert "SECRET" not in json.dumps(events)
    assert len(trips.model.trace)==4
    trips.model.budget.preflight()


@pytest.mark.parametrize("case,stage,reason,hold",[
    ("count","count","provider HTTP 429","none"),
    ("schema","create","schema rejected HTTP 400","reserved"),
    ("timeout","create","transport timeout","reserved"),
    ("invalid","create","response parsing","reserved"),
    ("failed","provider_failed","provider failure","reserved"),
    ("usage","usage_parse","response parsing","reserved"),
    ("bad","settlement","accounting failure","reserved"),
    ("overrun","settlement","monetary reservation exceeded","reserved"),
    ("empty","output_parse","response parsing","settled")])
def test_faults(tmp_path,monkeypatch,case,stage,reason,hold):
    trips,requests,events=wire(tmp_path,monkeypatch,case)
    with pytest.raises(ModelResponseError,match=reason) as exc:
        interpret(trips,"SECRET",None)
    assert len(requests)==(1 if case=="count" else 2)
    failure=events[-1]
    assert (failure["stage"],failure["reason"],failure["hold"])==(stage,reason,hold)
    assert "SECRET" not in str(exc.value)+json.dumps(events)
    if hold=="reserved":
        with pytest.raises(Denied):
            trips.model.budget.preflight()
    else:
        trips.model.budget.preflight()


@pytest.mark.parametrize("case,reason,pending",[
    ("count","provider HTTP 429",0),("schema","schema rejected",1),
    ("timeout","transport timeout",1),("usage","usage_parse",1),
    ("overrun","output exceeded reservation",1),("ok","structured_output",0)])
def test_coordinated_transport(tmp_path,monkeypatch,case,reason,pending):
    from travel_planner.adapters.interactive import InteractiveGPT
    trips,requests,events=wire(tmp_path,monkeypatch,case,InteractiveGPT)
    with pytest.raises(ModelResponseError) as error:
        trips.model.generate([dict(role="user",content="SECRET")],schema_name="interview_facts",
            schema=dict(type="object",properties={},required=[],additionalProperties=False),
            remaining_seconds=35)
    assert reason in str(error.value) and "Reservation status" not in error.value.safe_detail
    assert "SECRET" not in json.dumps(events)+str(error.value)
    assert trips.model.budget.totals()["pending"]==pending
    assert events[-1]["operation"]=="interview_facts"


def test_coordinated_chat_only_exposes_safe_detail(tmp_path):
    from fastapi.testclient import TestClient
    from travel_planner.main import create_demo
    class Model:
        current_intake=True
        def generate(self,*args,**kwargs):
            error=ModelResponseError("SECRET")
            error.safe_detail="create — transport timeout. Reservation status: reserved."
            raise error
    with TestClient(create_demo(tmp_path/"app.sqlite",model=Model())) as client:
        client.get("/sample/session")
        response=client.post("/sample/interview",json={"message":"A weekend in Dundee"})
        assert response.status_code==503 and "transport timeout" in response.text
        assert "SECRET" not in response.text
