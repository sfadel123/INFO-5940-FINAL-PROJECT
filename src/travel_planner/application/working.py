"""Server-owned proposals. Never trust a schedule sent back by a browser."""
from copy import deepcopy
from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo
import re

from .admission import venue_key
from .chat_edits import resolve
from .day_plan import layout, candidates_from, candidate_price
from .day_review import annotate
from .estimates import breakdown
from .outlook import outlook
from .planning import validate_proposal
from .research import normalized
from .stop_info import describe
from .trip_views import activity_id
from ..currency.costs import usd_per_unit, display_cents
from ..contracts import Category


def day_of(a):
    return date.fromisoformat(a["starts_at"][:10])


def identify(text, rows, prefs, focus):
    days = [prefs.start+timedelta(days=i) for i in range((prefs.end-prefs.start).days+1)]
    subset = [d for i,d in enumerate(days,1) if re.search(
        rf"\b(?:{d:%A}|{d:%a}|day {i}|{d.isoformat()})\b",text,re.I)]
    choices = [a for a in rows if not subset or day_of(a) in subset]
    num = re.search(r"(?:stop |#)(\d+)\b",text)
    if num:
        return [a for i,a in enumerate(rows,1) if i==int(num[1]) and a in choices]
    exact = [a for a in choices if normalized(a["title"]) in normalized(text)]
    if exact:
        return exact
    for token, category in (("lunch","Lunch"),("dinner","Dinner"),("brunch","Brunch")):
        if re.search(rf"\b{token}\b",text):
            choices = [a for a in choices if a["slot"]==category]
    if re.search(r"restaurant|meal|dining",text):
        choices = [a for a in choices if a["category"]=="food"]
    elif re.search(r"activity|experience|sight",text):
        choices = [a for a in choices if a["category"]=="activities"]
    words = set(normalized(text).split()) - set("a the i want can we on change replace instead different too to for is at that you an of in and this".split())
    hits = [a for a in choices if words.intersection(normalized(a["title"]+" "+a["characteristics"]["subtype"]).split())]
    choices = hits or choices
    if not subset and focus and any(a["event_uid"]==focus for a in choices):
        return [a for a in choices if a["event_uid"]==focus]
    return choices


