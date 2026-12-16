"""Owner-scoped SQLite trip storage and versioned acceptance."""

from contextlib import closing
from pathlib import Path
import sqlite3


class VersionConflict(ValueError):
    """The command conflicts with an existing version or receipt."""


class TripRepository:
    def __init__(self, path: Path):
        self.path = path

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        schema = Path(__file__).with_name("migrations") / "001_initial.sql"
        with closing(self._connect()) as connection:
            connection.executescript(schema.read_text())

    def create(self, owner_id, trip_id, preferences_json):
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "INSERT INTO trips(owner_id, trip_id, preferences_json) VALUES (?, ?, ?)",
                (owner_id, trip_id, preferences_json),
            )

    def agent_catalog(self,owner,trip,catalog=None):
        """Persist trusted evidence outside client-editable proposals, scoped to the guest trip."""
        import json
        with closing(self._connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS agent_evidence (
                owner TEXT, trip TEXT, data TEXT NOT NULL, PRIMARY KEY(owner,trip),
                FOREIGN KEY(owner,trip) REFERENCES trips(owner_id,trip_id))""")
            if catalog is None:
                row = db.execute("SELECT data FROM agent_evidence WHERE owner=? AND trip=?",(owner,trip)).fetchone()
                if not row:
                    return None
                data = json.loads(row[0])
                data["visible_sources"] = set(data.get("visible_sources",[]))
                return data
            payload = {**catalog,"visible_sources":sorted(catalog.get("visible_sources",set()))}
            db.execute("INSERT OR REPLACE INTO agent_evidence VALUES(?,?,?)",
                       (owner,trip,json.dumps(payload,default=str)))

    def prior_sources(self, owner, destination, zone):
        """Only reuse this session's last matching live discovery, never a replay."""
        with closing(self._connect()) as connection:
            row = connection.execute(
                """SELECT preferences_json FROM trips WHERE owner_id = ?
                   AND json_extract(preferences_json, '$.destination') = ? COLLATE NOCASE
                   AND json_extract(preferences_json, '$.zone') = ?
                   AND json_extract(preferences_json, '$.evidence') IS NOT NULL
                   AND json_extract(preferences_json, '$.live_preview.cached_sources') IS NULL
                   ORDER BY rowid DESC LIMIT 1""", (owner, destination, zone)
            ).fetchone()
        return row[0] if row else None

    def reserve_discovery(self, owner_id, trip_id, limit, *, version=0):
        with closing(self._connect()) as connection, connection:
            updated = connection.execute(
                """UPDATE trips SET attempts = attempts + 1
                   WHERE owner_id = ? AND trip_id = ? AND version = ? AND attempts < ?""",
                (owner_id, trip_id, version, limit),
            )
            if updated.rowcount != 1:
                raise VersionConflict("No search attempts remain for this trip")

    def save_preview(self, owner_id, trip_id, preferences_json):
        with closing(self._connect()) as connection, connection:
            updated = connection.execute(
                """UPDATE trips SET preferences_json = ?
                   WHERE owner_id = ? AND trip_id = ? AND version = 0""",
                (preferences_json, owner_id, trip_id),
            )
            if updated.rowcount != 1:
                raise VersionConflict("Trip preview is no longer current")

    def load(self, owner_id, trip_id):
        with closing(self._connect()) as connection:
            row = connection.execute(
                """SELECT t.*, r.data AS report FROM trips t LEFT JOIN trip_reports r
                   USING(owner_id, trip_id) WHERE t.owner_id = ? AND t.trip_id = ?""",
                (owner_id, trip_id),
            ).fetchone()
        if row is None:
            raise LookupError("Trip unavailable")
        return dict(row)

    def record_revision(self, owner_id, trip_id, request_id, digest):
        with closing(self._connect()) as connection, connection:
            inserted = connection.execute(
                """INSERT INTO revision_intents
                   SELECT owner_id, trip_id, ?, ? FROM trips
                   WHERE owner_id = ? AND trip_id = ?
                   ON CONFLICT DO NOTHING""",
                (request_id, digest, owner_id, trip_id),
            )
            if inserted.rowcount == 1:
                return True
            receipt = connection.execute(
                """SELECT command_digest FROM revision_intents
                   WHERE owner_id = ? AND trip_id = ? AND request_id = ?""",
                (owner_id, trip_id, request_id),
            ).fetchone()
            if receipt is None:
                raise LookupError("Trip unavailable")
            if receipt["command_digest"] != digest:
                raise VersionConflict("Request ID conflicts with an existing revision")
            return False

    def accept(self, owner_id, trip_id, request_id, digest, expected_version, accepted_json, *, preferences_json=None, expected_report=...):
        with closing(self._connect()) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            receipt = connection.execute(
                """SELECT command_digest, result_version FROM commands
                   WHERE owner_id = ? AND trip_id = ? AND request_id = ?""",
                (owner_id, trip_id, request_id),
            ).fetchone()
            if receipt is not None:
                if receipt["command_digest"] != digest:
                    raise VersionConflict("Request ID conflicts with an existing command")
                return receipt["result_version"]
            if expected_report is not ...:
                current = connection.execute("SELECT t.*, r.data AS report FROM trips t LEFT JOIN trip_reports r USING(owner_id,trip_id) WHERE t.owner_id=? AND t.trip_id=?",
                                             (owner_id,trip_id)).fetchone()
                if not current or current["report"] != expected_report:
                    raise VersionConflict("Trip protections changed. Refresh the preview.")
            result = connection.execute(
                """UPDATE trips SET accepted_json = ?, preferences_json = COALESCE(?, preferences_json),\n                       version = version + 1
                   WHERE owner_id = ? AND trip_id = ? AND version = ?""",
                (accepted_json, preferences_json, owner_id, trip_id, expected_version),
            )
            if result.rowcount != 1:
                if connection.execute(
                    "SELECT 1 FROM trips WHERE owner_id = ? AND trip_id = ?", (owner_id, trip_id),
                ).fetchone() is None:
                    raise LookupError("Trip unavailable")
                raise VersionConflict("Trip version is stale")
            version = expected_version + 1
            connection.execute(
                "INSERT INTO commands VALUES (?, ?, ?, ?, ?)",
                (owner_id, trip_id, request_id, digest, version),
            )
            return version

    def session_owner(self, digest, new_owner=None):
        with closing(self._connect()) as connection, connection:
            if new_owner is not None:
                connection.execute("INSERT INTO sample_sessions VALUES (?, ?)", (digest, new_owner))
            row = connection.execute(
                "SELECT owner_id FROM sample_sessions WHERE digest = ?", (digest,),
            ).fetchone()
            return row["owner_id"] if row else None

    def saved_trips(self, owner):
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """SELECT t.*, r.data AS report FROM trips t LEFT JOIN trip_reports r
                   USING(owner_id, trip_id) WHERE t.owner_id = ? AND t.accepted_json IS NOT NULL
                   ORDER BY t.rowid DESC""", (owner,),
            )
            return [dict(row) for row in rows]

    def save_report(self, owner, trip, version, update):
        import json

        with closing(self._connect()) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                """SELECT t.*, r.data AS report FROM trips t LEFT JOIN trip_reports r
                   USING(owner_id, trip_id) WHERE t.owner_id = ? AND t.trip_id = ?""", (owner, trip),
            ).fetchone()
            if row is None or not row["accepted_json"]:
                raise LookupError("Saved trip unavailable")
            if row["version"] != version:
                raise VersionConflict("Review the latest saved trip")
            report = update(dict(row), json.loads(row["report"] or "{}"))
            connection.execute(
                """INSERT INTO trip_reports VALUES (?, ?, ?)
                   ON CONFLICT(owner_id, trip_id) DO UPDATE SET data = excluded.data""",
                (owner, trip, json.dumps(report)),
            )
            return report
