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


@pytest.mark.parametrize("days,limit",[(1,8),(4,14),(10,18)])
def test_agent_discovery_survives_acceptance(tmp_path,days,limit):
    from datetime import date
    from travel_planner.preferences import discovery_cap
    start = date(2030,1,1)
    assert discovery_cap(start,start.replace(day=days),agent=True)==limit
    repo = TripRepository(tmp_path/"quota.sqlite")
    repo.initialize()
    repo.create("guest","key","{}")
    repo.reserve_discovery("guest","key",limit)
    repo.accept("guest","key","request","digest",0,"{}")
    for owner,version in [("other",1),("guest",0)]:
        with pytest.raises(VersionConflict):
            repo.reserve_discovery(owner,"key",limit,version=version)
    for _ in range(limit-1):
        repo.reserve_discovery("guest","key",limit,version=1)
    with pytest.raises(VersionConflict):
        repo.reserve_discovery("guest","key",limit,version=1)
    assert repo.load("guest","key")["attempts"]==limit
