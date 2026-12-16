from unittest import TestCase
from travel_planner.geography.locations import nearby, distance_miles


class Geography(TestCase):
    def test_order_and_missing(self):
        places = [dict(latitude=0, longitude=x) for x in (.1, -.1, 0, 1, None)]
        places.append(dict(latitude=0, longitude=0, uncertain=True))
        matches, missing = nearby((0, 0), places)
        self.assertEqual([p for _, p in matches], [places[2], *places[:2]])
        self.assertEqual(missing, places[4:])

    def test_bounds(self):
        for radius in [0, 26, 2.5, True]:
            with self.assertRaises(ValueError):
                nearby((0, 0), [], radius)
        for value in [91, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                nearby((value, 0), [])
        self.assertAlmostEqual(distance_miles((0, 179.99), (0, -179.99)), 1.382, places=3)


class Weather(TestCase):
    def test_freshness_coverage_and_units(self):
        from datetime import datetime, timedelta, timezone
        from travel_planner.geography.weather import weather_view

        now = datetime(2027, 1, 2, 12, tzinfo=timezone.utc)
        day = now.date()
        data = dict(fetched=now - timedelta(minutes=30), observed=now - timedelta(hours=2),
                    daily={"time": [day.isoformat()], "temperature_2m_max": [10]},
                    daily_units={"temperature_2m_max": "°C"}, current={"temperature_2m": 5},
                    current_units={"temperature_2m": "°C"})
        result = weather_view(data, day, now, fahrenheit=True)
        self.assertEqual(result["high"], 50)
        self.assertIn("observed", result)
        self.assertEqual(result["current"], 41)
        self.assertIsNone(weather_view(data, day + timedelta(days=1), now))
        self.assertIsNone(weather_view(data, day, now + timedelta(seconds=1)))
        data["observed"] -= timedelta(seconds=1)
        self.assertNotIn("observed", weather_view(data, day, now))
        self.assertEqual(weather_view(data, day, now)["high"], 10)


class Radius(TestCase):
    def test_exact_boundary(self):
        from unittest.mock import patch
        place = dict(latitude=1, longitude=1)
        with patch("travel_planner.geography.locations.distance_miles", return_value=25):
            self.assertEqual(nearby((0, 0), [place], 25)[0], [(25, place)])
            self.assertEqual(nearby((0, 0), [place], 24)[0], [])

    def test_distance_properties(self):
        for lat in range(-90, 91, 15):
            for lon in range(-180, 181, 30):
                point = (lat, lon)
                self.assertEqual(distance_miles(point, point), 0)
                self.assertAlmostEqual(distance_miles(point, (45, 30)), distance_miles((45, 30), point))


class Providers(TestCase):
    def test_public_venue_and_cache(self):
        from travel_planner.geography.locations import PublicPlaces

        calls = []
        def fetch(endpoint, params):
            calls.append((endpoint, params))
            return [{"display_name": "Gallery, Paris", "lat": "48.8", "lon": "2.3"}]

        lookup = PublicPlaces(fetch)
        self.assertEqual(lookup.lookup("Gallery", "Paris")["longitude"], 2.3)
        self.assertIsNone(lookup.lookup("Gallery", "Madrid"))
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][1]["q"], "Gallery, Paris")

    def test_exact_public_name_resolves_ambiguous_city_results(self):
        from travel_planner.geography.locations import PublicPlaces

        candidates = [
            {"name": "Gallery (annex)", "display_name": "Gallery annex, Paris", "lat": "48.9", "lon": "2.3"},
            {"name": "Gallery", "display_name": "Gallery, Paris", "lat": "48.8", "lon": "2.3"},
        ]
        service = PublicPlaces(lambda endpoint, params: candidates)
        self.assertEqual(service.lookup("Gallery", "Paris")["latitude"], 48.8)
        candidates.append(dict(candidates[-1], lat="48.7"))
        service.cache.clear()
        self.assertIsNone(service.lookup("Gallery", "Paris"))


