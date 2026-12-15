"""The group range is invariant under changes to the number of travelers."""
import json
from decimal import Decimal

from hypothesis import given, strategies as st

from travel_planner.application.spending import update_spending


@given(low=st.integers(1, 250), width=st.integers(1, 250),
       size=st.integers(1, 12), new_size=st.integers(1, 12),
       separator=st.sampled_from(["–", "-", " to "]))
def test_group_range_round_trip(low, width, size, new_size, separator):
    facts, state = {"party_size": size}, {}
    high = low + width
    update_spending(facts, {}, f"Budget {low}{separator}{high}k for all of us", {}, state)
    restored = json.loads(json.dumps(state))
    updated = dict(facts, party_size=new_size)
    update_spending(updated, facts, "", {}, restored)
    spec = restored["limits"]["overall"]
    assert spec == state["limits"]["overall"]
    assert (spec["minimum"], spec["amount"], spec["basis"]) == (str(low*1000), str(high*1000), "group")
    remaining = Decimal(high*1000) - Decimal(updated["total_budget_per_person"])*new_size
    assert 0 <= remaining < Decimal("0.000001")*new_size
