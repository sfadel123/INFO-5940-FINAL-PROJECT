"""Supplementary planning ranges. Never feed these back into spend validation."""
import re
from collections import defaultdict
from decimal import Decimal

from ..contracts import Category
from ..currency.offers import applicable
from ..currency.costs import display_cents, party_price, usd_per_unit
from .research import normalized, section

UNITS = {"€": "EUR", "£": "GBP"}
BAND = re.compile(r"(€|£|USD|EUR|GBP|CAD|AUD)\s*(\d{1,5}(?:[.,]\d{1,2})?)\s*(?:[-–—]|to|and)\s*(?:\1\s*)?(\d{1,5}(?:[.,]\d{1,2})?)(?![0-9+])", re.I)


def band(text):
    match = BAND.search(text)
    if match:
        low, high = (Decimal(v.replace(",", ".")) for v in match.group(2, 3))
        if low <= high:
            return UNITS.get(match[1], match[1].upper()), low, high


def identity(name):
    return " ".join(sorted("museum" if w == "museums" else "gallery" if w in {"galerie", "galleria"} else w
                           for w in normalized(name).split()))


def references(destination, sources, style):
    """Only explicit local meal benchmarks and named museum admission tables."""
    tables, guides = defaultdict(list), defaultdict(list)
    city = normalized(destination.split(",")[0])
    for source in sources.values():
        snippet = source["snippet"]
        if not city or f" {city} " not in f" {normalized(source['title'])} ":
            continue
        url = source["url"]
        for match in re.finditer(r"(?m)^\d+[.)] ([^\n]+?)\s+on\s+[^\n]+\n((?:[ \t]+\*[^\n]*\n?)+)", snippet):
            line = next((v for v in match[2].splitlines() if re.search(
                r"(?i)\bstandard tickets?\b.+\b(?:per adult|for an adult)\b", v)), "")
            if value := band(line):
                tables[identity(match[1])].append((*value, url, "", ""))
        museum = False
        for line in snippet.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4:
                museum = False
                continue
            if re.fullmatch(r"museum|gallery|attraction", cells[0], re.I):
                museum = bool(re.fullmatch(r"neighbou?rhood|district|area", cells[1], re.I)
                              and re.fullmatch(r"cost|admission|ticket price", cells[2], re.I))
            elif museum and (value := band(cells[2])) and not re.search(r"reduced|student|pass|group|child|resident", cells[2], re.I):
                tables[identity(cells[0])].append((*value, url, cells[1], cells[3]))
        if not re.search(r"meal|dining|restaurants?|food|eat", source["title"], re.I):
            continue
        for part in re.split(r"\[\.\.\.\]|(?m:^#{1,5} )", snippet):
            for sentence in re.split(r"(?<=[.?!])\s+|\n", part):
                for clause in re.split(r",\s*(?:while|but|whereas)\s+", sentence):
                    price = band(clause)
                    if not price or len(BAND.findall(clause)) != 1 or len(re.findall(r"\b(?:lunch|dinner)\b",clause,re.I))>1 or re.search(r"per (?:couple|group|day)|daily|for two|breakfast|dish|shared", clause, re.I):
                        continue
                    service = re.search(r"\b(lunch|dinner)\b", clause, re.I)
                    if not service and re.search(r"budget|casual|mid-range|fine dining", clause, re.I):
                        service = re.search(r"\b(lunch|dinner)\b", part.splitlines()[0], re.I)
                    if not service or not re.search(r"per person|for a meal|menus?|travelers|restaurants?|eateries|dining|^\s*[*-]\s*(?:budget|mid-range|luxury):", clause, re.I):
                        continue
                    tier = ("moderate" if re.match(r"^[*| -]*mid.range",clause,re.I)
                            else "budget-conscious" if re.search("budget|casual|cheap", clause, re.I)
                            else "moderate" if re.search("mid-range", clause, re.I)
                            else "high" if re.search("fine dining|upscale", clause, re.I) else None)
                    if tier in (None, style):
                        guides[service[1].title()].append((tier == style, *price, url))
    return tables, guides


