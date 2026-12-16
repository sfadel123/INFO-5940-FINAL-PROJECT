import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from travel_planner.coordinator import SampleTrips
from travel_planner.main import create_demo
from travel_planner.repositories.sqlite import TripRepository, VersionConflict
from travel_planner.adapters.model import ModelResponseError


class Search:
    def search(self, query, **kwargs):
        names = ["Hotel Rose", "Hotel Bleu", "Hotel Green"] if "hotel" in query else ["Gallery Rose"]
        return [{"title": name, "content": name + " daily 10:00-18:00",
                 "url": f"https://example.org/{i}"} for i, name in enumerate(names)]


class Model:
    def generate(self, *args, **kwargs):
        return {"venues": [{"venue": "Gallery Rose", "source_id": "source-1"}]}


def payload():
    day = date.today() + timedelta(days=10)
    return dict(destination="Paris", zone="Europe/Paris", start=str(day), end=str(day + timedelta(days=9)),
                party_size=2, interests=["art"], lodging_booked=False, use_live_sources=True,
                budgets=dict(activities="100", food="100", lodging="500"))


def test_stream_move(tmp_path):
    with TestClient(create_demo(tmp_path / "test.db", model=Model(), search=Search())) as client:
        client.get("/sample/session")
        data = payload()
        response = client.post("/sample/trips/stream", json=data)
        frames = [json.loads(line) for line in response.iter_lines()]
        assert frames[0]["type"] == "ack" and frames[-1]["type"] == "result", frames
        assert len({f["request_id"] for f in frames}) == 1
        result = frames[-1]
        url = "/sample/trips/" + result["trip_id"]
        saved = client.post(url + "/accept", json=dict(request_id="save", expected_version=0, lodging_index=2))
        assert saved.json()["plan"]["lodging"]["title"] == "Hotel Green"
        command = dict(request_id="move", expected_version=1)
        change = dict(**command, index=0, day=data["end"])
        assert client.post(url + "/move-preview", json=change).status_code == 200
        assert client.post(url + "/budget-confirm", json=command).status_code == 409
        updated = client.post(url + "/move-confirm", json=command).json()
        assert updated["version"] == 2 and updated["plan"]["starts_at"].startswith(data["end"])


def test_interview_requires_current_owner_confirmation_and_saves_live_preview(tmp_path):
    data = payload()

    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            if kwargs["schema_name"] != "interview_facts":
                return super().generate(messages, **kwargs)
            turn = json.loads(messages[-1]["content"])
            if turn["latest_reply"].startswith("Trip details"):
                return {"pace": "quiet", **{key: data[key] for key in
                                            ("destination", "zone", "start", "end", "party_size", "interests")}}
            assert turn["known_trip_details"]["interests"] == ["art"]
            if turn["latest_reply"] == "A step-free route is required":
                return {"unsupported_requirements": [{
                    "kind": "accessibility", "quote": "A step-free route is required",
                }]}
            return {"budgets": data["budgets"], "lodging_booked": True, "mode": "iconic"}

    class TrackedSearch(Search):
        queries = []

        def search(self, query, **kwargs):
            self.queries.append(query)
            return super().search(query, **kwargs)

    database = tmp_path / "interview.sqlite3"
    search = TrackedSearch()
    app = create_demo(database, model=InterviewModel(), search=search)
    with TestClient(app) as browser, TestClient(app) as other_browser:
        assert browser.post("/sample/interview", json={"message": "Trip details"}).status_code == 401
        browser.get("/sample/session")
        other_browser.get("/sample/session")
        first_response = browser.post("/sample/interview", json={"message":
            f"Trip details for two travelers. Going to Paris from {data['start']} to {data['end']}. We like art. A quiet pace."})
        assert first_response.status_code == 200
        first = first_response.json()
        assert first["facts"]["party_size"] == 2 and first["ready"] is False
        assert "start date" not in first["message"] and "affordable" in first["message"]
        assert browser.post("/sample/interview/preview", json={"draft_id": first["draft_id"]}).status_code == 422
        corrected = browser.post("/sample/interview", json={
            "message": "Budgets and lodging. 100 for activities, 100 for food, and 500 for lodging. "
                       "Lodging is booked. Choose Iconic.", "draft_id": first["draft_id"],
        }).json()
        assert corrected["topic"] == "currency" and not corrected["ready"]
        corrected = browser.post("/sample/interview", json={"message": "USD", "draft_id": corrected["draft_id"]}).json()
        assert corrected["ready"] and corrected["facts"]["destination"] == "Paris"
        assert corrected["facts"]["pace"] == "quiet"
        assert not search.queries
        command = {"draft_id": corrected["draft_id"]}
        assert other_browser.post("/sample/interview/preview", json=command).status_code == 409
        assert browser.post("/sample/interview/preview", json={"draft_id": first["draft_id"]}).status_code == 409
        frames = [json.loads(line) for line in browser.post("/sample/interview/preview", json=command).iter_lines()]
        assert frames[0]["type"] == "ack" and frames[-1]["type"] == "result", frames
        assert frames[-1]["plan"]["mode"] == "iconic"
        trip_id = frames[-1]["trip_id"]
        assert browser.post("/sample/interview/preview", json=command).status_code == 409
        saved = browser.post(f"/sample/trips/{trip_id}/accept", json={"request_id": "accept", "expected_version": 0})
        assert saved.status_code == 200
        blocked = browser.post("/sample/interview", json={
            "message": "A step-free route is required", **command,
        }).json()
        assert not blocked["ready"] and "strict accessibility requirement" in blocked["message"]
        assert browser.post("/sample/interview/preview", json={"draft_id": blocked["draft_id"]}).status_code == 422
    repository = TripRepository(database)
    with repository._connect() as connection:
        stored = connection.execute("SELECT preferences_json FROM trips").fetchone()[0]
    assert "Budgets and lodging" not in stored and "Trip details" not in stored


