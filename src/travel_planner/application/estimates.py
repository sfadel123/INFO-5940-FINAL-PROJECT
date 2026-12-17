"""Destination-relative ranking and transparent subtotals for priced stops."""
import re
from decimal import Decimal
from statistics import median

from ..contracts import AttractionMode, Category
from ..validation.evidence import fit_score
from .research import normalized, theme, topics
from ..currency.costs import display_cents, party_price, usd_per_unit

STYLE_HINTS = {
    "budget-conscious": "affordable good value, free attractions, inexpensive local meals, walkable or near transit",
    "moderate": "mid-range local favorites balancing comfort and value",
    "high": "premium experiences, upscale dining and convenient locations",
    "flexible": "prioritize stated interests and good value",
}


def price_band(candidate, rates):
    quote = candidate.get("price_quote") or ""
    band = re.search(r"€(\d{1,5})[–-]€?(\d{1,5})", quote)
    rate = usd_per_unit("EUR", rates)
    if band and rate and int(band[1]) <= int(band[2]):
        return Decimal(band[1]) * rate, Decimal(band[2]) * rate
    return None


def rank_candidates(preferences, candidates, rates, get_price):
    # A venue with a cheap lunch can have a very expensive dinner. Compare
    # the individual offers, then let the scheduler select each venue once.
    candidates = [{**item, "service": service} if service else item
                  for item in candidates for service in (item.get("meal_prices") or [None])]
    prices = {}
    groups = {category: [] for category in Category}
    for item in candidates:
        category = Category(item["category"])
        price = get_price(item)
        band = price_band(item, rates)
        if price:
            amount, unit, basis = price
            rate = usd_per_unit(unit, rates)
            if rate is None:
                continue
            value = party_price(amount, basis, party_size=preferences.party_size) * rate / preferences.party_size
        elif band:
            value = sum(band) / 2
        else:
            continue
        groups[category].append(value)
        prices[id(item)] = value

    interests = topics(preferences.interests)
    student = any("student" in x.lower() for x in preferences.context)
    half = Decimal("0.5")

    def rank(item):
        category = Category(item["category"])
        style = preferences.style_for(category)
        cost = prices.get(id(item))
        text = normalized(item["title"])
        topic = item.get("topic")
        title_words = {word.removesuffix("s") for word in text.split()}
        specific = next((x for x in interests if normalized(x) and
                         {w.removesuffix("s") for w in normalized(x).split()} <= title_words), None)
        related = next((x for x in interests if theme(x) and (
            theme(x) == topic or (theme(x) == "food" and category == Category.FOOD))), None)
        reasons = []
        if item.get("food_matches"):
            specific = ", ".join(item["food_matches"])
        if item["matched_requests"]:
            reasons.append("Requested experience")
        elif specific or related:
            reasons.append("Matches your interest in " + (specific or related))
        if item.get("locality"):
            reasons.append("Independently run")
        if student and item.get("student_offer"):
            reasons.append("Student rates mentioned, check eligibility")

        # Unknown geography and review quality stay unknown until supported.
        budget_fit = None
        distance = Decimal(0)
        if cost is not None:
            typical = median(groups[category])
            distance = {"high": -cost, "moderate": abs(cost - typical),
                        "budget-conscious": cost, "flexible": Decimal(0)}[style]
            if style == "budget-conscious":
                budget_fit = 1 if cost <= typical else half
                if cost == 0:
                    reasons.append("Free admission")
                elif len(groups[category]) > 1 and cost <= typical:
                    reasons.append("Within the lower half of available prices")
            elif style == "high":
                budget_fit = 1 if cost >= typical else half
            elif style == "moderate":
                budget_fit = 1 if distance <= typical / 4 else half
            else:
                budget_fit = half
        if student and item.get("student_offer") and style == "budget-conscious" and budget_fit is None:
            budget_fit = half
        if item.get("baseline_overlap") and preferences.mode == AttractionMode.ICONIC:
            reasons.append("Recognizable sight")
        factors = {
            "interest": 1 if specific or item["matched_requests"] else half if related else None,
            "authenticity": 1 if item.get("locality") else None,
            "budget": budget_fit,
            "geography": None,
            "reliability": half if item.get("evidence_kind") in ("row", "heading", "title")
                           and (cost is not None or item.get("hours_quote")) else None,
            "reviews": None,
            "uniqueness": half if item.get("locality") and not item.get("baseline_overlap") else None,
        }
        score = fit_score(preferences.mode, tuple(factors.values()))
        item["fit_score"] = float(score)
        item["fit_factors"] = {k: float(v) if v is not None else None for k, v in factors.items()}
        item["fit_reasons"] = reasons
        iconic = preferences.mode == AttractionMode.ICONIC and item.get("baseline_overlap")
        return (not item["matched_requests"], category != Category.FOOD, not iconic,
                (cost is None and not item.get("value_signal")) if category==Category.FOOD and style=="budget-conscious" else False,
                -score, cost is None, distance, text, item.get("source_id", ""))

    meals = groups[Category.FOOD]
    if preferences.style_for(Category.FOOD) == "budget-conscious" and len(meals) >= 4:
        affordable = median(meals)
        candidates = [item for item in candidates if item["category"] != Category.FOOD
                      or "_rank" in item or item["matched_requests"] or prices.get(id(item), affordable) <= affordable]
    # First offer distinct topics before repeats. Keep alternatives for failures.
    seen, first, later = set(), [], []
    for item in sorted(candidates, key=rank):
        key = item.get("topic")
        if key and item["category"] == "activities" and not item["matched_requests"]:
            if key in seen:
                later.append(item)
                continue
            seen.add(key)
        first.append(item)
    if candidates and all("_rank" in item for item in candidates):
        # The score explains tradeoffs. The model's chosen sequence is authoritative.
        return sorted(candidates,key=lambda item:item["_rank"])
    return first + later


def breakdown(preferences, itinerary, rate):
    def figures(rows):
        low = high = Decimal(0)
        priced = 0
        for row in rows:
            if row.get("unrounded_cost_usd") is not None:
                lower = upper = Decimal(row["unrounded_cost_usd"]) / rate
            elif row.get("range_upper_per_person"):
                lower = Decimal(row["range_lower_per_person"]) * preferences.party_size
                upper = Decimal(row["range_upper_per_person"]) * preferences.party_size
            else:
                continue
            low += lower
            high += upper
            priced += 1
        def amounts(divisor):
            return [str(display_cents(x / divisor)) for x in (low, high)] if priced else None
        return {"party": amounts(1), "per_person": amounts(preferences.party_size),
                "priced": priced, "unknown": len(rows) - priced}
    result = {cat.value: figures([row for row in itinerary if row["category"] == cat.value])
              for cat in (Category.ACTIVITIES, Category.FOOD)}
    result["total"] = figures(itinerary)
    result["lodging"] = ("Already arranged, excluded" if preferences.lodging_booked else
                         "Price unknown" if preferences.lodging_booked is False else "Left out for now")
    result["transportation"] = "Fares excluded"
    return result
