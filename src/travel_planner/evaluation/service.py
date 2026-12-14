"""Build a detached evaluation projection without user or trip identifiers."""


def project(plan, revision_ids, link_results):
    if not plan:
        return {"final": None}
    if plan["mode"] not in ("hidden_gems", "mixed", "iconic"):
        raise ValueError("Unknown mode")
    if len(link_results) != len(plan["activities"]):
        raise ValueError("Expected one outcome per final activity")
    activities = []
    for item, outcome in zip(plan["activities"], link_results):
        if item.get("category") == "food":
            continue
        rating = item.get("rating")
        if rating is not None and (type(rating) is not int or not 1 <= rating <= 5):
            raise ValueError("Invalid rating")
        if outcome is not None and type(outcome) is not bool:
            raise ValueError("Invalid link outcome")
        activities.append(dict(rating=rating, source_available=outcome,
                               locality=item.get("locality") is True,
                               baseline_overlap=item.get("baseline_overlap") is True))
    return {"final": dict(mode=plan["mode"], activities=activities,
                          revision_ids=list(range(len(set(revision_ids)))))}


def stage(repository, owner, trip, version, expected_report, expected_revision_count, link_results):
    """Finalize a deliberately reviewed saved test trip and queue its anonymous projection."""
    import json
    from contextlib import closing
    from uuid import uuid4

    from ..application.trip_views import activity_id
    from ..repositories.sqlite import VersionConflict

    with closing(repository._connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            """SELECT t.*, r.data AS report FROM trips t LEFT JOIN trip_reports r
               USING(owner_id, trip_id) WHERE t.owner_id = ? AND t.trip_id = ?""", (owner, trip),
        ).fetchone()
        if not row or not row["accepted_json"]:
            raise LookupError("Saved trip unavailable")
        if db.execute("SELECT 1 FROM evaluated_trips WHERE owner_id=? AND trip_id=?", (owner, trip)).fetchone():
            return False
        report = json.loads(row["report"] or "{}")
        count = db.execute("SELECT count(*) FROM revision_intents WHERE owner_id=? AND trip_id=?",
                           (owner, trip)).fetchone()[0]
        if row["version"] != version or report != expected_report or count != expected_revision_count:
            raise VersionConflict("Review the updated version, ratings and revision count")
        plan = json.loads(row["accepted_json"])
        if not plan.get("activities"):
            raise ValueError("Use an accepted live test itinerary")
        activities = []
        for item in plan["activities"]:
            rating = report.get("reports", {}).get(activity_id(item), {}).get("rating")
            activities.append({**item, "rating": rating})
        projection = project({"mode": plan.get("mode", "mixed"), "activities": activities},
                             range(count), link_results)
        key = uuid4().hex
        db.execute("INSERT INTO evaluated_trips VALUES (?, ?)", (owner, trip))
        db.execute("INSERT INTO evaluation_outbox VALUES (?, ?)", (key, json.dumps(projection)))
        return True


def publish(repository, path):
    """Publish queued rows once, preserving prior valid records on error or replay."""
    import fcntl
    import json
    import os
    from contextlib import closing
    from pathlib import Path
    from tempfile import NamedTemporaryFile

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock_path = path.with_suffix(path.suffix + ".lock")
    with lock_path.open("a") as lock, closing(repository._connect()) as db:
        fcntl.flock(lock, fcntl.LOCK_EX)
        queued = list(db.execute("SELECT anonymous_id, data FROM evaluation_outbox"))
        if not queued:
            return 0
        records = {}
        if path.exists():
            for line in path.read_text().splitlines():
                row = json.loads(line)
                key = row.get("anonymous_id")
                if not isinstance(key, str) or key in records or set(row) != {"anonymous_id", "final"}:
                    raise ValueError("Invalid evaluation log")
                records[key] = row
        for key, data in queued:
            row = {"anonymous_id": key, **json.loads(data)}
            if key in records and records[key] != row:
                raise ValueError("Conflicting anonymous record")
            records[key] = row
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as output:
                temporary_path = Path(output.name)
                for record in records.values():
                    output.write(json.dumps(record) + "\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary_path, path)
            descriptor = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
        with db:
            db.executemany("DELETE FROM evaluation_outbox WHERE anonymous_id=?", [(row[0],) for row in queued])
        return len(queued)


def clear_anonymous(repository, path):
    """Remove detached evaluation output and replays awaiting publication."""
    import fcntl
    from contextlib import closing
    from pathlib import Path

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.with_suffix(path.suffix + ".lock").open("a") as lock, closing(repository._connect()) as db, db:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM evaluation_outbox")
        path.unlink(missing_ok=True)


def published_summary(path):
    import json
    from pathlib import Path
    from .metrics import summarize

    records = (json.loads(line) for line in Path(path).read_text().splitlines())
    return summarize(records)


def main():
    """Run only when an evaluator provides a reviewed local test snapshot."""
    import argparse
    import json
    import sys
    from pathlib import Path
    from ..repositories.sqlite import TripRepository

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("database", type=Path, help="Local SQLite test database")
    parser.add_argument("output", type=Path, help="Local anonymous JSONL path")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--publish-pending", action="store_true")
    mode.add_argument("--check-links", action="store_true", help="Check the reviewed saved itinerary before publishing")
    mode.add_argument("--summary", action="store_true")
    mode.add_argument("--clear-anonymous", action="store_true")
    arguments = parser.parse_args()
    if arguments.summary:
        print(json.dumps(published_summary(arguments.output), indent=2))
        return
    if not arguments.database.is_file():
        parser.error("Use an existing test database")
    repository = TripRepository(arguments.database)
    repository.initialize()
    if arguments.clear_anonymous:
        clear_anonymous(repository, arguments.output)
        print("Cleared detached anonymous evaluation records.")
        return
    if not arguments.publish_pending:
        reviewed = json.load(sys.stdin)
        if arguments.check_links:
            from ..adapters.link_availability import check_links
            from ..application.trip_views import snapshot

            view = snapshot(repository, reviewed["owner"], reviewed["trip"], reviewed["version"])
            if view["sample"]:
                parser.error("Use an accepted live test itinerary")
            reviewed["link_results"] = check_links(a["url"] for a in view["activities"])
            counts = {name: sum(result is value for result in reviewed["link_results"])
                      for name, value in (("available", True), ("failed", False), ("unavailable", None))}
            print(json.dumps(counts))
        if any(value is not None and type(value) is not bool for value in reviewed["link_results"]):
            parser.error("Link results must be true, false or null for unavailable")
        stage(repository, reviewed["owner"], reviewed["trip"], reviewed["version"], reviewed["report"],
              reviewed["revision_count"], reviewed["link_results"])
    print(f"Published {publish(repository, arguments.output)} anonymous evaluation records.")


if __name__ == "__main__":
    main()
