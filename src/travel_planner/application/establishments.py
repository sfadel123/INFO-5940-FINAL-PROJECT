"""Match names across evidence, but keep each claim on its own listing."""
import re
from urllib.parse import urlsplit

from .research import normalized, section, supported_heading
from .venue_quality import direct, specific

TYPE = re.compile(r"\b(?:restaurant|restoran|konoba|pizzeria|pizzéria|osteria|ristorante|trattoria|caff[eè]|caf[eé]|bistro|bistrot|brasserie|taverna|cantina|bakery|forno|gelateria|ćevabdžinica|bar|kitchen|eatery)\b", re.I)
ADDRESS = re.compile(r"(?im)^\s*[*•-]?\s*(?:address|location|adresse|adresa|indirizzo|direcci[oó]n)\s*:\s*([^\n|]{4,115})")
PRICE = re.compile(r"[€£$]\s?\d|\d\s?(?:€|EUR|£|USD)",re.I)
WORD = r"[A-ZÀ-ÖØ-ÞĀ-Ž][\w'’.-]*"
SIGNAL = re.compile(r"\d{1,2}[:.]\d\d|\b(?:menu|jelovnik|lunch|dinner|opening hours|reservations|takeaway|serves|dining|counter service)\b",re.I)


def address(body):
    match = ADDRESS.search(body)
    if not match:
        return ""
    # Search fragments can splice a different record into an address line.
    # Neither a truncated line nor multiple branches can identify one branch.
    line = match[1].strip()
    if len(line) >= 115 or re.search(r"\.{3}|…|\s/\s",line) or len(ADDRESS.findall(body)) != 1:
        return ""
    return line


def brand_names(text):
    # Preserve spelling and stop the span at the first non-name word.
    for m in TYPE.finditer(text):
        if not m[0][0].isupper() or len(m[0])<4:
            continue
        tail = re.match(r"\s+("+WORD+r"(?: +"+WORD+r"){0,3})",text[m.end():])
        if tail and not re.search(r'\b(?:prices?|costs?)\b',tail[1],re.I):
            yield (m[0]+" "+tail[1]).rstrip(".'’")


def listings(key, source, city):
    """Nominate leads only. All paths still pass the same validation."""
    if not key.startswith('meal-'):
        return
    title, body = source['title'], source['snippet']
    for part in re.split(r"\s+[|–—-]\s+",title):
        part = part.strip()
        if TYPE.search(part) and direct(part,city,source):
            yield dict(source_id=key,venue=part)
    for name in dict.fromkeys(brand_names(body)):
        yield dict(source_id=key, venue=name)
    for line in body.splitlines():
        if line.startswith('|') and PRICE.search(line):
            label = line.split('|')[1].strip()
            if len(label.split()) >= 2 and all(x[:1].isupper() for x in label.split()):
                yield dict(source_id=key,venue=label)
        if line.startswith('#'):
            name=line.strip('# *')
            if address(section(name,source)[0]):
                yield dict(source_id=key,venue=name)


def associate(entries,sources):
    """A nomination is a name hypothesis, never a license to copy claims."""
    seen=set()
    for entry in entries:
        yield entry
        key=entry.get('source_id')
        name=entry.get('venue')
        if not isinstance(key,str) or key not in sources or not isinstance(name,str) or not 2<=len(name)<=120:
            continue
        meal=key.startswith('meal-')
        if (meal,name.casefold()) in seen:
            continue
        seen.add((meal,name.casefold()))
        pattern=re.compile(r"(?<!\w)"+re.escape(name)+r"(?!\w)",re.I)
        for other,s in sources.items():
            if other!=key and other.startswith('meal-')==meal and pattern.search(s['title']+'\n'+s['snippet']):
                yield dict(source_id=other,venue=name)


