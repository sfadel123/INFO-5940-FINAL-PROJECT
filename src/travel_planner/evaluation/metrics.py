"""Evaluation counts with explicit denominators for final itineraries."""


def ratio(values):
    values = list(values)
    count = sum(values)
    return {"count": count, "total": len(values), "fraction": count / len(values) if values else None}


def summarize(cases):
    """Each case contains at most one final snapshot with latest activity ratings."""
    cases = list(cases)
    plans = [case["final"] for case in cases if case.get("final") is not None]
    activities = [(p["mode"], a) for p in plans for a in p["activities"]]
    ratings = [a["rating"] for _, a in activities if a.get("rating") is not None]
    if any(type(r) is not int or not 1 <= r <= 5 for r in ratings):
        raise ValueError("Expected whole-star ratings from one to five")
    return {
        "no_itinerary": len(cases) - len(plans),
        "approval": ratio(r >= 4 for r in ratings),
        "frequent_revisions": ratio(len(set(p["revision_ids"])) > 2 for p in plans),
        "availability": ratio(a.get("source_available") is True for _, a in activities),
        "by_mode": {
            mode: {
                key: ratio(a.get(key) is True for m, a in activities if m == mode)
                for key in ("locality", "baseline_overlap")
            }
            for mode in ("hidden_gems", "mixed", "iconic")
        },
    }
