"""Source-bound identity shared by selection, scheduling, edits and public lookup."""
import re
from .research import normalized


def fold(label):
    return normalized(label).translate(str.maketrans({"ø":"o", "ł":"l", "đ":"d", "æ":"ae", "œ":"oe"}))


def check_site(row, source, body, destination, quoted):
    """Check scoped geographic evidence before exposing a public lookup target."""
    city = fold(destination.partition(",")[0])
    title = source["title"]
    label = fold(row["title"])
    main = re.search(r"(?m)^# ([^\n]+)",source["snippet"])
    if main:
        subject = fold(main[1])
        if subject and label.endswith(" "+subject) and subject in fold(title) and label not in fold(title):
            return False  # Subheading wrapped around the actual name.
    # A postal locality repeated in the listing title outranks a street-name hit.
    for town in re.findall(r"(?:^|,\s*)\d{4,6}\s+([^\d,;|\n.]{2,50})",body,re.M):
        if fold(town) and fold(town) in fold(title) and city not in fold(town) and city not in fold(title):
            return False
    if (quoted and quoted in body and re.search(r"\d",quoted) and any(c.isalpha() for c in quoted) and
            row["evidence_kind"] in ("title","heading","listing") and
            not row.get("venue_address") and not row.get("session_times") and
            not row.get("lesson") and not row.get("listed_by") and
            re.fullmatch(r"[\w .,'’/#–-]{4,115}",quoted) and
            not re.search(r"(?i)\b(?:pickup|hotel pick|private|residence)\b",body)):
        row["venue_address"] = quoted
    return True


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
    if row.get("venue_address") and fold(row["venue_address"].split(",")[0]) == fold(destination.split(",")[0]):
        row.pop("venue_address")
    short = name if row.get("session_times") else local_name(name, destination)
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
        body = re.sub(r"(?i)(meeting (?:point|address|location))\s*:?\s*\n+\s*(?=[^#\n])",r"\1: ",body)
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


def same_street(left, right):
    """Match abbreviated street lines only with a number and a shared full name."""
    def parts(value):
        return fold(value.split(",")[0]).split()
    x,y = parts(left),parts(right)
    if x == y and x:
        return True
    return (len(x)==len(y) and any(w.isdigit() for w in x) and
            any(len(w)>3 and w.isalpha() and w in y for w in x) and
            all(u==v or (min(len(u),len(v))==1 and u.isalpha() and v.isalpha() and u[0]==v[0])
                for u,v in zip(x,y)))


def incompatible(a,b):
    titles = [row.get("title", "") for row in (a,b)]
    x,y = [re.fullmatch(r"([^()]+)\s*\(([^()]+)\)", n) for n in titles]
    if x and y and fold(x[1]) == fold(y[1]) and fold(x[2]) != fold(y[2]):
        return True
    if {fold(n).rpartition(" ")[2] for n in titles} == {"museum","gallery"}:
        return True
    linked = any(x.get("same_as") and fold(x["same_as"])==fold(y["title"]) for x,y in ((a,b),(b,a)))
    for k in ("venue_address","meeting_address","listed_by"):
        if k=="venue_address" and a.get(k) and b.get(k) and same_street(a[k],b[k]):
            continue
        if k=="venue_address" and a.get(k) and b.get(k):
            if linked:
                # Explicit alias evidence survives wording differences, not conflicting premises.
                left,right = (set(re.findall(r"\b\d+[a-z]?\b",r[k].split(",")[0].casefold())) for r in (a,b))
                if not (left and right and left.isdisjoint(right)):
                    continue
            # District prefixes can move a complete street out of first position.
            if fold(titles[0]) == fold(titles[1]):
                xparts, yparts = ([fold(s) for s in r[k].split(",")] for r in (a,b))
                if (any(s in (xparts[0], yparts[0]) and len(s.split()) >= 3
                            and all(w.isalpha() for w in s.split())
                            for s in set(xparts[:2]) & set(yparts[:2]))
                        and not any(w.isdigit() for s in (xparts[0],yparts[0]) for w in s.split())):
                    continue
            # An abbreviated street without a building number isn't a different branch.
            left,right = (fold(r[k].split(",")[0]).split() for r in (a,b))
            if (any(w.isdigit() for w in left) != any(w.isdigit() for w in right)
                    and any(len(w)>3 and w in right for w in left)
                    and fold(a["title"])==fold(b["title"])):
                continue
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
    if any(x.get("same_as") and fold(x["same_as"])==fold(y["title"]) for x,y in ((a,b),(b,a))):
        return True
    if a.get("category")==b.get("category"):
        if (a.get("venue_address") and b.get("venue_address") and same_street(a["venue_address"],b["venue_address"])
                and fold(a["title"].split(",")[0])==fold(b["title"].split(",")[0])):
            return True
        # Compare unordered multi-word labels without relying on a common city suffix.
        def labels(row):
            return {fold(local_name(part.strip(),row.get("destination",""))) for part in re.split(r"\s+[-–—|]\s+|[()]",row["title"]) if len(fold(part).split())>=2}
        left,right = labels(a),labels(b)
        shared = left & right
        if len(shared)>=2 or (shared and any(
                x.startswith(y+" ") or y.startswith(x+" ")
                for x in left-shared for y in right-shared)):
            return True
    if a.get("venue_key") and a["venue_key"] == b.get("venue_key"):
        return True
    def names(item):
        return {fold(x).removeprefix("the ") for x in [item["title"], *item.get("aliases", [])] if x}
    if names(a) & names(b):
        return True
    if a.get("category") == b.get("category") == "food":
        short, long = sorted((fold(a["title"]), fold(b["title"])), key=len)
        if len(short.split()) >= 2 and long.startswith(short + " "):
            # A clipped search title and its full booking label describe one listing.
            # Do not combine siblings in an article or infer a branch from a brand.
            single = all(x.get("evidence_kind") == "title" for x in (a,b))
            same_page = a.get("source_url") and a["source_url"] == b.get("source_url")
            address = a.get("venue_address") and fold(a["venue_address"]) == fold(b.get("venue_address") or "")
            return bool(address or (same_page and single))
    return False


def merge(target, extra):
    for k in ("aliases","source_urls"):
        target[k] = list(dict.fromkeys(target[k]+extra[k]))
    if target["source_id"] == extra["source_id"] and fold(target["title"]) == fold(extra["title"]):
        for k in ("detail_quote","estimate_minutes","fit_interest"):
            if not target.get(k) and extra.get(k):
                target[k] = extra[k]
    # Keep claims attached to their original evidence. No transfer on name alone.
    address_match = (target.get("venue_address") and extra.get("venue_address") and
                     fold(target["venue_address"]) == fold(extra["venue_address"]))
    same_listing = (target.get("source_url") and target["source_url"] == extra.get("source_url")
                    and target.get("evidence_kind")==extra.get("evidence_kind")=="title")
    if (address_match or same_listing) and fold(target["title"]) == fold(extra["title"]):
        for offer in extra.get("offers",[]):
            if offer not in target.get("offers",[]):
                target.setdefault("offers",[]).append(offer)
