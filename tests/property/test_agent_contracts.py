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
