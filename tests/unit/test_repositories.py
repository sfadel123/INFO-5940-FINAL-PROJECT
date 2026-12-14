import pytest

from travel_planner.repositories.sqlite import TripRepository, VersionConflict


def test_accept_is_owner_scoped_versioned_and_idempotent(tmp_path):
    repo = TripRepository(tmp_path / "test.sqlite3")
    repo.initialize()
    repo.create("alice", "trip", "{}")
    assert repo.accept("alice", "trip", "request", "digest", 0, '{"selected":1}') == 1
    assert repo.accept("alice", "trip", "request", "digest", 0, '{"selected":1}') == 1
    with pytest.raises(VersionConflict):
        repo.accept("alice", "trip", "request", "different", 0, "{}")
    with pytest.raises(VersionConflict):
        repo.accept("alice", "trip", "request-2", "different", 0, "{}")
    with pytest.raises(LookupError):
        repo.load("bob", "trip")
    assert repo.load("alice", "trip")["accepted_json"] == '{"selected":1}'
