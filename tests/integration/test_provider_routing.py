import time
import pytest
from travel_planner.application.inference_budget import RATE, reconcile, report, USD
from travel_planner.repositories.inference_ledger import Ledger


def ready(path):
    ledger = Ledger(path)
    ledger.initialize("project")
    reconcile(ledger,"project",0,USD,int(time.time())+600,RATE,isolated=True)
    return ledger

import httpx
from travel_planner.application.inference import Pilot, invoke, prepare, ModelResponseError
from travel_planner.config import HOSTED_MODEL


def test_routing(tmp_path):
    ledger = ready(tmp_path/"ledger")
    calls = []
    def handle(req):
        calls.append(req)
        return httpx.Response(200,json=dict(model=HOSTED_MODEL,status="completed",
            usage=dict(input_tokens=2,output_tokens=1,total_tokens=3,input_tokens_details={"cached_tokens":0}),
            output=[dict(type="message",content=[dict(type="output_text",text="{}")])]))
    messages = [dict(role="system",content="check"),dict(role="user",content="fiction")]
    names = {0:"live_venues",1:"day_review",12:"interview_facts",13:"schedule_edits"}
    schema = {"type":"object","properties":{}}
    hashes = {i:prepare(messages,schema_name=name,schema=schema).digest for i,name in names.items()}
    def pilot():
        return Pilot(ledger,"project","a"*32,"busan","b"*32,hashes,httpx.MockTransport(handle))
    model = pilot()
    for name in names.values():
        assert invoke(model,messages,schema_name=name,schema=schema,remaining_seconds=20)=={}
    for invalid, rows in [(model,messages),(pilot(),messages),
                          (pilot(),[messages[0],dict(role="user",content="real traveler")])]:
        with pytest.raises(ModelResponseError):
            invoke(invalid,rows,schema_name="live_venues",schema=schema,remaining_seconds=20)
    assert len(calls)==4 and report(ledger)["settled"]==24000


def test_transport_failure_holds_budget(tmp_path):
    ledger = ready(tmp_path/"books")
    messages = [dict(role="system",content="check"),dict(role="user",content="fiction")]
    options = dict(schema_name="day_review",schema={"type":"object","properties":{}})
    digest = prepare(messages,**options).digest
    calls = []
    def timeout(req):
        calls.append(1)
        raise httpx.ReadTimeout("private")
    model = Pilot(ledger,"project","a"*32,"busan","b"*32,{0:digest},httpx.MockTransport(timeout))
    for _ in range(2):
        with pytest.raises(ModelResponseError):
            invoke(model,messages,**options,remaining_seconds=20)
    assert len(calls)==1 and report(ledger)["held"] == 13_800_000
    assert report(ledger)["outstanding"][0]["state"] == "uncertain"
