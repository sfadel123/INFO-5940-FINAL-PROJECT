"""Partial decoding of a completed reply. Never retain raw provider data in diagnostics."""
from collections import Counter
from datetime import date
from decimal import Decimal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import ValidationError

from ..contracts import ChatUpdate, FactPatch, TravelerTurn, Calendar
from .trip_state import apply_turn, CATEGORIES
from .planning import territory_zones

PARTY = {"adults","children","party_size"}
DATES = {"start","end"}
MONEY = {"currency","basis","overall",*CATEGORIES}
GROUPS = (PARTY, DATES, MONEY)


def issue(field, expected, received="valid type", category="conflict"):
    return dict(field=field,expected=expected,received=received,category=category)


def shape(error, contract):
    # Do not serialize input, arbitrary extra keys, exception text or provider-supplied paths.
    schema = contract.model_json_schema()
    result = []
    for item in error.errors(include_context=False,include_url=False):
        node, path = schema, []
        for k in item["loc"]:
            if "$ref" in node:
                node = schema["$defs"][node["$ref"].split("/")[-1]]
            if isinstance(k,int):
                node = node.get("items",{})
                path.append(str(k))
            elif k in node.get("properties",{}):
                path.append(k)
                node = node["properties"][k]
            else:
                path.append("unknown")
                node = {}
        types = [s.get("type","object") for s in node.get("anyOf",[node])]
        result.append(issue(".".join(path) or "response","|".join(types),
                            "missing" if item["type"]=="missing" else type(item["input"]).__name__,
                            item["type"]))
    return result


def decode_turn(raw, contract=TravelerTurn):
    try:
        return contract.model_validate(raw), []
    except ValidationError as exc:
        errors = shape(exc, contract)
        bad = {e["loc"] for e in exc.errors()}
    data = raw if isinstance(raw,dict) else {}
    clean = dict(intent="update",reply="Review",facts={},needs=[],changes=[])
    if contract is ChatUpdate:
        clean = dict(reply="Review",facts={},needs=[],timing=None,prepare=False)
    for k in contract.model_fields:
        if k not in data or (k,) in bad:
            continue
        if k=="timing" and any(loc[:1]==("timing",) for loc in bad):
            continue
        if k in ("needs","changes","clear"):
            clean[k] = [v for i,v in enumerate(data[k]) if not any(loc[:2]==(k,i) for loc in bad)]
        elif k=="facts":
            clean[k] = {key:v for key,v in data[k].items() if ("facts",key) not in bad}
        else:
            clean[k] = data[k]
    if isinstance(data.get("changes"),list) and len(data["changes"])>len(clean["changes"]):
        errors.append(issue("changes","resubmit the complete operation list",len(data["changes"]),"partial"))
    return contract.model_validate(clean), errors


