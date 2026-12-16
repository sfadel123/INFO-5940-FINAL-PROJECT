"""Strict capability list. No model-provided URL, identity, cost or persistence command."""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo
from decimal import Decimal
from ..contracts import CandidateEvidence, ContextRequest, ResearchRequest, Inspection, GeographyRequest, CostRequest, Proposal
from ..adapters.search import RecordedSearch
from ..adapters.sources import collect_sources
from ..currency.costs import Basis, display_cents, party_price, usd_per_unit
from ..geography.locations import PublicPlaces, distance_miles
from ..preferences import discovery_cap
from .venue_quality import clean
from .research import normalized
from .trip_views import public_link


TOOLS = {
    "get_trip_context": (ContextRequest, "Read active preferences or scheduled visits."),
    "research": (ResearchRequest, "Find named candidates for the active destination through Tavily."),
    "inspect_venue": (Inspection, "Read specific evidence for a discovered candidate."),
    "check_geography": (GeographyRequest, "Check supported locations, transfers and weather with consent."),
    "calculate_costs": (CostRequest, "Price referenced offers for the confirmed party and display currency."),
    "validate_itinerary": (Proposal, "Check a draft without changing saved data."),
}


def functions():
    return [dict(type="function", name=name, description=description, strict=True,
                 parameters=contract.model_json_schema()) for name, (contract, description) in TOOLS.items()]


def supported(row):
    passage = row["passage"]
    if not normalized(clean(row["title"])) or not public_link(row["url"]):
        return False
    fields = [row.get(k, "") for k in ("title","address","hours","meeting")]
    fields.extend(row.get("aliases", []))
    fields.extend(row.get("includes", []))
    return all(value.casefold() in passage.casefold() for value in fields)


def verified_offer(row):
    offer = row.get("offer")
    if not offer or offer.get("eligibility","all") != "all":
        return None
    amount = offer["low"]
    if "high" in offer:
        amount += "-" + offer["high"]
    label = ("from " if offer.get("from") else "") + offer["currency"] + " " + amount
    label += " per " + offer["basis"] + (" per night" if offer.get("nightly") else "")
    if label in row["passage"] and ("from " + label) not in row["passage"]:
        return offer



def outcome(status="ok", **data):
    return dict(status=status, **data)


