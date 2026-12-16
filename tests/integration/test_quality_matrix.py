"""Invented listings and rates. No external requests or user data."""
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
import json

import pytest
from hypothesis import given, strategies as st

from travel_planner.application.day_plan import layout, candidates_from, candidate_price
from travel_planner.application.outlook import outlook
from travel_planner.application.working import revise
from travel_planner.coordinator import SampleTrips
from travel_planner.geography.locations import PublicPlaces

CASES = [
    ("Tromsø, Norway","Europe/Oslo","NOK","2 350 NOK per person","Harbour Road 4"),
    ("Brno, Czechia","Europe/Prague","CZK","240 Kč per person","Náměstí 5"),
    ("Busan, South Korea","Asia/Seoul","KRW","₩12,000–15,000 per person","22 Marine Road"),
    ("Mendoza, Argentina","America/Argentina/Mendoza","ARS","ARS 1.234,50 per group","Calle Verde 31"),
]


def scenario(case):
    city,zone,unit,price,address=case
    info=dict(destination=city,zone=zone,start="2030-05-03",end="2030-05-04",party_size=2,
              lodging_booked=True,currency="USD",interests=["art"],baseline=[],budget_style="moderate")
    names=["Cobalt Gallery", "Café Élan", "Cafe Elan – Contemporary Regional Cuisine", "Harbor History Museum"]
    facts=[f"Open daily 09:00–19:00.\nAdmission: {price}\nMeeting point: {address}",
           "Restaurant with traditional local dishes.\nOpen daily 11:00–21:00.",
           "Restaurant with traditional local dishes.\nOpen daily 11:00–21:00.",
           f"Open daily 09:00–19:00.\nPrices from 500 {unit} per person"]
    keys=["source-1","meal-2","meal-3","source-4"]
    src={k:dict(title=n,snippet=f"## {n}\n{body}",url=f"https://example.org/{k}") for k,n,body in zip(keys,names,facts)}
    info["evidence"]=src
    prefs=SampleTrips._preferences(info)
    ts=datetime.now(ZoneInfo(zone))
    rates={"USD":Decimal("1"),unit:Decimal("10")} if unit!="ARS" else {"USD":Decimal("1")}
    info["rate_snapshot"]={"date":str(ts.date()),"rates":{k:str(v) for k,v in rates.items()}}
    pool=candidates_from([dict(venue=n,source_id=k) for n,k in zip(names,keys)],src,[],prefs,[])
    rows=layout(prefs,pool,src,"test","trip",ts,rates,ts.date(),Decimal(1))[1]
    rows.sort(key=lambda a:a["starts_at"])
    groups=outlook(prefs,rows,src,rates,Decimal(1),candidate_price)
    return info,dict(activities=rows,retrieved_at=ts.isoformat(),planning_ranges=groups)


@pytest.mark.parametrize("case",CASES)
def test_controlled_cross_destination(case):
    info,plan=scenario(case)
    rows=plan["activities"]
    assert len(rows)==3
    assert sum(a["category"]=="food" for a in rows)==1
    gallery=next(a for a in rows if a["title"]=="Cobalt Gallery")
    assert gallery["meeting_address"]==case[4]
    priced=[a for a in rows if a.get("planning_price")]
    assert len(priced)==2
    assert all(a["offers"][0]["source"]==a["source_url"] for a in priced)
    assert all(a["planning_price"]["currency"]==("ARS" if case[2]=="ARS" else "USD") for a in priced)
    assert all(("converted" in a["offers"][0])==(case[2]!="ARS") for a in priced)
    assert json.loads(json.dumps(plan))["activities"][0]["title"]==rows[0]["title"]
    trips=SampleTrips(None)
    moved=revise(trips,"test","trip",info,plan,{},"Move Cobalt Gallery to Saturday at 4 PM")
    assert any(a["starts_at"].startswith("2030-05-04T16:00") and a["title"]=="Cobalt Gallery" for a in moved["plan"]["activities"])
    removed=revise(trips,"test","trip",info,moved["plan"],{},"Remove Cobalt Gallery")
    assert len(removed["plan"]["activities"])==2
    assert sum(g["total"]["count"] for g in removed["plan"]["planning_ranges"].values())==1


@pytest.mark.parametrize("case",CASES)
def test_meeting_address(case):
    destination,_,_,_,address=case
    city,country=destination.split(", ")
    words=address.split()
    number=next(w for w in words if w.isdigit())
    road=" ".join(w for w in words if w!=number)
    hit=dict(display_name=f"{number}, {road}, {city}, {country}",address=dict(
        road=road,house_number=number,city=city,country=country),lat="1",lon="2")
    def result(candidates):
        return PublicPlaces(lambda *_:candidates).lookup("City Discovery",destination,meeting=True,address=address)
    assert result([hit])
    assert not result([hit,dict(hit,lat="3")])
    for field in ["city","country","house_number","road"]:
        wrong=dict(hit,address={**hit["address"],field:"unrelated"},display_name="Unrelated")
        assert not result([wrong])


@given(st.integers(min_value=1,max_value=999999))
def test_amount_round_trip(n):
    from travel_planner.currency.offers import exact
    for label in [f"{n:,}.25 PLN per person", f"PLN {n:,},25 per person".replace(",",".",f"{n:,}".count(","))]:
        assert exact(label)[0]==Decimal(n)+Decimal(".25")


def test_alias_and_branch_boundaries():
    from travel_planner.application.venue_record import bind, same
    def row(title):
        item=dict(title=title,category="activities",source_url="https://example.org")
        bind(item,"Example City","",set())
        return item
    assert same(row("The Coastal Museum (Kystmuseet)"),row("Coastal Museum"))
    assert not same(row("Coastal Museum (North)"),row("Coastal Museum (South)"))
    assert not same(row("Coastal Museum"),row("Coastal Gallery"))
    assert not same(row("Coastal Museum (North)"),row("National Museum (North)"))


def test_requested_return_has_new_identity():
    info,plan=scenario(CASES[0])
    rows=plan["activities"]
    visit=rows[0]
    result=revise(SampleTrips(None),"test","trip",info,plan,{},"Repeat stop 1 on day 2")
    assert len({a["event_uid"] for a in result["plan"]["activities"]})==len(rows)+1
    assert sum(a["title"]==visit["title"] for a in result["plan"]["activities"])==2


def test_snapshot_reuse_and_expiry(monkeypatch):
    from datetime import date, timedelta
    from travel_planner.currency import ecb
    from travel_planner.currency.offers import price_record
    day=date(2026,12,15)
    rates={"USD":Decimal(1),"NOK":Decimal(10)}
    monkeypatch.setattr(ecb,"_latest",None)
    monkeypatch.setattr(ecb,"_download",lambda *_:(day,rates))
    ecb.fetch_snapshot(day,5)
    monkeypatch.setattr(ecb,"_download",lambda *_:None)
    assert ecb.fetch_snapshot(day+timedelta(days=1),5)==(day,rates)
    assert ecb.fetch_snapshot(day+timedelta(days=8),5) is None
    row=dict(offers=[dict(currency="NOK",low="1900",high="1900")])
    price_record(row,rates,day,"USD",Decimal(1))
    assert row["offers"][0]["converted"]==["190.00","190.00"]
    price_record(row,{},None,"USD",Decimal(1))
    assert "converted" not in row["offers"][0]
