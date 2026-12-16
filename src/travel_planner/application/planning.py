"""Validate preferences and a provider proposal against server-held evidence."""

import re
from calendar import month_abbr, month_name
from datetime import date, datetime
from functools import cache
from zoneinfo import ZoneInfo, available_timezones

from decimal import Decimal
from enum import Enum

from ..contracts import Category
from ..preferences import validate_trip
from ..validation.evidence import validate_reference
from ..validation.plan import validate_mode, verify_category_budgets
from ..validation.schedule import validate_schedule


def validate_confirmed_preferences(preferences, now=None):
    if now is None:
        now = datetime.now(ZoneInfo("UTC"))
    validate_trip(preferences, now.astimezone(ZoneInfo(preferences.zone)).date())


def validate_proposal(preferences, owner_id, trip_id, activities, evidence, comparables, flags,
                      *, budget_rate=Decimal(1), coordinated=False):
    if set(evidence) != {item.item_id for item in activities}:
        raise ValueError("Every scheduled item requires exactly one evidence reference")
    for source in evidence.values():
        validate_reference(source, owner_id, trip_id)
    activity_count = sum(item.category is Category.ACTIVITIES for item in activities)
    if len(flags) != activity_count:
        raise ValueError("Every activity requires a locality and baseline assessment")
    validate_mode(preferences.mode, flags)
    validate_schedule(activities, preferences.start, preferences.end, preferences.zone, coordinated=coordinated)
    category_caps = {
        category: budget * preferences.party_size * budget_rate
        for category, budget in preferences.budgets.items()
    }
    outcomes = verify_category_budgets(comparables, category_caps)
    if False in outcomes.values():
        raise ValueError("The proposal exceeds a category budget")
    if preferences.total_budget_per_person is not None:
        known = sum(c for group in comparables.values() for c in group if c is not None)
        if known > preferences.total_budget_per_person * preferences.party_size * budget_rate:
            raise ValueError("The plan exceeds the overall spending limit")
    if not activities:
        raise ValueError("No suitable activities found")
    return outcomes


MONTHS = {name.casefold(): number for names in (month_name, month_abbr)
          for number, name in enumerate(names) if name}
MONTH_PATTERN = "|".join(sorted(MONTHS, key=len, reverse=True))
DATE_RANGE = re.compile(
    rf"\b(?P<month>{MONTH_PATTERN})\.?\s+(?P<start>\d{{1,2}})\s*(?:[-–—]|to|through)\s*"
    rf"(?:(?P<end_month>{MONTH_PATTERN})\.?\s+)?(?P<end>\d{{1,2}})(?!\d)"
    r"(?:\s*,?\s+(?P<year>\d{4}))?\b", re.IGNORECASE,
)
DATE_LANGUAGE = re.compile(rf"\b(?:{MONTH_PATTERN})\.?\s+\d|\b\d{{4}}-\d{{2}}-\d{{2}}\b|"
                           r"\b(?:today|tomorrow|weekend|next week|days? later)\b", re.IGNORECASE)
PARTY_NUMBERS = dict(zip(
    ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"),
    range(1, 13),
))
AMOUNT = r"(?P<currency>USD|EUR|GBP|CAD|AUD|[$€£])?\s*(?P<amount>\d+(?:,\d{3})*(?:\.\d{1,2})?)(?!\d|\.\d)"
PER_PERSON = r"(?:per\s+person|each|p\.?p\.?)"
CATEGORY = r"(?P<category>activities|food|lodging)"
BUDGET_BEFORE_CATEGORY = re.compile(rf"{AMOUNT}\s*(?:{PER_PERSON}\s+)?(?:for|on)\s+{CATEGORY}\b", re.IGNORECASE)
CATEGORY_BEFORE_BUDGET = re.compile(
    rf"\b{CATEGORY}\s*(?:budget\s*)?(?:is|of|:|=)?\s*{AMOUNT}", re.IGNORECASE,
)
class InterviewConstraintKind(str, Enum):
    DIETARY = "dietary"
    ACCESSIBILITY = "accessibility"
    LODGING_ANCHOR = "lodging_anchor"
    ARRIVAL_DEPARTURE = "arrival_departure"
    BOOKED_ACTIVITY = "booked_activity"


