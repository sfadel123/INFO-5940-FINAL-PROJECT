import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from travel_planner.application.advisor import merge, travelers, BUDGET_QUESTION
from travel_planner.main import create_demo


class Providers:
    def generate(self, messages, **kwargs):
        if kwargs["schema_name"] == "interview_facts":
            return {"interests": ["Paris"], "requested_activities": ["Paris"],
                    "advisor_note": "I still need required fields.", "party_size": 9}
        sources = json.loads(messages[-1]["content"])["sources"]
        return {"venues": [{"source_id": key, "venue": source["title"]}
                           for key, source in sources.items()]}

    def search(self, query, **kwargs):
        if "restaurants" in query:
            names = [("Bistro Blue", "Lunch USD 20 per person. Daily 12:00-15:00."),
                     ("Restaurant Gold", "Dinner daily 18:00-22:00.")]
        else:
            names = [("Gallery Rose", "Free admission. Daily 14:00-18:00."),
                     ("Pastry Class", "Class USD 40 per person. Daily 10:30-13:00.")]
        return [dict(title=name, content=text, url="https://example.org/" + name.replace(" ", ""))
                for name, text in names]


@pytest.fixture
def chat(tmp_path):
    providers = Providers()
    with TestClient(create_demo(tmp_path / "test.db", model=providers, search=providers)) as client:
        client.get("/sample/session")
        draft = None

        def send(message):
            nonlocal draft
            result = client.post("/sample/interview", json={"draft_id": draft, "message": message}).json()
            draft = result["draft_id"]
            assert "required fields" not in result["message"]
            return result

        def build():
            frames = client.post("/sample/interview/preview", json={"draft_id": draft})
            result = json.loads(list(frames.iter_lines())[-1])
            assert result["type"] == "result", result
            return result["plan"]

        yield send, build


@pytest.mark.parametrize("text,count", [
    ("going with three friends", 4), ("family of five", 5), ("solo trip", 1),
    ("traveling with a friend", 2), ("my partner and i", 2), ("two adults and two kids", 4)])
def test_party(text, count):
    assert travelers(text, None) == count


@pytest.mark.parametrize("text,style", [
    ("budget-conscious study abroad student", "budget-conscious"),
    ("trying to keep things cheap", "budget-conscious"),
    ("nothing too expensive", "moderate"), ("reasonably priced", "moderate"),
    ("a luxurious vacation", "high"), ("money isn't really a concern", "flexible"),
    ("I don't have an exact budget in mind", "flexible")])
def test_relative_styles(text, style):
    facts, _ = merge({}, {}, text, {}, [])
    assert facts["budget_style"] == style
    assert not facts["budgets"] and "total_budget_per_person" not in facts


def test_advice_corrections_and_discovery(chat):
    send, _ = chat
    first = send("I want to visit Paris with three friends for four days starting December 14. We already have an Airbnb.")
    facts = first["facts"]
    assert not facts.get("requested_activities") and not facts.get("interests")
    assert BUDGET_QUESTION in first["message"]
    assert facts["lodging_booked"] and facts["party_size"] == 4
    assert facts["end"].endswith("-12-17")
    budget = send("Nothing too expensive.")
    assert budget["ready"] and not budget["facts"].get("interests")
    question = send("How should we get around?")
    assert question["facts"] == budget["facts"] and "transit" in question["message"]
    assert send("Surprise me!")["ready"]
    new = send("Actually, my partner and I are going instead. We're looking for somewhere to stay.")
    assert new["facts"]["party_size"] == 2 and new["facts"]["lodging_booked"] is False
    mixed = send("Affordable hotels but upscale restaurants. We love art. We prefer public transit.")
    assert mixed["facts"]["spending"] == {"lodging": "budget-conscious", "food": "high"}
    assert mixed["facts"]["transportation"] == ["public transit"]


def test_group_scope_and_recalculation(chat):
    send, _ = chat
    draft = send("We're a family of five going to Paris for four days starting December 14. Maximum $300 per day.")
    assert draft["topic"] == "basis" and not draft["ready"]
    facts = send("For the whole group")["facts"]
    assert facts["total_budget_per_person"] == "240" and facts["hard_limit"]
    facts = send("Actually, we're three people.")["facts"]
    assert facts["daily_limits"]["overall"] == "100"
    assert facts["total_budget_per_person"] == "400"


@pytest.mark.parametrize("style,hard", [("Mid-range", False), ("Maximum $50 per person", True)])
def test_conversation_to_sourced_plan(chat, style, hard):
    send, build = chat
    day = str(date.today() + timedelta(days=12))
    first = send(f"My partner and I are going to Paris from {day} to {day}. Include a pastry class.")
    assert first["topic"] == "budget", first
    assert send(style)["ready"]
    plan = build()
    summary = plan["cost_summary"]["total"]
    if hard:
        assert summary["unknown"] == 0 and float(summary["per_person"][1]) <= 50
    else:
        assert summary["party"] == ["120.00", "120.00"] and summary["unknown"] == 1
    assert plan["activities"][0]["title"] == "Pastry Class"
    assert send("Skip the pastry class and add a pottery workshop.")["facts"]["requested_activities"] == ["pottery workshop"]