def meal_ranges(preferences, sources):
    """Comparable meal bands, never a quote for this restaurant or proof of a cap."""
    style = preferences.style_for(Category.FOOD).value
    city = normalized(preferences.destination.split(",")[0])
    results = defaultdict(list)
    for source in sources.values():
        if not city or f" {city} " not in f" {normalized(source['title'])} ":
            continue
        for sentence in re.split(r"(?<=[.!?])\s+|\n", source["snippet"]):
            if re.search(r"\b(for two|shared|per couple|per group|per day|daily|per dish|per week)\b", sentence,re.I):
                continue
            # Split at a new service, preserving decimal commas and table cells.
            for part in re.split(r";|,\s+(?=\D)|\b(?:while|whereas)\b|\band (?=dinner\b.*?\d)",sentence,flags=re.I):
                services = re.findall(r"\b(lunch|dinner)\b",part,re.I)
                price = band(part)
                if len(services)!=1 or len(BAND.findall(part))!=1 or not price:
                    continue
                if re.search(r"dish|pizza is|breakfast|coffee|tour|ticket|dessert|drinks? only",part,re.I):
                    continue
                if not re.search(r"per person|costs?|runs|dining|travelers|ranges|restaurants?|trattoria|pizzeria|per meal|\bpp\b|\|",part,re.I):
                    continue
                tier = ("budget-conscious" if re.search("budget|quick|cheap|casual|inexpensive|pizzeria|affordable|low.cost",part,re.I)
                        else "high" if re.search("luxury|fine dining|premium|upscale",part,re.I)
                        else "moderate" if re.search("mid.range",part,re.I) else None)
                if tier == style:
                    results[services[0].title()].append((*price,source["url"]))
    return results


def comparable_service(row, sources, city):
    source = sources.get(row.get("source_id"))
    if not source:
        return []
    body = section(row["title"], source)[0]
    if not re.search(r"\b(?:street food|pizza al taglio|pizza slices|sandwiches|paninis?)\b",body,re.I):
        return []
    for guide in sources.values():
        if f" {normalized(city.split(',')[0])} " not in f" {normalized(guide['title'])} ":
            continue
        for table in re.split(r"\n\s*\n|\[\.\.\.\]",guide["snippet"]):
            if not re.search(r"\|\s*(?:cost|price) per person\s*\|", table,re.I):
                continue
            line = re.search(r"(?im)^\|\s*street food\s*\|([^|]+)\|",table)
            if line and (value:=band(line[1])):
                return [(*value,guide["url"])]
    return []


def comparable_special(row, sources, city):
    """Only compare the stated service format, never infer a specific menu."""
    source = sources.get(row.get("source_id"))
    if not source:
        return []
    body, kind = section(row["title"],source)
    if kind not in ("listing","heading","title","row"):
        return []
    formats = []
    if row["slot"]=="Lunch" and re.search(r"\bsandwich(?:es)?\b",body,re.I):
        formats.append(r"sandwich(?:es)?(?:\s*\+\s*drink)?(?: combo| lunch| meal)?")
    if re.search(r"\bdaily (?:specials?|dish|menus?)\b",body,re.I):
        formats.append(r"daily (?:specials?|dish|menus?)")
    if not formats:
        return []
    matches = []
    for guide in sources.values():
        if f" {normalized(city.split(',')[0])} " not in f" {normalized(guide['title'])} ":
            continue
        for clause in re.split(r"[;\n]|(?<=[.!?])\s+",guide["snippet"]):
            if re.search(r"for two|per group|per couple|child|shared|breakfast|per day",clause,re.I):
                continue
            if ("dinner" if row["slot"]=="Lunch" else "lunch") in clause.lower():
                continue
            offer = re.search(r"\b(?:"+"|".join(formats)+r")\b\s*(?:costs? |[:|–-]\s*)?",clause,re.I)
            if offer and BAND.match(clause[offer.end():]) and (price:=band(clause[offer.end():])):
                matches.append((*price,guide["url"]))
    return matches


