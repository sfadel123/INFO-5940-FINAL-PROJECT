from decimal import Decimal

from travel_planner.application.day_plan import overlaps, price_for
from travel_planner.application.stop_info import describe
from travel_planner.geography.locations import PublicPlaces
from travel_planner.geography.preview import geography


def test_combination_and_food_tour_share_a_named_stop():
    visit = dict(category="activities", title="Harbor Market Food Tour")
    for title in ("Harbor Market", "Old Bridge and Harbor Market"):
        assert overlaps(visit, dict(visit, title=title))
    assert not overlaps(visit, dict(visit, title="Old Bridge and River Market"))
    assert not overlaps(dict(visit, matched_requests=["tour"]),
                        dict(visit, title="Harbor Market", matched_requests=["shop"]))


def test_adult_ticket_and_dish_are_distinct():
    assert price_for("Adults £29.90; Children £14.90; Family tickets available", False)[:2] == (Decimal("29.90"), "GBP")
    assert not price_for("Adults £29–35", False)
    assert not price_for("Adults £29.90", True)
    assert not price_for("Mains around £14.50", True)


def test_description_stays_under_its_heading():
    src = dict(title="Museum guide", snippet="## Sea House\nA harbor collection of historic boats and navigation tools.\n## Park\nRare birds.")
    intro = describe(dict(title="Sea House", source_id="a"), "Port", {"a": src})
    assert "historic boats" in intro["description"] and "birds" not in intro["description"]


def test_destination_fallback_respects_lookup_limit_and_weather_failure(monkeypatch):
    requests = []
    def fetch(url, params):
        requests.append(params["q"])
        if params["q"] == "Port":
            return [dict(name="Port", display_name="Port, Country", addresstype="city",
                         category="boundary", lat="42", lon="3")]
        return []
    class Forecast:
        def get(self, *args):
            raise TimeoutError()
    monkeypatch.setattr("time.sleep", lambda _: None)
    rows = [dict(title=f"Venue {i}", starts_at="2027-02-02T10:00", ends_at="2027-02-02T11:00",
                 source_url="https://example.org/venue") for i in range(6)]
    details = dict(destination="Port", zone="UTC", start="2027-02-02", end="2027-02-02")
    lookup = PublicPlaces(fetch)
    result = geography(dict(activities=rows), details, lookup, Forecast())
    assert result["center"] == dict(latitude=42, longitude=3)
    assert len(requests) == 5 and not result["places"] and not result["weather"]
    assert result["diagnostics"][0]["status"] == "no results"
    assert result["diagnostics"][4]["status"] == "pending"
    geography(dict(activities=rows), details, lookup, Forecast(), 1)
    assert requests[-2:] == ["Venue 4, Port", "Venue 5, Port"]
