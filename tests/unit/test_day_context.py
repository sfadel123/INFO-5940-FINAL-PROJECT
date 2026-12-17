from datetime import datetime, timezone, date
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from travel_planner.application.day_plan import layout
from travel_planner.application.day_review import annotate, review
from travel_planner.application.experience import daylight
from travel_planner.application.advisor import merge
from travel_planner.application.research import admissible
from travel_planner.coordinator import SampleTrips
from travel_planner.validation.schedule import validate_schedule
from travel_planner.adapters.model import ModelResponseError


def plan(events, meals=True, **extra):
    details = dict(destination="Lisbon", zone="Europe/Lisbon", start="2031-01-13", end="2031-01-13",
                   party_size=2, interests=["art"], budget_style="moderate", lodging_booked=True)
    details.update(extra)
    prefs = SampleTrips._preferences(details)
    sources, rows = {}, []
    for i, (title, body, clock, duration) in enumerate(events + ([("Bistro Rose", "", "", None),
                                                                  ("Bistro Iris", "", "", None)] if meals else [])):
        key = str(i)
        url = "https://example.org/" + key
        sources[key] = dict(title=title, snippet=body, url=url)
        rows.append(dict(title=title, category="food" if i >= len(events) else "activities", hours_quote=None,
                         source_id=key, source_url=url, matched_requests=[], lesson=None, closed=None,
                         baseline_overlap=False, locality=False, stated_minutes=duration,
                         session_times=[clock] if clock else [], price_quote="€10 / person"))
    items, placed, _, _, costs, _ = layout(prefs, rows, sources, "owner", "trip", datetime.now(timezone.utc),
                                          {"USD": Decimal(1)}, date(2031,1,10), Decimal(1))
    validate_schedule(items, prefs.start, prefs.end, prefs.zone)
    placed.sort(key=lambda a: a["starts_at"])
    annotate(placed, details)
    return placed, costs, sources, prefs


@pytest.mark.parametrize("name,body,start,minutes,covered", [
    ("River Cooking Class", "Enjoy what you cook. Dinner included.", "17:00", 180, "Dinner"),
    ("Garden Cooking Class", "Includes a meal", "11:00", 150, "Lunch"),
    ("Central Food Tour", "Includes a substantial meal", "11:30", 150, "Lunch"),
    ("Harbor Dinner Cruise", "", "18:00", 120, "Dinner"),
    ("Botanical Brunch", "", "10:00", 90, "Lunch"),
    ("River Cooking Class", "Without a meal", "16:00", 150, ""),
    ("Wine Tasting", "With small appetizers", "17:00", 90, ""),
    ("Chocolate Making Workshop", "Samples only", "10:00", 90, ""),
])
def test_meal_timing_and_charges(name, body, start, minutes, covered):
    rows, costs, *_ = plan([(name, body, start, minutes)])
    assert {r["slot"] for r in rows} == {"Brunch" if "Brunch" in name else "Experience", "Lunch", "Dinner"} - {covered}
    assert sum(len(group) for group in costs.values()) == 3 - bool(covered)
    if "Brunch" in name:
        assert rows[0]["replaces"] == ["breakfast", "lunch"]


def test_uncertain_meal_and_preference_override():
    event = [("Pasta Making Class", "", "17:00", 180)]
    rows, *_ = plan(event)
    assert "optional" in rows[-1]["context_note"] and len(rows) == 2
    facts, _ = merge({}, {}, "Our hotel includes breakfast. Keep a separate dinner.", {}, [])
    revised, *_ = plan(event, context=facts["context"])
    assert revised[-1]["slot"] == "Dinner"
    assert "Breakfast" in revised[0]["context_note"]


def test_short_stops_and_pace_and_fixed_duration():
    events = [("Blue Fountain", "", "", None), ("Old Square", "", "", None), ("Sea Viewpoint", "", "", None)]
    fast = plan(events, False, pace="packed")[0]
    slow = plan(events, False, pace="relaxed")[0]
    assert len(fast) == len(slow) == 3
    assert sum(r["duration_minutes"] for r in fast) < sum(r["duration_minutes"] for r in slow)
    assert all(r["duration_minutes"] <= 25 for r in slow if "Fountain" in r["title"])
    assert len(plan(events, False, activities_per_day=1)[0]) == 1
    assert plan([("Sea Viewpoint", "Duration: 45 minutes", "", None)], False)[0][0]["duration_minutes"] == 45


