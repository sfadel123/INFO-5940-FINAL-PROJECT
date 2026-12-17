"""Offline HTTP fixtures. Exercise actual structured decoding, never a live credential."""
import json
import pytest
from test_8091_transport import wire, check_schema
from travel_planner.adapters.interactive import InteractiveGPT, InteractiveSearch
from travel_planner.application.chat_edits import consult_stops


@pytest.mark.parametrize("fresh",[True,False])
def test_production_boolean(tmp_path,monkeypatch,fresh):
    def reply(body):
        assert body["text"]["format"]["name"]=="schedule_edits"
        return json.dumps(encode_fixture(body["text"]["format"]["schema"],dict(resolution=dict(intent="replace",targets=[1],topic="",fresh=fresh))))
    trips,_,_=wire(tmp_path,monkeypatch,adapter=InteractiveGPT,reply=reply)
    result=consult_stops(trips,"Swap the studio",[dict(title="Studio")],resolving=True)
    assert result["fresh"] is fresh and trips.model.budget.totals()["pending"]==0


def encode_fixture(node, data):
    """Construct provider JSON, including explicit unchanged branches for optional fields."""
    if "anyOf" in node:
        if data is None:
            return {"state":"unchanged","value":None}
        return encode_fixture(node["anyOf"][1],{"state":node["anyOf"][1]["properties"]["state"]["enum"][0],"value":data})
    if node.get("type")=="object":
        return {k:encode_fixture(v,data.get(k)) for k,v in node["properties"].items()}
    if node.get("type")=="array":
        return [encode_fixture(node["items"],v) for v in data]
    return data


MESSAGE = ("Two adults visiting Bristol June 10 to June 12, 2030. We want museums and a weaving workshop, "
           "three activities per day. Moderate budget. Our hotel is booked.")
PORT=8187


