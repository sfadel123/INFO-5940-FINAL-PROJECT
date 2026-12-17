"""Owner-scoped public snapshot for organizer review."""
import hashlib
import json
from urllib.parse import urlsplit

from ..adapters.sources import collect_sources
from ..repositories.sqlite import VersionConflict


def public_link(url):
    sources = collect_sources([{"title": "venue", "content": "reference", "url": url}])
    if sources:
        parsed = urlsplit(sources[0]["url"])
        if not parsed.query and ":" not in parsed.netloc and "@" not in parsed.netloc:
            return parsed._replace(path=urlsplit(url).path).geturl()
    return None


def snapshot(repository, owner, trip_id, version):
    row = repository.load(owner, trip_id)
    if not row["accepted_json"] or row["version"] != version:
        raise VersionConflict("Review the latest saved trip before exporting.")
    details = json.loads(row["preferences_json"])
    plan = json.loads(row["accepted_json"])
    view = {key: details[key] for key in ("destination", "zone", "start", "end")}
    report = json.loads(row.get("report") or "{}")
    view.update(version=version, activities=[], sample="activities" not in plan,
                completed=report.get("completed") is True)
    for item in plan.get("activities", [plan]):
        identity = json.dumps([trip_id, item.get("source_id"), item["title"]])
        view["activities"].append({
            "context_note": item.get("context_note", ""),
            "title": item["title"], "start": item["starts_at"], "end": item["ends_at"],
            "url": public_link(item.get("venue_url",item.get("source_url"))), "cost": item.get("activity_cost_usd"),
            "uid": item.get("event_uid") or hashlib.sha256(identity.encode()).hexdigest(),
            "sequence": item.get("event_sequence", 0),
            "visited": report.get("reports", {}).get(activity_id(item), {}).get("visited") is True,
        })
    return view


def saved_view(row):
    from .stop_info import describe
    details = json.loads(row["preferences_json"])
    plan = json.loads(row["accepted_json"])
    report = json.loads(row.get("report") or "{}")
    for item in plan.get("activities", [plan]):
        if "intro" not in item and item.get("title"):
            item["intro"] = describe(item, details["destination"], details.get("evidence", {}))
    return {**{k: details[k] for k in ("destination", "zone", "start", "end", "party_size") if k in details},
            "trip_id": row["trip_id"], "version": row["version"], "plan": plan, "report": report}


def activity_id(item):
    return item.get("event_uid") or hashlib.sha256(json.dumps(
        [item.get("source_id"), item["title"]], ensure_ascii=False,
    ).encode()).hexdigest()


def revise_report(row, report, command):
    from ..profiles.history import update_report

    plan = json.loads(row["accepted_json"])
    items = plan.get("activities", [plan])
    completed = command.completed if command.completed is not None else report.get("completed", False)
    record = {**report, "owner": row["owner_id"], "saved": True,
              "version": row["version"], "completed": completed,
              "activities": [{"id": activity_id(item)} for item in items]}
    if command.index is not None and command.index >= len(items):
        raise LookupError("Activity unavailable")
    changed = update_report(record, row["owner_id"], command.expected_version,
                            activity_id=activity_id(items[command.index]) if command.index is not None else None,
                            rating=command.rating, favorite=command.favorite, feedback=command.feedback,
                            visited=command.visited)
    return {key: changed[key] for key in ("completed", "reports", "feedback") if key in changed}
