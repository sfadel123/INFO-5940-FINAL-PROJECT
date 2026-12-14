"""Owner-only recap from saved traveler reports."""
from datetime import date


def recap(records, owner, year, month=None):
    date(year, month if month is not None else 1, 1)
    trips = {}
    for row in records:
        if row["owner"] != owner or not row.get("saved") or row.get("synthetic"):
            continue
        start = date.fromisoformat(row["start"])
        if row.get("completed") and start.year == year and (month is None or start.month == month):
            trips[row["trip_id"]] = row
    activities = [a for trip in trips.values() for a in trip["activities"]]
    return dict(trips=len(trips), planned=len(activities),
                completed=sum(a.get("completed") is True for a in activities),
                highlights=sum(a.get("completed") is True and a.get("highlight") is True for a in activities))


def update_report(record, owner, version, *, activity_id=None, rating=None, favorite=None, feedback=None, visited=None):
    """Return a new private record without mutating the saved itinerary."""
    if owner != record["owner"] or not record.get("saved"):
        raise LookupError("Saved trip unavailable")
    if record["version"] != version:
        raise ValueError("Review the latest saved trip")
    result = dict(record)
    if feedback is not None:
        if not record.get("completed") or not isinstance(feedback, str) or not feedback.strip():
            raise ValueError("Provide feedback for a completed trip")
        result["feedback"] = feedback.strip()
    if rating is not None or favorite is not None or visited is not None:
        if not activity_id or activity_id not in {a["id"] for a in record["activities"]}:
            raise LookupError("Activity unavailable")
        reports = dict(record.get("reports", {}))
        entry = dict(reports.get(activity_id, {}))
        if rating is not None:
            if type(rating) is not int or not 1 <= rating <= 5:
                raise ValueError("Choose one to five stars")
            entry["rating"] = rating
        if favorite is not None:
            if type(favorite) is not bool:
                raise ValueError("Invalid favorite flag")
            entry["favorite"] = favorite
        if visited is not None:
            entry["visited"] = visited
        reports[activity_id] = entry
        result["reports"] = reports
    return result