def rehearsal(tmp_path, monkeypatch, turns=None, outage=None, repair=False):
    from test_coordinated_mvp import Sources
    from travel_planner.main import _assemble
    from travel_planner.geography.locations import PublicPlaces
    import scripts.interactive_gpt as launcher
    from travel_planner.adapters import link_availability
    monkeypatch.setattr("travel_planner.currency.ecb._download",lambda *a:None)
    operations=[]
    def search(query):
        operations.append("search")
        if outage and "day_review" in operations:
            return [dict(title="Blue Bistro",url="https://example.org/blue",
                         content="Blue Bistro serves lunch and dinner with seasonal vegetables.")]
        if "gnocchi di patate" in query and "restaurants" in query: operations.append("dish")
        if "restaurants" in query and "gnocchi" not in query and "dumplings" not in query: operations.append("general")
        assert "unapproved expansion" not in query
        if "textile ateliers" in query: operations.append("expanded")
        if "alternatives names" in query:
            assert "sculpture gallery" in query and "Research and add" not in query
            return [dict(title="Harbor Gallery",url="https://example.org/harbor",
                         content="Harbor Gallery displays local sculpture and regional artwork.")]
        return Sources().search(query)
    def reply(body):
        fmt=body["text"]["format"]
        check_schema(fmt["schema"],fmt["schema"])
        name=fmt["name"]
        operations.append(name)
        if name=="interview_facts":
            data=dict(advisor_note="Please review the trip.",destination="Bristol",zone="Europe/London",start="2030-06-10",end="2030-06-12",
                      party_size=2,party_quote="Two adults",interests=["museums"],food_preferences=[],
                      requested_activities=["weaving workshop"],context=[],budget_style="moderate",
                      lodging_status="booked",lodging_quote="hotel is booked",activities_per_day=3,public_searches=[dict(topic="Weaving Workshop",terms="textile ateliers")])
            if turns is not None:
                data=dict(advisor_note="Please review.",destination="",zone="",interests=[],food_preferences=[],requested_activities=[],
                          party_size=None,party_quote="",public_searches=[]) | turns.pop(0)
        elif name=="live_venues":
            sources=json.loads(body["input"][1]["content"])["sources"]
            data=dict(venues=[dict(source_id=k,venue=v["title"],detail_quote=v["snippet"].split(". ")[0].rstrip(".")+".",
                       estimate_minutes=60) for k,v in sources.items()][:fmt["schema"]["properties"]["venues"]["maxItems"]])
            if repair and len(sources)==1 and next(iter(sources.values()))["title"]=="Harbor Gallery":
                if "repair-venue" not in operations:
                    data["venues"][0]["venue"]="Unsupported Gallery"
                    operations.append("repair-venue")
                else:
                    assert "missing_name_in_source" in json.dumps(body["input"])
        elif name=="day_review":
            data=dict(findings=[],research=["meals"] if outage else [])
        else:
            assert name=="schedule_edits"
            stops=json.loads(body["input"][1]["content"])["stops"]
            request=json.loads(body["input"][1]["content"])["request"]
            data=dict(answer="The gallery is on the working itinerary.",resolution=dict(intent="add",targets=[],topic="sculpture gallery",fresh=True),
                      choices=[dict(index=i,quote="Harbor Gallery displays local sculpture") for i,a in enumerate(stops,1) if a["title"]=="Harbor Gallery"][:1])
            if request=="Swap River Museum and Beacon Museum on day 2.":
                assert [s["stop_in_day"] for s in stops if s["starts_at"].startswith("2030-06-11")][0]==1
                pair=[s["target_id"] for s in stops if s["slot"]=="Experience" and s["starts_at"].startswith("2030-06-11")][:2]
                assert len(pair)==2
                data["resolution"]=dict(intent="swap",targets=pair,topic="",fresh=False,adjustments=[])
            if request=="Which gallery is included?":
                data["resolution"]=dict(intent="other",targets=[],topic="",fresh=False)
            if request=="Remove the first two stops.":
                data["resolution"]=dict(intent="adjust",targets=[],topic="",fresh=False,adjustments=[
                    dict(action="remove",target=i,day="",minute=-1) for i in (1,2)])
                if repair and "feedback" not in json.loads(body["input"][1]["content"])["context"]:
                    data["resolution"]["adjustments"]=[]
                    operations.append("repair-operation")
        return json.dumps(encode_fixture(fmt["schema"],data))
    monkeypatch.setattr(launcher,"ROOT",tmp_path)
    monkeypatch.setattr(link_availability,"fetch_status",lambda *a,**kw:(None,None))
    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED","1")
    trips,_,_=wire(tmp_path,monkeypatch,case=outage or "ok",adapter=InteractiveGPT,reply=reply,search=search)
    model=trips.model
    def places(url,params):
        operations.append("lookup")
        if params["q"].startswith("Loom Studio,"):
            return [dict(name="Loom Studio",display_name="Loom Studio, Bristol",address=dict(city="Bristol"),
                         type="museum",lat="51.45",lon="-2.59")]
        return []
    app=_assemble(tmp_path/"guest.sqlite",model,InteractiveSearch(model),PublicPlaces(fetch=places),None,None)
    return launcher.protect(app,port=PORT),model,operations


