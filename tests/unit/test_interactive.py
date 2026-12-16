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
        assert db.execute("SELECT credits FROM trial_policy").fetchone()[0]==9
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


def test_shared_agent_ledger_no_baseline_operations(tmp_path):
    ledger = Ledger(tmp_path/"development")
    project = "d"*64
    baseline = activate(ledger,project,10)
    agent = activate(ledger,project,10)
    agent.slot.arm="agent"
    with pytest.raises(Denied):
        agent.reserve("live_venues",b"offline",200,1200)
    ticket=agent.reserve("proposal",b"offline",5000,6000)
    with pytest.raises(Denied):
        baseline.reserve("research",b"offline")
    agent.settle(ticket,b"offline",Usage(500,0,100))
    with ledger.transaction() as db:
        assert baseline.policy(db)["available"]==LIMIT-825000


def test_agent_catalog_survives_reopen_and_is_owner_scoped(tmp_path):
    from travel_planner.repositories.sqlite import TripRepository
    path=tmp_path/"test.sqlite"
    repo=TripRepository(path)
    repo.initialize()
    repo.create("a","trip","{}")
    data=dict(venues={},visible_sources={"source_a","source_b"})
    repo.agent_catalog("a","trip",data)
    other=TripRepository(path)
    assert other.agent_catalog("a","trip")==data
    assert other.agent_catalog("b","trip") is None


