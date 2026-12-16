import hashlib
import time
import pytest
from travel_planner.application.inference_budget import (
    Denied, RATE, Usage, reconcile, reserve, settle, report, USD)
from travel_planner.contracts import PreparedRequest
from travel_planner.repositories.inference_ledger import Ledger


def ready(path, prior=0):
    ledger = Ledger(path)
    ledger.initialize("project")
    reconcile(ledger,"project",prior,USD,int(time.time())+600,RATE,isolated=True)
    return ledger


def hold(ledger, step=0, phase="pilot"):
    return reserve(ledger,"project","a"*32,"busan","b"*32,step,f"{step:032x}",
                   PreparedRequest("live_venues",b"", hashlib.sha256(b"").hexdigest(),1200),phase)

def test_recovery(tmp_path):
    ledger = ready(tmp_path/"books")
    amount = hold(ledger)
    ledger = Ledger(ledger.root)
    assert report(ledger)["held"] == amount
    with pytest.raises(Denied):
        hold(ledger,1)
    settle(ledger,"0"*32,None)
    for _ in range(2):
        settle(ledger,"0"*32,Usage(3,1,2))
    assert report(ledger)["settled"] == 10575
    with pytest.raises(Denied):
        hold(ledger)
    with pytest.raises(Denied):
        hold(ledger,1,"demo")
    with pytest.raises(Denied):
        settle(ledger,"0"*32,Usage(3,1,3))
    assert report(ledger)["frozen"]


def test_integrity(tmp_path):
    ledger = ready(tmp_path/"ledger",15*USD)
    with pytest.raises(Denied):
        hold(ledger)
    ledger.path.rename(tmp_path/"old")
    with pytest.raises(Denied):
        report(ledger)
    ledger.path.touch(mode=0o600)
    with pytest.raises(Denied):
        report(ledger)
    with pytest.raises(FileExistsError):
        ledger.initialize("project")


def race(path):
    try:
        return hold(Ledger(path))
    except Denied:
        return 0


def test_processes(tmp_path):
    import multiprocessing
    ledger = ready(tmp_path/"ledger")
    with multiprocessing.get_context("spawn").Pool(2) as pool:
        assert sum(pool.map(race,[ledger.root]*2)) == 17_400_000


def test_stale(tmp_path):
    ledger = ready(tmp_path/"ledger")
    with pytest.raises(Denied):
        reconcile(ledger,"project",0,USD,1,RATE,isolated=True)
    with pytest.raises(Denied):
        reconcile(ledger,"project",0,USD,int(time.time())+600,"old",isolated=True)


def test_caps_and_consistency(tmp_path):
    ledger = ready(tmp_path/"books")
    reconcile(ledger,"project",0,17_399_999,int(time.time())+90,RATE,isolated=True)
    with pytest.raises(Denied):
        hold(ledger)
    reconcile(ledger,"project",0,USD,int(time.time())+90,RATE,isolated=True)
    hold(ledger)
    with pytest.raises(Denied):
        settle(ledger,"0"*32,Usage(16001,0,1200))
    assert report(ledger)["frozen"] and report(ledger)["held"]==17_400_000
    with pytest.raises(Denied):
        hold(ledger,1)


def test_unsent_and_stale(tmp_path,monkeypatch):
    ledger = ready(tmp_path/"books")
    hold(ledger)
    settle(ledger,"0"*32,None,proven_unsent=True)
    assert report(ledger)["held"] == report(ledger)["settled"] == 0
    now = time.time()
    monkeypatch.setattr(time,"time",lambda: now+1000)
    with pytest.raises(Denied):
        hold(ledger,1)


def test_all_city_slots(tmp_path):
    ledger = ready(tmp_path/"books")
    for index,city in enumerate(("tromso","mendoza","busan")):
        for step in range(17):
            op = "live_venues" if step<12 else "interview_facts"
            request = PreparedRequest(op,b"{}",hashlib.sha256(b"{}").hexdigest(),1200)
            attempt = f"{index*17+step:032x}"
            reserve(ledger,"project","a"*32,city,str(index)*32,step,attempt,request)
            settle(ledger,attempt,Usage(16000,0,1200))
        with pytest.raises(Denied):
            reserve(ledger,"project","a"*32,city,str(index)*32,17,"f"*32,request)
    assert report(ledger)["settled"] == 887_400_000


def test_revised_caps_apply_across_independent_runs(tmp_path, monkeypatch):
    import travel_planner.application.inference_budget as policy
    assert (policy.PROJECT,policy.DEVELOPMENT,policy.EVALUATION,policy.DEMONSTRATIONS,
            policy.SAFETY,policy.PILOT,policy.CITY)==tuple(x*USD for x in (30,15,5,5,5,3,1))
    ledger = ready(tmp_path/"ledger")
    request = PreparedRequest("live_venues",b"{}",hashlib.sha256(b"{}").hexdigest(),1200)
    def attempt(index,city):
        return reserve(ledger,"project",str(index)*32,city,str(index)*32,0,
                       str(index)*32,request)
    for i in range(3):
        attempt(i,"busan")
        settle(ledger,str(i)*32,Usage(100,50,10))
    with pytest.raises(Denied):
        attempt(3,"busan")
    assert len(report(ledger)["itineraries"])==3
    monkeypatch.setattr(policy,"PILOT",17_400_000)
    with pytest.raises(Denied):
        attempt(4,"tromso")
    monkeypatch.setattr(policy,"PILOT",3*USD)
    monkeypatch.setattr(policy,"CITY",17_399_999)
    with pytest.raises(Denied):
        attempt(4,"tromso")


def test_unsettled_agent_request_survives_reopen(tmp_path):
    from scripts.interactive_gpt import activate
    from travel_planner.application.evaluation_budget import OUTPUT
    from types import SimpleNamespace
    ledger=Ledger(tmp_path/"agent-only")
    project="a"*64
    budget=activate(ledger,project,3)
    budget.slot=SimpleNamespace(arm="agent",session="b"*32)
    budget.reserve("proposal",b"isolated",240,OUTPUT["proposal"])
    with pytest.raises(Denied):
        activate(Ledger(ledger.root),project,3)
    with ledger.transaction() as db:
        assert db.execute("SELECT COUNT(*) FROM trial_calls WHERE settled=0").fetchone()[0]==1