def identify(name, source, city, body, kind, entry, sources, *, nominated=False):
    """Return an independently supported restaurant identity or no candidate."""
    # A priced line item is a claim, never the identity of its seller.
    if PRICE.search(name) or re.search(r"[:|]\s*(?:\d|[€£$])", name):
        return None
    if not specific(name,city,body,True):
        return None
    label=normalized(name)
    # A page subtitle is not another venue. Directory headings and independently
    # identified branches keep their own evidence even on a shared URL.
    lead = re.split(r"\s+[|–—-]\s+|,\s+", source["title"])[0]
    subject = normalized(lead)
    if kind in ("title","mention","unbound") and not address(body):
        # Page furniture after a separator is not the subject of a direct listing.
        if TYPE.search(lead) and label not in subject and label in normalized(source["title"]) and not (
                kind == "mention" and label in normalized(body)):
            return None
    tokens=name.split()
    typed=TYPE.search(name)
    if not label or not any(c.isalpha() for c in name):
        return None
    brand = [w for w in tokens if not TYPE.fullmatch(w.strip("()"))]
    if typed and (not brand or all(SIGNAL.fullmatch(w.strip(".,:")) for w in brand)):
        return None
    if typed and (not typed[0][0].isupper() or not any(w[:1].isupper() or not w.isascii() for w in brand)):
        typed=None
    if typed and not (name.startswith(typed[0]) or name.endswith(typed[0])
                      or all(w[:1].isupper() or len(w)<=2 for w in tokens)):
        typed=None
    # A locality subheading on a dedicated page doesn't end the venue's record.
    if nominated and subject == label and kind == "heading":
        lines = source["snippet"].strip().splitlines()
        if (len(lines) >= 3 and normalized(lines[0].lstrip("# ")) == label
                and lines[1].startswith("## ") and normalized(lines[1][3:]) == normalized(city.split(",")[0])):
            paragraph = lines[2].strip()
            if (not paragraph.startswith(("#","|","*","-")) and
                    f" {label} " in f" {normalized(paragraph)} " and SIGNAL.search(paragraph)):
                return "\n".join(lines[:3]),kind
    venue_page=direct(name,city,source)
    if re.search(r"\s+[|–—-]\s+", name) and any(
            TYPE.search(part) and direct(part,city,source)
            for part in re.split(r"\s+[|–—-]\s+", name)):
        return None
    # A named dining listing corroborated by a second publisher need not
    # contain an English business suffix. Keep only its own scoped evidence.
    if nominated and kind in ("listing","heading","title") and (address(body) or SIGNAL.search(body)):
        host = urlsplit(source["url"]).hostname
        for ref, other in sources.items():
            if not ref.startswith("meal-") or urlsplit(other["url"]).hostname == host:
                continue
            other_body, other_kind = section(name, other)
            if other_kind in ("listing","heading","title") and (address(other_body) or SIGNAL.search(other_body)):
                return body,kind
    if nominated and kind == "heading":
        # Scoped menu evidence can identify a restaurant without a suffix or address.
        from ..adapters.sources import source_excerpt
        prose = body.partition("\n")[2]
        cited = source_excerpt(entry.get("detail_quote"),prose)
        if cited and (SIGNAL.search(prose) or PRICE.search(prose)) and (
                f" {label} " in f" {normalized(prose)} " or
                (PRICE.search(prose) and SIGNAL.search(prose) and TYPE.search(cited))):
            return body,kind
        if not supported_heading(name,body,source):
            return None
    if kind == 'title' and TYPE.search(source['title']) and SIGNAL.search(body) and (
            normalized(source['title']) == label+' restaurant'):
        return body,kind
    if venue_page and kind in ('unbound','mention') and typed and (label in subject or not TYPE.search(lead)):
        body,kind=source['snippet'],'title'
    if typed and kind in ("mention","unbound") and re.search(
            r"(?im)^#+ +"+re.escape(name)+r" +[-–—|] +",source["snippet"]):
        # An editorial subtitle is not part of the establishment name.
        # Confirm the name independently and retain no menu claims.
        host=urlsplit(source["url"]).hostname
        if any(k.startswith("meal-") and urlsplit(s["url"]).hostname != host
               and re.search(r"(?<!\w)"+re.escape(name)+r"(?!\w)",s["snippet"],re.I)
               for k,s in sources.items()):
            return name,"mention"
    if not body:
        return None
    # Never let a price next to a separate sentence stand in for this venue.
    if kind=='mention':
        span=next((part for part in re.split(r"(?<=[.!?])\s+|\[\.\.\.\]",body)
                   if name.casefold() in part.casefold()),'')
        if not span or not ((typed or address(span) or (len(tokens)>=2 and all(w.istitle() for w in tokens) and TYPE.search(span)))
                            and (SIGNAL.search(span) or PRICE.search(span))):
            return None
        if len(list(brand_names(span)))>1:
            return None
        return span,kind
    if kind in ('listing','heading') and address(body) and not venue_page and not typed:
        if len(tokens)<2 or not all(w[:1].isupper() or len(w)<=2 for w in tokens):
            return None
    if kind=='row' and entry.get('meal_prices'):
        return body,kind
    if kind=='row' and not (typed and PRICE.search(body)):
        return None
    if kind=='heading' and typed and len(tokens)>2 and len(body.splitlines())>1 and any(
            line.strip() and line.strip()!=name and name.startswith(line.strip()+' ') for line in body.splitlines()[1:]):
        return None
    if kind=='heading' and 2<=len(tokens)<=4 and all(w.istitle() for w in tokens) and re.fullmatch(
            r"(?:restaurant|bistro|café)\s+menu",body.partition('\n')[2].strip(),re.I):
        return body,kind
    if typed and venue_page and kind=="heading" and normalized(source["title"].split("|")[0])==label:
        return body,kind
    if address(body) and (PRICE.search(body) or SIGNAL.search(body) or typed):
        return body,kind
    if typed and kind in ('heading','listing','title','row','mention') and (
            SIGNAL.search(body) or PRICE.search(body) or TYPE.search(body.replace(name,''))):
        return body,kind
    if venue_page and (len(PRICE.findall(body))>=2 or SIGNAL.search(body)):
        host=urlsplit(source['url']).hostname or ''
        if typed or (len(tokens)>=2 and normalized(name).replace(' ','') in host.replace('-','')) or (
                kind=='title' and re.search(r'\d\d:\d\d',body) and PRICE.search(body)):
            return body,kind
    return None


