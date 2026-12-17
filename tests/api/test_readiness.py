"""Provider calls terminate in httpx.MockTransport. No catalog or real credentials."""
from datetime import date, datetime
from zoneinfo import ZoneInfo
import json
import time
import httpx
import pytest
from fastapi.testclient import TestClient
from travel_planner.application.evaluation_budget import EvaluationBudget, Slot
from travel_planner.application.inference_budget import reconcile, RATE, USD
from travel_planner.repositories.inference_ledger import Ledger
from travel_planner.main import create_offline_evaluation
from travel_planner.config import HOSTED_MODEL


def trial(root,condition="fresh",arm="agent"):
    ledger=Ledger(root/"synthetic")
    ledger.initialize("test")
    reconcile(ledger,"test",0,5*USD,int(time.time())+600,RATE,isolated=True)
    b=EvaluationBudget(ledger,"test",Slot("mendoza",arm,condition,"a"*32))
    b.initialize(100)
    return b


def call(name,index,**args):
    return dict(type="function_call",call_id=f"c{index}",name=name,arguments=json.dumps(args))


def message(data):
    return dict(type="message",content=[dict(type="output_text",text=json.dumps(data))])


def completion(item):
    usage=dict(input_tokens=1000,input_tokens_details=dict(cached_tokens=0),output_tokens=200,total_tokens=1200)
    return httpx.Response(200,json=dict(usage=usage,model=HOSTED_MODEL,status="completed",output=item if isinstance(item,list) else [item]))


