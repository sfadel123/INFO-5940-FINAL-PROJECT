"""Resolve the traveler's own limits separately from relative price preferences."""
from decimal import Decimal, ROUND_DOWN
from datetime import date
import re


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
LIMIT = r"\b(?:max(?:imum)?|cap(?:ped)?|at most|under|up to|no more than|cannot exceed|can.t exceed|limit|strict|don.t go over)\b"


# Match an interval atomically so a year, party count or isolated endpoint
# cannot become the limit. Scale is shared only for shorthand like 10–15k.
from ..currency.offers import CODES
# Preserve the case of ISO codes that double as ordinary words.
UNIT = "(?-i:"+"|".join(sorted(CODES))+")|[$€£]"
NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?"


def endpoint(prefix):
    return (rf"(?:(?P<{prefix}unit>{UNIT})\s*)?(?P<{prefix}value>{NUMBER})"
            rf"(?:\s*(?P<{prefix}scale>k|grand|thousand)\b)?(?:\s*(?P<{prefix}post>{UNIT})\b)?")

MONEY = re.compile(r"(?<![\w:])(?P<between>between\s+)?" + endpoint("a")
                   + r"(?:\s*(?(between)and|(?:[-–—]|to))\s*" + endpoint("b")
                   + r")?(?!\w|[.,]\d)", re.I)
SYMBOLS = {"€": "EUR", "£": "GBP", "$": "USD"}


def budget_text(spec, currency, size):
    def show(divisor):
        numbers = [spec[k] for k in ("minimum", "amount") if spec.get(k) is not None]
        values = "–".join(f"{Decimal(n)/divisor:,.2f}" for n in numbers)
        return f"{currency} {values}" if currency else values
    scope = "per person per day" if spec["daily"] else "per-person total"
    label = "Limit of " if spec["strict"] else "Around " if spec.get("approximate") else ""
    if spec["basis"] == "group":
        period = " per day" if spec["daily"] else ""
        label += f"{show(1)} for the entire group{period} · {show(size)} {scope}"
    else:
        label += f"{show(1)} {scope}"
    return label if currency else label + " · Currency to be confirmed"


