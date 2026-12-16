from time import monotonic

import pytest

from travel_planner.application.outlook import meal_ranges, venue_meal
from travel_planner.application.venue_quality import verify
from travel_planner.geography.locations import PublicPlaces
from travel_planner.coordinator import SampleTrips


def test_scoped_guide_link_is_checked():
    guide = "https://guide.example/food"
    source = dict(title="Eating in Lyon",snippet="Cafe Rose",url=guide)
    rows = [dict(title="Cafe Rose",source_url=guide),dict(title="Cafe Lily",source_url=guide)]
    def fetch(url, timeout, page):
        return 200, {guide:'<a href="https://rose.example/"><b>Café Rose</b></a><a href="https://lily.example/">Cafe Lily</a>',
                     "https://rose.example/":"<title>Cafe Rose | Lyon</title>",
                     "https://lily.example/":"<title>Cafe Lily | Paris</title>"}[url]
    assert verify(rows,{"a":source},"Lyon",monotonic()+5,fetch)==3
    assert rows[0]["venue_url"]=="https://rose.example/"
    assert "venue_url" not in rows[1]


def test_secondary_menu_does_not_cross_service_or_city():
    row = dict(title="Cafe Willow",slot="Lunch")
    source = dict(title="Cafe Willow | Lyon",snippet="Lunch set menu €12–16 per person",url="https://willow.example/menu")
    assert venue_meal(row,{"x":source},"Lyon")[0][1:3]==(12,16)
    assert not venue_meal(row,{"x":source},"Paris")
    assert not venue_meal(dict(row,slot="Dinner"),{"x":source},"Lyon")
    assert not venue_meal(row,{"x":dict(source,snippet="Lunch €30–50 for two")},"Lyon")


def test_service_table_is_only_a_comparison():
    prefs=SampleTrips._preferences(dict(destination="Lyon",zone="Europe/Paris",start="2030-03-01",
        end="2030-03-03",party_size=2,budget_style="budget-conscious",interests=["art"]))
    source=dict(title="Dining in Lyon",snippet="| Affordable lunch | €10,50–14 |\nBudget dinner per person €15–22",
                url="https://example.org")
    bands=meal_ranges(prefs,{"a":source})
    assert bands["Lunch"][0][1]==10.5 and bands["Dinner"][0][1]==15


@pytest.mark.parametrize("road,city,kind,expected",[
    ("Market Street","Dublin","cafe",True),("High Street","Dublin","cafe",False),
    ("Market Street","London","cafe",False),("Market Street","Dublin","road",False)])
def test_branch_is_never_a_standalone_search(road,city,kind,expected):
    def fetch(endpoint,params):
        assert params["q"]=="Cafe Willow, Dublin"
        return [dict(name="Willow",display_name=f"Willow, {road}, {city}",address=dict(road=road,city=city),
                     lat="53.35",lon="-6.26",type=kind,extratags={"website":"https://willow.example"})]
    places=PublicPlaces(fetch)
    match=places.lookup("Cafe Willow (Market Street)","Dublin")
    assert bool(match)==expected
    if match:
        assert match["_website"]=="https://willow.example"


def test_special_comparison_requires_matching_service():
    from travel_planner.application.outlook import comparable_special
    row=dict(title="Cafe Sage",slot="Lunch",source_id="a")
    sources={"a":dict(title="Lunch in Dublin",snippet="- Cafe Sage — sandwiches",url="https://example.org"),
             "b":dict(title="Meals in Dublin",snippet="Sandwich combo €8–12; Daily special €15–20",url="https://prices.example")}
    assert comparable_special(row,sources,"Dublin")[0][1:3]==(8,12)
    assert not comparable_special(dict(row,slot="Dinner"),sources,"Dublin")
    assert not comparable_special(row,sources,"London")


def test_admissions_and_course_ranges_stay_with_their_venue():
    from travel_planner.application.venue_quality import enrich, specific
    prefs = SampleTrips._preferences(dict(destination="Lyon",zone="Europe/Paris",
        start="2030-03-01",end="2030-03-03",party_size=2,budget_style="moderate",interests=["art"]))
    src=dict(title="The city of Lyon",url="https://example.org/lyon",snippet=(
        "## River Museum\nTickets:\n€ 12,50 - Adult\n€5 - Students\n"
        "## Lake Museum\nTickets:\n€ 9 - Adult\n"
        "## Cafe Willow\n€4-6 for sides, €12.50-17 for mains, €5-9 for desserts"))
    row=dict(title="River Museum",category="activities",price_quote=None,source_id="guide",matched_requests=[])
    assert enrich(row,{"guide":src},prefs)
    assert row["price_quote"]=="€12,50"
    meal=dict(title="Cafe Willow",category="food",price_quote="€4-6",source_id="guide",matched_requests=[])
    assert enrich(meal,{"guide":src},prefs)
    assert not meal["price_quote"] and meal["main_course_band"]=="€12.50-17"
    for heading in ["FAQs about Lyon attractions","A regional museum","West Square, Clock Tower & More Landmarks"]:
        assert not specific(heading,"Lyon","",False)


def test_pass_and_repeated_subheading_are_not_visits():
    from travel_planner.application.venue_quality import enrich, specific
    assert not specific("Lisbon City Card with Free Galleries","Lisbon","",False)
    source=dict(title="River Museum | Lisbon",url="https://example.org/river",
                snippet="# River Museum\n## Information River Museum\nOpen daily")
    row=dict(title="Information River Museum",source_id="one",category="activities",
             price_quote=None,topic="museum",matched_requests=[])
    from types import SimpleNamespace
    assert not enrich(row,{"one":source},SimpleNamespace(destination="Lisbon"))


def test_agent_fit_requires_the_same_listing_and_category():
    from types import SimpleNamespace
    from travel_planner.application.quality import supported_links
    tools=SimpleNamespace(context=dict(needs={"n":dict(strength="wish",value="art",field="interests")}))
    row=dict(title="Cloud Pavilion",category="activities",
             claims=[dict(source="source_x",evidence="Cloud Pavilion has a glass collection")],
             links=[dict(source="source_x",need="n",feature="glass collection")])
    assert supported_links(tools,row)=={"n":"glass collection"}
    assert not supported_links(tools,dict(row,category="food"))
    for source,feature in [("source_y","glass collection"),("source_x","art"),("source_x","glass painting")]:
        assert not supported_links(tools,dict(row,links=[dict(source=source,feature=feature,need="n")]))
