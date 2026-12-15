"""Local filtering of pre-scoped public places. No position is stored or sent."""

from ..adapters.link_availability import validated_url
from math import asin, cos, isfinite, radians, sin, sqrt


def coordinates(latitude, longitude):
    for value, bound in ((latitude, 90), (longitude, 180)):
        if type(value) not in (int, float) or not -bound <= value <= bound or not isfinite(value):
            raise ValueError("Invalid latitude or longitude")
    return radians(latitude), radians(longitude)


def distance_miles(origin, target):
    lat1, lon1 = coordinates(*origin)
    lat2, lon2 = coordinates(*target)
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 3958.7613 * asin(sqrt(min(1, a)))


def nearby(origin, places, radius=10):
    """Return (distance, place) pairs and separate unlocated places in input fit order."""
    if type(radius) is not int or not 1 <= radius <= 25:
        raise ValueError("Choose a whole number of miles from 1 to 25")
    coordinates(*origin)
    matches, unknown = [], []
    for place in places:
        if place.get("uncertain"):
            unknown.append(place)
            continue
        try:
            distance = distance_miles(origin, (place.get("latitude"), place.get("longitude")))
        except ValueError:
            unknown.append(place)
            continue
        if distance <= radius:
            matches.append((distance, place))
    return sorted(matches, key=lambda pair: pair[0]), unknown


