"""Trip review must retain the traveler's units through generation and save."""
import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from travel_planner.application.advisor import merge, next_step
from travel_planner.main import create_demo
from travel_planner.repositories.sqlite import TripRepository


@pytest.mark.parametrize("phrase,minimum,maximum,unit", [
    ("10–15k", "10000", "15000", None),
    ("10k–15k", "10000", "15000", None),
    ("$10,000–$15,000", "10000", "15000", "USD"),
    ("Around 2 grand", None, "2000", None),
    ("Approximately €1,500", None, "1500", "EUR"),
    ("Under $500 per person", None, "500", "USD"),
    ("$3,000 for all of us", None, "3000", "USD"),
    ("$100 per day", None, "100", "USD"),
    ("Between 800 and 1,200", "800", "1200", None),
    ("£1.2k to £2.8k", "1200.0", "2800.0", "GBP"),
])
def test_amounts(phrase, minimum, maximum, unit):
    state = {"topic":"budget"}
    f, _ = merge({"party_size":4}, {}, phrase, state, [])
    spec = state["limits"]["overall"]
    assert (spec.get("minimum"),spec["amount"], f.get("currency")) == (minimum,maximum,unit)
    if "all of us" in phrase:
        assert f["total_budget_per_person"] == "750"
    if "per day" in phrase:
        assert spec["daily"]
    if "Under" in phrase:
        assert spec["strict"] and spec["basis"] == "person"


@pytest.mark.parametrize("phrase",["$15k–$10k","$1,50","$10-$12-$14","$500 or $900"])
def test_unclear_limit_does_not_replace_previous(phrase):
    state = {}
    f,_ = merge({}, {}, "Going to Rome solo from May 1–4. Budget $900.", state, [])
    f,_ = merge(f, {}, phrase, state, [])
    assert next_step(f, [], state)[0]=="amount"
    assert state["limits"]["overall"]["amount"]=="900"


@pytest.mark.parametrize("status,phrases",[
    ("needed", ["We haven't booked our hotel.", "We don't have our lodging booked.",
                "Our accommodation isn't booked.", "We still need somewhere to stay.",
                "We haven't figured out where we're staying.", "We're looking for a hotel.",
                "The accomodation isn’t booked"]),
    ("booked", ["We've booked an Airbnb.", "Our hotel is already booked.",
                "We're staying with friends.", "We have somewhere to stay."]),
    ("excluded", ["We will arrange lodging ourselves.", "Don't include hotels in the itinerary."]),
])
def test_accommodation(status,phrases):
    for phrase in phrases:
        f,_ = merge({"lodging_booked":True}, {}, phrase, {}, [])
        assert f["lodging_status"]==status,phrase
        assert f.get("lodging_booked") is {"needed":False,"booked":True,"excluded":None}[status]


def test_retract_constraints_and_remove_an_activity():
    state = {}
    f,issues = merge({}, {}, "We need vegan meals and step-free access. Include kayaking.",state,[])
    assert issues
    f,issues = merge(f, {}, "We no longer need vegan meals or step-free access. Remove kayaking. Add a bike tour.",state,issues)
    assert not issues and not f["dietary"] and not f["accessibility"]
    assert f["requested_activities"] == ["bike tour"]


def test_tromso():
    state = {}
    opening = ("Family of 5 going to Tromso norway from feb 12–15. We want to do cultural activities "
               "and are interested in the aurora and reindeer. Our budget is 10–15k. We don't have our lodging booked.")
    f,_ = merge({}, {"lodging_booked":True,"requested_activities":["are interested"]},opening,state,[])
    assert next_step(f,[],state)[0]=="basis"
    state["topic"]="basis"
    f,_ = merge(f, {}, "The whole group.",state,[])
    assert f["total_budget_per_person"]=="3000" and next_step(f,[],state)[0]=="currency"
    assert f["requested_activities"]==["aurora","reindeer"]
    assert f["interests"]==["local culture and traditions"]
    assert not f["lodging_booked"]
    f,_ = merge(f, {}, "Actually, make it six people and increase our budget to $18,000.",state,[])
    assert f["party_size"]==6 and f["total_budget_per_person"]=="3000" and f["currency"]=="USD"
    assert not state["limits"]["overall"].get("minimum")


