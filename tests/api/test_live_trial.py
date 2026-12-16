"""Admission and browser boundary checks only. Never dispatch to providers."""
import json
import pytest
from hypothesis import given, strategies as st
from fastapi.testclient import TestClient
from travel_planner.adapters.live_trial import LiveTrial, SEARCH, RESPONSES, capacity, public_rows
from travel_planner.repositories.inference_ledger import Denied
from scripts.evaluate_813 import HOST, server, Study
from tests.unit.test_evaluation_budget import budget


@given(st.integers(0,1000),st.integers(0,1000))
def test_free_capacity(key,account):
    data = dict(account=dict(current_plan="Free",plan_limit=1000,plan_usage=account,paygo_usage=0),
                key=dict(limit=1000,usage=key))
    assert capacity(data)==1000-max(key,account)
    data["account"]["paygo_usage"] = 1
    with pytest.raises(Denied):
        capacity(data)


def test_sanitize():
    rows = list(public_rows([dict(title="Visit",url="https://example.org/menu?ref=123",
                                  content="Lunch EUR 12 email a@example.org")]))
    assert rows==[dict(title="Visit",url="https://example.org/menu",content="Lunch EUR 12 email [redacted]")]


def test_no_live_in_tests(tmp_path):
    b = budget(tmp_path)
    with pytest.raises(Denied):
        LiveTrial(b,None,None)
    obj = object.__new__(LiveTrial)
    obj.budget,obj.used = b,set()
    raw = json.dumps(dict(search_depth="basic",auto_parameters=False)).encode()
    ticket = b.reserve("research",raw)
    with pytest.raises(Denied):
        obj.admit(SEARCH,raw+b" ",ticket)
    obj.admit(SEARCH,raw,ticket)
    with pytest.raises(Denied):
        obj.admit(SEARCH,raw,ticket)
    with pytest.raises(Denied):
        obj.admit(RESPONSES,b'{"model":"other"}',ticket)


def test_browser_isolation(tmp_path,monkeypatch):
    from scripts import evaluate_813 as runner
    from travel_planner.adapters.evaluation import Evaluation
    import httpx
    def mock(budget,log,places):
        return Evaluation(httpx.MockTransport(lambda req: pytest.fail("Unexpected call")),budget)
    monkeypatch.setenv("TRAVEL_PROFILE","evaluation")
    monkeypatch.setenv("TRAVEL_OFFLINE_AGENT","1")
    monkeypatch.setattr(runner,"LiveTrial",mock)
    monkeypatch.setattr(runner,"ROOT",tmp_path)
    b = budget(tmp_path)
    monkeypatch.setattr(runner,"cases",lambda: [("tromso",{},["approved"])])
    study = Study(b.ledger,b.project,b"")
    study.advance()
    with TestClient(server(study),base_url="http://"+HOST) as c:
        assert "tromso" in c.get("/trial").text
        assert c.get("/").status_code==200
        assert c.get("/sample/session").is_success
        assert "trial813_session" in c.cookies and "sample_session" not in c.cookies
        assert c.get("/sample/saved").json()==[]
        assert c.post("/advance?case=tromso").status_code==403
        assert c.post("/sample/interview",json={"message":"outside"},headers={"origin":"http://"+HOST}).status_code==403


def test_resume_refuses_wrong_checkpoint(tmp_path):
    from scripts.evaluate_813 import continue_unused
    b = budget(tmp_path)
    with pytest.raises(Denied):
        continue_unused(b.ledger,b.project,100,reviewed=True)
    assert b.totals()["calls"]==0


def test_round_down_partial_capacity():
    data = dict(account=dict(current_plan="Free",plan_limit=1000,plan_usage=900.2,paygo_usage=0),
                key=dict(limit=None,usage=10))
    assert capacity(data)==99
    data["account"]["plan_usage"]=True
    with pytest.raises(Denied):
        capacity(data)


def test_v1_launch_is_inert_and_records_are_separate(tmp_path,monkeypatch):
    from scripts import evaluate_813 as runner
    monkeypatch.setattr(runner,"ROOT",tmp_path)
    monkeypatch.setattr(runner,"remaining",lambda key: pytest.fail("No live calls before review"))
    for args in ([],["--continue-unused"]):
        monkeypatch.setattr(runner.sys,"argv",["evaluate_813.py",*args])
        with pytest.raises(SystemExit,match="paused"):
            runner.run()
    (tmp_path/"study.jsonl").write_text("original")
    runner.record("study","test")
    assert (tmp_path/"study.jsonl").read_text()=="original"
    assert json.loads((tmp_path/"v2-study.jsonl").read_text())["version"]=="v2"


def test_supplemental_is_unique_and_limited_to_tromso(tmp_path):
    from dataclasses import replace
    from travel_planner.application.evaluation_budget import EvaluationBudget
    from travel_planner.contracts import Usage
    b = budget(tmp_path)
    slot = replace(b.slot,city="tromso",condition="supplemental")
    for bad in (replace(slot,city="busan"),replace(slot,arm="legacy")):
        with pytest.raises(Denied):
            bad.validate()
    extra = EvaluationBudget(b.ledger,b.project,slot)
    extra.settle(extra.reserve("research",b"fresh"),b"fresh",Usage(0,0,0))
    with pytest.raises(Denied):
        EvaluationBudget(b.ledger,b.project,replace(slot,session="3"*32)).preflight()
    EvaluationBudget(b.ledger,b.project,replace(slot,session="4"*32,condition="fresh")).preflight()


def test_natural_turns_are_separate():
    from scripts.evaluate_813 import BROWSER, browser_turns
    from types import SimpleNamespace
    for city in BROWSER:
        study = SimpleNamespace(cases=[(city,{},["technical"])],index=0,natural=True)
        turns = browser_turns(study)
        assert turns[-1]=="Yes" and len(turns)==len(set(turns))
        assert all(word not in " ".join(turns) for word in
                   ("technical","Time zone","/","USD","EUR","IDR"))


def test_missing_pair_rejects_active_run_and_prior_dispatch(tmp_path,monkeypatch):
    from scripts import evaluate_813 as runner
    b = budget(tmp_path)
    monkeypatch.setattr(runner,"ROOT",b.ledger.root)
    runner.record("study","resume",browser_hash=runner.digest(runner.BROWSER))
    for event in (None,"end","fallback_packet"):
        if event:
            runner.record("study",event)
        with pytest.raises(Denied):
            runner.finish_pair(b.ledger,b.project,100)
    assert b.totals()["calls"]==0
