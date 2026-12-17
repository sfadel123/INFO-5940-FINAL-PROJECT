"""Evidence and planning assumptions stay separate. No venue-specific rules."""
import math
import re
from datetime import datetime, time
from .research import normalized

# Subtype, recognition, minutes, effort, setting, preferred period.
TYPES = [
    ("excursion", "full day|day trip", 420, 600, "high", "mixed", "morning"),
    ("brunch", "brunch", 60, 100, "low", "mixed", "brunch"),
    ("cruise", "cruise|boat trip", 90, 180, "low", "mixed", "any"),
    ("food tour", "food tour|culinary tour|tasting tour|food walk", 120, 210, "medium", "mixed", "any"),
    ("workshop", "chocolate|pastry|dessert|baking|workshop|masterclass", 60, 180, "low", "inside", "any"),
    ("cooking", "cooking|cookery|culinary class|pasta making", 120, 240, "medium", "inside", "any"),
    ("tasting", "tasting|wine flight", 45, 90, "low", "mixed", "afternoon"),
    ("hike", "hike|hiking|trek|cycling|climb", 120, 240, "high", "outside", "daylight"),
    ("tour", "walking tour|guided tour|guided walk", 120, 180, "medium", "mixed", "daylight"),
    ("nightlife", "nightlife|nightclub|concert|opera|jazz|evening show", 90, 150, "low", "mixed", "evening"),
    ("view", "viewpoint|lookout|overlook|panorama|sunset", 15, 30, "low", "outside", "daylight"),
    ("photo", "fountain|fontana|statue|monument|photo stop|obelisk", 10, 25, "low", "outside", "daylight"),
    ("square", "square|plaza|piazza", 20, 45, "low", "outside", "daylight"),
    ("church", "church|cathedral|basilica|temple|duomo", 30, 60, "low", "inside", "daytime"),
    ("market", "market|mercato|mercado", 45, 90, "medium", "mixed", "morning"),
    ("district", "neighborhood|neighbourhood|district|old town|quarter", 60, 120, "medium", "outside", "daylight"),
    ("museum", "museums?|museos?|musees?", 120, 240, "medium", "inside", "daytime"),
    ("underground", "catacombs?|caverns?|caves?", 60, 120, "medium", "inside", "daytime"),
    ("gallery", "gallery|galleria|galerie", 60, 120, "low", "inside", "daytime"),
    ("park", "park|garden|zoo|bioparco|gardens", 45, 120, "medium", "outside", "daylight"),
    ("break", "coffee|gelato|ice cream", 15, 30, "low", "mixed", "any"),
    ("shopping", "shopping|boutique|shops", 45, 90, "medium", "inside", "daytime"),
    ("fortress", "fortress|castle|citadel", 90, 180, "medium", "mixed", "daytime"),
    ("visit", ".*", 60, 120, "medium", "unknown", "any"),
]
KINDS = {r[0] for r in TYPES}


