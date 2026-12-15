"""Discovery, positive identity and scoring regression cases."""
from datetime import date, time
from decimal import Decimal
import json

import pytest

from travel_planner.application.day_plan import candidates_from, candidate_price, layout
from travel_planner.application.estimates import rank_candidates
from travel_planner.application.research import batches, topics
from travel_planner.coordinator import SampleTrips
from travel_planner.repositories.sqlite import TripRepository
from travel_planner.validation.evidence import fit_score
from travel_planner.validation.schedule import visit_slot


def details():
    return dict(destination="Lisbon", zone="Europe/Lisbon", start="2031-01-13", end="2031-01-17",
                party_size=4, lodging_booked=True, budget_style="budget-conscious",
                interests=["art and local food"], requested_activities=["cooking class"],
                pace="relaxed", context=["study abroad student"], use_live_sources=True)


def source(title, snippet):
    return dict(title=title, snippet=snippet, url="https://example.org/place")


def candidates(sources, entries=()):
    return candidates_from(entries, sources, [], SampleTrips._preferences(details()), ["cooking class"])


@pytest.mark.parametrize("label", [
    "Lisbon’s free art museums", "Lisbon Museums", "Hours and admission", "Museum Guide", "Gallery", "Museum", "Cooking Classes (2028)", "The pasta masterclass",
    "Via di S. Francesco a Ripa", "Rua da Prata", "Calle del Sol", "Lunch in Lisbon",
    "Museum entrance", "Option 1: Via Giuseppe", "Skip the line at the museum",
])
def test_reject_editorial_and_address_from_all_paths(label):
    for key in ("meal-1", "culture-1"):
        page = source(label, f"### {label}\nRestaurant with lunch and admission. Open daily 10:00-20:00.")
        assert not candidates({key: page}, [dict(source_id=key, venue=label)])


def test_local_claims_and_repeated_class():
    sources = {
        "request-1": source("School directory",
            "Source: Olive Cooking School\nTuesday: 2pm – 6pm\nWednesday: 10am – 2pm\n"
            "Closed: Sunday, Monday\nPrice: 90€/person\nSource: Cedar Cooking School\n"
            "Closed: Wednesday\nPrice: 40€/person"),
        "culture-2": source("Culture", "## Museum Guide\n### Silver Gallery\nOpen daily 10:00-18:00"),
    }
    choices = candidates(sources, [dict(source_id="request-1", venue="Olive Cooking School",
                                      hours_quote="Closed: Wednesday", price_quote="40€/person")])
    by_name = {item["title"]: item for item in choices}
    assert set(by_name) == {"Olive Cooking School", "Cedar Cooking School", "Silver Gallery"}
    olive = by_name["Olive Cooking School"]
    assert candidate_price(olive)[:2] == (Decimal(90), "EUR")
    assert "Wednesday: 10am" in olive["hours_quote"] and "Closed: Wednesday" not in olive["hours_quote"]
    for day, expected in [(13, None), (14, None), (15, time(10))]:
        assert visit_slot(date(2031, 1, day), olive["hours_quote"], time(10), time(13), 120) == expected
    assert all(item["matched_requests"] for item in choices if item["lesson"])
    from datetime import datetime, timezone
    _, plan, *_ = layout(SampleTrips._preferences(details()), choices, sources, "owner", "trip",
                         datetime.now(timezone.utc), {"USD": Decimal(1)}, date.today(), Decimal(1))
    assert sum(x["lesson"] == "cooking" for x in plan) == 1
    assert any(x["title"] == "Silver Gallery" for x in plan)


def test_no_duration_as_hours_or_sibling_price():
    sources = {"culture-1": source("Art", "### Pine Gallery\nDuration: about 2–4 hours.\n"
                                    "### Terra Museum\nAdmission EUR 21 per person.")}
    page = candidates(sources, [dict(source_id="culture-1", venue="Pine Gallery",
                                     hours_quote="Duration: about 2–4 hours.", price_quote="EUR 21 per person")])
    pine = next(a for a in page if a["title"] == "Pine Gallery")
    assert pine["hours_quote"] is None and pine["price_quote"] is None


def test_duplicate_keeps_weekday_evidence():
    pages = {"meal-1": source("Bistro A", "Restaurant with lunch service."),
             "meal-2": source("Local food", "## Bistro A\nOpening hours: Mondays to Fridays 8.00am to 4.00pm")}
    item, = candidates(pages, [dict(source_id=k, venue="Bistro A") for k in pages])
    assert item["source_id"] == "meal-2"
    assert visit_slot(date(2031, 1, 13), item["hours_quote"], time(19), time(22), 75) is None