def revise(trips, owner, key, details, plan, report, message, focus=None):
    text = message.lower().strip()
    prefs = trips._preferences(details)
    rows = plan["activities"]
    if not all(a.get("characteristics") for a in rows):
        return dict(message="This older itinerary lacks scheduling evidence. Start a new draft to compare alternatives.")
    sources = details["evidence"]
    snap = details.get("rate_snapshot") or {}
    rates = {k:Decimal(v) for k,v in snap.get("rates",{}).items()}
    rate_day = date.fromisoformat(snap["date"]) if snap else None
    rate = usd_per_unit(prefs.currency,rates)
    today = datetime.now(ZoneInfo(prefs.zone)).date()
    if not rate or rate_day and not 0 <= (today-rate_day).days <= 7:
        raise ValueError("The conversion snapshot needs refreshing before edits. Your itinerary is unchanged.")
    requested = details.get("requested_activities",[])
    candidates = candidates_from([dict(source_id=a["source_id"],venue=a["title"],
        hours_quote=a.get("hours_quote"),price_quote=a.get("price_quote")) for a in rows],
        sources,details["baseline"],prefs,requested)
    used = {venue_key(a["title"]) for a in rows}

    def protected(a):
        return (day_of(a)<today or any(a.get(k) for k in ("locked","booked","completed","reservation_id"))
                or report.get("reports",{}).get(activity_id(a),{}).get("visited"))

    def place(fixed, candidate, day, slot, early=0, late=1320):
        if not prefs.start <= day <= prefs.end or day < today:
            return
        service = {"Lunch":13,"Dinner":19}.get(slot)
        trial = layout(prefs,[dict(deepcopy(candidate), _targeted=True)],sources,owner,key,datetime.fromisoformat(plan["retrieved_at"]),
                       rates,rate_day,rate,trips.cached_place,fixed=fixed,on_day=day,service=service,
                       earliest=early,latest=late)
        items, result, flags, evidence, costs, _ = trial
        if len(result)!=len(fixed)+1 or result[-1]["slot"]!=slot:
            return
        validate_proposal(prefs,owner,key,items,evidence,{k:v or [None] for k,v in costs.items()},flags,budget_rate=rate)
        new = result[-1]
        new.pop("_targeted", None)
        new["intro"] = describe(new,prefs.destination,sources)
        return new

    def relocate(a, fixed, target, earliest=0):
        candidate = {**a, "stated_minutes":a["duration_minutes"]}
        if a.get("price_basis") and a.get("price_quote"):
            candidate["price_quote"] += " per person"
        new = place(fixed,candidate,target,a["slot"],earliest)
        if not new:
            return None
        return {**a, "starts_at":new["starts_at"],"ends_at":new["ends_at"],
                "event_sequence":a.get("event_sequence",0)+1,"covers":new["covers"],"replaces":new["replaces"]}

    def finish(updated, summary, target=None):
        updated.sort(key=lambda a:a["starts_at"])
        for a in updated:
            a.pop("context_note",None)
        empty = annotate(updated,details)
        result = dict(plan)
        for name in rows[0]:
            if name!="rate_date":
                result.pop(name,None)
        result.update(updated[0])
        from .establishments import meal_gaps
        result["activities"] = updated
        result["meal_gaps"] = meal_gaps(prefs,updated)
        result.pop("day_review",None)
        result["planning_ranges"] = outlook(prefs,updated,sources,rates,rate,candidate_price)
        result["cost_summary"] = breakdown(prefs,updated,rate)
        for category, field in (("food","known_food_total_usd"),("activities","known_activity_total_usd")):
            values = [Decimal(a["unrounded_cost_usd"]) for a in updated if a["category"]==category and a.get("unrounded_cost_usd")]
            result[field] = str(display_cents(sum(values))) if values else None
        result["unmatched_requests"] = [r for r in requested if not any(r in a["matched_requests"] for a in updated)]
        result["note"] = "Revised using the trip’s original sources. Check availability, hours and travel times."
        result["unmatched_food"] = [v for v in prefs.food_preferences
                                    if not any(v in a.get("food_matches", []) for a in updated)]
        if result["unmatched_food"]:
            result["note"] += " Foods still unverified: " + ", ".join(result["unmatched_food"]) + "."
        if result["unmatched_requests"]:
            result["note"] += " Still open: "+", ".join(result["unmatched_requests"])+"."
        if empty:
            result["note"] += " No visits on "+", ".join(empty)+"."
        return dict(plan=result,message=summary+" This draft is unsaved.",focus=target and target["event_uid"])

    if re.search(r"\b(move|shift|reschedule|push)\b",text) and "rain" not in text:
        command = resolve(message,plan,details)
        if command.get("kind")!="move":
            return dict(message=command.get("message","Which stop and which day should I use?"))
        a = rows[command["index"]]
        day = command["day"]
        if protected(a) or day==day_of(a):
            raise ValueError("That stop is protected or already on that date.")
        replaced = [b for b in rows if day_of(b)==day and b["slot"].lower() in a.get("replaces",[])]
        if any(protected(b) for b in replaced):
            raise ValueError("That would displace a protected meal.")
        fixed = [b for b in rows if b is not a and b not in replaced]
        moved = relocate(a,fixed,day)
        if not moved:
            raise ValueError("That move conflicts with the schedule, opening hours or budget. Try a different day.")
        fixed.append(moved)
        summary = f"Moved {a['title']} to {day:%A} at {moved['starts_at'][11:16]}."
        for b in replaced:
            shifted = relocate(b,fixed,day_of(a))
            if not shifted:
                raise ValueError("That move would displace a meal I couldn’t fit on the original day.")
            fixed.append(shifted)
            summary += f" Moved {b['title']} to {day_of(a):%A} to avoid two meals."
        return finish(fixed,summary,moved)

    if re.search(r"start .*later|later start|sleep in",text):
        fixed = list(rows)
        changes = []
        for a in rows:
            if protected(a) or a.get("session_times") or a["starts_at"][11:16]>="10:30":
                continue
            others = [b for b in fixed if b is not a]
            moved = relocate(a,others,day_of(a),630)
            if moved:
                fixed = others+[moved]
                changes.append(a["title"])
        if changes:
            return finish(fixed,"Delayed the morning start for "+", ".join(changes)+". Other stops stayed in place.")
        raise ValueError("No earlier stops can move later within the current schedule.")

    add = bool(re.search(r"more activities|add .*activity|more authentic|more local|fill .*gap",text))
    rain = "rain" in text or "indoor" in text
    cheap = bool(re.search(r"cheaper|less expensive|more affordable|lower cost",text))
    if cheap and add:
        return dict(message="Which stop should I compare prices against? You can ask for a cheaper alternative by stop number.")
    choices = identify(text,rows,prefs,focus)
    if add and not re.search(r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day|day \d",text):
        choices = rows
    if rain:
        choices = [a for a in choices if a["characteristics"]["setting"]=="outside"]
    if not add and len(choices)!=1:
        return dict(message=("Which stop? Use its number, for example “Replace stop 2”. " +
                 " · ".join(f"{i}. {a['title']} ({day_of(a):%a})" for i,a in enumerate(rows,1) if a in choices))
                 if choices else "I couldn’t match that stop. Which number on the itinerary did you mean?")
    if not add and not re.search(r"replace|swap|instead|alternative|different|don.t like|too far|change|rain|indoor|cheaper|affordable|less expensive|lower cost",text):
        return dict(message="Tell me which stop to replace or move, or ask for alternatives by stop number.")
    old = None if add else choices[0]
    if old and protected(old):
        raise ValueError("This stop is protected. I’ve kept it in place.")
    fixed = [a for a in rows if a is not old]
    category = old["category"] if old else "activities"
    possible = []
    for c in candidates:
        if c.get("provider_unconfirmed") or c["category"]!=category or venue_key(c["title"]) in used:
            continue
        if old and not set(old["matched_requests"]) <= set(c["matched_requests"]):
            continue
        if "authentic" in text and not c.get("locality"):
            continue
        for day in ([day_of(old)] if old else sorted({day_of(a) for a in choices})):
            new = place(fixed,c,day,old["slot"] if old else "Experience",840 if add else 0,1080 if add else 1320)
            if not new or rain and new["characteristics"]["setting"]!="inside":
                continue
            if old and old["replaces"]!=new["replaces"]:
                continue
            outlook(prefs,[new],sources,rates,rate,candidate_price)
            price = new.get("planning_price")
            if cheap and old:
                prior = old.get("planning_price")
                if (not prior or not price or prior["currency"]!=price["currency"]
                        or Decimal(price["per_person"][1])>=Decimal(prior["per_person"][0])):
                    continue
            if "too far" in text:
                from .timing import proximity
                other = [b for b in fixed if day_of(b)==day]
                def nearest(item):
                    return min((v for b in other if (v:=proximity(dict(item,_point=item.get("coordinates")),
                        dict(b,_point=b.get("coordinates")))) is not None),default=None)
                if nearest(old) is None or nearest(new) is None or nearest(new)>=nearest(old):
                    continue
            possible.append(new)
            break
    if not possible:
        raise ValueError("I can’t substantiate a cheaper option from these prices. I kept the meal." if cheap else
                         "I couldn’t verify a suitable alternative within your constraints. I left the plan intact.")
    possible.sort(key=lambda a: (-float(a.get("fit_score") or 0),a["title"]))
    if add and ("alternative" in text or "suggest" in text or "ideas" in text):
        return dict(message="Optional afternoon ideas · " + " · ".join(
            f"{a['title']} on {day_of(a):%A} at {a['starts_at'][11:16]}" for a in possible[:3])
            + ". Say “Add an activity on” followed by the day and venue name. I haven’t changed your plan.")
    if "alternative" in text and "choose" not in text:
        return dict(message="Available alternatives for "+old["title"]+" · "+" · ".join(
            a["title"]+" at "+a["starts_at"][11:16] for a in possible[:3])+". Say “Choose” and the venue name.",
            focus=old["event_uid"], alternatives=[a["title"] for a in possible[:3]])
    pick = next((a for a in possible if normalized(a["title"]) in normalized(text)),None)
    if not pick and re.search(r"replace .* with |choose ",text):
        raise ValueError("That particular alternative no longer fits. The draft is unchanged.")
    new = pick or possible[0]
    from .venue_quality import verify
    from ..adapters.search import TavilySearch
    from time import monotonic
    verify([new], sources, prefs.destination, monotonic()+6,
           fetch=isinstance(getattr(trips,"search",None),TavilySearch) and not trips.cached_only)
    explanation = ""
    if cheap and old:
        before,after = old["planning_price"],new["planning_price"]
        explanation = (f"Based on {after['currency']} price bands per person, "
                       f"{'–'.join(after['per_person'])} vs {'–'.join(before['per_person'])}. "
                       "This comparison is an estimate. Check the menu. ")
    return finish(fixed+[new],explanation+("Replaced "+old["title"]+" with " if old else "Added ")+
                  f"{new['title']} on {day_of(new):%A} at {new['starts_at'][11:16]}.",new)
