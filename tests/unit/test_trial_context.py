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


@given(st.sampled_from([("Busan, South Korea","Asia/Seoul"),("Kaohsiung, Taiwan","Asia/Taipei"),
                        ("Tbilisi, Georgia","Asia/Tbilisi"),("Bergen, Norway","Europe/Oslo"),
                        ("Nara, Japan","Asia/Tokyo"),("Mendoza, Argentina","America/Argentina/Mendoza")]),
       st.sampled_from(["","Europe/London","invalid"]))
def test_local_zone_from_territory(case,suggestion):
    from travel_planner.application.planning import destination_zone
    from zoneinfo import ZoneInfo
    place,expected=case
    assert destination_zone(place,suggestion)==expected
    assert ZoneInfo(destination_zone(place.lower(),suggestion)).key==expected


def test_multizone_destination_requires_local_evidence():
    from travel_planner.application.planning import destination_zone, recover_destination
    assert destination_zone("Yogyakarta, Indonesia") is None
    assert destination_zone("Yogyakarta, Indonesia","Asia/Jakarta")=="Asia/Jakarta"
    assert destination_zone("Paris, Texas") is None
    proposed={"destination":"Yogyakarta, Indonesia","zone":"Europe/Paris"}
    recover_destination({},proposed,"Plan a trip to Yogyakarta, Indonesia.")
    assert "zone" not in proposed


def test_no_technical_reply_for_single_zone_trip():
    from travel_planner.application.advisor import merge
    for destination,zone in (("Busan, South Korea","Asia/Seoul"),("Kaohsiung, Taiwan","Asia/Taipei"),
                             ("Tbilisi, Georgia","Asia/Tbilisi"),("Malmö, Sweden","Europe/Stockholm")):
        facts,_=merge({},dict(destination=destination,zone=""),"Plan a trip to "+destination+".",{},[],agent=True)
        assert facts["destination"]==destination and facts["zone"]==zone
