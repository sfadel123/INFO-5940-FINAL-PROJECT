from datetime import datetime

from travel_planner.application.availability import allows, window
from travel_planner.geography.preview import geography


def test_admission_and_service_boundaries():
    start = datetime(2027, 1, 10, 13, 0)
    assert not allows({"schedule_evidence":"Last entry at 12:45"}, start, 45, None)
    assert not allows({"schedule_evidence":"Lunch service: 12:00–13:30"}, start, 60, 13)
    assert allows({"schedule_evidence":"Lunch service: 12:00–14:00"}, start, 60, 13)
    winter = {"hours_quote":"Daily 09:00–18:00", "schedule_evidence":"09:00–16:00 until 28 February"}
    assert window(winter, start.date()) == "Daily 09:00–16:00"


def test_paging_is_stable_and_transfers_only_use_resolved_neighbors():
    class Places:
        def __init__(self):
            self.found = {}

        def cached_exact(self, name, city):
            return self.found.get(name)

        def lookup(self, name, city, **kw):
            if name != "Venue 2":
                self.found[name] = dict(name=name, latitude=41, longitude=12 + len(self.found)/100)
                return self.found[name]

    class Engine:
        def minutes(self, origin, destination, when):
            assert origin != destination and when.hour == 10
            return dict(walking=8.5, transit=12, driving=-1, invalid=40)

    class Forecasts:
        def get(self, *args):
            return []

    places = Places()
    plan = dict(activities=[dict(title=f"Venue {i}", source_url="https://example.org/visit",
        starts_at="2027-01-10T09:00", ends_at="2027-01-10T10:00") for i in range(1,8)])
    details = dict(destination="Rome", zone="Europe/Rome", start="2027-01-10", end="2027-01-10")
    first = geography(plan, details, places, Forecasts())
    assert first["checked"] == 5 and "routes" not in first["legs"][2]
    second = geography(plan, details, places, Forecasts(), 1, Engine())
    assert second["checked"] == 2 and second["unknown"] == ["2. Venue 2"]
    assert "walk" not in second["legs"][0]
    assert second["legs"][-1]["routes"] == {"walking":9, "transit":12}


