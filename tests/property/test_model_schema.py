import json
import pytest
from hypothesis import given, strategies as st
from travel_planner.adapters.model_schema import closed, decode


@given(st.lists(st.text(max_size=50),max_size=8))
def test_removal_round_trip(words):
    schema = closed({"type":"object","properties":{"remove":{"type":"array","items":{"type":"string"}}}})
    def read(state,value):
        return decode(schema,json.dumps({"remove":{"state":state,"value":value}}))
    assert read("remove",words) == {"remove":words}
    assert read("unchanged",None) == {}
    with pytest.raises(ValueError):
        read("unchanged",words)
