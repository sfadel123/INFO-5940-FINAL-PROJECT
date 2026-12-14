"""Checks shared by proposal generation and acceptance."""

from __future__ import annotations

from decimal import Decimal

from ..contracts import AttractionMode, Category


def validate_mode(mode: AttractionMode, activities: list[tuple[bool, bool]]) -> None:
    if mode is AttractionMode.HIDDEN_GEMS:
        if sum(overlap for overlap, _ in activities) > 1:
            raise ValueError("Hidden gems permits at most one baseline activity")
        if any(not overlap and not local for overlap, local in activities):
            raise ValueError("Non-baseline activities require locality evidence")


def verify_category_budgets(
    amounts: dict[Category, list[Decimal | None]], caps: dict[Category, Decimal],
) -> dict[Category, bool | None]:
    results = {}
    for category, cap in caps.items():
        items = amounts.get(category, [])
        known = sum((cost for cost in items if cost is not None), Decimal(0))
        results[category] = False if known > cap else None if None in items else True
    return results
