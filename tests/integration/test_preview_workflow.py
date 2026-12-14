from datetime import datetime

from travel_planner.application.availability import allows, window
from travel_planner.geography.preview import geography


def test_admission_and_service_boundaries():
    start = datetime(2027, 1, 10, 13, 0)
    assert not allows({"schedule_evidence":"Last entry at 12:45"}, start, 45, None)
    assert not allows({"schedule_evidence":"Lunch service: 12:00–13:30"}, start, 60, 13)
    assert allows({"schedule_evidence":"Lunch service: 12:00–14:00"}, start, 60, 13)
    winter = {"hours_quote":"Daily 09:00–18:00", "schedule_evidence":"09:00–16:00 until 28 February"}
    assert window(winter, start.date()) == "Daily 09:00–16:00"


def test_paging_is_stable_and_transfers_only_use_resolved_neighbors():
    class Places:
        def __init__(self):
            self.found = {}

        def cached_exact(self, name, city):
            return self.found.get(name)

        def lookup(self, name, city, **kw):
            if name != "Venue 2":
                self.found[name] = dict(name=name, latitude=41, longitude=12 + len(self.found)/100)
                return self.found[name]

    class Engine:
        def minutes(self, origin, destination, when):
            assert origin != destination and when.hour == 10
            return dict(walking=8.5, transit=12, driving=-1, invalid=40)

    class Forecasts:
        def get(self, *args):
            return []

    places = Places()
    plan = dict(activities=[dict(title=f"Venue {i}", source_url="https://example.org/visit",
        starts_at="2027-01-10T09:00", ends_at="2027-01-10T10:00") for i in range(1,8)])
    details = dict(destination="Rome", zone="Europe/Rome", start="2027-01-10", end="2027-01-10")
    first = geography(plan, details, places, Forecasts())
    assert first["checked"] == 5 and "routes" not in first["legs"][2]
    second = geography(plan, details, places, Forecasts(), 1, Engine())
    assert second["checked"] == 2 and second["unknown"] == ["2. Venue 2"]
    assert "walk" not in second["legs"][0]
    assert second["legs"][-1]["routes"] == {"walking":9, "transit":12}