def venue_meal(row, sources, destination):
    from .venue_quality import direct
    candidate = sources.get(row.get("source_id"))
    # A second, venue-specific menu can be stronger than the discovery article.
    for src in sources.values():
        if candidate is not None and src is not candidate and not row.get("venue_address"):
            continue
        if not direct(row["title"], destination, src):
            continue
        if re.search(r"\b(?:branches|locations|other restaurants|multiple venues)\b", src["snippet"], re.I):
            continue
        if row.get("venue_address") and normalized(row["venue_address"]) not in normalized(src["snippet"]):
            continue
        if result := menu_band(row, src, src["snippet"]):
            return result
    if candidate:
        body, kind = section(row["title"],candidate)
        if kind in ("title","heading","row","listing"):
            return menu_band(row,candidate,body)


def menu_band(row,candidate,body):
    for line in re.split(r"\n|(?<=[.!?])\s+",body):
        if len(BAND.findall(line)) > 1 or re.search(r"for two|wine|per group|per dish|starting at|breakfast|per day|shared|drinks only|supplement|per couple",line,re.I):
            continue
        if ("lunch" if row["slot"]=="Dinner" else "dinner") in line.lower():
            continue
        if re.search(r"per (?:person|meal)|set menu|prix fixe|average spend",line,re.I):
            if value := band(line):
                return [(*value,candidate["url"])]
            match = re.search(r"(?:set menu|prix fixe)\s*(?:costs?|:)??\s*([€£])\s*(\d+(?:[.,]\d{1,2})?)\b(?!\s*[-–])",line,re.I)
            if match:
                amount = Decimal(match[2].replace(",","."))
                return [(UNITS[match[1]],amount,amount,candidate["url"])]



