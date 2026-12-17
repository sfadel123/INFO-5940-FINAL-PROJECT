"""Build a local-time schedule from cited activities and restaurants."""
import re
import unicodedata
from datetime import datetime, time, timedelta
from decimal import Decimal
from uuid import uuid4
from zoneinfo import ZoneInfo

from ..adapters.sources import source_excerpt
from ..contracts import AttractionMode, Category, Evidence, ScheduledItem
from ..currency.offers import applicable, exact, offers, price_record
from ..currency.costs import Basis, display_cents, party_price, standard_admission, usd_per_unit
from ..validation.schedule import closed_on, visit_slot
from .establishments import ADDRESS, associate, identify, listings
from .venue_quality import bullets, clean, specific, enrich as assess_venue
from .research import admissible, lesson_key, listing_hours, listing_names, normalized, section, theme
from .availability import mark
from .experience import coverage
from .timing import day_bounds, enrich, options, typical_minutes
from .estimates import rank_candidates, price_band
from . import venue_record
from .admission import baseline_match, independent_venue_evidence, venue_key


def words(text):
    plain = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", "ignore").decode()
    return {word[:-2] if word.endswith("sses") else word[:-1] if word.endswith("s") and not word.endswith("ss") else word
            for word in re.findall(r"[a-z0-9]+", plain)
            if word not in {"a", "an", "the", "and", "to", "take", "do", "go", "on", "visit", "see", "in"}}


def matches(request, text):
    def canonical(value):
        return re.sub(r"\b(?:northern lights|aurora borealis)\b", "aurora", value, flags=re.I)
    terms = words(canonical(request))
    return bool(terms) and terms <= words(canonical(text))


def price_for(quote, food):
    if not quote:
        return None
    if not food and (adult := re.fullmatch(
        r"Adults?(?: tickets?)?[: ]+\s*([£€])(\d{1,5}(?:[.,]\d{1,2})?)(?:;\s*(?:Children|Family)\b[^;]*)*", quote, re.I
    )):
        return Decimal(adult[2].replace(",", ".")), {"£":"GBP", "€":"EUR"}[adult[1]], Basis.PERSON
    if not food and (standard := standard_admission(quote)):
        return standard
    if re.fullmatch(r"free (?:entry|admission)\.?", quote, re.I) and not food:
        return Decimal(0), "USD", Basis.PERSON
    return exact(quote,food)


_CLOSED = re.compile(
    r"\b(?:(?:permanently|temporarily|now|indefinitely) closed|closed (?:permanently|indefinitely|for good|for renovation[s]?)|"
    r"has closed|no longer (?:open|operating)|ferm[ée]e? (?:définitivement|temporairement))\b", re.I)


def unavailable(name, sources):
    """Check the named listing, without rejecting other venues in the same guide."""
    if _CLOSED.search(name):
        return True
    for source in sources.values():
        for line in (source["title"] + "\n" + source["snippet"]).splitlines():
            if not _CLOSED.search(line):
                continue
            for part in re.split(r";|(?<=[.!?])\s+", line):
                if _CLOSED.search(part) and re.search(rf"(?<!\w){re.escape(name)}(?!\w)", part, re.I):
                    return True
        if name.casefold() == source["title"].casefold() and _CLOSED.search(source["snippet"]):
            return True
        for block in re.split(r"(?m)^#{1,4} +", source["snippet"])[1:]:
            heading, _, body = block.partition("\n")
            if name.casefold() in heading.casefold() and _CLOSED.search(body[:180]):
                return True
    return False


def table_listings(key, snippet):
    columns = []
    for line in snippet.splitlines():
        line = line.removesuffix("[...]").strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [v.strip() for v in line[1:-1].split("|")]
        if cells[0].lower() in {"site", "sight", "museum", "attraction", "name", "venue", "restaurant"}:
            columns = [v.lower() for v in cells]
            continue
        if len(cells) != len(columns) or not re.search(r"[^\W\d_]", cells[0]):
            continue
        row = dict(zip(columns, cells))
        if key.startswith("meal-"):
            lunch = row.get("average price per person (lunch)")
            dinner = row.get("average price per person (dinner)")
            if lunch and dinner and all(re.fullmatch(r"€\d{1,4}", price) for price in (lunch, dinner)):
                yield dict(source_id=key, venue=cells[0], meal_prices={13: lunch, 19: dinner})
                continue
            if not re.search(r"restaurant|bistro|brasserie|pizzeria", row.get("type", ""), re.I):
                continue
        elif "closed" not in row and "adult ticket" not in row:
            continue
        closed = row.get("closed", "")
        if not re.fullmatch(r"(?:mon|tue|wed|thu|fri|sat|sun)[a-z]*", closed, re.I):
            closed = None
        price = row.get("adult ticket") or row.get("price") or row.get("full-price ticket")
        if row.get("price (eea)") == row.get("price (non-eea)"):
            price = price or row.get("price (eea)")
        venue = re.sub(r"\s*\(combined ticket\)$", "", cells[0], flags=re.I)
        yield dict(source_id=key, venue=venue, closed=closed, table=True,
                   hours_quote=row.get("opening hours") or row.get("hours"), price_quote=price)


