"""Cost coverage, schedule search and local geography regressions."""
from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from travel_planner.application.advisor import merge
from travel_planner.application.day_plan import candidate_price, candidates_from, layout
from travel_planner.application.estimates import breakdown
from travel_planner.application.outlook import outlook
from travel_planner.application.timing import day_bounds, proximity
from travel_planner.coordinator import SampleTrips
from travel_planner.geography.locations import PublicPlaces
from travel_planner.validation.schedule import validate_schedule


def prefs(**changes):
    values = dict(destination="Lisbon", zone="Europe/Lisbon", start="2031-01-13", end="2031-01-14",
                  party_size=4, interests=["art"], budget_style="budget-conscious", lodging_booked=True)
    return SampleTrips._preferences({**values, **changes})


def source(title, snippet):
    return dict(title=title, snippet=snippet, url="https://example.org/travel")


def test_prices_stay_in_original_currency_and_guides_cannot_verify_budget():
    rows = [dict(title="Pottery Workshop", category="activities", price_quote="€60 / person",
                 source_url="https://example.org/studio", lesson="pottery"),
            dict(title="Cafe Pine", slot="Lunch", category="food", price_quote=None, source_url="https://example.org"),
            dict(title="Gallery Green", category="activities", price_quote=None, source_url="https://example.org"),
            dict(title="River Park", category="activities", price_quote=None, source_url="https://example.org")]
    sources = {"meal": source("Average meals in Lisbon", "Lunch costs €10 to €15 per person."),
               "art": source("Lisbon Museums", "| Museum | District | Cost | Hours |\n| Gallery Green | East | €8–€10 | 10-5 |")}
    before = breakdown(prefs(), rows, Decimal(1))
    result = outlook(prefs(), rows, sources, {}, Decimal(1), candidate_price)
    assert result["EUR"]["total"] == {"count": 3, "listed": 1, "per_person": ["78.00", "85.00"],
                                       "party": ["312.00", "340.00"]}
    assert "planning_price" not in rows[-1]
    assert breakdown(prefs(), rows, Decimal(1)) == before
    assert before["total"]["unknown"] == 4


@pytest.mark.parametrize("text", ["Lunch for two €10–20 per person", "Lunch €12 per person",
                                  "Dinner €10 to €15 per person", "Lunch £20–€30 per person"])
def test_no_misleading_meal_ranges(text):
    row = dict(title="Cafe Pine", slot="Lunch", category="food", price_quote=None, source_url="https://example.org")
    src = {"a": source("Meals in Lisbon", text), "b": source("Meals in Madrid", "Lunch €9–11 per person")}
    assert not outlook(prefs(), [row], src, {}, Decimal(1), candidate_price)


def test_distinct_currencies_and_conflicting_guides():
    rows = [dict(title="Cafe", slot="Dinner", category="food", price_quote=None, source_url="https://example.org")]
    src = {i: source("Lisbon restaurant meals", f"Dinner costs €{i}–20 per person") for i in (10, 15)}
    assert not outlook(prefs(), rows, src, {}, Decimal(1), candidate_price)
    rows += [dict(title="Show", category="activities", price_quote=price, source_url="https://example.org")
             for price in ("€10 per person", "£15 per person")]
    assert set(outlook(prefs(), rows, src, {}, Decimal(1), candidate_price)) == {"EUR", "GBP"}


def test_schedule_bounds_and_pace():
    facts, _ = merge({}, {}, "We arrive at 2:30 pm and depart at 14:00.", {}, [])
    assert (facts["arrival_time"], facts["departure_time"]) == ("14:30", "14:00")
    current = prefs(**{k: facts[k] for k in ("arrival_time", "departure_time")})
    assert day_bounds(current.start, current.start, current.end, "14:30", "14:00") == (900, 1320)
    sources = {str(i): source(f"Gallery {n}", f"### Gallery {n}\nOpen Monday through Tuesday 09:00-19:00")
               for i, n in enumerate(("Green", "Gold", "Blue", "Red", "Yellow"))}
    choices = candidates_from([], sources, [], current, [])
    items, stops, *_ = layout(current, choices, sources, "owner", "trip", datetime.now(timezone.utc), {}, None, Decimal(1))
    validate_schedule(items, current.start, current.end, current.zone)
    assert len(stops) >= 2
    assert all(i.start.hour >= 15 if i.start.date() == current.start else i.end.hour < 14 for i in items)
    assert all(i.start.hour >= 9 and i.end.hour <= 19 for i in items)


