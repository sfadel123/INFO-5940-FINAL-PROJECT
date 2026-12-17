from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from travel_planner.contracts import AttractionMode, Category, ScheduledItem
from travel_planner.validation.evidence import fit_score
from travel_planner.validation.plan import verify_category_budgets
from travel_planner.validation.schedule import validate_schedule


def test_missing_optional_evidence_uses_fixed_scale():
    factors = (Decimal(1),) * 6 + (None,)
    assert fit_score(AttractionMode.MIXED, factors) == 90


def test_unknown_amount_cannot_imply_complete_compliance():
    assert verify_category_budgets({Category.FOOD: [None]}, {Category.FOOD: Decimal(20)}) == {Category.FOOD: None}


def test_buffer_rejects_close_events():
    def instant(hour, minute=0):
        return datetime(2027, 1, 2, hour, minute, tzinfo=timezone.utc)

    day = date(2027, 1, 2)
    items = [
        ScheduledItem("one", instant(9), instant(10), Category.ACTIVITIES),
        ScheduledItem("two", instant(10, 29), instant(11), Category.FOOD),
    ]
    with pytest.raises(ValueError, match="buffer"):
        validate_schedule(items, day, day, "UTC")


def test_whole_visits_respect_weekday_hours_and_meal_windows():
    from datetime import date, time
    from travel_planner.validation.schedule import visit_slot

    hours = "Open Tuesday, Wednesday and Sunday 11am to 7pm; Thursday to Saturday 11am to 9pm"
    assert visit_slot(date(2026, 12, 17), hours, time(10), time(13), 120) == time(11)
    assert visit_slot(date(2026, 12, 15), hours, time(10), time(13), 120) == time(11)
    assert visit_slot(date(2026, 12, 14), hours, time(10), time(13), 120) is None
    assert visit_slot(date(2026, 12, 17), "Daily 11:00-12:00", time(10), time(13), 90) is None
    assert visit_slot(date(2026, 12, 17), "Daily 18:00-22:00", time(13), time(15), 75) is None


def test_class_listing_keeps_price_weekdays_and_ignores_unrelated_offer():
    from types import SimpleNamespace
    from travel_planner.application.day_plan import candidates_from
    from travel_planner.validation.schedule import visit_slot
    from datetime import time

    sources = {
        "request-1": {"title": "Pastry Class in Paris - Test School", "url": "https://example.org/class",
                      "snippet": "## French Desserts Classes in Paris\n€129 per person\n10 am to 1 pm\nTuesday and Thursday"},
        "culture-2": {"title": "Perfume workshop", "url": "https://example.org/workshop-t1234",
                      "snippet": "Related offers: Pastry Class in Paris"},
    }
    entries = [{"source_id": "culture-2", "venue": "Pastry Class in Paris"}]
    candidates = candidates_from(entries, sources, [], SimpleNamespace(mode=AttractionMode.MIXED, interests=()),
                                 ["pastry class"])
    assert len(candidates) == 1 and candidates[0]["price_quote"] == "€129 per person"
    hours = candidates[0]["hours_quote"]
    assert visit_slot(date(2026, 12, 14), hours, time(10), time(13), 180) is None
    assert visit_slot(date(2026, 12, 15), hours, time(10), time(13), 180) == time(10)


def test_published_hours_and_split_services():
    from datetime import time
    from travel_planner.validation.schedule import visit_slot
    monday, tuesday = date(2026, 12, 14), date(2026, 12, 15)
    hours = "Tuesday to Sunday from 10:00 a.m. to 6:00 p.m."
    assert visit_slot(monday, hours, time(10), time(18), 90) is None
    assert visit_slot(tuesday, hours, time(9), time(18), 90) == time(10)
    assert visit_slot(tuesday, hours, time(17), time(20), 90) is None
    dining = "Tuesday-Saturday 12:00-14:00, 19:30-22:00; Closed Sunday-Monday"
    assert visit_slot(monday, dining, time(19), time(22), 75) is None
    assert visit_slot(tuesday, dining, time(19), time(22), 75) == time(19, 30)
    assert visit_slot(tuesday, dining, time(13), time(15), 75) is None
    assert visit_slot(tuesday, "Daily 9am to 6pm, closes every Tuesday", time(10), time(18), 60) is None


def test_closed_venue_cannot_reenter_by_short_name_and_prices_stay_with_row():
    from types import SimpleNamespace
    from travel_planner.application.day_plan import candidates_from, candidate_price
    sources = {
        "meal-1": dict(title="Bistros", url="https://example.org/bistros",
                       snippet="### 3. Le Métropolitain in Paris (permanently closed)\nFrench bistro\n### Chez Louise\nRestaurant menu"),
        "culture-2": dict(title="Museums", url="https://example.org/museums",
                          snippet="| Sight | Opening hours | Closed | Price |\n| Museum Alpha | Tue–Sun 10:00–18:00 | Mon | €12 |\n| Museum Beta | Daily 10:00–18:00 | None | Free |"),
    }
    choices = candidates_from([dict(source_id="meal-1", venue="Le Métropolitain")], sources, [],
                              SimpleNamespace(mode=AttractionMode.MIXED, interests=()), [])
    by_name = {item["title"]: item for item in choices}
    assert set(by_name) == {"Chez Louise", "Museum Alpha", "Museum Beta"}
    assert candidate_price(by_name["Museum Alpha"])[:2] == (Decimal(12), "EUR")
    assert candidate_price(by_name["Museum Beta"])[0] == 0
    assert by_name["Museum Alpha"]["closed"] == "Mon"


