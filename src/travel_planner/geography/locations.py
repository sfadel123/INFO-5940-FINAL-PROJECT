"""Local filtering of pre-scoped public places. No position is stored or sent."""

from ..adapters.link_availability import validated_url
from threading import Lock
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


# All public lookups within this application share one request clock.
_public_lock = Lock()
_last_request = float("-inf")


class PublicPlaces:
    """Bounded Nominatim queries for named, sourced public venues."""

    def __init__(self, fetch=None):
        self.fetch = fetch or fetch_public_json
        self.lock = _public_lock if fetch is None else Lock()
        self.misses = {}
        self.city_names = {}
        self.cache = {}
        self.last_request = float("-inf")

    def cached_exact(self, name, destination, address=""):
        return self.lookup(name, destination, cached_only=True, address=address)

    def lookup(self, name, destination, *, cached_only=False, address="", alternate=False, diagnostic=None, meeting=False, local_names=(), address_only=False):
        global _last_request
        from time import monotonic, sleep
        from ..application.research import normalized
        import re

        city, _, country = destination.partition(",")
        aliases = {normalized(city)}
        aliases.update(self.city_names.get(normalized(destination),()))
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
        street = address.partition(",")[0].strip()
        if meeting or address_only:
            if not address or not re.search(r"\d",address):
                return None
            short = street if address_only else address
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
            query = destination if center else short + ", " + destination
            miss = self.misses.get((key,normalized(query)))
            if miss and monotonic() - miss[0] < 900:
                if diagnostic is not None:
                    diagnostic.update(status=miss[1])
                return None
            if diagnostic is not None:
                diagnostic.update(attempted=True, status="provider unavailable")
            if self.lock is _public_lock:
                self.last_request = _last_request
            sleep(max(0, 1-(monotonic()-self.last_request)))
            self.last_request = monotonic()
            if self.lock is _public_lock:
                _last_request = self.last_request
            results = self.fetch("https://nominatim.openstreetmap.org/search", {
                "q": query, "format": "jsonv2", "limit": 5,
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
                        city_names = {normalized(candidate.get("name") or labels[0])}
                        city_names.update(normalized(v) for k,v in (candidate.get("namedetails") or {}).items()
                                          if k.startswith("name") and isinstance(v,str))
                        if not city_names.intersection(aliases):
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
                    road = normalized(addr.get("road") or addr.get("pedestrian") or "")
                    number = normalized(addr.get("house_number") or "")
                    exact_address = bool(road and number and normalized(street) in (road+" "+number, number+" "+road))
                    identity = bool(names.intersection(variants) or reordered or brand_match)
                    precision = "venue"
                    if meeting or (address_only and not identity):
                        if not exact_address:
                            continue
                        precision = "meeting" if meeting else "address"
                    elif not center and not identity:
                        continue
                    location = normalized(candidate["display_name"]+" "+" ".join(variants))
                    if not meeting and qualifier and not re.search(r"\b"+re.escape(qualifier)+r"\b",location):
                        if not (kind=="museum" and qualifier.endswith(" museum")):
                            continue
                    if address and not meeting and addr.get("road"):
                        road = normalized(addr["road"])
                        if road and f" {road} " not in f" {normalized(address)} ":
                            continue
                        if addr.get("house_number") and re.search(r"\d",street):
                            if not set(number.split()).issubset(normalized(street).split()):
                                continue
                    tags = candidate.get("extratags") or {}
                    website = None if precision!="venue" else validated_url(tags.get("website") or tags.get("contact:website"))
                    lat, lon = float(candidate["lat"]), float(candidate["lon"])
                    coordinates(lat, lon)
                    listing = None
                    if candidate.get("osm_type") in ("node", "way", "relation") and str(candidate.get("osm_id","")).isdigit():
                        listing = f"https://www.openstreetmap.org/{candidate['osm_type']}/{candidate['osm_id']}"
                    found[lat,lon] = dict(name=original, listing=listing, latitude=lat, longitude=lon,
                                          source="OpenStreetMap", precision=precision, approximate=True, _website=website)
                    if center:
                        found[lat,lon]["_city_names"] = sorted(city_names)
                except (KeyError, TypeError, ValueError, AttributeError, IndexError):
                    continue
            if len(found) == 1:
                if len(self.cache) >= 256:
                    self.cache.pop(next(iter(self.cache)))
                match = next(iter(found.values()))
                if center:
                    if len(self.city_names)>=256:
                        self.city_names.pop(next(iter(self.city_names)))
                    self.city_names[normalized(destination)] = match.pop("_city_names")
                self.cache[key] = (monotonic(), match)
                return self.cache[key][1]
            if isinstance(results,list):
                if len(self.misses) >= 512:
                    self.misses.pop(next(iter(self.misses)))
                self.misses[key,normalized(query)] = (monotonic(),"ambiguous or rejected" if results else "no results")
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
