"""Source-bound identity shared by selection, scheduling, edits and public lookup."""
import re
from .research import normalized


def fold(label):
    return normalized(label).translate(str.maketrans({"ø":"o", "ł":"l", "đ":"d", "æ":"ae", "œ":"oe"}))


def local_name(name, destination):
    city = fold(destination.split(",")[0])
    parts = name.split()
    n = len(city.split())
    if n and len(parts) >= n+2:
        if fold(" ".join(parts[:n])) == city and len(" ".join(parts[n:]).partition("(")[0].split()) >= 2:
            return " ".join(parts[n:]).strip(" –-,")
        if fold(" ".join(parts[-n:])) == city:
            return " ".join(parts[:-n]).rstrip(" ,(-–")
    return name


def bind(row, destination, body, labels):
    name = row["title"]
    short = local_name(name, destination)
    base = re.split(r"\s+[–—|]\s+", short)[0]
    # Only collapse a descriptive subtitle when an independent base name exists.
    if row["category"] == "food" and fold(base) in labels and len(base.split()) >= 2:
        if len(short[len(base):].split()) >= 4:
            short = base
    aliases = [short, name]
    alt = re.fullmatch(r"([^()]+)\s*\(([^(),]+)\)", short)
    if alt and row["category"] != "food" and not re.search(r"\d", alt[2]) and (
            fold(alt[2]) in labels or re.search(r"(?i)muse|gallery|galerie|temple|cathedral|castle", alt[2])):
        aliases.extend([alt[1].strip(), alt[2]])
    if row.get("evidence_kind") in ("title","heading","listing","session"):
        for m in re.finditer(r"(?im)^(?:local name|also known as|native name)\s*:\s*([^\n|;]{3,70})$",body):
            aliases.append(m[1].strip())
        operator = re.search(r"(?i)operated by ([^.,|\n]{3,65})", body)
        if operator:
            row["listed_by"] = operator[1].strip()
        # Geocode only source-bound street addresses, never a user's accommodation.
        locations = set()
        for line in body.splitlines():
            marker = re.search(r"(?i)\b(?:meeting (?:point|address|location)|departure (?:point|location|time and place)|meet at|starts at|pick.up point)\s*:?\s*", line)
            if not marker:
                continue
            for part in line[marker.end():].split(","):
                part = re.split(r"\s+(?:in|before|after)\s+|[;|]",part.strip())[0].strip(" .")
                if re.fullmatch(r"(?:\d{1,5}\w?\s+[^\d:]{3,55}|[^\d:]{3,55}\s+\d{1,5}\w?)",part) and not re.search(r"(?i)\b(?:am|pm|hotel|minutes?)\b",part):
                    locations.add(part)
        if len(locations)==1:
            row["meeting_address"] = locations.pop()
        elif re.search(r"(?i)\bhotel pick[ -]?up\b",body):
            row["pickup_only"] = True
    row.update(canonical_name=short, aliases=list(dict.fromkeys(aliases)), destination=destination,
               source_urls=[row["source_url"]])


def incompatible(a,b):
    titles = [row.get("title", "") for row in (a,b)]
    x,y = [re.fullmatch(r"([^()]+)\s*\(([^()]+)\)", n) for n in titles]
    if x and y and fold(x[1]) == fold(y[1]) and fold(x[2]) != fold(y[2]):
        return True
    if {fold(n).rpartition(" ")[2] for n in titles} == {"museum","gallery"}:
        return True
    for k in ("venue_address","meeting_address","listed_by"):
        if a.get(k) and b.get(k) and fold(a[k]) != fold(b[k]):
            return True
    if a.get("coordinates") and b.get("coordinates"):
        from ..geography.locations import distance_miles
        if distance_miles(a["coordinates"],b["coordinates"]) > .1:
            return True
    return False


def same(a,b):
    if incompatible(a,b):
        return False
    if a.get("venue_key") and a["venue_key"] == b.get("venue_key"):
        return True
    def names(item):
        return {fold(x).removeprefix("the ") for x in [item["title"], *item.get("aliases", [])] if x}
    return bool(names(a) & names(b))


def merge(target, extra):
    for k in ("aliases","source_urls"):
        target[k] = list(dict.fromkeys(target[k]+extra[k]))
    # Keep claims attached to their original evidence. No transfer on name alone.
    if (target.get("venue_address") and extra.get("venue_address") and
            fold(target["venue_address"]) == fold(extra["venue_address"]) and
            fold(target["title"]) == fold(extra["title"])):
        for offer in extra.get("offers",[]):
            if offer not in target.get("offers",[]):
                target.setdefault("offers",[]).append(offer)