def outlook(preferences, itinerary, sources, rates, rate, get_price):
    tables, guides = references(preferences.destination, sources, preferences.style_for(Category.FOOD).value)
    local = meal_ranges(preferences,sources)
    groups = defaultdict(list)
    size = preferences.party_size
    for row in itinerary:
        row.pop("planning_price", None)
        row.pop("comparison_sources", None)
        source = row.get("price_source") or row["source_url"]
        kind = "listed"
        offer = applicable(row)
        if row.get("price_conflict"):
            continue
        # Display only. Do not turn ticket options into confirmed costs or
        # pass them back to the scheduler as proof of meeting a spending cap.
        assumption = None
        if not offer and row["category"]=="activities":
            standard = [q for q in row.get("offers",[]) if q["unit"] in ("adult","ticket")
                        and not q.get("season") and q["kind"]=="published" and Decimal(q["low"])>0
                        and not re.search(r"(?i)\b(?:under|only|weekdays?|weekends?|discount|student|senior|child|family|members?|residents?|concession|reduced|per hour)\b",q["evidence"])]
            if len({(q["currency"],q["low"],q["high"]) for q in standard})==1:
                offer = standard[0]
                assumption = ("adult rate for each traveler" if offer["unit"]=="adult"
                              else "one ticket per traveler")
        if row.get("eligibility_needed") and not assumption:
            continue
        if assumption or (offer and row.get("unrounded_cost_usd") is None):
            unit = offer["currency"]
            scale = 1 if offer["unit"]=="group" else size
            low, high = (Decimal(offer[k])*scale for k in ("low","high"))
            source = offer["source"]
            kind = assumption or {"from":"starting price","approximate":"approximate"}.get(offer["kind"],"listed")
            factor = usd_per_unit(unit, rates)
            if factor and rate:
                unit = preferences.currency
                low,high = low*factor/rate,high*factor/rate
        elif row.get("unrounded_cost_usd") is not None:
            unit = preferences.currency
            low = high = Decimal(row["unrounded_cost_usd"]) / rate
        elif row.get("range_upper_per_person"):
            unit = preferences.currency
            low, high = [Decimal(row[f"range_{key}_per_person"]) * size for key in ("lower", "upper")]
        elif row.get("table_price") and (approx := re.fullmatch(r"~\s*([€£])\s*(\d+(?:[.,]\d{1,2})?)",row.get("price_quote") or "")):
            unit = UNITS[approx[1]]
            low = high = Decimal(approx[2].replace(",","."))*size
            kind = "venue guide estimate"
            factor = usd_per_unit(unit,rates)
            if factor is not None:
                unit = preferences.currency
                low = high = low*factor/rate
        elif price := get_price({**row, "price_quote": row["price_quote"] + " per person"}
                                if row.get("price_basis") and row.get("price_quote") else row):
            amount, unit, basis = price
            low = high = party_price(amount, basis, party_size=size)
            factor = usd_per_unit(unit,rates)
            if factor and rate:
                unit = preferences.currency
                low = high = low*factor/rate
        elif (value := band(row.get("price_quote") or "")) and (
                row.get("table_price") or re.search(r"\bpp\b|per person|/person", row["price_quote"], re.I)):
            unit, low, high = value
            low, high = low * size, high * size
            factor = usd_per_unit(unit,rates)
            if factor and rate:
                unit = preferences.currency
                low,high = low*factor/rate,high*factor/rate
        else:
            if row.get("price_quote") or row.get("lesson") or row.get("assumed_usd_per_person"):
                continue
            entries = tables.get(identity(row["title"]), [])
            if row["category"] == "food":
                entries = venue_meal(row,sources,preferences.destination)
                kind = "menu estimate"
                if not entries and (main := band(row.get("main_course_band",""))):
                    entries = [(*main,row["source_url"])]
                    kind = "main course estimate"
                if not entries:
                    entries = comparable_service(row,sources,preferences.destination)
                    kind = "street food comparison"
                if not entries and preferences.style_for(Category.FOOD).value=="budget-conscious":
                    entries = comparable_special(row,sources,preferences.destination)
                    kind = "local special comparison"
                if not entries:
                    kind = "meal comparison"
                    entries = local.get(row["slot"],[])
                    if entries and len({v[0] for v in entries})==1:
                        row["comparison_sources"] = sorted({v[3] for v in entries})
                        entries = [(entries[0][0],min(v[1] for v in entries),max(v[2] for v in entries),entries[0][3])]
                    if not entries:
                        offers = guides.get(row["slot"], [])
                        preferred = any(v[0] for v in offers)
                        entries = [v[1:] for v in offers if v[0] == preferred]
            else:
                kind = "venue guide"
            if len({v[:3] for v in entries}) != 1:
                continue
            unit, low, high, source = entries[0][:4]
            low, high = low * size, high * size
            factor = usd_per_unit(unit, rates)
            if factor is not None:
                unit = preferences.currency
                low, high = low * factor / rate, high * factor / rate
        row["planning_price"] = dict(kind=kind, currency=unit, source=source,
                                    party=[str(display_cents(x)) for x in (low, high)],
                                    per_person=[str(display_cents(x / size)) for x in (low, high)])
        groups[unit].append((row["category"], kind, low, high))

    def totals(rows):
        amounts = [sum((v[i] for v in rows), Decimal(0)) for i in (2, 3)]
        return dict(count=len(rows), listed=sum(v[1] == "listed" for v in rows),
                    per_person=[str(display_cents(x / size)) for x in amounts],
                    party=[str(display_cents(x)) for x in amounts])

    return {unit: {key: totals([v for v in rows if key == "total" or v[0] == key])
                   for key in ("activities", "food", "total")} for unit, rows in groups.items()}