# Only tests may install this transport. No launcher, live credentials or provider sockets.
def rehearsal(tmp_path, monkeypatch, *, continuous=False):
    from collections import deque
    import json
    from types import SimpleNamespace
    from travel_planner import main
    from travel_planner.adapters import interactive
    from travel_planner.coordinator import SampleTrips
    from scripts import interactive_gpt
    from travel_planner.adapters.evaluation import encode

    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED","1")
    monkeypatch.setattr(interactive,"ROOT",tmp_path)
    monkeypatch.setattr(interactive_gpt,"ROOT",tmp_path)
    from decimal import Decimal
    def isolated_rates(day,*args):
        if continuous:
            return day,dict(GBP=Decimal("0.85"),USD=Decimal("1.1"))
    monkeypatch.setattr(main,"SampleTrips",lambda *a,**kw:SampleTrips(*a,**kw,rates=isolated_rates))
    model = object.__new__(interactive.InteractiveAgent)
    model.check_scope = lambda: None
    model.budget = SimpleNamespace(slot=SimpleNamespace(arm="agent",condition="fresh",searches=18))
    model.trace = deque(maxlen=20)
    model.last_result = "untested"
    model.requests, model.searches = [], []
    model.calls = 0
    model.inject = None
    samples = [
        ("Willow Print Studio","woodblock printing exhibits","activities","10:00","None"),
        ("Harbor Pancake House","buckwheat pancakes","food","12:00","Lunch"),
        ("Cedar Pancake Kitchen","savory pancakes","food","18:00","Dinner"),
        ("Indigo Exhibition Hall","local watercolor gallery","activities","14:00","None"),
        ("Amber Table","seasonal vegetable supper","food","18:00","Dinner")]
    if continuous:
        samples=[
            ("Meadow Clay Works","a wheel throwing demonstration","activities","10:00","None"),
            ("Orchard Kitchen","a seasonal tasting of apple pie","food","12:00","Lunch"),
            ("Hilltop Bakehouse","spiced apple pie","food","18:00","Dinner"),
            ("Elm Photo Rooms","an exhibition of street photography","activities","14:00","None"),
            ("Stonebridge Supper Club","a seasonal vegetable menu","food","18:00","Dinner"),
            ("Canal Glass Studio","a glassblowing demonstration","activities","14:00","None"),
            ("Juniper Gardens","a riverside garden walk","activities","16:00","None"),
            ("The Green Courtyard","a plant-based dinner menu","food","18:00","Dinner")]
    city = "Bath" if continuous else "York"
    def search(query,*args,**kwargs):
        model.searches.append(query)
        return [dict(title=name,url=f"https://example.org/fixture/{i}",
                     content=f"{name} in {city} features {feature}.")
                for i,(name,feature,*_) in enumerate(samples) if i in (
                    [[0],[1,2,3],[4],[5,6],[7]][len(model.searches)-1] if continuous else [0] if len(model.searches)==1 else [1,2] if len(model.searches)==2 else [3,4])]
    model.research = search

    def message(**kw):
        if "intent" in kw:
            from travel_planner.contracts import TravelerTurn
            kw = TravelerTurn.model_validate(kw).model_dump(mode="json")
        return [dict(type="message",content=[dict(type="output_text",text=json.dumps(kw))])]
    def call(name,**kw):
        model.calls += 1
        return [dict(type="function_call",name=name,call_id="f"+str(model.calls),arguments=json.dumps(kw))]
    def request(history,schema,phase,seconds,tools=(),*,require_tool=False):
        encode(dict(input=history,schema=schema,tools=tools))
        data=json.loads(history[1]["content"])
        model.requests.append((phase,data))
        if phase in ("edit","interview"):
            latest = data["latest"]
            if phase=="interview" and continuous:
                if not data["active"]:
                    return call("update_trip",**delta(prepare=False,destination="Bath, United Kingdom",
                        timing=dict(duration_days=1,flexible_dates=False),adults=2,children=0,
                        needs=[dict(field="interests",value="pottery",replaces=None,strength="wish",
                                    scope="trip",frequency="general")]))
                return call("update_trip",**delta(start="2030-06-12",end="2030-06-12",zone="Europe/London",
                    lodging_status="booked",currency="GBP",basis="person",overall="120",activities="70",
                    food="50",lodging="0",needs=[
                        dict(field="food_preferences",value="apple pie",frequency="once",strength="wish",scope="trip",replaces=None),
                        dict(field="interests",value="photography",frequency=None,strength="wish",scope="trip",replaces=None)]))
            visits = data.get("visits",[])
            def need(field,value,replaces=None,frequency=None):
                return dict(field=field,value=value,replaces=replaces,frequency=frequency,
                            strength="wish",scope="trip")
            if continuous and visits:
                if latest.endswith("?"):
                    assert visits[2]["starts_at"][11:16]=="14:30"
                    return message(intent="answer",facts={},needs=[],changes=[],
                                   reply="The glass demonstration is at 2:30 pm, followed by the gardens at 4 pm.")
                if len(visits)==4:
                    return message(intent="revise",facts={},needs=[
                        need("interests","glassblowing","n2_1"),need("requested_activities","gardens")],
                        changes=[dict(action="replace",target=visits[2]["event_uid"],request="Switch to glassblowing"),
                                 dict(action="add",target=None,request="Visit the gardens")],
                        reply="Keep lunch, switch photography to glassblowing and add a garden walk.")
                if visits[2]["starts_at"][11:16]=="14:00":
                    return message(intent="revise",facts={},needs=[],changes=[
                        dict(action="move",target=visits[2]["event_uid"],request="Start at 14:30")],
                        reply="Move the glass demonstration half an hour later.")
                return message(intent="revise",facts={},needs=[need("food_preferences","plant-based dinner")],
                    changes=[dict(action="replace",target=visits[-1]["event_uid"],request="Research a plant-based dinner")],
                    reply="Here’s a new dinner option. Your afternoon stays the same.")
            if not visits:
                if data["active"]:
                    facts=dict(party_size=2,adults=2,children=0)
                    needs=[]
                else:
                    facts=dict(destination="York, United Kingdom",zone="Europe/London",
                        start="2030-06-12",end="2030-06-12",party_size=3,adults=3,children=0,
                        lodging_status="booked",currency="USD",basis="person",
                        activities="70",food="50",lodging="0",overall="120",mode="mixed")
                    needs=[need("interests","printmaking"),need("food_preferences","pancakes")]
                return call("update_trip",**delta(**facts,needs=needs))
            if latest.endswith("?"):
                return message(intent="answer",facts={},needs=[],changes=[],reply="The print studio fits your interest in printmaking.")
            if len(visits)==4:
                return message(intent="revise",facts={},needs=[],changes=[
                    dict(action="move",target=visits[2]["event_uid"],request="Move gallery to 15:00")],
                    reply="Move the gallery to 3 pm.")
            return message(intent="revise",facts={},needs=[need("food_preferences","pancakes","n1_1","once"),
                need("requested_activities","gallery")],changes=[
                dict(action="replace",target=visits[-1]["event_uid"],request="Different dinner"),
                dict(action="add",target=None,request="Add a gallery")],reply="Keep lunch and vary dinner.")
        state = data["state"]
        if state["draft"] and not continuous:
            assert "research" in {t["name"] for t in tools}
            return message(visits=None)
        trip=data["trip"]
        revised=bool(trip["message"])
        move=len(trip["schedule"].get("visits",[]))==4
        sources = {v:k for k,v in state["sources"].items()}
        ids = {v["title"]:k for k,v in state["eligible"].items()}
        order = [0,1,3,4] if revised else [0,1,2]
        labels = ["printmaking","pancakes","pancakes","gallery",""]
        if continuous:
            labels=["pottery","apple pie","apple pie","photography","","glassblowing","gardens","plant-based dinner"]
            if state["draft"]:
                review=state["checks"]["assessment"]
                if len(review["variety"]["n2_0"]["matches"])==1:
                    return message(visits=None)
                assert "Repeated one-time" in str(review["issues"])
                assert "research" in {t["name"] for t in tools}
                if samples[4][0] not in sources:
                    return call("research",query="seasonal dinner alternatives",purpose="followup",language="en",page=0)
            order=[0,1,3,4 if state["draft"] else 2]
            if revised:
                plant=any(n["value"]=="plant-based dinner" for n in trip["needs"].values())
                move=len(trip["schedule"]["visits"])==5
                order=[0,1,5,6,7 if plant else 4]
                if samples[order[-1]][0] not in sources or samples[5][0] not in sources:
                    return call("research",query="plant-based dinner" if plant else "glass studios and gardens",
                                purpose="followup",language="en",page=0)
            elif samples[1][0] not in sources:
                return call("research",query="pie and photography",purpose="activity",language="en",page=0)
        elif samples[3 if revised else 1][0] not in sources:
            return call("research",query="watercolor and dinner" if revised else "pancake cafes",
                        purpose="followup" if revised else "meal",language="en",page=0)
        candidates, visits = [], []
        for i in order:
            title,feature,category,start,meal = samples[i]
            if title in ids:
                visits.append(dict(candidate=ids[title],day="2030-06-12",minutes=60,
                                   start="14:30" if continuous and move and i==5 else "15:00" if move and i==3 else start,meal=meal))
                continue
            sid = sources[title]
            need_id=next((k for k,n in trip["needs"].items() if n["value"]==
                          labels[i]),None)
            candidates.append(dict(category=category,reason="Explore "+feature+" at your own pace.",
                links=[dict(source=sid,need=need_id,feature=feature)] if need_id else [],
                listings=[dict(name=title,source=sid,evidence=f"{title} in {city} features {feature}.",
                    address=None,hours=None,meeting=None,price=None,includes=None,aliases=[])]))
        if candidates:
            return call("submit_candidates",candidates=candidates)
        return message(visits=visits)
    model.structured = request
    app = main._assemble(tmp_path/"offline.sqlite",model,object(),object(),object(),None,offline=(model,{}))
    @app.middleware("http")
    async def isolate(req,next_handler):
        from fastapi.responses import Response
        if req.url.path.startswith("/sample/account"):
            return Response(status_code=403)
        response = await next_handler(req)
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"
        response.headers["Cache-Control"] = "no-store"
        return response
    return app,model