CONSTRAINT_EVIDENCE = {
    InterviewConstraintKind.DIETARY: (
        "strict dietary restriction", r"\b(?:diet(?:ary)?|vegetarian|vegan|halal|kosher|allerg\w*|gluten[- ]free|celiac)\b",
    ),
    InterviewConstraintKind.ACCESSIBILITY: (
        "strict accessibility requirement", r"\b(?:step[- ]free|wheelchair|accessible|accessibility|mobility)\b",
    ),
    InterviewConstraintKind.LODGING_ANCHOR: (
        "required lodging location", r"\b(?:hotel|lodging|hostel|apartment|accommodation)\b",
    ),
    InterviewConstraintKind.ARRIVAL_DEPARTURE: (
        "fixed arrival or departure time", r"\b(?:arriv\w*|depart\w*|land\w*|flight|train|check[- ]in|check[- ]out)\b",
    ),
    InterviewConstraintKind.BOOKED_ACTIVITY: (
        "activity reservation that must be kept", r"\b(?:booked|reservation|tickets?|reserved|locked)\b",
    ),
}
REQUIRED_LANGUAGE = r"\b(?:must|required|require|need(?:s)?|strict(?:ly)?|only|cannot|can't|no longer|allerg\w*|celiac)\b"
WITHDRAWAL_LANGUAGE = r"\b(?:no longer|no need|(?:not|n't) (?:need|require|want)|not required|optional|drop|remove)\b"


def update_interview_constraints(active, proposed, withdrawn, reply):
    """Accept known constraint types only when the latest reply supports them."""
    source = " ".join(reply.casefold().split())

    def supported(entries, withdrawal=False):
        for entry in entries[:8] if isinstance(entries, list) else []:
            if not isinstance(entry, dict):
                continue
            kind, evidence = entry.get("kind"), entry.get("quote")
            if not isinstance(kind, str) or kind not in CONSTRAINT_EVIDENCE or not isinstance(evidence, str):
                continue
            quote = " ".join(evidence.casefold().split())
            if not quote or len(quote) > 240 or quote not in source:
                continue
            if not re.search(CONSTRAINT_EVIDENCE[kind][1], quote):
                continue
            retracts = re.search(WITHDRAWAL_LANGUAGE, quote)
            if withdrawal and retracts:
                yield kind
            elif not withdrawal and not retracts and re.search(REQUIRED_LANGUAGE, quote):
                yield kind

    removed = set(supported(withdrawn, withdrawal=True))
    return list(dict.fromkeys(kind for kind in [*active, *supported(proposed)] if kind not in removed))


def stated_interests(reply):
    """Recover plainly stated interests when extraction omitted them."""
    match = re.search(
        r"\b(?:we|i|who)\s+(?:also\s+)?(?:like|love|enjoy|(?:are|am) interested in)\s+(?:(?:visiting|going to)\s+)?"
        r"(.+?)(?=[.!?\n]|,?\s+\b(?:but|however)\b|,\s+and\s+(?:we|i)\b|$)", reply, re.IGNORECASE,
    )
    if not match:
        return []
    parts = re.split(r",?\s+(?:as well as|and want)\s+|,\s*", match[1], flags=re.IGNORECASE)
    return [part.strip() for part in parts if 0 < len(part.strip()) <= 120][:5]


def stated_dates(reply, today):
    named = DATE_RANGE.search(reply)
    if named:
        start_month = MONTHS[named["month"].casefold()]
        end_month = MONTHS[(named["end_month"] or named["month"]).casefold()]
        year = int(named["year"]) if named["year"] else today.year
        try:
            start = date(year, start_month, int(named["start"]))
            if not named["year"] and start < today:
                start = start.replace(year=year + 1)
            end = date(start.year + (end_month < start_month), end_month, int(named["end"]))
        except ValueError:
            return {}
        return {"start": start.isoformat(), "end": end.isoformat()}
    iso = re.search(r"\b(\d{4}-\d{2}-\d{2})\s*(?:to|through|[-–—])\s*(\d{4}-\d{2}-\d{2})\b", reply, re.I)
    if iso:
        try:
            return {"start": date.fromisoformat(iso[1]).isoformat(), "end": date.fromisoformat(iso[2]).isoformat()}
        except ValueError:
            return {}
    return {}