class PublicPlaces:
    """Bounded Nominatim queries for named, sourced public venues."""

    def __init__(self, fetch=None):
        from threading import Lock

        self.fetch = fetch or fetch_public_json
        self.lock = Lock()
        self.cache = {}
        self.last_request = float("-inf")

    def cached_exact(self, name, destination, address=""):
        return self.lookup(name, destination, cached_only=True, address=address)

    def lookup(self, name, destination, *, cached_only=False, address="", alternate=False, diagnostic=None, meeting=False, local_names=()):
        from time import monotonic, sleep
        from ..application.research import normalized
        import re

        city, _, country = destination.partition(",")
        aliases = {normalized(city)}
        if "rome" in aliases:
            aliases.add("roma")
        if not normalized(city):
            return None
        center = name == destination
        original = name
        key = normalized(name) if not meeting else "@meeting", normalized(destination), normalized(address)
        name = re.split(r"\s+[–—]\s+",name)[0]
        # Parentheses usually qualify the venue (street, branch or type).
        # They are never sufficient evidence of identity on their own.
        base = city.strip() if center else name.partition("(")[0].strip()
        if not normalized(base):
            return None
        qualifier = normalized(name.partition("(")[2].partition(")")[0])
        names = {normalized(name), normalized(base)}
        names.update(re.sub(r"\s+(?:di|de|of|in) "+re.escape(alias)+r"$","",n)
                     for n in list(names) for alias in aliases)
        names.update(normalized(n) for n in local_names if n)
        short = base
        if meeting:
            if not address or not re.search(r"\d",address):
                return None
            short = address
        elif alternate and local_names:
            short = local_names[-1]
        elif alternate:
            hint = address or qualifier
            if hint:
                short += ", " + hint
            else:
                short = re.sub(r"^(?:café|cafe|restaurant|bistro|hotel)\s+", "",base,flags=re.I)
        with self.lock:
            stamp, match = self.cache.get(key, (0, None))
            if match and monotonic()-stamp < 7*86400:
                return match
            if cached_only:
                return None
            if diagnostic is not None:
                diagnostic.update(attempted=True, status="provider unavailable")
            sleep(max(0, 1-(monotonic()-self.last_request)))
            self.last_request = monotonic()
            results = self.fetch("https://nominatim.openstreetmap.org/search", {
                "q": destination if center else short + ", " + destination, "format": "jsonv2", "limit": 5,
                "accept-language": "en", "namedetails": 1, "extratags": 1, "addressdetails": 1,
            })
            if diagnostic is not None and isinstance(results, list):
                diagnostic.update(results=len(results), status="no results" if not results else "ambiguous or rejected")
            found = {}
            for candidate in results if isinstance(results, list) else []:
                try:
                    labels = candidate["display_name"].split(",")
                    addr = candidate.get("address") or {}
                    cities = {normalized(addr[k]) for k in ("city","town","village","municipality") if addr.get(k)}
                    if center:
                        if candidate.get("addresstype", candidate.get("type")) not in ("city","town","municipality"):
                            continue
                        if normalized(candidate.get("name") or labels[0]) not in aliases:
                            continue
                    elif not aliases.intersection(cities or {normalized(x) for x in labels[1:]}):
                        continue
                    if country and normalized(country) not in {normalized(x) for x in labels[1:] + list(addr.values())}:
                        continue
                    variants = {normalized(v) for k,v in (candidate.get("namedetails") or {}).items()
                                if k.startswith(("name", "alt_name", "official_name")) and isinstance(v,str)}
                    variants.add(normalized(candidate.get("name") or labels[0]))
                    words = lambda s: sorted(w for w in s.split() if w not in ("the","of","de","di","del","dell","la","le"))
                    reordered = any(len(words(a))>=2 and words(a)==words(b) for a in names for b in variants)
                    kind = candidate.get("type","")
                    category = candidate.get("category") or candidate.get("class")
                    if category in ("highway","railway","public_transport") or (category=="boundary" and not center) or kind in (
                            "bus_stop","tram_stop","station","platform","parking","pedestrian","subway_entrance","road","residential"):
                        continue
                    food = kind in ("cafe","restaurant","pub","bar","fast_food","biergarten")
                    brand = re.sub(r"^(?:cafe|restaurant|bistro) ","",normalized(base))
                    brand_match = (food and len(brand)>=5 and any(
                        re.sub(r"^(?:cafe|restaurant|bistro) ","",v)==brand for v in variants))
                    if meeting:
                        road = normalized(addr.get("road") or addr.get("pedestrian") or "")
                        number = normalized(addr.get("house_number") or "")
                        if not road or not number or normalized(address) not in (road+" "+number, number+" "+road):
                            continue
                    elif not (names.intersection(variants) or reordered or brand_match):
                        continue
                    location = normalized(candidate["display_name"]+" "+" ".join(variants))
                    if not meeting and qualifier and not re.search(r"\b"+re.escape(qualifier)+r"\b",location):
                        if not (kind=="museum" and qualifier.endswith(" museum")):
                            continue
                    if address and not meeting and addr.get("road"):
                        road = normalized(addr["road"])
                        if road and f" {road} " not in f" {normalized(address)} ":
                            continue
                        if addr.get("house_number") and re.search(r"\d",address):
                            if normalized(addr["house_number"]) not in normalized(address).split():
                                continue
                    tags = candidate.get("extratags") or {}
                    website = None if meeting else validated_url(tags.get("website") or tags.get("contact:website"))
                    lat, lon = float(candidate["lat"]), float(candidate["lon"])
                    coordinates(lat, lon)
                    listing = None
                    if candidate.get("osm_type") in ("node", "way", "relation") and str(candidate.get("osm_id","")).isdigit():
                        listing = f"https://www.openstreetmap.org/{candidate['osm_type']}/{candidate['osm_id']}"
                    found[lat,lon] = dict(name=original, listing=listing, latitude=lat, longitude=lon,
                                          source="OpenStreetMap", approximate=True, _website=website)
                except (KeyError, TypeError, ValueError, AttributeError, IndexError):
                    continue
            if len(found) == 1:
                if len(self.cache) >= 256:
                    self.cache.pop(next(iter(self.cache)))
                self.cache[key] = (monotonic(), next(iter(found.values())))
                return self.cache[key][1]
        return None


def fetch_public_json(endpoint, params):
    import json
    from urllib.parse import urlencode
    from urllib.request import Request, build_opener
    from ..adapters.search import NoRedirect

    try:
        query = Request(endpoint + "?" + urlencode(params),
                        headers={"User-Agent": "INFO-5940-Cultural-Travel-Planner/1.0",
                                 "Accept": "application/json"})
        with build_opener(NoRedirect()).open(query, timeout=4) as response:
            return json.loads(response.read(256 * 1024))
    except (OSError, ValueError):
        return None