def direct_listings(sources, requests):
    """Prefer primary listings over incidental mentions in recommendations."""
    for key, source in sources.items():
        title, snippet = source["title"], source["snippet"]
        yield from table_listings(key, snippet)
        yield from bullets(key, source)
        yield from listing_names(key, source)
        if key.startswith("culture-"):
            if "Adult price" in snippet and "Closed" in snippet:
                for row in snippet.splitlines():
                    fields = [f.strip() for f in row.split("|")]
                    if len(fields) >= 6 and re.fullmatch(r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)days?", fields[3]):
                        yield dict(source_id=key, venue=fields[1], price_quote=fields[4], table=True, closed=fields[3])
        if key.startswith("meal-"):
            for block in re.split(r"(?m)^#{2,3} +(?:\d+\. +)?", snippet)[1:]:
                name, _, body = block.partition("\n")
                if not re.search(r"\b(?:bistro|restaurant|brasserie|café|cuisine|menu)\b", body, re.I):
                    continue
                if re.search(r"\b(?:arrondissement|favorites|best|top|where|guide|map|tips|classic paris)\b|[:?]", name, re.I):
                    continue
                hours = re.search(r"(?im)^([^\n]*\d\d:\d\d[^\n]*\d\d:\d\d[^\n]*)$", body)
                price = re.search(r"(?i)€\d+[-–]€?\d+(?: (?:a|per) person)?|€\d+ (?:a|per) person", body)
                yield dict(source_id=key, venue=name.strip(), hours_quote=hours[1] if hours else None,
                           price_quote=price[0] if price else None)
            continue
        for request in requests:
            if not matches(request, title):
                continue
            title_name = title.split(" |")[0].strip()
            if key.startswith("request-") and matches(request,title_name):
                body, kind = section(title_name, source)
                if kind == "heading" and re.search(r"this tour is operated by",body,re.I):
                    yield dict(source_id=key,venue=title_name)
            # A class page can list several sessions. Keep the price, time and weekday together.
            session = re.search(
                r"(?im)^## ([^\n]+)\n(€\d+ per person)\s+"
                r"(\d{1,2}(?::\d\d)? [ap]m to \d{1,2}(?::\d\d)? [ap]m\s+"
                r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[^\n]*)", snippet)
            if session and matches(request, title.split(" - ")[0]) and "class" in request.lower():
                yield dict(source_id=key, venue=session[1], hours_quote=session[3], price_quote=session[2])
            elif re.search(r"\b(?:classes|class|workshop|tour)\b", title, re.I):
                heading = re.search(r"(?m)^### ([^\n]+)\s+Price: ([^\n]+)", snippet)
                if heading and matches(request, heading[1]):
                    availability = re.search(r"(?im)^Availability: [^\n]+", snippet)
                    yield dict(source_id=key, venue=heading[1], price_quote=heading[2],
                               hours_quote=availability[0] if availability else None)
            elif re.search(r"\b(?:museum|gallery|musée|cathedral|palace|monument)\b", title, re.I):
                literal = re.search(rf"(?<!\w){re.escape(request)}(?: Museum)?(?!\w)", title, re.I)
                if literal and literal[0].casefold() in snippet.casefold():
                    yield dict(source_id=key, venue=literal[0])