def test_interview_retains_paris_and_clarifies_dates_and_total_budget(tmp_path):
    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            case = json.loads(messages[-1]["content"])
            if case["latest_reply"].startswith("I’m planning"):
                return {"destination": "Paris", "zone": "Europe/Paris", "duration_days": 3,
                        "party_size": 2, "interests": ["galleries", "cafés"], "lodging_booked": True,
                        "clarification": "What currency do you prefer? Should transport be included?"}
            assert case["known_trip_details"]["destination"] == "Paris"
            if case["latest_reply"].startswith("We want dates"):
                assert case["previous_reply"].startswith("I’m planning")
                return {"destination": "London", "zone": "Europe/London",
                        "start": "2026-12-14", "end": "2026-12-17", "currency": "USD",
                        "total_budget_per_person": "500", "include_transport": True, "mode": "hidden_gems",
                        "clarification": "Please provide the destination."}
            if case["latest_reply"] == "Keep the four dates":
                return {"duration_days": 4}
            return {"include_transport": False}

    with TestClient(create_demo(tmp_path / "followup.sqlite3", model=InterviewModel())) as browser:
        browser.get("/sample/session")

        def send(message, draft=None):
            response = browser.post("/sample/interview", json={"message": message, "draft_id": draft})
            assert response.status_code == 200, response.text
            return response.json()

        first = send("I’m planning a three-day trip to Paris with a friend. We like small galleries and cafés, and we’ve already booked lodging")
        assert "start" in first["message"]
        second = send("We want dates to be from dec 14-17. the budget pp is $500. we want the cost to show up in USD, and want to include transportation in the budget.", first["draft_id"])
        assert second["facts"]["destination"] == "Paris" and second["facts"]["zone"] == "Europe/Paris"
        assert second["facts"]["mode"] == "mixed"
        assert second["facts"]["budgets"] == {}
        assert "span 4 days" in second["message"] and not second["ready"]
        third = send("Keep the four dates", second["draft_id"])
        assert "transportation separate" in third["message"] and not third["ready"]
        fourth = send("Keep transportation separate", third["draft_id"])
        assert "USD 500.00 per-person total" in fourth["message"] and fourth["ready"]


def test_interview_recovers_paris_interests_misclassified_as_requirements(tmp_path):
    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            return {
                "destination": "Paris", "zone": "Europe/Paris",
                "start": "2026-12-14", "end": "2026-12-18",
                "unsupported_requirements": [
                    "museums and art", "french cultural immersion",
                    {"kind": "accessibility", "quote": "museums and art"},
                ],
            }

    with TestClient(create_demo(tmp_path / "interests.sqlite3", model=InterviewModel())) as browser:
        browser.get("/sample/session")
        response = browser.post("/sample/interview", json={"message": (
            "Planning a group trip to Paris from Dec 14-18. "
            "we like visiting museums and art, as well as french cultural immersion."
        )})
        assert response.status_code == 200, response.text
        draft = response.json()
        assert draft["facts"]["interests"] == ["museums and art", "french cultural immersion"]
        assert "solo trip" in draft["message"]
        assert "can't verify" not in draft["message"]


