import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import httpx
import pytest

from travel_planner.adapters.evaluation import Evaluation, ModelResponseError
from travel_planner.application.evaluation_budget import EvaluationBudget, Slot
from travel_planner.application.inference_budget import reconcile, RATE, USD, summary
from travel_planner.repositories.inference_ledger import Ledger, Denied
from travel_planner.contracts import Usage


def budget(tmp_path):
    ledger=Ledger(tmp_path/"test")
    ledger.initialize("test")
    reconcile(ledger,"test",0,5*USD,int(time.time())+600,RATE,isolated=True)
    b=EvaluationBudget(ledger,"test",Slot("busan","agent","fresh","1"*32))
    b.initialize(100)
    return b


def test_hold_replay_scope_and_expiry(tmp_path,monkeypatch):
    b=budget(tmp_path)
    data=b"test"
    key=b.reserve("proposal",data,24000,6000)
    assert b.totals()["held"]==45000000
    for invalid in (Usage(24001,0,6000),Usage(1,1,6001),None):
        with pytest.raises(Denied):
            b.settle(key,data,invalid)
    with pytest.raises(Denied):
        b.settle(key,b"changed",Usage(1,0,1))
    with pytest.raises(Denied):
        b.reserve("research",b"query")
    b.settle(key,data,Usage(100,10,100))
    b.settle(key,data,Usage(100,10,100))
    assert b.totals()["spent"]==518250
    with b.ledger.transaction() as db:
        assert summary(db)["calls"]==0
    with pytest.raises(Denied):
        b.reserve("proposal",data,20,20)
    for other in (replace(b.slot,session="2"*32),replace(b.slot,city="mendoza")):
        with pytest.raises(Denied):
            EvaluationBudget(b.ledger,"test",other).reserve("research",b"q")
    monkeypatch.setattr(time,"time",lambda:10**11)
    with pytest.raises(Denied):
        b.reserve("research",b"q")


def test_concurrent_admission(tmp_path):
    b=budget(tmp_path)
    def reserve(i):
        try:
            return b.reserve("research",str(i).encode())
        except Denied:
            return None
    with ThreadPoolExecutor(4) as pool:
        assert sum(bool(k) for k in pool.map(reserve,range(6)))==1
    assert b.totals()["pending"]==1


def test_search_budget_and_live_denial(tmp_path,agent_case):
    b=budget(tmp_path)
    with pytest.raises(ModelResponseError):
        Evaluation(None,b)
    for i in range(9):
        raw=str(i).encode()
        b.settle(b.reserve("research",raw),raw,Usage(0,0,0))
    with pytest.raises(Denied):
        b.reserve("research",b"extra")
    with pytest.raises(Denied):
        b.initialize(100)
    with pytest.raises(Denied):
        b.reserve("proposal",b"excess",24001,6000)
    b.ledger.anchor.write_text("rollback")
    with pytest.raises(Denied):
        b.reserve("proposal",b"x",1,1)


def test_cumulative_limits(tmp_path):
    b=budget(tmp_path)
    for i in range(10):
        raw=str(i).encode()
        b.settle(b.reserve("proposal",raw,24000,2400),raw,Usage(24000,0,2400))
    assert b.totals()["spent"]==288000000
    with pytest.raises(Denied):
        b.reserve("decision",b"extra",1,1)


def test_24_slots_and_six_city_search_envelope(tmp_path):
    from travel_planner.application.evaluation_budget import DAYS
    first=budget(tmp_path)
    for i,(city,arm,condition) in enumerate(
            (c,a,k) for c in DAYS for a in ("agent","legacy") for k in ("matched","fresh")):
        slot=Slot(city,arm,condition,f"{i+1:032x}")
        b=EvaluationBudget(first.ledger,"test",slot)
        if condition=="fresh":
            for j in range(slot.searches):
                raw=f"q{j}".encode()
                b.settle(b.reserve("research",raw),raw,Usage(0,0,0))
        else:
            with pytest.raises(Denied):
                b.reserve("research",b"denied")
        op="decision" if arm=="agent" else "live_venues"
        b.settle(b.reserve(op,b"model",100,100),b"model",Usage(100,0,100))
    assert first.totals()==dict(calls=124,spent=24*525000,held=0,pending=0,searches=100)


def test_duplicate_receipt_freezes_admission(tmp_path):
    b=budget(tmp_path)
    key=b.reserve("decision",b"x",100,100)
    b.settle(key,b"x",Usage(50,0,50))
    with pytest.raises(Denied):
        b.settle(key,b"x",Usage(51,0,50))
    with pytest.raises(Denied):
        b.preflight()


def test_no_automatic_retry_after_unknown_charge(tmp_path,agent_case):
    b=budget(tmp_path)
    requests=[]
    def mock(req):
        requests.append(req.url.path)
        if req.url.path.endswith("input_tokens"):
            return httpx.Response(200,json=dict(input_tokens=1000))
        raise httpx.ReadTimeout("synthetic")
    adapter=Evaluation(httpx.MockTransport(mock),b)
    for _ in range(2):
        with pytest.raises(ModelResponseError):
            adapter.structured([],{},"decision",20)
    assert requests==["/v1/responses/input_tokens","/v1/responses"]
    assert b.totals()["held"]==9750000


def test_redaction_before_counting(tmp_path,agent_case):
    b=budget(tmp_path)
    adapter=Evaluation(httpx.MockTransport(lambda request:pytest.fail("unexpected dispatch")),b)
    for item in ("user@example.org","Bearer offline","x"*131073):
        with pytest.raises(ModelResponseError):
            adapter.structured([dict(role="user",content=item)],{},"decision",5)
    assert b.totals()["calls"]==0
