"""Conversation policy. Only settled trip data crosses into itinerary generation."""
from datetime import date, timedelta, datetime
from decimal import Decimal
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .planning import (
    CONSTRAINT_EVIDENCE, DATE_LANGUAGE, MONTH_PATTERN, MONTHS, PARTY_NUMBERS,
    recover_destination, stated_dates, stated_interests, update_interview_constraints,
)
from .spending import budget_text, update_spending, STYLES

COUNT = r"(?:\d{1,2}|" + "|".join(PARTY_NUMBERS) + ")"
UNCERTAIN = r"\b(?:surprise me|you (?:choose|decide|pick)|don.t know|not sure|no preference|anything works|little bit of everything|a mix|up to you|skip this)\b"
BUDGET_QUESTION = ("Are you hoping to keep things pretty affordable, looking for something mid-range, "
                   "or open to splurging a little? If you have a specific budget in mind, that works too!")
INTEREST_QUESTION = ("What kind of trip are you imagining? Classic sights, local neighborhoods and food, "
                     "nightlife, or a little of everything?")
PROMPT = """Read the entire latest traveler message. Extract only new facts or changes, using history for references.
Count everyone including the speaker. Use null for unknown counts. Use empty strings for unknown places. Cite the exact words supporting the group total.
Copy short phrases from the traveler into lists. Separate foods to try, interests, specific activities, and travel context.
Keep rejected ideas, removals and tentative alternatives separate from confirmed wishes. Use empty lists for absent items.
Interpret negation and corrections in context. Use remove for retracted preferences and avoid for exclusions.
Give lodging_status and lodging_quote (verbatim evidence) only for a new stay decision. Needed means unbooked,
excluded means the traveler handles it, booked includes private arrangements. Copy the full budget_quote including units and scope. For scope answers quote the reply and set budget_basis.
Use interests for broad themes, requested_activities for distinct experiences even when optional, never sentence fragments.
Use intent change for editing, ask for a question and advisor_note for a short conversational answer.
Omit unknown fields. Use ISO dates. Infer the local IANA zone from a clear destination even when the traveler
does not mention time. This derived field is an exception to quoting only stated facts.
If ambiguous, ask for the region, never a zone identifier. Include exact quotes for hard constraints.
You may answer a question briefly or ask one useful question about an unknown essential. Never invent facts,
prices, inclusions or bookings. Skip advice and questions when ready to review. No technical terms."""


def pilot_prompt():
    return PROMPT.replace("Use empty lists for absent items.", "Only required arrays take empty lists.").replace("Omit unknown fields.",
        "For state fields, use unchanged with null when unknown. Use set with a value "
        "for additions and remove with exact retractions only.")


NOTE_FIELDS = ("occasion", "party_description", "routine", "travel_purpose")


def traveler_preferences(details):
    """Project only current requirements, excluding past prompts, evidence and saved reports."""
    result = {k:details[k] for k in ("destination","start","end","zone","party_size",
            "interests","requested_activities","avoid","rejected","budgets","budget_style","daily_limits",
            "currency","arrival_time","departure_time","total_budget_per_person","transportation","dietary",
            "accessibility","activities_per_day","mode","food_preferences","pace","context","hard_limit",
            "lodging_booked","spending","family_trip","tentative","lodging_status","stay_type") if k in details}
    if "agent_notes" in details:
        result["context"] = list(dict.fromkeys(details["agent_notes"].values()))
    return result


def agent_prompt():
    return pilot_prompt().replace("using history for references", "using known_trip_details for references") + """
Assign each preference once. Use a concise noun phrase for a requested experience, even if
it involves food. Reserve food_preferences for actual dishes, cuisines and food wishes. A request for a restaurant serving a dish belongs there once. Do not duplicate that same wish in requested_activities.
Keep affordability in budget fields, not food wishes. For corrections cite the superseded phrase in remove.
The current facts and pending topic replace conversation history. Return only changes supported by
the latest reply. For occasion, party_description, routine and travel_purpose use a short verbatim
phrase for that topic only, never a transcript, budget, lodging decision, party count, dates or
interest list. Each new phrase replaces the old entry for its topic. Use remove for exact retractions.
An already booked stay remains booked when the traveler also says not to look for lodging.
For a clear city and country derive zone even if unstated. This applies to regional clarifications
of an existing destination too. Leave it empty only if ambiguous. Separate preferences from strict
requirements. Keep each cited requirement scoped to the words that make that requirement essential."""


def extraction_schema(*, agent=False):
    """Keep generation flat. Server-side validation uses the richer application types."""
    string = {"type": "string"}
    items = {"type": "array", "items": string, "maxItems": 8}
    fields = {
        "party_size": {"type": ["integer", "null"]}, "party_quote": string,
        **{key: items for key in ("food_preferences", "interests", "requested_activities",
                                 "context", "remove", "rejected", "tentative", "avoid",
                                 "dietary", "transportation", "accessibility")},
        **{key: string for key in ("destination", "zone", "start", "end", "pace", "currency",
                                   "budget_quote", "correction", "ambiguity", "advisor_note", "question")},
        "duration_days": {"type": "integer"},
        "budget_style": {"enum": ["budget-conscious", "moderate", "high", "flexible"]},
        "lodging_status": {"enum": ["needed", "booked", "excluded", "unknown"]},
        "lodging_quote": string,
        "budget_basis": {"enum": ["person","group"]},
        "intent": {"enum": ["agree", "disagree", "change", "ask", "inform"]},
    }
    for key in ("destination", "zone", "party_quote", "advisor_note", "question"):
        fields[key] = {"type": "string", "maxLength": 160}
    for field in ("unsupported_requirements", "withdrawn_requirements"):
        fields[field] = {"type": "array", "items": {"type": "object", "properties": {
            "kind": {"enum": list(CONSTRAINT_EVIDENCE)}, "quote": string},
            "required": ["kind", "quote"], "additionalProperties": False}}
    required = ["party_size", "party_quote", "food_preferences", "interests",
                "requested_activities", "context", "destination", "zone"]
    if agent:
        del fields["context"]
        required.remove("context")
        fields.update({k:{"type":"string","maxLength":100} for k in NOTE_FIELDS})
    return {"type":"object","properties":fields,"additionalProperties":False,"required":required}


def number(value):
    return int(value) if value.isdigit() else PARTY_NUMBERS[value]


# Accept descriptions between a count and a group noun, but never a duration or age.
GROUP_NOUN = r"(?:students?|friends?|classmates?|roommates?|colleagues?|coworkers?|backpackers?|tourists?|guests?|siblings?|travell?ers?|people|persons?)"
GROUP_COUNT = rf"({COUNT})\s+(?:(?!(?:days?|nights?|weeks?|years?|hours?|minutes?|per|each|and|or|with|for|of|to|euros?|dollars?|pounds?)\b)[a-z-]+\s+){{0,4}}{GROUP_NOUN}\b"


# Exclude misleading measurements before considering either a model or fallback count.
NON_PARTY = re.compile(
    r"^\s*[-–]?\s*(?:(?:hotel|double|single|shared|bed|twin|private)\s+)?"
    r"(?:rooms?|beds?|nights?|days?|weeks?|months?|years?|hours?|minutes?|yo|yrs?|tickets?|"
    r"admissions?|meals?|activities|stops?|euros?|dollars?|pounds?|usd|eur|gbp|per|each|am|pm)\b|^\s*[$€£:]")
GROUP_SUBJECT = r"(?:we(?: are|'re| will be)|there (?:are|will be)|party of|group of|family of)"