def test_interview_preserves_dates_and_revised_budget_against_model_drift(tmp_path):
    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            reply = json.loads(messages[-1]["content"])["latest_reply"]
            if reply.startswith("I want to go"):
                return {"destination": "Paris", "zone": "Europe/Paris", "interests": ["museums", "art"],
                        "include_transport": True, "total_budget_per_person": "150"}
            if reply.startswith("Sorry"):
                return {"start": "2026-12-15", "end": "2026-12-16", "conflict": "dates",
                        "total_budget_per_person": "150"}
            if reply.startswith("Dec"):
                return {"conflict": "dates", "total_budget_per_person": "150", "include_transport": True}
            return {"party_size": 3}

    with TestClient(create_demo(tmp_path / "interview-loop.sqlite3", model=InterviewModel())) as browser:
        browser.get("/sample/session")

        def send(message, draft=None):
            response = browser.post("/sample/interview", json={"message": message, "draft_id": draft})
            assert response.status_code == 200, response.text
            return response.json()

        first = send("I want to go to Paris from Dec 14-18. I like museums and art. Our budget for activities is $150 each.")
        assert first["facts"]["budgets"] == {"activities": "150"}
        assert "total_budget_per_person" not in first["facts"]
        assert "transportation" not in first["message"]
        revised = send("Sorry, our budget is $600 per person. 0 for lodging since it's booked. "
                       "We want 200 for activities, 400 for food.", first["draft_id"])
        assert revised["facts"]["start"].endswith("-12-14") and revised["facts"]["end"].endswith("-12-18")
        assert revised["facts"]["total_budget_per_person"] == "600"
        assert revised["facts"]["budgets"] == {"activities": "200", "food": "400", "lodging": "0"}
        assert revised["facts"]["lodging_booked"] is True
        repeated = send("Dec 14 -18", revised["draft_id"])
        assert "people" in repeated["message"]
        assert repeated["facts"]["total_budget_per_person"] == "600"
        complete = send("Three travelers", repeated["draft_id"])
        assert complete["ready"] and complete["facts"]["party_size"] == 3


def test_interview_reuses_valid_details_when_model_fields_are_malformed(tmp_path):
    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            return {
                "destination": "Paris", "zone": "Europe/Paris",
                "start": "Dec 14", "end": "the 17th", "party_size": "two",
                "interests": "museums", "budgets": ["$600 pp"],
                "currency": "usd", "unknown_field": "ignored",
            }

    with TestClient(create_demo(tmp_path / "partial-extraction.sqlite3", model=InterviewModel())) as browser:
        browser.get("/sample/session")
        response = browser.post("/sample/interview", json={"message": (
            "We're going to Paris from dec 14-17. our budget is $600 pp. "
            "we are two people who like museums and want french cultural immersion"
        )})
        assert response.status_code == 200, response.text
        draft = response.json()
        assert draft["facts"]["destination"] == "Paris"
        assert draft["facts"]["start"].endswith("-12-14") and draft["facts"]["end"].endswith("-12-17")
        assert draft["facts"]["party_size"] == 2
        assert draft["facts"]["interests"] == ["museums", "french cultural immersion"]
        assert draft["facts"]["total_budget_per_person"] == "600"
        assert "USD 600.00 per-person total" in draft["message"]
        assert "unknown_field" not in draft["facts"]


def test_stop_quota_deadline(tmp_path, monkeypatch):
    repo = TripRepository(tmp_path / "test.db")
    repo.initialize()
    trips = SampleTrips(repo, Model(), Search())

    def interrupt(message):
        if "Finding" in message:
            raise InterruptedError

    with pytest.raises(InterruptedError):
        trips.preview("owner", payload(), progress=interrupt)
    with repo._connect() as db:
        row = db.execute("select * from trips").fetchone()
    assert "interrupted" in json.loads(row["preferences_json"])["operation_status"]
    repo.reserve_discovery("owner", row["trip_id"], 1)
    with pytest.raises(VersionConflict):
        repo.reserve_discovery("owner", row["trip_id"], 1)
    times = iter([0, 301])
    monkeypatch.setattr("travel_planner.coordinator.monotonic", lambda: next(times))
    with pytest.raises(ModelResponseError, match="timed out"):
        trips.preview("owner", payload())