@pytest.mark.parametrize("repair",[False,True])
def test_guest_journey(tmp_path,monkeypatch,repair):
    from fastapi.testclient import TestClient
    app,model,ops=rehearsal(tmp_path,monkeypatch,repair=repair)
    events=[]
    record=model.record_validation
    def capture(**event):
        record(**event)
        events.append(event)
    monkeypatch.setattr(model,"record_validation",capture)
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        page=client.get("/").text
        assert 'data-planner="coordinated"' in page
        assert "Live Tavily research" not in page and "Maps automatically check" not in page
        client.get("/sample/session")
        intake=client.post("/sample/interview",json={"message":MESSAGE}).json()
        assert intake.get("ready"),intake
        stream=client.post("/sample/interview/preview",json={"draft_id":intake["draft_id"]})
        result=json.loads(stream.text.splitlines()[-1])
        assert result.get("plan"),result
        path="/sample/trips/"+result["trip_id"]
        assert not result["plan"]["unmatched_requests"]
        assert "expanded" in ops
        final=result["plan"]["day_review"]["final_schedule"]
        assert final["duplicates"]==final["missing_requests"]==final["empty_days"]==0
        with monkeypatch.context() as timing:
            timing.setattr("time.sleep",lambda _:None)
            geo=client.post(path+"/geography",json=dict(request_id="map",expected_version=0,page=0)).json()
            assert geo["resolved"]==1 and geo["weather"]==[] and "lookup" in ops
        before=ops.count("search")
        swap=client.post(path+"/draft",json=dict(message="Swap River Museum and Beacon Museum on day 2.",
                         request_id="exchange",expected_version=0)).json()
        assert "plan" in swap,swap
        initial=result["plan"]["activities"]
        expected=[a["event_uid"] for a in initial]
        i,j=[i for i,a in enumerate(initial) if a["slot"]=="Experience" and a["starts_at"].startswith("2030-06-11")][:2]
        expected[i],expected[j]=expected[j],expected[i]
        assert [a["event_uid"] for a in swap["plan"]["activities"]]==expected
        assert ops.count("search")==before
        draft=client.post(path+"/draft",json=dict(message="Research and add a sculpture gallery.",
                    request_id="fresh",expected_version=0)).json()
        stages={e["stage"]:e for e in events}
        nominations=stages["nomination_filter"]["nominations"]
        assert nominations and [v["index"] for v in nominations]==list(range(len(nominations)))
        assert any(c["result"]=="scheduled" for c in stages["initial_schedule"]["choices"])
        final=stages["final_schedule"]["ranks"]
        assert len(final)==len(result["plan"]["activities"])
        assert set(final)<=set(stages["nomination_filter"]["eligible_ranks"])
        assert stages["edit_intent"]["action"]=="add" and stages["edit_proposed"]
        assert "Harbor Gallery" not in json.dumps(events) and MESSAGE not in json.dumps(events)
        assert "plan" in draft,draft
        assert ops.count("search")==before+1
        assert any(a["title"]=="Harbor Gallery" for a in draft["plan"]["activities"])
        saved=client.post(path+"/save-draft",json=dict(token=draft["token"],expected_version=0,request_id="save"))
        assert saved.is_success and saved.json()["version"]==1
        assert "Harbor Gallery" in client.get("/sample/saved").text
        edit=dict(message="Remove the first two stops.",request_id="compound",expected_version=1)
        changed=client.post(path+"/draft",json=edit).json()
        assert ops.count("repair-operation")==ops.count("repair-venue")==int(repair)
        assert len(changed["plan"]["activities"])==len(draft["plan"]["activities"])-2
        question=dict(message="Which gallery is included?",request_id="question",expected_version=1,token=changed["token"])
        assert "gallery" in client.post(path+"/draft",json=question).json()["message"]
        assert client.post(path+"/draft",json=dict(edit,request_id="stale",expected_version=0)).status_code==409
        assert {"search","live_venues","day_review","schedule_edits","interview_facts"}<=set(ops)
        assert model.budget.totals()["pending"]==0


@pytest.mark.parametrize("bad", [0,1,"false",None])
def test_malformed_boolean_keeps_settlement_private(tmp_path,monkeypatch,bad):
    from travel_planner.adapters.model import ModelResponseError
    def reply(body):
        return json.dumps(encode_fixture(body["text"]["format"]["schema"],dict(resolution=dict(intent="replace",targets=[1],topic="",fresh=bad))))
    trips,_,events=wire(tmp_path,monkeypatch,adapter=InteractiveGPT,reply=reply)
    with pytest.raises(ModelResponseError) as error:
        consult_stops(trips,"PRIVATE",[dict(title="Studio")],resolving=True)
    assert "PRIVATE" not in str(events)
    assert "structured_output" not in error.value.safe_detail
    assert events[-1]["hold"]=="settled" and trips.model.budget.totals()["pending"]==0