def count_evidence(text):
    for m in re.finditer(rf"\b({COUNT})\b", text):
        left, right = text[:m.start()], text[m.end():]
        if NON_PARTY.search(right) or re.search(
                r"(?:[$€£]|\b(?:age[ds]?|turning|child is|son is|daughter is|budget|room|usd|eur|gbp|at|under|over|for|stay|spend|"
                + MONTH_PATTERN + r")\b(?: is| of)?)\s*$", left):
            continue
        if re.search(r"\b(?:age[ds]?|turning)\s+\d+\s*(?:and|,)\s*$", left):
            continue
        yield number(m[1]), left, right


def group_size(text, topic, model, state):
    options = list(count_evidence(text))
    direct = [n for n, before, _ in options if re.search(rf"\b{GROUP_SUBJECT}\s+$", before)]
    if (len(set(direct)) > 1 and not re.search(r"\b(?:actually|instead|correction)\b", text)
            or re.search(rf"\b{COUNT}\s*(?:or|to|[-–])\s*{COUNT}\s+(?:of us|{GROUP_NOUN})\b", text)
            or re.search(rf"\b{GROUP_SUBJECT} (?:maybe )?{COUNT} (?:or|to) {COUNT}\b", text)):
        state["party_conflict"] = True
        return None
    size = travelers(text, topic)
    if not options and size and re.fullmatch(COUNT, text) is None and not re.search(
            r"\b(?:solo|alone|couple|just me|myself|on my own|and i|with|bringing|taking)\b", text):
        size = None
    proposed = model.get("party_size")
    quote = model.get("party_quote", "").lower().replace("’", "'").strip()
    if direct and (len(set(direct)) > 1 or size is None):
        size = direct[-1]
    if (proposed and quote and quote in text and proposed in direct and
            re.search(rf"\b{GROUP_SUBJECT}\s+{COUNT}\s+of us\b", text)):
        size = proposed
    if size is None and proposed and (not quote or quote in text):
        for n, before, _ in options:
            # A cited count can use an unfamiliar noun. A coincidental number alone is insufficient.
            if quote and n not in [v for v, _, _ in count_evidence(quote)]:
                continue
            companions = re.search(r"\b(?:with|bringing|taking)\s+(?:my |our )?$", before)
            if n + int(bool(companions)) == proposed and (
                    (quote and len(quote.split()) > 1) or topic == "party"
                    or re.search(r"\b(?:us|we|group|party|traveling|travelling)\b", text)):
                size = proposed
                break
    if size is not None:
        state.pop("party_conflict", None)
    return size


def travelers(text, topic):
    if re.search(r"\b(?:solo|alone|by myself|just me|on my own)\b", text):
        return 1
    if re.search(r"\b(?:my )?(?:partner|friend|husband|wife|spouse|girlfriend|boyfriend|sister|brother) and i\b", text):
        return 2
    if re.search(r"\b(?:we.re a couple|the two of us|just us two)\b", text):
        return 2
    ages = re.findall(rf"\b({COUNT})\s+(?:adults?|kids?|children|child|teens?)\b", text)
    if ages:
        children = re.findall(rf"\b(?:(?:a|an|one) {COUNT}[- ]year[- ]old|(?:a|an) (?:child|kid|teen))\b", text)
        return sum(map(number, ages)) + len(children)
    match = re.search(rf"\b(?:with|bringing|taking)\s+(?:(?:my|our)\s+)?({COUNT}|a|an)?\s*(?:friends?|partner|spouse|husband|wife|boyfriend|girlfriend|siblings?|sisters?|brothers?|roommates?)\b", text)
    if match and (match[1] or not match[0].endswith("s")):
        return 1 + (1 if match[1] in (None, "a", "an") else number(match[1]))
    group = re.search(rf"\b(with|bringing|taking)\s+(?:(?:my|our)\s+)?{GROUP_COUNT}", text)
    if group:
        return 1 + number(group[2])
    if match := re.search(rf"(?<![$€£])\b{GROUP_COUNT}", text):
        return number(match[1])
    for pattern in (rf"\b(?:family|group|party) of ({COUNT})\b", rf"\b({COUNT}) (?:people|travell?ers?|of us|friends)\b",
                    rf"\b(?:we.re|we are|there (?:are|will be)|make (?:that|it)) ({COUNT})[.! ]*$"):
        if match := re.search(pattern, text):
            return number(match[1])
    if topic == "party" and (match := re.fullmatch(rf"({COUNT})[.!]?", text)):
        return number(match[1])


def update_dates(facts, model, text, state, today):
    duration = re.search(rf"\b({COUNT})[- ]days?\b", text)
    explicit = stated_dates(text, today)
    if explicit:
        if "start" in facts and not duration:
            facts.pop("duration_days", None)
        facts.update(explicit)
        state.pop("invalid_date", None)
    elif DATE_LANGUAGE.search(text):
        named = re.search(rf"\b({MONTH_PATTERN})\.?\s+(\d{{1,2}})(?:st|th|nd|rd)?(?:,?\s+(\d{{4}}))?\b", text)
        iso = re.search(r"\b\d{4}-\d\d-\d\d\b", text)
        try:
            if named:
                start = date(int(named[3] or today.year), MONTHS[named[1]], int(named[2]))
                if not named[3] and start < today:
                    start = start.replace(year=start.year + 1)
                if re.search(r"\s*(?:[-–]|to |through )\d", text[named.end():]):
                    raise ValueError
            elif iso:
                start = date.fromisoformat(iso[0])
            elif "tomorrow" in text or "today" in text:
                start = today + timedelta(days=int("tomorrow" in text))
            else:
                start = date.fromisoformat(model["start"]) if model.get("start") else None
            if start:
                end_only = re.search(r"\b(?:until|end(?:s|ing)?|return(?:ing)?)\b", text) or (
                    state.get("topic") == "end" and not re.search(r"\b(?:start|from|instead|actually)", text))
                if end_only and facts.get("start"):
                    facts.update(end=start.isoformat())
                    facts.pop("duration_days", None)
                else:
                    facts["start"] = start.isoformat()
                    if model.get("end") and not named and not iso and not duration:
                        facts["end"] = model["end"]
                    elif not facts.get("duration_days") and not duration:
                        facts.pop("end", None)
                state.pop("invalid_date", None)
        except ValueError:
            state["invalid_date"] = True
    if state.get("topic") == "end" and not duration and re.fullmatch(COUNT, text):
        facts["duration_days"] = number(text)
        duration = re.match(rf"({COUNT})", text)
    if duration:
        facts["duration_days"] = number(duration[1])
    if facts.get("start") and facts.get("duration_days") and not explicit and (
            duration or DATE_LANGUAGE.search(text) and not re.search(r"\b(?:until|ending|returning)\b", text)) :
        try:
            facts["end"] = (date.fromisoformat(facts["start"]) + timedelta(days=facts["duration_days"] - 1)).isoformat()
        except OverflowError:
            state["invalid_date"] = True
    if state.get("topic") == "duration" and text in {"yes", "keep them", "use them"}:
        facts.pop("duration_days", None)
    if facts.get("end") and facts.get("start") and re.search(r"\b(?:keep|use|choose|confirm)\b.*\bdates\b", text):
        facts.pop("duration_days", None)


def unique(values, limit=5):
    items = {}
    for value in values:
        clean = value.strip(" ,.!?")
        if clean:
            items.setdefault(clean.casefold(), clean)
    return list(items.values())[:limit]


def clauses(reply):
    return [part.strip(" ,>") for part in re.split(
        r"[.!?;\n]+|,?\s+\bbut\b|(?:,\s*|\s+and\s+)(?=we\b|not\b|no longer\b|don.t\b|avoid\b|i\b|want to|would like to|hope to|add\b|remove\b|skip\b|include\b)", reply, flags=re.I)
        if part.strip(" ,>")]


