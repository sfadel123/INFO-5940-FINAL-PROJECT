from hypothesis import given, strategies as st
from pydantic import ValidationError
import pytest
from travel_planner.contracts import Proposal, ResearchRequest


@given(st.integers(min_value=0,max_value=725), st.integers(min_value=0,max_value=25),
       st.sampled_from(["공원","Parque San Martín","Tromsø","", "a"*161]))
def test_round_trip_and_boundaries(minutes,hour,query):
    data=dict(visits=[dict(candidate="park",day="2027-01-03",start=f"{hour:02}:00",minutes=minutes,meal="None")])
    if hour>23 or not 5<=minutes<=720:
        with pytest.raises(ValidationError):
            Proposal.model_validate(data)
    else:
        plan=Proposal.model_validate(data)
        assert Proposal.model_validate_json(plan.model_dump_json())==plan
    if not 1<=len(query)<=160:
        with pytest.raises(ValidationError):
            ResearchRequest(query=query,language="es",purpose="activity")
    else:
        req=ResearchRequest(query=query,language="es",purpose="activity")
        assert ResearchRequest.model_validate_json(req.model_dump_json())==req


@given(st.integers(1,12),st.integers(0,100000),st.sampled_from(["공원","Tromsø","Jardín Botánico"]),
       st.sampled_from(["person","party"]))
def test_evidence_and_party_price(size,cents,name,basis):
    from decimal import Decimal
    from datetime import date, datetime, timezone
    from travel_planner.contracts import CandidateEvidence
    from travel_planner.coordinator import SampleTrips
    from travel_planner.application.planning_tools import FixtureTools
    amount=str(Decimal(cents)/100)
    passage=f"{name} USD {amount} per {basis}"
    evidence=CandidateEvidence(candidate="a",title=name,evidence=passage,url="https://example.org/a",
                               retrieved_at=datetime.now(timezone.utc),offer="a")
    assert CandidateEvidence.model_validate_json(evidence.model_dump_json())==evidence
    p=SampleTrips._preferences(dict(destination="Busan",zone="Asia/Seoul",start=date.today(),end=date.today(),
                                  party_size=size))
    row=dict(title=name,url=evidence.url,destination=p.destination,passage=passage,
             offer=dict(low=amount,basis=basis,currency="USD"))
    tools=FixtureTools(p,{},dict(venues={"a":row}),known=["a"])
    assert Decimal(tools.quote("a")["party"])*100==cents*(size if basis=="person" else 1)
    row["destination"]="Other"
    with pytest.raises(ValueError):
        tools.quote("a")


@given(st.sampled_from(["Parque San Martín","미술관","Tromsø","თბილისი","高雄"]),
       st.integers(min_value=0,max_value=1_000_000))
def test_nomination_round_trip_and_localized_amount(title,cents):
    from decimal import Decimal
    from travel_planner.contracts import InspectEvidence
    from travel_planner.currency.offers import number
    text=f"{Decimal(cents)/100:,.2f}".translate(str.maketrans(".,",",."))
    assert number(text)==Decimal(cents)/100
    price=f"ARS {text} por persona"
    listing=dict(name=title,source="s1",address=None,hours=None,aliases=[],meeting=None,
                 evidence=title+" "+price,includes=None,price=price)
    args=InspectEvidence(request=dict(listings=[listing],interests=["art"],category="activities",
                                      reason="A break for art lovers."))
    assert InspectEvidence.model_validate_json(args.model_dump_json())==args
    with pytest.raises(ValidationError):
        InspectEvidence(request=dict(listings=[dict(listing,amount=cents)],interests=["art"],
                                     category="activities",reason="A break for art lovers."))