def selection_sources(sources):
    seen=set()
    for key,src in sources.items():
        body=src['snippet']
        fingerprint=(' '.join(body.casefold().split()),src['title'] if len(body)<350 or not key.startswith('meal-') else '')
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        if key.startswith('meal-') and re.search(r'\b(?:prices|budget|costs?|expensive)\b',src['title'],re.I):
            if not (list(brand_names(body)) or ADDRESS.search(body) or re.search(
                    r'\b[A-Z]\w+ [A-Z]\w+ (?:is|serves|offers)\b',body,re.M)):
                continue
        yield key,src


def menu_terms(zone):
    # Provider-facing vocabulary keyed to the confirmed destination, never a venue.
    return {
        "Europe/Zagreb":"restorani konoba jelovnik cijene marenda",
        "Europe/Rome":"ristorante trattoria menù prezzi pranzo",
        "Europe/Amsterdam":"eetcafé menukaart prijzen lunch",
        "Europe/Paris":"restaurant carte prix menu déjeuner",
        "Europe/Madrid":"restaurante carta precios menú del día",
        "Europe/Lisbon":"restaurante ementa preços almoço",
    }.get(zone, "local restaurants menu prices address")


def meal_gaps(prefs, rows):
    from datetime import timedelta
    from ..contracts import Category
    gaps=[]
    if prefs.budgets.get(Category.FOOD)==0:
        return gaps
    for n in range((prefs.end-prefs.start).days+1):
        day=str(prefs.start+timedelta(days=n))
        stops=[a for a in rows if a['starts_at'][:10]==day]
        covered={a['slot'].lower() for a in stops}
        covered.update(m for a in stops for m in a.get('replaces',[]))
        from .timing import day_bounds, MEAL_WINDOWS
        first,last=day_bounds(prefs.start+timedelta(days=n),prefs.start,prefs.end,
                              prefs.arrival_time,prefs.departure_time)
        for meal,(start,end,duration) in MEAL_WINDOWS.items():
            if meal not in covered and min(end,last)-max(start,first)>=duration:
                gaps.append(dict(day=day,period=meal))
    return gaps
