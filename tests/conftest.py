"""Shared fixtures are local and synthetic."""

import pytest


@pytest.fixture(autouse=True)
def isolate_search_credentials(monkeypatch, tmp_path):
    from travel_planner import tavily_config
    for name in ("TAVILY_API_KEY", "TRAVEL_TAVILY_KEYLESS", "TRAVEL_CACHED_ONLY",
                 "TRAVEL_REQUIRE_AUTHENTICATED"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tavily_config, "key_path", lambda: tmp_path / "private" / "tavily.key")

# Install before collection, including imports that predate fixture setup.
import os
import socket
import ipaddress

for name in list(os.environ):
    if name.startswith(("OPENAI_", "TRAVEL_INFERENCE_", "TRAVEL_HOSTED_")):
        os.environ.pop(name)


def deny_external(event, args):
    if event not in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        return
    if event == "socket.getaddrinfo":
        host = args[0]
    else:
        if args[0].family == socket.AF_UNIX:
            return
        host = args[1][0]
    if host in (None, "localhost", b"localhost"):
        return
    try:
        if ipaddress.ip_address(host).is_loopback:
            return
    except ValueError:
        pass
    raise PermissionError("Offline suite blocks external traffic")


import sys
sys.addaudithook(deny_external)


@pytest.fixture
def agent_case(monkeypatch):
    import httpx
    import json
    from datetime import date, timedelta
    from types import SimpleNamespace
    from travel_planner.config import HOSTED_MODEL
    from travel_planner.adapters.openai_responses import OfflineResponses
    monkeypatch.setenv("TRAVEL_PROFILE","evaluation")
    monkeypatch.setenv("TRAVEL_OFFLINE_AGENT","1")
    case = SimpleNamespace(queue=[],inputs=[])
    day = str(date.today()+timedelta(days=15))
    dest = "Mendoza, Argentina"
    case.details = dict(destination=dest,zone="America/Argentina/Mendoza",start=day,end=day,
        party_size=2,interests=["parks"],budget_style="moderate",lodging_booked=True,use_live_sources=True)
    venues = {}
    def add(key,title,topic,**fields):
        passage = " ".join([title,topic,*fields.get("aliases",[]),fields.get("address",""),
                            *fields.get("includes",[]),"USD 10 per person"])
        venues[key]=dict(title=title,destination=dest,url="https://example.org/"+key,
                         passage=passage,topics=[topic],offer=dict(currency="USD",low="10",basis="person"),**fields)
    add("park","Parque Rosedal","parks",aliases=["Rose Garden"],address="11 Verde")
    add("art","Galería Azul","art")
    add("alias","Rose Garden","parks",address="11 Verde")
    add("class","Casa Cocina","cooking",includes=["dinner"])
    add("food","M Bistro","dining",category="food")
    rows = [dict(title=v["title"],url=v["url"],content=v["passage"]) for v in venues.values()]
    case.catalog = dict(venues=venues,queries={(dest,"es","visitas"):rows})
    def reply(req):
        case.inputs.append(json.loads(req.content)["input"])
        response = case.queue.pop(0)
        if callable(response):
            response = response(case.inputs[-1])
        return httpx.Response(200,json=dict(model=HOSTED_MODEL,status="completed",output=[response]))
    case.transport=httpx.MockTransport(reply)
    case.offline=(OfflineResponses(case.transport),case.catalog)
    case.search=dict(type="function_call",call_id="a",name="research",
                     arguments=json.dumps(dict(query="visitas",language="es",purpose="activity")))
    def final(*stops):
        visits=[dict(candidate=k,day=day,start=t,minutes=60,meal="Dinner" if k=="food" else "None")
                for k,t in stops]
        return dict(type="message",content=[dict(type="output_text",text=json.dumps(dict(visits=visits)))])
    case.final=final
    return case
