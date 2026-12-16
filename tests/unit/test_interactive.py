"""Offline checks for the isolated guest launcher and current intake."""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from scripts.interactive_gpt import activate, protect, HOST, Ledger, LIMIT
from travel_planner.application.advisor import merge
from travel_planner.application.research import supported_heading
from travel_planner.contracts import Usage
from travel_planner.repositories.inference_ledger import Denied


def test_allocation_cannot_reset_or_overlap(tmp_path):
    ledger = Ledger(tmp_path/"guest")
    project = "a"*64
    budget = activate(ledger,project,2)
    payload = b"offline"
    ticket = budget.reserve("interview_facts",payload,100,1200)
    with pytest.raises(Denied):
        activate(ledger,project,9)
    budget.settle(ticket,payload,Usage(100,0,12))
    renewed = activate(ledger,project,9)
    with ledger.transaction() as db:
        assert renewed.policy(db)["available"]==LIMIT-129000
        assert db.execute("SELECT credits FROM trial_policy").fetchone()[0]==2
        db.execute("UPDATE policy SET expires=0")
    with pytest.raises(Denied):
        renewed.reserve("research",payload)


def test_loopback_isolation():
    client = TestClient(protect(FastAPI()),base_url="http://"+HOST)
    assert client.post("/sample/interview").status_code==403
    assert client.get("/sample/account").status_code==403
    assert client.get("/",headers={"host":"other.invalid"}).status_code==403
    assert client.get("/openapi.json").status_code==200


def test_corrected_family_and_territory():
    current=dict(destination="Turku",party_size=6,interests=["architecture"],lodging_status="needed")
    msg="Finland. Actually there are four of us, three adults and a six-year-old. Hotel booked. 260 euros each."
    facts,issues=merge(current,dict(party_size=4,party_quote="four of us"),msg,{"topic":"zone"},[],agent=True)
    assert not issues and facts["party_size"]==4 and facts["lodging_booked"]
    assert facts["zone"]=="Europe/Helsinki" and facts["interests"]==["architecture"]
    assert facts["currency"]=="EUR" and facts["total_budget_per_person"]=="260"
    facts,issues=merge(facts,dict(dietary=["vegetarian"]),"We prefer vegetarian meals and can't walk far.",{},[],agent=True)
    assert facts["dietary"]==["vegetarian"] and "dietary" not in issues
    assert "dietary" in merge(facts,{},"I need strictly vegetarian meals.",{},[],agent=True)[1]


def test_editorial_subheading_needs_separate_support():
    source=dict(title="Harbour Studios",url="https://example.org/harbour",
                snippet="## Before your visit\nOpen daily.\n## Lighthouse Museum\nA restored tower.")
    assert not supported_heading("Before your visit","Open daily.",source)
    assert supported_heading("Lighthouse Museum","A restored tower.",source)


def test_region_resolution_rejects_foreign_zone():
    from types import SimpleNamespace
    from travel_planner.adapters.interactive import InteractiveGPT
    def answer(zone):
        model = SimpleNamespace(generate=lambda *args,**kwargs: {"zone":zone})
        return InteractiveGPT.resolve_zone(model,"Recife, Brazil")
    assert answer("Europe/London") is None and answer("") is None
    assert answer("America/Recife")=="America/Recife"


def test_single_date_and_corrected_limit():
    facts,_=merge(dict(budget_style="high"),dict(food_preferences=["vegetarian"]),
        "Plan a visit on July 8, 2028 for two people. We're vegetarian. 90 euros each.",{},[],agent=True)
    assert facts["start"]==facts["end"]=="2028-07-08"
    assert facts["dietary"]==["vegetarian"] and "budget_style" not in facts
