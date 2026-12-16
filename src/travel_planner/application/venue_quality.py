"""Scope facts to a named establishment. Search results remain citations."""
import re
from urllib.parse import urlsplit
from ..contracts import Category
from .research import normalized, section
from ..adapters.link_availability import validated_url

GENERIC = set("""a an the and of in for or to near by around your local authentic traditional popular
budget affordable friendly cheap inexpensive casual casuals best famous food eats eateries restaurant restaurants
dining meal meals spot spots shops places shop bakeries cafes cafe coffee lunch lunches dinner dinners
sandwich sandwiches breakfast brunch snacks bars pubs brown street markets market vegetarian vegan
recommendations experiences activities attractions museum museums guides guide tours tour cultural
cooking classes workshops lessons class sights sightseeing things do options dishes cuisine top value
quick bites fine upscale luxury moderate high range menus menus menu tips where eat drinks everyday""".split())
PREMIUM = re.compile(r"\b(fine dining|luxury dining|upscale|tasting menus?|prix fixe degustation|premium dining|multi course|[5-9] courses?)\b|[€£$]{3,}",re.I)
VALUE = re.compile(r"\b(affordable|inexpensive|budget friendly|cheap|street food|bakery|casual|takeaway|sandwich|student discount|daily special|good value|deli|counter service)\b")
GUIDE = re.compile(r"\b(top \d+|\d+ best|best .{0,30} in|things to do|where to eat|cheap eats|alternatives|roundup|itinerary|restaurants in|travel blog|city guide)\b")
DURATION = re.compile(r"\b(?:typical visit|visit duration|recommended (?:visit|duration|time)|visit length|time needed|duration|allow|visit takes|visitors spend|plan to spend)\s*(?:[|:]\s*)?(?:about |around |of )?(\d+(?:\.\d+)?)\s*(?:[-–—]|to)?\s*(\d+(?:\.\d+)?)?\s*(hours?|hrs?|mins?|minutes?)\b", re.I)


def clean(name):
    name = re.sub(r"^welcome to (?:the )?", "", name.strip(), flags=re.I)
    return re.sub(r"^(?:the |a |an )?(?:[a-z]+-[a-z]+ |popular |cozy |cosy |famous )(?=(?:caf[eé]|restaurant|bistro) )","",name,flags=re.I)


def specific(name, city, text, food):
    label = normalized(name)
    unique = set(label.split()) - GENERIC - set(normalized(city).split())
    if re.search(r"\b(?:is|are|will be) (?:open|closed|available)\b",label):
        return False
    if food and (re.match(r"^(?:a|an) .+ (?:on|for) (?:the|a) ",label)
                 or (" in " in label and not unique - {"restaurant","cocktail","bar","bistro","cafe","pub"})):
        return False
    # Headings about a class of places do not establish one named venue.
    if re.search(r"\b(?:faqs?|frequently asked questions|questions and answers|visitor tips|planning tips|further reading)\b",label):
        return False
    if not food and re.search(r"\b(?:city|tourist|museum|transport|sightseeing|visitor) (?:card|pass)\b",label):
        return False
    if not food and (re.search(r"^(?:a|an) .+ (?:museum|gallery|park|collection)$",label)
                     or ("," in name and re.search(r"\b(?:landmarks|sights|attractions|highlights)\b",label))):
        return False
    if GUIDE.search(label) or re.search(r"\b(?:quick facts|practical information|visitor information|essential information|what to see|plan your visit|fun facts|highlights|key facts|about us|more information|places to eat|suggestions|what to order|budget picks|dining options|by neighborhood|best of|cheap places|for every budget|where locals|to try)\b",label):
        return False
    if food and re.search(r"\b(?:places|spots|options|restaurants|suggestions|eateries|alternatives|choices|bites|lunches|dinners)\b",label):
        return False
    if not unique or not any(w.isalpha() or len(w)>1 and not w.isdigit() for w in unique):
        return False
    if re.search(r"\b(?:alternatives|multiple locations|various locations|local chain|neighborhood guide|other options)\b",label):
        return False
    if food:
        if re.search(r"\b(?:loves|discover|visit|try|find|finally|enjoy|affordable options|other places|our favorite|offers a)\b",label):
            return False
        if re.search(r"(?:straat|gracht|strasse|straße| street| road| avenue| boulevard| lane)\s*\d*$|^(via|rue|calle|avenida|piazza) ",label):
            return False
        if re.search(r"\b(?:example addresses|addresses vary|several (?:bars|restaurants)|multiple branches)\b",text,re.I):
            return False
        if re.search(re.escape(name)+r"\s*\([^)]*(?:alternatives|multiple|various)", text,re.I):
            return False
        if len(re.findall(r"(?m)^\s*[-*•]\s+\w[^\n]{1,65}\s+[—–]", text))>=2:
            return False
    return True


