from datetime import date, timedelta

import pytest

from travel_planner.preferences import discovery_cap


def test_discovery_cap_and_invalid_duration():
    start = date(2027, 1, 1)
    assert discovery_cap(start, start) == 2
    assert discovery_cap(start, start + timedelta(days=9)) == 10
    with pytest.raises(ValueError):
        discovery_cap(start, start + timedelta(days=10))