def test_prices_rank_by_actual_meal_service():
    from decimal import Decimal
    from travel_planner.application.estimates import rank_candidates
    from travel_planner.application.day_plan import candidate_price
    from travel_planner.contracts import TripPreferences, SpendingStyle, AttractionMode

    prefs = TripPreferences("Rome", "Europe/Rome", date.today(), date.today(), 2, (),
                            AttractionMode.MIXED, {}, "USD", True, budget_style=SpendingStyle.AFFORDABLE)
    offers = [dict(title=title, category="food", meal_prices={13: lunch, 19: dinner},
                   matched_requests=[], price_quote=None, hours_quote=None) for title, lunch, dinner in
              [("Bistro A", "€10", "€150"), ("Bistro B", "€35", "€15")]]
    ranked = rank_candidates(prefs, offers, {"USD": Decimal("1.1")}, candidate_price)
    assert [(r["title"], r["service"]) for r in ranked] == [("Bistro A", 13), ("Bistro B", 19)]


def test_article_heading_cannot_become_an_experience():
    from travel_planner.application.day_plan import candidates_from

    title = "Museum and Attraction Costs 2026"
    sources = {"source-1": dict(title=title, snippet=title, url="https://example.org/costs")}
    assert not candidates_from([dict(source_id="source-1", venue=title)], sources, [], None, [])


def test_rome_review_to_preview(chat):
    send, build = chat
    first = send("I'm a budget-conscious study abroad student going to Rome with three friends "
                 "for four days starting January 10. We already have an Airbnb.")
    review = send("We want to see classic sights, but also want to have local experiences.")
    assert review["ready"] and review["topic"] == "review"
    assert review["facts"]["party_size"] == 4
    assert not review["facts"].get("requested_activities")
    yes = send("That looks good")
    assert yes["action"] == "preview" and yes["draft_id"] == review["draft_id"]
    assert yes["facts"] == review["facts"]
    assert build()["activities"]
    assert send("It looks good")["action"] == "existing"


@pytest.mark.parametrize("answer", ["Yes, please!", "It looks good.", "Go ahead", "Build it", "Sounds good!"])
def test_standalone_assent(chat, answer):
    send, _ = chat
    send("I'm going to Rome solo for four days starting January 10. I love art. Mid-range.")
    assert send(answer)["action"] == "preview"


def test_ambiguous_or_changed_trip_is_not_confirmation(chat):
    send, _ = chat
    send("I'm going to Rome")
    assert not send("That looks good").get("action")
    send("Solo for four days starting January 10. I love art. Mid-range.")
    assert not send("Looks good, but actually make it five days.").get("action")
    assert not send("What would you recommend?").get("action")
    assert send("Not yet")["action"] == "pause"
    assert send("Please build the itinerary")["action"] == "preview"


def test_review_snapshots_change_only_with_visible_details(chat):
    send, _ = chat
    first = send("I'm going to Rome with three friends for four days starting January 10. We already have an Airbnb.")
    assert not first["ready"] and not first.get("summary")
    ready = send("Budget-conscious. We love art. Please include a cooking class.")
    summary = ready["summary"]
    rows = dict(summary["rows"])
    assert summary["title"] == "Here is a summary of your requests" and rows["Destination"] == "Rome" and summary["question"].endswith("?")
    assert "4 days" in rows["Dates"] and rows["Travelers"] == "4 people"
    assert rows["Accommodation"] == "Already booked" and rows["Budget"] == "Budget-conscious"
    assert "Art" in rows["Interests"] and "Cooking class" in rows["Requested experiences"]
    assert "Europe/Rome" not in ready["message"] and ready["facts"]["zone"] == "Europe/Rome"
    assert "Mixed" not in ready["message"] and "USD" not in ready["message"]
    assert not send("What would you recommend?").get("summary")
    assert not send("We already have an Airbnb.").get("summary")
    revised = send("Actually make it five days. We'd prefer a relaxed pace.")
    updated = dict(revised["summary"]["rows"])
    assert "5 days" in updated["Dates"] and "Relaxed" in updated["Travel style"]
    assert "4 days" in rows["Dates"] and revised["summary"]["title"] == summary["title"]
    assert send("That looks good")["action"] == "preview"


def test_summary_with_no_interests_and_daily_group_budget(chat):
    send, _ = chat
    review = send("My partner and I are going to Rome for four days starting January 10. Maximum $200 per day for the whole group.")
    assert "USD 100.00 per person per day" in dict(review["summary"]["rows"])["Budget"]
    assert send("Yes please")["action"] == "preview"