def test_repetition_review_preserves_a_requested_visit(tmp_path,monkeypatch):
    from test_coordinated_mvp import trip,SampleTrips
    from travel_planner.application.day_review import review
    prefs=SampleTrips._preferences(trip())
    def reply(body):
        return json.dumps(dict(findings=[dict(index=i,issue="repetition",action="replace") for i in (0,1)]))
    trips,_,_=wire(tmp_path,monkeypatch,adapter=InteractiveGPT,reply=reply)
    labels=["Central Exchange","Exchange Hall"]
    sources={name:dict(title=name,snippet="Local craft stalls") for name in labels}
    rows=[dict(source_id=name,title=name,starts_at="2030-01-03T10:00",ends_at="2030-01-03T11:00",
               slot="Experience",category="activities",matched_requests=["local markets"],replaces=[],
               price_quote=None,characteristics=dict(subtype="visit",intensity="low",meal=False)) for name in labels]
    _,edits=review(trips.model,prefs,rows,sources,20,requests=["local markets"])
    assert list(edits.values())==["replace"]


def test_aliases_without_conflating_branches():
    from travel_planner.application.venue_record import same
    a=dict(title="Casa Verde",category="food",venue_address="R. das Flores 34, 1000-000 City")
    b=dict(a,title="Casa Verde, Riverside",venue_address="Rua das Flores 34, City")
    assert same(a,b) and not same(a,dict(b,venue_address="Rua das Flores 35, City"))
    assert same(dict(title="Riverside Exchange Port (Mercado Central)",category="activities"),
                dict(title="Mercado Central - Riverside Exchange",category="activities"))


def test_attributed_class_needs_no_price():
    from test_coordinated_mvp import trip,SampleTrips
    from travel_planner.application.day_plan import candidates_from
    source=dict(title="River Cooking Class",snippet="River Cooking Class. Operated by River Collective. Learn to cook.",
                url="https://example.org/class")
    rows=candidates_from([dict(source_id="request-1",venue=source["title"])],{"request-1":source},[],
                         SampleTrips._preferences(trip()),["take a cooking class"],verify_headings=True,nominated_only=True)
    assert len(rows)==1 and rows[0]["matched_requests"]==["take a cooking class"]
    assert not rows[0]["price_quote"] and not rows[0].get("offers")


if __name__ == "__main__":
    # Standalone demonstration only. Never expose a fixture switch to the application.
    import sys
    import tempfile
    from pathlib import Path
    import uvicorn
    from fastapi.responses import HTMLResponse

    def offline(event,args):
        if event in ("socket.connect","socket.getaddrinfo","subprocess.Popen"):
            raise RuntimeError("Offline rehearsal blocked external access")

    sys.addaudithook(offline)
    with tempfile.TemporaryDirectory() as directory, pytest.MonkeyPatch.context() as patch:
        app,model,ops=rehearsal(Path(directory),patch)

        @app.middleware("http")
        async def separate_guest(request,call_next):
            # Port numbers do not isolate cookies on the same loopback host.
            fixture=request.cookies.get("trotters_fixture")
            request.scope["headers"]=[(k,v) for k,v in request.scope["headers"] if k!=b"cookie"]
            if fixture and fixture.isascii() and fixture.replace("-","").replace("_","").isalnum():
                request.scope["headers"].append((b"cookie",b"trotters_gpt="+fixture.encode()))
            response=await call_next(request)
            if "set-cookie" in response.headers:
                response.headers["set-cookie"]=response.headers["set-cookie"].replace("trotters_gpt=","trotters_fixture=")
            if request.url.path=="/":
                content=b"".join([part async for part in response.body_iterator])
                return HTMLResponse(content.replace(b"<main",b"<p>OFFLINE SIMULATION</p><main",1),
                    headers={"Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"})
            return response

        print("Offline demonstration only. Use http://127.0.0.1:8187/ with this fixture:",MESSAGE)
        uvicorn.run(app,host="127.0.0.1",port=PORT,access_log=False,log_level="warning")