def test_localized_city_match_requires_address_component():
    from travel_planner.geography.locations import PublicPlaces
    results = [{"namedetails": {"name:en": "Trevi Fountain"}, "display_name": "Fontana di Trevi, Roma, Italy", "lat": "41.9", "lon": "12.48"}]
    places = PublicPlaces(lambda *_: results)
    city = dict(name="Roma", type="city", namedetails={"name:en":"Rome"},
                display_name="Roma, Italy",lat="41.9",lon="12.5")
    results.insert(0, city)
    assert places.lookup("Rome, Italy", "Rome, Italy")
    results.remove(city)
    assert places.lookup("Trevi Fountain", "Rome, Italy")
    assert not places.lookup("Trevi Fountain", "Trevi")


def test_named_alias_and_station_do_not_collide():
    from travel_planner.geography.locations import PublicPlaces
    place = dict(name="Museo",namedetails={"name:en":"Museum of Fine Arts"},
                 display_name="Museo, City",address={"city":"City"},lat="40",lon="10")
    results = [place,dict(place,type="tram_stop",lat="41")]
    places = PublicPlaces(lambda *_:results)
    assert places.lookup("Fine Arts Museum","City")["latitude"]==40
    assert places.cached_exact("Fine Arts Museum","City")["latitude"]==40
    assert places.cached_exact("Fine Arts Museum","Elsewhere") is None


def test_metropolitan_hierarchy_and_saved_names(monkeypatch):
    from travel_planner.geography.locations import PublicPlaces
    from travel_planner.geography.preview import lookup_name
    monkeypatch.setattr("time.sleep",lambda _:None)
    assert lookup_name(dict(title="Fort of Lakeport",canonical_name="Fort of"),"Lakeport")=="Fort of Lakeport"
    assert lookup_name(dict(title="Harbour Museum Entry Tickets"),"Lakeport")=="Harbour Museum"
    results=[dict(name="Lakeport",address=dict(country_code="ca"),display_name="Lakeport, Canada",
                  lat=42,lon=-80,type="city"),
             dict(name="Greater Lakeport",namedetails={"_place_name":"Lakeport"},
                  address=dict(country_code="gb"),display_name="Greater Lakeport, UK",type="city",lat=51,lon=0)]
    places=PublicPlaces(lambda *a:results)
    assert places.lookup("Lakeport","Lakeport",region="gb")["latitude"]==51
    results[:]=[dict(name="Marina Hall",display_name="Marina Hall, West Ward, Greater Lakeport, UK",
                     type="museum",address=dict(city="West Ward",country_code="gb"),lat=51.02,lon=.01)]
    assert places.lookup("Marina Hall","Lakeport",region="gb")
    diagnostic={}
    assert not places.lookup("Marina Hall","Lakeport",region="ca",diagnostic=diagnostic)
    assert diagnostic["status"]=="outside destination"


def test_assisted_lookup_needs_cited_street_and_external_match(monkeypatch):
    from types import SimpleNamespace
    from threading import Lock
    from travel_planner.geography.preview import research_location
    from travel_planner.geography.locations import PublicPlaces
    calls=[]
    source=dict(title="Harbour Hall",url="https://example.org/hall",
                content="# Harbour Hall\nHarbour Hall is located at 12 Bay Street in Northport.")
    model=SimpleNamespace(generate=lambda *a,**kw:dict(index=1,address="12 Bay Street"))
    trips=SimpleNamespace(model=model,model_slot=Lock(),repository=SimpleNamespace(
        reserve_discovery=lambda *a,**kw:calls.append("search")),search=SimpleNamespace(search=lambda *a,**kw:[source]))
    def fetch(url,params):
        calls.append(params["q"])
        return [dict(name="Building",display_name="Building, Northport",type="house",
                     address=dict(city="Northport",road="Bay Street",house_number="12"),lat=40,lon=2)]
    places=PublicPlaces(fetch)
    args=trips,places,"owner","trip",1,dict(destination="Northport",zone="UTC"),dict(
        activities=[dict(title="Harbour Hall",source_url=source["url"])]),1
    assert research_location(*args)["located"]
    assert calls==["search","12 Bay Street, Northport"]
    assert places.cached_exact("Harbour Hall","Northport")["precision"]=="address"
    places.cache.clear()
    model.generate=lambda *a,**kw:dict(index=1,address="91 Bay Street")
    assert not research_location(*args)["located"]
    assert calls[-1]=="search"
