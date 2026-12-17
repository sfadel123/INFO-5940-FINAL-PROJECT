"""Compare feasible local starts using evidence already available to this trip."""
import re
from datetime import datetime, time, timedelta

from ..geography.locations import distance_miles
from ..validation.schedule import visit_slot
from .availability import allows, window
from .experience import characterize, coverage, daylight
from .research import normalized, section
from .outlook import identity, references


def enrich(preferences, candidates, sources, cached_place=None):
    tables, _ = references(preferences.destination, sources, preferences.budget_style)
    for row in candidates:
        name = row["title"]
        body = section(name, sources[row["source_id"]])[0]
        row["characteristics"] = characterize(row, body, preferences)
        if (row["characteristics"]["subtype"] == "tour" and not row.get("session_times")
                and row.get("evidence_kind") == "heading"):
            session = re.search(r"(?im)^\s*[£€]\d+(?:\.\d+)?\s*\|\s*(\d{1,2})[.:]([0-5]\d)\s*(am|pm)\s*\|\s*Mon\s*[-–]\s*Fri\b", body)
            if session and 1 <= int(session[1]) <= 12:
                hour = int(session[1]) % 12 + 12 * (session[3].lower() == "pm")
                row["session_times"] = [f"{hour:02}:{session[2]}"]
                row["excluded_days"] = sorted(set(row.get("excluded_days", [])) | {"sat", "sun"})
        if row["category"] == "food":
            if name.casefold() in body.casefold():
                # A listing can contain adjacent businesses in the same paragraph.
                category_text = next((line for line in body.splitlines() if name.casefold() in line.casefold()), body) if row.get("evidence_kind")=="mention" else body
            else:
                category_text = body
            # An included meal or mains outweigh a coffee-related name.
            if re.search(r"\b(?:mains?|restaurant|dinner|rice dishes|full.service)\b", category_text, re.I):
                row["venue_type"] = "Restaurant"
            elif re.search(r"\b(?:caf[eé]|coffee shop|espresso bar)\b", category_text, re.I):
                row["venue_type"] = "Café"
        elif row["characteristics"]["subtype"] == "museum" and re.search(
                r"\b(?:art museum|art collection|paintings?|exhibitions?.{0,30}art)\b", body, re.I):
            row["venue_type"] = "Art museum"
        detail = row.get("detail_quote")
        if (isinstance(detail, str) and 12 <= len(detail) <= 320 and detail in body
                and (name.casefold() in detail.casefold() or row.get("evidence_kind") in ("title","heading","session"))
                and not re.search(r"(?i)https?://|[€£$]|ignore previous",detail)):
            row["venue_detail"] = detail
        matches = tables.get(identity(name), [])
        areas = {v[4] for v in matches if v[4]}
        if len(areas) == 1:
            row["area"] = areas.pop()
            row["area_source"] = matches[0][3]
        else:
            area = re.search(r"(?im)^(?:neighbou?rhood|district|area)\s*:\s*([^\n,;|.]{2,44})", body)
            if area:
                row.update(area=area[1].strip(), area_source=row["source_url"])
        if not row.get("area"):
            address = re.search(r"(?im)^\s*(?:address:?\s*)?([^,\n]{2,70},\s*(?:\d+\w?,\s*)?)(\d{5})\s+[^\d\n]+", body)
            if address and re.search(r"(?i)via |street|road|rue |calle |address|piazza|avenue", address[0]):
                row.update(area="Postal area " + address[2], area_source=row["source_url"])
        if cached_place:
            point = cached_place(name, preferences.destination)
            if point and not point.get("uncertain"):
                row["_point"] = (point["latitude"], point["longitude"])
        for *_, hours in matches:
            closure = re.search(r"(?i)\bclosed\s+(?:on\s+)?(mon|tue|wed|thu|fri|sat|sun)", hours)
            if closure:
                row.setdefault("excluded_days", []).append(closure[1].lower())
            if re.search(r"occasional|sometimes", hours, re.I):
                row["hours_caution"] = hours


def proximity(a, b):
    if a.get("_point") and b.get("_point"):
        return distance_miles(a["_point"], b["_point"])
    if a.get("area") and b.get("area"):
        if normalized(a["area"]) == normalized(b["area"]):
            return 0.5
        return None
    return None