def test_trailing_days_and_shared_pm_suffix():
    from datetime import time
    from travel_planner.validation.schedule import visit_slot
    from travel_planner.application.day_plan import identity
    hours = "12:00 to 2:00 p.m. and 7:30 to 11:00 p.m., Tuesday to Saturday only"
    assert visit_slot(date(2026, 12, 14), hours, time(12), time(15), 75) is None
    assert visit_slot(date(2026, 12, 15), hours, time(13), time(15), 75) is None
    assert visit_slot(date(2026, 12, 15), hours, time(19), time(22), 75) == time(19, 30)
    assert identity("Bistrot Paul Bert") == identity("Le Bistrot Paul Bert")
    assert identity("Orsay") == identity("Musée d’Orsay")


def test_meal_price_table_preserves_the_service():
    from travel_planner.application.day_plan import table_listings
    rows = list(table_listings("meal-1", (
        "| Restaurant | Average Price per Person (lunch) | Average Price per Person (dinner) |\n"
        "| Chez Louise | €25 | €45 |\n"
    )))
    assert rows == [{"source_id": "meal-1", "venue": "Chez Louise", "meal_prices": {13: "€25", 19: "€45"}}]


def test_service_sentence_follows_closure():
    from types import SimpleNamespace
    from datetime import time
    from travel_planner.application.day_plan import candidates_from
    from travel_planner.validation.schedule import visit_slot
    text = ("It is closed Saturday and Sunday. Service runs Monday through Friday: "
            "lunch 12:00 to 13:45, dinner 19:00 to 22:00.")
    sources = {"meal-1": dict(title="Parcelles Restaurant", url="https://example.org/food", snippet=text)}
    entries = [dict(source_id="meal-1", venue="Parcelles", hours_quote="It is closed Saturday and Sunday.")]
    choice, = candidates_from(entries, sources, [], SimpleNamespace(mode=AttractionMode.MIXED, interests=()), [])
    hours = choice["hours_quote"]
    assert visit_slot(date(2026, 12, 14), hours, time(13), time(15), 75) is None
    assert visit_slot(date(2026, 12, 14), hours, time(12, 30), time(15), 75) == time(12, 30)
    assert visit_slot(date(2026, 12, 19), hours, time(19), time(22), 75) is None


def test_rest_day_requires_explicit_approval_and_meals_never_count_as_activities():
    from types import SimpleNamespace
    from travel_planner.application.quality import assess
    prefs=SimpleNamespace(start=date(2031,1,3),end=date(2031,1,4),activities_per_day=1,
                          party_size=2,lodging_booked=True,mode=AttractionMode.MIXED)
    need=dict(field="rest_date",value="2031-01-04",strength="tentative",scope="trip")
    data=dict(category="food",claims=[{}],passage="Menu")
    tools=SimpleNamespace(prefs=prefs,context=dict(needs={"n":need}),known=["v"],
                          venue=lambda k:data,quote=lambda k:None)
    plan=dict(activities=[dict(source_id="v",starts_at="2031-01-03T12:00",category="food",
                               intro={},price_details=None)],meal_gaps=[])
    assess(tools,plan)
    assert len(plan["assessment"]["issues"])==2
    need["strength"]="required"
    assess(tools,plan)
    assert plan["rest_days"]==["2031-01-04"]
    assert len(plan["assessment"]["issues"])==1
    assert "0 activities" in plan["assessment"]["issues"][0]


@pytest.mark.parametrize("frequency,flag", [("once",True),("general",False),("ongoing",False),
                                             ("recurring every evening",False)])
def test_contextual_repeats_are_advisory(frequency,flag):
    from types import SimpleNamespace
    from travel_planner.application.quality import assess
    prefs=SimpleNamespace(start=date(2031,1,3),end=date(2031,1,4),activities_per_day=1,
                          party_size=2,lodging_booked=True,mode=AttractionMode.MIXED)
    need=dict(field="interests",value="crafts",strength="wish",frequency=frequency,scope="trip")
    def venue(k):
        return dict(category="activities",title=k,claims=[dict(source=k,evidence="a loom demonstration")],
                    topics=["crafts"],reason="Try weaving.",links=[dict(source=k,feature="loom demonstration",need="n")])
    tools=SimpleNamespace(prefs=prefs,context=dict(needs={"n":need}),known=["a","b"],
                          venue=venue,quote=lambda k:None)
    plan=dict(activities=[dict(source_id=k,starts_at=f"2031-01-0{i}T12:00",category="activities",
                               intro={},price_details=None) for i,k in enumerate(["a","b"],3)],meal_gaps=[])
    assess(tools,plan)
    assert bool(plan["assessment"]["issues"])==flag
    assert len(plan["assessment"]["variety"]["n"]["matches"])==2
    assert [a["source_id"] for a in plan["activities"]]==["a","b"]
