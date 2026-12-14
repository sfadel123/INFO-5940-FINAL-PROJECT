"""Regression cases for editorial leakage, cost, scoped durations and checked links."""
from time import monotonic
import pytest

from travel_planner.application.day_plan import candidates_from
from travel_planner.application.venue_quality import direct, verify
from travel_planner.coordinator import SampleTrips


def select(sources, name, key="meal-1",style="budget-conscious"):
    prefs = SampleTrips._preferences(dict(destination="Lyon",zone="Europe/Paris",
        start="2030-02-04",end="2030-02-05",party_size=3,budget_style=style,interests=["museums"]))
    return candidates_from([dict(source_id=key,venue=name)],sources,[],prefs,[])


def page(title,body,path="visit"):
    return dict(title=title,snippet=body,url="https://example.org/"+path)


@pytest.mark.parametrize("heading",["Budget-Friendly & Casual Eats (€)","Brown Cafe Lunches",
    "Lunch Spots & Sandwich Shops","Cheap Places to Eat in Lyon – Restaurant Suggestions",
    "Restaurant Maple (counter-style budget alternatives)","Main Street","Popular local restaurants"])
def test_generic_categories_never_become_restaurants(heading):
    results=select({"meal-1":page("Restaurants in Lyon","### "+heading+"\nCasual restaurant menu €23 per person.\n- Cafe Lime — cheap lunch.\n- Cafe Pink — daily lunch.")},heading)
    assert {x["title"] for x in results} == {"Cafe Lime","Cafe Pink"}


def test_subheading_below_one_museum_and_duration_scope():
    sources={"culture-1":page("River Museum","### Welcome to the River Museum\nOpen daily 10:00-16:00. Lyon."),
             "culture-2":page("River Museum","Lyon\n| Typical visit | 60–90 minutes |","hours"),
             "culture-3":page("River Museum","London\nDuration: 300 minutes","other")}
    rows=select(sources,"Welcome to the River Museum","culture-1")
    assert len(rows)==1 and rows[0]["stated_minutes"]==75
    assert rows[0]["duration_source"].endswith("hours")
    for title in ("Quick Facts","Visitor Information"):
        rows = select({"culture-1":page("River Museum","# River Museum\n## "+title+"\nOpening hours daily in Lyon")},title,"culture-1")
        assert all(x["title"] != title for x in rows)


def test_price_level_not_award_or_headline():
    name="Bistro Citrus"
    def venue(text):
        return {"meal-1":page("Cheap Eats in Lyon","### Bistro Citrus\n"+text)}
    premium=venue("Fine dining restaurant with a tasting menu.")
    assert not select(premium,name)
    assert select(premium,name,style="high")
    assert select(venue("Michelin recognized casual restaurant with student discounts."),name)


def test_identity_rechecked_after_redirect_and_broken_replacement():
    name="Cafe Lime"
    source=page("Cafe Lime | Lyon","Lunch in Lyon","a")
    assert not direct(name,"Lyon",page("Restaurants near Cafe Lime","Lyon"))
    assert not direct("Cafe Lime (East)","Lyon",source)
    assert not direct(name,"Lyon",page("Cafe Lime","Lyonville"))
    def fetch(url,timeout,page):
        return {"a":(404,""),"b":(302,"/new"),"new":(200,"<title>Cafe Lime | Lyon</title>")}[url.split("/")[-1]]
    row=dict(title=name)
    assert verify([row],{"one":source,"two":dict(source,url="https://example.org/b")},"Lyon",monotonic()+5,fetch)==3
    assert row["broken_urls"]==[source["url"]] and row["venue_url"].endswith("/new")


@pytest.mark.parametrize("result",[(200,"<title>Hotel Lime | Lyon</title>"),(403,""),(302,"http://localhost")])
def test_blocked_unrelated_and_insecure_redirects(result):
    row=dict(title="Cafe Lime")
    verify([row],{"a":page("Cafe Lime | Lyon","Lunch in Lyon")},"Lyon",monotonic()+5,lambda *a,**k:result)
    assert not row.get("venue_url") and not row.get("broken_urls")

def test_museum_size_requires_attraction_evidence():
    from travel_planner.application.experience import characterize
    prefs = SampleTrips._preferences(dict(destination="Lyon",zone="Europe/Paris",
        start="2030-02-04",end="2030-02-05",party_size=3,budget_style="moderate",interests=["museums"]))
    for text, upper in [("A large outdoor sculpture nearby",105),
                        ("A music-themed museum with a large car park",80),
                        ("A vast permanent collection",240)]:
        row = dict(title="River Museum",category="activities",matched_requests=[])
        assert characterize(row,text,prefs)["maximum"] == upper