@given(st.integers(1,8),st.integers(0,4))
def test_cohort_and_scoped_need_roundtrip(adults,children):
    from travel_planner.application.trip_state import apply_turn,active
    from travel_planner.contracts import TravelerTurn
    def turn(facts,changes):
        return TravelerTurn.model_validate(dict(intent="update",reply="Review",
            facts=facts,needs=changes,changes=[]))
    n=dict(field="interests",value="ceramics",strength="tentative",scope="trip",frequency=None,replaces=None)
    original=apply_turn(None,turn(dict(adults=adults,children=children),[n]))
    update=turn(dict(children=0),[dict(n,replaces="n1_0",strength="required",value="weaving")])
    revised=apply_turn(original,TravelerTurn.model_validate_json(update.model_dump_json()))
    assert original["facts"]["party_size"]==adults+children
    assert revised["facts"]["party_size"]==adults
    assert revised["retired"]==["n1_0"] and "ceramics" not in str(active(revised))
    with pytest.raises(ValueError):
        apply_turn(revised,update)


@given(st.integers(1,12),st.integers(0,99999999),st.booleans(),st.booleans(),
       st.sampled_from([None,1,2,3,4]),st.sampled_from(["person","group"]))
def test_typed_turn_to_trip_contract(size,cents,strict,approximate,count,basis):
    from decimal import Decimal
    from travel_planner.contracts import TravelerTurn
    from travel_planner.application.turn_validation import decode_turn,stage
    from travel_planner.application.conversation import details_for
    from travel_planner.coordinator import SampleTrips
    total = str(Decimal(cents)/100)
    turn = TravelerTurn(intent="update",reply="Review",changes=[],
        facts=dict(destination="Lima, Peru",zone="America/Lima",start="2031-04-01",end="2031-04-02",
                   adults=size,children=0,activities_per_day=count,basis=basis,
                   overall=total,activities=total,food="0",lodging="0",lodging_status="booked",
                   approximate=approximate,hard_limit=strict),
        needs=[dict(replaces=None,field="interests",value="tejidos",strength="wish",frequency="ongoing",
                    scope="trip",quantity=2,cadence="during the trip")])
    parsed,errors=decode_turn(turn.model_dump(mode="json"))
    assert not errors and parsed==turn==TravelerTurn.model_validate_json(turn.model_dump_json())
    staged=stage(None,parsed,errors)
    details=details_for(SampleTrips,staged)
    assert not errors and details["party_size"]==size and details["currency"]=="USD"
    assert details["activities_per_day"]==count and details["mode"]=="mixed"
    assert details["hard_limit"] is strict and staged["facts"]["approximate"] is approximate
    assert staged["needs"]["n1_0"]["quantity"]==2
    assert Decimal(details["total_budget_per_person"])*(size if basis=="group" else 1)<=Decimal(total)


@pytest.mark.parametrize("key,value",[("activities_per_day","slow"),("hard_limit","false"),
    ("adults",True),("party_size",2.0),("mode","unknown"),("overall","€1.500,00"),
    ("arrival_time","25:60"),("budget_style",1),("currency","$"),("start","today")])
def test_bad_representation_has_local_path(key,value):
    from travel_planner.application.turn_validation import decode_turn,stage
    turn,errors=decode_turn(dict(intent="update",reply="Review",facts={key:value,"lodging_status":"needed"},
        changes=[],needs=[]))
    state=stage(None,turn,errors)
    assert errors[0]["field"]=="facts."+key and errors[0]["received"]==type(value).__name__
    assert state["facts"]["lodging_status"]=="needed" and key not in state["facts"]


