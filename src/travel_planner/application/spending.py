"""Resolve the traveler's own limits separately from relative price preferences."""
from decimal import Decimal, ROUND_DOWN
from datetime import date
import re

from .planning import stated_budget

STYLES = {
    "flexible": r"flexible|no (?:fixed |exact |set )?budget|not sure (?:about|on) (?:the )?budget|(?:don.t have|without) (?:an? )?(?:exact |fixed |specific )?budget|money (?:isn.t|is not) (?:really )?(?:a |an )?(?:concern|issue|object)|money.s no object|open to anything",
    "moderate": r"mid[ -]?range|moderate|reasonably priced|reasonable|nothing too expensive|middle of the road|balanced",
    "budget-conscious": r"budget[ -]?(?:conscious|friendly)|cheap\w*|affordable|inexpensive|low[ -]cost|on a (?:tight )?budget|save money|economical|shoestring|low budget|keep costs down",
    "high": r"luxur\w+|premium|high[ -](?:end|budget)|upscale|splurg\w*|fine dining|expensive|five.star|fancy",
}
CATEGORIES = {"lodging": r"accommodations?|lodging|stay|hotels?|hostels?|airbnb",
              "food": r"restaurants?|dining|dinners?|lunch|meals?|food|eat",
              "activities": r"activities|experiences?|tours?|attractions?"}
PERSON = r"\b(?:per (?:person|traveler)|a person|each|pp|p\.p\.)\b"
GROUP = r"\b(?:total|combined|altogether|together|between us|both of us|all of us|(?:whole |entire |for (?:the |our )?)(?:group|party|family)|group total|for (?:us|both))\b"
DAILY = r"\b(?:per day|a day|daily|each day)\b"
MONEY = re.compile(r"(?<!\w)(?:(USD|EUR|GBP|CAD|AUD|[$€£])\s*)?(\d{1,9}(?:,\d{3})*(?:\.\d{1,2})?)(?:\s*(USD|EUR|GBP|CAD|AUD)\b)?", re.I)
LIMIT = r"\b(?:max(?:imum)?|cap(?:ped)?|at most|under|up to|no more than|cannot exceed|can.t exceed|limit|strict|don.t go over)\b"


def update_spending(facts, current, reply, model, state):
    text = reply.lower().replace("’", "'")
    styles = dict(current.get("spending", {}))
    for clause in re.split(r"[,;.!?]|\b(?:but|and|while|except)\b", text):
        found = next((s for s, pattern in STYLES.items() if re.search(rf"\b(?:{pattern})\b", clause)), None)
        if not found:
            continue
        category = next((c for c, pattern in CATEGORIES.items() if re.search(rf"\b(?:{pattern})\b", clause)), None)
        if category:
            styles[category] = found
        else:
            facts["budget_style"] = found
    if re.search(r"\b(?:spend|budget|price|cheap|cost|money|afford|splurge|luxury)\w*", text):
        for category, style in model.get("spending", {}).items():
            if re.search(rf"\b(?:{CATEGORIES[category]})\b", text):
                styles.setdefault(category, style)
        if not MONEY.search(reply) and model.get("budget_style") and not styles and "budget_style" not in facts:
            facts["budget_style"] = model["budget_style"]
    if styles:
        facts["spending"] = styles

    currency = facts.get("currency", "USD")
    amounts = stated_budget(reply, currency)
    # Preserve the original scope so changing the party or duration recalculates the cap.
    specs = state.setdefault("limits", {})
    basis = "person" if re.search(PERSON, text.replace("each day", "daily")) else "group" if re.search(GROUP, text) else None
    daily = bool(re.search(DAILY, text))
    strict = bool(re.search(LIMIT, text))
    if basis and (state.get("topic") == "basis" or
                  (not MONEY.search(reply) and re.search(r"\b(?:budget|amount|meant|actually|that.s|that was)\b", text))):
        for spec in specs.values():
            if not spec["basis"] or state.get("topic") != "basis":
                spec.update(basis=basis, daily=daily or spec["daily"])
    if re.search(r"\b(?:remove|drop|forget|ignore) (?:the |my |our )?(?:spending |budget )?(?:cap|limit|budget)\b", text):
        specs.clear()
        facts["budget_style"] = "flexible"
    units = {unit for _, unit in amounts.values()}
    updates = {}
    for cat, (value, unit) in amounts.items():
        updates[cat] = dict(amount=value, basis=basis or "person", daily=daily, strict=strict)
    for match in MONEY.finditer(reply):
        left, right = text[:match.start()], text[match.end():]
        value = match[2].replace(",", "")
        if re.search(r"(?:activities|food|lodging)\s*(?:budget\s*)?(?:is|of|:|=)?\s*$", left):
            continue
        if re.match(r"\s*(?:per person|pp|each)?\s*(?:for|on)\s+(?:food|lodging|activities)\b", right):
            continue
        explicit = match[1] or match[3]
        if not explicit and not (re.search(r"(?:budget|limit|total|max|spend|cap)\s*(?:is|of|:|=|to)?\s*$", left)
                                 or re.match(r"\s*(?:pp|each|per person|per day|total)\b", right)
                                 or state.get("topic") == "budget" and text.strip() == value):
            continue
        if re.search(r"\b(?:tickets?|costs?|price)\s*(?:is|are)?\s*$", left) and "?" in text:
            continue
        unit = (explicit or currency).upper()
        unit = {"€": "EUR", "£": "GBP", "$": currency if currency in {"CAD","AUD"} else "USD"}.get(unit, unit)
        units.add(unit)
        category = next((key for key, pattern in CATEGORIES.items()
                         if re.match(rf"\s*(?:each|pp|per person)?\s*(?:for|on)\s+(?:{pattern})\b", right)), "overall")
        updates[category] = dict(amount=value, basis=basis or (specs.get(category) or {}).get("basis"),
                                 daily=daily, strict=strict)
    if re.search(r"\b(?:per day|a day|daily|whole trip|entire trip)\b", text) and not updates and "overall" in specs:
        specs["overall"]["daily"] = daily
    if len(units) > 1 or specs and units and current.get("currency", "USD") not in units and not set(specs) <= set(updates):
        state["mixed_currency"] = True
    elif updates:
        state.pop("mixed_currency", None)
        facts["currency"] = next(iter(units))
        specs.update(updates)
    elif specs:
        facts["currency"] = current.get("currency", "USD")

    facts.pop("daily_limits", None)
    facts["budgets"] = {}
    facts.pop("total_budget_per_person", None)
    if any(v["strict"] for v in specs.values()):
        facts["hard_limit"] = True
    else:
        facts.pop("hard_limit", None)
    days = None
    if facts.get("start") and facts.get("end"):
        days = (date.fromisoformat(facts["end"]) - date.fromisoformat(facts["start"])).days + 1
    size = facts.get("party_size")
    for cat, spec in specs.items():
        if spec["daily"] and not days or not size and spec["basis"] == "group":
            continue
        if not spec["basis"] and size != 1:
            continue
        amount = Decimal(spec["amount"]) * (days if spec["daily"] else 1)
        if spec["basis"] == "group":
            amount = (amount / size).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
        if spec["daily"] and days and days > 0:
            daily_value = (amount / days).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
            facts.setdefault("daily_limits", {})[cat] = format(daily_value.normalize(), "f")
        target = facts if cat == "overall" else facts["budgets"]
        target["total_budget_per_person" if cat == "overall" else cat] = format(amount.normalize(), "f")
    if "lodging" in facts["budgets"] and not Decimal(facts["budgets"]["lodging"]):
        facts.setdefault("lodging_booked", True)
