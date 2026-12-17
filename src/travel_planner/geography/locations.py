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


def zone_country(zone):
    """Country hint only for a named IANA zone, never inferred from venue text."""
    from zoneinfo import TZPATH
    from pathlib import Path
    for root in TZPATH:
        try:
            with (Path(root)/"zone.tab").open(encoding="utf-8") as table:
                for line in table:
                    parts = line.strip().split("\t")
                    if len(parts)>=3 and parts[2]==zone:
                        return parts[0].lower()
        except OSError:
            continue
    return ""


def street_part(address):
    import re
    parts = address.split(",")
    return next((s.strip() for s in parts if re.search(r"\d",s) and " " in s.strip()), parts[0].strip())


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

    def lookup(self, name, destination, *, cached_only=False, address="", alternate=False, diagnostic=None, meeting=False, local_names=(), address_only=False, region="", researched_address=""):
        global _last_request
        from time import monotonic, sleep
        from ..application.research import normalized
        import re

        city, _, country = destination.partition(",")
        aliases = {normalized(city)}
        scope = normalized(destination), region
        aliases.update(self.city_names.get(scope,()))
        if not normalized(city):
            return None
        center = name == destination
        original = name
        key = normalized(name) if not meeting else "@meeting", scope, normalized(address)
        # A corroborated street may refine a search, never change the saved visit.
        if researched_address and not address:
            address = researched_address
            address_only = True
        name = re.split(r"\s+[–—]\s+",name)[0]
        # Parentheses usually qualify the venue (street, branch or type).
        # They are never sufficient evidence of identity on their own.
        base = city.strip() if center else name.partition("(")[0].strip()
        if not normalized(base):
            return None
        qualifier = normalized(name.partition("(")[2].partition(")")[0])
        names = {normalized(name), normalized(base)}
        names.update(normalized(n) for n in local_names if n)
        names.update(n.removeprefix("the ") for n in list(names))
        short = base
        street = street_part(address)
        def street_key(value):
            # Only expand terminal street types, never parts of venue names.
            return re.sub(r"\bst(?= (?:\d+\w*)$|$)", "street", normalized(value))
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
            if not center and not meeting and not address_only and normalized(short).endswith(" "+normalized(city)) and not country:
                query = short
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
            if diagnostic is not None and results == {"transient": True} and center:
                diagnostic.update(status="city unavailable")
            if diagnostic is not None and isinstance(results, list):
                diagnostic.update(results=len(results), status="no results" if not results else "ambiguous or rejected")
            found = {}
            reason = "no results"
            for candidate in results if isinstance(results, list) else []:
                try:
                    reason = "invalid place data"
                    labels = candidate["display_name"].split(",")
                    addr = candidate.get("address") or {}
                    cities = {normalized(addr[k]) for k in ("city","town","village","municipality") if addr.get(k)}
                    reason = "outside destination"
                    if region and addr.get("country_code") and addr["country_code"].lower()!=region:
                        continue
                    if center:
                        if candidate.get("addresstype", candidate.get("type")) not in ("city","town","municipality"):
                            continue
                        city_names = {normalized(candidate.get("name") or labels[0])}
                        city_names.update(normalized(v) for k,v in (candidate.get("namedetails") or {}).items()
                                          if (k.startswith("name") or k=="_place_name") and isinstance(v,str))
                        if not city_names.intersection(aliases):
                            continue
                    elif not aliases.intersection(cities | {normalized(x) for x in labels[1:]} |
                            {normalized(addr[k]) for k in ("municipality","city","borough","city_district") if addr.get(k)}):
                        continue
                    if country and normalized(country) not in {normalized(x) for x in labels[1:] + list(addr.values())}:
                        continue
                    variants = {normalized(v) for k,v in (candidate.get("namedetails") or {}).items()
                                if k.startswith(("name", "alt_name", "official_name")) and isinstance(v,str)}
                    variants.add(normalized(candidate.get("name") or labels[0]))
                    variants.update(n.removeprefix("the ") for n in list(variants))
                    words = lambda s: sorted(w for w in s.split() if w not in ("the","of","de","di","del","dell","la","le"))
                    reordered = any(len(words(a))>=2 and words(a)==words(b) for a in names for b in variants)
                    kind = candidate.get("type","")
                    category = candidate.get("category") or candidate.get("class")
                    reason = "unrelated feature type"
                    if category in ("highway","railway","public_transport") or (category=="boundary" and not center) or kind in (
                            "bus_stop","tram_stop","station","platform","parking","pedestrian","subway_entrance","road","residential"):
                        continue
                    food = kind in ("cafe","restaurant","pub","bar","fast_food","biergarten")
                    brand = re.sub(r"^(?:cafe|restaurant|bistro) ","",normalized(base))
                    brand_match = (food and len(brand)>=5 and any(
                        re.sub(r"^(?:cafe|restaurant|bistro) ","",v)==brand for v in variants))
                    road = normalized(addr.get("road") or addr.get("pedestrian") or "")
                    number = normalized(addr.get("house_number") or "")
                    road = street_key(road)
                    exact_address = bool(road and number and street_key(street) in (road+" "+number, number+" "+road))
                    identity = bool(names.intersection(variants) or reordered or brand_match)
                    precision = "venue"
                    reason = "address not confirmed"
                    if meeting or (address_only and not identity):
                        if not exact_address:
                            continue
                        precision = "meeting" if meeting else "address"
                    elif not center and not identity:
                        reason = "venue name mismatch"
                        continue
                    location = normalized(candidate["display_name"]+" "+" ".join(variants))
                    reason = "branch mismatch"
                    if not meeting and qualifier and not re.search(r"\b"+re.escape(qualifier)+r"\b",location):
                        if not (kind=="museum" and qualifier.endswith(" museum")):
                            continue
                    reason = "street mismatch"
                    if address and not meeting and addr.get("road"):
                        if road and not exact_address and f" {road} " not in f" {normalized(address)} ":
                            continue
                        if addr.get("house_number") and re.search(r"\d",street):
                            reason = "house number mismatch"
                            if not set(number.split()).issubset(normalized(street).split()):
                                continue
                    reason = "invalid coordinates"
                    tags = candidate.get("extratags") or {}
                    website = None if precision!="venue" else validated_url(tags.get("website") or tags.get("contact:website"))
                    lat, lon = float(candidate["lat"]), float(candidate["lon"])
                    coordinates(lat, lon)
                    listing = None
                    if candidate.get("osm_type") in ("node", "way", "relation") and str(candidate.get("osm_id","")).isdigit():
                        listing = f"https://www.openstreetmap.org/{candidate['osm_type']}/{candidate['osm_id']}"
                    if not center and any(distance_miles((lat,lon),other)<0.02 and
                                          hit["_identity"]==(kind,normalized(labels[0]),road,number)
                                          for other,hit in found.items()):
                        continue
                    found[lat,lon] = dict(_identity=(kind,normalized(labels[0]),road,number),name=original, listing=listing, latitude=lat, longitude=lon,
                                          source="OpenStreetMap", precision=precision, approximate=True, _website=website)
                    if center:
                        found[lat,lon]["_city_names"] = sorted(city_names)
                except (KeyError, TypeError, ValueError, AttributeError, IndexError):
                    continue
            if len(found) == 1:
                if len(self.cache) >= 256:
                    self.cache.pop(next(iter(self.cache)))
                match = next(iter(found.values()))
                match.pop("_identity",None)
                if center:
                    if len(self.city_names)>=256:
                        self.city_names.pop(next(iter(self.city_names)))
                    self.city_names[scope] = match.pop("_city_names")
                self.cache[key] = (monotonic(), match)
                return self.cache[key][1]
            if isinstance(results,list):
                if len(self.misses) >= 512:
                    self.misses.pop(next(iter(self.misses)))
                status = "multiple plausible locations" if found else reason
                if diagnostic is not None:
                    diagnostic.update(status=status)
                self.misses[key,normalized(query)] = (monotonic(),status)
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
        with build_opener(NoRedirect()).open(query, timeout=10) as response:
            return json.loads(response.read(256 * 1024))
    except (OSError, ValueError) as exc:
        # A transient failure of an optional city-name lookup should not
        # discard venue queries. Never continue on throttling or denial.
        if isinstance(exc,TimeoutError) or getattr(exc,"code",None) in (500,502,503,504):
            return {"transient": True}
        return None
