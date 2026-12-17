"""Browser endpoints for the explicit sample walkthrough."""

import asyncio
from copy import deepcopy
import os
import sys
from pathlib import Path
import json
from hashlib import sha256
from threading import Event, Lock
from time import monotonic
from typing import Annotated, Literal
from uuid import uuid4
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from fastapi.responses import StreamingResponse
from decimal import Decimal
from secrets import token_urlsafe

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from ..adapters.model import ModelResponseError
from ..adapters.search import SearchError
from ..application.advisor import extraction_schema, merge, next_step, respond, review_action, review_summary
from ..application.planning import InterviewConstraintKind, budget_split_only
from ..application.revisions import BudgetRevisions
from ..contracts import AttractionMode, Category, SpendingStyle, DailyCount, PartySize, CurrencyCode, LodgingStatus
from ..application.trip_views import activity_id, revise_report, saved_view, snapshot
from ..exports import calendar, html
from ..geography.locations import PublicPlaces
from ..geography.weather import PublicForecasts
from ..repositories.sqlite import VersionConflict
from ..identity.accounts import COOKIE, account_routes, require


ActivityRequest = Annotated[str, StringConstraints(min_length=2, max_length=100, strip_whitespace=True)]


class TripInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    destination: str = Field(max_length=120)
    zone: str = Field(max_length=100)
    start: date
    end: date
    party_size: PartySize
    requested_activities: list[ActivityRequest] = Field(default_factory=list, max_length=5)
    interests: list[str] = Field(default_factory=list, max_length=5)
    budgets: dict[Category, Decimal] = Field(default_factory=dict)
    budget_style: SpendingStyle | None = None
    spending: dict[Category, SpendingStyle] = Field(default_factory=dict)
    total_budget_per_person: Decimal | None = Field(default=None, ge=0, le=1_000_000_000)
    daily_limits: dict[Literal['overall', 'activities', 'food', 'lodging'], Decimal] = Field(default_factory=dict)
    hard_limit: bool = False
    context: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    food_preferences: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    tentative: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    rejected: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    accessibility: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    dietary: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    transportation: list[ActivityRequest] = Field(default_factory=list, max_length=8)
    avoid: list[ActivityRequest] = Field(default_factory=list, max_length=12)
    lodging_status: LodgingStatus | None = None
    family_trip: bool = False
    stay_type: Literal["hotel","apartment","hostel"] | None = None
    lodging_booked: bool | None = None
    mode: AttractionMode = AttractionMode.MIXED
    currency: CurrencyCode = "USD"
    activities_per_day: DailyCount | None = None
    arrival_time: str | None = Field(default=None, pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    departure_time: str | None = Field(default=None, pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    pace: str | None = Field(default=None, max_length=80)
    use_qwen: bool = False
    use_live_sources: bool = False


class InterviewTurn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=2500)
    draft_id: str | None = Field(default=None, max_length=36)
    saved_trip_id: str | None = Field(default=None, max_length=36)
    saved_version: int | None = Field(default=None, ge=1)


class InterviewConfirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    draft_id: str = Field(max_length=36)


class InterviewConstraint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: InterviewConstraintKind
    quote: str = Field(min_length=1, max_length=240)


class SpendingLimit(BaseModel):
    category: Literal["overall","activities","food","lodging"]
    amount: str = Field(pattern=r"^[0-9]{1,9}(?:[.][0-9]{1,6})?$")
    daily: bool
    strict: bool
    basis: Literal["group","person","unknown"]


class InterviewFacts(BaseModel):
    public_searches: list[dict[str,str]] | None = None
    limits: list[SpendingLimit] | None = None
    clear_limits: list[str] | None = None
    family_trip: bool | None = None
    discovery: bool | None = None
    arrival_time: str | None = None
    departure_time: str | None = None
    activities_per_day: DailyCount | None = None
    stay_type: Literal["hotel","hostel","apartment"] | None = None
    occasion: ActivityRequest | None = None
    party_description: ActivityRequest | None = None
    routine: ActivityRequest | None = None
    travel_purpose: ActivityRequest | None = None
    party_quote: str | None = Field(default=None, max_length=160)
    lodging_status: Literal["needed", "booked", "excluded", "unknown"] | None = None
    lodging_quote: str | None = Field(default=None, max_length=240)
    budget_basis: Literal["group", "person"] | None = None
    budget_quote: str | None = Field(default=None, max_length=200)
    intent: str | None = None
    question: str | None = Field(default=None, max_length=160)
    correction: str | None = None
    ambiguity: str | None = None
    remove: list[ActivityRequest] | None = None
    rejected: list[ActivityRequest] | None = None
    tentative: list[ActivityRequest] | None = None
    accessibility: list[ActivityRequest] | None = None
    food_preferences: list[ActivityRequest] | None = None
    advisor_note: str | None = Field(default=None, max_length=320)
    budget_style: SpendingStyle | None = None
    spending: dict[Category, SpendingStyle] | None = None
    context: list[ActivityRequest] | None = None
    dietary: list[ActivityRequest] | None = None
    transportation: list[ActivityRequest] | None = None
    avoid: list[ActivityRequest] | None = None
    model_config = ConfigDict(extra="forbid")

    destination: str | None = Field(default=None, max_length=120)
    zone: str | None = Field(default=None, max_length=100)
    start: date | None = None
    end: date | None = None
    duration_days: int | None = Field(default=None, ge=1, le=10, strict=True)
    party_size: int | None = Field(default=None, ge=1, le=12, strict=True)
    requested_activities: list[ActivityRequest] | None = Field(default=None, max_length=5)
    interests: list[str] | None = Field(default=None, min_length=1, max_length=5)
    budgets: dict[Category, Decimal] | None = None
    total_budget_per_person: Decimal | None = Field(default=None, ge=0, le=1_000_000_000)
    include_transport: bool | None = Field(default=None, strict=True)
    lodging_booked: bool | None = Field(default=None, strict=True)
    mode: AttractionMode | None = None
    currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")
    pace: str | None = Field(default=None, max_length=80)
    unsupported_requirements: list[InterviewConstraint] | None = Field(default=None, max_length=8)
    withdrawn_requirements: list[InterviewConstraint] | None = Field(default=None, max_length=8)
    conflict: Literal["destination", "dates", "budget"] | None = None


def usable_interview_facts(extracted, rejected=None):
    """Validate each model field independently before merging it into the draft."""
    facts = {}
    for name, value in extracted.items():
        if name not in InterviewFacts.model_fields or value is None or (rejected is not None and value in ("",[])):
            continue
        try:
            facts.update(InterviewFacts.model_validate({name: value}).model_dump(mode="json", exclude_none=True))
        except ValidationError as error:
            if rejected is not None:
                rejected[name] = error.errors(include_input=False)[0]["type"]
    return facts


class AcceptInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(min_length=1, max_length=100)
    expected_version: int = Field(ge=0)


class Selection(AcceptInput):
    lodging_index: int | None = Field(default=None, ge=0, le=2)


class ChatEdit(AcceptInput):
    message: str = Field(min_length=1, max_length=2000)


class WorkingVersion(Selection):
    token: str | None = Field(default=None, max_length=64)
    page: int = Field(default=0, ge=0, le=100)


class MapSelection(WorkingVersion):
    center_only: bool = False
    research_stop: int | None = Field(default=None,ge=1)


class WorkingEdit(WorkingVersion):
    message: str = Field(min_length=1, max_length=2000)
    focus: str | None = Field(default=None, max_length=64)


class MoveInput(AcceptInput):
    index: int = Field(ge=0)
    day: date


class BudgetInput(AcceptInput):
    amount: str = Field(max_length=100)


class ReportInput(AcceptInput):
    index: int | None = Field(default=None, ge=0)
    rating: int | None = Field(default=None, ge=1, le=5, strict=True)
    favorite: bool | None = None
    visited: bool | None = None
    completed: bool | None = None
    feedback: str | None = Field(default=None, max_length=2000)


def sample_routes(trips, *, places=None, forecasts=None, routing=None):
    routes = APIRouter(prefix="/sample")
    repo = trips.repository
    places = places if places is not None else PublicPlaces()
    trips.cached_place = getattr(places, "cached_exact", None)
    forecasts = forecasts if forecasts is not None else PublicForecasts()

    def digest(token):
        return sha256(token.encode()).hexdigest()
    revisions = BudgetRevisions(trips.repository)
    interview_drafts = {}
    interview_lock = Lock()

    def clear_draft(identity):
        with interview_lock:
            interview_drafts.pop(identity, None)
        with draft_lock:
            for key in list(drafts):
                if key[0] == identity:
                    del drafts[key]

    routes.include_router(account_routes(repo, clear_draft))

    def owner(request):
        session = request.cookies.get("sample_session")
        if request.headers.get("origin") not in {None, str(request.base_url).rstrip("/")}:
            raise HTTPException(403, "Open the preview on this local site")
        if request.cookies.get(COOKIE):
            if request.method != "GET" and request.headers.get("origin") != str(request.base_url).rstrip("/"):
                raise HTTPException(403, "Open the planner on this site.")
            return require(repo, request)["owner"]
        identity = repo.session_owner(digest(session)) if session else None
        if identity is None:
            raise HTTPException(401, "Open the sample page again")
        return identity

    @routes.get("/session")
    def session(request: Request, response: Response):
        existing = request.cookies.get("sample_session")
        if not existing or not repo.session_owner(digest(existing)):
            key = token_urlsafe(32)
            repo.session_owner(digest(key), token_urlsafe(24))
            response.set_cookie("sample_session", key, httponly=True, samesite="strict", path="/sample")
        return {"mode": "synthetic"}

    speech_lock = asyncio.Lock()

    @routes.get("/voice")
    def voice_ready():
        if trips.offline is not None:
            return {"ready":False}
        directory = Path(os.environ.get("TRAVEL_VOICE_DIR", ".runtime/voice"))
        return {"ready": (directory / "ggml-tiny.en.bin").is_file() and
                (directory / "packages/pywhispercpp/model.py").is_file()}

    @routes.post("/voice")
    async def transcribe(request: Request):
        owner(request)
        if request.headers.get("content-type") != "audio/pcm":
            raise HTTPException(415, "Use mono PCM at 16 kHz.")
        audio = bytearray()
        async for chunk in request.stream():
            if len(audio) + len(chunk) > 30 * 32000:
                raise HTTPException(413, "Record up to 30 seconds.")
            audio.extend(chunk)
        if len(audio) < 8000 or len(audio) % 2:
            raise HTTPException(422, "Record at least a few words.")
        if not voice_ready()["ready"]:
            raise HTTPException(503, "Local speech setup is missing.")
        if speech_lock.locked():
            raise HTTPException(429, "Another recording is being transcribed. Try again shortly.")
        worker = Path(__file__).resolve().parents[1] / "adapters/dictation.py"
        async with speech_lock:
            process = await asyncio.create_subprocess_exec(
                sys.executable, "-IS", str(worker), stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
            )
            try:
                output, _ = await asyncio.wait_for(process.communicate(bytes(audio)), timeout=60)
            except TimeoutError:
                raise HTTPException(504, "Local dictation timed out. Try a shorter recording.")
            finally:
                if process.returncode is None:
                    process.kill()
                    await process.wait()
            if process.returncode:
                raise HTTPException(503, "Local dictation could not start. Check the voice setup.")
            transcript = output.decode("utf-8", errors="replace").strip()
            if not transcript:
                raise HTTPException(422, "No speech detected. Check your microphone input and try again.")
            return {"text": transcript}

    def trip_stream(details, request, identity, on_close=None):
        request_id = str(uuid4())
        loop = asyncio.get_running_loop()
        events = asyncio.Queue()
        stopped = Event()

        def progress(message):
            if stopped.is_set():
                raise InterruptedError
            loop.call_soon_threadsafe(events.put_nowait, {"type": "phase", "message": message})

        def run():
            try:
                plan, trip_id = trips.preview(identity, details, progress=progress)
                event = {"type": "result", "plan": plan, "trip_id": trip_id, "version": 0}
            except InterruptedError:
                return
            except (ModelResponseError, SearchError, ValueError, KeyError) as exc:
                event = {"type": "error", "message": getattr(exc,"safe_detail",str(exc))}
            except Exception:
                event = {"type": "error", "message": "Preview interrupted. Try again."}
            if not stopped.is_set():
                loop.call_soon_threadsafe(events.put_nowait, event)

        async def frames():
            next_update = monotonic() + 15
            worker = asyncio.create_task(asyncio.to_thread(run))
            generated = False
            try:
                yield json.dumps({"request_id": request_id, "type": "ack"}) + "\n"
                while True:
                    if await request.is_disconnected():
                        return
                    try:
                        event = await asyncio.wait_for(events.get(), timeout=0.5)
                    except asyncio.TimeoutError:
                        if monotonic() < next_update:
                            continue
                        event = {"type": "phase", "message": "Still waiting for the planner…"}
                    next_update = monotonic() + 15
                    generated = event["type"] == "result"
                    yield json.dumps({"request_id": request_id, **event}) + "\n"
                    if event["type"] in {"result", "error"}:
                        return
            finally:
                stopped.set()
                worker.cancel()
                if on_close is not None:
                    on_close(generated)

        return StreamingResponse(frames(), media_type="application/x-ndjson")

    @routes.post("/trips/stream")
    async def stream(details: TripInput, request: Request):
        identity = owner(request)
        if not details.use_live_sources:
            raise HTTPException(422, "Select live sources to stream a preview.")
        return trip_stream(details.model_dump(), request, identity)

    def get_draft(identity, draft_id):
        draft = interview_drafts.get(identity)
        if draft is None or draft["id"] != draft_id or draft["expires"] <= monotonic():
            raise HTTPException(409, "This trip draft has expired or changed. Start a new conversation.")
        return draft

    @routes.post("/interview")
    def interview(turn: InterviewTurn, request: Request):
        if trips.interactive_agent:
            from ..application.conversation import intake
            identity = owner(request)
            if turn.saved_trip_id:
                raise HTTPException(409,"Use this itinerary’s draft to change a saved trip.")
            with interview_lock:
                prior = get_draft(identity,turn.draft_id) if turn.draft_id else None
            try:
                draft = intake(trips, turn.message, prior)
            except ModelResponseError as exc:
                raise HTTPException(503,"Chat paused. Prior answers preserved. "+str(exc)) from exc
            except ValueError as exc:
                raise HTTPException(422,str(exc)) from exc
            with interview_lock:
                if prior:
                    get_draft(identity,turn.draft_id)
                if identity not in interview_drafts and len(interview_drafts)>=128:
                    interview_drafts.pop(next(iter(interview_drafts)))
                draft.update(id=str(uuid4()),expires=monotonic()+1800)
                interview_drafts[identity] = draft
            return dict(draft_id=draft["id"],topic=draft["state"]["topic"],summary=draft["summary"],
                        ready=draft["trip"] is not None,message=draft["message"],
                        facts={k:v for k,v in draft["facts"].items() if k in TripInput.model_fields})
        from ..application.advisor import coordinated_schema, coordinated_merge
        coordinated = getattr(trips.model,"current_intake",False) is True
        agent = coordinated or bool(trips.trial and trips.trial.budget.slot.arm=="agent")
        identity = owner(request)
        with interview_lock:
            prior = get_draft(identity, turn.draft_id) if turn.draft_id else None
            if not coordinated and prior and prior["trip"] is not None:
                state = prior["state"]
                action = review_action(turn.message, state["topic"], state.get("inquiry"))
                if action:
                    facts = prior["facts"]
                    if prior.get("preview_requested"):
                        action = "existing"
                        message = "I’ve already started that itinerary. Tell me what you’d like to change."
                    elif action == "pause":
                        message = "I’ll hold off. What would you like to change?"
                        state["topic"] = "paused"
                    else:
                        message = f"I’ll put together your {facts['destination']} itinerary now."
                    prior["history"] = [*prior["history"][-7:], {"traveler": turn.message, "planner": message}]
                    prior["last_reply"] = turn.message
                    prior["expires"] = monotonic() + 1800
                    return {"draft_id": prior["id"], "message": message, "action": action,
                            "topic": state["topic"], "ready": action != "existing",
                            "facts": {"mode": "mixed", "currency": None if state.get("limits") else "USD", **facts}}
        if turn.saved_trip_id:
            if prior or not turn.saved_version:
                raise HTTPException(422, "Choose one saved itinerary to update.")
            try:
                row = repo.load(identity, turn.saved_trip_id)
            except LookupError as exc:
                raise HTTPException(404, "Trip unavailable") from exc
            if not row["accepted_json"] or row["version"] != turn.saved_version:
                raise HTTPException(409, "Reload the latest saved trip before making changes.")
            # Resume only traveler preferences. Never send search results or private reports to the model.
            preferences = json.loads(row["preferences_json"])
            fields = TripInput.model_fields.keys() - {"use_qwen", "use_live_sources"}
            limits = dict(preferences.get("budgets", {}))
            if preferences.get("total_budget_per_person") is not None:
                limits["overall"] = preferences["total_budget_per_person"]
            daily = preferences.get("daily_limits", {})
            specs = {key: dict(amount=str(daily.get(key, value)), basis="person",
                               daily=key in daily, strict=preferences.get("hard_limit", False))
                     for key, value in limits.items()}
            specs.update(preferences.get("budget_specs", {}))
            prior = {"facts": {k: preferences[k] for k in fields if preferences.get(k) is not None},
                     "history": [], "unsupported": [], "state": {"topic": "review", "limits": specs}}
            if agent:
                prior["state"]["notes"] = preferences.get("agent_notes",{})
                prior["facts"]["context"] = list(prior["state"]["notes"].values())
        current = prior["facts"] if prior else {}
        history = prior["history"] if prior else []
        unsupported = prior["unsupported"] if prior else []
        previous = prior or {}
        state = deepcopy(previous.get("state", {}))
        started = monotonic()
        rejected = {}
        try:
            schema = coordinated_schema() if coordinated else extraction_schema(agent=agent)
            active = dict(current)
            if agent:
                active.pop("context",None)
                active.update(state.get("notes",{}))
                active["pending_topic"] = state.get("topic")
            shortcut = not coordinated and budget_split_only(turn.message)
            result = {} if shortcut else trips.interview(
                turn.message, {**active, **({"budget_specs": state["limits"]} if state.get("limits") else {})}, unsupported, schema,
                previous_reply=previous.get("last_reply"), history=history,
            )
            proposed = usable_interview_facts(result,rejected)
            extraction = ("rules" if shortcut else
                          "model" if all(k in result for k in schema["required"]) else "partial")
        except ModelResponseError as exc:
            if getattr(exc,"safe_detail",None):
                raise HTTPException(503,"Your previous answers are safe. "+exc.safe_detail) from None
            proposed = {}
            extraction = "unavailable"
        if agent and extraction=="unavailable":
            if getattr(trips.model,"current_intake",False) is True:
                raise HTTPException(503,"Chat paused during trip intake. Prior answers are unchanged.")
            raise HTTPException(503,"Evaluation interview interrupted. Prior answers are unchanged.")
        if coordinated:
            facts, unsupported = coordinated_merge(current,proposed,state,unsupported)
            invalid = list(rejected)
            if invalid:
                state["problem"] = "Please clarify " + ", ".join(k.replace("_"," ") for k in invalid) + "."
        else:
            facts, unsupported = merge(current, proposed, turn.message, state, unsupported,agent=agent)
        if (getattr(trips.model,"current_intake",False) is True and facts.get("destination")
                and not facts.get("zone") and not state.get("choose_city")
                and state.get("zone_checked")!=facts["destination"]):
            state["zone_checked"] = facts["destination"]
            try:
                zone = trips.model.resolve_zone(facts["destination"])
            except ModelResponseError:
                zone = None
            if zone:
                facts["zone"] = zone
        if prior is None and request.cookies.get(COOKIE):
            defaults = json.loads(require(repo, request)["profile"])
            for key in ("interests", "pace", "budget_style", "currency"):
                if defaults.get(key) and not facts.get(key):
                    facts[key] = defaults[key]
            for key in ("dietary", "accessibility"):
                value = defaults[key]
                if key not in facts and value.lower() not in {"none", "prefer not to share"}:
                    facts[key] = [value]
        topic, prompt = next_step(facts, unsupported, state)
        if coordinated and state.get("problem"):
            topic,prompt = "clarify",state["problem"]
        valid_trip = None
        if topic in {"review", "interests"}:
            try:
                confirmed = {key: value for key, value in facts.items() if key in TripInput.model_fields}
                valid_trip = TripInput.model_validate({**confirmed, "use_live_sources": True}).model_dump()
                trips.check_details(valid_trip)
                valid_trip["budget_specs"] = deepcopy(state.get("limits", {}))
                if agent:
                    valid_trip["agent_notes"] = dict(state.get("notes",{}))
                    if coordinated:
                        valid_trip["public_searches"] = state.get("public_searches",[])
            except (ValueError, KeyError) as exc:
                valid_trip = None
                topic = "clarify"
                prompt = ("That start date has passed. When would you like to go?" if "past" in str(exc)
                          else "Something in the trip summary looks unusual. Which detail should we adjust?")
        state["topic"] = topic
        state["extraction"] = extraction
        pending_currency = topic == "currency" and not state.get("mixed_currency") and not facts.get("currency")
        visible = facts
        if coordinated:
            # Preserve the two planning roles while displaying each exact label once.
            requested = {s.casefold() for s in facts.get("requested_activities",())}
            visible = dict(facts,interests=[s for s in facts.get("interests",()) if s.casefold() not in requested])
            state.pop("shown_summary",None)
        summary = review_summary(visible, state) if (valid_trip or pending_currency) and (coordinated or not state.get("inquiry")) else None
        if summary and pending_currency:
            summary["question"] = prompt
        if summary:
            if coordinated and proposed.get("advisor_note"):
                summary["note"] = proposed["advisor_note"]
            if extraction == "unavailable" and not pending_currency:
                summary["question"] = "I could only process part of that message. Does this look right, or would you like to change anything?"
            message = "\n".join([summary["title"], *(f"{k}: {v}" for k, v in summary["rows"]), summary["question"]])
        elif coordinated:
            reply = proposed.get("advisor_note","")
            if invalid or state.get("problem") or (topic=="clarify" and not reply):
                message = " ".join(dict.fromkeys(filter(None,(reply,prompt))))
            else:
                message = reply or "I didn’t receive a follow-up from the planner. Your trip details are still here."
        else:
            message = respond(facts, state, proposed, previous, prompt, turn.message)
        if coordinated and callable(getattr(trips.model,"record_validation",None)):
            keys = set(InterviewFacts.model_fields)
            present = lambda row: sorted(k for k in keys if row.get(k) not in (None,"",[]))
            trips.model.record_validation(stage="intake_decision", before=present(current),
                supplied=present(result), validated=present(proposed), rejected=rejected,
                after=present(facts), changed=sorted(k for k in keys if facts.get(k)!=current.get(k)),
                retained_searches=len(state.get("public_searches",[])), inquiry=bool(state.get("inquiry")),
                derived_end=bool(facts.get("end") and "end" not in proposed and current.get("end")!=facts["end"]),
                topic=topic, ready=bool(valid_trip), elapsed_ms=round((monotonic()-started)*1000),
                origin="summary_with_note" if summary and summary.get("note") else "summary" if summary else "guard" if invalid or topic=="clarify" else
                       "model" if reply else "empty_reply")
        draft_id = str(uuid4())
        with interview_lock:
            if turn.draft_id:
                get_draft(identity, turn.draft_id)
            expired = [key for key, draft in interview_drafts.items() if draft["expires"] <= monotonic()]
            for key in expired:
                interview_drafts.pop(key)
            if identity not in interview_drafts and len(interview_drafts) >= 128:
                interview_drafts.pop(next(iter(interview_drafts)))
            interview_drafts[identity] = {
                "id": draft_id, "facts": facts, "trip": valid_trip, "unsupported": unsupported,
                "history": [*history[-7:], {"traveler": turn.message, "planner": message}],
                "last_reply": turn.message, "state": state, "expires": monotonic() + 1800,
            }
        return {"draft_id": draft_id, "extraction": extraction, "topic": topic, "summary": summary, "message": message, "ready": valid_trip is not None,
                "facts": {"mode": "mixed", "currency": None if state.get("limits") else "USD", **facts}}

    @routes.post("/interview/preview")
    async def confirmed_interview(confirmation: InterviewConfirmation, request: Request):
        identity = owner(request)
        with interview_lock:
            draft = get_draft(identity, confirmation.draft_id)
            if draft["trip"] is None:
                raise HTTPException(422, "Complete the trip details before generating an itinerary.")
            if draft.get("preview_requested"):
                raise HTTPException(409, "This draft already requested an itinerary.")
            draft["preview_requested"] = True

        def release_retry(generated):
            if not generated:
                with interview_lock:
                    draft["preview_requested"] = False

        return trip_stream(draft["trip"], request, identity, on_close=release_retry)

    @routes.post("/trips", status_code=201)
    def preview(details: TripInput, request: Request):
        identity = owner(request)
        try:
            plan, trip_id = trips.preview(identity, details.model_dump())
        except (ModelResponseError, SearchError) as exc:
            raise HTTPException(503, getattr(exc,"safe_detail",str(exc))) from exc
        except (ValueError, KeyError) as exc:
            raise HTTPException(422, str(exc)) from exc
        return {"trip_id": trip_id, "version": 0, "plan": plan}

    @routes.post("/trips/{trip_id}/accept")
    def accept(trip_id: str, selection: Selection, request: Request):
        identity = owner(request)
        try:
            return trips.accept(identity, trip_id, selection.request_id, selection.expected_version, selection.lodging_index)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc

        except ValueError as exc:
            raise HTTPException(409,"Refresh this preview.") from exc

    @routes.post("/trips/{trip_id}/chat-preview")
    def chat_preview(trip_id: str, change: ChatEdit, request: Request):
        if trips.interactive_agent:
            raise HTTPException(409,"Use the agent draft and confirm the preview.")
        from ..application.chat_edits import resolve

        identity = owner(request)
        try:
            row = repo.load(identity, trip_id)
            if not row["accepted_json"] or row["version"] != change.expected_version:
                raise VersionConflict("Reload the latest saved trip before making changes.")
            plan = json.loads(row["accepted_json"])
            if not plan.get("activities"):
                raise ValueError("Choose a saved live itinerary to make changes.")
            edit = resolve(change.message, plan, json.loads(row["preferences_json"]))
            if "message" in edit or edit.get("replan"):
                return edit
            args = identity, trip_id, change.request_id, change.expected_version
            if edit["kind"] == "move":
                result = revisions.move(*args, edit["index"], edit["day"])
            else:
                result = revisions.preview(*args, edit["amount"])
            return {"kind": edit["kind"], **result}
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @routes.post("/trips/{trip_id}/budget-preview")
    def budget_preview(trip_id: str, change: BudgetInput, request: Request):
        if trips.interactive_agent:
            raise HTTPException(409,"Use the agent draft and confirm the preview.")
        try:
            return revisions.preview(owner(request), trip_id, change.request_id, change.expected_version, change.amount)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @routes.post("/trips/{trip_id}/budget-confirm")
    def budget_confirm(trip_id: str, change: AcceptInput, request: Request):
        if trips.interactive_agent:
            raise HTTPException(409,"Use the agent draft and confirm the preview.")
        try:
            return revisions.confirm(owner(request), trip_id, change.request_id, change.expected_version)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc

    @routes.post("/trips/{trip_id}/move-preview")
    def move_preview(trip_id: str, change: MoveInput, request: Request):
        if trips.interactive_agent:
            raise HTTPException(409,"Use the agent draft and confirm the preview.")
        try:
            return revisions.move(owner(request), trip_id, change.request_id, change.expected_version,
                                  change.index, change.day)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @routes.post("/trips/{trip_id}/move-confirm")
    def move_confirm(trip_id: str, change: AcceptInput, request: Request):
        if trips.interactive_agent:
            raise HTTPException(409,"Use the agent draft and confirm the preview.")
        try:
            return revisions.confirm(owner(request), trip_id, change.request_id, change.expected_version, move=True)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc

    @routes.get("/saved")
    def saved(request: Request):
        views = []
        for row in repo.saved_trips(owner(request)):
            details = json.loads(row["preferences_json"])
            views.append({**saved_view(row), "party_size": details.get("party_size")})
        for view in views:
            plan = view["plan"]
            view["activity_ids"] = [activity_id(item) for item in plan.get("activities", [plan])]
        return views

    @routes.get("/recap")
    def history_recap(request: Request, year: int, month: int | None = None):
        from ..profiles.history import recap

        identity = owner(request)
        records = []
        for row in repo.saved_trips(identity):
            view = saved_view(row)
            plan, report = view["plan"], view["report"]
            activity_reports = report.get("reports", {})
            activities = []
            for item in plan.get("activities", [plan]):
                if item.get("category") == "food":
                    continue
                details = activity_reports.get(activity_id(item), {})
                activities.append({"completed": details.get("visited"), "highlight": details.get("favorite")})
            records.append({"owner": identity, "trip_id": view["trip_id"], "start": view["start"],
                            "saved": True, "completed": report.get("completed"),
                            "synthetic": "activities" not in plan, "activities": activities})
        try:
            return recap(records, identity, year, month)
        except ValueError as exc:
            raise HTTPException(422, "Choose a valid month and year") from exc

    @routes.post("/trips/{trip_id}/report")
    def report(request: Request, trip_id: str, change: ReportInput):
        try:
            return repo.save_report(owner(request), trip_id, change.expected_version,
                                    lambda row, prior: revise_report(row, prior, change))
        except LookupError as exc:
            raise HTTPException(404, "Trip or activity unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @routes.get("/trips/{trip_id}/export/{kind}")
    def export(request: Request, trip_id: str, kind: str, version: int, download: bool = False):
        if kind not in ("html", "ics"):
            raise HTTPException(404, "Export unavailable")
        try:
            view = snapshot(repo, owner(request), trip_id, version)
        except LookupError as exc:
            raise HTTPException(404, "Trip unavailable") from exc
        except VersionConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        headers = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                   "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'"}
        if download or kind == "ics":
            headers["Content-Disposition"] = f'attachment; filename="itinerary.{kind}"'
        return Response(html.render(view) if kind == "html" else calendar.render(view),
                        media_type="text/html" if kind == "html" else "text/calendar",
                        headers=headers)

    # Private candidate snapshots are scoped to one owner, trip and base version.
    from ..geography.preview import geography as public_geography
    from ..application.working import revise
    drafts = {}
    draft_lock = Lock()
    pending_questions = {}

    def working(identity, trip_id, command):
        try:
            row = repo.load(identity,trip_id)
        except LookupError:
            raise HTTPException(404,"Trip unavailable")
        if row["version"] != command.expected_version:
            raise HTTPException(409,"This itinerary changed. Reopen the latest version.")
        details = json.loads(row["preferences_json"])
        if command.token:
            with draft_lock:
                entry = drafts.get((identity,trip_id,row["version"],command.token))
                if not entry or entry[0] <= monotonic():
                    raise HTTPException(409,"This draft expired. Reopen the trip.")
                if entry[3] != row.get("report"):
                    raise HTTPException(409,"Visit protections changed. Reopen the trip.")
                plan = deepcopy(entry[1])
                details = deepcopy(entry[2])
        elif row["accepted_json"]:
            plan = json.loads(row["accepted_json"])
        else:
            plan = details.get("live_preview")
        if not plan:
            raise HTTPException(409,"Generate a live preview first.")
        return row,details,plan

    @routes.post("/trips/{trip_id}/geography")
    def geography(request: Request, trip_id: str, selection: MapSelection):
        identity = owner(request)
        _,details,plan = working(identity,trip_id,selection)
        if selection.research_stop is not None:
            from ..geography.preview import research_location
            if getattr(trips.model,"current_intake",False) is not True or trips.cached_only or not trips.search:
                raise HTTPException(409,"Location research unavailable.")
            try:
                return research_location(trips,places,identity,trip_id,selection.expected_version,
                                         details,plan,selection.research_stop)
            except (VersionConflict,ModelResponseError,SearchError) as exc:
                raise HTTPException(409,"Location research stopped. Check trip version and allowance.") from exc
        return public_geography(plan,details,places,forecasts,selection.page,routing,center_only=selection.center_only)

    @routes.post("/trips/{trip_id}/draft")
    def draft(request: Request, trip_id: str, change: WorkingEdit):
        identity = owner(request)
        row,details,plan = working(identity,trip_id,change)
        if not plan.get("activities"):
            raise HTTPException(422,"Choose a live itinerary.")
        try:
            if not repo.record_revision(identity,trip_id,change.request_id,digest(change.model_dump_json())):
                raise VersionConflict("This request was already handled.")
            question_key = (identity,trip_id,row["version"],change.token)
            if trips.interactive_agent:
                with draft_lock:
                    expires, prompt = pending_questions.get(question_key,(0,None))
                    if expires > monotonic():
                        details["_pending"] = prompt
            result = revise(trips,identity,trip_id,details,plan,json.loads(row.get("report") or "{}"),
                            change.message,change.focus,version=row["version"])
        except VersionConflict as e:
            raise HTTPException(409,str(e))
        except ValueError as e:
            return {"message":str(e)}
        except ModelResponseError as exc:
            return {"message":getattr(exc,"safe_detail","No safe revision available.")+" Your plan is unchanged."}
        if trips.interactive_agent:
            with draft_lock:
                pending_questions.pop(question_key,None)
                if result.pop("clarify",False):
                    if len(pending_questions)>=128:
                        pending_questions.pop(next(iter(pending_questions)))
                    pending_questions[question_key] = monotonic()+1800,result.pop("pending",{})
        if "plan" in result:
            with draft_lock:
                for k in [k for k,v in drafts.items() if v[0]<=monotonic()]:
                    del drafts[k]
                if len(drafts)>=128:
                    del drafts[next(iter(drafts))]
                result["token"] = token_urlsafe(24)
                drafts[identity,trip_id,row["version"],result["token"]] = monotonic()+3600,result["plan"],details,row.get("report")
        return result

    @routes.post("/trips/{trip_id}/save-draft")
    def save_draft(request: Request, trip_id: str, change: WorkingVersion):
        identity = owner(request)
        if not change.token:
            raise HTTPException(422,"Select a draft to save.")
        row,details,plan = working(identity,trip_id,change)
        if change.lodging_index is not None:
            if change.lodging_index >= len(plan.get("lodging_options", [])):
                raise HTTPException(422, "Choose a listed lodging option.")
            plan["lodging"] = plan["lodging_options"][change.lodging_index]
        if trips.offline is not None and (not trips.trial or trips.trial.budget.slot.arm=="agent"):
            from ..application.revisions import protect_visits
            prior = json.loads(row["accepted_json"]) if row["accepted_json"] else json.loads(row["preferences_json"])["live_preview"]
            protected = set(protect_visits(prior,json.loads(row.get("report") or "{}")))
            if any(a["event_uid"] in protected and a not in plan["activities"] for a in prior["activities"]):
                raise HTTPException(409,"A protected visit changed. Refresh your trip.")
            try:
                details = deepcopy(details)
                trips.offline_plan(identity,trip_id,details,verify=plan)
                if "_catalog" in details:
                    details["_catalog"]["visible_sources"] = sorted(details["_catalog"]["visible_sources"])
            except ValueError as exc:
                raise HTTPException(409,"Refresh this preview.") from exc
        details["live_preview"] = plan
        try:
            version = repo.accept(identity,trip_id,change.request_id,digest(change.model_dump_json()),
                                  row["version"],json.dumps(plan),preferences_json=json.dumps(details),expected_report=row.get("report"))
        except VersionConflict as e:
            raise HTTPException(409,str(e))
        return dict(version=version,plan=plan)

    return routes