def stage(prior, turn, errors):
    """Stage independent deltas. Related counts, dates and amount units move together."""
    patch = turn.facts.model_dump(exclude_none=True)
    timing = getattr(turn,"timing",None)
    if isinstance(timing,Calendar):
        patch.update(timing.model_dump())
    elif timing is not None:
        turn = turn.model_copy(update={"clear":[*turn.clear,"start","end"]})
    keys = set(patch) | set(turn.clear)
    rejected = {e["field"].split(".")[1] for e in errors if e["field"].startswith("facts.")}
    for k in set(patch).intersection(turn.clear):
        errors.append(issue("facts."+k,"set OR clear"))
        rejected.add(k)
    for k,v in patch.items():
        if isinstance(v,str) and not v.strip():
            errors.append(issue("facts."+k,"nonblank string"))
            rejected.add(k)
    def subset(fields, needs=()):
        return turn.model_copy(update=dict(facts=FactPatch.model_validate({k:v for k,v in patch.items() if k in fields}),
            clear=[k for k in turn.clear if k in fields],needs=list(needs)))

    for group in GROUPS:
        if not keys.intersection(group):
            continue
        if rejected & group:
            if group==MONEY and not (rejected & {"basis","currency","overall"}):
                rejected.update(CATEGORIES)
            else:
                rejected.update(group)
            continue
        try:
            f = apply_turn(prior,subset(group))["facts"]
            if group==DATES:
                days = [date.fromisoformat(f[k]) for k in ("start","end") if k in f]
                if len(days)==2 and not 0<=(days[1]-days[0]).days<10:
                    raise ValueError
            if group==MONEY and "overall" in f and all(k in f for k in CATEGORIES):
                if sum(Decimal(f[k]) for k in CATEGORIES)>Decimal(f["overall"]):
                    errors.append(issue("allocation","category sum within overall, same basis"))
                    rejected.update(CATEGORIES)
        except ValueError:
            errors.append(issue("party" if group==PARTY else "dates",
                                "consistent cohort totals 1–12" if group==PARTY else "valid inclusive dates 1–10 days"))
            rejected.update(group)

    if PARTY & rejected:
        rejected.add("group_description")
    if "destination" in rejected:
        rejected.add("zone")
    # Keep the prior split if a requested reallocation is inconsistent, but
    # require correction before it can be used for a new confirmation.
    staged = apply_turn(prior,subset(keys-rejected))
    if timing is not None and not DATES.intersection(rejected):
        if isinstance(timing,Calendar):
            staged.pop("timing",None)
        else:
            staged["timing"] = timing.model_dump()
    f = staged["facts"]
    if "destination" in f or "zone" in f:
        zones = territory_zones().get(f.get("destination","").rpartition(",")[2].strip().casefold(),())
        if "zone" not in f and len(zones)==1:
            f["zone"] = zones[0]
        if "zone" in f:
            try:
                ZoneInfo(f["zone"])
                if zones and f["zone"] not in zones:
                    raise ValueError
            except (ValueError,ZoneInfoNotFoundError):
                errors.append(issue("facts.zone","valid local IANA zone for destination"))
                f.pop("zone")
    ids = Counter(n.replaces for n in turn.needs if n.replaces)
    inconsistent = {n.replaces for n in turn.needs if ids[n.replaces]>1}
    for i,n in enumerate(turn.needs):
        try:
            if n.replaces in inconsistent or (n.value and len(n.value.strip())<2):
                raise ValueError
            # Each replacement must point to a need active before this message.
            change = apply_turn(prior,subset(set(),[n]))
            if n.replaces and n.replaces not in change["needs"]:
                del staged["needs"][n.replaces]
                staged["retired"].append(n.replaces)
            if n.value:
                key = n.replaces if n.replaces in change["needs"] else None
                if key:
                    staged["needs"][key] = change["needs"][key]
                elif not any(all(old.get(k)==v for k,v in n.model_dump(exclude={"replaces"}).items())
                             for old in staged["needs"].values()):
                    staged["needs"][f'n{staged["turn"]}_{i}'] = n.model_dump()
        except ValueError:
            errors.append(issue("needs."+str(i),"distinct active replacement ID, valid value or withdrawal"))
    if "mode" not in rejected and (not isinstance(turn,ChatUpdate) or turn.prepare):
        f.setdefault("mode","mixed")
    if MONEY.intersection(f) and not rejected.intersection({"currency","basis"}):
        f.setdefault("currency","USD")
        if f.get("party_size")==1:
            f.setdefault("basis","person")
    return staged


def gaps(state):
    f = state["facts"]
    missing = set()
    if not f.get("destination"):
        missing.add("destination")
    if not DATES.issubset(f):
        missing.add("dates")
    if not f.get("party_size"):
        missing.add("party")
    if f.get("lodging_status","unknown")=="unknown":
        missing.add("lodging")
    if not ("overall" in f or all(k in f for k in CATEGORIES)) or "basis" not in f:
        missing.add("budget")
    if not any(n["field"] in ("interests","requested_activities") and n["strength"] not in ("exclude","tentative")
               for n in state["needs"].values()):
        missing.add("interests")
    return missing
