"""Validation of confirmed trip preferences."""

import re
from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .contracts import AttractionMode, Category, TripPreferences, SpendingStyle
from .currency.costs import validate_amount


def trip_days(start: date, end: date) -> int:
    return (end - start).days + 1


def discovery_cap(start: date, end: date, *, agent=False) -> int:
    days = trip_days(start, end)
    if not 1 <= days <= 10:
        raise ValueError("Trip must last one to ten days")
    return min(6 + 2 * days, 18) if agent else min(2 * days, 10)


def validate_trip(trip: TripPreferences, local_today: date, *, new_trip: bool = True) -> None:
    if not 1 <= len(trip.destination.strip()) <= 120:
        raise ValueError("Enter one destination of up to 120 characters")
    try:
        ZoneInfo(trip.zone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("Enter a valid destination time zone") from exc
    discovery_cap(trip.start, trip.end)
    if new_trip and trip.start < local_today:
        raise ValueError("Start date cannot be in the past")
    if type(trip.party_size) is not int or not 1 <= trip.party_size <= 12:
        raise ValueError("Party size must be between 1 and 12")
    if trip.rooms is not None and (type(trip.rooms) is not int or not 1 <= trip.rooms <= 6):
        raise ValueError("Room count must be between 1 and 6")
    if not 0 <= len(trip.interests) <= 5 or any(not 1 <= len(i.strip()) <= 120 for i in trip.interests):
        raise ValueError("Enter up to five interests of up to 120 characters each")
    if not isinstance(trip.mode, AttractionMode) or (trip.lodging_booked is not None and type(trip.lodging_booked) is not bool):
        raise ValueError("Select an attraction mode and lodging status")
    if trip.budget_style is not None and not isinstance(trip.budget_style, SpendingStyle):
        raise ValueError("Choose a spending style")
    if trip.total_budget_per_person is not None:
        validate_amount(trip.total_budget_per_person)
        if sum(trip.budgets.values()) > trip.total_budget_per_person:
            raise ValueError("The category amounts exceed your trip limit. Which should change?")
    if not re.fullmatch(r"[A-Z]{3}", trip.currency):
        raise ValueError("Enter a three-letter currency code")
    for amount in (*trip.budgets.values(), *trip.daily_limits.values()):
        validate_amount(amount)
