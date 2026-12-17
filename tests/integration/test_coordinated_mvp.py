"""Offline coordination checks. No provider or live venue evidence."""
import json
from datetime import date, timedelta
from fastapi.testclient import TestClient

from travel_planner.application.advisor import agent_preferences
from travel_planner.application.day_plan import candidates_from
from travel_planner.application.day_review import acceptable_repair
from travel_planner.coordinator import SampleTrips
from travel_planner.main import create_demo


def trip():
    day = date.today()+timedelta(days=40)
    return dict(destination="Bristol",zone="Europe/London",start=str(day),end=str(day+timedelta(days=2)),
                party_size=2,interests=["museums"],requested_activities=["take a weaving workshop"],
                lodging_booked=True,budget_style="moderate",use_live_sources=True)


def test_overlapping_spans_and_retraction():
    facts = {}
    agent_preferences(facts,dict(requested_activities=["take a weaving workshop"],
                                interests=["weaving workshop","gardens"],
                                food_preferences=["weaving workshop","affordable local restaurants","dumplings"]),
                      "Take a weaving workshop, gardens, affordable local restaurants and dumplings.",{})
    assert facts["food_preferences"] == ["dumplings"] and facts["interests"] == ["gardens"]
    agent_preferences(facts,dict(remove=["weaving workshop"], requested_activities=["printmaking class"]),
                      "Replace the weaving workshop with a printmaking class.",{})
    assert facts["requested_activities"] == ["printmaking class"] and facts["interests"] == ["gardens"]


def test_listing_fragments_and_branches():
    sources = {f"meal-{i}":dict(title=title,snippet=body,url=f"https://example.org/{i}")
               for i,(title,body) in enumerate([
                   ("Bistro Alder","Bistro Alder in Bristol serves lunch and dinner."),
                   ("Bistro Alder At The Quay Reservation | Bristol","Bistro Alder At The Quay Reservation serves lunch in Bristol."),
                   ("Bistro Alder - Bristol - Restaurant Reviews","Bistro Alder serves dinner in Bristol."),
                   ("Bistro Birch (East)","Address: 13 Maple Road\nBistro Birch (East) serves lunch."),
                   ("Bistro Birch (West)","Address: 11 Grove Road\nBistro Birch (West) serves dinner.")])}
    entries = [dict(source_id="meal-"+str(i),venue=n) for i,n in enumerate(
        ["Bistro Alder","Bistro Alder At The","Restaurant Reviews","Bistro Birch (East)","Bistro Birch (West)"])]
    pool = candidates_from(entries,sources,[],SampleTrips._preferences(trip()),[],verify_headings=True)
    assert sorted(a["title"] for a in pool)==["Bistro Alder","Bistro Birch (East)","Bistro Birch (West)"]


class Sources:
    def search(self,query,**kw):
        meals = "restaurant" in query or "dinner venues" in query
        labels = ["Bistro "+word for word in "Alder Birch Cedar Elm Oak Pine Willow Hazel".split()] if meals else [
            "Loom Studio","River Museum","Canal Gallery","Beacon Museum","Meadow Garden","Stone Gallery","Hill Museum"]
        if meals and ("dinner venues" in query or "opening hours" not in query):
            labels=labels[4:]
        def body(n):
            if n=="Loom Studio":
                return "Loom Studio offers a weaving workshop. Duration: 2 hours. Operated by Loom Studio."
            return n+(" serves lunch and dinner with seasonal vegetables." if meals else
                      " exhibits original handmade textiles and drawings from regional artists.")
        return [dict(title=n,content=body(n),url="https://example.org/"+n.replace(" ","-")) for n in labels]


class Reviewer:
    current_intake = supports_review = True
    def generate(self,messages,schema_name,**kw):
        data=json.loads(messages[1]["content"])
        if schema_name=="live_venues":
            return dict(venues=[dict(source_id=k,venue=v["title"],detail_quote=v["snippet"])
                                for k,v in data["sources"].items()])
        assert schema_name=="day_review"
        if "research_options" not in data:
            return dict(findings=[])
        assert data["requests"] and data["stops"]
        meals=[a for a in data["stops"] if a[4] in ("Lunch","Dinner")]
        self.replace=meals[-1][3]
        return dict(findings=[dict(index=meals[-1][0],issue="diversity",action="replace")])