class FixtureTools:
    """One operation. Fixture metadata is supplied by the test host, never the model."""
    def __init__(self, prefs, context, catalog, *, known=(), reserve=None, owner=None, trip_id=None, retrieved=None, guard=None):
        self.owner, self.trip_id, self.retrieved = owner, trip_id, retrieved or datetime.now(timezone.utc)
        self.guard = guard
        self.prefs = prefs
        self.context = context
        self.catalog = catalog
        self.search = RecordedSearch(catalog.get("queries", {}))
        self.known = set(known)
        self.reserve = reserve
        self.remaining = discovery_cap(prefs.start, prefs.end)
        self.location_budget = 5
        self.points = {}
        self.places = PublicPlaces(self._lookup)
        self.rates = {}
        self.today = datetime.now(ZoneInfo(prefs.zone)).date()
        self.rate_day = catalog.get("rate_day")
        if self.rate_day and 0 <= (self.today-date.fromisoformat(self.rate_day)).days <= 7:
            self.rates = {k:Decimal(v) for k,v in catalog["rates"].items()}

    def get_trip_context(self, args):
        data = self.context if args.section=="all" else {args.section:self.context[args.section]}
        return outcome(data=data, searches_left=self.remaining)

    def venue(self, key):
        if key not in self.known:
            raise ValueError("Unknown reference")
        row = self.catalog["venues"][key]
        if row["destination"] != self.prefs.destination or not supported(row):
            raise ValueError("Foreign destination")
        return row

    def research(self, args):
        if self.remaining <= 0:
            return outcome("denied", issue="discovery_limit")
        if self.reserve:
            from ..repositories.sqlite import VersionConflict
            try:
                self.reserve()
            except VersionConflict:
                self.remaining = 0
                return outcome("denied",issue="discovery_limit")
        self.remaining -= 1
        query = (self.prefs.destination, args.language, args.query)
        raw = self.search.search(query, limit=5, timeout=1)
        sources = {s["url"]:s for s in collect_sources(raw)}
        results = []
        for key,row in self.catalog["venues"].items():
            src = sources.get(row["url"])
            if (row["destination"] != self.prefs.destination or not src or
                    row["passage"] not in src["snippet"] or not supported(row)):
                continue
            self.known.add(key)
            results.append(CandidateEvidence(candidate=key, title=row["title"], evidence=row["passage"],
                                url=row["url"], offer=key if verified_offer(row) else None,
                                retrieved_at=self.retrieved).model_dump(mode="json"))
        return outcome("ok" if results else "unavailable", sources=results, searches_left=self.remaining)

    def inspect_venue(self, args):
        row = self.venue(args.candidate)
        groups = {"identity":["title","aliases"], "price":["offer"], "hours":["hours"],
                  "meals":["includes"], "location":["address","meeting","pickup"]}
        fields = {k:row[k] for group in args.fields for k in groups[group] if k in row}
        if "offer" in fields and not verified_offer(row):
            del fields["offer"]
        return outcome("partial" if any(not any(k in fields for k in groups[g]) for g in args.fields)
                       else "ok", source=args.candidate, fields=fields, evidence=row["passage"])

    def _lookup(self, endpoint, params):
        # PublicPlaces is always constructed with this in-memory fetcher.
        return self.catalog.get("locations",{}).get(params["q"], [])

    def check_geography(self, args):
        day = date.fromisoformat(args.day)
        if not self.catalog.get("consent") or not self.prefs.start <= day <= self.prefs.end:
            return outcome("denied", issue="consent_or_date")
        from ..geography.locations import coordinates
        points, legs = {}, []
        previous = None
        for key in args.candidates:
            row = self.venue(key)
            address = row.get("meeting") or row.get("address","")
            aliases = row.get("aliases",[])
            hit = None
            if not row.get("pickup") and self.location_budget:
                self.location_budget -= 1
                hit = self.places.lookup(row["title"],self.prefs.destination,address=address,
                                         meeting=bool(row.get("meeting")),alternate=True,local_names=[] if address else aliases)
            if hit:
                point = hit["latitude"],hit["longitude"]
                coordinates(*point)
                points[key] = dict(status="approximate",coordinates=list(point))
                if previous:
                    miles = distance_miles(previous,point)
                    legs.append(dict(miles=round(miles,2),walking_minutes=round(miles*25)
                                     if args.mode=="walking" else None))
                previous = point
            else:
                points[key] = dict(status="pickup" if row.get("pickup") else "unresolved")
                previous = None
        self.points.update(points)
        return outcome("ok" if all("coordinates" in p for p in points.values()) else "partial",
                       places=points,legs=legs,weather=self.catalog.get("weather",{}).get(
                           (self.prefs.destination,args.day)) if 0 <= (day-self.today).days <= 15 else None)

    def quote(self, key):
        return self.price_offer(verified_offer(self.venue(key)))

    def price_offer(self, offer):
        p = self.prefs
        if not offer:
            return None
        def total(value):
            return party_price(Decimal(value),Basis(offer["basis"]),party_size=p.party_size,
                               rooms=p.rooms,nightly=offer.get("nightly",False),nights=(p.end-p.start).days)
        low,high = total(offer["low"]),total(offer.get("high",offer["low"]))
        if low is None or high is None or low > high:
            return None
        source = offer["currency"]
        src,dst = usd_per_unit(source,self.rates),usd_per_unit(p.currency,self.rates)
        rate = Decimal(1) if source==p.currency else src/dst if src and dst else None
        return dict(original=source,low=str(low),high=None if offer.get("from") else str(high),
                    display=p.currency,rate=str(rate) if rate else None,
                    rate_date=self.rate_day if source!=p.currency and rate else None,
                    party=str(display_cents(low*rate)) if rate else None,
                    upper=str(display_cents(high*rate)) if rate and not offer.get("from") else None,
                    exact=bool(rate and low==high and not offer.get("from")))

    def calculate_costs(self, args):
        if len(set(args.offers)) != len(args.offers):
            return outcome("conflict",issue="duplicate_offer")
        amounts = {k:self.quote(k) for k in args.offers}
        return outcome("ok" if all(a and a["exact"] for a in amounts.values()) else "partial",
                       amounts=amounts, known_total=str(display_cents(sum(
                           (Decimal(a["low"])*Decimal(a["rate"]) for a in amounts.values()
                            if a and a["exact"]),Decimal(0)))))

    def validate_itinerary(self, proposal):
        from .planning import check_agent_schedule
        return check_agent_schedule(self,proposal)
