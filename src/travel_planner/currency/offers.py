"""Extract bounded, venue-scoped offers. Never use a model's arithmetic."""
import re
from decimal import Decimal
from functools import lru_cache

from babel.core import get_global, UnknownLocaleError
from babel.numbers import get_currency_symbol, get_territory_currencies

from .costs import Basis, display_cents, usd_per_unit

CODES = frozenset(c for region in get_global("territory_currencies") for c in get_territory_currencies(region))
SYMBOLS = {"€":"EUR", "£":"GBP", "₩":"KRW", "₹":"INR", "₺":"TRY", "₫":"VND",
           "₽":"RUB", "R$":"BRL", "US$":"USD", "CA$":"CAD", "A$":"AUD", "CHF":"CHF"}
NUMBER = r"(?<![\d.,])(?:\d{1,3}(?:[.,'’\u00a0\u202f ]\d{3})+(?:[.,]\d{1,2})?|\d{1,9}(?:[.,]\d{1,2})?)(?!\d|[.,]\d)"
PERSON = r"(?:person|guest|travell?er|participant|visitor|pax|persona|osobu)"
BASIS = re.compile(rf"(?:per\s+|/\s*|por\s+|za\s+)({PERSON}|party|group|room|night|adult|child|student)\b|\b(pp|family ticket|adults?|child(?:ren)?|seniors?|students?|infants?)\b", re.I)


@lru_cache(maxsize=128)
def units(zone):
    mapping = dict(SYMBOLS)
    territory = get_global("zone_territories").get(str(zone))
    if territory:
        codes = get_territory_currencies(territory)
        if len(codes)==1:
            for lang, meta in get_global("territory_languages").get(territory, {}).items():
                if not meta.get("official_status"):
                    continue
                try:
                    symbol = get_currency_symbol(codes[0],locale=f"{lang}_{territory}")
                except (LookupError, ValueError, UnknownLocaleError):
                    continue
                if symbol and symbol not in ("$", "¥"):
                    mapping[symbol]=codes[0]
            if codes[0] in ("JPY","CNY"):
                mapping["¥"]=codes[0]
    return mapping


@lru_cache(maxsize=128)
def pattern(zone):
    tokens = "|".join(re.escape(s) for s in sorted(units(zone),key=len,reverse=True))
    unit = rf"(?<![^\W\d_])(?:{tokens}|[A-Z]{{3}})(?![^\W\d_])"
    return re.compile(rf"(?P<before>{unit})?\s*(?P<low>{NUMBER})(?:\s*(?P<mid>{unit})?\s*(?:[–—-]|to)\s*(?P<second>{unit})?\s*(?P<high>{NUMBER}))?\s*(?P<after>{unit})?")


def number(value):
    raw = re.sub(r"[\s'’]", "", value)
    if re.search(r"[.,]\d{1,2}$", raw):
        pos = max(raw.rfind("."),raw.rfind(","))
        return Decimal(re.sub(r"[.,]", "",raw[:pos])+"."+raw[pos+1:])
    return Decimal(re.sub(r"[.,]", "",raw))


def amount(match, zone):
    codes = {units(zone).get(token,token) for token in match.group("before","mid","second","after") if token}
    if len(codes)!=1 or not codes <= CODES:
        return
    lo,hi = number(match["low"]),number(match["high"] or match["low"])
    if 0 < lo <= hi <= 1000000000:
        return codes.pop(),lo,hi


def exact(text,food=False):
    label = r"set menu|lunch|dinner|meal|menu|prix fixe" if food else r"ticket|entry|tour|class|workshop|admission|adult ticket"
    text = re.sub(rf"^(?:{label})(?: price)?(?: costs?| is|:)?\s+","",text,flags=re.I)
    basis = re.search(rf"\s*(?:per\s+|/\s*)({PERSON}|adult|group|party)\.?$", text,re.I)
    if basis and (m:=pattern("").fullmatch(text[:basis.start()].strip())) and not m["high"]:
        if result:=amount(m,""):
            return result[1],result[0],Basis.PARTY if basis[1].lower() in ("party","group") else Basis.PERSON