def test_review_reschedules_meal_and_keeps_request(tmp_path,monkeypatch):
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    model=Reviewer()
    with TestClient(create_demo(tmp_path/"demo.sqlite",model=model,search=Sources())) as client:
        client.get("/sample/session")
        out=client.post("/sample/trips/stream",json=trip())
        result=json.loads(out.text.splitlines()[-1])
        assert result["type"]=="result",result
        plan=result["plan"]
        assert len([a for a in plan["activities"] if a["matched_requests"]])==1
        assert len({a["title"] for a in plan["activities"] if a["category"]=="food"}) == 6, plan["day_review"]
        assert model.replace not in [a["title"] for a in plan["activities"]]
        assert plan["day_review"]["rescheduled"]
        fixed=dict(plan["activities"][0],locked=True)
        assert not acceptable_repair(SampleTrips._preferences(trip()),[fixed],[],set())


def test_missing_request_is_researched_before_presentation(tmp_path,monkeypatch):
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    class Delayed(Sources):
        def search(self,query,**kw):
            rows = super().search(query,**kw)
            if "alternative bookable" in query:
                self.followup=True
                return rows[:1]
            return rows[1:] if rows[0]["title"]=="Loom Studio" else rows
    sources=Delayed()
    with TestClient(create_demo(tmp_path/"trial.sqlite",model=Reviewer(),search=sources)) as client:
        client.get("/sample/session")
        out=client.post("/sample/trips/stream",json=trip())
        result=json.loads(out.text.splitlines()[-1])
        assert result["type"]=="result",result
        assert sources.followup and result["plan"]["unmatched_requests"]==[]
        assert sum(a["title"]=="Loom Studio" for a in result["plan"]["activities"])==1


def test_public_lookup_pages_cover_all_and_stop_on_outage(monkeypatch):
    from travel_planner.geography.preview import geography
    from travel_planner.geography.locations import PublicPlaces
    monkeypatch.setattr("time.sleep", lambda _: None)
    calls = []
    def empty(url, params):
        calls.append(params["q"])
        return []
    places = PublicPlaces(fetch=empty)
    details = trip()
    plan = dict(activities=[dict(title=f"Studio {n}", source_url=f"https://example.org/{n}",
                                 starts_at=details["start"]+"T12:00", ends_at=details["start"]+"T13:00")
                            for n in range(15)])
    for page in range(4):
        result = geography(plan,details,places,None,page)
        assert result["pages"] == 4 and not result["interrupted"]
        assert not result["places"] and not result["retry_pages"]
    assert len(calls)==16 and len(set(calls))==16  # includes city fallback
    geography(plan,details,places,None)
    assert len(calls)==16
    outage = PublicPlaces(fetch=lambda url, params: calls.append(params["q"]))
    result = geography(plan,details,outage,None)
    assert result["interrupted"] and len(calls)==17 and result["checked"]==0  # outage during city resolution


def test_pricing_eligibility_and_unconverted_evidence():
    from travel_planner.currency.offers import offers, scope_price, applicable, price_record
    prefs=SampleTrips._preferences(trip())
    url="https://example.org/admission"
    def scoped(body, quote=None):
        row=dict(source_url=url,price_quote=quote,offers=offers(body,url,prefs.zone,"activities"))
        scope_price(row,body,prefs)
        return row
    for body,quote in [("Free admission for members","Free admission"),
                       ("Students only EUR 8 per person","EUR 8 per person"),
                       ("2019 admission EUR 8 per person","EUR 8 per person"),
                       ("Free cancellation",None)]:
        row=scoped(body,quote)
        assert not row["price_quote"] and applicable(row) is None
    assert applicable(scoped("Free admission."))["kind"]=="free"
    row=scoped(f"{prefs.start.year} General admission EUR 12")
    assert applicable(row)["unit"]=="person"
    price_record(row,{},None,"USD",None)
    assert "converted" not in row["offers"][0]
    assert applicable(scoped("EUR 50 per group"))["unit"]=="group"


def test_sourced_duration_and_scoped_description():
    from travel_planner.application.timing import typical_minutes
    from travel_planner.application.stop_info import describe
    row=dict(title="Thread Hall",source_id="request-1",fit_interest="textiles",estimate_minutes=95,
             characteristics={"subtype":"visit"},venue_detail="Thread Hall displays antique looms.")
    sources={"request-1":dict(title=row["title"],snippet=row["venue_detail"],url="https://example.org/hall")}
    assert typical_minutes(row,None,False)==95
    assert typical_minutes(dict(row,stated_minutes=135),None,False)==135
    desc=describe(row,"Bristol",sources)["description"]
    assert "antique looms" in desc and "textiles" in desc
    row["venue_detail"]="An unsupported claim about ancient murals."
    assert "ancient murals" not in describe(row,"Bristol",sources)["description"]