def characterize(row, body, prefs):
    title = normalized(row["title"])
    text = normalized(body[:700])
    kind = next(k for k, pat, *_ in TYPES if re.search(r"\b(?:" + pat + r")\b", title))
    if kind in ("district","visit") and re.search(r"\w+museum\b|\bmuseum\b",title):
        kind = "museum"
    if kind == "square" and re.match(r"^(?:the )?(?:museum|museums|gallery)|^.+ museums? &",row["title"],re.I):
        kind = "museum"
    if kind == "visit" and row.get("evidence_kind") in ("title", "heading"):
        identity = re.search(r"\b(?:is|offers) (?:a |an |the )?(?:guided |local |historic |small |large )?([a-z ]{3,40})", text)
        if identity:
            kind = next(k for k, pat, *_ in TYPES if re.search(r"\b(?:" + pat + r")\b", identity[1]))
    if re.search(r"\b(market|mercado|mercato)\b", title) and kind == "square":
        kind = "market"
    if kind == "visit" and row.get("evidence_kind") == "row" and re.search(r"\bmarket\b", text):
        kind = "market"
    if kind == "visit" and row.get("lesson") == "cooking":
        kind = "cooking"
    if kind == "visit" and row.get("evidence_kind") in ("heading", "title", "listing"):
        if re.search(r"\b(?:art museum|villa museum|permanent collection|museum of)\b", text):
            kind = "museum"
        elif re.search(r"\b(?:fortress|castle|citadel)\b", text):
            kind = "fortress"
        elif title.endswith(" tour"):
            kind = "tour"
    if kind == "visit" and row.get("_suggestion") in KINDS:
        kind = row["_suggestion"]
    _, _, low, high, effort, setting, period = next(r for r in TYPES if r[0] == kind)
    if kind == "museum" and not row.get("stated_minutes"):
        # Size adjectives must describe the attraction, not a nearby object or amenity.
        scope = title + " | " + text.split("view details", 1)[0]
        if re.search(r"\b(?:small|compact|intimate|single room|house|speciali[sz]ed|themed) (?:\w+ ){0,2}museum\b", scope):
            low, high = 40, 80
        elif not re.search(r"\b(?:(?:national|major|vast|largest|large) (?:\w+ ){0,2}museum|(?:vast|extensive|large) (?:permanent )?collection)\b", scope):
            low, high = 60, 105
    if re.search(r"\b(?:aurora|northern lights)\b",title) or re.search(r"(?im)^\s*\*\s+evening \(\d\d:\d\d",body):
        period = "evening"
    elif "sunset" in title:
        period = "sunset"
    elif re.search(r"\b(night|evening|nighttime)\b", title):
        period = "evening"
    label = re.search(r"\b(brunch|lunch|dinner|breakfast)\b", title)
    if row["category"] == "food" and kind != "brunch":
        kind, low, high, effort, period = "restaurant", 45, 120, "low", "service"
    if not row.get("stated_minutes"):
        duration = re.search(r"\b(?:duration|visit length|allow)\s*:?\s*(\d+(?:\.5)?)\s*(minutes?|mins?|hours?|hrs?)\b(?!\s*[-–])", body, re.I)
        if duration:
            row["stated_minutes"] = int(float(duration[1]) * (60 if duration[2].lower().startswith("h") else 1))
    if row.get("stated_minutes"):
        low = high = row["stated_minutes"]
    excluded = re.search(r"\b(?:no|without|excludes?) (?:a |any )?(?:full )?(?:meals?|lunch|dinner|food)\b|(?:food|meals?|lunch|dinner) (?:is |are )?not included", text)
    full = re.search(r"\b(?:includes?|including|with|serves?) (?:a |an )?(?:full |substantial |sit down |three course )?(lunch|dinner|breakfast|brunch|meal)\b|\b(lunch|dinner|brunch|breakfast|meal) (?:is )?included|(?:eat|enjoy|share) (?:what you|the meal|your creations|the dishes you)|replaces? (?:a )?(?:full )?(?:meal|lunch|dinner)", text)
    meal = "unknown"
    if kind == "restaurant":
        meal = "service"
    elif excluded:
        meal = "excluded"
    elif full or kind == "brunch" or (label and kind == "cruise"):
        meal = "listed"
        if full and not label:
            label = re.search(r"\b(brunch|lunch|dinner|breakfast)\b", full[0])
    elif re.search(r"\b(snacks?|appetizers?|small bites|light bites|samples only)\b", text):
        meal = "light"
    elif row.get("meal_quote"):
        meal = "likely"
    elif kind in ("tasting","workshop","break"):
        meal = "light"
    elif "_rank" not in row and ((kind in ("food tour", "cooking") and high >= 120) or row.get("_suggestion") == "likely meal"):
        meal = "likely"
    named = label[1] if label and meal in ("likely", "listed") else None
    if not named and meal in ("likely","listed") and row.get("meal_period") in ("breakfast","lunch","dinner"):
        named = row["meal_period"]
    if named and kind != "excursion" and not row.get("session_times") and high <= 240:
        period = named
    if row.get("_suggestion") in ("morning", "afternoon") and period in ("any", "daytime"):
        period = row["_suggestion"]
    queue = bool(re.search(r"\b(queue|security check|security screening)\b", text))
    return dict(subtype=kind, minimum=low, maximum=high, intensity=effort, setting=setting,
                period=period, meal=meal, named_meal=named, queue=queue,
                duration_basis="source" if row.get("stated_minutes") else "estimate",
                reservation="required" if re.search(r"(?:booking|reservations?|tickets?) (?:is |are )?required|must book", text) else "unknown",
                recovery=60 if effort == "high" or row.get("_suggestion") == "rest" else 30,
                separate=[m for m in ("lunch", "dinner") if f"separate {m}" in prefs.context],
                walking="walking" in prefs.transportation, explicit_count=bool(prefs.activities_per_day),
                interested=any(kind in t.lower() for t in prefs.interests),
                packed=bool(re.search("packed|busy|fast", prefs.pace or "")),
                purposes=list(dict.fromkeys([kind, *row["matched_requests"]] +
                         (["local food", "culture", "social"] if kind in ("food tour", "cooking") else []))))


def coverage(row, start, end):
    c = row.get("characteristics", {})
    if c.get("meal") not in ("listed", "likely"):
        return []
    named = c["named_meal"]
    if named == "brunch":
        return ["breakfast", "lunch"]
    if named:
        windows = {"breakfast": (420, 690), "lunch": (660, 960), "dinner": (1020, 1380)}
        opening, closing = windows[named]
        return [named] if start.hour*60+start.minute < closing and end.hour*60+end.minute >= opening else []
    # A meal is usually served near the end of a class. Never infer two meals.
    finish = end.hour * 60 + end.minute
    return ["dinner"] if finish >= 1080 else ["lunch"] if 690 <= finish <= 960 else []


def daylight(day, zone, point):
    """Approximate civil clock minutes at sunrise/set from solar declination and equation of time."""
    if not point:
        return 540, 1020
    lat, lon = point
    g = 2 * math.pi * (day.timetuple().tm_yday - 1) / 365
    cos, sin = math.cos, math.sin
    eq = 229.18 * (.000075 + .001868*cos(g) - .032077*sin(g) - .014615*cos(2*g) - .040849*sin(2*g))
    dec = (.006918 - .399912*cos(g) + .070257*sin(g) - .006758*cos(2*g)
           + .000907*sin(2*g) - .002697*cos(3*g) + .00148*sin(3*g))
    phi = math.radians(lat)
    angle = (cos(math.radians(90.833)) - sin(phi)*sin(dec)) / (cos(phi)*cos(dec))
    if abs(angle) >= 1:
        return (0, 1440) if angle < 0 else (0, 0)
    half = 4 * math.degrees(math.acos(angle))
    offset = datetime.combine(day, time(12), zone).utcoffset().total_seconds()/60
    noon = 720 - 4*lon - eq + offset
    return round(noon-half), round(noon+half)
