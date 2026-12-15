import pytest
from travel_planner.application.inference_budget import cost, Usage, Denied


def test_cost():
    assert cost(Usage(16000,0,1200)) == 17_400_000
    assert cost(Usage(100,90,1)) == 18750
    for bad in (Usage(1,2,0),Usage(1,0,-1),Usage(True,0,0)):
        with pytest.raises(Denied):
            cost(bad)