def budget_split_only(reply):
    """Skip extraction only when the entire answer is a labeled allocation."""
    entries = list(BUDGET_BEFORE_CATEGORY.finditer(reply))
    if len(entries) != len(Category) or {m["category"].lower() for m in entries} != {c.value for c in Category}:
        return False
    remainder = BUDGET_BEFORE_CATEGORY.sub(" ", reply)
    return not re.sub(r"\b(?:we want|i want|and|please)\b|[\s,.!]", "", remainder, flags=re.I)


def stated_budget(reply, currency):
    amounts = {}
    symbols = {"$": currency if currency in {"USD", "CAD", "AUD"} else "USD", "€": "EUR", "£": "GBP"}
    for pattern in (BUDGET_BEFORE_CATEGORY, CATEGORY_BEFORE_BUDGET):
        for match in pattern.finditer(reply):
            unit = (match["currency"] or currency).upper()
            amounts[match["category"].casefold()] = (match["amount"].replace(",", ""), symbols.get(unit, unit))
    return amounts


@cache
def city_zones():
    """Index city names in the installed IANA database. Skip duplicate names."""
    result = {}
    for zone in available_timezones():
        region, _, city = zone.rpartition("/")
        if region.split("/")[0] not in {"Africa", "America", "Asia", "Australia", "Europe", "Pacific", "Indian"}:
            continue
        name = city.replace("_", " ").casefold()
        result[name] = None if name in result else zone
    return result


@cache
def territory_zones():
    """Use installed CLDR territory data without sending travel details elsewhere."""
    from babel import Locale
    from babel.core import get_global

    territories = Locale("en").territories
    installed = available_timezones()
    return {territories[code].casefold(): tuple(zones)
            for code, zones in get_global("territory_zones").items()
            if code in territories and len(code) == 2 and zones and all(z in installed for z in zones)}


def destination_zone(destination, suggested=None):
    city, separator, country = destination.strip().rpartition(",")
    if not separator:
        return city_zones().get(country.casefold()) or suggested
    zones = territory_zones().get(country.strip().casefold())
    if not zones or not city.strip():
        return suggested
    if len(zones) == 1:
        return zones[0]
    label = city.split(",")[0].strip().casefold()
    exact = [z for z in zones if z.rsplit("/", 1)[-1].replace("_", " ").casefold() == label]
    if len(exact) == 1:
        return exact[0]
    return suggested if suggested in zones else None


def recover_destination(current, proposed, reply):
    # Match complete place phrases only. Never take "Paris" from "Paris, Texas".
    match = re.search(
        r"\b(?:going (?:solo )?to|go to|heading to|trip to|travel(?:ing|ling)? to|visiting|visit|change (?:it|the destination) to)\s+"
        r"([\w'’ -]{1,80}?)(?=\s+(?:from|on|for|with|solo|alone|in|this|next|instead|and we|starting|as a)\b|[.!?\n]|$)",
        reply.strip(), re.I,
    )
    city = match[1].strip() if match else reply.strip().rstrip(".!?")
    if not match and not current.get("destination"):
        city = re.split(r"\s+(?:from|for|on|starting)\s+|,\s*(?=\d)", city, maxsplit=1, flags=re.I)[0]
    zone = city_zones().get(city.casefold())
    if zone and (match or not current.get("destination")):
        proposed.update(destination=zone.split("/")[-1].replace("_", " "), zone=zone)
        return
    # An explicit destination remains useful even if the local zone database lacks that city.
    if (match and not current.get("destination") and not proposed.get("destination")
            and re.match(r"(?:going|go |heading|trip |travel)", match[0], re.I)
            and re.fullmatch(r"[^\W\d_][\w’' -]{1,55}", city)
            and not re.match(r"(?:a |the |see |visit |do |eat |stay |take |try |be )", city, re.I)):
        proposed["destination"] = city
    destination = proposed.get("destination") or current.get("destination")
    if destination and (destination != current.get("destination") or not current.get("zone")):
        zone = destination_zone(destination, proposed.pop("zone", None))
        if zone:
            proposed["zone"] = zone




