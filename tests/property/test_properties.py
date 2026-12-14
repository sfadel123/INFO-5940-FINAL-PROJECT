from datetime import date, timedelta
from decimal import Decimal

from hypothesis import given, strategies as st

from travel_planner.application.admission import independent_venue_evidence
from travel_planner.currency.costs import Basis, party_price
from travel_planner.preferences import discovery_cap


@given(st.integers(min_value=1, max_value=10))
def test_discovery_allowance_is_bounded(days):
    start = date(2027, 1, 1)
    assert discovery_cap(start, start + timedelta(days=days - 1)) == min(2 * days, 10)


@given(
    st.decimals(min_value=0, max_value=100_000, places=2),
    st.integers(min_value=1, max_value=12),
)
def test_per_person_quote_scales_exactly(amount: Decimal, party: int):
    assert party_price(amount, Basis.PERSON, party_size=party) == amount * party


@given(st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", min_size=2, max_size=40))
def test_locality_evidence_requires_affirmative_claim_for_selected_venue(name):
    claim = f"{name} is independently owned"
    assert independent_venue_evidence(name, claim + ".") == claim
    assert independent_venue_evidence(name, f"{name} is not independently owned.") is None
    assert independent_venue_evidence(name, f"Other{name} is independently owned.") is None
