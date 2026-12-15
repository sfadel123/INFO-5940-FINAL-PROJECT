from travel_planner.application.day_plan import candidates_from
from travel_planner.application.establishments import selection_sources, meal_gaps
from travel_planner.coordinator import SampleTrips

def prefs(city):
    return SampleTrips._preferences(dict(destination=city,zone="Europe/Rome",start="2030-01-01",
        end="2030-01-01",party_size=2,lodging_booked=True,budget_style="budget-conscious",interests=[]))

def page(title,body):
    return dict(title=title,snippet=body,url="https://example.org/menu")

def test_rescue_by_name_only():
    sources={"meal-1":page("Dining","Dinner €90 per person. Open 15:00–20:00."),
             "meal-2":page("Rome restaurants","### Casa Luna\nLocation: Via Rosa 5\nOpen 12:00–15:00. Dinner €17 per person.")}
    rows=candidates_from([dict(venue="Casa Luna",source_id="meal-1",price_quote="Dinner €90 per person",
                                 hours_quote="15:00–20:00")],sources,[],prefs("Rome"),[])
    row,=rows
    assert row["source_id"]=="meal-2" and row["venue_address"]=="Via Rosa 5"
    assert "90" not in str(row["price_quote"]) and "20:00" not in str(row["hours_quote"])

def test_menus_and_articles():
    sources={"meal-1":page("Jelovnik - Konoba Luna Split","## Menu\nJuha, 6 €\nBakalar, 14 €"),
             "meal-2":page("Split guides","## A perfect morning in town\nTry lunch for €20 per person.\n## Meals and mealtimes in Split\nDinner is late.")}
    rows=candidates_from([dict(venue="A perfect morning in town",source_id="meal-2")],sources,[],prefs("Split"),[])
    assert [r["title"] for r in rows]==["Konoba Luna Split"]
    assert rows[0]["price_quote"] is None

def test_rome_amsterdam_and_activity_evidence():
    for city in ("Rome","Amsterdam"):
        src={"meal-1":page(city+" guide","## About This Menu\nLunch menu €50.\n## Eating well on a budget\nLunch restaurant menu €20."),
             "meal-2":page(city+" dining","In the centre, Bistro Iris serves lunch for €14."),
             "meal-3":page("Other","| Bistro Oak | €12 | Lunch |"),
             "culture-1":page("City","Unknown"),"culture-2":page("Visits","### Coral Museum\nOpen daily 10:00-15:00.")}
        choices=candidates_from([dict(venue="Coral Museum",source_id="culture-1")],src,[],prefs(city),[])
        assert {x["title"] for x in choices}=={"Bistro Iris","Bistro Oak","Coral Museum"}

def test_cost_only_and_covered_meal():
    one=page("Dining prices","Average lunch costs €11 per person.")
    assert not list(selection_sources({"meal-1":one}))
    assert meal_gaps(prefs("Rome"),[dict(starts_at="2030-01-01T17:00",slot="Experience",replaces=["dinner"])])==[
        dict(day="2030-01-01",period="lunch")]


def test_do_not_import_another_branch_menu():
    from travel_planner.application.outlook import venue_meal
    sources={"meal-1":page("Cafe Olive","Rome via Alba 10. Open 10:00–18:00."),
             "meal-2":page("Cafe Olive | Rome","Via Rosa 12. Lunch set menu €20–30 per person.")}
    assert not venue_meal(dict(title="Cafe Olive",slot="Lunch",source_id="meal-1"),sources,"Rome")


def test_heading_does_not_own_parent_address_and_directory_is_a_lead():
    sources={"meal-1":page("Bistro Oak | Rome","## Bistro Oak\nRestaurant\n### Details\nAddress: Via Rosa 11\nOpen 12:00–17:00"),
             "meal-2":page("Rome eats","* Bistro Elm — Pasta\nAddress: Via Uno 3\nHours: 10:00–19:00\n* Bistro Oak — Rice\nAddress: Via Due 5\nHours: 10:00–19:00")}
    args=([dict(venue="Details",source_id="meal-1")],sources,[],prefs("Rome"),[])
    assert "Bistro Elm" in {r["title"] for r in candidates_from(*args,discovery=True)}
    assert [(r["title"],r["source_id"]) for r in candidates_from(*args)]==[("Bistro Oak","meal-1")]


def test_landmark_in_subtitle_is_not_page_subject():
    from travel_planner.application.venue_quality import direct
    assert not direct("Royal Palace","Rome",page("City Museum of Rome: Inside Royal Palace","Rome"))


def test_corroborated_subheading_supplies_identity_only():
    src={"meal-1":page("Rome dining","### Trattoria Blu – lunch with a view\nDinner €88 per person."),
         "meal-2":dict(page("Rome","Trattoria Blu and Trattoria Verde."),url="https://example.net/")}
    rows=candidates_from([],src,[],prefs("Rome"),[])
    assert any(r["title"]=="Trattoria Blu" and not r["price_quote"] for r in rows)


def test_currency_bearing_line_items_are_not_businesses_even_in_discovery():
    for label in ("Main Course at a Budget 'Konoba': €12", "Restaurant Breakfast: 9 EUR", "Bistro Lunch £22"):
        src={"meal-1":page("Dining",f"* {label} - €24\n")}
        for discovery in (True,False):
            assert not candidates_from([dict(venue=label,source_id="meal-1")],src,[],prefs("Rome"),[],discovery=discovery)


def test_truncated_or_conflicting_addresses_cannot_bind_another_menu():
    from travel_planner.application.establishments import address
    for text in ("Address: Via Roma 1 [...] Food", "Address: Via Roma 1 / Via Verde 2",
                 "Address: Via Roma 1\nAddress: Via Verde 2"):
        assert not address(text)
    assert address("Address: Via Roma 1")=="Via Roma 1"
