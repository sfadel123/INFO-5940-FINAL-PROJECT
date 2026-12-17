from unittest import TestCase
from travel_planner.evaluation.metrics import summarize


class Metrics(TestCase):
    def test_final_only(self):
        plan = dict(mode="mixed", revision_ids=["a", "b", "a"],
                    activities=[dict(rating=4, source_available=True), {}])
        report = summarize([{"final": plan}, {"draft": plan}])
        self.assertEqual(report["approval"]["fraction"], 1)
        self.assertEqual(report["availability"]["fraction"], .5)
        self.assertEqual(report["no_itinerary"], 1)
        self.assertEqual(report["frequent_revisions"]["count"], 0)
        self.assertIsNone(report["by_mode"]["hidden_gems"]["locality"]["fraction"])

    def test_empty(self):
        self.assertIsNone(summarize([])["approval"]["fraction"])


class Batch(TestCase):
    def test_detached(self):
        from travel_planner.evaluation.service import project
        item = dict(rating=5, feedback="private", title="private", locality=True)
        case = project(dict(mode="mixed", activities=[item]), ["private", "b", "c"], [False])
        self.assertNotIn("private", str(case))
        self.assertEqual(summarize([case])["frequent_revisions"]["count"], 1)
        self.assertEqual(summarize([case])["availability"]["count"], 0)

    def test_recap(self):
        from travel_planner.profiles.history import recap
        row = dict(owner="a", trip_id="one", start="2026-12-31", saved=True, completed=True,
                   activities=[dict(completed=True, highlight=True), {}])
        rows = [row, row, dict(row, owner="other", trip_id="two"), dict(row, synthetic=True, trip_id="three")]
        self.assertEqual(recap(rows, "a", 2026, 12), dict(trips=1, planned=2, completed=1, highlights=1))
        self.assertEqual(recap(rows, "a", 2027)["trips"], 0)

    def test_snapshot_exports(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from datetime import date
        from travel_planner.repositories.sqlite import TripRepository, VersionConflict
        from travel_planner.application.trip_views import snapshot
        from travel_planner.application.revisions import BudgetRevisions
        from travel_planner.exports import html, calendar

        with TemporaryDirectory() as tmp:
            repo = TripRepository(Path(tmp) / "trip.db")
            repo.initialize()
            details = dict(destination="Paris", zone="Europe/Paris", start="2027-01-10", end="2027-01-14",
                           evidence={"a": {"snippet": "Daily 10:00-18:00"}}, feedback="secret")
            repo.create("owner", "trip", json.dumps(details))
            with self.assertRaises(VersionConflict):
                snapshot(repo, "owner", "trip", 0)
            item = dict(title="<script>" + "é" * 80 + "\r\nATTENDEE:bad", source_id="a",
                        starts_at="2027-01-10T10:00:00+01:00", ends_at="2027-01-10T11:00:00+01:00",
                        source_url="https://example.org/path?token=secret")
            repo.accept("owner", "trip", "save", "hash", 0, json.dumps({"activities": [item]}))
            with self.assertRaises(LookupError):
                snapshot(repo, "other", "trip", 1)
            view = snapshot(repo, "owner", "trip", 1)
            page, events = html.render(view), calendar.render(view)
            self.assertNotIn("secret", page + events)
            self.assertNotIn("<script>", page)
            self.assertNotIn("\r\nATTENDEE:", events)
            self.assertIn("DTSTART:20270110T090000Z", events)
            self.assertTrue(all(len(line.encode()) <= 75 for line in events.splitlines()))
            revisions = BudgetRevisions(repo)
            revisions.move("owner", "trip", "move", 1, 0, date(2027, 1, 13))
            revisions.confirm("owner", "trip", "move", 1, move=True)
            with self.assertRaises(VersionConflict):
                snapshot(repo, "owner", "trip", 1)
            changed = snapshot(repo, "owner", "trip", 2)
            self.assertEqual(changed["activities"][0]["uid"], view["activities"][0]["uid"])
            self.assertIn("SEQUENCE:1", calendar.render(changed))

    def test_private_history(self):
        from travel_planner.profiles.history import update_report
        row = dict(owner="me", version=2, saved=True, activities=[dict(id="art", locked=False)])
        with self.assertRaises(LookupError):
            update_report(row, "other", 2, activity_id="art", rating=3)
        with self.assertRaises(ValueError):
            update_report(row, "me", 1, activity_id="art", favorite=True)
        with self.assertRaises(ValueError):
            update_report(row, "me", 2, feedback="Too rushed")
        for invalid in (0, 6, True, 1.5):
            with self.assertRaises(ValueError):
                update_report(row, "me", 2, activity_id="art", rating=invalid)
        first = update_report(row, "me", 2, activity_id="art", rating=5, favorite=True)
        updated = update_report(dict(first, completed=True), "me", 2, activity_id="art",
                                rating=2, favorite=False, feedback="Too rushed")
        self.assertEqual(first["reports"]["art"]["rating"], 5)
        self.assertEqual(updated["reports"]["art"], {"rating": 2, "favorite": False})
        self.assertEqual(updated["feedback"], "Too rushed")
        self.assertFalse(updated["activities"][0]["locked"])

    def test_public_links(self):
        from travel_planner.application.trip_views import public_link
        for value in ["javascript:alert(1)", "https://127.0.0.1/", "https://a:b@example.org/",
                      "https://example.org/?key=hidden", "https://example.org/\r\nATTENDEE:bad"]:
            self.assertIsNone(public_link(value))
        self.assertEqual(public_link("https://example.org/museum"), "https://example.org/museum")

    def test_evaluation_publication(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from travel_planner.evaluation.service import clear_anonymous, publish, published_summary, stage
        from travel_planner.repositories.sqlite import TripRepository, VersionConflict

        with TemporaryDirectory() as directory:
            root = Path(directory)
            repo = TripRepository(root / "trip.db")
            repo.initialize()
            repo.create("private-owner", "private-trip", "{}")
            plan = dict(activities=[dict(title="private title", source_url="https://example.org/private",
                                         locality=True, baseline_overlap=False)])
            repo.accept("private-owner", "private-trip", "save", "digest", 0, json.dumps(plan))
            args = (repo, "private-owner", "private-trip", 1, {}, 0, [True])
            with self.assertRaises(VersionConflict):
                stage(repo, "private-owner", "private-trip", 0, {}, 0, [True])
            self.assertTrue(stage(*args))
            self.assertFalse(stage(*args))
            path = root / "anonymous.jsonl"
            path.write_text("corrupt")
            with self.assertRaises(ValueError):
                publish(repo, path)
            self.assertEqual(path.read_text(), "corrupt")
            path.unlink()
            self.assertEqual(publish(repo, path), 1)
            data = path.read_text()
            self.assertNotIn("private", data)
            self.assertEqual(publish(repo, path), 0)
            self.assertEqual(path.read_text(), data)
            self.assertEqual(published_summary(path)["availability"]["fraction"], 1)
            clear_anonymous(repo, path)
            self.assertFalse(path.exists())
            self.assertIsNotNone(repo.load("private-owner", "private-trip")["accepted_json"])
            self.assertFalse(stage(*args))

    def test_report_and_session_roundtrip(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from travel_planner.application.trip_views import revise_report, saved_view
        from travel_planner.repositories.sqlite import TripRepository, VersionConflict

        with TemporaryDirectory() as directory:
            path = Path(directory) / "trip.db"
            repo = TripRepository(path)
            repo.initialize()
            repo.session_owner("token-digest", "owner")
            details = {"destination": "Paris", "zone": "Europe/Paris", "start": "2027-01-01", "end": "2027-01-02"}
            repo.create("owner", "trip", json.dumps(details))
            repo.accept("owner", "trip", "save", "digest", 0, json.dumps({"title": "Gallery"}))
            change = SimpleNamespace(expected_version=1, index=0, rating=4, favorite=True, visited=True,
                                     feedback="Private text", completed=True)
            save = lambda row, prior: revise_report(row, prior, change)
            repo.save_report("owner", "trip", 1, save)
            restarted = TripRepository(path)
            self.assertEqual(restarted.session_owner("token-digest"), "owner")
            self.assertEqual(restarted.saved_trips("other"), [])
            report = saved_view(restarted.saved_trips("owner")[0])["report"]
            self.assertEqual(report["feedback"], "Private text")
            self.assertEqual(next(iter(report["reports"].values()))["rating"], 4)
            with self.assertRaises(VersionConflict):
                restarted.save_report("owner", "trip", 0, save)

    def test_source_checks_deduplicate_and_revalidate_redirects(self):
        from travel_planner.adapters.link_availability import check_links

        calls = []
        def fetch(url, timeout):
            self.assertLessEqual(timeout, 5)
            calls.append(url)
            return {
                "https://example.org/open": (200, ""),
                "https://example.org/move": (301, "/missing"),
                "https://example.org/missing": (404, ""),
                "https://example.org/private": (302, "http://127.0.0.1/"),
                "https://example.org/blocked": (405, ""),
            }[url]

        self.assertEqual(check_links([
            "https://example.org/open#part",
            "https://example.org/open",
            "https://example.org/move",
            "https://example.org/private",
            "https://example.org/blocked",
            "https://user:password@example.org/",
            "https://example.org/?token=private",
        ], fetch=fetch), [True, True, False, None, None, None, None])
        self.assertEqual(len(calls), 5)

    def test_source_check_budget_includes_redirect(self):
        from travel_planner.adapters.link_availability import check_links

        calls = []
        def fetch(url, timeout):
            calls.append(url)
            return (302, "/end") if url.endswith("/0") else (200, "")

        observed = check_links([f"https://example.org/{i}" for i in range(41)], fetch=fetch)
        self.assertEqual(observed, [True] * 39 + [None, None])
        self.assertEqual(len(calls), 40)
