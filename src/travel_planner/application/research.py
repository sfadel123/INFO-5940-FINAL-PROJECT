"""Discovery intents and evidence scoped to a single named listing."""
import re
import unicodedata

from ..adapters.sources import source_excerpt


def topics(interests):
    return tuple(dict.fromkeys(
        part.strip() for interest in interests
        for part in re.split(r"\s+(?:and|&)\s+|[,;]", interest, flags=re.I) if part.strip()
    ))


def normalized(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    return " ".join(re.findall(r"\w+", "".join(c for c in text if not unicodedata.combining(c))))


# Topic similarity is separate from identity. Two museums are distinct visits.
THEMES = {
    "cooking": r"\b(?:cook(?:ing|ery)|culinary|pasta|pizza|pastry|baking|desserts?|sushi|bread|chocolate)\b",
    "art": r"\b(?:art|arts|galler(?:y|ies|ia)|galerie|painting|sculpture|pinacoteca)\b",
    "food": r"\b(?:food|cuisine|dining|markets?|mercato|street food|restaurants?|bistros?|cafes?|tasting)\b",
    "history": r"\b(?:historic\w*|history|ruins|archaeolog\w*|monument\w*|palace|castle|fortress)\b",
    "museum": r"\b(?:museums?|musee|museo)\b",
    "outdoors": r"\b(?:parks?|gardens?|outdoors|hiking|nature|trails?)\b",
    "music": r"\b(?:music|concerts?|opera|jazz)\b",
}
LESSON = r"\b(?:class(?:es)?|masterclass(?:es)?|workshops?|school|lessons?|courses?)\b"


def theme(value):
    text = normalized(value)
    if re.search(LESSON, text):
        if re.search(THEMES["cooking"], text):
            return "cooking"
        material = re.search(r"\b(pottery|ceramics?|painting|photography|dance|glassblowing)\b", text)
        if material:
            return "pottery" if material[1].startswith("ceramic") else material[1]
    return next((key for key, pattern in THEMES.items() if key != "cooking" and re.search(pattern, text)), None)


def lesson_key(value):
    return theme(value) if re.search(LESSON, normalized(value)) else None


def excerpt(text, limit=500):
    """Rank intact passages from the original evidence within the existing budget."""
    if len(text) <= limit:
        return text
    parts = [s.strip() for s in re.split(r"\n+|(?<=[.!?])\s+", text) if s.strip()]
    signal = re.compile(r"\d\s*[A-Z]{3}\b|\b[A-Z]{3}\s*\d|[€£$¥₩]|\d[:.]\d\d|(?i:address|hours|ticket|price|meeting|departure|duration|booking|adult|child|per person|admission)")
    if len(parts)<2:
        hits = list(signal.finditer(text))
        if hits and hits[0].start()>limit:
            start=max(150,hits[0].start()-90)
            return text[:145]+" […] "+text[start:start+limit-150]
        return text[:limit]
    keep = {0:parts[0][:150]}
    for i in sorted(range(1,len(parts)), key=lambda i: -len(signal.findall(parts[i]))):
        space=limit-sum(len(x)+1 for x in keep.values())
        if space < 12:
            break
        keep[i]=parts[i][:space]
    return "\n".join(keep[i] for i in sorted(keep))


def batches(group, max_sources=5, *, full=False):
    """Bound serialized source text as well as count for multilingual snippets."""
    if full:
        max_sources = 10
    batch = {}
    size = 0
    for key, source in group.items():
        compact = {"title": source["title"], "snippet": source["snippet"] if full else excerpt(source["snippet"])}
        length = sum(len(s.encode()) for s in compact.values())
        if batch and (len(batch) >= max_sources or size + length > (24000 if full else 2900)):
            yield batch
            batch, size = {}, 0
        batch[key] = compact
        size += length
    if batch:
        yield batch


CULTURE = r"\b(?:museums?|musée|museo|galler(?:y|ies|ia)|galerie|palace|château|cathedral|basilica|market|mercato|temple|gardens?|castle|park|opera|theat(?:er|re)|abbey|shrine|monument|archaeological site|cooking school)\b"
MEAL = r"\b(?:ristorante|trattoria|osteria|pizzeria|caf[eé]|restaurants?|bistros?|brasserie|menu|lunch|dinner|kitchen|reservations|dining|takeaway|pinsa|paninis?|bakery|gelateria|forno)\b"
HEADING = re.compile(r"(?im)^(?:#{1,6}\s+|Source:[ \t]*)(?:\d+[.)]\s+)?([^\n]+)")
ADDRESS = re.compile(
    r"^(?:\d+\s|(?:via|viale|vicolo|piazza|corso|calle|plaza|carrer|rua|rue|boulevard|avenue|"
    r"street|road|platz|straße|address|location)\b)|\b(?:street|road|avenue|boulevard|lane|drive|straße)\s*\d*$",
    re.I,
)
EDITORIAL = re.compile(
    r"\b(?:option \d+|complete calendar|combined ticket for|skip the line|worth visiting|guide[s]?|roundup|directory|ranked|reviews?|list of|top \d+|things to do|"
    r"(?:['’]s\s+|^)(?:free|cheap|popular|local|affordable|top)\s+(?:\w+\s+){0,3}(?:museums|galleries|markets|tours|classes|restaurants)\b|"
    r"worth it|comparison|where to|booking tips|ticket prices|20\d\d)\b|"
    r"^(?:the )?(?:lunch|dinner|breakfast|pasta|pizza|food|cheap eats|restaurants?|eating|"
    r"cooking classes|museums?|café[s]?|art|dining|markets?|attractions) (?:in|of|near|around)\b|"
    r"^(?:total|museum entrance|gallery|museum|restaurant|cafe|bistro|market|cooking school|cooking class(?:es)?|"
    r"the (?:\w+ )?masterclass|information|overview|opening times|tickets?|city center|menu)$", re.I)
DAY = r"(?:mon(?:days?)?|tue(?:sdays?)?|wed(?:nesdays?)?|thu(?:rsdays?)?|fri(?:days?)?|sat(?:urdays?)?|sun(?:days?)?)\b"
CLOCK = r"\d{1,2}(?:[:.]\d\d)?\s*(?:[ap]\.?m\.?)?"
WINDOW = rf"{CLOCK}\s*(?:to|[-–—])\s*{CLOCK}"
WEEK = re.compile(rf"(?:{DAY}(?:\s*(?:-|–|to|through|and|,)\s*{DAY})*|daily|everyday)\s*[:,]?\s*(?:from\s+)?{WINDOW}(?:\s*(?:[,;]|and)\s*{WINDOW})?", re.I)
CLOSED = re.compile(rf"\b(?:closed|except)\s*:?\s*(?:on\s+)?{DAY}(?:\s*(?:,|and|to|[-–])\s*{DAY})*", re.I)


def offers(source):
    """Bind a repeated product name to its own price, duration and session list."""
    provider = source["title"].rsplit(" | ", 1)
    if len(provider) != 2 or not re.fullmatch(r"[\w &’'-]{3,50}", provider[1]):
        return
    snippet = source["snippet"]
    for h in HEADING.finditer(snippet):
        label = h[1].strip()
        lead = snippet[:h.start()].strip().split("[...]")[-1].strip().splitlines()
        if len(lead) < 2 or not lead[-2].casefold().startswith(label.casefold() + " "):
            continue
        name = lead[-2].strip()
        if not lesson_key(name):
            continue
        body = re.split(r"\[\.\.\.\]|(?m:^#)", snippet[h.end():], 1)[0].strip()
        if (re.search(r"[€£]\d+\s*/\s*person\s+\d+(?:\.5)? hours?\b", body, re.I)
                and re.search(r"Times:\s*\d{1,2}:\d\d\s*[AP]M", body, re.I)):
            yield name, body


def session_terms(body):
    """Parse the structured time block already recognized by offers()."""
    from decimal import Decimal
    lengths = set(re.findall(r"(?i)/\s*person\s+(\d+(?:\.5)?) hours?\b",body))
    starts = set()
    for block in re.findall(r"(?i)Times:\s*([^\n]+)",body):
        for hour,minute,period in re.findall(r"(?i)\b(1[0-2]|0?[1-9]):([0-5]\d)\s*([ap]m)\b",block):
            starts.add(f"{int(hour)%12+(12 if period.lower()=='pm' else 0):02}:{minute}")
    if len(lengths)==1 and starts:
        return dict(minutes=int(Decimal(lengths.pop())*60),starts=sorted(starts))


def section(name, source):
    """A model may nominate a name, never borrow a neighboring record's facts."""
    snippet = source["snippet"]
    for offer, body in offers(source):
        if normalized(offer) == normalized(name):
            return body, "session"
    for row in snippet.splitlines():
        if row.startswith("|") and normalized(row.split("|")[1]) in (normalized(name), normalized(name) + " combined ticket"):
            return row, "row"
    headings = list(HEADING.finditer(snippet))
    for i, h in enumerate(headings):
        if normalized(h[1]) == normalized(name):
            end = headings[i+1].start() if i+1 < len(headings) else len(snippet)
            # A single tour's subordinate details may follow the introduction.
            # Never cross a sibling offer or borrow a directory's claims.
            if (source.get("title","").split(" |")[0].strip().casefold() == name.casefold()
                    and snippet[h.start():].startswith("# ") and h.start() == snippet.find("# ")):
                body = snippet[h.start():].split("\n# ", 1)[0]
                if (len(re.findall(r"(?i)this tour is operated by", body)) == 1
                        and all(re.fullmatch(r"general information|prices? from|facilities|duration|departure", x, re.I)
                                for x in re.findall(r"(?m)^##+ (.+)$", body))):
                    return body, "heading"
            return snippet[h.start():end], "heading"
    title = re.split(r"\s+[|–—-]\s+", source["title"])[0].strip()
    if not headings and normalized(title) in {normalized(name), normalized(name + " Restaurant")}:
        return snippet, "title"
    lines = snippet.splitlines()
    for index,line in enumerate(lines):
        if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", line, re.I):
            parts = re.split(r"\s*\[\.\.\.\]\s*|(?<=\.)\s+(?=[A-Z])", line)
            for part in parts:
                if part.casefold().startswith(name.casefold() + " ("):
                    return part.split(")", 1)[0], "listing"
            if re.match(r"^\s*[-*•]\s+"+re.escape(name)+r"\s+[—–-]\s",line,re.I):
                block = [line]
                for following in lines[index+1:index+6]:
                    if not re.match(r"^\s*(?:address|location|adresa|adresse|indirizzo|hours|open|prices?|menu)\s*:",following,re.I):
                        break
                    block.append(following)
                return "\n".join(block),"listing"
            return line, "mention"
    return "", "unbound"


def listing_names(key, source):
    if not key.startswith("meal-"):
        for offer, _ in offers(source):
            yield {"venue": offer, "source_id": key}
        for chunk in re.split(r"\n|\[\.\.\.\]", source["snippet"]):
            label, sep, _ = chunk.strip().partition(" (")
            if sep and len(label) < 65 and re.search(CULTURE, label, re.I):
                yield {"venue": label, "source_id": key}
    for h in HEADING.finditer(source["snippet"]):
        label = h[1].strip()
        body = source["snippet"][h.end():].lstrip()
        if (re.search(MEAL if key.startswith("meal-") else CULTURE, label, re.I)
                or re.match(r"(?i)^[* -]*(?:opening hours|open |address:)", body)):
            yield {"venue": label, "source_id": key}


def admissible(name, text, kind, food, destination, *, attributed=False):
    if re.search(r"\b(?:free|discounted) (?:admission|entry|sundays?|mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?)$", name, re.I):
        return False
    if kind == "heading" and re.search(r"\b(classes|tours|workshops|experiences)$", name, re.I) and not re.search(
            r"\b(price|duration|book now|reserve)\b", text, re.I):
        return False
    if not text or name.startswith(("-", "*", "•", ">", "<")) or EDITORIAL.search(name) or ADDRESS.search(name):
        return False
    if re.search(r"[:?]|\b(?:tickets? for|how|why|when|experience the|discover|enjoy|explore)\b", name, re.I):
        return False
    if ("|" in name or normalized(name) in {normalized(destination), "hours and admission",
            normalized(destination.split(",")[0] + " museums"), "opening hours and admission"}):
        return False
    if re.search(rf"(?:address|location|directions)\s*[:–-]\s*{re.escape(name)}(?:\W|$)", text, re.I):
        return False
    if kind in ("row", "session"):
        return True
    if kind == "mention" and not re.search(
            rf"(?:^|[•*]|\d+[.)])\s*{re.escape(name)}(?:\s*[:|–—-]|\s+is\b)", text, re.I):
        return False
    if not re.search(r"[^\W\d_]", name) or len(name.split()) > 12:
        return False
    if food:
        return bool(re.search(MEAL+r"|\b(?:deli|sandwiches|pastries|breakfast|salads|sandwich|bar food)\b", name+" "+text, re.I))
    if re.search(LESSON, name, re.I):
        return attributed or bool(re.search(r"\b(?:school|studio|academy|operator|hosted by)\b", name+" "+text, re.I)
                    or (re.search(WINDOW, text, re.I) and re.search(r"per person|/person|\bUSD\b|€|£", text, re.I)))
    return bool(re.search(CULTURE, name, re.I) or
                re.search(r"\b(?:admission|tickets?|open|hours|exhibitions?|tours?|historic|entry)\b", text, re.I))


def listing_hours(text, proposed):
    """Keep complete weekly intervals and exceptions, never elapsed durations."""
    flat = " ".join(text.split())
    periods = list(WEEK.finditer(flat))
    closed = list(CLOSED.finditer(flat))
    raw = source_excerpt(proposed, flat)
    if raw and (re.search(r"\bduration\b|\d+\s*(?:hours?|minutes?)\b", raw, re.I)
                or not re.search(rf"{WINDOW}|{CLOSED.pattern}|availability:", raw, re.I)):
        raw = None
    service = re.search(r"(?i)\b(?:on )?(?:weekdays|weekends),?\s+(?:lunch|dinner|open)\b.{1,200}?(?=\s+(?:you can|address:|telephone:|website:)|$)", flat)
    if service:
        return service[0]
    if not periods and closed and not raw:
        return "; ".join(m[0] for m in closed)
    if periods or closed:
        matches = sorted(periods + closed, key=lambda m: m.start())
        span = flat[matches[0].start():matches[-1].end()]
        if (raw and span in raw and
                (raw.casefold().startswith(("open ", "it is closed", "service runs"))
                 or re.search(r"\b(?:lunch|dinner)\b", raw, re.I))
                and not re.search(r"telephone|website|location|address", raw, re.I)):
            return raw
        if periods or not raw:
            return "; ".join(m[0] for m in matches)
        return "; ".join([raw, *(m[0] for m in closed if m[0] not in raw)])
    return raw


def supported_heading(name, body, source):
    """A section heading alone can be navigation on another venue's page."""
    label = normalized(name)
    outside = source["title"] + " " + source["url"] + " " + HEADING.sub(" ", source["snippet"])
    return bool(label and (
        f" {label} " in f" {normalized(outside)} "
        or re.search(CULTURE + "|" + MEAL, name, re.I)
        or re.search(r"(?im)^\s*(?:address|location)\s*:\s*\S+", body)
    ))