def test_late_night_and_long_excursion():
    rows, *_ = plan([("Jazz Concert", "", "20:00", 120), ("Forest Hike", "", "", 135)],
                    False, end="2031-01-14")
    assert rows[1]["starts_at"][11:16] >= "11:00"
    rows, *_ = plan([("Full Day Excursion", "Lunch included", "09:00", 540)])
    assert [a["slot"] for a in rows] == ["Experience", "Dinner"]


def test_review_bounds_and_untrusted_results():
    rows, _, sources, prefs = plan([("Art Museum", "", "", None)], False)
    class Reviewer:
        def generate(self, messages, **kw):
            assert kw["remaining_seconds"] <= 25 and "Art Museum" in messages[1]["content"]
            return dict(findings=[dict(index=-1, issue="duration", action="rest"),
                                  dict(index=0, issue="duration", action="shorter"),
                                  dict(index=0, issue="budget", action="free")])
    assert review(Reviewer(), prefs, rows, sources, 90)[1] == {("0", "Art Museum"): "shorter"}
    class Timeout:
        def generate(self, *args, **kw):
            raise ModelResponseError("timeout")
    assert review(Timeout(), prefs, rows, sources, 9)[0]["status"] == "unavailable"
    assert review(None, prefs, rows, sources, 1)[0]["status"] == "skipped"


def test_seasonality_and_category_headings():
    zone = ZoneInfo("Europe/Lisbon")
    assert daylight(date(2031,6,15), zone, (38.7,-9.1))[1] > daylight(date(2031,1,15), zone,(38.7,-9.1))[1]+120
    assert not admissible("Outdoor workshops", "A guide to starting out", "heading", False, "Lisbon")


def test_open_time_is_not_an_extra_event_and_conflicting_move_is_rejected():
    rows, *_ = plan([("Cooking Class", "Dinner included", "17:00", 180)])
    assert len(rows) == 2 and "Open time" in rows[0]["context_note"]
    rows.append(dict(rows[0], slot="Dinner", starts_at="2031-01-13T20:30:00+00:00",
                     ends_at="2031-01-13T21:30:00+00:00"))
    with pytest.raises(ValueError, match="duplicate a meal"):
        annotate(rows, dict(start="2031-01-13", end="2031-01-13"))


def test_reviewer_cannot_reprice_or_shorten_a_listed_session():
    rows, _, sources, prefs = plan([("Cooking Class", "No meal included", "17:00", 150)], False)
    class Reviewer:
        def generate(self, messages, **kw):
            return dict(findings=[dict(index=0, issue="duration", action="shorter"),
                                  dict(index=0, issue="meal", action="likely meal"),
                                  dict(index=0, issue="timing", action="later dining")])
    assert not review(Reviewer(), prefs, rows, sources, 10)[1]
    assert rows[0]["duration_minutes"] == 150 and not rows[0]["replaces"]


def test_walk_and_daylight_are_separate_from_fixed_hours():
    events = [("Scenic Viewpoint", "", "20:30", 25), ("Night Viewpoint", "", "20:30", 25)]
    rows = plan(events, False)[0]
    assert [a["title"] for a in rows] == ["Night Viewpoint"]


def test_included_meal_is_not_duplicated_in_calendar_or_budget():
    from travel_planner.exports import calendar
    rows, costs, *_ = plan([("Kitchen Cooking Class", "Eat what you prepare", "17:00", 180)])
    view = {"sample": False, "destination": "Lisbon", "zone": "Europe/Lisbon", "activities": [
        dict(uid=a["event_uid"], sequence=0, start=a["starts_at"], end=a["ends_at"],
             title=a["title"], url=a["source_url"], context_note=a["context_note"]) for a in rows]}
    result = calendar.render(view).replace("\r\n ", "")
    assert result.count("BEGIN:VEVENT") == 2
    assert "covers dinner" in result and result.count("SUMMARY:Bistro") == 1 and rows[0]["slot"] == "Lunch"
    assert sum(sum(group) for group in costs.values()) == Decimal(40)