def test_strict_wire_and_tool_domains():
    from datetime import date
    from types import SimpleNamespace
    from travel_planner.contracts import (TravelerTurn,Lookup,Passage,SupportedCandidate,CandidateBatch,
        GeographyRequest,Inspection,CostRequest)
    from travel_planner.application.discovery import interactive_schema
    def closed(node):
        if isinstance(node,dict):
            if node.get("type")=="object":
                assert set(node["required"])==set(node["properties"])
                assert node["additionalProperties"] is False
            for v in node.values():
                closed(v)
        elif isinstance(node,list):
            for v in node:
                closed(v)
    from travel_planner.contracts import ChatUpdate
    chat=ChatUpdate.wire_schema()
    closed(chat)
    assert not {"question_for","intent","changes"}.intersection(chat["properties"])
    assert not {"start","end"}.intersection(chat["$defs"]["ChatFacts"]["properties"])
    schema=TravelerTurn.wire_schema()
    closed(schema)
    facts=schema["$defs"]["FactPatch"]["properties"]
    for field,kind in dict(party_size="integer",activities_per_day="integer",approximate="boolean",
                            hard_limit="boolean",adults="integer").items():
        assert [v["type"] for v in facts[field]["anyOf"]]==[kind,"null"]
    tools=SimpleNamespace(known={"venue_id"},visible={"source_id"},context={"needs":{"n1_1":{}}},
                          prefs=SimpleNamespace(start=date(2031,2,1),end=date(2031,2,2)))
    for typ in (Lookup,Passage,SupportedCandidate,CandidateBatch,GeographyRequest,Inspection,CostRequest,Proposal):
        spec=interactive_schema(typ,tools)
        closed(spec)
        for node in [spec,*spec.get("$defs",{}).values()]:
            for k,v in node["properties"].items():
                if k=="purpose":
                    assert "baseline" not in v["enum"]
                if k=="day":
                    assert v["enum"]==["2031-02-01","2031-02-02"]
                if k in ("source","need","candidate","offers","candidates"):
                    part=v.get("items",v)
                    if "$ref" not in part:
                        assert part["enum"]==[{"source":"source_id","need":"n1_1"}.get(k,"venue_id")]


@given(st.data())
def test_schema_generated_fact_patch_reaches_confirmation(data):
    """Sample the wire domains first, independently of the fixture builder."""
    from travel_planner.contracts import TravelerTurn
    from travel_planner.application.turn_validation import decode_turn,stage
    from travel_planner.application.conversation import details_for
    from travel_planner.application.trip_state import confirmation
    from travel_planner.coordinator import SampleTrips
    defs=TravelerTurn.wire_schema()["$defs"]
    facts={}
    for name,spec in defs["FactPatch"]["properties"].items():
        node=spec["anyOf"][0]
        facts[name]=None
        if "enum" in node:
            options=[v for v in node["enum"] if v!="unknown"]
            facts[name]=data.draw(st.sampled_from(options))
        elif node["type"]=="integer" and name not in ("adults","children"):
            facts[name]=data.draw(st.integers(node["minimum"],node["maximum"]))
        elif node["type"]=="boolean":
            facts[name]=data.draw(st.one_of(st.none(),st.booleans()))
    facts.update(destination="Osaka, Japan",zone="Asia/Tokyo",start="2032-07-21",end="2032-07-21",
        overall="15000",lodging="0",food="8000",activities="7000",currency="JPY")
    freq=data.draw(st.sampled_from(defs["NeedChange"]["properties"]["frequency"]["anyOf"][0]["enum"]))
    needs=[dict(field="interests",strength="wish",scope="trip",frequency=freq,value="浮世絵",replaces=None,
                cadence=None,quantity=None)]
    parsed,errors=decode_turn(dict(intent="update",facts=facts,question_for=None,clear=[],changes=[],
                                   reply="Review",needs=needs))
    state=stage(None,parsed,errors)
    assert not errors
    details=details_for(SampleTrips,state)
    assert details["mode"]==facts["mode"] and details["activities_per_day"]==facts["activities_per_day"]
    assert confirmation(state)["essentials"]["currency"]=="JPY"


def test_invalid_need_does_not_remove_valid_sibling():
    from travel_planner.application.turn_validation import decode_turn,stage
    n=dict(field="interests",strength="wish",scope="trip",frequency="general",value="crafts",replaces=None)
    turn,errors=decode_turn(dict(intent="update",facts=dict(pace="easy"),changes=[],reply="Review",
                                  needs=[dict(n,quantity="several"),dict(n,value="textiles")]))
    staged=stage(None,turn,errors)
    assert errors[0]["field"]=="needs.0.quantity"
    assert [v["value"] for v in staged["needs"].values()]==["textiles"]
    assert staged["facts"]["pace"]=="easy"
