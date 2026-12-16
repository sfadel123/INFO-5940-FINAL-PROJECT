"""Shared trip and itinerary contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field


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


# The offline planner may select evidence IDs and times, never authoritative facts.
class PlannerInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


Reference = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,48}$")]
ShortText = Annotated[str, Field(min_length=1, max_length=160)]


class Visit(PlannerInput):
    candidate: Reference
    day: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
    start: Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")]
    minutes: Annotated[int, Field(ge=5, le=720)]
    meal: Literal["Lunch", "Dinner", "None"]


class Proposal(PlannerInput):
    visits: Annotated[list[Visit], Field(min_length=1, max_length=60)]


class ContextRequest(PlannerInput):
    section: Literal["preferences", "schedule", "all"]


class ResearchRequest(PlannerInput):
    query: ShortText
    purpose: Literal["activity", "meal", "lodging", "followup"]
    language: Annotated[str, Field(pattern=r"^[a-z]{2,3}(-[A-Z]{2})?$")]


class Inspection(PlannerInput):
    candidate: Reference
    fields: Annotated[list[Literal["identity", "hours", "price", "meals", "location"]], Field(min_length=1, max_length=5)]


class GeographyRequest(PlannerInput):
    candidates: Annotated[list[Reference], Field(min_length=1, max_length=5)]
    day: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
    mode: Literal["walking", "driving", "transit"]


class CostRequest(PlannerInput):
    offers: Annotated[list[Reference], Field(min_length=1, max_length=16)]


class CandidateEvidence(PlannerInput):
    candidate: Reference
    title: Annotated[str, Field(min_length=1, max_length=180)]
    evidence: Annotated[str, Field(min_length=1, max_length=1600)]
    url: Annotated[str, Field(min_length=1, max_length=2048)]
    offer: Reference | None
    retrieved_at: datetime


class Lookup(PlannerInput):
    query: ShortText
    language: Annotated[str, Field(pattern=r"^[a-z]{2,3}(-[A-Z]{2})?$")]
    purpose: Literal["baseline", "activity", "meal", "lodging", "followup"]
    page: Annotated[int, Field(ge=0, le=50)]


class Passage(PlannerInput):
    source: Reference
    offset: Annotated[int, Field(ge=0, le=262144)]


class Listing(PlannerInput):
    source: Reference
    name: ShortText
    evidence: Annotated[str, Field(min_length=2, max_length=4000)] | None
    aliases: Annotated[list[ShortText], Field(max_length=5)]
    address: ShortText | None
    meeting: ShortText | None
    hours: ShortText | None
    price: Annotated[str, Field(min_length=1,max_length=360)] | None
    includes: Literal["lunch","dinner"] | None


class Nomination(PlannerInput):
    listings: Annotated[list[Listing], Field(min_length=1,max_length=5)]
    category: Literal["activities","food"]
    interests: Annotated[list[ShortText], Field(max_length=12)]
    reason: Annotated[str, Field(min_length=8,max_length=320)]


class InspectEvidence(PlannerInput):
    request: Passage | Nomination | Inspection


class EditIntent(PlannerInput):
    action: Literal["move","replace","remove","add","clarify","question"]
    candidate: Reference | None
    response: Annotated[str, Field(min_length=1,max_length=400)]