def test_review_keeps_all_days_and_more_than_two_meal_repairs():
    from travel_planner.application.day_review import review
    from travel_planner.adapters.model_schema import closed,validate
    prefs=SampleTrips._preferences(trip())
    rows=[]
    sources={}
    for n in range(42):
        day=prefs.start+timedelta(days=n//2)
        name=f"Dining Room {n}"
        sources[str(n)]=dict(title=name,snippet=name+" serves dinner.")
        rows.append(dict(title=name,source_id=str(n),starts_at=f"{day}T12:00",ends_at=f"{day}T13:00",
                         category="food",slot="Lunch",replaces=[],matched_requests=[],price_quote=None,
                         venue_detail="é"*180, characteristics=dict(subtype="restaurant",intensity="low",meal=True)))
    class ReadAll:
        def generate(self,messages,schema_name,**kw):
            payload=json.loads(messages[1]["content"])
            assert len(payload["stops"])==len(rows) and payload["missing"]==["workshop"]
            assert payload["alternatives"][0][0]==len(rows)
            reply=dict(findings=[dict(index=n,issue="repetition",action="replace") for n in (1,7,41)]
                       + [dict(index=len(rows),issue="missing request",action="prefer")])
            validate(closed(kw["schema"]),reply)
            return reply
    replacement=dict(title="Studio",source_id="s",category="activities",matched_requests=["workshop"])
    report, edits=review(ReadAll(),prefs,rows,sources,20,requests=["workshop"],choices=[replacement])
    assert report["status"]=="reviewed" and list(edits.values())==["replace"]*3+["prefer"]


def test_nominations_control_eligibility_and_scoped_location():
    prefs=SampleTrips._preferences(dict(trip(),destination="Riverton"))
    sources={
        "culture-1":dict(title="Copper Tower Riverton 2030: Tickets and hours",
                         snippet="# Copper Tower Riverton: Visiting hours\nOther Museum\nEntry EUR 80"),
        "meal-2":dict(title="Bistro Elm, Hilltown - Menu",
                      snippet="# Bistro Elm\n## About Bistro Elm\nBistro Elm serves lunch at Riverton Road, 7, 33002 Hilltown, North County."),
        "source-3":dict(title="Pine Museum",snippet="Pine Museum displays historic textiles at 27 Pine Road in Riverton."),
        "source-4":dict(title="Elm Museum",snippet="Elm Museum displays antique tools and maps in Riverton.")
    }
    for key,s in sources.items():
        s["url"]="https://example.org/"+key
    def pick(entries):
        return candidates_from(entries,sources,[],prefs,[],nominated_only=True,verify_headings=True)
    assert not pick([])
    assert not pick([dict(source_id="meal-2",venue=n) for n in ["About Bistro Elm","Bistro Elm"]])
    tower,=pick([dict(source_id="culture-1",venue="Copper Tower")])
    assert not tower["price_quote"] and not tower["hours_quote"]
    pine,=pick([dict(source_id="source-3",venue="Pine Museum",public_address="27 Pine Road")])
    assert pine["venue_address"]=="27 Pine Road"
    other,=pick([dict(source_id="source-4",venue="Elm Museum",public_address="27 Pine Road")])
    assert not other.get("venue_address")


def test_review_directs_activity_search_despite_fulfilled_request(tmp_path,monkeypatch):
    from travel_planner.adapters.model_schema import closed,validate
    import sqlite3
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    from travel_planner.application import day_review
    original_check = day_review.acceptable_repair
    checks = []
    def reject_batch(prefs, before, after, invalid):
        checks.append(len(after))
        return len(checks)>1 and original_check(prefs,before,after,invalid)
    monkeypatch.setattr(day_review,"acceptable_repair",reject_batch)
    class Research(Sources):
        queries=[]
        def search(self,query,**kw):
            self.queries.append(query)
            if "distinct cultural venue" in query:
                return [dict(title=name,content=name+" displays historic photographs and regional artifacts.",
                             url=f"https://example.org/site/{i}") for i,name in enumerate(
                            ("Canal Museum","Oak Museum","Stone Gallery","Flax Museum","River Gallery"))]
            if "restaurant" in query or "dinner venues" in query:
                return super().search(query,**kw)
            return [super().search(query,**kw)[0],dict(title="Unselected Museum",
                    content="# Unselected Museum\nUnselected Museum displays historic relics.",url="https://example.org/skip")]
    class Selection(Reviewer):
        def generate(self,messages,schema_name,**kw):
            data=json.loads(messages[1]["content"])
            if schema_name=="live_venues":
                reply=super().generate(messages,schema_name,**kw)
                reply["venues"]=[v for v in reply["venues"] if v["venue"]!="Unselected Museum"]
                return reply
            assert schema_name=="day_review"
            if "research_options" not in data:
                return dict(findings=[dict(index=n,issue="duration",action="shorter") for n in range(len(data["stops"]))])
            assert not data["missing"] and 0 in data["daily_visits_excluding_meals"].values()
            assert data["research_options"]["interest-1"]=="photography"
            reply=dict(findings=[],research=["interest-1"])
            validate(closed(kw["schema"]),reply)
            return reply
    search=Research()
    path=tmp_path/"directed.sqlite"
    with TestClient(create_demo(path,model=Selection(),search=search)) as client:
        client.get("/sample/session")
        data=dict(trip(),interests=["museums","photography"],destination="Norwich")
        res=client.post("/sample/trips/stream",json=data)
        result=json.loads(res.text.splitlines()[-1])
        assert result["type"]=="result",result
        plan=result["plan"]
        review=plan["day_review"]
        assert len(checks)>=4 and review["final_check"]["deferred_count"]==0
        assert review["searched"][0]=="interest-1" and review["rescheduled"]
        assert min(review["after_visits"].values())>=1
        assert any("Norwich photography distinct" in q for q in search.queries)
        assert len(search.queries)==len(set(search.queries))<=40
        assert plan["research_stats"]["search_ceiling"]==40
        assert not plan["unmatched_requests"]
        url="/sample/trips/"+result["trip_id"]
        assert client.post(url+"/accept",json=dict(request_id="save",expected_version=0)).is_success
        with sqlite3.connect(path) as db:
            saved=json.loads(db.execute("select preferences_json from trips").fetchone()[0])
        assert saved["nominations"] and all(v["venue"]!="Unselected Museum" for v in saved["nominations"])
        reply=client.post(url+"/chat-preview",json=dict(request_id="add",expected_version=1,
                          message="Add Unselected Museum on day 1")).json()
        assert "plan" not in reply


def test_address_retry_after_name_miss_and_localized_city(monkeypatch):
    from travel_planner.geography.preview import geography
    from travel_planner.geography.locations import PublicPlaces
    monkeypatch.setattr("time.sleep",lambda _: None)
    calls=[]
    def fetch(url,params):
        q=params["q"]
        calls.append(q)
        if q=="Vienna":
            return [dict(name="Wien",type="city",display_name="Wien, Austria",
                         namedetails={"name:en":"Vienna"},lat="48.2",lon="16.4")]
        if q.startswith("Oak Road 22,"):
            return [dict(name="House",display_name="House, Wien",lat="48",lon=str(n),
                         address=dict(city="Wien",road="Oak Road",house_number=str(n))) for n in (2,22)]
        return []
    details=dict(trip(),destination="Vienna")
    plan=dict(activities=[dict(title="Art Space",venue_address="Oak Road 22, Wien",
                    source_url="https://example.org/art",starts_at=details["start"]+"T12:00",
                    ends_at=details["start"]+"T13:00")])
    places=PublicPlaces(fetch)
    from types import SimpleNamespace
    forecasts=SimpleNamespace(get=lambda *_: [])
    first=geography(plan,details,places,forecasts)
    assert not first["places"] and first["retry_pages"]==[1]
    result=geography(plan,details,places,forecasts,2)
    assert result["places"][0]["precision"]=="address" and result["places"][0]["longitude"]==22
    assert len(calls)==3


def test_ticket_estimate_never_confirms_eligibility():
    from decimal import Decimal
    from travel_planner.application.outlook import outlook
    from travel_planner.currency.offers import applicable
    prefs=SampleTrips._preferences(trip())
    url="https://example.org/tickets"
    adult=dict(source=url,unit="adult",low="12",high="12",currency="USD",kind="published",evidence="Adults $12")
    child=dict(adult,unit="child",low="4",high="4",evidence="Children $4")
    row=dict(source_url=url,category="activities",offers=[adult,child])
    assert outlook(prefs,[row],{}, {},Decimal(1),None)["USD"]["total"]["party"]==["24.00"]*2
    assert "adult" in row["planning_price"]["kind"] and applicable(row) is None
    row["offers"].append(dict(adult,low="18",high="18"))
    assert not outlook(prefs,[row],{},{},Decimal(1),None) and "planning_price" not in row


def test_semantic_options_use_only_existing_stops():
    from threading import Lock
    from types import SimpleNamespace
    from travel_planner.application.chat_edits import consult_stops
    def respond(messages,**kw):
        assert kw["schema_name"]=="schedule_edits"
        assert "private" not in str(messages)
        return dict(choices=[2,2]) if "choices" in kw["schema"]["properties"] else dict(answer="Two stops.")
    trips=SimpleNamespace(model_slot=Lock(),model=SimpleNamespace(generate=respond))
    rows=[dict(title="Gallery",private=True),dict(title="Mill")]
    assert consult_stops(trips,"What is planned?",rows)=="Two stops."
    assert consult_stops(trips,"Add an industrial site",rows,selecting=True)==rows[1:]
    assert len(rows)==2


def test_full_meal_depends_on_evidence_and_travel_window():
    from datetime import time
    from travel_planner.application.experience import characterize, coverage
    from travel_planner.application.establishments import meal_gaps
    prefs=SampleTrips._preferences(dict(trip(),arrival_time="17:00",departure_time="14:00"))
    row=dict(title="Cooking Studio",category="activities",_rank=1,stated_minutes=150,matched_requests=[])
    for body,expected in [("Learn kitchen skills.",[]),("Lunch is not included.",[]),
                          ("Enjoy what you prepare.",["lunch"])]:
        row["characteristics"]=characterize(row,body,prefs)
        assert coverage(row,time(10),time(12,30))==expected
    gaps=meal_gaps(prefs,[])
    assert [g["period"] for g in gaps]==["dinner","lunch","dinner","lunch"]


def test_optional_search_exhausted_after_review_keeps_plan(tmp_path,monkeypatch):
    from travel_planner.adapters.search import TavilySearch, SearchRateLimited
    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED","1")
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    class Search(Sources,TavilySearch):
        mode="authenticated"
        def __init__(self):
            self.reviewed=False
            self.failed=0
        def search(self,query,**kw):
            if self.reviewed:
                self.failed+=1
                raise SearchRateLimited("Verified free search capacity is exhausted.")
            return super().search(query,**kw)
    search=Search()
    class Review(Reviewer):
        def generate(self,messages,schema_name,**kw):
            if schema_name=="day_review":
                search.reviewed=True
                return dict(findings=[],research=["meals","activities"])
            return super().generate(messages,schema_name,**kw)
    with TestClient(create_demo(tmp_path/"trip.sqlite",model=Review(),search=search)) as client:
        client.get("/sample/session")
        out=client.post("/sample/trips/stream",json=trip())
        result=json.loads(out.text.splitlines()[-1])
        assert result["type"]=="result",result
        plan=result["plan"]
        assert plan["day_review"]["first_limit"]=="search unavailable"
        assert search.failed==1 and plan["activities"] and not plan["unmatched_requests"]
        assert "sources already retrieved" in plan["research_notice"]
        assert "search capacity" in plan["note"] and plan["day_review"]["searched"]==[]
        blocked=client.post("/sample/trips/stream",json=trip())
        assert json.loads(blocked.text.splitlines()[-1])["type"]!="result"


def test_coordinated_review_can_research_past_twelve_batches(tmp_path,monkeypatch):
    import sqlite3
    from travel_planner.repositories.sqlite import TripRepository, VersionConflict
    import pytest
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    queries=[]
    class Research(Sources):
        def search(self,query,**kw):
            assert query not in queries and kw["limit"]==10
            queries.append(query)
            if "meeting point local name" in query:
                return [dict(title="Public listing",content="Official opening hours and ticket information.",
                             url=f"https://example.org/pricing/{len(queries)}")]
            return super().search(query,**kw)
    class Selection(Reviewer):
        def generate(self,messages,schema_name,**kw):
            data=json.loads(messages[1]["content"])
            if schema_name=="day_review":
                keys=[k for k in data.get("research_options",{}) if k.startswith("site-")]
                return dict(findings=[],research=keys)
            if data.get("target_site"):
                return dict(venues=[])
            return super().generate(messages,schema_name,**kw)
    path=tmp_path/"budget.sqlite"
    with TestClient(create_demo(path,model=Selection(),search=Research())) as client:
        client.get("/sample/session")
        res=client.post("/sample/trips/stream",json=trip())
        result=json.loads(res.text.splitlines()[-1])
        assert result["type"]=="result",result
        stats=result["plan"]["research_stats"]
        assert 12<stats["model_selections"]<=40
        assert any("menu prices" in q for q in queries) and any("admission ticket prices" in q for q in queries)
        with sqlite3.connect(path) as db:
            owner,used=db.execute("select owner_id,attempts from trips where trip_id=?",(result["trip_id"],)).fetchone()
        assert used==stats["tavily_attempts"]==len(queries)<=40
        repo=TripRepository(path)
        for _ in range(used,40):
            repo.reserve_discovery(owner,result["trip_id"],stats["search_ceiling"])
        with pytest.raises(VersionConflict):
            repo.reserve_discovery(owner,result["trip_id"],stats["search_ceiling"])


def test_city_label_and_exhibition_do_not_create_another_visit():
    from travel_planner.application.day_plan import overlaps
    from travel_planner.application.venue_record import bind
    def visit(title, location):
        row=dict(title=title,venue_address=location,category="activities",source_url="https://example.org")
        bind(row,"Bern, Switzerland","",set())
        return row
    museum=visit("Bern Textile Museum","Market Street 11")
    assert overlaps(museum,visit("Bern Textile Museum","Bern, Canton, Switzerland"))
    assert overlaps(museum,visit("Design at the Textile Museum","Bern"))
    assert not overlaps(museum,visit("Bern Textile Museum","Lake Street 24"))


def test_plural_replacement_preview_and_research(tmp_path,monkeypatch):
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    class Edit(Reviewer):
        targets=[]
        def generate(self,messages,schema_name,**kw):
            if schema_name=="schedule_edits":
                if "resolution" in kw["schema"]["properties"]:
                    return dict(resolution=dict(intent="replace",targets=self.targets,fresh=True))
                return dict(choices=[1])
            return super().generate(messages,schema_name,**kw)
    class Search(Sources):
        def search(self,query,**kw):
            if "alternatives names" in query:
                assert "switch" not in query
                return [dict(title="Bistro "+n,content="Bistro "+n+" serves lunch and dinner with seasonal vegetables.",
                             url="https://example.org/"+n) for n in ["Pear","Apple"]]
            return super().search(query,**kw)
    model=Edit()
    with TestClient(create_demo(tmp_path/"edit.sqlite",model=model,search=Search())) as client:
        client.get("/sample/session")
        result=json.loads(client.post("/sample/trips/stream",json=trip()).text.splitlines()[-1])
        path="/sample/trips/"+result["trip_id"]
        rows=result["plan"]["activities"]
        model.targets=[i for i,a in enumerate(rows,1) if a["category"]=="food"][:2]
        response=client.post(path+"/draft",json=dict(request_id="change",expected_version=0,
            message="Can you switch the first two meals for new suggestions?"))
        draft=response.json()
        assert "plan" in draft,draft.get("message",response.text[:200])
        assert {a["title"] for a in draft["plan"]["activities"]}-{a["title"] for a in rows}=={"Bistro Pear","Bistro Apple"}
        assert client.post(path+"/save-draft",json=dict(request_id="save",expected_version=0,token=draft["token"])).is_success


def test_adult_cost_already_computed_is_still_an_assumption():
    from decimal import Decimal
    from travel_planner.application.outlook import outlook
    prefs=SampleTrips._preferences(trip())
    url="https://example.org/rates"
    adult=dict(source=url,unit="adult",low="14",high="14",currency="USD",kind="published",evidence="Adults USD 14")
    row=dict(source_url=url,category="activities",offers=[adult],unrounded_cost_usd="28")
    totals=outlook(prefs,[row],{}, {},Decimal(1),None)["USD"]["total"]
    assert totals["party"]==["28.00"]*2 and totals["listed"]==0
    assert row["planning_price"]["kind"]=="adult rate for each traveler"


def test_map_opt_in_is_before_first_render_and_resets():
    from pathlib import Path
    root=Path(__file__).parents[2]/"src/travel_planner"
    html=(root/"templates/index.html").read_text()
    assert 'id="preload-venues" autocomplete="off">' in html
    script=(root/"static/app.js").read_text()
    build=script.split("async function buildInterview()",1)[1].split("function resetPlanner()",1)[0]
    assert build.index("if (consent?.checked")<build.index("lookupPermissions.add")<build.index("showPreview(")
    assert 'document.querySelector("#preload-venues").checked=false' in script
    assert "autoMap ? !pausedMaps.has(trip.trip_id)" in script


def test_nominated_translations_respect_branch_evidence():
    from travel_planner.application.day_plan import overlaps
    a=dict(title="Museo della Seta",category="activities",venue_address="Via Alba 21")
    b=dict(a,title="Silk Museum",same_as=a["title"])
    assert overlaps(b,a) and overlaps(a,b)
    assert not overlaps(dict(b,venue_address="Via Alba 22"),a)


def test_operator_must_be_in_local_evidence():
    from travel_planner.application.day_plan import candidates_from
    source=dict(title="River Cooking Class",snippet="River Cooking Class. Organiza Taller Azul. Learn to cook.",
                url="https://example.org/class")
    def options(quote):
        return candidates_from([dict(source_id="request-1",venue=source["title"],operator_quote=quote)],
            {"request-1":source},[],SampleTrips._preferences(trip()),["cooking class"],
            verify_headings=True,nominated_only=True)
    assert options("Organiza Taller Azul")[0]["operator_quote"]=="Organiza Taller Azul"
    assert not any(row.get("operator_quote") for row in options("Invented Operator"))


def test_focused_food_does_not_control_every_query(tmp_path,monkeypatch):
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    queries=[]
    class Recording(Sources):
        def search(self,query,**kw):
            queries.append(query)
            return super().search(query,**kw)
    with TestClient(create_demo(tmp_path/"trip.sqlite",model=Reviewer(),search=Recording())) as client:
        client.get("/sample/session")
        response=client.post("/sample/trips/stream",json=dict(trip(),food_preferences=["gnocchi"]))
        assert json.loads(response.text.splitlines()[-1])["type"]=="result"
    dining=[q for q in queries if "restaurants" in q]
    assert any("gnocchi" in q for q in dining) and any("gnocchi" not in q for q in dining)


def test_nominated_request_fit_requires_local_evidence():
    from travel_planner.application.day_plan import candidates_from
    request="see historical works on fabric"
    source=dict(title="River Museum",snippet="River Museum displays medieval tapestries.",
                url="https://example.org/river")
    def matches(quote):
        rows=candidates_from([dict(source_id="culture-1",venue=source["title"],fit_interest=request,
                              detail_quote=quote)],{"culture-1":source},[],SampleTrips._preferences(trip()),
                              [request],verify_headings=True,nominated_only=True)
        return rows[0]["matched_requests"]
    assert request in matches("River Museum displays medieval tapestries.")
    assert request not in matches("Invented listing text.")


def test_same_landmark_with_district_prefix_and_distinct_branches():
    from travel_planner.application.day_plan import overlaps
    a=dict(title="Sun Tower",category="activities",venue_address="West End, Plaza del Sol, City")
    b=dict(a,venue_address="Plaza-del-Sol, City, Region")
    assert overlaps(a,b) and overlaps(b,a)
    assert not overlaps(dict(a,venue_address="12, Plaza del Sol"),dict(b,venue_address="13, Plaza del Sol"))
    assert not overlaps(dict(a,coordinates=(41.0,2.0)),dict(b,coordinates=(42.0,2.0)))


def test_explicit_alias_works_across_address_wording_but_not_conflicting_sites():
    from travel_planner.application.day_plan import overlaps
    a = dict(title="Harbour Archive",venue_address="7 Wharf Lane",category="activities")
    b = dict(a,title="Port Collection",same_as=a["title"],venue_address="Quayside entrance, Wharf Ln 7")
    assert overlaps(a,b) and overlaps(b,a)
    assert not overlaps(a,dict(b,venue_address="9 Wharf Lane"))
    assert not overlaps(dict(a,coordinates=(22,8)),dict(b,coordinates=(23,8)))
    assert not overlaps(dict(b,_repeat=True),a)


def test_review_duplicate_removal_even_if_optional_repair_declined(tmp_path,monkeypatch):
    monkeypatch.setattr("travel_planner.application.venue_quality.verify",lambda *a,**kw:0)
    monkeypatch.setattr("travel_planner.application.day_review.acceptable_repair",lambda *args:False)
    monkeypatch.setattr("travel_planner.coordinator.batches",
                        lambda group,**kw: [{k:v} for k,v in group.items()])
    class Check(Reviewer):
        def generate(self,messages,schema_name,**kw):
            data=json.loads(messages[1]["content"])
            if schema_name=="live_venues":
                if data["already_nominated"]:
                    self.context_seen=any(row[3] for row in data["already_nominated"])
                return super().generate(messages,schema_name,**kw)
            if hasattr(self,"marked"):
                return dict(findings=[])
            meal=next(a for a in data["stops"] if a[4]=="Dinner")
            self.marked=meal[3]
            return dict(findings=[dict(index=meal[0],issue="duplicate",action="replace")])
    model=Check()
    with TestClient(create_demo(tmp_path/"distinct.sqlite",model=model,search=Sources())) as client:
        client.get("/sample/session")
        result=json.loads(client.post("/sample/trips/stream",json=trip()).text.splitlines()[-1])
        plan=result["plan"]
        assert model.context_seen
        assert model.marked not in [a["title"] for a in plan["activities"]]
        assert plan["day_review"]["duplicates_removed_without_swap"]==1


def test_local_menu_match_requires_venue_evidence():
    prefs=SampleTrips._preferences(dict(trip(),food_preferences=["potato dumplings"]))
    quote="Bistro Hazel serves gnocchi di patate for dinner."
    sources={"meal-1":dict(title="Bistro Hazel",snippet=quote,url="https://example.org/hazel")}
    def matches(detail):
        row=dict(source_id="meal-1",venue="Bistro Hazel",fit_interest="potato dumplings",detail_quote=detail)
        return candidates_from([row],sources,[],prefs,[],nominated_only=True)[0]["food_matches"]
    assert matches(quote)==["potato dumplings"]
    assert matches("Unrelated menu from elsewhere")==[]


def test_named_dining_section_without_address_needs_its_own_evidence():
    detail="Our chef serves a seasonal harvest menu."
    def candidates(text):
        sources={"meal-1":dict(title="Regional dining",url="https://example.org/guide",
                               snippet="## Copper Finch\n"+text+"\n## Willow Room\n"+detail)}
        entry=dict(venue="Copper Finch",source_id="meal-1",detail_quote=detail)
        return candidates_from([entry],sources,[],SampleTrips._preferences(trip()),[],nominated_only=True)
    assert candidates("Copper Finch opened in the old mill. "+detail)
    assert not candidates("Copper Finch opened in the old mill.")
    assert not candidates("")


def test_review_can_credit_an_equivalent_experience_only_with_scoped_quote():
    from travel_planner.application.day_review import review
    from travel_planner.adapters.model_schema import closed,validate
    prefs=SampleTrips._preferences(trip())
    title="Harbour trail"
    quote="Explore the lighthouse and its historic signal tower."
    source=dict(title=title+" - Day Trips",snippet="# "+title+"\n## Highlights\n"+quote+"\n## Other tours\nExplore the ruins.")
    row=dict(source_id="x",title=title,starts_at=str(prefs.start)+"T10:00",ends_at=str(prefs.start)+"T12:00",
             slot="Experience",category="activities",matched_requests=[],replaces=[],price_quote=None,
             characteristics=dict(subtype="visit",intensity="low",meal=False))
    class Reviewer:
        def generate(self,messages,schema_name,**kw):
            detail=json.loads(messages[1]["content"])["stops"][0][-1]["detail"]
            assert quote in detail and "ruins" not in detail
            result=dict(findings=[],matches=[dict(index=0,request="maritime history",quote=self.citation)])
            validate(closed(kw["schema"]),result)
            return result
    model=Reviewer()
    for text in ("Explore the ruins.",quote):
        model.citation=text
        review(model,prefs,[row],{"x":source},20,requests=["maritime history"],target=2)
        assert bool(row["matched_requests"]) == (text==quote)


def test_scoped_menu_supports_name_without_address_or_english_business_suffix():
    detail="A farm to fork bistro serving seasonal produce."
    entry=dict(venue="Snowdrop",source_id="meal-1",detail_quote=detail)
    def pool(body):
        sources={"meal-1":dict(title="Dining round-up",url="https://example.org/guide",
                                snippet="### Snowdrop\n"+body+"\n### Other venue\n"+detail)}
        return candidates_from([entry],sources,[],SampleTrips._preferences(trip()),[],nominated_only=True)
    assert pool("£25 lunch menu\n"+detail)
    assert not pool("£25 lunch menu")


def test_nominated_listings_keep_supported_choices_and_explain_rejection():
    prefs = SampleTrips._preferences(trip())
    facts = [("Atelier Nacre","Découvrez les gravures de nos artisans et leurs techniques."),
             ("Harbor Museum for Children","This museum exhibits modern art and tapestries.")]
    sources = {str(i):dict(title=n,snippet=n+" "+q,url=f"https://example.org/{i}")
               for i,(n,q) in enumerate(facts)}
    nominations = [dict(venue=n,source_id=str(i),detail_quote=q) for i,(n,q) in enumerate(facts)]
    nominations.append(dict(venue="Unsupported Hall",source_id="0"))
    decisions=[]
    pool=candidates_from(nominations,sources,[],prefs,[],nominated_only=True,
                         verify_headings=True,decisions=decisions)
    assert {a["title"] for a in pool}=={n for n,q in facts}
    assert [d["evidence"] for d in decisions]==["eligible","eligible","missing_name_in_source"]
    assert all("_decision" not in row for row in pool+nominations)
    assert "Nacre" not in json.dumps(decisions)


def test_map_transient_city_failure_and_scoped_address(monkeypatch):
    from travel_planner.geography.preview import geography
    from travel_planner.geography.locations import PublicPlaces
    monkeypatch.setattr("time.sleep",lambda _:None)
    details = dict(trip(),destination="Northport")
    def fetch(url,params):
        if params["q"]=="Northport":
            return {"transient":True}
        return [dict(name="Oak Hall",display_name="Oak Hall, East Ward, Northport",
                     address=dict(city="East Ward",municipality="Northport",road="Bay Street",house_number="12"),
                     lat="45",lon="-80",type="museum")]
    plan=dict(activities=[dict(title="Oak Hall",venue_address="12 Bay St., Northport",
              source_url="https://example.org/hall",starts_at=details["start"]+"T12:00",
              ends_at=details["start"]+"T13:00")])
    places=PublicPlaces(fetch)
    result=geography(plan,details,places,None)
    assert result["resolved"]==1 and not result["interrupted"]
    assert not places.lookup("Oak Hall","Northport",address="13 Bay St.")
    assert not places.lookup("Oak Hall","Other City")