def candidates_from(entries, sources, baseline, preferences, requests, *, discovery=False, verify_headings=False, nominated_only=False, decisions=None):
    candidates = []
    fields = ("source_id", "venue", "price_quote", "hours_quote", "detail_quote",
              "operator_quote", "same_as", "local_alias", "estimate_minutes", "fit_interest", "public_address", "meal_quote", "meal_period")
    city = getattr(preferences, "destination", "")
    nominations = [{k:e.get(k) for k in fields} for e in entries if isinstance(e,dict)]
    if nominated_only:
        # Automatic extraction can corroborate an exact nomination but cannot add a venue.
        evidence = {(v["source_id"], normalized(v["venue"])):v for v in direct_listings(sources,requests)}
        entries, ranks = [], {}
        for index,v in enumerate(nominations):
            if decisions is not None:
                decisions.append(dict(index=index,meal=str(v["source_id"]).startswith("meal-"),evidence="invalid_reference"))
                v["_decision"] = decisions[-1]
            if isinstance(v["venue"],str) and v["source_id"] in sources:
                key = normalized(v["venue"])
                ranks.setdefault(key,len(ranks))
                if decisions is not None:
                    v["_decision"]["rank"]=ranks[key]
                facts = evidence.get((v["source_id"],key),{})
                entries.append({**facts, **{k:x for k,x in v.items() if x is not None}})
    else:
        entries = [*direct_listings(sources, requests), *nominations]
        entries.extend(e for k, src in sources.items() for e in listings(k, src, city))
    for entry in associate(entries, sources):
        decision = entry.get("_decision",{}) if isinstance(entry,dict) else {}
        if not isinstance(entry, dict):
            decision["evidence"] = "invalid_nomination"
            continue
        key, name = entry.get("source_id"), entry.get("venue")
        if not isinstance(key, str) or key not in sources or not isinstance(name, str):
            decision["evidence"] = "source_reference"
            continue
        source = sources[key]
        name = re.sub(r"\s*\(combined ticket\)$", "", " ".join(name.split()), flags=re.I)
        name = re.sub(r"^For [^,]{3,55}, (?:the )?(?=[A-Z])", "", name)
        if re.match(r"^(?:near|around|close to|go to|eat at|dine at|try)\s", name, re.I):
            decision["evidence"] = "name_fragment"
            continue
        if not key.startswith("meal-") and re.search(
                r"\b(?:restaurants|cafés|where to eat|cheap eats)\b", source["title"], re.I) and not any(
                matches(request, name) for request in requests):
            decision["evidence"] = "source_category"
            continue
        if not 2 <= len(name) <= 120 or not venue_key(name):
            decision["evidence"] = "invalid_name"
            continue
        if re.search(r"\b(?:planning your visit|at a glance|attractions|key takeaways|frequently asked|contents|tips|best|overview|itinerary|introduction|recommendations|options|opening days|local favorites|quick answer|our picks|where to|what to|how to|costs?|pricing|prices?|travel guide|visitor guide|price list|admission fees|things to|price range|neighborhoods|reservations)\b|^#|https?:", name, re.I):
            decision["evidence"] = "editorial_label"
            continue
        if re.search(r"^(?:total|subtotal)\b", name, re.I) or unavailable(name, sources) or re.search(r"^\d+[.)]\s|\b(?:table of contents|book now|opening hours)\b", name, re.I):
            decision["evidence"] = "unavailable_or_navigation"
            continue
        if re.match(r"^(?:\d+\s+\D|(?:rue|boulevard|avenue|place|street|road|best|top)\s+)", name, re.I):
            decision["evidence"] = "address_like"
            continue
        snippet = " ".join(source["snippet"].split())
        if not nominated_only and re.search(r"\b(?:for kids|for families and kids|for children)\b", name, re.I) and not re.search(
                r"\b(?:kids|children|family|families)\b", " ".join(preferences.interests + tuple(requests)), re.I):
            decision["evidence"] = "audience"
            continue
        if not nominated_only and re.search(r"-t\d+(?:[/?]|$)", source["url"]) and name.casefold() not in source["title"].casefold():
            decision["evidence"] = "booking_reference"
            continue
        if not re.search(rf"(?<!\w){re.escape(name)}(?!\w)", source["title"] + "\n" + snippet, re.I):
            decision["evidence"] = "missing_name_in_source"
            continue
        food = key.startswith("meal-")
        if not food and re.search(r"\b(?:museums|galleries|tours|parks) (?:in|and|included|near|around)\b", name, re.I):
            decision["evidence"] = "aggregate_title"
            continue
        if not food and re.match(r"^(?:caf[eé]|restaurant|bistrot?|brasserie)\s", name, re.I) and not any(
                matches(request, name) for request in requests):
            decision["evidence"] = "category_conflict"
            continue
        if food and re.search(r"\b(?:guide|restaurants|bistros|cafés|brasseries|where to eat|top \d+|menus|cost of|tips|tripadvisor)\b|^the \d+$", name, re.I):
            decision["evidence"] = "guide_heading"
            continue
        if not nominated_only and food and name.casefold() not in source["title"].casefold() and re.search(
            rf"\b(?:in|around|near|along|on)\s+{re.escape(name)}(?:\s*\(|[.,]|$)", snippet, re.I
        ):
            decision["evidence"] = "area_reference"
            continue
        local_text, kind = section(name, source)
        if nominated_only and not food and kind in ("unbound","mention"):
            # A venue can be the subject of a dedicated visitor page even
            # when the excerpt contains mostly navigation. Bind only its title.
            city_name = normalized(city.partition(",")[0])
            for heading in (source["title"],local_text.lstrip("# ")):
                subject = normalized(re.split(r"[:|–—]",heading,1)[0])
                if (city_name and subject in (normalized(name), normalized(name)+" "+city_name)
                        and city_name in normalized(source["title"])
                        and normalized(source["title"]).startswith(normalized(name)+" ")
                        and normalized(name) in normalized(source["snippet"])):
                    local_text, kind = heading, "title"
                    break
        if verify_headings and kind == "heading" and not (food and nominated_only):
            from .research import supported_heading
            if not supported_heading(name, local_text, source):
                decision["evidence"] = "heading_without_support"
                continue
        if food:
            evidence = identify(name, source, city, local_text, kind, entry, sources, nominated=nominated_only)
            if not evidence:
                decision["evidence"] = "dining_identity"
                continue
            local_text, kind = evidence
            # Dense directory bullets are leads. Require a separately supported
            # listing to schedule, using only that listing's own facts.
            if not discovery and kind == "listing" and len(ADDRESS.findall(source["snippet"])) > 1 and not (
                    nominated_only and len(ADDRESS.findall(local_text)) == 1 and normalized(name) in normalized(local_text)):
                decision["evidence"] = "multi_listing"
                continue
        if not nominated_only and food and kind == "heading" and re.search(r"neighbou?rhood|by area|districts?",source["title"],re.I):
            # Area guides often put the restaurant on its own line below a district.
            lines = [line.strip() for line in local_text.splitlines() if line.strip()]
            if len(lines)>2 and re.fullmatch(r"[\w’'& -]{3,60}",lines[1]) and re.search(r"(?im)^address:",local_text):
                decision["evidence"] = "district_heading"
                continue
        if " & " in name and "class" not in name.lower() and not entry.get("table") and kind=="mention":
            decision["evidence"] = "combined_mention"
            continue
        if re.search(r"\bpass\b.*\bincluded\b",name,re.I):
            decision["evidence"] = "pass_reference"
            continue
        if (entry.get("table") and kind != "row") or (not food and kind == "row" and not (entry.get("table") or entry.get("meal_prices"))):
            decision["evidence"] = "table_scope"
            continue
        if not specific(name, getattr(preferences,"destination",""), local_text, food):
            decision["evidence"] = "identity_specificity"
            continue
        # Explicit operator attribution is stronger than a price or an opening time.
        attributed = (nominated_only and kind in ("session","title","heading","listing")
                      and re.search(r"(?i)\b(?:operated|provided|hosted) by [^.,|\n]{3,65}",local_text))
        operator = source_excerpt(entry.get("operator_quote"),local_text) if nominated_only else None
        if not operator or len(operator)<3 or kind not in ("title","session","listing","heading"):
            operator = None
        # A dedicated, named listing with a scoped supporting quote need not use
        # English attraction vocabulary. Never use this to infer session terms.
        scoped = source_excerpt(entry.get("detail_quote"),local_text) if nominated_only else None
        dedicated = (nominated_only and kind in ("title","heading","listing")
                     and normalized(source["title"].split(" | ")[0]) == normalized(name)
                     and normalized(name) in normalized(local_text)
                     and normalized(name) != normalized(city) and not lesson_key(name)
                     and scoped and normalized(scoped).replace(normalized(name),"").strip())
        if not food and not dedicated and not admissible(name, local_text, kind, food, city, attributed=bool(attributed or operator)):
            decision["evidence"] = "offering_evidence"
            continue
        snippet = " ".join(local_text.split())
        overlap = baseline_match(name, source, baseline)
        local = None if overlap else independent_venue_evidence(name, snippet)
        if not food and preferences.mode is AttractionMode.HIDDEN_GEMS and not overlap and not local:
            decision["evidence"] = "hidden_gems_locality"
            continue
        own_page = kind in ("title", "heading")
        hours = source_excerpt(entry.get("hours_quote"), snippet)
        quote = source_excerpt(entry.get("price_quote"), snippet)
        short = entry.get("price_quote")
        if food and isinstance(short, str) and re.fullmatch(r"€\d+[-–]€?\d+", short) and short in snippet:
            quote = short
        # Recover missing quotes only within the same listing.
        if own_page:
            # A weekly closure and the service windows often occupy adjacent sentences.
            service = re.search(
                r"(?i)(?:\b(?:it is )?closed [^.]{2,48}\.\s+)?"
                r"\b(?:service runs|opening hours(?: are)?|open)\s*:?\s+[^.]{0,100}?"
                r"\d{1,2}:\d\d\s*(?:to|[-–])\s*\d{1,2}:\d\d"
                r"(?:,\s*(?:dinner\s+)?\d{1,2}:\d\d\s*(?:to|[-–])\s*\d{1,2}:\d\d)?"
                r"(?:\s+from\s+[^.]{2,36})?", snippet)
            if service and (not hours or hours in service[0] or not re.search(r"\d", hours)):
                hours = source_excerpt(service[0], snippet) or hours
            for sentence in re.split(r"(?<=[.!?])\s+|\s+\|\s+", snippet):
                if not quote and price_for(sentence, food):
                    quote = source_excerpt(sentence, snippet)
                if not hours and re.search(r"\b(?:daily|open|closed|hours)\b", sentence, re.I):
                    hours = source_excerpt(sentence, snippet)
        if own_page and not food:
            adults = re.search(r"(?i)\bAdults?(?: tickets?)?[: ]+\s*[£€]\d{1,5}(?:[.,]\d{1,2})?(?=;|\s*$)", snippet)
            if not quote and adults and not re.search(r"(?i)discount|from |residents|members|concession", snippet):
                quote = adults[0]
            from .venue_quality import direct
            if (not quote and direct(name, city, source)
                    and re.search(r"(?i)\bofficial (?:site|website)\b", source["title"])
                    and re.search(r"(?im)^\s*(?:standard|general) admission(?: is|:)? free\.?\s*$", snippet)
                    and not re.search(r"(?i)tour|special exhibition|workshop|ticketed", name)):
                quote = "Free admission"
        hours = listing_hours(local_text, hours)
        if (not quote or kind == "session") and kind != "mention":
            explicit = re.search(r"(?i)(?:price:\s*)?((?:[€£]|USD\s*)?\d+(?:[.,]\d+)?(?:\s*[€£])?\s*(?:/|per )\s*(?:person|adult|guest|party))\b", snippet)
            if (explicit and price_for(explicit[1], food)
                    and not re.search(r"(?:from|starting at|[-–])\s*$", snippet[:explicit.start()], re.I)):
                quote = explicit[1]
            elif food:
                band = re.search(r"€\d+[–-]€?\d+\s*(?:pp|per person)\b", snippet, re.I)
                if band:
                    quote = band[0]
        if quote and not price_for(quote, food) and not re.search(r"(?:[€£$]\s*\d|\d\s*(?:€|£|euros?|USD|EUR|GBP)|free (?:entry|admission))", quote, re.I):
            quote = None
        if entry.get("table") and entry.get("price_quote"):
            # Short price cells come directly from this venue's own row.
            cell = entry["price_quote"]
            quote = cell if len(cell) <= 100 and re.search(r"[€£$]\d|^free\b", cell, re.I) else None
        elif quote and re.search(r"\b(?:eea|resident|non-eu|members only|under-?\d+)\b", snippet, re.I):
            quote = None
        lesson = None if food else lesson_key(name)
        matched = [r for r in requests if matches(r, name) or (
            lesson and lesson == lesson_key(r) and normalized(r) in
            {"cooking class", "cooking workshop", "culinary class", "cookery class", "cooking lesson"})]
        if not food and kind in ("title","heading","session","listing"):
            for request in requests:
                if request not in matched and any(matches(request, sentence)
                        for sentence in re.split(r"[.!?\n]", local_text)
                        if len(sentence) <= 320 and not re.search(r"\b(?:not|without|unavailable)\b", sentence, re.I)):
                    matched.append(request)
        if not food and kind == "heading" and re.search(r"\bclasses?\b", name, re.I):
            matched += [r for r in requests if r not in matched and matches(r, source["title"])
                        and lesson_key(r) == lesson and hours and quote]
        duration = re.search(r"\bDuration:\s*(\d(?:\.5)?)\s*hours?\b", snippet, re.I) if own_page else None
        sessions = []
        if matched and own_page and re.search("this tour is operated by",snippet,re.I):
            departure = re.search(r"(?im)^ *departure time[^:\n]*:([^\n]+)", local_text)
            if departure:
                sessions = re.findall(r"\(([01]\d:[0-5]\d|2[0-3]:[0-5]\d)\)", departure[1])
            duration = re.search(r"\bDuration:\s*(?:approx\.?\s*)?(\d(?:\.5)?)\s*hours?\b", snippet,re.I)
            if not duration:
                duration = re.search(r"(?im)^\s*\*\s+\d+\s*[-–](\d)\s+hours?\s*$",local_text)
        scoped_offers = offers(local_text,source["url"],getattr(preferences,"zone",""),
                               "food" if food else "activities") if kind in ("heading","title","session","listing","row") else []
        if kind == "session":
            quote = explicit[1] if explicit else None
            duration = re.search(r"(\d+(?:\.5)?) hours?\b", snippet, re.I)
            capacity = re.search(r"Max\s+(\d+)\s+guests", snippet, re.I)
            if capacity and preferences.party_size > int(capacity[1]):
                decision["evidence"] = "capacity"
                continue
            for clock in re.findall(r"\b(?:0?[1-9]|1[0-2]):[0-5]\d\s*[AP]M\b", re.split(r"Times:", snippet, flags=re.I)[-1], re.I):
                sessions.append(datetime.strptime(clock.replace(" ", ""), "%I:%M%p").strftime("%H:%M"))
            if not sessions or (not duration and not (nominated_only and entry.get("estimate_minutes"))) or (not nominated_only and not (quote or scoped_offers)):
                decision["evidence"] = "session_details"
                continue
        closed_day = None
        if isinstance(entry.get("closed"), str):
            closed_day = entry["closed"]
        candidates.append(dict(detail_quote=entry.get("detail_quote"), closed=closed_day, session_times=sessions, meal_prices=entry.get("meal_prices"), table_price=bool(entry.get("table") and quote),
                               stated_minutes=int(float(duration[1])*60) if duration else None, title=name, source_url=source["url"], source_id=key,
                               category="food" if food else "activities", hours_quote=hours,
                               evidence_kind=kind, lesson=lesson, topic=theme(name),
                               student_offer=bool(re.search(r"students? (?:rates?|discounts?|tickets?)", snippet, re.I)),
                               schedule_evidence=" ".join(line[:280] for line in local_text.splitlines()
                                      if re.search(r"last (?:entry|admission)|until|from|lunch|dinner",line,re.I))[:700],
                               authoritative_hours=kind == "title" and bool(re.search(r"\bofficial (?:site|website)\b",source["title"],re.I)),
                               dated_closures=[line for line in local_text.splitlines() if "closed" in line.lower()][:8],
                               price_quote=quote, hours_verified=False, locality_quote=local,
                               locality=bool(local), baseline_overlap=overlap, matched_requests=matched))
        row = candidates[-1]
        if type(entry.get("estimate_minutes")) is int and 10 <= entry["estimate_minutes"] <= 780:
            row["estimate_minutes"] = entry["estimate_minutes"]
        fit = entry.get("fit_interest")
        if fit and fit in (*preferences.interests, *requests, *getattr(preferences,"food_preferences",())):
            row["fit_interest"] = fit
            if (nominated_only and fit in requests and fit not in matched and not food
                    and kind in ("title","heading","listing","session")
                    and isinstance(entry.get("detail_quote"),str)
                    and 8 <= len(entry["detail_quote"].strip()) <= 320
                    and " ".join(entry["detail_quote"].split()) in " ".join(local_text.split())
                    and not re.search(r"\b(?:not|without|unavailable)\b",entry["detail_quote"],re.I)):
                matched.append(fit)
        if scoped_offers:
            row["offers"] = scoped_offers
        if food:
            # Restrict matching to evidence scoped to this particular restaurant.
            evidence_text = local_text if kind in ("title", "row", "heading", "listing", "session") else ""
            row["food_matches"] = [value for value in getattr(preferences, "food_preferences", ())
                                   if re.search(rf"(?<!\w){re.escape(value)}(?!\w)", evidence_text, re.I)
                                   and not re.search(rf"\b(?:no|without|no longer serves)\s+{re.escape(value)}\b",
                                                     evidence_text, re.I)]
        if food and kind == "mention":
            # A sentence can support identity without establishing who owns a price.
            row.update(price_quote=None,hours_quote=None)
        if nominated_only:
            row["_rank"] = ranks[normalized(entry["venue"])]
            if operator:
                row["operator_quote"] = operator
            alias = source_excerpt(entry.get("local_alias"),local_text)
            if alias and len(alias)>2:
                row["local_alias"] = alias
            if entry.get("same_as") and normalized(entry["same_as"]) in ranks:
                row["same_as"] = entry["same_as"]
            if food and fit in preferences.food_preferences and evidence_text:
                citation = source_excerpt(entry.get("detail_quote"),evidence_text)
                if (citation and fit not in row["food_matches"] and
                        not re.search(rf"\b(?:no|without|no longer serves)\s+{re.escape(fit)}\b", evidence_text, re.I)):
                    row["food_matches"].append(fit)
                    row["food_evidence"] = citation
            if food and entry.get("meal_period") in ("breakfast","lunch","dinner"):
                row["meal_period"] = entry["meal_period"]
            meal = source_excerpt(entry.get("meal_quote"),local_text)
            if not food and meal and kind in ("title","heading","session","listing"):
                row["meal_quote"] = meal
                row["meal_period"] = entry.get("meal_period")
        if not assess_venue(row,sources,preferences):
            candidates.pop()
            decision["evidence"] = "operator_or_child_listing"
            continue
        if nominated_only:
            if not venue_record.check_site(row, source, local_text, city, entry.get("public_address")):
                candidates.pop()
                decision["evidence"] = "site_conflict"
                continue
        if decision:
            decision["evidence"] = "supported"
            row["_decision"] = decision
        row["title"] = clean(name)
        if nominated_only and not food:
            venue = re.sub(r"(?i)\s+(?:entry|admission|entrance) tickets?$", "", row["title"])
            if venue != row["title"] and specific(venue, city, local_text, False):
                row["title"] = venue
        row["_scope"] = local_text
        from ..currency.offers import scope_price
        scope_price(row,local_text,preferences)
    # On a single booking page use a corroborated standalone name. Neither
    # truncated prefixes nor the page's action label identify additional venues.
    for row in candidates[:]:
        if row["category"] != "food" or row["evidence_kind"] != "title":
            continue
        label = normalized(row["title"])
        lead = normalized(re.split(r"\s+[|–—-]\s+|,\s+", sources[row["source_id"]]["title"])[0])
        if not lead.startswith(label + " ") and label != lead:
            continue
        if not row.get("venue_address") and any(
                c["source_id"] != row["source_id"] and c["category"] == "food"
                and len(c["title"].split()) >= 2 and lead.startswith(normalized(c["title"])+" ")
                and normalized(c["title"]) != label and not venue_record.incompatible(c,row)
                and (label != lead or re.search(r"\b(?:reservation|booking|reviews?)$", lead))
                for c in candidates):
            row.get("_decision",{})["evidence"]="shorter_listing"
            candidates.remove(row)

    def priority(item):
        matches_request = item["matched_requests"]
        return (not matches_request, nominated_only and not (item.get("meeting_address") or item.get("venue_address") and normalized(item["venue_address"].split(",")[0]) != normalized(city.split(",")[0])),
                item["category"]=="food" and bool(re.search(r"\s+[–—|]\s+",item["title"])), not item.get("duration_quote"), not item["hours_quote"], not item["table_price"] if matches_request else False,
                not item["source_id"].startswith("request-"), not item["meal_prices"], not (item["price_quote"] or item.get("offers")), not item["closed"])

    # A duplicate without hours or price must not bypass an earlier rejection.
    unique = []
    locality = normalized(city.split(",")[0])
    labels = {normalized(item["title"]) for item in candidates}
    base_labels = {venue_record.fold(item["title"]) for item in candidates}
    for candidate in sorted(candidates, key=priority):
        body = candidate.pop("_scope", "")
        venue_record.bind(candidate, city, body, base_labels)
        if candidate.get("local_alias"):
            candidate["aliases"].append(candidate["local_alias"])
        name = candidate["canonical_name"]
        if candidate["category"] == "food":
            # Ignore a trailing locality only if it agrees with the known destination.
            brand, _, location = name.partition(",")
            if location and normalized(location).replace("ø","o") == normalized(city).replace("ø","o"):
                name = brand
            name = re.sub(r"(?i)(bistro|restaurant|café)\s*&\s*bar$",r"\1",name)
        name = re.sub(r"(?i) entry ticket(?: with .+)?$", "", name)
        short = normalized(name).removeprefix(locality + " ")
        if len(short.split()) >= 2 and short in labels and short != normalized(name):
            name = short
        key = identity(name)
        # On an explicit joint visit, a separately listed anchor is the same stop.
        prefix = re.split(r" and (?:the )?", candidate["title"], flags=re.I)[0]
        if prefix != candidate["title"] and any(
                other["title"].casefold() == prefix.casefold() for other in candidates):
            key = identity(prefix)
        candidate["venue_key"] = venue_record.fold(key)
        prior = next((a for a in unique if venue_record.same(candidate,a)), None)
        if prior is None:
            unique.append(candidate)
        else:
            candidate.get("_decision",{}).update(evidence="combined", combined_into_rank=prior.get("_rank"))
            venue_record.merge(prior, candidate)
            if candidate["closed"] and (candidate["category"]!="food" or candidate["source_id"]==prior["source_id"]):
                prior["closed"] = candidate["closed"]
    for item in unique:
        offer = applicable(item)
        if item.get("price_conflict") or item.get("eligibility_needed") or (offer and offer["kind"] in ("from","approximate")):
            item["price_quote"] = None
        elif offer and offer["kind"]=="free" and item["category"]=="activities":
            item.update(price_quote="Free admission",price_source=offer["source"])
        elif offer and not item["price_quote"] and offer["kind"]=="published":
            item["price_quote"] = f'{offer["currency"]} {offer["low"]} per {offer["unit"]}'
            item["price_source"] = offer["source"]
        if "_decision" in item:
            decision = item.pop("_decision")
            decision["evidence"]="eligible"
            decision["rank"]=item["_rank"]
            decision["changed_name"]=item["title"] != nominations[decision["index"]]["venue"]
            decision["missing_fields"]=[field for field,target in (
                ("fit_interest","fit_interest"),("price_quote","price_quote"),("hours_quote","hours_quote"),
                ("public_address","venue_address"),("estimate_minutes","estimate_minutes"),("same_as","same_as"))
                if nominations[decision["index"]].get(field) and not item.get(target)]
    return unique