@pytest.mark.parametrize("condition",["matched","fresh"])
def test_unseeded_flow(tmp_path,agent_case,condition):
    budget=trial(tmp_path,condition)
    day=agent_case.details["start"]
    name="Jardín Lunar"
    evidence=f"## {name}\nCalle Norte 9\nNOK 2 350 per person"
    packet=[dict(title="Outdoor walks in Mendoza",url="https://example.org/walk",content=evidence)]
    state={}
    def handle(request):
        assert request.headers["authorization"]=="Bearer offline"
        body=json.loads(request.content)
        if request.url.path.endswith("/search"):
            assert condition=="fresh" and "Mendoza" in body["query"] and body["search_depth"]=="basic"
            return httpx.Response(200,json=dict(results=packet))
        if request.url.path.endswith("/input_tokens"):
            return httpx.Response(200,json=dict(input_tokens=1000))
        phase=body["text"]["format"]["name"]
        history=body["input"]
        if phase=="edit":
            assert json.loads(history[1]["content"])["preferences"]==state["confirmed"]

            return completion(message(dict(action="move",candidate=state["id"],response="Review this move.")))
        if phase=="interview":
            fields=body["text"]["format"]["schema"]["properties"]
            values={k:dict(state="unchanged",value=None) for k in fields}
            info=json.loads(history[1]["content"])
            assert not info["recent_conversation"] and not info["previous_reply"]
            assert "context" not in fields
            first=not info["known_trip_details"].get("party_size")
            values.update(party_size=4 if first else 2,party_quote="four people" if first else "two people",
                          interests=["parks"] if first else [],destination="Mendoza, Argentina" if first else "",
                          zone="America/Argentina/Mendoza" if first else "",requested_activities=[],food_preferences=[])
            if first:
                for key,value in dict(start=day,end=day,occasion="anniversary").items():
                    values[key]=dict(state="set",value=value)
            elif "saved" in info["latest_reply"]:
                known=info["known_trip_details"]
                assert known["occasion"]=="anniversary" and known["budget_style"]=="moderate"
                assert known["lodging_status"]=="booked" and known["party_size"]==2
                assert "high budget" not in history[1]["content"]
                values["intent"]=dict(state="set",value="ask")
            return completion(message(values))
        current=json.loads(history[1]["content"])["preferences"]
        assert current["party_size"]==2 and current["lodging_status"]=="booked"
        assert current["budget_style"]=="moderate" and current["context"]==["anniversary"]
        assert current["interests"]==["parks"]
        assert current==state.setdefault("confirmed",current)
        if "id" not in state:
            if len(history)==2:
                return completion(call("research",1,query="parques",language="es",purpose="activity",page=0))
            result=json.loads(history[-1]["output"])
            if phase=="extract":
                listing=dict(source=result["sources"][0]["source"],name=name,evidence=evidence,
                             address="Calle Norte 9",hours=None,aliases=[],meeting=None,includes=None,
                             price="NOK 2 350 per person")
                return completion(call("register_venue",2,listings=[listing],category="activities",
                                  interests=["parks"],reason="A garden walk fits your preference for parks."))
            state["id"]=result["candidate"]
            return completion(call("check_geography",3,candidates=[state["id"]],mode="walking",day=day))
        move=bool(json.loads(history[1]["content"])["message"])
        visits=[dict(candidate=state["id"],day=day,start="11:00" if move else "10:00",minutes=60,meal="None")]
        if phase=="proposal":
            return completion(message(dict(visits=visits)))
        return completion(call("validate_itinerary",4,visits=visits))
    locations={f"{name}, Calle Norte 9, Mendoza, Argentina":[dict(name=name,lat=-32,lon=-68,
        display_name=f"{name}, Mendoza, Argentina")]}
    # Both the loader and the destination check reject future exchange rates.
    local_day = datetime.now(ZoneInfo(agent_case.details["zone"])).date()
    rate_day = min(date.today(), local_day)
    xml=f'<r><Cube time="{rate_day}"><Cube currency="USD" rate="1"/><Cube currency="NOK" rate="10"/></Cube></r>'
    app=create_offline_evaluation(httpx.MockTransport(handle),dict(consent=True,locations=locations,
                                  packet=packet,ecb_xml=xml.encode()),budget=budget)
    with TestClient(app) as client:
        client.get("/sample/session")
        reply=client.post("/sample/interview",json=dict(message=(
            f"Mendoza, Argentina for four people, {day} to {day}. We like parks. "
            "Our anniversary. High budget. We need lodging."))).json()
        assert reply["facts"]["party_size"]==4
        corrected=client.post("/sample/interview",json=dict(draft_id=reply["draft_id"],
            message="Actually two people. Hotel already booked, don't find lodging. Moderate budget.")).json()
        assert corrected["ready"] and "high budget" not in corrected["message"].lower(),corrected
        preview=client.post("/sample/interview/preview",json=dict(draft_id=corrected["draft_id"]))
        output=json.loads(preview.text.strip().splitlines()[-1])
        assert output["type"]=="result",output
        plan=output["plan"]
        assert plan["title"]==name and plan["location"]["coordinates"]==[-32,-68]
        assert plan["planning_ranges"]["USD"]["total"]["party"]==["470.00"]*2
        assert plan["offers"][0]["currency"]=="NOK"
        url="/sample/trips/"+output["trip_id"]
        def send(path,rid,v=0,**data):
            return client.post(url+"/"+path,json=dict(request_id=rid,expected_version=v,**data))
        draft=send("draft","a",message="¿Podemos cambiar la visita a las 11:00?").json()
        assert "11:00" in draft["plan"]["starts_at"]
        assert client.get("/sample/saved").json()==[]
        saved=send("save-draft","b",token=draft["token"])
        assert saved.status_code==200,saved.text
        assert client.get("/sample/saved").json()[0]["plan"]==draft["plan"]
        assert send("geography","c",1).json()["places"][0]["latitude"]==-32
        resumed=client.post("/sample/interview",json=dict(message="What was saved?", saved_version=1,
                                                         saved_trip_id=output["trip_id"]))
        assert resumed.status_code==200 and resumed.json()["facts"]["context"]==["anniversary"]
        assert budget.totals()["searches"]==int(condition=="fresh")
        assert budget.totals()["pending"]==0
        assert client.post("/sample/trips",json=agent_case.details).status_code==503


