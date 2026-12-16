from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st

from travel_planner.application.admission import independent_venue_evidence
from travel_planner.contracts import Category, ScheduledItem
from travel_planner.currency.costs import Basis, party_price, usd_per_unit
from travel_planner.evaluation.metrics import ratio
from travel_planner.evaluation.service import project
from travel_planner.validation.schedule import validate_schedule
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


@given(st.integers(-30, 60), st.booleans(), st.booleans())
def test_transfer_boundary_in_either_input_order(gap, coordinated, reverse):
    start = datetime(2030, 6, 10, 10, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    meal = end + timedelta(minutes=gap)
    items = [
        ScheduledItem("visit", start, end, Category.ACTIVITIES),
        ScheduledItem("lunch", meal, meal + timedelta(hours=1), Category.FOOD),
    ]
    if reverse:
        items.reverse()
    args = (items, start.date(), start.date(), "UTC")
    if gap < (15 if coordinated else 30):
        with pytest.raises(ValueError, match="transfer|buffer"):
            validate_schedule(*args, coordinated=coordinated)
    else:
        validate_schedule(*args, coordinated=coordinated)


@given(st.decimals(min_value="0.5", max_value="2", places=6))
def test_usd_is_identity_even_with_euro_quotes(rate):
    assert usd_per_unit("USD", {"USD": rate}) == Decimal(1)


@given(st.lists(st.tuples(st.booleans(), st.one_of(st.none(), st.integers(1, 5))), max_size=40))
def test_detached_projection_and_denominators(rows):
    entries = [{"category": "food" if meal else "activities", "rating": rating,
                "title": "private", "owner": "private"} for meal, rating in rows]
    result = project({"mode": "mixed", "activities": entries, "owner": "private"},
                     ["private", "private"], [None] * len(rows))
    expected = [{"rating": rating, "source_available": None, "locality": False,
                 "baseline_overlap": False} for meal, rating in rows if not meal]
    assert result == {"final": {"mode": "mixed", "activities": expected, "revision_ids": [0]}}
    rated = [item["rating"] is not None for item in expected]
    assert ratio(rated) == {"count": sum(rated), "total": len(expected),
                            "fraction": sum(rated) / len(expected) if expected else None}
