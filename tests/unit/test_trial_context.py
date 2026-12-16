"""Properties of the current trip projection and the two ID namespaces."""
import json
from hypothesis import given, strategies as st
from travel_planner.application.advisor import traveler_preferences
from travel_planner.application.discovery import bound_schema
from travel_planner.contracts import Proposal


@given(st.integers(1,12),st.text(min_size=1,max_size=80),st.text(max_size=100))
def test_projection_round_trip(size,occasion,prior):
    data=dict(party_size=size,agent_notes={"occasion":occasion},context=[prior],
              preferences_json=prior,history=[prior],previous_reply=prior)
    projected=traveler_preferences(data)
    assert projected==dict(party_size=size,context=[occasion])
    assert traveler_preferences(json.loads(json.dumps(projected)))==projected


@given(st.sets(st.binary(min_size=10,max_size=10),min_size=1,max_size=12))
def test_only_issued_identifiers_are_schedulable(values):
    known={"venue_"+v.hex() for v in values}
    schema=bound_schema(Proposal,known)
    choices=schema["$defs"]["Visit"]["properties"]["candidate"]["enum"]
    assert choices==sorted(known)
    assert not set(choices).intersection("source_"+v.hex() for v in values)