NEGATED = re.compile(r"\b(?:not|never|no longer|without|cannot)\b|n't\b", re.I)
STAY = re.compile(r"\b(?:lodging|hotels?|ac+om+odations?|airbnb|apartments?|hostels?|(?:place|somewhere) to stay|staying|where to stay)\b")


def accommodation(text, model, *, agent=False):
    """Resolve polarity within the stay clause, never across unrelated wishes."""
    status = None
    quote = model.get("lodging_quote","").strip().casefold().replace("’","'")
    for clause in (fragment for part in clauses(text) for fragment in part.split(",")):
        grounded = quote and quote in clause and model.get("lodging_status")
        if not STAY.search(clause) and not grounded:
            continue
        negative = NEGATED.search(clause)
        if re.search(r"\b(?:ourselves|myself|on (?:my|our) own|exclude|omit|skip|leave out)\b", clause) or (
                negative and re.search(r"\b(?:include|suggest|recommend|need|want|find)\b", clause)):
            if not agent or status != "booked":
                status = "excluded"
        elif re.search(r"\b(?:book\w*|reserved|paid|sorted|arranged|have|got|figured out|staying with)\b", clause):
            status = "needed" if negative or re.search(r"\b(?:need|looking for|want|find)\b",clause) else "booked"
        elif re.search(r"\b(?:need\w*|looking for|find|want|unbooked|no)\b", clause):
            status = "needed"
        elif grounded and model["lodging_status"] != "unknown":
            status = model["lodging_status"]
    return status


