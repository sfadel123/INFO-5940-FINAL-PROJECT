"""Only validated, active facts are projected into a planning request."""
from copy import deepcopy
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from .planning import territory_zones

CATEGORIES = ("activities", "food", "lodging")


def apply_turn(prior, turn):
    state = deepcopy(prior or {"facts": {}, "needs": {}, "retired": [], "turn": 0})
    state["turn"] += 1
    facts = state["facts"]
    patch = turn.facts.model_dump(exclude_none=True)
    changed = set(patch) | set(turn.clear)
    if set(patch).intersection(turn.clear):
        raise ValueError("Conflicting changes")
    for key in turn.clear:
        facts.pop(key, None)
    for key, stale in (("destination", ("zone",)), ("currency", (*CATEGORIES,"overall")),
                       ("basis", (*CATEGORIES,"overall")), ("overall", CATEGORIES)):
        if (key in changed and facts.get(key) != patch.get(key)) or key in turn.clear:
            for old in stale:
                if key=="overall" and old=="lodging" and facts.get("lodging_status")=="booked":
                    continue
                if old not in changed:
                    facts.pop(old,None)
    if "lodging_status" in changed and patch.get("lodging_status")!=facts.get("lodging_status") and "lodging" not in patch:
        facts.pop("lodging",None)
    if any(k in changed and (k in turn.clear or facts.get(k)!=patch.get(k))
           for k in ("party_size","adults","children")) and "group_description" not in patch:
        facts.pop("group_description",None)
    facts.update(patch)
    if "party_size" in patch and not changed.intersection(("adults","children")):
        if facts.get("adults",0)+facts.get("children",0) != facts["party_size"]:
            facts.pop("adults", None)
            facts.pop("children", None)
    count = facts.get("adults",0)+facts.get("children",0)
    if "adults" in facts and "children" in facts:
        if not 1<=count<=12 or ("party_size" in patch and count != patch["party_size"]):
            raise ValueError("The adult and child counts disagree with the party size.")
        facts["party_size"] = count
    elif count>facts.get("party_size",12):
        raise ValueError("Group counts disagree.")
    seen = set()
    for i, delta in enumerate(turn.needs):
        if delta.replaces in seen:
            raise ValueError("Conflicting replacements")
        if delta.replaces:
            seen.add(delta.replaces)
        if delta.value and delta.field=="rest_date":
            from datetime import date
            if date.fromisoformat(delta.value).isoformat()!=delta.value:
                raise ValueError("Invalid rest date")
        if delta.replaces and delta.replaces in state["needs"]:
            old = state["needs"][delta.replaces]
            if all(old[k]==getattr(delta,k) for k in ("field","value","strength","scope")):
                # Frequency changes do not invalidate the evidence for this same need.
                old.update(delta.model_dump(include={"frequency","cadence","quantity"}))
                old["updated_turn"] = state["turn"]
                continue
        if delta.replaces:
            if delta.replaces not in state["needs"]:
                raise ValueError("That preference has changed. Please clarify the current request.")
            del state["needs"][delta.replaces]
            state["retired"].append(delta.replaces)
        if delta.value:
            state["needs"][f'n{state["turn"]}_{i}'] = delta.model_dump()
        elif not delta.replaces:
            raise ValueError("Which preference should I remove?")
    return state


def active(state):
    return {k:state[k] for k in ("facts","needs","timing") if k in state}


