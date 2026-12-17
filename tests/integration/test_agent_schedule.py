import json
import pytest
from travel_planner.coordinator import SampleTrips
from travel_planner.repositories.sqlite import TripRepository
from travel_planner.adapters.model import ModelResponseError


@pytest.fixture
def trips(agent_case,tmp_path):
    repo=TripRepository(tmp_path/"trips.db")
    repo.initialize()
    return SampleTrips(repo,offline=agent_case.offline)


def test_interest_flow_and_recheck(agent_case,trips):
    c=agent_case
    def choose(history):
        interest=json.loads(history[1]["content"])["preferences"]["interests"][0]
        return c.final(("park" if interest=="parks" else "art","10:00"))
    for interest,key in [("parks","park"),("art","art")]:
        c.queue.extend([c.search,choose])
        plan,tid=trips.preview("org",dict(c.details,interests=[interest]))
        assert plan["source_id"]==key and not plan["unmatched_requests"]
        assert plan["cost_summary"]["total"]["party"]==["20.00","20.00"]
        with pytest.raises(LookupError):
            trips.accept("other",tid,"a",0)
        assert trips.accept("org",tid,"a",0)["version"]==1
        assert trips.accept("org",tid,"a",0)["version"]==1


def test_corrections_and_branches(agent_case,trips):
    c=agent_case
    pair=c.final(("park","10:00"),("alias","12:00"))
    c.queue.extend([c.search,pair,c.final(("class","17:00"),("food","19:00")),c.final(("park","10:00"))])
    plan,_=trips.preview("org",c.details)
    assert "duplicates" in c.inputs[-2][-1]["content"]
    assert "duplicate a meal" in c.inputs[-1][-1]["content"]
    assert len(plan["activities"])==1
    row=c.catalog["venues"]["alias"]
    row["address"]="12 Calle"
    row["passage"]=row["passage"].replace("11 Verde","12 Calle")
    next(iter(c.catalog["queries"].values()))[2]["content"]=row["passage"]
    c.queue.extend([c.search,pair])
    assert len(trips.preview("org",c.details)[0]["activities"])==2


@pytest.mark.parametrize("time,extra",[("08:00",{}),("10:00",dict(daily_limits={"overall":"5"})),
    ("10:00",dict(avoid=["parks"])),("10:00",dict(arrival_time="11:00"))])
def test_stop_after_second_repair(agent_case,trips,time,extra):
    c=agent_case
    c.queue.extend([c.search]+[c.final(("park",time))]*3)
    with pytest.raises(ModelResponseError,match="two corrections"):
        trips.preview("org",dict(c.details,**extra))
    assert len(c.inputs)==4 and not trips.repository.saved_trips("org")


def test_disconnect(agent_case,trips):
    def abort(message):
        raise InterruptedError
    with pytest.raises(InterruptedError):
        trips.preview("org",agent_case.details,progress=abort)
    assert not agent_case.inputs and not trips.model_slot.locked()


def test_tool_chain_and_address(agent_case,trips):
    c=agent_case
    c.catalog.update(consent=True,locations={
        "Parque Rosedal, 11 Verde, Mendoza, Argentina":[dict(name="Parque Rosedal",
            display_name="Parque Rosedal, Mendoza, Argentina",lat=-32.89,lon=-68.85)],
        "Galería Azul, Mendoza, Argentina":[dict(name="Galería Azul",
            display_name="Galería Azul, Mendoza, Argentina",lat=-32.891,lon=-68.85)]})
    def call(name,**args):
        return dict(type="function_call",name=name,call_id=name,arguments=json.dumps(args))
    end=c.final(("park","10:00"),("art","14:00"))
    c.queue.extend([c.search,call("inspect_venue",candidate="park",fields=["location","price"]),
        call("calculate_costs",offers=["park","art"]),
        call("check_geography",day=c.details["start"],mode="walking",candidates=["park","art"]),
        call("validate_itinerary",**json.loads(end["content"][0]["text"])),end])
    plan,tid=trips.preview("org",c.details)
    assert plan["location"]["coordinates"]==[-32.89,-68.85]
    assert json.loads(c.inputs[-2][-1]["output"])["legs"][0]["miles"]>0
    c.catalog["venues"]["art"]["passage"]+=" changed"
    with pytest.raises(ValueError,match="Evidence changed"):
        trips.accept("org",tid,"stale",0)
    assert not trips.repository.saved_trips("org")


def test_protected_visit_and_implicit_keeps():
    from travel_planner.application.revisions import compound_guard
    from travel_planner.contracts import Change,Proposal
    visits=[dict(candidate=k,day="2030-01-01",start=t,minutes=60,meal="None")
            for k,t in [("a","10:00"),("b","12:00")]]
    plan=dict(agent_proposal=dict(visits=visits),activities=[
        dict(event_uid=v["candidate"],booked=i==0,starts_at=v["day"]+"T"+v["start"]+"+00:00")
        for i,v in enumerate(visits)])
    with pytest.raises(ValueError,match="protected"):
        compound_guard(plan,{},[Change(action="remove",target="a",request="remove it")])
    guard=compound_guard(plan,{},[Change(action="move",target="b",request="later")])
    guard(Proposal(visits=[visits[0],dict(visits[1],start="14:00")]))
    with pytest.raises(ValueError,match="Keep"):
        guard(Proposal(visits=[dict(visits[0],start="09:00"),dict(visits[1],start="14:00")]))