def test_date_closure_and_baseline():
    from travel_planner.application.admission import baseline_match
    from travel_planner.validation.schedule import suggested_visit_start

    day = date(2027, 1, 11)
    assert suggested_visit_start(day, "Daily 10:00-18:00. Closed on 2027-01-11") is None
    assert suggested_visit_start(day, "January 11: closed") is None
    assert baseline_match("Gallery Rose", {"url": "https://example.org/gallery"},
                          [{"url": "https://example.org/guide", "title": "Visiting Gallery Rose"}])


def test_exhausted_search_retries_keep_activity(tmp_path):
    from travel_planner.adapters.search import SearchError

    class Transient(Search):
        calls = 0

        def search(self, query, **kwargs):
            self.calls += 1
            if self.calls == 2:
                raise SearchError("Temporary failure")
            return super().search(query, **kwargs)

    repo = TripRepository(tmp_path / "retry.db")
    repo.initialize()
    search = Transient()
    data = payload()
    data["end"] = data["start"]
    plan, trip_id = SampleTrips(repo, Model(), search).preview("owner", data)
    assert plan["activities"] and not plan["lodging_options"]
    assert search.calls == 3
    assert repo.load("owner", trip_id)["attempts"] == 2


def test_venue_aliases():
    from travel_planner.application.admission import venue_key

    assert venue_key("Centre Pompidou") == venue_key("Pompidou")
    assert venue_key("Musée du quai Branly") != venue_key("Musée de l’Orangerie")


def test_geography_and_completed_recap(tmp_path):
    class Places:
        def lookup(self, name, destination):
            assert destination == "Paris"
            return dict(name=name, latitude=48.8, longitude=2.3)

    class Forecasts:
        def get(self, place, zone, start, end):
            assert place["latitude"] == 48.8
            return [dict(day=start, high=10)]

    app = create_demo(tmp_path / "geo.db", model=Model(), search=Search(), places=Places(), forecasts=Forecasts())
    with TestClient(app) as client:
        client.get("/sample/session")
        data = payload()
        result = client.post("/sample/trips", json=data).json()
        path = "/sample/trips/" + result["trip_id"]
        command = dict(request_id="first", expected_version=0)
        preview = client.post(path + "/geography", json=command).json()
        assert preview["places"][0]["name"] == "Gallery Rose"
        assert preview["weather"][0]["day"] == data["start"]
        assert client.get("/sample/saved").json() == []
        assert client.get(path + "/export/ics?version=0").status_code == 409
        assert client.post(path + "/accept", json=command).status_code == 200
        command = dict(request_id="report", expected_version=1)
        geography = client.post(path + "/geography", json=command).json()
        assert geography["places"][0]["name"] == "Gallery Rose"
        assert geography["weather"][0]["day"] == data["start"]
        assert client.post(path + "/report", json=dict(**command, index=0, favorite=True,
                                                       visited=True, completed=True)).status_code == 200
        year, month, _ = data["start"].split("-")
        recap = client.get(f"/sample/recap?year={year}&month={month}").json()
        assert recap == dict(trips=1, planned=1, completed=1, highlights=1)


def test_interview_missing_model_city_and_budget_followup(tmp_path):
    opening = ("We're two people going to paris from dec 14-17. Our budget is $500 pp "
               "and we like going to museums and want french cultural immersion")

    class InterviewModel(Model):
        def generate(self, messages, **kwargs):
            case = json.loads(messages[-1]["content"])
            if case["latest_reply"] == opening:
                return {}
            assert case["latest_reply"] == "We also love galleries"
            assert case["recent_conversation"][0] == {"traveler": opening, "planner": first["message"]}
            assert case["recent_conversation"][1]["planner"] == second["message"]
            return {"interests": ["museums", "french cultural immersion", "galleries"]}

    with TestClient(create_demo(tmp_path / "conversation.sqlite3", model=InterviewModel())) as browser:
        browser.get("/sample/session")
        first = browser.post("/sample/interview", json={"message": opening}).json()
        assert first["facts"]["destination"] == "Paris"
        assert first["facts"]["zone"] == "Europe/Paris"
        assert "USD 500" in first["message"]
        second = browser.post("/sample/interview", json={
            "message": "0 for lodging, we want 150 for activities and 350 for food",
            "draft_id": first["draft_id"],
        }).json()
        assert second["ready"], second
        assert second["facts"] == {**first["facts"], "lodging_booked": True,
                                   "budgets": {"activities": "150", "food": "350", "lodging": "0"}}
        assert second["facts"]["interests"] == ["museums", "french cultural immersion"]

        third = browser.post("/sample/interview", json={
            "message": "We also love galleries", "draft_id": second["draft_id"],
        }).json()
        assert third["ready"] and "galleries" in third["facts"]["interests"]


