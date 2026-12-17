"""Evidence reference checks and mode scoring."""

from __future__ import annotations

from decimal import Decimal
from urllib.parse import urlsplit

from ..contracts import AttractionMode, Evidence


WEIGHTS = {
    AttractionMode.HIDDEN_GEMS: (25, 25, 15, 10, 15, 5, 5),
    AttractionMode.MIXED: (30, 15, 15, 10, 15, 5, 10),
    AttractionMode.ICONIC: (30, 5, 15, 10, 20, 10, 10),
}


def validate_reference(source: Evidence, owner_id: str, trip_id: str) -> None:
    if (source.owner_id, source.trip_id) != (owner_id, trip_id):
        raise ValueError("Evidence is unavailable for this trip")
    try:
        url = urlsplit(source.url)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
            raise ValueError("Invalid evidence URL")
        if any(ord(ch) <= 32 or ch == "\\" for ch in source.url):
            raise ValueError("Invalid evidence URL")
    except ValueError as exc:
        raise ValueError("Invalid evidence URL") from exc


def fit_score(mode: AttractionMode, factors: tuple[Decimal | None, ...]) -> Decimal:
    if len(factors) != 7:
        raise ValueError("Provide seven scoring factors")
    if any(factor not in (None, Decimal(0), Decimal("0.5"), Decimal(1)) for factor in factors):
        raise ValueError("Invalid fit factor")
    return sum(
        (weight * factor for weight, factor in zip(WEIGHTS[mode], factors) if factor is not None),
        Decimal(0),
    )
