"""Exercise merged meaning independently of the exact word choices of one model run."""
from datetime import date, timedelta
import json

import pytest
from fastapi.testclient import TestClient

from travel_planner.adapters.model import ModelResponseError
from travel_planner.application.advisor import merge, next_step, respond, review_summary
from travel_planner.main import create_demo


@pytest.mark.parametrize("text,n", [
    ("There are 3 hotel rooms.",3), ("We're 4 days away.",4), ("Our child is 7 years old.",7),
    ("We have 2 rooms booked.",2), ("We have $8 left.",8), ("Her age is 9.",9),
    ("2 nights with friends",2), ("Kids aged 6 and 8",8), ("Jan 10",10)])
def test_wrong_semantic_role_cannot_supply_count(text,n):
    f,_=merge({},dict(party_size=n,party_quote=text),text,{},[])
    assert "party_size" not in f


def test_evidence_can_resolve_unknown_descriptions_and_merge_across_sentences():
    message = "Our delegation totals five cartographers. We love theater. I enjoy folk music. We'd love dumplings and tea."
    data = dict(party_size=5,party_quote="five cartographers", interests=["theater","folk music","tea","opera"],
                food_preferences=["dumplings","tea","plums"],context=["cartographers"])
    f,_=merge({},data,message,{},[])
    assert f["party_size"]==5 and f["context"]==["cartographers"]
    assert f["food_preferences"]==["dumplings","tea"]
    assert f["interests"]==["theater","folk music"]
    assert not f.get("requested_activities")


def test_correction_disagreement_and_removal_are_independent():
    state={}
    f,_=merge({}, {}, "We're three climbers. We love architecture. We want to eat noodles and mango.",state,[])
    assert f["party_size"]==3
    f,_=merge(f,{"requested_activities":["concert"],"rejected":["A detour during class"]},
              "Actually there will be four of us. A detour during class does not make sense. Maybe a concert?",state,[])
    assert f["party_size"]==4 and f["tentative"] and f["rejected"]
    assert not f.get("requested_activities")
    f,_=merge(f,{}, "Remove mango and add a pottery workshop.",state,[])
    assert f["food_preferences"]==["noodles"] and f["requested_activities"]==["pottery workshop"]
    assert f["interests"]==["architecture"]
    f,_=merge(f,{"party_size":4},"We're 4 or 5 people.",state,[])
    assert state["party_conflict"]
    state["topic"]="party"
    f,_=merge(f,{}, "5",state,[])
    assert not state.get("party_conflict") and f["party_size"]==5


def test_model_can_phrase_only_an_unsettled_question():
    f={"destination":"Lima","party_size":2}
    state={"topic":"dates"}
    for question in ("Who’s coming with you?", "When and how many people?", "When do you arrive?"):
        answer=respond(f,state,dict(question=question),{}, "When will you visit?", "Lima")
        assert (question in answer)==(question=="When do you arrive?")


def test_failed_call_and_partial_patch_preserve_draft(tmp_path):
    class Model:
        def generate(self,*a,**kw):
            text=json.loads(a[0][-1]["content"])["latest_reply"]
            if "connection" in text:
                raise ModelResponseError("sensitive details")
            return {}
    with TestClient(create_demo(tmp_path/"demo.db",model=Model())) as c:
        c.get("/sample/session")
        first=c.post("/sample/interview",json={"message":"We're 3 bakers going to London on a budget. We love parks."}).json()
        assert first["extraction"]=="partial"
        second=c.post("/sample/interview",json={"draft_id":first["draft_id"],"message":"connection"}).json()
        assert second["extraction"]=="unavailable" and second["facts"]==first["facts"]
        assert "sensitive" not in second["message"] and "?" not in second["message"]


def test_food_reaches_research_selection_plan_and_saved_preferences(tmp_path):
    queries=[]
    selections=[]
    class Provider:
        def generate(self,messages,**kw):
            if kw["schema_name"]=="interview_facts":
                return dict(party_size=2, party_quote="two of us",food_preferences=["soup","pears"],
                            interests=["art"],requested_activities=[],context=[])
            if kw["schema_name"]!="live_venues":
                return {}
            data=json.loads(messages[-1]["content"])
            selections.append(data["foods_to_try"])
            return {"venues":[dict(source_id=k,venue=v["title"]) for k,v in data["sources"].items()]}

        def search(self,query,**kw):
            queries.append(query)
            names=[("Bistro Blue","Our soup is a favorite. Lunch USD 20 per person. Daily 12:00-15:00."),
                   ("Restaurant Gold","Dinner daily 18:00-22:00.")] if "restaurants" in query else [
                   ("Gallery Rose","Free admission. Daily 14:00-18:00.")]
            return [dict(title=name,content=text,url="https://example.org/"+name.replace(" ","")) for name,text in names]

    live=Provider()
    with TestClient(create_demo(tmp_path/"demo.db",model=live,search=live)) as c:
        c.get("/sample/session")
        day=str(date.today()+timedelta(days=12))
        r=c.post("/sample/interview",json=dict(message=f"The two of us are going to Paris from {day} to {day}. Flexible budget. We love art. We want to eat soup and pears.")).json()
        assert dict(r["summary"]["rows"])["Foods to try"]=="Soup, pears"
        event=json.loads(list(c.post("/sample/interview/preview",json={"draft_id":r["draft_id"]}).iter_lines())[-1])
        assert event["type"]=="result", event
        assert any("soup pears" in q and "restaurants" in q for q in queries)
        assert selections and all(v==["soup","pears"] for v in selections)
        assert event["plan"]["unmatched_food"]==["pears"]
        saved=c.post("/sample/trips/"+event["trip_id"]+"/accept",json=dict(expected_version=0,request_id="save"))
        assert saved.status_code==200
        resumed=c.post("/sample/interview",json=dict(saved_trip_id=event["trip_id"],saved_version=1,message="Actually, we prefer a relaxed pace.")).json()
        assert resumed["facts"]["food_preferences"]==["soup","pears"]