def anchors(title):
    """Compare a tour and each named component, without merging by neighborhood alone."""
    parts = re.split(r"\s+(?:and|&|plus|with|including|at|visiting)\s+|[,+:]", title, flags=re.I)
    result = set()
    for part in parts:
        name = re.sub(r"^(?:the |(?:guided |walking |food )?tour of )", "", normalized(part))
        name = re.sub(r" (?:guided |walking |food |tasting |street food )?(?:tour|walk|visit|experience)$", "", name)
        if len(name.split()) >= 2 and name not in {"old town", "city centre", "food market", "guided tour"}:
            result.add(name)
    return result


def overlaps(candidate, previous):
    if venue_record.same(candidate, previous):
        return not candidate.get("_repeat")
    if venue_record.incompatible(candidate, previous):
        return False
    if candidate["category"] != previous["category"] or candidate["category"] == "food":
        return False
    if candidate.get("matched_requests") and previous.get("matched_requests") and (
            set(candidate["matched_requests"]) - set(previous["matched_requests"])):
        return False
    def sites(row):
        return set().union(*(anchors(name) for name in [row["title"], *row.get("aliases",[])]))
    return bool(sites(candidate) & sites(previous))


def identity(title):
    if re.search(r"\b(?:market|mercato)\b", title, re.I):
        label = re.split(r"\s+[–—]\s+", title)[0]
        label = re.sub(r"\b(?:market|mercato|di|rionale)\b", " ", label, flags=re.I)
        if normalized(label):
            return normalized(label)
    key = re.sub(r"^(?:musée|museum|gallery|galerie) (?:de |d |de l |du )?", "", venue_key(title))
    key = re.sub(r"^(?:le|la|les|l|the) ", "", key)
    key = re.sub(r"^(?:bistrot?|restaurant|brasserie) (?=.{5,}$)", "", key)
    return normalized(re.sub(r" (museum|gallery)$", "", key))