def test_agent_compound_browser_contract(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    app,model = rehearsal(tmp_path,monkeypatch)
    with TestClient(app) as c:
        c.get("/sample/session")
        assert 'data-planner="agent"' in c.get("/").text
        a=c.post("/sample/interview",json=dict(message="Three adults in York, June 12 2030, printmaking and pancakes, booked stay, $120 each.")).json()
        b=c.post("/sample/interview",json=dict(message="Actually just two adults.",draft_id=a["draft_id"])).json()
        assert b["facts"]["party_size"]==2
        r=c.post("/sample/interview/preview",json={"draft_id":b["draft_id"]})
        import json
        trip=json.loads(r.text.strip().splitlines()[-1])
        assert "plan" in trip,trip
        assert trip["plan"]["assessment"]["status"]=="Partial itinerary"
        path="/sample/trips/"+trip["trip_id"]+"/"
        def send(op,key,version=0,**kw):
            res=c.post(path+op,json=dict(request_id=key,expected_version=version,**kw))
            assert res.status_code==200,res.text
            return res.json()
        raw="I don't want every meal to be pancakes. Keep lunch, replace dinner and add a gallery."
        draft=send("draft","one",message=raw)
        assert "token" in draft,draft
        assert model.requests[6][1]["latest"]==raw
        assert len(draft["plan"]["activities"])==4
        assert draft["plan"]["run"]["searches_left"]==6
        assert draft["plan"]["assessment"]["status"]=="Itinerary ready",draft["plan"]["assessment"]
        assert c.get("/sample/saved").json()==[]
        saved=send("save-draft","two",token=draft["token"])
        assert c.get("/sample/saved").json()[0]["plan"]==saved["plan"]
        assert "token" not in send("draft","three",1,message="Why printmaking?")
        moved=send("draft","four",1,message="Move the gallery to 3pm.")
        assert "15:00" in moved["plan"]["activities"][2]["starts_at"]
        assert c.get("/sample/saved").json()[0]["plan"]==saved["plan"]
        send("save-draft","five",1,token=moved["token"])
        assert c.get("/sample/saved").json()[0]["plan"]==moved["plan"]
        assert len(model.searches)==3


def test_review_capacity_and_mixed_batch(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    monkeypatch.setenv("TROTTERS_AGENT_TURNS","3")
    app,model=rehearsal(tmp_path,monkeypatch)
    original=model.structured
    def mixed(*args,**kwargs):
        output=original(*args,**kwargs)
        if output[0].get("name")=="submit_candidates":
            data=json.loads(output[0]["arguments"])
            data["candidates"].insert(0,{"bad":True})
            output[0]["arguments"]=json.dumps(data)
        return output
    model.structured=mixed
    with TestClient(app) as c:
        c.get("/sample/session")
        a=c.post("/sample/interview",json=dict(message="Three adults in York")).json()
        response=c.post("/sample/interview/preview",json=dict(draft_id=a["draft_id"]))
        trip=json.loads(response.text.strip().splitlines()[-1])
        plan=trip["plan"]
        assert len(plan["activities"])==3 and len(model.searches)==2
        assert plan["run"]["first_limit"]=="planning turn limit"
        assert plan["run"]["review"]=="retained_draft"
        assert "Review incomplete" in str(plan["assessment"]["issues"])


def test_duplicate_ids_denied_tool_and_review_research(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    from travel_planner.adapters.evaluation import encode
    app,model=rehearsal(tmp_path,monkeypatch)
    original=model.structured
    del model.structured
    phases=[]
    def responses(body,phase,seconds):
        encode(body)
        assert body["store"] is False
        if phase!="interview":
            assert body["text"]["format"]["strict"]
        assert "check_geography" not in [t["name"] for t in body["tools"]]
        schema=None if phase=="interview" else body["text"]["format"]["schema"]
        output=original(body["input"],schema,phase,seconds,body["tools"])
        if phase=="interview":
            return output
        if phase=="decision":
            assert body["tool_choice"]=="required"
        phases.append(phase)
        if len(phases)==1:
            return output*2
        if len(phases)==2:
            return [dict(output[0],name="check_geography")]
        if len(phases)==3:
            return [dict(type="message",content=[dict(type="output_text",text='{"visits":[]}')])]
        if len(phases)==7:
            return [dict(type="function_call",name="research",call_id="review_1",
                         arguments=json.dumps(dict(query="additional exhibits",language="en",purpose="followup",page=0)))]
        return output
    model.responses=responses
    with TestClient(app) as c:
        c.get("/sample/session")
        a=c.post("/sample/interview",json=dict(message="Three adults in York")).json()
        r=c.post("/sample/interview/preview",json=dict(draft_id=a["draft_id"]))
        trip=json.loads(r.text.strip().splitlines()[-1])
        assert "plan" in trip,trip
        run=trip["plan"]["run"]
        assert run["repairs"]==3 and run["review"]=="confirmed"
        assert run["first_limit"] is None and len(model.searches)==3


def test_continuous_unsaved_and_preflight_variety(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    app, model = rehearsal(tmp_path,monkeypatch,continuous=True)
    with TestClient(app) as client:
        client.get("/sample/session")
        start=client.post("/sample/interview",json=dict(message="Two adults in Bath for a day, interested in pottery.")).json()
        assert not start["ready"] and not model.searches
        review=client.post("/sample/interview",json=dict(draft_id=start["draft_id"],
            message="June 12 2030, also photography and a taste of apple pie. £120 each, stay booked.")).json()
        assert not model.searches and review["facts"]["party_size"]==2
        assert review["facts"]["interests"]==["pottery","photography"]
        assert review["summary"]["compact"] and review["ready"],review
        response=client.post("/sample/interview/preview",json=dict(draft_id=review["draft_id"]))
        trip=json.loads(response.text.strip().splitlines()[-1])
        assert "plan" in trip,trip
        assert len(model.searches)==3
        assert trip["plan"]["run"]["review"]=="accepted"
        assert [a["title"] for a in trip["plan"]["activities"]]==[
            "Meadow Clay Works","Orchard Kitchen","Elm Photo Rooms","Stonebridge Supper Club"]
        path="/sample/trips/"+trip["trip_id"]+"/"
        token=None
        for i,text in enumerate(["Replace photography with glassblowing and add a garden walk.",
                                 "Move glassblowing to 2:30 pm.","What is my afternoon schedule?",
                                 "Research and replace dinner with a plant-based option."]):
            response=client.post(path+"draft",json=dict(request_id=str(i),expected_version=0,token=token,message=text))
            assert response.status_code==200,response.text
            result=response.json()
            assert client.get("/sample/saved").json()==[]
            if i==2:
                assert "token" not in result and "2:30" in result["message"]
                continue
            token=result["token"]
        assert len(model.searches)==5
        accepted=client.post(path+"save-draft",json=dict(request_id="first",expected_version=0,token=token))
        assert accepted.status_code==200,accepted.text
        saved,=client.get("/sample/saved").json()
        assert saved["version"]==1 and saved["plan"]==result["plan"]
        stops=saved["plan"]["activities"]
        assert "14:30" in stops[2]["starts_at"] and stops[3]["title"]=="Juniper Gardens"
        assert stops[-1]["title"]=="The Green Courtyard"
        assert "photography" not in str(saved["plan"]["assessment"])
        assert saved["plan"]["assessment"]["variety"]["n2_0"]["frequency"]=="once"


# Real routes and serialization, synthetic completed replies. No NLP assertions.
def scripted_chat(tmp_path,monkeypatch,replies):
    import json
    from fastapi.testclient import TestClient
    from travel_planner.adapters.evaluation import encode
    app,model=rehearsal(tmp_path,monkeypatch)
    del model.structured
    def respond(body,phase,seconds):
        encode(body)
        assert phase=="interview" and not body["store"] and "text" not in body
        tool,=body["tools"]
        assert tool["name"]=="update_trip" and tool["strict"] and not body["parallel_tool_calls"]
        data=json.loads(body["input"][1]["content"])
        model.requests.append(data)
        reply=replies.pop(0)
        if isinstance(reply,Exception):
            raise reply
        if isinstance(reply,str):
            return [dict(type="message",content=[dict(type="output_text",text=reply)])]
        return [dict(type="function_call",name="update_trip",call_id="update",arguments=json.dumps(reply))]
    model.responses=respond
    client=TestClient(app)
    client.get("/sample/session")
    def send(text,prior=None):
        response=client.post("/sample/interview",json=dict(message=text,draft_id=prior and prior["draft_id"]))
        if response.status_code==503:
            return response
        assert response.status_code==200,response.text
        return response.json()
    return client,model,send


def delta(*,prepare=True,timing=None,needs=None,**facts):
    from travel_planner.contracts import ChatUpdate
    if "start" in facts:
        timing=dict(start=facts.pop("start"),end=facts.pop("end"))
    return ChatUpdate(reply="Review",prepare=prepare,timing=timing,
                      facts=facts,needs=needs or []).model_dump(mode="json")


PARIS="A sample day in Paris for two adults on June 8, 2032. Galleries, local culture and waffles. Hotel booked. About 150 euros each."


def complete_reply():
    result=delta(destination="Paris, France",zone="Europe/Paris",start="2032-06-08",end="2032-06-08",
        adults=2,children=0,group_description="Two travelers",currency="EUR",basis="person",
        overall="150",approximate=True,activities="60",food="90",lodging="0",lodging_status="booked")
    result["needs"]=[dict(field=k,value=v,scope="trip",strength=s,frequency=f,replaces=None,
                          quantity=None,cadence=None) for k,v,s,f in [
        ("interests","small art galleries","wish","general"),("interests","local experiences","wish","ongoing"),
        ("avoid","major tourist crowds","exclude",None),("food_preferences","waffles","wish","once"),
        ("food_preferences","lunch and dinner","required",None)]]
    return result


def test_failed_request_through_confirmation_and_internal_recovery(tmp_path,monkeypatch):
    bad=complete_reply()
    bad["facts"]["activities_per_day"]="as many as possible"
    repair=dict(delta(pace="flexible"),clear=["activities_per_day"])
    replies=[complete_reply(),bad,repair,delta(adults=3,group_description="Three adults")]
    client,model,send=scripted_chat(tmp_path,monkeypatch,replies)
    with client:
        first=send(PARIS)
        assert first["ready"] and len(model.requests)==1 and not model.searches
        card=first["summary"]
        assert card["compact"] and card["total"]=="150" and card["essentials"]["approximate"]
        assert card["essentials"]["start"]=="2032-06-08" and card["essentials"]["party_size"]==2
        for value in ("galleries","local experiences","trying waffles","excluded"):
            assert value in card["description"]
        assert "Avoid major tourist crowds" in card["constraints"]
        assert "Required · lunch and dinner" in card["constraints"]
        fixed=send(PARIS)
        assert fixed["ready"] and fixed["facts"]["pace"]=="flexible"
        assert model.requests[-1]["internal_feedback"][0]["field"]=="facts.activities_per_day"
        assert model.requests[-1]["active"]["facts"]["party_size"]==2
        changed=send("Actually a third adult is joining.",fixed)
        assert changed["facts"]["party_size"]==3 and changed["facts"]["interests"]==first["facts"]["interests"]
        logs=(tmp_path/"agent-tools.jsonl").read_text()
        assert "repaired" in logs and "as many" not in logs and "Paris" not in logs and "150" not in logs


def test_multilingual_group_and_missing_proposal(tmp_path,monkeypatch):
    raw=delta(destination="Quito, Ecuador",zone="America/Guayaquil",start="2030-03-14",end="2030-03-16",
        adults=2,children=1,group_description="Dos adultos y una niña",basis="group",overall="1250.50",
        lodging_status="excluded",hard_limit=True,pace="tranquilo")
    raw["needs"]=[dict(complete_reply()["needs"][0],value="talleres de cerámica",quantity=2)]
    client,model,send=scripted_chat(tmp_path,monkeypatch,[raw,delta(food="450.50",activities="800",lodging="0")])
    with client:
        result=send("Dos adultos y una niña en Quito del 14 al 16 de marzo de 2030. Dos talleres de cerámica, "
                    "ritmo tranquilo. Máximo US$1.250,50 en total, sin alojamiento.")
        assert result["ready"] and result["facts"]["party_size"]==3 and result["facts"]["hard_limit"]
        assert result["facts"]["activities_per_day"] is None and result["facts"]["currency"]=="USD"
        assert result["summary"]["essentials"]["group_description"]=="Dos adultos y una niña"
        assert model.requests[1]["internal_feedback"][0]["field"]=="allocation"


def test_conflict_is_atomic_and_repeat_technical_failure_keeps_other_facts(tmp_path,monkeypatch):
    conflict=delta(party_size=6,adults=3,children=1,pace="slow")
    client,model,send=scripted_chat(tmp_path,monkeypatch,[complete_reply(),conflict,conflict,delta(adults=3,children=1)])
    with client:
        prior=send(PARIS)
        failed=send("Actually four, and a slower pace.",prior)
        assert failed["topic"]=="technical" and not failed["ready"] and "?" not in failed["message"]
        assert model.requests[-1]["active"]["facts"]["party_size"]==2
        corrected=send("Three adults and one child.",failed)
        assert corrected["ready"] and corrected["facts"]["party_size"]==4 and corrected["facts"]["pace"]=="slow"


LONDON="Three visitors exploring London for three days on a modest budget. Include markets, art, landmarks and museums."


def test_london_conversation_without_generation_or_repair(tmp_path,monkeypatch):
    from travel_planner.adapters.model import ModelResponseError
    interests=[dict(field="interests",value=v,strength="wish",frequency="general",
                    replaces=None,scope="trip") for v in ("landmarks","markets","art","museums")]
    first=delta(destination="London, United Kingdom",party_size=3,budget_style="budget-conscious",
                timing=dict(duration_days=3,flexible_dates=False),needs=interests,prepare=False)
    first["reply"]="Do you have dates in mind or somewhere to stay?"
    flexible=delta(prepare=False,timing=dict(flexible_dates=True,duration_days=3),
                   lodging_status="booked",pace="relaxed")
    flexible["reply"]="We can keep the dates open for now. What budget would feel comfortable?"
    corrected=delta(party_size=4,start="2030-06-12",end="2030-06-14",zone="Europe/London",
                    currency="GBP",basis="person",overall="180",food="110",activities="70",lodging="0")
    client,model,send=scripted_chat(tmp_path,monkeypatch,[first,flexible,
        "Yes, I can plan around your interests.",corrected,ModelResponseError("unavailable")])
    with client:
        a=send(LONDON)
        assert a["message"]==first["reply"] and len(model.requests)==1 and not a["ready"]
        assert client.post("/sample/interview/preview",json=dict(draft_id=a["draft_id"])).status_code==422
        b=send("We're flexible, our hotel is covered and we want an easy pace.",a)
        assert b["message"]==flexible["reply"] and not b["ready"]
        c=send("Can we fit those interests in?",b)
        assert c["message"].startswith("Yes") and not c["ready"]
        d=send("Actually four of us. June 12 to 14, 2030. £180 each.",c)
        assert len(model.requests)==4 and not model.searches
        for request in model.requests[1:]:
            active=request["active"]
            assert active["facts"]["party_size"]==3 and len(active["needs"])==4
            assert active["timing"]["duration_days"]==3
            assert not {"start","end"}.intersection(active["facts"])
            assert not request["internal_feedback"]
        assert model.requests[-1]["active"]["timing"]["flexible_dates"]
        assert model.requests[-1]["pending"]["recent"][0]["assistant"]==flexible["reply"]
        assert model.requests[-1]["pending"]["recent"][-1]["traveler"]=="Can we fit those interests in?"
        assert d["ready"] and d["facts"]["party_size"]==4 and d["facts"]["lodging_status"]=="booked"
        assert d["facts"]["pace"]=="relaxed" and d["facts"]["activities_per_day"] is None
        assert d["facts"]["interests"]==[n["value"] for n in interests]
        assert send("Check it again.",d).status_code==503 and len(model.requests)==5


def test_bad_optional_claim_keeps_identity_and_reports_omission(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    app,model=rehearsal(tmp_path,monkeypatch)
    original=model.structured
    def altered(*args,**kwargs):
        result=original(*args,**kwargs)
        if result[0].get("name")=="submit_candidates":
            raw=json.loads(result[0]["arguments"])
            raw["candidates"][0]["listings"][0]["price"]=157
            result[0]["arguments"]=json.dumps(raw)
        return result
    model.structured=altered
    with TestClient(app) as client:
        client.get("/sample/session")
        initial=client.post("/sample/interview",json=dict(message="Three adults in York")).json()
        response=client.post("/sample/interview/preview",json=dict(draft_id=initial["draft_id"]))
        trip=json.loads(response.text.strip().splitlines()[-1])
        assert len(trip["plan"]["activities"])==3
        assert "listings.0.price" in (tmp_path/"agent-tools.jsonl").read_text()


def test_bad_compound_amendment_never_mutates_saved_trip(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    app,model=rehearsal(tmp_path,monkeypatch)
    original=model.structured
    attempts=[]
    def altered(*args,**kwargs):
        result=original(*args,**kwargs)
        if args[2]=="edit":
            item=result[0]["content"][0]
            raw=json.loads(item["text"])
            raw["changes"][1]["target"]="unavailable"
            item["text"]=json.dumps(raw)
            attempts.append(json.loads(args[0][1]["content"]))
        return result
    model.structured=altered
    with TestClient(app) as client:
        client.get("/sample/session")
        initial=client.post("/sample/interview",json=dict(message="Three adults in York")).json()
        response=client.post("/sample/interview/preview",json=dict(draft_id=initial["draft_id"]))
        trip=json.loads(response.text.strip().splitlines()[-1])
        path="/sample/trips/"+trip["trip_id"]+"/"
        saved=client.post(path+"accept",json=dict(request_id="first",expected_version=0))
        assert saved.status_code==200,saved.text
        before=client.get("/sample/saved").json()
        result=client.post(path+"draft",json=dict(request_id="req",expected_version=1,token=None,
            message="Replace dinner and add a gallery.")).json()
        assert "token" not in result and "unchanged" in result["message"]
        assert len(attempts)==2 and attempts[-1]["internal_feedback"][0]["field"]=="changes"
        assert before==client.get("/sample/saved").json()


def test_no_silent_use_of_previous_split_on_conflict(tmp_path,monkeypatch):
    client,model,send=scripted_chat(tmp_path,monkeypatch,[complete_reply(),delta(food="200"),delta(),
        delta(food="100",activities="50",lodging="0")])
    with client:
        initial=send(PARIS)
        blocked=send("Give us more for food.",initial)
        assert not blocked["ready"] and blocked["topic"]=="technical"
        assert model.requests[-1]["active"]["facts"]["food"]=="90"
        repaired=send("Let's put €100 toward food and €50 toward activities.",blocked)
        assert repaired["ready"] and repaired["facts"]["budgets"]["food"]=="100"


def test_plain_chat_and_premature_preparation_stay_open(tmp_path,monkeypatch):
    # A reply can be useful without any tool call. A premature review cannot invent
    # dates or reuse a previous review once the traveler makes the dates flexible.
    opening="Could we do this with a limited budget?"
    question="Of course. Where are you thinking of going?"
    change=delta(prepare=True,timing=dict(duration_days=2,flexible_dates=True))
    change["reply"]="We can keep those dates open."
    client,model,send=scripted_chat(tmp_path,monkeypatch,[question,complete_reply(),change,"Yes."])
    with client:
        first=send(opening)
        assert first["message"]==question and not first["ready"] and not first["summary"]
        ready=send(PARIS,first)
        assert ready["ready"] and model.requests[1]["pending"]["recent"][0]["traveler"]==opening
        discussion=send("Leave our dates open and make it two days.",ready)
        assert discussion["message"]==change["reply"] and not discussion["ready"]
        assert discussion["topic"]=="chat" and len(model.requests)==3
        assert client.post("/sample/interview/preview",json={"draft_id":discussion["draft_id"]}).status_code==422
        send("Can we keep the same interests?",discussion)
        context=model.requests[-1]
        assert "start" not in context["active"]["facts"] and "end" not in context["active"]["facts"]
        assert context["active"]["timing"]["duration_days"]==2 and len(context["active"]["needs"])==5
        assert opening not in str(context) and not model.searches
        logs=(tmp_path/"agent-tools.jsonl").read_text()
        assert opening not in logs and question not in logs and "technical" not in logs