def test_hosted_multi_turn_decisions(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    turns=[dict(destination="Ghent",zone="Europe/Brussels",duration_days=3,interests=["art"],
                party_description="friends",advisor_note="What date should I use?"),
           dict(start="2030-04-12",advisor_note="How many including you?"),
           dict(party_size=3,party_quote="2 other friends",currency="EUR",
                limits=[dict(category="overall",amount="420",basis="group",daily=True,strict=True)]),
           dict(ambiguity="Which group size should I use?"),
           dict(party_size=4,party_quote="four of us",remove=["art"],interests=["gardens"])]
    app,model,ops=rehearsal(tmp_path,monkeypatch,turns)
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        client.get("/sample/session")
        draft={}
        def say(message):
            response=client.post("/sample/interview",json=dict(message=message,draft_id=draft.get("draft_id")))
            assert response.is_success,response.text
            draft.update(response.json())
            return draft["facts"]
        assert "start" not in say("Ghent for 3 days with friends. We like art.")
        assert say("April 12 2030")["end"]=="2030-04-14"
        facts=say("I have 2 other friends coming. Maximum EUR 420 daily for all of us.")
        assert facts["party_size"]==3 and facts["daily_limits"]["overall"]=="140"
        assert draft["ready"]
        say("Actually three or four of us.")
        assert not draft["ready"]
        facts=say("Four of us. Gardens instead of art.")
        assert facts["interests"]==["gardens"] and facts["daily_limits"]["overall"]=="105"
        assert draft["ready"] and "search" not in ops


def test_addition_rejects_invented_evidence(tmp_path,monkeypatch):
    def reply(body):
        return json.dumps(dict(choices=[dict(index=1,quote="Offers a pottery lesson")]))
    trips,_,_=wire(tmp_path,monkeypatch,adapter=InteractiveGPT,reply=reply)
    assert consult_stops(trips,"Add a pottery lesson",[dict(title="Ceramics Collection",
        venue_detail="Ceramics Collection displays historical earthenware.")],
        selecting=True,context=dict(addition=True))==[]


def test_question_preserves_decisions_and_private_trace(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    turns=[dict(destination="Brno",zone="Europe/Prague",start="2031-11-06",duration_days=3,
                intent="ask",party_size=3,interests=["gardens"],budget_style="moderate",
                advisor_note="Yes, there is time for a relaxed visit."),
           dict(intent="agree",advisor_note="Here is your summary.",requested_activities=["Gardens"])]
    app,model,_=rehearsal(tmp_path,monkeypatch,turns)
    events=[]
    record=model.record_validation
    def capture(**event):
        record(**event)
        events.append(event)
    model.record_validation=capture
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        client.get("/sample/session")
        first=client.post("/sample/interview",json={"message":"PRIVATE Brno for three days. Enough time?"}).json()
        assert first["facts"]["end"]=="2031-11-08" and first["ready"]
        assert first["summary"]["note"].startswith("Yes,")
        event=events[-1]
        assert event["derived_end"] and event["origin"]=="summary_with_note" and not event["rejected"]
        assert all(x not in str(event) for x in ("PRIVATE","Brno","2031","gardens","relaxed"))
        second=client.post("/sample/interview",json=dict(message="Review",draft_id=first["draft_id"])).json()
        assert second["ready"] and second["facts"]["party_size"]==3
        assert second["summary"]["note"]=="Here is your summary."
        assert "Interests" not in dict(second["summary"]["rows"])
        assert second["facts"]["interests"]==["gardens"]


def test_invalid_calendar_field_does_not_erase_independent_decisions(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    turns=[dict(destination="Utrecht",zone="Europe/Amsterdam",start="2030-02-30",duration_days=4,
                intent="inform",party_size=3,interests=["canals"],budget_style="moderate",
                advisor_note="Which date works instead?")]
    app,model,_=rehearsal(tmp_path,monkeypatch,turns)
    record=model.record_validation
    seen=[]
    def trace(**event):
        record(**event)
        seen.append(event)
    model.record_validation=trace
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        client.get("/sample/session")
        r=client.post("/sample/interview",json={"message":"fixture"}).json()
        assert not r["ready"] and "start" not in r["facts"] and r["facts"]["party_size"]==3
        assert r["message"].startswith("Which date works instead?")
        event=seen[-1]
        assert set(event["rejected"])=={"start"} and "duration_days" in event["after"]
        assert "2030" not in str(event) and "Utrecht" not in str(event)


def test_repeated_destination_does_not_retract_searches():
    from travel_planner.application.advisor import coordinated_merge
    state={}
    q=dict(topic="ceramics",terms="pottery ateliers")
    facts,_=coordinated_merge({},dict(destination="Delft",interests=["ceramics"],public_searches=[q]),state,[])
    facts,_=coordinated_merge(facts,dict(destination="Delft",intent="ask",public_searches=[]),state,[])
    assert state["public_searches"]==[q]
    coordinated_merge(facts,dict(remove=["ceramics"]),state,[])
    assert not state["public_searches"]
    state["public_searches"]=[q]
    coordinated_merge(facts,dict(destination="Leiden"),state,[])
    assert not state["public_searches"]


def test_confirmed_dish_expansion_is_separate_from_general_dining(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    turns=[dict(destination="Bristol",zone="Europe/London",start="2030-06-10",end="2030-06-12",
                party_size=2,party_quote="Two adults",interests=["museums"],food_preferences=["potato dumplings"],
                requested_activities=["weaving workshop"],budget_style="moderate",public_searches=[
                    dict(topic="Bristol potato dumplings",terms="gnocchi di patate"),
                    dict(topic="not confirmed",terms="unapproved expansion")])]
    app,_,ops=rehearsal(tmp_path,monkeypatch,turns)
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        client.get("/sample/session")
        intake=client.post("/sample/interview",json={"message":MESSAGE+" Try potato dumplings."}).json()
        assert intake.get("ready"),intake
        stream=client.post("/sample/interview/preview",json={"draft_id":intake["draft_id"]})
        assert json.loads(stream.text.splitlines()[-1]).get("plan")
        assert "dish" in ops and "general" in ops


@pytest.mark.parametrize("point",["initial","review","supplement"])
def test_provider_interruption_does_not_retry_or_lose_valid_schedule(tmp_path,monkeypatch,point):
    from fastapi.testclient import TestClient
    calls=[]
    def outage(body):
        name=body["text"]["format"]["name"]
        assert "outage" not in calls
        fail=(point=="initial" and name=="live_venues" or
              point=="review" and name=="day_review" or
              point=="supplement" and name=="live_venues" and "day_review" in calls)
        calls.append("outage" if fail else name)
        return fail
    app,model,ops=rehearsal(tmp_path,monkeypatch,outage=outage)
    origin=f"http://127.0.0.1:{PORT}"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        client.get("/sample/session")
        intake=client.post("/sample/interview",json={"message":MESSAGE}).json()
        stream=client.post("/sample/interview/preview",json={"draft_id":intake["draft_id"]})
        result=json.loads(stream.text.splitlines()[-1])
        assert calls[-1]=="outage",calls
        assert model.budget.totals()["pending"]==1
        assert "PRIVATE" not in stream.text and "Reservation status" not in stream.text
        if point=="initial":
            assert result["type"]=="error" and "temporarily unavailable" in result["message"]
        else:
            assert result["type"]=="result",result.get("message")
            assert result["plan"]["activities"] and result["plan"]["day_review"]["interrupted"]
            assert "paused" in result["plan"]["research_notice"]


def test_admission_and_scoped_dining():
    from test_coordinated_mvp import trip,SampleTrips
    from travel_planner.application.day_plan import candidates_from
    prefs=SampleTrips._preferences(dict(trip(),destination="Bristol",food_preferences=["potato dumplings","lentils"]))
    sources={
        "culture-1":dict(title="River Museum Entry Tickets",snippet="River Museum Entry Tickets. Visit the permanent collection.",url="https://example.org/tickets"),
        "culture-2":dict(title="River Museum",snippet="River Museum displays paintings.",url="https://example.org/museum"),
        "meal-3":dict(title="Blue Finch, Bristol | Guide",snippet="# Blue Finch\n## Bristol\nBlue Finch restaurant serves potato dumplings for lunch.\n## Other Pub\nOther Pub serves lentils.",url="https://example.org/finch")}
    entries=[dict(source_id=k,venue=s["title"].split(",")[0]) for k,s in sources.items()]
    rows=candidates_from(entries,sources,[],prefs,[],verify_headings=True,nominated_only=True)
    assert sorted(r["title"] for r in rows)==["Blue Finch","River Museum"]
    assert next(r for r in rows if r["category"]=="food")["food_matches"]==["potato dumplings"]
