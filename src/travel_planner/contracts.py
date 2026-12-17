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


# The same strict models supply the model-facing schema and domain deltas.
# Null fields are unchanged. Withdrawal is always explicit.
MoneyText = Annotated[str, Field(pattern=r"^(?:1000000000(?:\.0{1,6})?|(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,6})?)$")]
ClockText = Annotated[str, Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")]
DayText = Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")]
Count = Annotated[int, Field(ge=0,le=12)]
PartySize = Annotated[int, Field(ge=1,le=12)]
DailyCount = Annotated[int, Field(ge=1,le=4)]
CurrencyCode = Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
LodgingStatus = Literal["needed","booked","excluded","unknown"]
NeedText = Annotated[str, Field(min_length=2,max_length=100)]


class ChatFacts(PlannerInput):
    destination: Annotated[str, Field(min_length=1,max_length=120)] | None = None
    zone: Annotated[str, Field(min_length=1,max_length=100)] | None = None
    adults: Count | None = None
    children: Count | None = None
    party_size: PartySize | None = None
    group_description: ShortText | None = None
    lodging_status: LodgingStatus | None = None
    mode: Literal[*[m.value for m in AttractionMode]] | None = None
    pace: Annotated[str, Field(min_length=1,max_length=80)] | None = None
    activities_per_day: DailyCount | None = None
    arrival_time: ClockText | None = None
    departure_time: ClockText | None = None
    currency: CurrencyCode | None = None
    basis: Literal["person","group"] | None = None
    overall: MoneyText | None = None
    activities: MoneyText | None = None
    food: MoneyText | None = None
    lodging: MoneyText | None = None
    hard_limit: bool | None = None
    approximate: bool | None = None
    budget_style: Literal[*[m.value for m in SpendingStyle]] | None = None


class FactPatch(ChatFacts):
    start: DayText | None = None
    end: DayText | None = None


FactKey = Literal[*FactPatch.model_fields]


class NeedChange(PlannerInput):
    replaces: Reference | None
    field: Literal["interests", "requested_activities", "food_preferences", "dietary",
                   "accessibility", "avoid", "transportation", "tentative", "context", "rest_date"]
    value: NeedText | None
    strength: Literal["wish", "required", "exclude", "tentative"]
    frequency: Literal["once","general","ongoing","recurring","example"] | None
    cadence: ShortText | None = None
    quantity: Annotated[int, Field(ge=1)] | None = None
    scope: ShortText


class Change(PlannerInput):
    action: Literal["move", "remove", "replace", "add", "keep"]
    target: Reference | None
    request: ShortText


class TripDelta(PlannerInput):
    reply: Annotated[str, Field(min_length=1, max_length=600)]
    clear: list[FactKey] = Field(default_factory=list)
    needs: list[NeedChange]

    @classmethod
    def wire_schema(cls):
        schema = cls.model_json_schema()
        for node in [schema,*schema["$defs"].values()]:
            if "properties" in node:
                node["required"] = list(node["properties"])
                for field in node["properties"].values():
                    field.pop("default",None)
        return schema


class Undated(PlannerInput):
    duration_days: Annotated[int, Field(ge=1)] | None
    flexible_dates: bool


class Calendar(PlannerInput):
    start: DayText
    end: DayText


class ChatUpdate(TripDelta):
    facts: ChatFacts
    timing: Undated | Calendar | None
    prepare: bool


class TravelerTurn(TripDelta):
    intent: Literal["answer", "clarify", "update", "revise"]
    facts: FactPatch
    question_for: Literal["destination","dates","party","budget","lodging","interests",
                          "conflict","optional","revision"] | None = None
    changes: list[Change]


class FitLink(PlannerInput):
    need: Reference
    source: Reference
    feature: ShortText


class SupportedCandidate(Nomination):
    # Legacy topics are internal. Agent nominations supply evidence links.
    interests: Annotated[list[ShortText], Field(max_length=12)] = Field(default_factory=list)
    links: list[FitLink]


class CandidateBatch(PlannerInput):
    candidates: Annotated[list[SupportedCandidate], Field(min_length=1, max_length=5)]