def parse_limits(text, specs, state, model, currency):
    basis = "person" if re.search(PERSON, text.replace("each day", "daily")) else "group" if re.search(GROUP, text) else None
    daily = bool(re.search(DAILY, text))
    strict = bool(re.search(LIMIT, text))
    updates, units = {}, set()
    quote = (model.get("budget_quote") or "").casefold()
    if not basis and state.get("topic") == "basis" and quote and quote in text:
        basis = model.get("budget_basis")
    for m in MONEY.finditer(text):
        left, right = text[:m.start()], text[m.end():]
        explicit = [u.upper() for k,u in m.groupdict().items() if u and k.endswith(("unit","post"))]
        category = next((k for k,p in CATEGORIES.items() if
                         re.search(rf"\b(?:{p})\s*(?:budget\s*)?(?:is|of|:|=|to)?\s*$", left)
                         or re.match(rf"\s*(?:each|pp|per person)?\s*(?:for|on)\s+(?:{p})\b", right)), "overall")
        cue = re.search(r"\b(?:budget|limit|total|max(?:imum)?|spend|cap|under|around|approximately|about|up to)\s*(?:is|of|:|=|to)?\s*$", left)
        if not explicit and not m["ascale"] and not m["bscale"] and (
                re.match(r"\s*(?:people|travell?ers|friends|adults|children|kids|days?|nights?|hours?|am|pm)\b|:\d", right)
                or re.search(r"\b(?:family of|group of|party of|at|from)\s*$", left) and not cue):
            continue
        if not (explicit or cue or m['ascale'] or m['bscale'] or m['between'] or category != "overall"
                or re.match(r"\s*(?:pp|each|per person|per day|total|for all of us)\b", right)
                or (state.get("topic") in {"budget","amount"} and not left.strip() and not right.strip(" .!"))
                or (quote and quote in text and m[0] in quote and re.search("budget|spend",quote))):
            continue
        if re.search(r"\b(?:tickets?|costs?|price)\s*(?:is|are)?\s*$", left) and "?" in text:
            continue
        if (re.search(r"[-−]$|\d[.,]$|\d\s*[-–—]\s*$", left) or re.match(r"\s*[-–—]\s*\d",right)
                or (m["between"] and not m["bvalue"]) or category in updates):
            return None, set()
        for unit in explicit:
            units.add(currency if unit == "$" and currency in {"CAD","AUD"} else SYMBOLS.get(unit,unit))
        low = Decimal(m["avalue"].replace(",", ""))
        high = Decimal(m["bvalue"].replace(",", "")) if m["bvalue"] else None
        if m["ascale"] or (m["bscale"] and low < 1000):
            low *= 1000
        if m["bscale"]:
            high *= 1000
        if (high is not None and high < low) or max(low,high or low)>1_000_000_000 or (category=="overall" and low==0 and high is None):
            return None, set()
        prior = specs.get(category, {})
        spec = dict(amount=format(high if high is not None else low,"f"),
                    basis=basis or prior.get("basis") or ("person" if category!="overall" else None),
                    daily=daily, strict=strict)
        if high is not None:
            spec["minimum"] = format(low,"f")
        if re.search(r"\b(?:about|around|approximately)\s*$",left):
            spec["approximate"] = True
        updates[category] = spec
    if basis and not updates and (state.get("topic") == "basis" or
                                  re.search(r"budget|amount|meant|whole group|per person", text)):
        for spec in specs.values():
            if not spec["basis"] or state.get("topic")!="basis":
                spec.update(basis=basis,daily=daily or spec["daily"])
    if not updates and "overall" in specs and (daily or re.search(r"(?:whole|entire) trip",text)) and not re.search(r"\b(?:activities|meals|stops|tours)\b", text):
        specs["overall"]["daily"] = daily
    return updates, units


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

    specs = state.setdefault("limits", {})
    currency = facts.get("currency")
    # Restore codes from the original message without turning words like "all" into money.
    text = re.sub(r"\b[A-Za-z]{3}\b",lambda m: m[0].upper() if m[0].upper() in CODES and (
        m[0].isupper() or (len(reply.strip(" .!"))==3 and state.get("topic")=="currency")) else m[0].lower(),
        reply.replace("’","'"))
    text = re.sub(r"\b[A-Za-z]+\b",lambda m:m[0] if m[0] in CODES else m[0].lower(),text)
    code = re.search(rf"\b({UNIT})\b",text,re.I)
    if code and code[1].isalpha() and (not specs or not currency or not MONEY.search(text)):
        currency = code[1].upper()
        facts["currency"] = currency
    if model.get("currency") and re.search(rf"\b{model['currency']}\b", text, re.I) and not specs:
        currency = facts["currency"] = model["currency"]
    if re.search(r"\d",text) or state.get("topic") == "currency":
        from babel.numbers import get_currency_name
        names = {get_currency_name(c,count=n,locale="en").casefold():c for c in CODES for n in (1,2)}
        for name, code in sorted(names.items(),key=lambda pair:-len(pair[0])):
            if name.isascii() and len(name)>3 and re.search(r"\b"+re.escape(name)+r"\b",text):
                text = re.sub(r"\b"+re.escape(name)+r"\b",code,text)
                if state.get("topic")=="currency":
                    currency = facts["currency"] = code
        for name, code in {"us dollars":"USD","euros":"EUR","british pounds":"GBP","norwegian kroner":"NOK",
                           "canadian dollars":"CAD","australian dollars":"AUD"}.items():
            if re.search(rf"\b{name}\b",text):
                currency = facts["currency"] = code
    updates, units = parse_limits(text, specs, state, model, currency)
    if updates is None or (not updates and re.search(r"\b(?:budget|limit)\s*(?:is|of|to)?\s*[$€£]?\d|[$€£]\d",text)):
        state["invalid_amount"] = True
        return
    if updates:
        state.pop("invalid_amount",None)
    if re.search(r"\b(?:remove|drop|forget|ignore) (?:the |my |our )?(?:spending |budget )?(?:cap|limit|budget)\b", text):
        specs.clear()
        state.pop("invalid_amount",None)
        state.pop("mixed_currency",None)
        facts["budget_style"] = "flexible"
    if len(units)>1 or (currency and units and currency not in units and not set(specs)<=set(updates)):
        state["mixed_currency"] = True
        return
    if updates:
        state.pop("mixed_currency",None)
        if units:
            facts["currency"] = next(iter(units))
        specs.update(updates)

    calculate_limits(facts, specs)
    if "lodging" in facts["budgets"] and not Decimal(facts["budgets"]["lodging"]):
        if "lodging_status" not in facts:
            facts.setdefault("lodging_booked", True)


def calculate_limits(facts, specs):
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
        if not spec["basis"]:
            if size != 1:
                continue
            spec["basis"] = "person"
        amount = Decimal(spec["amount"]) * (days if spec["daily"] else 1)
        if spec["basis"] == "group":
            amount = (amount / size).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
        if spec["daily"] and days and days > 0:
            daily_value = (amount / days).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
            facts.setdefault("daily_limits", {})[cat] = format(daily_value.normalize(), "f")
        target = facts if cat == "overall" else facts["budgets"]
        target["total_budget_per_person" if cat == "overall" else cat] = format(amount.normalize(), "f")
