from decimal import Decimal

from travel_planner.currency.costs import Basis, display_cents, party_price, usd_per_unit


def test_lodging_occupancy_and_nights():
    assert party_price(Decimal("150"), Basis.ROOM, party_size=4, rooms=2, nightly=True, nights=3) == 900
    assert party_price(Decimal("150"), Basis.ROOM, party_size=4, nightly=True, nights=3) is None


def test_ecb_identity_ratio_and_final_rounding():
    assert usd_per_unit("USD", {}) == 1
    assert usd_per_unit("GBP", {"USD": Decimal("1.20"), "GBP": Decimal("0.8")}) == Decimal("1.5")
    assert display_cents(Decimal("1.005")) == Decimal("1.01")