def bullets(key, source):
    if not key.startswith("meal-"):
        return
    for line in source["snippet"].splitlines():
        found = re.match(r"^\s*[-*•]\s+(.{2,70}?)\s+[—–-]\s+(.+)",line)
        if found and not re.search(r"\b(multiple|various|chain|alternatives)\b",found[1],re.I):
            yield dict(source_id=key,venue=found[1].strip("* "))


def direct(name, city, source):
    url = validated_url(source["url"])
    if not url or not normalized(name):
        return False
    # A subtitle can describe a nearby landmark instead of the page subject.
    main, sep, subtitle = source["title"].partition(": ")
    if sep and normalized(name) in normalized(subtitle) and normalized(name) not in normalized(main) and len(main.split()) >= 3:
        return False
    label = normalized(source["title"])
    base, _, branch = name.partition("(")
    if branch and normalized(branch) not in normalized(source["snippet"]+" "+label):
        return False
    key = normalized(base)
    if GUIDE.search(label) or re.search(r"/(?:blog|posts|search|tag|category)/",url,re.I):
        return False
    if re.search(r"\b(?:history of|what to see|where to stay|everything you need|things to know|tips for|review of|best places)\b",label):
        return False
    if not re.search(r"\b"+re.escape(key)+r"\b", label):
        # A venue may use the local form of its category in the title.
        brand = re.sub(r"^(?:cafe|restaurant|bistro|hotel) ","",key)
        if brand==key or len(brand)<5 or not re.search(r"\b"+re.escape(brand)+r"\b",label):
            return False
    city_key = normalized(city.split(",")[0])
    if not city_key or f" {city_key} " not in f" {normalized(label+' '+source['snippet'])} ":
        return False
    if re.search(r"\b(?:near|around|opposite|close to|nearby|next to) "+re.escape(key)+r"\b",label):
        return False
    if re.search(r"\b(?:vs|versus|and more|other restaurants|nearby restaurants)\b",label):
        return False
    return True