def check_agent_schedule(tools, proposal):
    """Build from trusted fixture references only, including on final acceptance."""
    tools.projection = None
    try:
        plan = project_schedule(tools, proposal)
    except ValueError as exc:
        return dict(status="conflict", issue=str(exc), action="repair affected visits",
                    candidates=[v.candidate for v in proposal.visits], searches_left=tools.remaining)
    tools.projection = plan
    return dict(status="ok", unmatched=plan["unmatched_requests"], gaps=plan["meal_gaps"],
                costs=plan["cost_summary"]["total"])


def project_schedule(tools, proposal):
    from collections import Counter
    from datetime import timedelta
    from ..contracts import Evidence, ScheduledItem
    from ..currency.costs import display_cents, usd_per_unit
    from ..validation.schedule import closed_on, visit_slot
    from .day_plan import matches
    from .day_review import annotate
    from .establishments import meal_gaps
    from .estimates import breakdown
    from .research import topics
    from .timing import day_bounds
    from .venue_record import fold, same

    p = tools.prefs
    dynamic = getattr(tools,"dynamic",False)
    rows, items, flags = [], [], []
    costs = {cat: [] for cat in Category}
    evidence, daily, counts = {}, Counter(), Counter()
    requests = topics([*p.interests, *tools.context["preferences"].get("requested_activities", [])])
    covered = set()
    usd = usd_per_unit(p.currency, tools.rates)
    if tools.guard:
        tools.guard(proposal)
    for visit in proposal.visits:
        key = visit.candidate
        data = tools.venue(key)
        cat = Category(data.get("category","activities"))
        if getattr(tools,"refactor",False):
            from .quality import supported_links
            if data.get("session") and visit.start not in data["session"]["starts"]:
                raise ValueError(f"{key} needs a published start from its session record")
            supported = supported_links(tools,data)
            for nid, need in tools.context["needs"].items():
                applies = need["field"]=="accessibility" or (need["field"]=="dietary" and cat==Category.FOOD)
                if applies and need["strength"]=="required" and nid not in supported:
                    raise ValueError(f"{key} needs evidence for {nid} or a suitable alternative.")
        day = date.fromisoformat(visit.day)
        start = datetime.fromisoformat(visit.day+"T"+visit.start).replace(tzinfo=ZoneInfo(p.zone))
        end = start + timedelta(minutes=visit.minutes)
        lo, hi = day_bounds(day,p.start,p.end,p.arrival_time,p.departure_time)
        minute = start.hour*60+start.minute
        if (minute < lo or minute+visit.minutes > hi or closed_on(day,data["passage"])
                or visit_slot(day,data.get("hours"),start.time(),end.time(),visit.minutes) != start.time()
                or data.get("minutes",visit.minutes) != visit.minutes):
            raise ValueError(f"{key} conflicts with travel dates, opening hours or duration")
        if (cat == Category.FOOD) != (visit.meal != "None") or (
                not dynamic and (visit.meal == "Lunch" and not 660 <= minute < 960 or
                visit.meal == "Dinner" and minute < 1020)):
            if dynamic:
                expected = "Lunch or Dinner" if cat == Category.FOOD else "None"
                raise ValueError(f"{key} has an invalid meal slot. Set meal to {expected} for {cat.value}.")
            raise ValueError(f"{key} has an invalid meal slot")
        identity = dict(title=data["title"], aliases=data.get("aliases",[]),
                        venue_address=data.get("address"), meeting_address=data.get("meeting"))
        if any(same(identity,row) for row in rows):
            raise ValueError(f"{key} duplicates a venue")
        tags = " ".join([data["title"],*data.get("topics",[])])
        agent = getattr(tools,"refactor",False)
        names = {fold(name) for name in [data["title"],*data.get("aliases",[])]}
        if any((fold(x) in names or fold(x) in {fold(t) for t in data.get("topics",[])}) if agent
               else matches(x,tags) or fold(x)==fold(data["title"]) for x in (*p.avoid,*p.rejected)):
            raise ValueError(f"{key} is excluded")
        matched = list(data["topics"]) if dynamic else [
            x for x in requests if matches(x,tags) or fold(x) in fold(tags)]
        covered.update(matched)
        if cat == Category.ACTIVITIES:
            counts[day] += 1
            if counts[day] > (p.activities_per_day or 4):
                raise ValueError(f"{key} exceeds the requested pace")
            flags.append((data.get("baseline",False),data.get("local",False)))
        quote = tools.quote(key)
        cost = None
        if quote and quote["upper"] is not None:
            cost = Decimal(quote["high"]) * Decimal(quote["rate"])
        if cost is None and (p.hard_limit or (not dynamic and (cat in p.budgets or p.total_budget_per_person is not None))):
            raise ValueError(f"{key} has no bounded price for this budget")
        for group in ("overall", cat.value):
            if group in p.daily_limits:
                if cost is None:
                    raise ValueError(f"{key} lacks a daily budget amount")
                daily[day,group] += cost
                if daily[day,group] > p.daily_limits[group]*p.party_size:
                    raise ValueError(f"{key} exceeds the daily budget")
        costs[cat].append(cost)
        items.append(ScheduledItem(key,start,end,cat))
        evidence[key] = Evidence(tools.owner,tools.trip_id,data["url"],tools.retrieved)
        dollars = cost*usd if quote and quote["exact"] and usd else None
        row = dict(**identity, source_id=key, event_uid=key, source_url=data["url"],
                   retrieved_at=data.get("retrieved",tools.retrieved.isoformat()), starts_at=start.isoformat(), ends_at=end.isoformat(),
                   category=cat.value, duration_minutes=visit.minutes, slot="Experience" if visit.meal=="None" else visit.meal,
                   intro=data["passage"], matched_requests=matched, replaces=data.get("includes",[]),
                   characteristics=dict(subtype=data.get("subtype","visit"),meal="confirmed" if data.get("includes") else "unknown"),
                   price_quote=data["passage"] if quote else None, price_details=quote,
                   activity_cost_usd=str(display_cents(dollars)) if dollars is not None else None,
                   unrounded_cost_usd=str(dollars) if dollars is not None else None,
                   locked=data.get("locked",False), location=tools.points.get(key,{"status":"unresolved"}))
        if getattr(tools,"refactor",False):
            row.update(branch_id=data["branch_id"],experience_id=data["experience_id"],
                       occurrence=dict(day=visit.day,start=visit.start,published=bool(data.get("session"))))
        if cost is not None and dollars is None:
            row.update(range_upper_per_person=str(cost/p.party_size),
                       range_lower_per_person=str(Decimal(quote["low"])*Decimal(quote["rate"])/p.party_size))
        rows.append(row)
    validate_proposal(p,tools.owner,tools.trip_id,items,evidence,costs,flags)
    rows.sort(key=lambda a:a["starts_at"])
    empty = annotate(rows,dict(start=p.start,end=p.end,arrival_time=p.arrival_time,departure_time=p.departure_time))
    missing = [x for x in requests if x not in covered]
    note = "Synthetic evaluation. Unknown prices are excluded. Verify hours and transfers."
    if missing:
        note += " No scheduled match for " + ", ".join(missing) + "."
    if empty:
        note += " No visits on " + ", ".join(empty) + "."
    return dict(**rows[0], activities=rows, agent_proposal=proposal.model_dump(), agent_known=sorted(tools.known),
                mode=p.mode.value, currency=p.currency, cost_summary=breakdown(p,rows,usd or Decimal(1)),
                lodging_options=[], lodging_booked=p.lodging_booked, meal_gaps=meal_gaps(p,rows),
                unmatched_requests=missing, note=note)
