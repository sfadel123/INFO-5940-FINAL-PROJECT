"""Decimal quote normalization and budget arithmetic."""

from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum


class Basis(str, Enum):
    PERSON = "person"
    PARTY = "party"
    ROOM = "room"


def validate_amount(amount: Decimal) -> None:
    if (
        not isinstance(amount, Decimal)
        or not amount.is_finite()
        or not 0 <= amount <= Decimal("1000000000")
        or amount.as_tuple().exponent < -6
    ):
        raise ValueError("Enter a finite nonnegative amount with up to six fractional digits")


def party_price(
    amount: Decimal, basis: Basis, *, party_size: int, rooms: int | None = None,
    nightly: bool = False, nights: int | None = None,
) -> Decimal | None:
    validate_amount(amount)
    if type(party_size) is not int or not 1 <= party_size <= 12:
        raise ValueError("Invalid party size")
    if not isinstance(basis, Basis):
        raise ValueError("Invalid price basis")
    if basis is Basis.ROOM:
        if rooms is None:
            return None
        if type(rooms) is not int or not 1 <= rooms <= 6:
            raise ValueError("Invalid room count")
        multiplier = rooms
    else:
        multiplier = party_size if basis is Basis.PERSON else 1
    if nightly:
        if nights is None:
            return None
        if type(nights) is not int or nights < 1:
            raise ValueError("Invalid night count")
        multiplier *= nights
    return amount * multiplier


def usd_per_unit(currency: str, quotes: dict[str, Decimal]) -> Decimal | None:
    if currency == "USD":
        return Decimal(1)
    usd = quotes.get("USD")
    source = Decimal(1) if currency == "EUR" else quotes.get(currency)
    if any(rate is None or not rate.is_finite() or rate <= 0 for rate in (usd, source)):
        return None
    return usd / source


def display_cents(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def standard_admission(quote: str | None) -> tuple[Decimal, str, Basis] | None:
    """Recognize an explicit standard admission price and payer basis."""
    if not quote:
        return None
    match = re.fullmatch(
        r"(?:standard|general) admission(?: is|:)?\s+"
        r"(?:(?P<symbol>[€£$])(?P<amount>\d{1,9}(?:[.,]\d{1,2})?)|"
        r"(?P<value>\d{1,9}(?:[.,]\d{1,2})?)\s+(?P<currency>[A-Z]{3}))"
        r"\s+per\s+(?P<basis>person|party)\.?",
        quote, re.IGNORECASE,
    )
    if not match:
        return None
    currency = {"€": "EUR", "£": "GBP"}.get(match["symbol"], match["currency"])
    if currency is None:
        return None
    amount = Decimal((match["amount"] or match["value"]).replace(",", "."))
    return amount, currency.upper(), Basis(match["basis"].lower())