def project(state):
    f = state["facts"]
    destination = f.get("destination","")
    zones = territory_zones().get(destination.rpartition(",")[2].strip().casefold(), ())
    zone = f.get("zone")
    if len(zones)==1 and not zone:
        zone = zones[0]
    if not zone or (zones and zone not in zones):
        raise ValueError("Please confirm the city and country so I can check local time.")
    try:
        ZoneInfo(zone)
    except (ZoneInfoNotFoundError,ValueError):
        raise ValueError("Please clarify the destination city and country.") from None
    missing = [k for k in ("destination","start","end","party_size","currency","lodging_status",*CATEGORIES)
               if k not in f]
    if missing:
        raise ValueError("Please confirm " + ", ".join(missing) + " before generating.")
    if f.get("basis") not in ("person","group") or not f["party_size"]:
        raise ValueError("Are the amounts per person or for the group?")
    unit = f["party_size"] if f["basis"] == "group" else 1
    try:
        amounts = {k:Decimal(f[k]) for k in (*CATEGORIES,"overall") if k in f}
        if any(not v.is_finite() or v<0 or v>10**9 for v in amounts.values()):
            raise InvalidOperation
        if "overall" in amounts and sum(amounts[k] for k in CATEGORIES)>amounts["overall"]:
            raise ValueError("The proposed categories exceed the total. Please adjust the split.")
    except InvalidOperation:
        raise ValueError("Please check the budget amounts.") from None
    def share(value):
        return format((value/unit).quantize(Decimal("0.000001"), rounding=ROUND_DOWN),"f").rstrip("0").rstrip(".")
    result = {k:v for k,v in f.items() if k not in (*amounts,"basis","adults","children","group_description","approximate")}
    result.update(zone=zone, budgets={k:share(amounts[k]) for k in CATEGORIES},
                  lodging_booked=f["lodging_status"]=="booked", family_trip=bool(f.get("children")),
                  use_live_sources=True)
    if "overall" in amounts:
        result["total_budget_per_person"] = share(amounts["overall"])
    for need in state["needs"].values():
        if need["field"]=="rest_date":
            if not f["start"]<=need["value"]<=f["end"]:
                raise ValueError("Please check the date reserved for rest.")
            continue
        field = {"exclude":"avoid","tentative":"tentative"}.get(need["strength"],need["field"])
        result.setdefault(field,[]).append(need["value"])
    if not (result.get("interests") or result.get("requested_activities")):
        raise ValueError("What would you like to experience?")
    return result


def summary(state):
    rows = [[k.replace("_"," ").title(),str(v)] for k,v in state["facts"].items() if k!="zone"]
    for n in state["needs"].values():
        rows.append([n["field"].replace("_"," ").title(),
                     " · ".join(filter(None,[n["value"],n["strength"],n["frequency"],n.get("cadence"),str(n.get("quantity") or ""),n["scope"]]))])
    return rows


def confirmation(state):
    """Compose only from active, validated fields, never from free-form chat prose."""
    f = state["facts"]
    def join(parts):
        return " and ".join([", ".join(parts[:-1]),parts[-1]]) if len(parts)>1 else "".join(parts)
    subjects, constraints = [], []
    for n in state["needs"].values():
        field, strength = n["field"], n["strength"]
        value = n["value"]
        cadence = n.get("frequency")
        if cadence=="once" and strength=="wish" and field=="food_preferences":
            value = "trying "+value
        elif cadence and cadence!="general":
            value += " ("+(n.get("cadence") or cadence)+")"
        if n.get("quantity"):
            value += f' × {n["quantity"]}'
        if n["scope"]!="trip":
            value += " for "+n["scope"]
        if strength=="exclude" or field=="avoid":
            constraints.append("Avoid "+value)
        elif strength=="required" or field in ("dietary","accessibility","rest_date"):
            constraints.append(dict(dietary="Diet", accessibility="Access", rest_date="Rest day").get(field,"Required")+" · "+value)
        elif strength!="tentative" and field in ("interests","food_preferences","requested_activities"):
            subjects.append(value)
        elif field in ("transportation","context") and strength!="tentative":
            constraints.append(value)
    for key,label in (("arrival_time","Arrival"),("departure_time","Departure"),
                      ("activities_per_day","Activities per day"),("pace","Pace")):
        if f.get(key):
            constraints.append(f"{label} · {f[key]}")
    stay = {"booked":"Your stay is booked","needed":"You still need a place to stay",
            "excluded":"Lodging is outside this plan"}[f["lodging_status"]]
    if Decimal(f["lodging"])==0 and f["lodging_status"]=="booked":
        stay += " and excluded from the budget"
    total = f.get("overall") or str(sum(Decimal(f[k]) for k in CATEGORIES))
    if "adults" in f and "children" not in f:
        constraints.append(f'{f["adults"]} adults included')
    if "children" in f and "adults" not in f:
        constraints.append(f'{f["children"]} children included')
    return dict(title=f["destination"],rows=summary(state),compact=True,
                essentials={k:f[k] for k in ("start","end","party_size","adults","children",
                    "currency","basis","hard_limit","approximate","group_description",*CATEGORIES) if k in f},
                total=total, constraints=constraints,
                description=("You’re interested in "+join(subjects)+". " if subjects else "")+stay+".",
                question="Does everything look right, or would you like to change anything?")