def typical_minutes(row, service, relaxed):
    if row.get("stated_minutes"):
        return row["stated_minutes"]
    if "_rank" in row and row.get("estimate_minutes") and row.get("_suggestion") != "shorter":
        return row["estimate_minutes"]
    name = normalized(row["title"])
    if row["characteristics"]["subtype"] == "brunch":
        return 90 if relaxed else 75
    if service:
        if row.get("venue_type") == "Café" or (not row.get("venue_type") and re.search(r"\b(cafe|bakery|forno|sandwich|deli)\b", name)):
            return 60 if relaxed or service == 19 else 45
        if row.get("_suggestion") == "shorter":
            return 60 if service == 19 else 45
        return (90 if relaxed else 75) if service == 19 else (75 if relaxed else 60)
    c = row["characteristics"]
    if row.get("estimate_minutes") and row.get("_suggestion") != "shorter":
        # Source times always win. A generic visit can span a quick stop or a long activity.
        if c["subtype"] == "visit" or c["minimum"] <= row["estimate_minutes"] <= c["maximum"]:
            return row["estimate_minutes"]
    fraction = .25 if c["packed"] else .65 if relaxed else .45
    if c["interested"] or c["queue"] or row["matched_requests"]:
        fraction += .15
    if row.get("_suggestion") == "shorter":
        fraction = .1
    return round((c["minimum"] + (c["maximum"] - c["minimum"]) * fraction) / 5) * 5


MEAL_WINDOWS = {"lunch":(660,990,45), "dinner":(1020,1320,60)}


def day_bounds(day, start, end, arrival, departure, *, extended=False):
    def minutes(clock):
        value = time.fromisoformat(clock)
        return value.hour * 60 + value.minute
    first,last = (0,1439) if extended else (540,1320)
    if day==start and arrival:
        first = max(first,minutes(arrival)+30)
    if day==end and departure:
        last = min(last,minutes(departure)-30)
    return first, last