def test_range_reaches_venues_and_survives_save(tmp_path):
    class Trace:
        queries = []
        inputs = []

        def generate(self, messages, **kwargs):
            if kwargs["schema_name"]=="interview_facts":
                return {}
            data=json.loads(messages[-1]["content"])
            self.inputs.append(data)
            return {"venues":[{"source_id":k, "venue":v["title"]} for k,v in data["sources"].items()]}

        def search(self,query,**kwargs):
            self.queries.append(query)
            return [dict(title=name,content=name+" Daily 10:00-19:00. Free admission.",
                         url="https://example.org/"+name.replace(" ",""))
                    for name in ("Hotel Lotus","Gallery Rose","Botanical Garden")]

    db=tmp_path/"range.db"
    provider=Trace()
    day=date.today()+timedelta(days=60)
    with TestClient(create_demo(db,model=provider,search=provider)) as c:
        c.get("/sample/session")
        def send(text,**params):
            return c.post("/sample/interview",json=dict(message=text,**params)).json()
        a=send(f"Family of 4 going to Paris from {day} to {day}. We like art. Our hotel is booked. Budget $1k–2k for all of us.")
        b=send("Actually, six people. The accomodation isn't booked.",draft_id=a["draft_id"])
        assert b["ready"] and "Accommodation needed" in b["message"]
        frames=c.post("/sample/interview/preview",json={"draft_id":b["draft_id"]})
        result=json.loads(list(frames.iter_lines())[-1])
        assert result["type"]=="result",result
        assert any("hotel" in q and "6 travelers" in q for q in provider.queries)
        assert provider.inputs[0]["people"]==6 and provider.inputs[0]["overall_per_person"]=="333.333333"
        assert provider.inputs[0]["budget_specs"]["overall"]["minimum"]=="1000"
        assert result["plan"]["lodging_options"][0]["title"]=="Hotel Lotus"
        trip=result["trip_id"]
        assert c.post(f"/sample/trips/{trip}/accept",json={"request_id":"accept","expected_version":0}).is_success
        with TripRepository(db)._connect() as conn:
            details=json.loads(conn.execute("SELECT preferences_json FROM trips").fetchone()[0])
        assert details["budget_specs"]["overall"]["basis"]=="group"
        assert details["lodging_status"]=="needed"
        new=send("Actually make it five people.",saved_trip_id=trip,saved_version=1)
        assert new["facts"]["total_budget_per_person"]=="400"
        assert "1,000.00–2,000.00" in new["message"] and "Accommodation needed" in new["message"]


def test_contextual_scope_and_accommodation_followup():
    state = {}
    f, _ = merge({}, {}, "Family of 3 going to Lisbon from August 4–6. Our budget is 1.5k to 3k. We like music.",state,[])
    state["topic"] = "basis"
    f, _ = merge(f, {"budget_basis":"group", "budget_quote":"Shared by everyone"}, "Shared by everyone",state,[])
    assert f["total_budget_per_person"] == "1000"
    state["topic"] = "currency"
    f, _ = merge(f, {}, "Euros",state,[])
    assert f["currency"]=="EUR"
    f, _ = merge(f, {"lodging_status":"needed", "lodging_quote":"Still seeking a base"}, "Still seeking a base",state,[])
    f, _ = merge(f, {}, "An apartment please",state,[])
    assert f["stay_type"]=="apartment" and f["lodging_booked"] is False
    f, _ = merge(f, {}, "Actually, we're staying with friends",state,[])
    assert "stay_type" not in f and f["lodging_booked"] is True


def test_duration_and_headcount_are_not_spending():
    f,_ = merge({}, {}, "We're around 5 people visiting Madrid for about 4 days. Mid-range.",{},[])
    assert not f.get("total_budget_per_person")