def preferences(facts, model, reply, state):
    text = reply.lower().replace("’", "'")
    city = facts.get("destination", "").lower().split(",")[0]
    def grounded(key):
        return [v.strip() for v in model.get(key, []) if isinstance(v, str)
                and 2 <= len(v.strip()) <= 100 and v.lower() in text and v.lower() != city]

    parts = clauses(reply)
    negative = r"\b(?:remove|drop|skip|avoid|no more|instead of|(?:don.t|do not) (?:want|include|add|suggest)|not interested in|no longer want|leave out|forget)\s+"
    rejection = r"\b(?:doesn.t make sense|does not make sense|no thanks|not keen|bad idea|rather not|dislike)\b"
    tentative = r"\b(?:maybe|perhaps|possibly|might|not sure about|if there.s time)\b"
    rejected = [p for p in parts if re.search(rejection, p, re.I)]
    tentative_parts = [p for p in parts if re.search(tentative, p, re.I)]
    for key, phrases in (("rejected", rejected), ("tentative", tentative_parts)):
        values = grounded(key) or [v[:100] for v in phrases]
        if values:
            facts[key] = unique([*facts.get(key, []), *values], 8)
    remove = re.search(negative, text)
    # Retractions remove an old requirement without making its opposite mandatory.
    withdrawn = {v.casefold() for v in grounded("remove")}
    for part in parts:
        if NEGATED.search(part.replace("’", "'")):
            for key in ("dietary", "accessibility", "transportation", "context", "interests", "requested_activities"):
                withdrawn.update(v.casefold() for v in facts.get(key, []) if v.casefold() in part.casefold())
    if withdrawn:
        for key in ("dietary", "accessibility", "transportation", "context", "food_preferences", "interests", "requested_activities", "avoid"):
            if key in facts:
                facts[key] = [v for v in facts[key] if v.casefold() not in withdrawn]
    excluded = list(facts.get("avoid", []))
    if remove or rejected or NEGATED.search(text) or re.search(r"\bno\b",text):
        excluded.extend(grounded("avoid"))
    for part in parts:
        match = re.search(negative, part, re.I)
        if match:
            for v in re.split(r",|\band\b", part[match.end():], flags=re.I):
                excluded.append(re.sub(r"^(?:the|any|to see|to visit|to do) ", "", v.strip().lower())[:100])
    excluded = unique(excluded, 12)
    if facts.get("tentative"):
        facts["tentative"] = [v for v in facts["tentative"]
                              if not any(re.search(rf"\b{re.escape(x)}\b", v, re.I) for x in excluded)]
    positive = [p for p in parts if p not in tentative_parts + rejected and not re.search(negative, p, re.I)
                and not (state.get("inquiry") and re.match(r"^(?:how|what|when|where|why|is|are|should|can|could|would|do you)\b", p, re.I))]
    # Scope negation to the individual preference, including coordinated clauses.
    positive = [part for part in positive if not NEGATED.search(part.replace("’", "'"))]
    affirmative = ". ".join(positive).lower()
    if excluded:
        if re.search(r"\b(?:actually|again|after all|bring back|add back)\b", affirmative):
            excluded = [v for v in excluded if not re.search(rf"\b{re.escape(v)}\b", affirmative, re.I)]
        facts["avoid"] = excluded

    def supported(value):
        v = value.casefold()
        return (v in affirmative and not any(term.casefold() == v for term in excluded)
                and not any(v in x.casefold() for x in grounded("tentative") + grounded("rejected")))

    # Food wishes are soft preferences, separate from dietary restrictions and required stops.
    foods = [v for v in grounded("food_preferences") if supported(v)]
    for part in positive:
        eating = re.search(r"\b(?:eat|eating|sample|taste|dine on|feast on)\s+(.+)", part, re.I)
        if eating and not re.search(r"\b(?:can.t|cannot|don.t|not|never)\b", part, re.I):
            for value in re.split(r",|\band\b", eating[1], flags=re.I):
                value = value.strip()
                if (2 <= len(value) <= 60 and len(value.split()) <= 5 and supported(value)
                        and not re.search(r"^(?:at|in|out|on|near|with|for|want|more|cheap|afford|local food\b)",value,re.I)):
                    foods.append(value)
    for key, pattern in {
        "dietary": r"\b(?:vegetarian|vegan|halal|kosher|gluten[- ]free|dairy[- ]free|pescatarian|nut[- ]free)\b",
        "transportation": r"\b(?:public trans(?:it|port(?:ation)?)|walking|walkable|cycling|biking|metro|taxis?|rental car|trains?|buses?)\b",
        "context": r"\b(?:study(?:ing)? abroad(?: student)?|students?|anniversary|honeymoon|birthday|young children|toddlers?|young kids|family trip)\b",
        "accessibility": r"\b(?:step[- ]free|wheelchair accessible)\b",
        "food_preferences": None,
    }.items():
        values = re.findall(pattern, affirmative) if pattern else foods
        if pattern:
            values.extend(v for v in grounded(key) if supported(v) and len(v.split()) <= 6
                          and not DATE_LANGUAGE.search(v) and not re.search(r"\d|\b(?:want|like|love|trip|budget|booked)\b",v,re.I))
        keep = facts.get(key, [])
        if values and re.search(r"\b(?:instead|rather than)\b", text) and key in ("pace","transportation"):
            keep = []
        if values or key in facts:
            facts[key] = unique((v for v in [*keep, *values] if v.lower() not in {x.lower() for x in excluded}), 8)
    for meal in ("lunch", "dinner"):
        flag = "separate " + meal
        if re.search(rf"\b(?:separate {meal}|{meal} (?:separately|anyway|after(?:wards)?|at a restaurant))\b", text):
            values = [x for x in facts.get("context", []) if x != flag]
            if not re.search(rf"(?:no|skip|don't want|don't need|do not want|do not need) (?:a )?{flag}", text):
                values.insert(0, flag)
            facts["context"] = values[:8]
    if re.search(r"breakfast (?:is )?included|(?:hotel|lodging|accommodation) includes breakfast", text):
        facts["context"] = unique(["breakfast included", *facts.get("context", [])], 8)
    text = affirmative
    pace = re.search(r"\b(?:relaxed|slower|slow|leisurely|fast|packed|busy|easygoing|unhurried|quiet|laid.back)\b", text)
    count = re.search(r"\b(one|two|three|four|[1-4])\s+(?:main\s+)?(?:activit(?:y|ies)|visits?|experiences?)\s+(?:daily|(?:per|a|each|every)\s+day)\b", text)
    if count:
        facts["activities_per_day"] = number(count[1])
    if pace:
        facts["pace"] = pace[0]
    elif model.get("pace") and model["pace"].lower() in text:
        facts["pace"] = model["pace"]
    if re.search(r"\b(?:hidden gems|iconic|mixed)\b", text.replace("-", " ")):
        facts["mode"] = re.search(r"\b(?:hidden gems|iconic|mixed)\b", text.replace("-", " "))[0].replace(" ", "_")
    reply = ". ".join(positive)
    text = reply.lower()
    requests = []
    action = r"(?:include|add|must[- ](?:see|visit)|want to (?:visit|see|do|take|try)|would like to (?:visit|see|do|take|try)|book a visit to)"
    for match in re.finditer(rf"\b{action}\s+(.+?)(?=\s+(?:from|on|for|with|in|starting|instead of|but|and (?:we|i|are|am|would|want|like|love))\b|[.!?\n]|$)", reply, re.I):
        if re.search(r"(?:don.t|not|never)\s*$", text[:match.start()]):
            continue
        for part in re.split(r",\s*|\s+and\s+", match[1], flags=re.I):
            requests.append(re.sub(r"^(?:(?:visit|see|do|take|try|a|an|the)\s+)+", "", part, flags=re.I))
    for match in re.finditer(r"\b(?:want|like|love|hoping for) (?:to (?:try|take|do|visit) )?(?:a |an |the )?([\w -]{2,48}? (?:class|tour|workshop|cruise|show|lesson|tasting|concert))\b", reply, re.I):
        requests.append(match[1])
    requests.extend(v for v in grounded("requested_activities") if supported(v))
    themes = re.findall(r"\b(?:classic sights|local experiences|local culture|classic sightseeing|local favorites|popular sights)\b", text)
    interests = [v for sentence in re.split(r"[.!?;\n]", reply) for v in stated_interests(sentence)]
    if interests:
        for part in positive:
            if match := re.fullmatch(r"want (?:to experience )?([\w -]+)", part, re.I):
                if not re.match(r"to\b", match[1], re.I):
                    interests.append(match[1])
    for value in grounded("interests"):
        if supported(value) and not any(re.search(rf"\b{re.escape(value)}\b", other,re.I) for other in interests):
            interests.append(value)
    # Keep grounded experience nouns distinct from broad cultural themes.
    if re.search(r"\bcultur(?:al activities|e)\b", affirmative):
        interests.append("local culture and traditions")
    for experience in re.findall(r"\b(?:aurora(?: borealis)?|northern lights|reindeer)\b", affirmative):
        requests.append(experience)
    if themes and not re.search(r"\b(?:avoid|skip|no|not|don.t)\b", text):
        interests = unique([*interests, *themes])
        requests = [value for value in requests if not any(t in value.lower() for t in themes)]
    if not interests and not re.search(r"\?|don.t|avoid|skip|remove", text):
        interests = re.findall(r"\b(?:museums?|art|history|nightlife|food tours|local food|hiking|cafés?|galleries|architecture|shopping|live music|cultural immersion|nature|local neighborhoods)\b", text)
    if (model.get("intent") != "change" and not re.search(r"\b(?:edit|change|changes|adjust|revise)\b", text)
            and not tentative_parts and not rejected and state.get("topic") == "interests" and not interests and not requests and not re.search(UNCERTAIN, text) and re.fullmatch(r"[\w &,-]{3,80}", text) and not re.search(r"\d|budget|cheap|affordable|hotel|booked|traveler|flexible|^yes|^sure|^ok|sounds good|go ahead", text)):
        interests = [reply]
    def valid(value):
        v = value.lower().strip()
        if (re.search(r"^(?:are|am|is|have|has|do|would|want|interested|like|prefer)\b|\b(?:and|or|in|to|some)$", v)
                or v in withdrawn
                or (v in {"culture","cultural"} and "local culture and traditions" in interests)):
            return False
        return (2 <= len(v) <= 100 and len(v.split()) <= 8 and not DATE_LANGUAGE.search(v)
                and not re.search(r"\b(?:friends?|family|partner|student|money|luxurious|couple|anniversary|days?|reasonably priced|i don.t know|no preference|surprise|airbnb|study abroad)\b", v) and v != city and not (city and re.search(rf"(?<!\w){re.escape(city)}(?!\w)", v))
                and not re.search(r"\b(?:budget|transportation|transport|lodging|costs?|activities|people|travellers?|travelers|we|our|destination|booked|airbnb|cheap|affordable|flexible|expensive|splurge|moderate|mid.range|luxury|solo|travel|vacation|trip|surprise me)\b|[$€£]", v)
                and not any(word.lower() in v for word in excluded)
                and not any(v == x.lower() for k in ("dietary","transportation","food_preferences","accessibility") for x in facts.get(k, [])))
    old = facts.get("requested_activities", [])
    stops = []
    for value in [*old, *requests]:
        if valid(value) and not re.fullmatch(r"(?:(?:small|local|independent|modern) )?(?:art|culture|museums?|history|galleries|cafés?|nightlife|local food|architecture|nature|shopping|sightseeing)", value, re.I) and not any(value.lower() in s.lower() or s.lower() in value.lower() for s in stops):
            stops.append(value.strip())
    if stops or old:
        facts["requested_activities"] = stops[:5]
    previous = facts.get("interests", [])
    if interests and re.search(r"\b(?:replace my interests|only interested)\b", text):
        previous = []
    if remove:
        previous = [part for v in previous for part in re.split(r"\s+and\s+", v)]
    combined = unique(v for v in [*previous, *interests] if valid(v) and v.lower() not in {x.lower() for x in stops})
    if facts.get("tentative"):
        confirmed = [*stops, *foods, *interests]
        facts["tentative"] = [v for v in facts["tentative"] if not any(
            x.lower() in affirmative and re.search(rf"\b{re.escape(x)}\b", v, re.I) for x in confirmed)]
    if facts.get("context"):
        facts["context"] = [x for x in facts["context"] if not any(
            x.lower() in v.lower() for v in combined + stops)]
    if combined or "interests" in facts:
        facts["interests"] = combined