def test_approved_factors_and_interest_coverage():
    prefs = SampleTrips._preferences(details())
    choices = candidates({"culture-1": source("Places",
        "## Fern Gallery\nOpen daily 10:00-17:00\n## Blue Gallery\nOpen daily 10:00-18:00\n"
        "## Harbor Market\nOpen daily 9:00-14:00")})
    ranked = rank_candidates(prefs, choices, {}, candidate_price)
    assert {a["topic"] for a in ranked[:2]} == {"art", "food"}
    for item in ranked:
        factors = tuple(None if x is None else Decimal(str(x)) for x in item["fit_factors"].values())
        assert item["fit_score"] == fit_score(prefs.mode, factors)
        assert item["fit_factors"]["geography"] is None
        assert item["fit_factors"]["reviews"] is None
        assert item["fit_reasons"]


def test_separate_intents_and_bounded_model_inputs(tmp_path):
    class Provider:
        queries = []
        groups = []

        def search(self, query, *, limit, timeout):
            self.queries.append(query)
            return [dict(title=f"Gallery Indigo {i}", content="Daily 10:00-17:00. " + "x"*700,
                         url=f"https://example.org/{len(self.queries)}/{i}") for i in range(limit)]

        def generate(self, messages, **kw):
            body = json.loads(messages[1]["content"])
            assert body["interests"] == ["art", "local food"]
            assert body["requests"] == ["cooking class"]
            group = body["sources"]
            self.groups.append(group)
            return {"venues": [dict(source_id=k, venue=v["title"]) for k, v in group.items()]}

    db = TripRepository(tmp_path / "trips.db")
    db.initialize()
    provider = Provider()
    SampleTrips(db, provider, provider).preview("owner", details())
    assert sum("cooking class" in q for q in provider.queries) == 1
    assert any(" art " in q and "student" in q for q in provider.queries)
    assert any("local food" in q and "restaurants" in q for q in provider.queries)
    assert len(provider.queries) <= 11 and 2 < len(provider.groups) <= 12
    assert all(len(g) <= 5 and len({k.startswith("meal-") for k in g}) == 1 for g in provider.groups)
    assert topics(["art and local food"]) == ("art", "local food")
    assert len(list(batches({str(i): source("Blue", "校"*900) for i in range(3)}))) == 3


def test_named_course_sessions_keep_own_duration_and_price():
    from datetime import datetime, timezone
    page = source("Lessons | Coastal Studio",
                  "Salt and Caramel cooking class in Lisbon\n €45 / person 01\n\n### Salt and Caramel\n"
                  "€45 / person  1.5 hours  On request\nTimes: 10:30 AM [...] "
                  "Fish cooking class in Lisbon\n €80 / person 02\n### Fish\n"
                  "€80 / person  2 hours  Max 2 guests\nTimes: 4:00 PM")
    sources = {"request-1": page}
    choices = candidates(sources, [dict(source_id="request-1", venue="Salt and Caramel cooking class in Lisbon",
                                       price_quote="€80 / person")])
    assert len(choices) == 1
    assert candidate_price(choices[0])[:2] == (Decimal(45), "EUR")
    _, plan, *_ = layout(SampleTrips._preferences(details()), choices, sources, "owner", "trip",
                         datetime.now(timezone.utc), {}, None, Decimal(1))
    assert plan[0]["starts_at"][11:16] == "10:30" and plan[0]["ends_at"][11:16] == "12:00"
    assert plan[0]["listed_by"] == "Coastal Studio" and plan[0]["on_request"]


def test_single_operator_tour_and_nested_departures():
    page = source("Northern Lights Tour | Visitor office",
                  "# Northern Lights Tour\n## General information\nThis tour is operated by Sky Guides.\n"
                  "Departure time: 6 PM (18:00)\nDuration: Approx. 3 hours\n"
                  "# Other offer\nDeparture time: 1 PM (13:00)\nDuration: 1 hour")
    row, = candidates_from([], {"request-1": page}, [], SampleTrips._preferences(details()), ["aurora"])
    assert row["matched_requests"] == ["aurora"]
    assert row["session_times"] == ["18:00"] and row["stated_minutes"] == 180


def test_schedule_sentences_are_not_venue_names():
    name = "The museum is open Monday to Friday"
    assert not candidates({"culture-1": source(name, name)}, [{"source_id": "culture-1", "venue": name}])