def test_interactive_agent_no_fallback_and_cookie_isolation(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from scripts.interactive_gpt import InteractiveAgent,_assemble
    from travel_planner.main import ConfigurationError
    monkeypatch.setenv("TRAVEL_REQUIRE_AUTHENTICATED","1")
    model=object.__new__(InteractiveAgent)
    model.budget=SimpleNamespace(slot=SimpleNamespace(arm="agent"))
    model.last_result="untested"
    path=tmp_path/"test.sqlite"
    with pytest.raises(ConfigurationError):
        _assemble(path,model,object(),None,None,None)
    app=protect(_assemble(path,model,object(),None,None,None,offline=(model,{})),port=8091)
    client=TestClient(app,base_url="http://127.0.0.1:8091")
    assert list(client.get("/sample/session").cookies)==["trotters_agent"]
    assert b"planning agent" in client.get("/").content
    assert client.post("/sample/interview",headers={"origin":"http://127.0.0.1:8090"}).status_code==403


def test_add_protects_all_original_visits():
    from travel_planner.application.revisions import revision_guard
    from travel_planner.contracts import Proposal
    first=dict(candidate="venue_old",day="2030-10-23",start="10:00",minutes=60,meal="None")
    new=dict(first,candidate="venue_new",start="15:00")
    plan=dict(activities=[],agent_known=["venue_old"],agent_proposal=dict(visits=[first]))
    guard=revision_guard(plan,{},None,"add","add a stop")
    guard(Proposal(visits=[first,new]))
    for visits in [[new],[first],[dict(first,minutes=70),new]]:
        with pytest.raises(ValueError):
            guard(Proposal(visits=visits))


def test_busy_agent_port_stops_before_credit_check(monkeypatch):
    import errno
    from scripts import interactive_gpt as launcher
    from unittest.mock import MagicMock
    probe = MagicMock()
    probe.__enter__.return_value.bind.side_effect = OSError(errno.EADDRINUSE, "busy")
    monkeypatch.setattr(launcher.sys, "argv", ["interactive_gpt.py", "--agent"])
    monkeypatch.setattr(launcher.socket, "socket", lambda: probe)
    with pytest.raises(SystemExit, match="8091 is already in use"):
        launcher.run()


def test_public_research_handles_are_redacted_before_agent_dispatch():
    from travel_planner.adapters.live_trial import public_rows
    from travel_planner.adapters.evaluation import encode, ModelResponseError
    row = dict(title="Gallery @Museum", content="Tickets @ desk. Contact hello@example.org",
               url="https://example.org/gallery?ref=campaign")
    with pytest.raises(ModelResponseError, match="contact"):
        encode(row)
    cleaned, = public_rows([row])
    assert b"Tickets" in encode(cleaned) and b"@" not in encode(cleaned)
    with pytest.raises(ModelResponseError, match="size"):
        encode({"title":"a"*131073})


@pytest.mark.parametrize("revision,expected", [
    (None,"confirmed"), ("Dinner","retained_draft"), ("None","accepted"), ("bad","retained_draft")])
def test_agent_review_keeps_valid_projection(monkeypatch, revision, expected):
    import json
    from types import SimpleNamespace
    from scripts.interactive_gpt import InteractiveAgent
    from travel_planner.application.inference import plan_offline
    visit = dict(candidate="venue_arch", day="2028-08-12", start="10:00", minutes=60, meal="None")
    def answer(visits):
        return [dict(type="message", content=[dict(type="output_text", text=json.dumps(dict(visits=visits)))])]
    agent = object.__new__(InteractiveAgent)
    calls = []
    def request(messages,schema,phase,seconds,*args,**kwargs):
        calls.append(phase)
        if len(calls)==1:
            return answer([visit])
        assert not args and "anyOf" in schema["properties"]["visits"]
        return answer(None if revision is None else [dict(visit,meal=revision,start="11:00")])
    monkeypatch.setattr(agent, "structured", request)
    tools = SimpleNamespace(known={"venue_arch"}, events=[], sources={}, remaining=4,
                            registry=lambda:{}, research_gaps=lambda:[], working_state=lambda draft:{})
    def validate(proposal):
        tools.projection = None
        if proposal.visits[0].meal!="None":
            return dict(status="conflict",issue="invalid meal slot")
        tools.projection = proposal
        return dict(status="ok")
    tools.validate_itinerary = validate
    plan, result = plan_offline(agent, tools, {})
    assert tools.projection == plan and result["status"]=="ok"
    assert plan.visits[0].start==("11:00" if expected=="accepted" else "10:00")
    assert tools.events[-1][:2]==("review",expected)
    assert calls==["decision","proposal"]


@pytest.mark.parametrize("ambiguous", [False, True])
def test_agent_progress_and_proposal_are_not_tool_calls(monkeypatch, ambiguous):
    import json
    from types import SimpleNamespace
    from scripts.interactive_gpt import InteractiveAgent
    from travel_planner.application.inference import plan_offline

    visit = dict(candidate="venue_port",day="2029-04-19",start="10:00",minutes=45,meal="None")
    def message(text, phase):
        return dict(type="message",phase=phase,content=[dict(type="output_text",text=text)])
    progress = message("Checking the trip", "commentary")
    answer = message(json.dumps(dict(visits=[visit])), "final_answer")
    initial = [dict(type="function_call", name="research", call_id=f"c{i}",
                    arguments=json.dumps(dict(query=f"listing {i}",language="en",purpose="activity",page=0)))
               for i in range(27)]
    batches = iter([initial] + ([[answer,answer]] if ambiguous else []) +
                   [[progress,answer], [progress,message('{"visits":null}',"final_answer")]])
    agent = object.__new__(InteractiveAgent)
    phases = []
    def request(history,schema,phase,seconds,*args,**kwargs):
        phases.append(phase)
        if phase == "proposal" and args:
            assert args[0] == []
        return next(batches)
    monkeypatch.setattr(agent,"structured",request)
    tools = SimpleNamespace(known={"venue_port"},events=[],sources={},remaining=0,
                            research=lambda args:dict(status="denied"),
                            registry=lambda:{},research_gaps=lambda:[],working_state=lambda draft:{},
                            validate_itinerary=lambda p:dict(status="ok"))
    proposal, _ = plan_offline(agent, tools, {})
    assert phases == ["decision"] + ["proposal"]*(3 if ambiguous else 2)
    assert proposal.model_dump()==dict(visits=[visit])
    assert tools.events[-1]==("review","confirmed","")


def test_agent_reply_routes_only_offered_calls_and_unambiguous_messages():
    from travel_planner.application.inference import agent_reply, ReplyFormatError, ModelResponseError
    call = dict(type="function_call",name="research",call_id="c1",arguments="{}")
    info = dict(type="message",content=[dict(type="output_text",text="Checking listings")])
    answer = dict(type="message",content=[dict(type="output_text",text='{"visits":'),
                                          dict(type="output_text",text="[]}")])
    assert agent_reply([info,call],{"research"}) == [call]
    assert agent_reply([info,answer],set())[0]["content"][0]["text"]=='{"visits":[]}'
    for batch in ([answer,answer],[answer,call],[info],[{"type":"function_call"}],[call]):
        with pytest.raises(ReplyFormatError):
            agent_reply(batch,set())
    with pytest.raises(ReplyFormatError):
        agent_reply([answer,call],{"research"})
    with pytest.raises(ModelResponseError):
        agent_reply([dict(type="message",content=[dict(type="refusal")]),call],{"research"})


def test_agent_product_limits_only_lower(monkeypatch):
    from travel_planner.adapters.interactive import InteractiveAgent
    from travel_planner.adapters.model import ModelResponseError
    agent=object.__new__(InteractiveAgent)
    monkeypatch.setenv("TROTTERS_AGENT_TURNS","4")
    assert agent.planning_limits()["turns"]==4
    monkeypatch.setenv("TROTTERS_AGENT_TURNS","16")
    with pytest.raises(ModelResponseError):
        agent.planning_limits()


def test_uncertain_snapshot_once(tmp_path):
    from scripts.interactive_gpt import account_uncertain
    ledger=Ledger(tmp_path/"isolated")
    budget=activate(ledger,"a"*64,3)
    ticket=budget.reserve("interview_facts",b"private",500,1200)
    held=budget.totals()["held"]
    snapshot=ledger.fingerprint().split()[1]
    with pytest.raises(Denied):
        account_uncertain(ledger,budget.project,"wrong")
    assert account_uncertain(ledger,budget.project,snapshot)==held
    with pytest.raises(Denied):
        account_uncertain(ledger,budget.project,snapshot)
    with ledger.transaction() as db:
        assert tuple(db.execute("SELECT attempt,estimated_input,output_limit,reserved FROM uncertain_reservations").fetchone())==(ticket,500,1200,held)
        assert tuple(db.execute("SELECT inputs,outputs,amount,settled FROM trial_calls").fetchone())==(None,None,held,1)
        assert budget.policy(db)["available"]==LIMIT-held
    reopened=activate(ledger,budget.project,3)
    assert reopened.totals()["pending"]==0 and reopened.totals()["spent"]==held
    with pytest.raises(Denied):
        budget.settle(ticket,b"private",Usage(500,0,1200))
    assert reopened.totals()["spent"]==held


def test_project_and_credit_admission(tmp_path):
    from travel_planner.adapters.interactive import PRIOR
    from travel_planner.application.inference_budget import PROJECT,USD
    assert LIMIT+PRIOR==PROJECT==30*USD
    ledger=Ledger(tmp_path/"allocation")
    b=activate(ledger,"a"*64,4,coverage=1000)
    with pytest.raises(Denied):
        b.reserve("interview_facts",b"request",1,1200)
    for spent in (3*USD+1,LIMIT-1):
        with ledger.transaction() as db:
            if spent==3*USD+1:
                db.execute("INSERT INTO trial_calls VALUES('old','prior','digest','edit',1,0,1,?,1,0,0)",(spent,))
            else:
                db.execute("UPDATE trial_calls SET amount=? WHERE attempt='old'",(spent-other_spend,))
            db.execute("UPDATE policy SET available=?",(LIMIT-spent,))
        b=activate(ledger,b.project,4)
        if spent==LIMIT-1:
            with pytest.raises(Denied):
                b.reserve("interview_facts",b"request",10,1200)
        else:
            t=b.reserve("interview_facts",b"request",10,1200)
            b.settle(t,b"request",Usage(500,0,10))
            other_spend=b.totals()["spent"]-spent


def test_all_operations_use_money_and_bind_receipts(tmp_path):
    from travel_planner.application.evaluation_budget import OUTPUT
    from travel_planner.application.inference_budget import cost
    b=activate(Ledger(tmp_path/"money"),"b"*64,4)
    b.slot.arm="agent"
    usage=Usage(800,200,15)
    for i,(op,ceiling) in enumerate(OUTPUT.items(),1):
        payload=op.encode()
        t=b.reserve(op,payload,100,ceiling)
        with pytest.raises(Denied):
            b.settle(t,b"another",usage)
        b.settle(t,payload,usage)
        b.settle(t,payload,usage)
        assert b.totals()["spent"]==i*cost(usage)


def test_interactive_renewal_at_historical_limit(tmp_path):
    from travel_planner.adapters.search import SearchRateLimited
    ledger=Ledger(tmp_path/"guest")
    project="b"*64
    first=activate(ledger,project,100)
    def search(b):
        ticket=b.reserve("research",b"query")
        b.settle(ticket,b"query",Usage(0,0,0))
    for _ in range(100):
        search(first)
    with pytest.raises(SearchRateLimited):
        search(first)
    with pytest.raises(Denied):
        activate(ledger,project,0)
    snapshot=ledger.fingerprint()
    renewed=activate(ledger,project,2,snapshot=snapshot)
    search(renewed)
    with pytest.raises(Denied):
        activate(ledger,project,2,snapshot=snapshot)
    search(first)
    with pytest.raises(SearchRateLimited):
        search(renewed)
    assert renewed.totals()["searches"]==102
    renewed.preflight()
    fresh=activate(Ledger(tmp_path/"new"),project,301)
    with fresh.ledger.transaction() as db:
        assert db.execute("SELECT credits FROM trial_policy").fetchone()[0]==301


@pytest.mark.parametrize("status",[401,429,503])
def test_dispatched_basic_failure_counts_once_without_blocking_inference(tmp_path,monkeypatch,status):
    import httpx
    from travel_planner.adapters.interactive import InteractiveGPT, InteractiveSearch
    from travel_planner.adapters.search import SearchRateLimited, AccessDenied
    from travel_planner.adapters.live_trial import LiveTrial
    budget=activate(Ledger(tmp_path/"guest"),"b"*64,3)
    model=InteractiveGPT.__new__(InteractiveGPT)
    model.budget,model.used,model.search_key=budget,set(),"offline"
    def fail(self,url,raw,end,ticket):
        self.admit(url,raw,ticket)
        httpx.Response(status,request=httpx.Request("POST",url)).raise_for_status()
    monkeypatch.setattr(LiveTrial,"post",fail)
    with pytest.raises(AccessDenied if status==401 else SearchRateLimited):
        InteractiveSearch(model).search("public museums",limit=5,timeout=10)
    assert budget.totals()["searches"]==1
    budget.preflight()