def enrich(row, sources, prefs):
    name = clean(row["title"])
    city = getattr(prefs,"destination","")
    original = sources[row["source_id"]]
    body, kind = section(row["title"], original)
    if direct(name,city,original) and normalized(original["title"])==normalized(name):
        body = original["snippet"]
    food = row["category"] == "food"
    if food and kind=="unbound" and row.get("evidence_kind")=="title" and direct(name,city,original):
        body,kind=original["snippet"],"title"
    if not food and kind=="heading" and not row.get("price_quote") and re.search(r"(?im)^tickets?\s*:",body):
        adults = re.findall(r"(?im)^\s*([€£])\s*(\d+(?:[.,]\d{1,2})?)\s*[-–]\s*adults?\s*$",body)
        if len(adults)==1 and not re.search(r"\b(?:resident|members only|reduced price)\b",body,re.I):
            symbol, amount = adults[0]
            row.update(price_quote=symbol+amount,table_price=True,price_source=original["url"])
    if food and kind in ("heading","title","listing"):
        # A multi-course list is not a range for the whole meal.
        from .outlook import BAND
        for line in body.splitlines():
            if not re.search(r"\b(?:starters?|sides?|desserts?|appetizers?)\b",line,re.I):
                continue
            if not BAND.search(line):
                continue
            if row.get("price_quote") and row["price_quote"] in line:
                row["price_quote"]=None
            for m in BAND.finditer(line):
                if re.match(r"\s*(?:for )?(?:mains?|main courses?|entrées?)\b",line[m.end():],re.I):
                    row["main_course_band"] = m[0]
    scoped = [(original,body)]
    from .establishments import address as listing_address
    address = listing_address(body)
    if address:
        row["venue_address"] = address
    if not food and re.search(r"\b(?:classes|class|workshop|masterclass|guided tour|walking tour)\b",name,re.I):
        provider = re.split(r"\s+[|–—-]\s+",original["title"])
        by = re.search(r"(?i)(?:hosted|operated|provided) by ([^.,|\n]{3,60})",body)
        if row.get("operator_quote") and row["operator_quote"] in body:
            row["listed_by"] = row["operator_quote"]
        elif by and by[1].strip():
            row["listed_by"]=by[1].strip()
        elif len(provider)>1 and not GUIDE.search(normalized(provider[-1])) and normalized(provider[-1])!=normalized(city):
            row["listed_by"]=provider[-1]
        elif re.search(r"\b(?:school|academy|studio)\b",name,re.I):
            row["listed_by"]=name
        elif kind=="title" and row.get("price_quote") and row.get("hours_quote"):
            row["listed_by"]=urlsplit(original["url"]).hostname
            row["provider_unconfirmed"]=True
        else:
            return False
    for source in sources.values():
        if source is original or not direct(name,city,source):
            continue
        # No cross-branch merges without matching branch evidence.
        if (address and normalized(address) not in normalized(source["snippet"])) or (food and not address):
            continue
        if food and not (normalized(source["title"].split(" | ")[0])==normalized(name)
                         and not re.search(r"\b(branches|locations|chain|branches)\b",source["snippet"],re.I)):
            continue
        if re.search(r"\b(?:branch|locations|branches)\b",body,re.I):
            continue
        scoped.append((source,source["snippet"]))
    if food:
        text = " ".join(t for _,t in scoped)
        if not row["price_quote"]:
            for src,quote in scoped:
                if len(quote.split("###"))>2:
                    continue
                menu = re.search(r"(?i)\b(?:set menu|prix fixe|average spend|meal price)\s*:?\s*([€£]\s*\d+(?:[.,]\d{1,2})?\s*per person)\b",quote)
                if menu:
                    row.update(price_quote=menu[1],price_source=src["url"])
                    break
        premium = PREMIUM.search(normalized(text)) or re.search(r"[€£$]{3,}",text)
        if ("_rank" not in row and getattr(prefs,"style_for",lambda _:None)(Category.FOOD)=="budget-conscious"
                and premium and not row["matched_requests"]):
            return False
        row["value_signal"] = bool(VALUE.search(normalized(text)))
    else:
        options = []
        for source, text in scoped:
            if normalized(source["title"]) == normalized(name) and direct(name,city,source):
                admission = re.search(r"(?im)^\| Adult ticket \| ([€£]\d+(?:[.,]\d+)?) \|",text)
                if admission and not row["price_quote"]:
                    row.update(price_quote=admission[1],table_price=True,price_source=source["url"])
            for m in DURATION.finditer(text):
                scale = 60 if m[3].lower().startswith("h") else 1
                low, high = [round(float(x)*scale) for x in (m[1],m[2] or m[1])]
                if not 5 <= low <= high <= 780:
                    continue
                rank = 0 if "official" in normalized(source["title"]) else 1 if "tour" in normalized(name) else 2
                options.append((rank,low,high,m[0],source["url"]))
        if options:
            best = min(v[0] for v in options)
            pool = sorted(v for v in options if v[0]==best)
            _,low,high,quote,url = pool[len(pool)//2]
            row.update(stated_minutes=(low+high)//2, duration_quote=quote, duration_source=url)
    if kind=="heading" and not food and not row.get("matched_requests"):
        # A child heading on a single-venue page cannot establish a second place.
        main = re.search(r"(?m)^# ([^\n]+)", original["snippet"])
        if main and normalized(main[1])!=normalized(name) and direct(main[1],city,original) and (
                not row.get("topic") or normalized(main[1]) in normalized(name)):
            return False
    row["venue_url"] = None
    row["link_status"] = "No confirmed venue page"
    return True


def verify(rows, sources, city, deadline, fetch=None, *, targets=()):
    """Only known HTTPS targets. A successful response also needs page identity."""
    from html import unescape
    from time import monotonic
    from subprocess import TimeoutExpired
    from urllib.parse import urljoin
    from ..adapters.link_availability import fetch_status
    get_page = fetch_status if fetch is True else fetch
    cache = {}
    def read(url):
        if url not in cache:
            timeout = min(4, deadline-monotonic())
            if not fetch or timeout <= .2 or len(cache)>=12:
                return None, None
            try:
                cache[url] = get_page(url,timeout,page=True)
            except (TimeoutExpired,ValueError,OSError,TimeoutError):
                cache[url] = (None,None)
        return cache[url]

    # Check the most reused original pages first. No recursive crawling.
    from collections import Counter
    citations = Counter(validated_url(r.get("source_url")) for r in rows)
    anchors = {}
    if fetch and sources:
        for url,_ in citations.most_common(3):
            if not url or not any(src["url"]==url for src in sources.values()):
                continue
            status, html = read(url)
            if status not in (200,206) or not html:
                continue
            for href, label in re.findall(r"""<a\b[^>]{0,600}?\bhref=["']([^"']+)["'][^>]*>(.{1,300}?)</a>""",html,re.S|re.I):
                target = validated_url(urljoin(url,unescape(href)))
                key = normalized(unescape(re.sub(r"<[^>]*>"," ",label)))
                if key and target and urlsplit(target).hostname != urlsplit(url).hostname:
                    anchors.setdefault((url,key),set()).add(target)
    for row in rows:
        if row.get("venue_url"):
            continue
        name = clean(row["title"])
        candidates = [(True, True, u) for u in targets if validated_url(u)]
        for href in sorted(anchors.get((row.get("source_url"),normalized(name)),())):
            candidates.append((True, True, href))
        for src in sources.values():
            # A guide may cite an establishment by name. Only use its outbound
            # target as a lead. Confirmation still requires the fetched page.
            for anchor, href in re.findall(r"\[([^\]\n]{2,120})\]\((https://[^\s)]+)\)", src["snippet"]):
                if normalized(anchor)==normalized(name) and validated_url(href):
                    candidates.append((True, True, href))
            if not direct(name,city,src):
                continue
            u = validated_url(src["url"])
            domain = urlsplit(u).hostname.split(".")
            brand = "".join(re.sub(r"^(?:cafe|restaurant|bistro|hotel) (?:t )?","",normalized(name)).split())
            owned = "official website" in normalized(src["title"]) or any(
                brand == part.replace("-","") for part in domain)
            path = urlsplit(u).path.strip("/")
            candidates.append((not owned, bool(path and not re.fullmatch("[a-z]{2}",path)), u))
        for other,_,url in sorted(candidates):
            original = url
            row["link_status"] = "Page not checked"
            for depth in range(2):
                if not fetch:
                    break
                code, body = read(url)
                if code in (301,302,303,307,308) and not depth and body:
                    url = validated_url(urljoin(url,body))
                    if url:
                        continue
                    break
                if code in (404,410):
                    row.setdefault("broken_urls",[]).append(original)
                    row["link_status"]="Page removed"
                    break
                if code in (401,403,405,429):
                    row["link_status"]="Site restricted automated checks"
                    break
                if code not in (200,206) or not body:
                    row["link_status"]="Page unavailable for verification"
                    break
                titles = re.findall(r"<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>",body,re.I|re.S)
                title = unescape(re.sub("<[^>]+>"," "," ".join(titles)))
                visible = unescape(re.sub("<[^>]+>"," ",re.sub(r"<(script|style)\b.*?</\1>"," ",body,flags=re.I|re.S)))
                if re.search(r"^(?:error )?404\b|\b(not found|page removed|access denied|just a moment)\b",title,re.I):
                    row["link_status"] = "Page identity unconfirmed"
                    break
                row["link_status"] = "Page identity unconfirmed"
                if direct(name,city,dict(url=url,title=title,snippet=visible)):
                    label = "Venue page"
                    if not other and "official" in normalized(title) and urlsplit(original).hostname==urlsplit(url).hostname:
                        label = "Official website"
                        path = normalized(urlsplit(url).path)
                        for keyword, action in (("menu","View menu"),("tickets","Book tickets"),("reservations","Make a reservation")):
                            if keyword in path.split():
                                label=action
                    row.update(venue_url=url,link_label=label,link_status="Page and venue name checked")
                break
            if row.get("venue_url"):
                break
    return len(cache)
