"""Separate itinerary coverage from feasibility and identity checks."""
from collections import Counter
from datetime import timedelta
from decimal import Decimal
from ..validation.evidence import fit_score
from .venue_record import fold


def supported_links(tools, data):
    needs = tools.context["needs"]
    supported = {}
    for link in data.get("links",[]):
        need = needs.get(link["need"])
        if not need or need["strength"] in ("tentative","exclude"):
            continue
        if need["field"] in ("requested_activities","interests") and data["category"]=="food":
            continue
        if need["field"] in ("food_preferences","dietary") and data["category"]!="food":
            continue
        feature = fold(link["feature"])
        if not feature or feature in (fold(data["title"]),fold(need["value"])):
            continue
        if any(c["source"]==link["source"] and f" {feature} " in f' {fold(c["evidence"])} '
               for c in data["claims"]):
            supported[link["need"]] = link["feature"]
    return supported


def assess(tools,plan):
    needs = tools.context["needs"]
    counts = Counter()
    variety = {k:dict(value=n["value"],frequency=n.get("frequency"),strength=n["strength"],
                      scope=n["scope"],quantity=n.get("quantity"),cadence=n.get("cadence"),matches=[]) for k,n in needs.items()}
    visits = Counter()
    issues = []
    p = tools.prefs
    def score_for(data,links,price):
        factors = dict(interest=1 if links else None, authenticity=1 if data.get("local") else None,
                       budget="0.5" if price else None,
                       geography=None, reliability="0.5" if data["claims"] else None,
                       reviews=None, uniqueness=None)
        return fit_score(p.mode, tuple(Decimal(v) if v is not None else None for v in factors.values())),factors
    best = {}
    for key in tools.known:
        row = tools.venue(key)
        score,_ = score_for(row,supported_links(tools,row),tools.quote(key))
        best[row["category"]] = max(score,best.get(row["category"],0))
    for a in plan["activities"]:
        data = tools.venue(a["source_id"])
        links = supported_links(tools,data)
        counts.update(links.keys())
        for key,feature in links.items():
            variety[key]["matches"].append(dict(id=a["source_id"],feature=feature,when=a["starts_at"]))
        if a["category"]=="activities":
            visits[a["starts_at"][:10]] += 1
        score,factors = score_for(data,links,a["price_details"])
        a["fit"] = dict(score=str(score), factors=factors, evidence=links,
                        higher_registered=score<best[data["category"]])
        a["matched_requests"] = [needs[k]["value"] for k in links]
        if not links:
            a["intro"]["description"] = data["passage"][:320]
        elif set(a["matched_requests"]) != set(data["topics"]):
            a["intro"]["description"] = " · ".join(links.values())
        else:
            a["intro"]["description"] = "Planning suggestion · "+data["reason"]
    rest = {n["value"] for n in needs.values() if n["field"]=="rest_date"
            and n["strength"] in ("wish","required")}
    missing = []
    for key,n in needs.items():
        if n["strength"] in ("tentative","exclude") or n.get("frequency")=="example" or n["field"] in ("context","transportation","rest_date","avoid","tentative"):
            continue
        if not counts[key]:
            missing.append(n["value"])
        elif n.get("quantity") and counts[key]<n["quantity"]:
            issues.append("Check requested quantity and scope: "+n["value"])
        elif n.get("frequency")=="once" and counts[key]>1:
            issues.append("Repeated one-time request: "+n["value"])
    if missing:
        issues.append("Still missing: "+", ".join(missing))
    for offset in range((p.end-p.start).days+1):
        day = str(p.start+timedelta(days=offset))
        if day in rest:
            if visits[day]:
                issues.append(day+" has visits during requested rest.")
            continue
        if visits[day]<min(2,p.activities_per_day or 2):
            issues.append(f"{day} has {visits[day]} activities. Confirm free time or broaden your request.")
    if not p.lodging_booked and tools.context["preferences"].get("lodging_status")!="excluded":
        issues.append("Accommodation options unresolved")
    for gap in plan["meal_gaps"]:
        if gap["day"] not in rest:
            issues.append(gap["day"]+" needs "+gap["period"]+" or confirmed free time.")
    plan["rest_days"] = sorted(rest)
    plan["assessment"] = dict(status="Partial itinerary" if issues else "Itinerary ready",
                              issues=issues,coverage=dict(counts),variety=variety)
    plan["unmatched_requests"] = missing
    plan["trip_fields"] = dict(start=str(p.start),end=str(p.end),party_size=p.party_size)
    plan["note"] = " ".join(issues+["Verify unconfirmed hours, costs and transfers."])
    plan.update(plan["activities"][0])


def attach_run(projection, run):
    """Replay review status identically at preview and acceptance."""
    projection["run"] = run
    if run["review"]=="retained_draft":
        assessment = projection["assessment"]
        assessment["status"] = "Partial itinerary"
        assessment["issues"].append("Review incomplete. Check the retained visits before saving.")