def merge(current, model, reply, state, unsupported, *, agent=False):
    if agent and model.get("intent")=="ask":
        state["inquiry"] = True
        return dict(current), unsupported
    text = reply.lower().replace("’", "'").strip()
    facts = dict(current)
    topic = state.get("topic")
    question = bool(re.search(r"(?:^|[.!?]\s+)(?:how|what|when|where|why|is|are|should|can|could|would|do you)\b", text) and "?" in text)
    question = question or (model.get("intent") == "ask" and text.endswith("?"))
    inquiry = question and not re.search(r"\b(?:add|include|change|make|remove|replace|plan|book|skip)\b", text.split(".")[-1])
    state["inquiry"] = inquiry
    state.pop("stay_reply", None)
    if inquiry and current and len(clauses(reply)) == 1:
        return facts, unsupported
    proposed = {k: model[k] for k in ("destination", "zone") if k in model}
    if proposed.get("destination", "").lower() not in text:
        proposed.pop("destination", None)
    if not proposed.get("destination"):
        proposed.pop("destination", None)
    if agent and topic=="zone" and current.get("destination"):
        from .planning import territory_zones
        country = [k for k in territory_zones() if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", text)]
        if len(country)==1 and "," not in proposed.get("destination",""):
            proposed["destination"] = current["destination"].partition(",")[0]+", "+country[0].title()
    recover_destination(current, proposed, reply)
    if re.search(r"\btroms[øo],?\s+norway\b", text):
        proposed.update(destination="Tromsø, Norway", zone="Europe/Oslo")
    candidate = proposed.get("destination")
    if candidate and not (topic!="zone" and current.get("destination") and candidate.lower() != current["destination"].lower()
                          and not re.search(r"\b(?:destination|instead|change|switch|actually|going to|trip to|rather)\b", text)):
        if candidate.lower() != current.get("destination", "").lower():
            facts.pop("zone", None)
            if current.get("destination") and candidate.partition(",")[0].casefold()!=current["destination"].partition(",")[0].casefold():
                facts.pop("requested_activities", None)
                facts.pop("lodging_booked", None)
                facts.pop("lodging_status", None)
        facts["destination"] = candidate
    if proposed.get("zone") and (candidate == facts.get("destination") or topic == "zone") and (
            "zone" not in facts or proposed["zone"].lower() in text):
        try:
            ZoneInfo(proposed["zone"])
            facts["zone"] = proposed["zone"]
        except (ValueError, ZoneInfoNotFoundError):
            pass
    if model.get("conflict") == "destination" and re.search(r"\bor\b", text):
        state["choose_city"] = True
    elif candidate:
        state.pop("choose_city", None)
    size = group_size(text, topic, model, state)
    if size is not None:
        if agent and size!=current.get("party_size"):
            state.get("notes",{}).pop("party_description",None)
        facts["party_size"] = size
    today = datetime.now(ZoneInfo(facts.get("zone", "UTC"))).date()
    update_dates(facts, model, text, state, today)
    if re.search(r"\bfamily of\b", text):
        facts["family_trip"] = True
    if (agent and facts.get("start") and not facts.get("end") and not state.get("invalid_date")
            and (model.get("start")==model.get("end")==facts["start"]
                 or (re.search(rf"\bon (?:{MONTH_PATTERN})\.?\s+\d",text) and not re.search(r"\b(?:from|until|through|days?|nights?)\b",text)))):
        facts["end"] = facts["start"]
    status = accommodation(text, model,agent=agent)
    state["stay_reply"] = status
    if status:
        facts.pop("stay_type", None)
        facts["lodging_status"] = status
        if status in {"needed","booked"}:
            facts["lodging_booked"] = status == "booked"
        else:
            facts.pop("lodging_booked", None)
    if facts.get("lodging_status") == "needed" and not NEGATED.search(text):
        types = set(re.findall(r"\b(hotel|apartment|hostel)s?\b", text))
        if len(types) == 1:
            facts["stay_type"] = types.pop()
    if topic == "transport" and re.match(r"(?:yes|sure|okay|ok)\b", text) or re.search(r"(?:transport\w*|transit).{0,20}(?:separate|out)|(?:exclude|don't include|separate).{0,12}transport", text):
        facts["include_transport"] = False
    elif re.search(r"(?:include|cover|budget for) (?:the )?(?:transport\w*|transit)", text):
        facts["include_transport"] = True
    if agent:
        agent_preferences(facts,model,reply,state)
    else:
        preferences(facts, model, reply, state)
    update_spending(facts, current, reply, model, state)
    if (agent and current.get("budget_style") and current.get("total_budget_per_person")!=facts.get("total_budget_per_person")
            and facts.get("total_budget_per_person") and not any(
                re.search(rf"\b(?:{pattern})\b",text) for pattern in STYLES.values())):
        facts.pop("budget_style",None)
    if agent and model.get("budget_style") and model.get("budget_quote","").strip() and (
            model["budget_quote"].casefold() in reply.casefold()):
        facts["budget_style"] = model["budget_style"]
    if topic in ("interests", "budget") and re.fullmatch(r"(?:yes|sure|ok|okay|sounds good|go ahead)[.!]?", text):
        if topic == "interests":
            state["discovery"] = True
        else:
            facts.setdefault("budget_style", "flexible")
    if re.search(UNCERTAIN, text):
        if topic == "budget" or not topic or "surprise me" in text:
            facts.setdefault("budget_style", "flexible")
        if topic != "budget" or "surprise me" in text:
            state["discovery"] = True
    proposed_constraints = list(model.get("unsupported_requirements", []))
    withdrawn = list(model.get("withdrawn_requirements", []))
    for clause in re.split(r"[.!?;]|,\s+|\band\b" if agent else r"[.!?;]", text):
        for kind in ("dietary", "accessibility"):
            evidence = {"kind": kind, "quote": clause.strip()[:240]}
            if re.search(CONSTRAINT_EVIDENCE[kind][1], clause):
                proposed_constraints.append(evidence)
                withdrawn.append(evidence)
    unsupported = update_interview_constraints(unsupported, proposed_constraints, withdrawn, text)
    for label, verb in (("arrival_time", r"arriv(?:al|ing|e|es)|land(?:ing|s)?"),
                        ("departure_time", r"depart(?:ure|ing|s)?|leav(?:e|ing)|fly out")):
        pattern = rf"\b(?:{verb})\s+(?:(?:at|by|is)\s+)?([01]?\d|2[0-3])(?::([0-5]\d))?\s*([ap]\.?m\.?)?(?![\w:])"
        for match in re.finditer(pattern, text):
            hour, minute, period = match.groups()
            hh = int(hour)
            if period and 1 <= hh <= 12:
                hh = hh % 12 + (12 if period.startswith("p") else 0)
            elif period or minute is None:
                continue
            facts[label] = f"{hh:02d}:{minute or '00'}"
    return facts, unsupported


def next_step(f, unsupported, state):
    if unsupported:
        issue = CONSTRAINT_EVIDENCE[unsupported[0]][0]
        return "restriction", f"I can’t verify a {issue} from these sources. Is that essential, or would you like suggestions to check yourself?"
    city = f.get("destination")
    if state.get("choose_city"):
        return "destination", "Which of those destinations should we plan first?"
    if not city:
        return "destination", "Where are you thinking of going?"
    if not f.get("zone"):
        return "zone", f"Which country or region is {city} in? That’ll help me plan around local hours."
    if state.get("invalid_date"):
        return "dates", "Those dates don’t line up on the calendar. Which dates work for you?"
    if not f.get("start"):
        if f.get("duration_days"):
            return "start", f"When would you like your {f['duration_days']}-day trip to start?"
        return "dates", f"When are you thinking of visiting {city}, and for how long?"
    if not f.get("end"):
        return "end", "How many days would you like to spend there?"
    days = (date.fromisoformat(f["end"]) - date.fromisoformat(f["start"])).days + 1
    if not 1 <= days <= 10:
        return "dates", "I can plan up to ten days at a time. Which dates should we start with?"
    if f.get("duration_days") not in (None, days):
        return "duration", f"Those dates span {days} days including arrival and departure. Should I keep the dates or plan for {f['duration_days']} days?"
    if state.get("party_conflict"):
        return "party", "I heard two possible group sizes. How many people should I include in total?"
    if not 1 <= f.get("party_size", 0) <= 12:
        return "party", ("I can plan for up to 12 people. How many should I include?" if "party_size" in f
                         else "Who’s coming along, or is this a solo trip?")
    if f.get("include_transport"):
        return "transport", "I can plan around how you like to get around, but I can’t price fares reliably. Can we keep transportation separate from the budget?"
    if state.get("invalid_amount"):
        return "amount", "Could you restate the budget with the lower amount first and the currency?"
    if state.get("mixed_currency"):
        return "currency", "Those amounts use different currencies. What limits should I use in one currency?"
    if f["party_size"] > 1 and any(not spec["basis"] for spec in state.get("limits", {}).values()):
        return "basis", "Is that amount for each person or for the whole group?"
    if state.get("limits") and not f.get("currency"):
        return "currency", "Which currency should I use for your budget?"
    total = f.get("total_budget_per_person")
    if total is not None and sum(map(Decimal, f["budgets"].values())) > Decimal(total):
        return "amount", "The category amounts add up to more than your overall limit. Which amount should change?"
    if not (f.get("budget_style") or f.get("spending") or f["budgets"] or total is not None):
        return "budget", BUDGET_QUESTION
    if not (f.get("food_preferences") or f.get("interests") or f.get("requested_activities") or state.get("discovery")):
        return "interests", INTEREST_QUESTION + " You can also build now and adjust as we go."
    return "review", ""


def review_action(text, topic, inquiry):
    """Only standalone assent to a proposed plan can trigger a live search."""
    words = " ".join(text.casefold().replace("’", "'").split()).strip(".,! ")
    if re.fullmatch(r"no(?: thanks)?|not yet|wait|hold (?:on|off)|maybe later|stop", words):
        return "pause"
    words = re.sub(r"[, ]+(?:please|thanks|thank you)$", "", words)
    words = re.sub(r"^(?:yes|yeah|yep|sure|ok(?:ay)?|please)[,.! ]+", "", words)
    if re.fullmatch(r"(?:go ahead and )?(?:build|generate|create|make|plan)"
                    r"(?: (?:my|our|the|this))?(?: (?:itinerary|plan|trip|it|preview))?(?: now)?", words):
        return "preview"
    if topic in {"review", "interests"} and words in {"go ahead", "let's do it"}:
        return "preview"
    if topic not in {"review", "interests"} or inquiry:
        return None
    if re.fullmatch(r"yes|yeah|yep|sure|ok(?:ay)?|perfect|great|go ahead|let's do it|"
                    r"(?:that |it |this |everything |the plan )?(?:looks|sounds|seems) "
                    r"(?:good|great|perfect|right)(?: to (?:me|us))?|"
                    r"(?:that |this |it )?works for (?:me|us)|i approve|confirmed", words):
        return "preview"
    return None


def respond(f, state, model, prior, prompt, reply):
    topic = state["topic"]
    if state.get("inquiry") and "budget" in reply.lower() and (spec := state.get("limits", {}).get("overall")) and spec["basis"] and f.get("party_size"):
        return "Your budget is " + budget_text(spec, f.get("currency"), f["party_size"]) + "."
    if not state.get("inquiry") and prior.get("facts") == f:
        if state.get("stay_reply") == "needed" and not f.get("stay_type"):
            return "I’ll include accommodation options. Would you prefer a hotel or an apartment?"
        if (model.get("intent") == "change" and topic == "review") or re.search(r"\b(?:make changes|edit|change|adjust|revise)\b",reply,re.I):
            return "Of course! What would you like to change?"
    note = model.get("advisor_note", "").strip()
    if (len(note.split()) > 42 or re.search(r"\b(?:during|includes?|included|part of|comes with|provides?|will be)\b", note, re.I)
            or any(set(re.findall(r"\w{4,}", note.lower())) & set(re.findall(r"\w{4,}", phrase.lower()))
                   for phrase in f.get("rejected", []))):
        note = ""
    if (re.search(r"[?$€£]|\d|https?://|\b(?:please provide|i still need|required fields|missing information|"
                  r"i.ll (?:check if|verify|book)|guaranteed|available|confirmed|open daily|free entry|reservation|booked for you|as an ai|"
                  r"iana|timekeeping|time zone|timezone|extraction|schema|json|budget split)\b", note, re.I)
            or any(note and note in pair["planner"] for pair in prior.get("history", []))):
        note = ""
    if re.match(r"^(?:prioritize|prioritise|consider|focus on|recommend|suggest|include|ensure|plan for|user |the traveler|the user)", note, re.I):
        note = ""
    if state.get("inquiry") and not note:
        if re.search("activit|suggest|recommend|do there|worth|see", reply, re.I):
            note = "I’d pair a museum or landmark with a neighborhood walk and a market lunch. That gives you time to explore without packing the day."
        elif re.search("transit|transport|metro|walk|around|train", reply, re.I):
            note = "I’d group stops by neighborhood and use public transit for the longer stretches. Check routes and fares for your dates."
        elif re.search("stay|lodging|hotel", reply, re.I):
            note = "I’d choose a base close to the places you most want to visit, then compare the room rate with the time you’d spend commuting."
        else:
            note = "I can’t confirm that from the trip details alone. I’d check the latest local information before making plans around it."
    city = f.get("destination")
    old = prior.get("facts", {})
    if note and note[-1] not in ".!?":
        note += "."
    if not note and "student" in " ".join(f.get("context", [])) and f.get("budget_style") == "budget-conscious" and not old:
        note = "I’ll look for free sights. It’s worth checking whether your student ID qualifies for discounts."
    if not note and f.get("budget_style") and f.get("budget_style") != old.get("budget_style"):
        note = {"budget-conscious": "I’ll look for inexpensive local meals and free sights where they fit.",
                "moderate": "I’ll balance good value with a few memorable stops.",
                "high": "I’ll look for special experiences and upscale dining.",
                "flexible": "I’ll focus on what you enjoy and keep an eye on value."}[f["budget_style"]]
    if not note and city and city != old.get("destination") and topic != "dates":
        note = f"Let’s plan around {city}."
    if not note and f.get("interests") and f.get("interests") != old.get("interests"):
        note = f"I’ll make room for {f['interests'][0]}."
    if not note and old.get("party_size") and old.get("party_size") != f.get("party_size"):
        note = f"I’ll update the plan for {f['party_size']}."
    if topic == "review":
        if f.get("total_budget_per_person") is not None and (f.get("total_budget_per_person") != old.get("total_budget_per_person") or not prior.get("trip")):
            note = (note + " " if note else "") + f"I’ll use your {f.get('currency', 'USD')} {Decimal(f['total_budget_per_person']):.2f} per-person total."
        if not f.get("interests") and not f.get("requested_activities"):
            note += " I’ll mix classic sights with neighborhood discoveries."
        if "lodging_booked" not in f and not prior.get("trip"):
            note += " I’ll leave lodging out for now unless you’d like help finding a stay."
        if state.get("inquiry"):
            prompt = "Say “build it” when you’re ready."
        elif prior.get("preview_requested"):
            prompt = "Should I build a new itinerary with those changes?"
        elif prior.get("state", {}).get("topic") == "review":
            prompt = "Shall I build it now?" if old != f else "You can say “build it” or tell me what to change."
        else:
            prompt = f"Shall I build your itinerary for {city}?"
    elif prior.get("state", {}).get("topic") == topic and not state.get("party_conflict"):
        prompt = {"party": "How many people should I plan for, including you?",
                  "zone": "Which nearby major city shares the destination’s local time?",
                  "restriction": "I can’t guarantee that requirement. I’ll keep it in place unless you explicitly make it optional.",
                  "dates": "A start date and the number of days would work too.",
                  "budget": "A rough spending style is enough. Should I keep it flexible?",
                  "interests": "Would you like me to pick a mix of popular sights and local favorites?",
                  "basis": "Should I divide that amount among everyone traveling?"}.get(topic, prompt)
    # Accept a model question only if it addresses a genuinely unresolved topic.
    question = model.get("question", "").strip()
    signals = {
        "party": r"how many (?:people|travell?ers|of you)|who.*(?:join|coming|travel)|group size|solo",
        "dates": r"dates|when|how long|how many days",
        "start": r"when|start date",
        "end": r"how long|how many days|end date|until when",
        "budget": r"budget|spend|affordable|mid.range",
        "destination": r"where|destination|city",
    }
    matches = {k for k,v in signals.items() if re.search(v,question,re.I)}
    if (topic in matches and not matches - ({"dates","start","end"} if topic in ("dates","start","end") else {topic})
            and question.endswith("?") and question.count("?")==1 and len(question.split()) <= 23
            and not re.search(r"\d|[$€£]|https|\band\b|please provide|required|missing|already|again|time ?zone",question,re.I)
            and not state.get("party_conflict") and not state.get("invalid_date")
            and not any(question in pair["planner"] for pair in prior.get("history", []))):
        prompt = question
    if state.get("extraction") == "unavailable" and (old == f or not f.keys() - {"budgets"}):
        if not old:
            return "I couldn’t process that message just now. Your text is still here. Try sending it again in a moment."
        return "I couldn’t process that message just now. I’ve kept your trip details. Try again in a moment."
    if state.get("extraction") == "unavailable" and topic == prior.get("state", {}).get("topic") and not state.get("inquiry"):
        return "I’ve kept the details I could confirm. I couldn’t interpret the whole message this time."
    if state.get("inquiry") and note and (topic == "review" or prior.get("state", {}).get("topic") == topic):
        prompt = ""
    if topic == "review" and state.get("extraction") == "partial" and old == f and prior.get("state", {}).get("topic") == topic and not state.get("inquiry"):
        return "I’m not sure I caught the change. I’ve kept the details we agreed on."
    if topic == "review" and old == f and not state.get("inquiry"):
        prompt = "What would you like to change?"
    return " ".join((note + " " + prompt).split())

def review_summary(facts, state):
    """Compare visible details only. Keep the normalized planning data intact."""
    start, end = (date.fromisoformat(facts[k]) for k in ("start", "end"))
    days = (end - start).days + 1
    span = f"{start:%B} {start.day}"
    if start.year != end.year:
        span += f", {start.year}"
    if days > 1:
        span += "–" + (f"{end:%B} " if start.month != end.month else "") + str(end.day)
    span += f", {end.year} · {days} {'day' if days == 1 else 'days'}"
    size = facts["party_size"]
    if days > 1:
        span += f", {days-1} {'night' if days == 2 else 'nights'}"
    party = f"Family of {size}" if facts.get("family_trip") else "Solo trip" if size == 1 else f"{size} people"
    rows = [["Destination", facts["destination"]], ["Dates", span], ["Travelers", party]]
    for key, label in (("arrival_time", "Arrival"), ("departure_time", "Departure")):
        if facts.get(key):
            rows.append([label, facts[key] + " local time"])
    styles = {"moderate": "Mid-range", "high": "High-end", "flexible": "Flexible",
              "budget-conscious": "Budget-conscious"}
    limits = facts.get("daily_limits", {})
    amounts = {**facts.get("budgets", {}), "overall": facts.get("total_budget_per_person")}
    for category, label in (("overall", "Budget"), ("activities", "Activities"),
                            ("food", "Dining"), ("lodging", "Stay budget")):
        style = facts.get("budget_style") if category == "overall" else facts.get("spending", {}).get(category)
        parts = [styles[style]] if style in styles else []
        amount = limits.get(category, amounts.get(category))
        if spec := state.get("limits", {}).get(category):
            parts.append(budget_text(spec, facts.get("currency"), size))
        elif amount is not None:
            price = f"{facts.get('currency', 'USD')} {Decimal(amount):,.2f}"
            scope = "per person per day" if category in limits else "per-person total"
            parts.append(f"{price} {scope}")
        if parts:
            rows.append([label, " · ".join(parts)])
    if facts.get("lodging_status") == "excluded":
        stay = "Arranging independently"
    elif "lodging_booked" in facts:
        stay = "Already booked" if facts["lodging_booked"] else "Accommodation needed"
    else:
        stay = "I’ll leave stays out unless you’d like suggestions"
    if facts.get("stay_type") and facts.get("lodging_status") == "needed":
        stay += " · " + facts["stay_type"].title()
    rows.append(["Accommodation", stay])
    for key, label in (("interests", "Interests"), ("requested_activities", "Requested experiences"),
                       ("food_preferences", "Foods to try"), ("transportation", "Getting around"),
                       ("dietary", "Dining preferences"), ("accessibility", "Access needs"),
                       ("tentative", "Possibilities"), ("rejected", "Suggestions declined"),
                       ("avoid", "Leave out"), ("context", "About your trip")):
        if facts.get(key):
            labels = {"aurora": "Northern Lights viewing", "aurora borealis": "Northern Lights viewing",
                      "northern lights": "Northern Lights viewing", "reindeer": "Reindeer experiences"}
            rows.append([label, ", ".join(labels.get(x.casefold(), x) for x in facts[key])])
    if count := facts.get("activities_per_day"):
        rows.append(["Daily plan", f"{count} {'activity' if count == 1 else 'activities'} plus meals"])
    pace = facts.get("pace")
    focus = {"hidden_gems": "Hidden gems", "iconic": "Classic sights"}.get(facts.get("mode"))
    if pace or focus:
        rows.append(["Travel style", " · ".join(x for x in (focus, f"{pace} pace" if pace else None) if x)])
    city = facts["destination"]
    # Sentence case only the first character so names and acronyms keep their spelling.
    rows = [[key, value[:1].upper() + value[1:]] for key, value in rows]
    visible = [city, rows]
    previous = state.get("shown_summary")
    if previous == visible:
        return None
    state["shown_summary"] = visible
    title = "Here is a summary of your requests"
    question = "Would you like me to build the itinerary or change anything first?"
    if not facts.get("interests") and not facts.get("food_preferences") and not facts.get("requested_activities") and not focus:
        question = "Shall I build a mix of classic sights and local favorites, or do you have something else in mind?"
    if previous and state.get("stay_reply") == "needed" and not facts.get("stay_type"):
        question = "I’ll include accommodation options. Would you prefer a hotel or an apartment?"
    return {"title": title, "rows": rows, "question": question}


def revision_intent(message):
    """Limit the offline experiment to individual stop changes."""
    text = message.strip().casefold()
    if re.match(r"^(why|what|when|where|how|is|does|did)\b", text) or re.search(
            r"\b(?:do not|don't|never|don't want to|don't need to)\b", text):
        return None
    actions = {action for action,pattern in (
        ("move",r"\b(move|reschedule|shift)\b"),
        ("replace",r"\b(replace|swap|substitute)\b"),
        ("remove",r"\b(remove|delete|drop)\b")) if re.search(pattern,text)}
    return actions.pop() if len(actions)==1 else None


def agent_preferences(facts, model, reply, state):
    """Interpret polarity in the model, verify spans against the current turn."""
    from .venue_record import fold
    raw = " ".join(reply.casefold().split())
    def cited(key):
        return [x.strip() for x in model.get(key,[]) if isinstance(x,str) and 1<=len(x.strip())<=100
                and " ".join(x.casefold().split()) in raw]

    def key_for(value):
        # Compare cited spans without changing the traveler's displayed wording.
        from .day_plan import words
        return (frozenset(words(value)) or fold(value)) if fold(value).isascii() else fold(value)

    retract = {fold(v) for v in cited("remove")}
    withdrawn = {key_for(v) for v in cited("remove")}
    # Notes cannot replay the free-form transcript alongside corrected fields.
    notes = {k:v for k,v in state.get("notes",{}).items() if k in NOTE_FIELDS and fold(v) not in retract}
    for key in NOTE_FIELDS:
        value = model.get(key)
        if (isinstance(value,str) and 0<len(value.strip())<=100 and value.casefold() in raw
                and fold(value) not in retract and not any(
                    model.get(k) and fold(model[k]) in fold(value)
                    for k in ("budget_quote","lodging_quote","party_quote"))):
            notes[key] = value.strip()
    state["notes"] = notes
    facts["context"] = list(dict.fromkeys(notes.values()))
    pace = model.get("pace")
    if isinstance(pace,str) and pace.strip() and pace.casefold() in raw:
        facts["pace"] = pace.strip()
    positive = {fold(v) for k in ("interests","requested_activities","food_preferences") for v in cited(k)}
    negative = {fold(v) for k in ("avoid","rejected","tentative") for v in cited(k)}
    for key in ("avoid","rejected","tentative","interests","requested_activities",
                "food_preferences","dietary","accessibility","transportation"):
        superseded = retract | (positive-negative if key in ("avoid","rejected","tentative") else set())
        prior = [v for v in facts.get(key,[]) if fold(v) not in superseded]
        values = [v for v in cited(key) if fold(v) not in retract]
        if key=="dietary":
            values.extend(v for v in cited("food_preferences") if fold(v) not in retract
                          and re.fullmatch(CONSTRAINT_EVIDENCE["dietary"][1],v,re.I))
        if key in {"interests","requested_activities","food_preferences"}:
            excluded = {fold(v) for k in ("avoid","rejected","tentative") for v in facts.get(k,[])}
            values = [v for v in values if fold(v) not in excluded]
            prior = [v for v in prior if fold(v) not in excluded]
        if prior or values or key in facts:
            cap = 5 if key in ("interests","requested_activities") else 12 if key=="avoid" else 8
            facts[key] = unique([*prior,*values],cap)

    seen = withdrawn | {key_for(v) for k in ("avoid","rejected","tentative") for v in facts.get(k,())}
    for field in ("requested_activities","food_preferences","interests"):
        kept = []
        for value in facts.get(field, ()):
            label = key_for(value)
            if label in seen:
                continue
            if field == "food_preferences":
                from .spending import CATEGORIES
                # A dining price preference is not a dish to tick off.
                if any(re.fullmatch(rf"(?:{pattern})(?: local)? (?:{CATEGORIES['food']})",fold(value))
                       for pattern in STYLES.values()):
                    continue
            seen.add(label)
            kept.append(value)
        if field in facts:
            facts[field] = kept


def coordinated_schema():
    schema = extraction_schema(agent=True)
    # Keep routine decisions explicit on the wire. Null leaves prior facts intact.
    del schema["properties"]["question"]
    schema["properties"]["advisor_note"] = dict(type="string",minLength=1,maxLength=320)
    schema["required"].append("advisor_note")
    for name in ("start","end","duration_days","intent","budget_style","lodging_status"):
        field = schema["properties"][name] = dict(schema["properties"][name])
        field["type"] = [field.get("type","string"),"null"]
        if "enum" in field:
            field["enum"].append(None)
        schema["required"].append(name)
    limit = dict(category=dict(enum=["overall","food","activities","lodging"]),
                 amount=dict(type="string",maxLength=24), basis=dict(enum=["person","group","unknown"]),
                 daily=dict(type="boolean"),strict=dict(type="boolean"))
    schema["properties"].update(
        limits=dict(type="array",maxItems=4,items=dict(type="object",properties=limit,
                    required=list(limit),additionalProperties=False)),
        clear_limits=dict(type="array",items=limit["category"],maxItems=4),
        public_searches=dict(type="array",maxItems=8,items=dict(type="object",additionalProperties=False,
            properties=dict(topic=dict(type="string",maxLength=100),terms=dict(type="string",maxLength=110)),
            required=["topic","terms"])),
        discovery=dict(type="boolean"),family_trip=dict(type="boolean"),
        arrival_time=dict(type="string"),departure_time=dict(type="string"),
        activities_per_day=dict(type="integer",minimum=1,maximum=4),
        include_transport=dict(type="boolean"),mode=dict(enum=["hidden_gems","mixed","iconic"]),
        stay_type=dict(enum=["hotel","hostel","apartment"]))
    schema["required"].append("public_searches")
    return schema


def coordinated_merge(current, changes, state, unsupported):
    """Apply a typed delta. Only the model sees and interprets traveler prose."""
    from .spending import calculate_limits
    facts = dict(current)
    state["inquiry"] = changes.get("intent") == "ask"
    state["problem"] = changes.get("ambiguity") or ""
    if changes.get("destination") and changes["destination"].casefold() != current.get("destination","").casefold():
        facts.pop("zone", None)
        state.pop("zone_checked", None)
        state.pop("public_searches",None)
    for k in ("destination","zone","party_size","start","end","duration_days","pace","budget_style",
              "arrival_time","departure_time","activities_per_day","mode","lodging_status","stay_type",
              "include_transport","family_trip"):
        if k in changes and changes[k] != "":
            facts[k] = changes[k]
    if facts.get("zone"):
        try:
            ZoneInfo(facts["zone"])
        except (ValueError,ZoneInfoNotFoundError):
            facts.pop("zone")
    if changes.get("lodging_status"):
        status = changes["lodging_status"]
        facts.pop("lodging_booked",None)
        if status in ("needed","booked"):
            facts["lodging_booked"] = status == "booked"
        if status != "needed":
            facts.pop("stay_type",None)
    if "end" in changes:
        if "duration_days" not in changes:
            facts.pop("duration_days",None)
    elif facts.get("start") and facts.get("duration_days"):
        facts["end"] = (date.fromisoformat(facts["start"])+timedelta(days=facts["duration_days"]-1)).isoformat()
    notes = state.setdefault("notes",{})
    removed = {x.casefold() for x in changes.get("remove",[])}
    for k in NOTE_FIELDS:
        if notes.get(k,"").casefold() in removed:
            notes.pop(k,None)
        if changes.get(k):
            notes[k] = changes[k]
    facts["context"] = list(dict.fromkeys(notes.values()))
    if "discovery" in changes:
        state["discovery"] = changes["discovery"]
    for k in ("requested_activities","interests","food_preferences","dietary","accessibility",
              "transportation","avoid","tentative","rejected"):
        values = [v for v in facts.get(k,[]) if v.casefold() not in removed]
        values.extend(changes.get(k,[]))
        if values or k in facts:
            facts[k] = list(dict.fromkeys(values))
    # Carry forward unmodified topics. An empty delta does not withdraw a plan.
    plan = {s["topic"].casefold():s for s in changes.get("public_searches",[])}
    for item in state.get("public_searches",[]):
        topic = item["topic"].casefold()
        if topic in removed or (topic=="dining" and any(
                current.get(k,[])!=facts.get(k,[]) for k in ("food_preferences","dietary","avoid"))):
            continue
        plan.setdefault(topic,item)
    state["public_searches"] = list(plan.values())
    withdrawn = {v["kind"] for v in changes.get("withdrawn_requirements",[])}
    unsupported = [u for u in unsupported if u not in withdrawn]
    unsupported.extend(u["kind"] for u in changes.get("unsupported_requirements",[]) if u["kind"] not in unsupported)
    specs = state.setdefault("limits",{})
    updates = changes.get("limits",[])
    clearing = changes.get("clear_limits",[])
    if (changes.get("currency") and facts.get("currency") not in (None,changes["currency"])
            and set(specs)-set(clearing)-{v["category"] for v in updates}):
        state["mixed_currency"] = True
    else:
        if changes.get("currency"):
            facts["currency"] = changes["currency"]
            state.pop("mixed_currency",None)
        for k in clearing:
            specs.pop(k,None)
        for item in updates:
            spec = dict(item)
            if spec["basis"]=="unknown":
                spec["basis"]=None
            specs[spec.pop("category")] = spec
        if changes.get("budget_basis"):
            for spec in specs.values():
                if not spec["basis"]:
                    spec["basis"]=changes["budget_basis"]
    calculate_limits(facts,specs)
    return facts,unsupported
