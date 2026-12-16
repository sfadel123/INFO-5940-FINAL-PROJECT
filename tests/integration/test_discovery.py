from datetime import datetime, timezone
import json
from types import SimpleNamespace
import pytest
from travel_planner.application.discovery import DiscoveryTools
from travel_planner.coordinator import SampleTrips
from travel_planner.contracts import Lookup, InspectEvidence, Proposal, GeographyRequest


def listing(source, name="Parque 잎", price="ARS 1.234,50 por persona"):
    return dict(source=source,name=name,aliases=[],address="Calle 123",meeting=None,hours=None,
                price=price,includes=None,evidence=f"## {name}\nCalle 123\n{price}")


def nomination(*claims):
    return InspectEvidence(request=dict(listings=list(claims),category="activities",interests=["parks"],
                                       reason="Take a shady garden break between galleries."))


def discover(agent_case,price="ARS 1.234,50 por persona"):
    prefs=SampleTrips.check_details(agent_case.details)
    item=listing("test",price=price)
    packet=[dict(url="https://example.org/garden",title="Gardens",content="x"*1800+"\n"+item["evidence"]+
        "\n## Other place\nUSD 30 per person")]
    adapter=SimpleNamespace(budget=SimpleNamespace(slot=SimpleNamespace(searches=9,condition="matched")),trace=[])
    tools=DiscoveryTools(adapter,prefs,dict(preferences=agent_case.details),dict(packet=packet,venues={}),
        owner="a",trip_id="b",retrieved=datetime.now(timezone.utc))
    result=tools.research(Lookup(query="parques",language="es",purpose="activity",page=0))
    source=result["sources"][0]
    assert source["truncated"] and item["name"] not in source["excerpt"]
    sid=source["source"]
    assert item["evidence"] in tools.inspect_venue(InspectEvidence(request=dict(source=sid,offset=1800)))["text"]
    return tools,listing(sid,price=price)


def test_long_source_unseen_location_and_facts(agent_case):
    tools,claim=discover(agent_case)
    for bad in [dict(address="fake"),dict(name="unrelated"),dict(price="USD 30 per person"),
                dict(source="bad"),dict(includes="lunch")]:
        assert tools.inspect_venue(nomination({**claim,**bad}))["status"]=="conflict"
    assert not tools.known
    result=tools.inspect_venue(nomination(claim))
    key=result["candidate"]
    assert tools.quote(key)["low"]=="2469.00" and tools.quote(key)["party"] is None
    tools.catalog.update(consent=True,locations={"Parque 잎, Calle 123, Mendoza, Argentina":[
        dict(name="Parque 잎",display_name="Parque 잎, Mendoza, Argentina",lat=-32,lon=-68)]})
    day=agent_case.details["start"]
    tools.check_geography(GeographyRequest(candidates=[key],day=day,mode="walking"))
    proposal=Proposal(visits=[dict(candidate=key,day=day,start="10:00",minutes=65,meal="None")])
    assert tools.validate_itinerary(proposal)["status"]=="ok"
    plan=tools.projection
    assert plan["location"]["coordinates"]==[-32.0,-68.0]
    assert plan["planning_ranges"]["ARS"]["total"]["party"]==["2469.00"]*2
    assert plan["cost_summary"]["total"]["unknown"]==1
    assert "shady garden" in plan["intro"]["description"]


@pytest.mark.parametrize("price,kind",[
    ("From NOK 2 350 per person","from"),("₩12,000–15,000 per person","range"),
    ("USD 4 per child","published"),("USD 25 family ticket","published"),
    ("Free admission","free"),("2026 winter NOK 100 per person","published")])
def test_evidence_prices(agent_case,price,kind):
    tools,claim=discover(agent_case,price)
    result=tools.inspect_venue(nomination(claim))
    assert result["offers"][0]["kind"]==kind
    q=tools.quote(result["candidate"])
    if kind=="published":
        assert q is None
    elif kind=="from":
        assert q["high"] is None
    elif kind=="range":
        assert (q["low"],q["high"])==("24000","30000")
    else:
        assert q["party"]=="0.00"


def test_cited_multilingual_correction_and_inquiry():
    from travel_planner.application.advisor import merge
    facts={"interests":["arte","parques"],"party_size":3}
    state={}
    changed,_=merge(facts,dict(intent="change",avoid=["arte"],interests=["jardines","museos"]),
                    "Sin arte. Prefiero jardines.",state,[],agent=True)
    assert changed["interests"]==["parques","jardines"] and changed["avoid"]==["arte"]
    saved,_=merge(changed,dict(intent="ask",party_size=5,interests=["arte"]),
                  "¿Cuánto cuesta para cinco?",state,[],agent=True)
    assert saved==changed and state["inquiry"]


def test_reject_wrong_branch_and_retain_provenance(agent_case):
    tools,claim=discover(agent_case)
    second=dict(claim,source="other",address="Other 33",
                evidence=claim["evidence"].replace("Calle 123","Other 33"))
    tools.sources["other"]=dict(title="Guide",url="https://example.org/b",snippet=second["evidence"])
    assert tools.inspect_venue(nomination(claim,second))["status"]=="conflict"
    second.update(address=None,evidence="## Parque 잎\nOpen daily",hours="Open daily",price=None)
    tools.sources["other"]["snippet"]=second["evidence"]
    key=tools.inspect_venue(nomination(claim,second))["candidate"]
    row=tools.venue(key)
    assert len(row["sources"])==2 and row["hours"]=="Open daily"
    assert row["selected"]["source"]==row["sources"][0]
