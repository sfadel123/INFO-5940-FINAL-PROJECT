from datetime import date, timedelta
import pytest
from travel_planner.coordinator import SampleTrips
from travel_planner.application.planning_tools import FixtureTools
from travel_planner.contracts import CostRequest, GeographyRequest, ResearchRequest, Inspection


def test_scoped_research_geography_and_costs():
    day=date.today()+timedelta(days=10)
    dest="Mendoza, Argentina"
    p=SampleTrips.check_details(dict(start=day,end=day,destination=dest,zone="America/Argentina/Mendoza",
        party_size=5,interests=["art"],budget_style="moderate",lodging_booked=True))
    passage="Rosedal Parque San Martín (Mendoza) – Open 24/7. NOK 2350 per person."
    title="Rosedal Parque San Martín"
    url="https://example.org/list"
    catalog=dict(venues={"rose":dict(destination=dest,title=title,url=url,passage=passage,
        aliases=["Rosedal"],hours="Open 24/7",offer=dict(currency="NOK",low="2350",basis="person"))},
        queries={(dest,"es","parques"):[dict(title=title,content=passage,url=url)]})
    tools=FixtureTools(p,{},catalog)
    price=CostRequest(offers=["rose"])
    with pytest.raises(ValueError):
        tools.calculate_costs(price)
    query=ResearchRequest(query="parques",language="es",purpose="activity")
    assert tools.research(query)["sources"][0]["candidate"]=="rose"
    assert tools.inspect_venue(Inspection(candidate="rose",fields=["hours"]))["fields"]["hours"]=="Open 24/7"
    assert tools.calculate_costs(price)["amounts"]["rose"]["low"]=="11750"
    assert tools.calculate_costs(price)["amounts"]["rose"]["party"] is None
    catalog.update(rate_day=tools.today.isoformat(),rates={"USD":"1","NOK":"10"})
    rated=FixtureTools(p,{},catalog,known=["rose"])
    assert rated.calculate_costs(price)["known_total"]=="1175.00"
    geo=GeographyRequest(candidates=["rose"],day=str(day),mode="walking")
    assert tools.check_geography(geo)["status"]=="denied"
    catalog["consent"]=True
    def match(lat):
        return dict(name="Rosedal",display_name="Rosedal, Mendoza, Argentina",lat=lat,lon=1)
    catalog["locations"]={"Rosedal, "+dest:[match(1),match(2)]}
    assert tools.check_geography(geo)["places"]["rose"]["status"]=="unresolved"
    tools.research(query)
    assert tools.research(query)["status"]=="denied"

    offer=catalog["venues"]["rose"]["offer"]
    offer["low"]="35"
    assert rated.quote("rose") is None
    offer.update(low="2350",eligibility="adult")
    assert rated.quote("rose") is None
    offer.update(eligibility="all",basis="party")
    assert rated.quote("rose") is None


def test_scoped_session_start_and_duration():
    from travel_planner.application.research import session_terms
    terms=session_terms("€80 /person 2.5 hours\nTimes: 9:30 AM, 1:00 PM")
    assert terms==dict(minutes=150,starts=["09:30","13:00"])
    assert session_terms("€80 /person 2 hours €60 /person 3 hours\nTimes: 9:30 AM") is None