def test_browser_cannot_opt_in(tmp_path,monkeypatch):
    monkeypatch.setenv("TRAVEL_INFERENCE_PROVIDER","openai")
    monkeypatch.setenv("TRAVEL_HOSTED_ENABLED","1")
    monkeypatch.setenv("TRAVEL_HOSTED_LIVE_TEST","1")
    monkeypatch.setenv("TRAVEL_PROFILE","evaluation")
    monkeypatch.setenv("OPENAI_API_KEY","synthetic")
    with pytest.raises(ValueError):
        create_demo(tmp_path/"private.db")
    monkeypatch.setenv("TRAVEL_INFERENCE_PROVIDER","local")
    monkeypatch.setenv("TRAVEL_HOSTED_ENABLED","0")
    monkeypatch.setenv("TRAVEL_HOSTED_LIVE_TEST","0")
    with TestClient(create_demo(tmp_path/"local.db")) as client:
        assert client.get("/?provider=openai").status_code == 200


def test_operator_browser_blocks_arbitrary_text(tmp_path):
    from scripts.browser_comparison import guarded_app, PROMPTS
    class Fake:
        def generate(self,*args,**kwargs):
            return {}
    app=guarded_app(tmp_path/"trial.sqlite",Fake(),object())
    origin="http://localhost:8079"
    with TestClient(app,base_url=origin,headers={"origin":origin}) as client:
        assert client.get("/sample/session").status_code==200
        assert client.post("/sample/interview",json={"message":"private"}).status_code==403
        assert client.post("/sample/trips/stream",json={}).status_code==403
        assert client.post("/sample/interview",json={"message":PROMPTS[0]}).status_code==200
        assert client.post("/sample/interview",json={"message":PROMPTS[0]}).status_code==403


def test_explicit_contradiction_leaves_prior_group_untouched():
    import pytest
    from travel_planner.contracts import TravelerTurn
    from travel_planner.application.trip_state import apply_turn
    old=dict(turn=1,facts=dict(party_size=5,adults=3,children=2),needs={},retired=[])
    turn=TravelerTurn(intent="update",reply="Check",needs=[],changes=[],
        facts=dict(party_size=3,adults=2))
    with pytest.raises(ValueError,match="disagree"):
        apply_turn(old,turn)
    assert old["facts"]["party_size"]==5


def test_summary_preserves_strict_constraints_and_uses_current_facts():
    from travel_planner.application.trip_state import confirmation
    facts=dict(destination="Ghent, Belgium",party_size=4,adults=2,children=2,hard_limit=True,
        currency="EUR",basis="group",lodging="0",lodging_status="booked",activities="150",food="100")
    needs={str(i):dict(field=field,value=value,scope="trip",frequency=None,strength=strength)
           for i,(field,value,strength) in enumerate([("dietary","nut allergy","required"),
               ("avoid","stairs","exclude"),("interests","weaving","wish"),("interests","opera","tentative")])}
    card=confirmation(dict(facts=facts,needs=needs))
    assert card["total"]=="250" and card["essentials"]["hard_limit"]
    assert card["essentials"]["children"]==2 and card["essentials"]["basis"]=="group"
    assert "weaving" in card["description"] and "opera" not in card["description"]
    assert "opera" in str(card["rows"])
    assert "nut allergy" in str(card["constraints"]) and "Avoid stairs" in card["constraints"]


def test_clarification_never_becomes_implicit_agreement(monkeypatch):
    from travel_planner.application import conversation
    monkeypatch.setattr(conversation,"interpret",lambda *args,**kwargs:"Which country?")
    monkeypatch.setattr(conversation,"details_for",lambda *args:{"destination":"Ambiguous"})
    state=dict(facts={},turn=1,needs={},optional_questions=3)
    result=conversation.intake(None,"I am unsure",dict(state=dict(traveler=state)))
    assert result["trip"] is None and result["summary"] is None
    assert result["message"]=="Which country?"