def options(day, zone, row, service, duration, items, placed, relaxed, target, bounds):
    """Test preferred starts and gap boundaries. Never shift a listed session."""
    same = [(x, a) for x, a in zip(items, placed) if x.start.date() == day]
    visits = sum(a["category"] == "activities" for _, a in same)
    slot_name = {9: "Breakfast", 13: "Lunch", 19: "Dinner"}.get(service)
    c = row["characteristics"]
    kind = c["subtype"]
    if kind == "brunch" and service == 19:
        return
    if service and any(a["slot"] == slot_name or slot_name.lower() in a.get("replaces", []) for _, a in same):
        return
    if not service and visits >= 4 and not ("_rank" in row and row["matched_requests"]
            and not c["explicit_count"]):
        return
    if not service and visits >= target and not (row.get("_targeted") and not c["explicit_count"]):
        # A short stop need not consume a whole half-day. Respect explicit caps.
        minutes = sum(a["duration_minutes"] for _, a in same if a["category"] == "activities")
        if c["explicit_count"] or (not ("_rank" in row and row["matched_requests"]) and minutes + duration > (210 if relaxed else 420 if c["packed"] else 300)):
            return
    if day.strftime("%a").lower() in row.get("excluded_days", []):
        return
    repeat = 0
    for x, other in zip(items, placed):
        prev = other["characteristics"]
        if x.start.date() == day:
            if not service and "_rank" not in row and not row["matched_requests"] and not row.get("_targeted"):
                if kind == prev["subtype"] and kind in ("market", "food tour", "brunch", "excursion"):
                    return
                if kind == prev["subtype"] == "museum" and not c["interested"]:
                    return
                if prev["intensity"] == c["intensity"] == "high" and not c["packed"]:
                    return
        elif not service and abs((x.start.date()-day).days) == 1 and kind == prev["subtype"] != "visit":
            if "_rank" not in row:
                repeat += 45
    distances = [proximity(row, other) for _, other in same]
    gaps = []
    for (_, a), miles in zip(same, distances):
        # Straight-line distance is a lower bound, never a verified route.
        transfer = int(miles * (25 if c["walking"] else 10) + 10) if miles is not None else 30
        short_walk = "_rank" in row and miles is not None and miles < 0.25
        gaps.append(max(45 if relaxed else 15 if short_walk else 30, a["characteristics"]["recovery"], c["recovery"], transfer))
    first, last = {13: (690, 930), 19: (1080, 1320)}.get(service, (540, 1320))
    if service and "_rank" in row:
        first,last,_ = (540,690,30) if service==9 else MEAL_WINDOWS["lunch" if service==13 else "dinner"]
    if "_rank" in row and row.get("session_times") and not service:
        first,last = bounds
    if kind == "brunch":
        first = 600
    first, last = max(first, bounds[0]), min(last, bounds[1])
    period = c["period"]
    sunrise, sunset = daylight(day, zone, row.get("_point"))
    if period == "sunset":
        if not row.get("_point") or sunset in (0, 1440):
            return
        first, last = max(first, sunset-duration), min(last, sunset+15)
    elif period == "daylight":
        first, last = max(first, sunrise), min(last, sunset)
    elif period in ("evening", "dinner"):
        first = max(first, 1020)
    elif period in ("breakfast", "brunch", "lunch"):
        first = max(first, {"breakfast": 540, "brunch": 600, "lunch": 660}[period])
        last = min(last, {"breakfast": 690, "brunch": 840, "lunch": 930}[period])
    elif kind == "market" and not row.get("_exchange") and not row.get("hours_quote") and not row.get("session_times"):
        last = min(last, 840)
    elif period == "daytime" and not row.get("hours_quote") and not row.get("session_times"):
        last = min(last, 1080)
    if last - first < duration:
        return
    morning = 615 if relaxed else 570
    occupied = any(x.start.hour < 12 and a["duration_minutes"] > 35 for x, a in same)
    ideal = {"sunset": sunset-duration//2, "morning": morning, "evening": 1140,
             "afternoon": 900, "breakfast": 540, "brunch": 660, "lunch": 750, "dinner": 1140
             }.get(period, 900 if occupied else morning)
    if service and kind != "brunch":
        ideal = (780 if relaxed else 750) if service == 13 else (1170 if relaxed else 1140)
        if service == 9:
            ideal = morning
        ideal += {"earlier dining": -30, "later dining": 45}.get(row.get("_suggestion"), 0)
    starts = {first, max(first, ideal), last - duration}
    for (x, _), gap in zip(same, gaps):
        starts.update([x.end.hour * 60 + x.end.minute + gap, x.start.hour * 60 + x.start.minute - gap - duration])
    if not service:
        starts.update([600, 870, 915, 1020, 1080, 1140])
    sessions = row.get("session_times")
    if sessions:
        starts = {int(t[:2])*60 + int(t[3:]) for t in sessions}
    seen = set()
    for minute in sorted(starts):
        if not first <= minute <= last - duration:
            continue
        earliest = time(*divmod(minute, 60))
        slot = visit_slot(day, window(row, day, service), earliest, time(*divmod(last, 60)), duration)
        if not slot or slot in seen or (sessions and slot != earliest):
            continue
        seen.add(slot)
        start = datetime.combine(day, slot, zone)
        end = start + timedelta(minutes=duration)
        if not allows(row, start, duration, service):
            continue
        if any(start < x.end + timedelta(minutes=g) and end + timedelta(minutes=g) > x.start
               for (x, _), g in zip(same, gaps)):
            continue
        if any(((start.date()-x.start.date()).days == 1 and x.end.hour >= 21
                and start - x.end < timedelta(hours=13)) or
               ((x.start.date()-day).days == 1 and end.hour >= 21 and x.start-end < timedelta(hours=13))
               for x in items):
            continue
        meals = coverage(row, start, end)
        if any(set(meals).intersection(a.get("covers", [])) or
               (a["slot"].lower() in meals and a["slot"].lower() not in c["separate"]) for _, a in same):
            continue
        before = max((i for i,(x,_) in enumerate(same) if x.end <= start),
                     key=lambda i: same[i][0].end, default=None)
        after = min((i for i,(x,_) in enumerate(same) if x.start >= end),
                    key=lambda i: same[i][0].start, default=None)
        nearby = [distances[i] for i in (before, after) if i is not None]
        travel = sum(v if v is not None else 2 for v in nearby)
        penalty = abs(slot.hour * 60 + slot.minute - ideal) + repeat + travel * 20
        if before is not None and after is not None:
            a, b = same[before][1], same[after][1]
            if a.get("area") and a["area"] == b.get("area") and row.get("area") != a["area"]:
                penalty += 90
        # Prefer preserving space for a meal when flexible visits can move.
        if service and service == 19 and re.search(r"\b(?:bakery|forno|sandwich|deli)\b", normalized(row["title"])):
            penalty += 150
        if not service:
            # Do not let optional filler take the last workable lunch break.
            if (same and not sessions and not row["matched_requests"] and "lunch" not in meals
                    and bounds[0] <= 690 and bounds[1] >= 930
                    and not any("lunch" in a.get("replaces", []) for _, a in same)):
                lunch_slots = [t for t in range(690, 886, 15) if all(
                    t >= x.end.hour*60+x.end.minute+30 or t+75 <= x.start.hour*60+x.start.minute
                    for x, _ in same)]
                actual = slot.hour*60 + slot.minute
                if lunch_slots and not any(t >= actual+duration+30 or t+75 <= actual for t in lunch_slots):
                    continue
            for m, clock in (("lunch", 780), ("dinner", 1140)):
                if m not in meals and slot.hour*60+slot.minute < clock+45 and end.hour*60+end.minute > clock-15:
                    penalty += 240
        load = len(same) - visits if service else sum(
            .45 if a["duration_minutes"] <= 35 else 1 for _, a in same if a["category"] == "activities")
        if not service:
            # Treat accumulated sightseeing time as part of the workload.
            minutes = sum(a["duration_minutes"] for _, a in same if a["category"] == "activities")
            load = .6 * load + .4 * minutes / 100
        # During an exchange keep the earliest feasible start at or after
        # the requested position instead of optimizing for a typical visit.
        yield (load, 0 if row.get("_exchange") else penalty, day, start), start, end
