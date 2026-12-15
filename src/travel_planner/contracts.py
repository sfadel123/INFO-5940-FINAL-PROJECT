"""Shared trip and itinerary contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class Category(str, Enum):
    ACTIVITIES = "activities"
    FOOD = "food"
    LODGING = "lodging"


class SpendingStyle(str, Enum):
    AFFORDABLE = "budget-conscious"
    MODERATE = "moderate"
    PREMIUM = "high"
    FLEXIBLE = "flexible"


class AttractionMode(str, Enum):
    HIDDEN_GEMS = "hidden_gems"
    MIXED = "mixed"
    ICONIC = "iconic"


@dataclass(frozen=True)
class TripPreferences:
    destination: str
    zone: str
    start: date
    end: date
    party_size: int
    interests: tuple[str, ...]
    mode: AttractionMode
    budgets: dict[Category, Decimal]
    currency: str
    lodging_booked: bool | None
    rooms: int | None = None
    pace: str | None = None
    budget_style: SpendingStyle | None = None
    spending: dict[Category, SpendingStyle] = field(default_factory=dict)
    total_budget_per_person: Decimal | None = None
    daily_limits: dict[str, Decimal] = field(default_factory=dict)
    hard_limit: bool = False
    activities_per_day: int | None = None
    arrival_time: str | None = None
    departure_time: str | None = None
    context: tuple[str, ...] = ()
    food_preferences: tuple[str, ...] = ()
    tentative: tuple[str, ...] = ()
    rejected: tuple[str, ...] = ()
    accessibility: tuple[str, ...] = ()
    dietary: tuple[str, ...] = ()
    transportation: tuple[str, ...] = ()
    avoid: tuple[str, ...] = ()

    def style_for(self, category):
        return self.spending.get(category, self.budget_style or SpendingStyle.FLEXIBLE)


@dataclass(frozen=True)
class Evidence:
    owner_id: str
    trip_id: str
    url: str
    retrieved_at: datetime


@dataclass(frozen=True)
class ScheduledItem:
    item_id: str
    start: datetime
    end: datetime
    category: Category

@dataclass(frozen=True)
class Usage:
    inputs: int
    cached: int
    outputs: int


@dataclass(frozen=True)
class PreparedRequest:
    operation: str
    body: bytes = field(repr=False)
    digest: str
    output_limit: int


@dataclass(frozen=True)
class InferenceResult:
    status: str
    usage: Usage | None
    content: bytes | None = field(default=None, repr=False)