def test_requested_experience_meals_and_separate_costs(tmp_path):
    class Providers:
        def search(self, query, **kwargs):
            if "restaurants" in query:
                names = [("Bistro Blue", "Lunch USD 20 per person. Daily 12:00-15:00."),
                         ("Restaurant Gold", "Dinner USD 30 per person. Daily 18:00-22:00.")]
            else:
                names = [("Gallery Rose", "Free admission. Daily 14:00-18:00."),
                         ("Pastry Class", "Class USD 40 per person. Daily 10:30-13:00."),
                         ("Museum Silver", "Daily 11:00-12:00.")]
            return [dict(title=name, content=text, url="https://example.org/" + name.replace(" ", ""))
                    for name, text in names]

        def generate(self, messages, **kwargs):
            if kwargs["schema_name"] == "interview_facts":
                return {}
            payload = json.loads(messages[-1]["content"])
            assert "pastry class" in payload["requests"]
            return {"venues": [{"source_id": key, "venue": source["title"]}
                               for key, source in payload["sources"].items()]}

    providers = Providers()
    with TestClient(create_demo(tmp_path / "days.db", model=providers, search=providers)) as client:
        client.get("/sample/session")
        first = client.post("/sample/interview", json={"message": (
            "Two people going to Paris from Dec 14-14. We like galleries. "
            "Please include a pastry class and a river cruise. Our budget is $150 pp."
        )}).json()
        assert first["facts"]["requested_activities"] == ["pastry class", "river cruise"]
        second = client.post("/sample/interview", json={"draft_id": first["draft_id"],
            "message": "0 for lodging, 80 for activities and 70 for food"}).json()
        assert second["ready"], second
        frames = client.post("/sample/interview/preview", json={"draft_id": second["draft_id"]})
        result = json.loads(list(frames.iter_lines())[-1])
        assert result["type"] == "result", result
        plan = result["plan"]
        assert [x["title"] for x in plan["activities"]] == [
            "Pastry Class", "Bistro Blue", "Gallery Rose", "Restaurant Gold"]
        assert plan["activities"][0]["starts_at"][11:16] == "10:30"
        assert plan["unmatched_requests"] == ["river cruise"]
        assert plan["known_activity_total_usd"] == "80.00"
        assert plan["known_food_total_usd"] == "100.00"
        assert plan["activities"][1]["per_person_estimate"] == "20.00"
        url = "/sample/trips/" + result["trip_id"]
        assert client.post(url + "/accept", json=dict(request_id="save", expected_version=0)).status_code == 200
        assessment = client.post(url + "/budget-preview", json=dict(
            request_id="cap", expected_version=1, amount="40")).json()
        assert assessment["known_subtotal"] == "80.00", assessment


def test_saved_trip_chat_edits(tmp_path):
    with TestClient(create_demo(tmp_path / "chat.db", model=Model(), search=Search())) as client:
        client.get("/sample/session")
        html = client.get("/").text
        assert 'id="move"' not in html and 'id="budget-revision"' not in html
        data = payload()
        frames = client.post("/sample/trips/stream", json=data).iter_lines()
        trip = [json.loads(line) for line in frames][-1]
        url = "/sample/trips/" + trip["trip_id"]
        assert client.post(url + "/accept", json=dict(request_id="save", expected_version=0)).is_success
        command = dict(request_id="reschedule", expected_version=1)
        preview = client.post(url + "/chat-preview", json=dict(**command, message="Move Gallery Rose to day 10"))
        assert preview.json()["move"]["starts_at"].startswith(data["end"])
        assert client.get("/sample/saved").json()[0]["version"] == 1
        assert client.post(url + "/move-confirm", json=command).json()["version"] == 2
        assert client.post(url + "/chat-preview", json=dict(**command, message="change budget")).status_code == 409
        command = dict(request_id="adjust", expected_version=2)
        for message in ("$300 for the group", "set activity budget to €80", "move something to day 2"):
            assert "message" in client.post(url + "/chat-preview", json=dict(**command, message=message)).json()
        preview = client.post(url + "/chat-preview", json=dict(**command, message="Can we spend $120 each on activities?"))
        assert preview.json()["budget_per_person"] == "120.00"
        assert client.get("/sample/saved").json()[0]["version"] == 2
        saved = client.post(url + "/budget-confirm", json=command).json()
        assert saved["version"] == 3 and saved["plan"]["starts_at"].startswith(data["end"])