def test_clustering_and_cache_only():
    cache = PublicPlaces(fetch=lambda *_: pytest.fail("unexpected network"))
    assert cache.cached_exact("Gallery East", "Lisbon") is None
    assert proximity({"_point": (38.7, -9.1)}, {"_point": (38.701, -9.1)}) < 1
    assert proximity({}, {}) is None
    current = prefs(pace="relaxed")
    sources = {"a": source("Gallery Alpha", "### Gallery Alpha\nDistrict: Alpha\nOpen daily 09:00-18:00"),
               "b": source("Gallery Beta", "### Gallery Beta\nDistrict: Beta\nOpen daily 09:00-18:00"),
               "meal-1": source("Cafe Blue", "### Cafe Blue\nDistrict: Beta\nLunch only. Open daily 12:00-15:00")}
    choices = candidates_from([], sources, [], current, [])
    _, stops, *_ = layout(current, choices, sources, "owner", "trip", datetime.now(timezone.utc), {}, None, Decimal(1))
    days = {s["title"]: s["starts_at"][:10] for s in stops}
    assert days["Gallery Alpha"] != days["Gallery Beta"] == days["Cafe Blue"]


def test_comma_after_weekday_range_and_session_boundary():
    from datetime import time
    from travel_planner.validation.schedule import visit_slot
    hours = "Mon-Sat, 6:00 AM - 1:30 PM"
    assert visit_slot(date(2027, 1, 10), hours, time(9), time(15), 60) is None
    assert visit_slot(date(2027, 1, 11), hours, time(9), time(15), 60) == time(9)


def test_menu_without_exchange_rate_remains_local():
    src = {"meal-1": source("Lisbon restaurants",
        "| Restaurant | Average price per person (lunch) | Average price per person (dinner) |\n"
        "| Bistro Green | €12 | €26 |")}
    choices = candidates_from([], src, [], prefs(), [])
    _, stops, *_ = layout(prefs(), choices, src, "owner", "trip", datetime.now(timezone.utc), {}, None, Decimal(1))
    assert len(stops) == 1 and stops[0]["slot"] == "Lunch"
    result = outlook(prefs(), stops, src, {}, Decimal(1), candidate_price)
    assert result["EUR"]["total"]["party"] == ["48.00", "48.00"]


def test_daily_count_is_independent_of_pace_party_and_budget():
    initial = dict(party_size=4, pace="relaxed", budget_style="budget-conscious", destination="Lisbon")
    facts, _ = merge(initial, {}, "Please include two activities per day.", {}, [])
    assert facts["activities_per_day"] == 2
    facts, _ = merge(facts, {}, "Actually just one activity a day.", {}, [])
    assert facts["activities_per_day"] == 1
    assert all(facts[k] == v for k, v in initial.items())
    assert not facts.get("requested_activities") and not facts.get("budgets")


@pytest.mark.parametrize("requested,expected", [(None, 2), (1, 1), (2, 2)])
def test_relaxed_daily_target_preserves_breaks(requested, expected):
    current = prefs(pace="relaxed", activities_per_day=requested)
    sources = {str(i): source("Gallery " + label, f"### Gallery {label}\nOpen daily 09:00-19:00")
               for i, label in enumerate(("Green", "Gold", "Blue", "Red", "Yellow"))}
    choices = candidates_from([], sources, [], current, [])
    items, _, *_ = layout(current, choices, sources, "owner", "trip", datetime.now(timezone.utc), {}, None, Decimal(1))
    for day in (current.start, current.end):
        visits = sorted((i for i in items if i.start.date() == day), key=lambda x: x.start)
        assert len(visits) == expected
        if expected == 2:
            assert (visits[1].start - visits[0].end).total_seconds() >= 45 * 60


def test_market_and_plain_location_are_one_visit():
    from travel_planner.application.day_plan import identity
    assert identity("Silver Square") == identity("Silver Square – The historic market")
    assert identity("Silver Square Market") != identity("Bakery Silver Square")