def test_legacy_packet_comparison(tmp_path,agent_case):
    budget=trial(tmp_path,"matched","legacy")
    name="Museum Amber"
    packet=[dict(title=name,url="https://example.org/amber",
                 content="Museum Amber is open daily 09:00–17:00. Standard admission is USD 15 per person.")]
    def handle(request):
        assert request.url.host=="api.openai.com"
        if request.url.path.endswith("/input_tokens"):
            return httpx.Response(200,json={"input_tokens":1000})
        payload=json.loads(request.content)
        assert payload["tools"]==[]
        if payload["text"]["format"]["name"]=="day_review":
            return completion(message(dict(findings=[])))
        group=json.loads(payload["input"][1]["content"])["sources"]
        return completion(message(dict(venues=[dict(source_id=next(iter(group)),venue=name,
            detail_quote=dict(state="unchanged",value=None),hours_quote=dict(state="unchanged",value=None),
            price_quote=dict(state="set",value="Standard admission is USD 15 per person."))])))
    app=create_offline_evaluation(httpx.MockTransport(handle),dict(packet=packet),budget=budget)
    with TestClient(app) as client:
        client.get("/sample/session")
        res=client.post("/sample/trips",json=dict(agent_case.details,interests=["museums"]))
        assert res.status_code==201,res.text
        assert res.json()["plan"]["title"]==name
        assert budget.totals()["searches"]==0 and budget.totals()["calls"]>=2


def test_recover_references_and_compact_parallel_evidence(tmp_path,agent_case):
    budget=trial(tmp_path,"matched")
    title="Jardín del Horizonte"
    evidence=f"## {title}\nCalle Lila 22\nFree admission"
    packet=[dict(title="Green spaces",url="https://example.org/horizon",content=evidence)]
    state={}
    def handle(request):
        body=json.loads(request.content)
        if request.url.path.endswith("/input_tokens"):
            return httpx.Response(200,json=dict(input_tokens=1000))
        turn=state["turn"]=state.get("turn",0)+1
        history=body["input"]
        names={t["name"] for t in body["tools"]}
        if turn==1:
            assert names=={"research"} and body["tool_choice"]=="required"
            return completion([call("research",i,query=q,language="es",purpose="activity",page=0)
                               for i,q in enumerate(("arte","parques","jardines"))])
        result=json.loads(history[-1]["output"]) if "output" in history[-1] else None
        if turn==2:
            results=[json.loads(t["output"]) for t in history if "output" in t]
            assert sum(len(t["sources"]) for t in results)==1
            state["source"]=results[0]["sources"][0]["source"]
            assert result["also_in_this_batch"]==[state["source"]]
        if 2<turn<7:
            assert "Green spaces" in json.dumps(history) and "Free admission" not in json.dumps(history)
        if turn==6:
            assert result["issue"]=="unregistered_venue" and "register_venue" in result["action"]
            item=dict(name=title,source=state["source"],evidence=None,aliases=[],price=None,
                      meeting=None,hours=None,address=None,includes=None)
            return completion(call("register_venue",20,listings=[item],category="activities",
                                  interests=["parks"],reason="Take a break at this garden."))
        if turn==7:
            assert "candidate" in result,result
            state["key"]=result["candidate"]
            assert names >= {"validate_itinerary","inspect_venue"}
        candidate=state.get("key",state["source"] if turn==2 else f"fake_{turn}")
        visits=[dict(candidate=candidate,day=agent_case.details["start"],start="10:00",minutes=55,meal="None")]
        if turn==8:
            return completion(message(dict(visits=visits)))
        return completion(call("validate_itinerary",turn+10,visits=visits))
    app=create_offline_evaluation(httpx.MockTransport(handle),dict(packet=packet),budget=budget)
    with TestClient(app) as client:
        client.get("/sample/session")
        result=client.post("/sample/trips",json=agent_case.details)
        assert result.status_code==201,result.text
        assert result.json()["plan"]["title"]==title
        assert state["turn"]==8 and budget.totals()["searches"]==0