def candidate_price(candidate):
    quote = candidate.get("price_quote")
    if candidate.get("meal_prices"):
        return price_for(candidate["meal_prices"][candidate.get("service", 13)] + " per person", True)
    if quote and candidate.get("table_price") and candidate["category"] == "activities":
        if re.fullmatch(r"[€£]\d{1,6}(?:[.,]\d{1,2})?", quote):
            return price_for(quote + " per person", False)
        if re.fullmatch(r"Free(?: \(temporary exhibitions extra\))?", quote, re.I):
            return Decimal(0), "USD", Basis.PERSON
    return price_for(quote, candidate.get("category") == "food")


def layout(preferences, candidates, sources, owner, trip_id, retrieved, rates, rate_date, budget_rate, cached_place=None, *, fixed=(), on_day=None, service=None, earliest=0, latest=1320, decisions=None):
    zone = ZoneInfo(preferences.zone)
    days = [preferences.start + timedelta(days=i)
            for i in range((preferences.end - preferences.start).days + 1)]
    pace = (preferences.pace or "").lower()
    target = 3 if re.search(r"fast|busy|packed", pace) else 2
    relaxed = bool(re.search(r"relax|slow|leisure|easygoing|unhurried|laid.back", pace))
    target = preferences.activities_per_day or target
    enrich(preferences, candidates, sources, cached_place)
    bounds = {day: day_bounds(day, preferences.start, preferences.end, preferences.arrival_time,
                              preferences.departure_time, extended=any("_rank" in a for a in candidates)) for day in days}
    items, itinerary, flags, evidence, names = [], [], [], {}, set()
    costs = {category: [] for category in Category}
    fulfilled = set()
    lessons = set()
    reserved = {category: Decimal(0) for category in Category}
    per_day = {day: {category: Decimal(0) for category in Category} for day in days}

    # Targeted edits anchor all unaffected stops, including their full budget reserves.
    for old in fixed:
        a = dict(old)
        start, finish = (datetime.fromisoformat(a[k]) for k in ("starts_at", "ends_at"))
        cat = Category(a["category"])
        if a.get("coordinates"):
            a["_point"] = a["coordinates"]
        item = ScheduledItem(f"venue-{len(items)+1}", start, finish, cat)
        items.append(item)
        itinerary.append(a)
        names.add(venue_key(a["title"]))
        fulfilled.update(a["matched_requests"])
        if a.get("lesson"):
            lessons.add(a["lesson"])
        if cat is Category.ACTIVITIES:
            flags.append((a["baseline_overlap"], a["locality"]))
        evidence[item.item_id] = Evidence(owner, trip_id, a["source_url"], datetime.fromisoformat(a["retrieved_at"]))
        amount = Decimal(a.get("reserved_per_person", "0")) * budget_rate * preferences.party_size
        per_day[start.date()][cat] += amount
        reserved[cat] += amount
        costs[cat].append(Decimal(a["unrounded_cost_usd"]) if a.get("unrounded_cost_usd") is not None else None)
    if on_day:
        days = [on_day]
        lo, hi = bounds[on_day]
        bounds[on_day] = max(lo, earliest), min(hi, latest)

    def fits(category, amount):
        cap = preferences.budgets.get(category)
        overall = preferences.total_budget_per_person
        if amount is None:
            if preferences.hard_limit and (cap is not None or overall is not None):
                return False
            return cap != 0 and overall != 0
        scale = preferences.party_size * budget_rate
        return ((cap is None or reserved[category] + amount <= cap * scale) and
                (overall is None or sum(reserved.values()) + amount <= overall * scale))

    ranked = rank_candidates(preferences, candidates, rates, candidate_price)
    if any("_rank" in a for a in ranked):
        # Follow-up batches append to the pool. Keep confirmed traveler requests
        # ahead of unrelated options, preserving nomination order within groups.
        ranked.sort(key=lambda a: (a.get("_suggestion")!="prefer", not a["matched_requests"], a["_rank"]))
        # Promote one supported nomination per unmet wish within meal positions.
        meals = [a for a in ranked if a["category"] == "food"]
        covered = {f for a in fixed for f in a.get("food_matches", ())}
        first = []
        for meal in meals:
            if set(meal.get("food_matches", ())) - covered:
                first.append(meal)
                covered.update(meal["food_matches"])
        ordered = iter(first + [m for m in meals if m not in first])
        ranked = [next(ordered) if a["category"] == "food" else a for a in ranked]
    else:
        # Anchor visits before choosing nearby meals. Keep explicit requests first.
        # Resolve multi-purpose experiences before committing restaurant costs.
        ranked.sort(key=lambda a: (a["category"] == "food", not a["matched_requests"],
                                   not a.get("session_times") and a["characteristics"]["meal"] not in ("listed", "likely"),
                                   not a["characteristics"]["interested"]))
        # Keep high-interest anchors, then mix in other subtypes before repeats.
        seen_types = {}
        def variety(row):
            kind = row["characteristics"]["subtype"]
            seen_types[kind] = seen_types.get(kind, 0) + 1
            quota = (len(days)+1)//2 if row["characteristics"]["interested"] else 1
            return (row["category"] == "food", not row["matched_requests"],
                    kind not in ("restaurant", "visit") and seen_types[kind] > quota)
        ranked.sort(key=variety)
        ranked.sort(key=lambda a: (a["category"] == "food", not a["matched_requests"],
                                   a.get("_suggestion") != "prefer", a.get("_rank",0)))
    for candidate in ranked:
        outcome = {}
        if decisions is not None:
            outcome = dict(rank=candidate.get("_rank"), requested=bool(candidate["matched_requests"]),
                           preferred=candidate.get("_suggestion")=="prefer", result="no_feasible_slot")
            decisions.append(outcome)
        if any(matches(term, candidate["title"]) for term in preferences.avoid):
            outcome["result"] = "excluded"
            continue
        if "_rank" not in candidate and not candidate.get("_repeat") and candidate["matched_requests"] and set(candidate["matched_requests"]) <= fulfilled:
            outcome["result"] = "request_already_covered"
            continue
        if "_rank" not in candidate and not candidate.get("_repeat") and candidate.get("lesson") in lessons and not candidate["matched_requests"]:
            outcome["result"] = "lesson_repeat"
            continue
        category = Category(candidate["category"])
        food = category is Category.FOOD
        name = candidate["title"]
        if any(overlaps(candidate, a) for a in itinerary):
            outcome["result"] = "duplicate"
            continue
        if (not food and preferences.mode is AttractionMode.HIDDEN_GEMS
                and candidate["baseline_overlap"] and any(o for o, _ in flags)):
            outcome["result"] = "hidden_gems_overlap"
            continue
        price_record(candidate,rates,rate_date,preferences.currency,budget_rate)
        price = candidate_price(candidate)
        cost = None
        if price and not candidate.get("meal_prices"):
            amount, unit, basis = price
            rate = usd_per_unit(unit, rates)
            if rate is not None:
                cost = party_price(amount, basis, party_size=preferences.party_size) * rate
        band = price_band(candidate, rates)
        reserve = band[1] * preferences.party_size if band else cost
        if not candidate.get("meal_prices") and not fits(category, reserve):
            outcome["result"] = "budget"
            continue
        duration = typical_minutes(candidate, None, relaxed)
        source = sources[candidate["source_id"]]
        if not candidate.get("stated_minutes") and "class" in name.lower() and candidate["hours_quote"]:
            session = re.match(r"(\d{1,2}(?::\d\d)? [ap]m) to (\d{1,2}(?::\d\d)? [ap]m)", candidate["hours_quote"], re.I)
            if session:
                def parse_time(value):
                    return datetime.strptime(value, "%I:%M %p" if ":" in value else "%I %p")
                duration = int((parse_time(session[2]) - parse_time(session[1])).total_seconds() / 60)
        if not 10 <= duration <= 780:
            outcome["result"] = "duration"
            continue

        best = None
        periods = {"breakfast":9, "lunch":13, "dinner":19}
        preferred = periods.get(candidate.get("meal_period")) if "_rank" in candidate else None
        if food and service and "_rank" in candidate and not preferred and not candidate.get("meal_prices"):
            preferred = service
        for hour in (([preferred] if preferred and not candidate.get("meal_prices") else [13,19]) if food else [None]):
            if service and hour != service:
                outcome["last_block"] = "service_slot"
                continue
            if food:
                duration = typical_minutes(candidate, hour, relaxed)
            if candidate.get("service") and candidate["service"] != hour:
                outcome["last_block"] = "service_offer"
                continue
            if candidate.get("meal_prices"):
                quote = candidate["meal_prices"][hour]
                price = price_for(quote + " per person", True)
                amount, unit, basis = price
                rate = usd_per_unit(unit, rates)
                cost = reserve = amount * rate * preferences.party_size if rate is not None else None
                if not fits(category, cost):
                    outcome["last_block"] = "budget"
                    continue
                candidate = {**candidate, "price_quote": quote}
            if "_rank" not in candidate and food and hour == 19 and re.search(r"\blunch\b", source["title"], re.I) and not re.search(
                    r"\bdinner\b", source["title"], re.I):
                outcome["last_block"] = "lunch_title"
                continue
            service_text = section(name, source)[0] if food else ""
            if "_rank" not in candidate and food and candidate.get("evidence_kind")=="listing":
                if hour==19 and re.search(r"\b(?:lunch|daytime|breakfast|brunch)\b",service_text,re.I) and not re.search(r"\b(?:dinner|evening)\b",service_text,re.I):
                    outcome["last_block"] = "daytime_listing"
                    continue
            if food and re.search(r"\b(?:dinner only|lunch only)\b", service_text, re.I):
                if hour == 9 or ("dinner only" in service_text.lower()) != (hour == 19):
                    outcome["last_block"] = "explicit_service"
                    continue
            for day in days:
                if preferences.daily_limits:
                    limits = preferences.daily_limits
                    scale = preferences.party_size * budget_rate
                    if reserve is None and ("overall" in limits or category.value in limits):
                        outcome["last_block"] = "daily_price_unknown"
                        continue
                    if "overall" in limits and sum(per_day[day].values()) + reserve > limits["overall"] * scale:
                        outcome["last_block"] = "daily_total"
                        continue
                    if category.value in limits and per_day[day][category] + reserve > limits[category.value] * scale:
                        outcome["last_block"] = "daily_category"
                        continue
                if candidate["closed"] and candidate["closed"][:3].lower() == day.strftime("%a").lower():
                    outcome["last_block"] = "closed"
                    continue
                if any(closed_on(day, line) for line in candidate.get("dated_closures", [source["snippet"]])):
                    outcome["last_block"] = "dated_closure"
                    continue
                for score, start, end in options(day, zone, candidate, hour, duration, items,
                                                 itinerary, relaxed, target, bounds[day]):
                    if best is None or score < best[0]:
                        best = score, start, end, day, hour, duration, candidate, cost, reserve, price
        if best is None:
            continue
        outcome.pop("last_block",None)
        outcome["result"] = "scheduled"
        _, start, end, day, hour, duration, candidate, cost, reserve, price = best
        if price:
            amount, unit, basis = price
        names.add(venue_key(name))
        fulfilled.update(candidate["matched_requests"])
        if candidate.get("lesson"):
            lessons.add(candidate["lesson"])
        item = ScheduledItem(f"venue-{len(items)+1}", start, end, category)
        items.append(item)
        evidence[item.item_id] = Evidence(owner, trip_id, source["url"], retrieved)
        if not food:
            flags.append((candidate["baseline_overlap"], candidate["locality"]))
        reserved[category] += reserve or Decimal(0)
        per_day[day][category] += reserve or Decimal(0)
        costs[category].append(cost)
        activity = {**candidate, "event_uid": uuid4().hex, "event_sequence": 0,
                    "starts_at": start.isoformat(), "ends_at": end.isoformat(),
                    "retrieved_at": retrieved.isoformat(), "duration_minutes": duration,
                    "slot": {9:"Breakfast",13:"Lunch",19:"Dinner"}[hour] if food else "Experience",
                    "activity_cost_usd": None}
        if food and not candidate.get("stated_minutes") and not candidate.get("estimate_minutes") and candidate["characteristics"]["subtype"] == "restaurant":
            activity["characteristics"] = dict(activity["characteristics"], minimum=45 if hour == 13 else 60,
                                               maximum=90 if hour == 13 else 120)
        if candidate.get("session_times"):
            activity["listed_by"] = source["title"].rsplit(" | ", 1)[-1]
            activity["on_request"] = bool(re.search(r"on request", section(name, source)[0], re.I))
        if reserve is not None:
            activity["reserved_per_person"] = str(reserve / budget_rate / preferences.party_size)
        if activity["characteristics"]["subtype"] == "brunch":
            activity["slot"] = "Brunch"
        if activity.pop("meal_prices", None):
            activity["price_basis"] = "Average " + activity["slot"].lower() + " per person"
        if candidate["price_quote"] and not price:
            # Show published ranges without treating the low end as a verified cost.
            quote = candidate.get("price_quote")
            band = re.search(r"€(\d{1,5})[–-]€?(\d{1,5})", quote)
            if band and int(band[1]) <= int(band[2]):
                activity["price_range"] = f"€{band[1]}–€{band[2]} estimated per person"
                rate = usd_per_unit("EUR", rates)
                if rate is not None:
                    low, high = (Decimal(band[i]) * rate / budget_rate for i in (1, 2))
                    activity["price_range"] = (
                        f"{preferences.currency} {display_cents(low)}–{display_cents(high)} per person · "
                        f"{display_cents(low * preferences.party_size)}–{display_cents(high * preferences.party_size)} "
                        f"for the party (estimated range)"
                    )
                    activity["range_lower_per_person"] = str(low)
                    activity["range_upper_per_person"] = str(high)
            elif re.fullmatch(r"\$\d{1,6}(?:\.\d\d)? per person", quote, re.I):
                activity["price_range"] = quote + " (dollar currency unconfirmed)"
                if preferences.currency == "USD":
                    activity["assumed_usd_per_person"] = quote[1:].split()[0]
            elif candidate.get("table_price"):
                activity["price_range"] = quote + " (check eligibility)"
        if price is not None and cost is None:
            activity["original_estimate"] = f"{unit} {display_cents(amount)} per {basis.value}"
        if cost is not None:
            activity.update(activity_cost_usd=str(display_cents(cost)), unrounded_cost_usd=str(cost),
                            per_person_estimate=str(display_cents(cost / budget_rate / preferences.party_size)))
            if unit != "USD":
                activity["rate_date"] = rate_date.isoformat()
        activity.pop("_suggestion", None)
        activity.pop("_rank", None)
        activity.pop("detail_quote", None)
        activity["covers"] = coverage(activity, start, end)
        activity["replaces"] = [m for m in activity["covers"] if m not in activity["characteristics"]["separate"]]
        mark(activity)
        itinerary.append(activity)
    # Check the final set as well as each insertion. Do not rewrite locked pairs.
    for index, item in enumerate(itinerary):
        if index >= len(fixed) and any(overlaps(item, prior) for prior in itinerary[:index]):
            raise ValueError("Overlapping itinerary components")
    for activity in itinerary:
        if candidate_point := activity.pop("_point", None):
            activity["mapped"] = True
            activity["coordinates"] = candidate_point
    return items, itinerary, flags, evidence, costs, target