def test_resume_saved_preferences_in_chat(tmp_path):
    with TestClient(create_demo(tmp_path / "resume.db", model=Model(), search=Search())) as client:
        client.get("/sample/session")
        data = payload()
        frames = client.post("/sample/trips/stream", json=data).iter_lines()
        trip = [json.loads(line) for line in frames][-1]
        url = "/sample/trips/" + trip["trip_id"]
        client.post(url + "/accept", json=dict(request_id="save", expected_version=0)).raise_for_status()
        turn = dict(message="Actually we are three people and want a faster pace.", saved_trip_id=trip["trip_id"], saved_version=1)
        check = client.post(url + "/chat-preview", json=dict(request_id="pace", expected_version=1, message=turn["message"]))
        assert check.json()["replan"]
        facts = client.post("/sample/interview", json=turn).json()["facts"]
        assert facts["party_size"] == 3 and facts["destination"] == "Paris"
        assert facts["start"] == data["start"] and facts["budgets"]["activities"] == "100"
        assert "evidence" not in facts and "live_preview" not in facts
        assert client.post("/sample/interview", json=dict(turn, saved_version=2)).status_code == 409
        assert client.get("/sample/saved").json()[0]["version"] == 1


def test_working_changes_are_private_until_saved(tmp_path):
    app = create_demo(tmp_path/"draft.db",model=Model(),search=Search())
    with TestClient(app) as client, TestClient(app) as other:
        client.get("/sample/session")
        other.get("/sample/session")
        data = payload()
        trip = client.post("/sample/trips",json=data).json()
        url = "/sample/trips/"+trip["trip_id"]
        cmd = dict(request_id="draft", expected_version=0)
        edit = client.post(url+"/draft",json=dict(**cmd,message="Move Gallery Rose to day 6")).json()
        assert edit["plan"]["starts_at"][:10] == str(date.fromisoformat(data["start"])+timedelta(days=5))
        assert client.get("/sample/saved").json() == []
        save = dict(request_id="save",expected_version=0,token=edit["token"])
        assert other.post(url+"/save-draft",json=save).status_code==404
        assert client.post(url+"/save-draft",json={**save,"token":"unknown"}).status_code==409
        assert client.post(url+"/save-draft",json=save).json()["version"]==1
        original = client.get(url+"/export/ics?version=1").text
        cmd = dict(request_id="update",expected_version=1,message="Move Gallery Rose to day 9")
        updated = client.post(url+"/draft",json=cmd).json()
        assert updated["plan"]["activities"][0]["event_sequence"]==2
        assert "SEQUENCE:1" in original
        assert client.get("/sample/saved").json()[0]["plan"]["starts_at"] == edit["plan"]["starts_at"]
        assert client.post(url+"/save-draft",json=dict(request_id="save2",expected_version=1,token=updated["token"])).is_success
        assert client.get(url+"/export/ics?version=1").status_code==409
        assert "SEQUENCE:2" in client.get(url+"/export/ics?version=2").text
        assert client.post(url+"/draft",json=cmd).status_code==409


def test_agent_cancel_before_first_tool_dispatch():
    from travel_planner.application.inference import plan_interactive
    from types import SimpleNamespace
    def cancel(_):
        raise InterruptedError
    tools=SimpleNamespace(deadline=60,capabilities=lambda:{})
    adapter=SimpleNamespace(planning_limits=lambda:dict(seconds=30,turns=5))
    with pytest.raises(InterruptedError):
        plan_interactive(adapter,tools,{},cancel,lambda:0)