def test_chat_layout_does_not_render_standalone_summary(tmp_path):
    with TestClient(create_demo(tmp_path / "layout.db")) as client:
        html = client.get("/").text
        assert "Your trip so far" not in html and 'id="interview-summary"' not in html
        assert html.index('id="conversation"') < html.index('id="confirm-interview"') < html.index('id="interview"')
        assert 'id="dictate"' in html and 'id="voice-file"' in html and 'id="manual-trip"' in html


def test_cached_preview_requires_recent_matching_sources(tmp_path):
    from travel_planner.adapters.search import SearchError
    from travel_planner.coordinator import SampleTrips
    from travel_planner.repositories.sqlite import TripRepository

    repo = TripRepository(tmp_path / "plans.db")
    repo.initialize()
    day = date.today() + timedelta(days=12)
    details = dict(destination="Rome", zone="Europe/Rome", start=day, end=day,
                   party_size=4, budget_style="moderate", interests=["art"],
                   lodging_booked=True, use_live_sources=True)
    original, trip_id = SampleTrips(repo, Providers(), Providers()).preview("owner", details)
    offline = SampleTrips(repo, object(), cached_only=True)
    with pytest.raises(SearchError, match="no saved sources"):
        offline.preview("other", details)
    assert repo.prior_sources("owner", "Milan", "Europe/Rome") is None
    phases = []
    rebuilt, new_id = offline.preview("owner", dict(details, start=day + timedelta(days=1),
                                                     end=day + timedelta(days=1)), progress=phases.append)
    assert phases and trip_id != new_id and rebuilt["activities"] and rebuilt["cached_sources"]
    assert rebuilt["retrieved_at"] == original["retrieved_at"]
    saved = json.loads(repo.prior_sources("owner", "Rome", "Europe/Rome"))
    saved["live_preview"]["retrieved_at"] = "2001-01-01T00:00:00+00:00"
    repo.save_preview("owner", trip_id, json.dumps(saved))
    with pytest.raises(SearchError, match="over a day"):
        offline.preview("owner", details)


def test_offline_notice_is_opt_in(tmp_path, monkeypatch):
    for flag in ("0", "1"):
        monkeypatch.setenv("TRAVEL_CACHED_ONLY", flag)
        with TestClient(create_demo(tmp_path / "test.db", model=Providers())) as client:
            assert ("Live search is offline" in client.get("/").text) == (flag == "1")


def test_group_description_retained_after_correction(chat):
    send, _ = chat
    trip = send("We are 3 study abroad students who want to go to Rome on a budget. We want to go on Jan 10th, 2031 and stay for 3 days. We love museums and want roman cultural immersion. We also want to do a cooking class. We already booked lodging")
    assert trip["ready"] and trip["facts"]["party_size"] == 3
    assert trip["facts"]["end"] == "2031-01-12"
    assert trip["facts"]["requested_activities"] == ["cooking class"]
    assert trip["facts"]["lodging_booked"] and trip["facts"]["budget_style"] == "budget-conscious"
    changed = send("Actually we are four exchange students now.")
    assert changed["facts"]["party_size"] == 4
    assert send("We prefer a relaxed pace.")["facts"]["party_size"] == 4


@pytest.mark.parametrize("text,count", [
    ("we are 3 study abroad students visiting Rome", 3),
    ("with three university friends", 4), ("five close colleagues on vacation", 5),
    ("we have three days for students", None), ("3 nights with friends", None),
    ("two adults and three children", 5),
])
def test_group_descriptions(text, count):
    assert travelers(text.lower(), None) == count


def test_search_outage_reuses_only_recent_matching_evidence(tmp_path):
    from travel_planner.adapters.search import ProviderUnavailable
    from travel_planner.coordinator import SampleTrips
    from travel_planner.repositories.sqlite import TripRepository

    class Offline:
        def search(self, *args, **kwargs):
            raise ProviderUnavailable("provider unavailable")

    repo = TripRepository(tmp_path / "fallback.db")
    repo.initialize()
    day = date.today() + timedelta(days=10)
    details = dict(destination="Rome", zone="Europe/Rome", start=day, end=day, party_size=3,
                   budget_style="moderate", interests=["art"], lodging_booked=True, use_live_sources=True)
    original, trip_id = SampleTrips(repo, Providers(), Providers()).preview("owner", details)
    planner = SampleTrips(repo, Providers(), Offline())
    with pytest.raises(ProviderUnavailable):
        planner.preview("other", details)
    result, _ = planner.preview("owner", details)
    assert result["cached_sources"] and result["retrieved_at"] == original["retrieved_at"]
    assert "without a live refresh" in result["note"]
    saved = json.loads(repo.prior_sources("owner", "Rome", "Europe/Rome"))
    saved["live_preview"]["retrieved_at"] = "2001-01-01T00:00:00+00:00"
    repo.save_preview("owner", trip_id, json.dumps(saved))
    with pytest.raises(ProviderUnavailable):
        planner.preview("owner", details)
