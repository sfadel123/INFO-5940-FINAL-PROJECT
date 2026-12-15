"""Read only normalized, server-held search evidence."""
import re


def baseline_match(name, source, baseline):
    pattern = rf"(?<!\w){re.escape(name)}(?!\w)"
    return any(entry["url"] == source["url"] or
               re.search(pattern, entry["title"], re.I) for entry in baseline)


def independent_venue_evidence(name, snippet):
    """Require a direct, affirmative statement tied to this venue."""
    pattern = rf"(?<!\w){re.escape(name)}\s+is\s+(?:an?\s+)?independently (?:owned|operated)\b"
    match = re.search(pattern, " ".join(snippet.split()), re.IGNORECASE)
    return match.group() if match else None


def lodging_options(sources, zone=""):
    from ..currency.offers import offers
    options = []
    seen = set()
    for source in sources:
        title = re.split(r"\s+[|–—-]\s+", source["title"])[0].strip()
        if not re.search(r"\b(?:h[oô]tel|inn|hostel|resort|apartments?)\b", title, re.I):
            continue
        if len(title.split()) < 2 or re.search(r"\b(best|top|near|reviews|deals|guide)\b", title, re.I):
            continue
        if title.casefold() in seen or title.casefold() not in source["snippet"].casefold():
            continue
        seen.add(title.casefold())
        options.append({"title": title, "source_url": source["url"], "cost_usd": None})
        if not re.search(r"(?m)^#{1,3} ",source["snippet"]) and (prices:=offers(source["snippet"],source["url"],zone,"lodging")):
            options[-1]["offers"] = prices
        if len(options) == 3:
            break
    return options


def venue_key(name):
    """Compare a proper name with and without a common leading venue type."""
    name = " ".join(re.findall(r"\w+", name.casefold()))
    return re.sub(r"^(?:centre|center|museum|musée|gallery|galerie) (?=\w{4,}$)", "", name)