def offers(body, url, zone, category):
    """Read one bound entry only. Unsupported eligibility stays display-only."""
    zone = str(zone)
    found = []
    compact = re.sub(r"(?i)(from|starting at|prices?:?)\s*\n+\s*",r"\1 ",body)
    compact = re.sub(r"(?i)\s*\n+\s*(?=per (?:person|group|adult|night|room)\b)", " ",compact)
    for line in re.split(r"\n|;|(?<=[.!?])\s+|\s*\[\.\.\.\]\s*|,\s+(?=(?:adult|child|student|family))",compact,flags=re.I):
        line = " ".join(line.split()).strip(" *#-")
        if not line or len(line)>360 or re.search(r"(?i)\b(?:discount|save|deposit|instead of|residents?|members?|surcharge|off|donation|parking|optional|supplement)\b",line):
            continue
        matches = [(m,amount(m,zone)) for m in pattern(zone).finditer(line)]
        values = [(m,v) for m,v in matches if v]
        free = re.fullmatch(r"(?i)(?:free (?:entry|admission)|(?:entry|admission):? free)\.?",line)
        if free and category=="activities":
            found.append(dict(currency="USD",low="0",high="0",unit="person",kind="free",source=url,evidence=line))
            continue
        if len(values)!=1:
            continue
        m,(code,low,high)=values[0]
        if re.search(r"\d\s*[-–]\s*$",line[:m.start()]) or re.match(r"\s*[-–]\s*\d",line[m.end():]):
            continue
        labels = [x[1] or x[2] for x in BASIS.finditer(line)]
        unit = None
        for label in labels:
            label=label.lower()
            if label.startswith(("adult","child","senior","student","infant","family")):
                unit=next(k for k in ("adult","child","senior","student","infant","family") if label.startswith(k))
                break
            unit="group" if label in ("party","group") else label if label in ("night","room") else "person"
        if category=="lodging":
            if not re.search(r"(?i)\broom\b",line) or not re.search(r"(?i)\bnight(?:ly)?\b",line):
                continue
            unit="room/night"
        elif unit in ("room","night") or re.search(r"(?i)per (?:day|hour|dish|couple|vehicle)|for two|\b(?:mains?|drinks?|dessert|starter|deposit)\b",line):
            continue
        if not unit and re.search(r"(?i)\b(?:entry|admission|ticket|entrance|entrada|vstupné)\b",line):
            unit="ticket"
        if not unit:
            continue
        kind = ("from" if re.search(r"(?i)\b(?:from|starting at|desde|od)\b|\d\+",line)
                else "approximate" if re.search(r"(?i)~|≈|around|roughly|approx|estimated|about",line)
                else "range" if high!=low else "published")
        quote=dict(currency=code,low=str(low),high=str(high),unit=unit,kind=kind,source=url,evidence=line)
        if re.search(r"(?i)season|peak|winter|summer|\b20\d\d\b",line):
            quote["season"]=line
        if not any(all(q[k]==quote[k] for k in ("currency","low","high","unit","kind")) for q in found):
            found.append(quote)
    return found[:10]


def price_record(row, rates, date, target, rate):
    for q in row.get("offers",[]):
        for field in ("converted","rate","rate_date"):
            q.pop(field,None)
        q["target"]=target
        factor=usd_per_unit(q["currency"],rates)
        if factor and rate and target!=q["currency"] and date:
            q.update(converted=[str(display_cents(Decimal(q[k])*factor/rate)) for k in ("low","high")],
                     rate=str(factor/rate),rate_date=str(date))


def scope_price(row,body,prefs):
    """Use full source lines for applicability, even when the model quotes only a number."""
    start, end = getattr(prefs,"start",None), getattr(prefs,"end",None)
    for offer in row.get("offers",()):
        years = set(re.findall(r"\b20\d\d\b",offer["evidence"]))
        if (start and end and years == {str(start.year)} == {str(end.year)}
                and not re.search(r"(?i)season|peak|winter|summer|\d{4}[-/]\d|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b",offer["evidence"])):
            offer.pop("season", None)
        if offer["unit"]=="ticket" and re.search(r"(?i)\b(?:general|standard) admission\b",offer["evidence"]):
            offer["unit"]="person"
    quote = row.get("price_quote")
    if not quote or row.get("table_price") or row.get("price_source",row["source_url"]) != row["source_url"]:
        return
    if re.match(r"(?i)^from ", quote):
        return  # Display its qualifier. exact() will not settle a starting price.
    lines = [line.strip() for line in re.split(r"\n|;|(?<=[.!?])\s+",body) if quote.casefold() in line.casefold()]
    if any(re.search(r"(?i)\b(?:members?|students?|residents?|children|under|discount|deposit|from|only|weekdays?|weekends?|season|per hour|per dish)\b",line)
           for line in lines) or any(q.get("season") for q in row.get("offers",())):
        row["price_quote"] = None
    if re.fullmatch(r"(?i)free (?:entry|admission)\.?",quote) and not any(
            re.fullmatch(r"(?i)(?:(?:general|standard) )?(?:free (?:entry|admission)|admission(?: is|:)? free)\.?",line)
            for line in lines + body.splitlines()):
        row["price_quote"] = None


def applicable(row):
    candidates=[q for q in row.get("offers",[]) if q["unit"] in ("person","group") and not q.get("season")
                and not re.search(r"(?i)\b(?:only|weekdays?|weekends?|under|per hour|per dish)\b",q.get("evidence",""))]
    if len({(q["currency"],q["low"],q["high"],q["unit"]) for q in candidates})>1:
        row["price_conflict"]=True
        return
    if any(q["unit"] in ("child","infant","family") for q in row.get("offers",[])):
        row["eligibility_needed"]=True
        return None
    if candidates:
        return min(candidates,key=lambda q:q["kind"]!="from")
