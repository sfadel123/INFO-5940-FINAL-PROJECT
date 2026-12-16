"""Scoped preview and confirmation for an accepted plan's activity budget."""

import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from .timing import day_bounds
from ..contracts import Category, ScheduledItem
from ..validation.schedule import closed_on, visit_slot, validate_schedule
from decimal import Decimal, InvalidOperation
from threading import Lock
from time import monotonic

from ..currency.costs import display_cents, usd_per_unit, validate_amount
from ..repositories.sqlite import VersionConflict


class BudgetRevisions:
    def __init__(self, repository):
        self.repository = repository
        self.previews = {}
        self.lock = Lock()

    def preview(self, owner, trip_id, request_id, version, value):
        key = owner, trip_id, request_id
        digest = hashlib.sha256(json.dumps([version, value]).encode()).hexdigest()
        with self.lock:
            now = monotonic()
            self.previews = {key: preview for key, preview in self.previews.items() if preview[0] > now}
            fresh = self.repository.record_revision(*key, digest)
            if not fresh:
                if key in self.previews:
                    return self.previews[key][1]
                raise VersionConflict("This revision was already requested. Start a new preview.")
            row = self.repository.load(owner, trip_id)
            if row["version"] != version or not row["accepted_json"]:
                raise VersionConflict("Save the current plan before revising its budget.")
            details = json.loads(row["preferences_json"])
            currency = details.get("currency", "USD")
            try:
                amount = Decimal(str(value))
                validate_amount(amount)
                if amount != display_cents(amount):
                    raise ValueError
            except (InvalidOperation, ValueError):
                raise ValueError(f"Enter a nonnegative {currency} budget with at most two decimal places.") from None
            plan = json.loads(row["accepted_json"])
            if not plan.get("activities"):
                raise ValueError("Budget revisions are available on saved live plans.")
            rate = Decimal(1)
            if currency != "USD":
                snapshot = details.get("rate_snapshot")
                if not snapshot or not 0 <= (datetime.now(timezone.utc).date() -
                                             date.fromisoformat(snapshot["date"])).days <= 7:
                    raise ValueError("This trip's ECB rate is no longer current. The saved budget has not changed.")
                rate = usd_per_unit(currency, {unit: Decimal(value) for unit, value in snapshot["rates"].items()})
                if rate is None:
                    raise ValueError(f"The saved trip has no ECB rate for {currency}.")
            amounts = [item.get("unrounded_cost_usd") for item in plan["activities"] if item.get("category") != "food"]
            subtotal = sum((Decimal(cost) for cost in amounts if cost is not None), Decimal(0))
            party_budget = amount * details["party_size"]
            cap = party_budget * rate
            assessment = {
                "budget_per_person": str(display_cents(amount)),
                "currency": currency,
                "known_subtotal": str(display_cents(subtotal)) if any(cost is not None for cost in amounts) else None,
                "unknown_count": amounts.count(None),
                "limit": "exceeds" if subtotal > cap else "meets" if subtotal == cap and any(
                    cost is not None for cost in amounts
                ) else "below" if all(cost is not None for cost in amounts) else "unknown",
            }
            total = details.get("total_budget_per_person")
            other = sum(Decimal(v) for key, v in details["budgets"].items() if key != "activities")
            if total is not None and other + amount > Decimal(total):
                raise ValueError("That change would exceed your overall budget.")
            if details.get("hard_limit") and assessment["limit"] == "exceeds":
                raise ValueError("The current activities exceed that limit. Adjust the itinerary first.")
            details["budgets"]["activities"] = str(amount)
            details.get("budget_specs", {}).pop("activities", None)
            plan["activity_budget"] = assessment
            if "budget_totals" in plan:
                plan["budget_totals"]["activities"] = {
                    "per_person": str(display_cents(amount)), "party": str(display_cents(party_budget)),
                }
            details["live_preview"] = plan
            self.previews[key] = (now + 600, assessment, version, digest, plan, details)
            return assessment

    def move(self, owner, trip_id, request_id, version, index, day):
        key = owner, trip_id, request_id
        digest = hashlib.sha256(f"move:{version}:{index}:{day}".encode()).hexdigest()
        with self.lock:
            now = monotonic()
            self.previews = {k: v for k, v in self.previews.items() if v[0] > now}
            if not self.repository.record_revision(*key, digest):
                if key in self.previews:
                    return self.previews[key][1]
                raise VersionConflict("Start a fresh preview.")
            row = self.repository.load(owner, trip_id)
            if row["version"] != version or not row["accepted_json"]:
                raise VersionConflict("Reload the saved trip.")
            plan = json.loads(row["accepted_json"])
            details = json.loads(row["preferences_json"])
            activities = plan.get("activities", [])
            if not 0 <= index < len(activities):
                raise ValueError("Select a saved activity.")
            activity = activities[index]
            source = details["evidence"][activity["source_id"]]
            original = datetime.fromisoformat(activity["starts_at"])
            duration = datetime.fromisoformat(activity["ends_at"]) - original
            slot = visit_slot(day, activity.get("hours_quote"), original.time(), time(22),
                              int(duration.total_seconds() / 60))
            if (slot is None or any(closed_on(day, line) for line in activity.get("dated_closures", [source["snippet"]])) or
                    (activity.get("closed") and activity["closed"][:3].lower() == day.strftime("%a").lower())):
                raise ValueError("No suitable opening on that date.")
            start = datetime.combine(day, slot, ZoneInfo(details["zone"]))
            earliest, latest = day_bounds(day, date.fromisoformat(details["start"]), date.fromisoformat(details["end"]),
                                          details.get("arrival_time"), details.get("departure_time"))
            minute = start.hour * 60 + start.minute
            if ((activity.get("slot") == "Lunch" and minute + duration.total_seconds()/60 > 930)
                    or minute < earliest or minute + duration.total_seconds()/60 > latest
                    or day.strftime("%a").lower() in activity.get("excluded_days", [])
                    or (activity.get("session_times") and slot.strftime("%H:%M") not in activity["session_times"])):
                raise ValueError("No suitable opening on that date.")
            if activity["starts_at"] == start.isoformat():
                raise ValueError("Choose a different day.")
            activity["event_sequence"] = activity.get("event_sequence", 0) + 1
            activity.update(starts_at=start.isoformat(), ends_at=(start + duration).isoformat())
            validate_schedule([
                ScheduledItem(str(i), datetime.fromisoformat(a["starts_at"]),
                              datetime.fromisoformat(a["ends_at"]), Category(a.get("category", "activities")))
                for i, a in enumerate(activities)
            ], date.fromisoformat(details["start"]), date.fromisoformat(details["end"]), details["zone"])
            for category, limit in details.get("daily_limits", {}).items():
                daily = [item for item in activities if item["starts_at"][:10] == day.isoformat()
                         and category in ("overall", item["category"])]
                if any("reserved_per_person" not in item for item in daily) or sum(
                        Decimal(item["reserved_per_person"]) for item in daily) > Decimal(limit):
                    raise ValueError("That day would exceed your limit or include an unpriced stop.")
            activities.sort(key=lambda a: a["starts_at"])
            from .day_review import annotate
            if all(a.get("characteristics") for a in activities):
                annotate(activities, details)
                plan.pop("day_review", None)
            plan.pop("unrounded_cost_usd", None)
            plan.update({k: v for k, v in activities[0].items() if k != "rate_date"})
            details["live_preview"] = plan
            assessment = {"move": activity}
            self.previews[key] = (now + 600, assessment, version, digest, plan, details)
            return assessment

    def confirm(self, owner, trip_id, request_id, expected_version, *, move=False):
        with self.lock:
            pending = self.previews.get((owner, trip_id, request_id))
            if pending is None or pending[0] <= monotonic():
                raise VersionConflict("Preview the budget change again.")
            _, assessment, version, digest, plan, details = pending
            if ("move" in assessment) != move or version != expected_version:
                raise VersionConflict("Trip version is stale")
            result = self.repository.accept(
                owner, trip_id, ("move:" if move else "budget:") + request_id, digest, version, json.dumps(plan),
                preferences_json=json.dumps(details),
            )
            if move:
                return {"version": result, "plan": plan}
            return {"version": result, "plan": plan, "activity_budget": assessment}


def protect_visits(plan, report, candidate=None):
    from .trip_views import activity_id
    for item in plan["activities"]:
        key = activity_id(item)
        if candidate is not None and key != candidate:
            continue
        status = report.get("reports",{}).get(key,{})
        if (report.get("completed") or status.get("visited") or
                any(item.get(k) for k in ("locked","booked","completed","reservation_id")) or
                datetime.fromisoformat(item["starts_at"]) <= datetime.now(timezone.utc)):
            yield key


def revision_guard(plan, report, target, action, text):
    import re
    from ..contracts import Proposal
    if report.get("completed") or (action!="add" and list(protect_visits(plan,report,target))):
        raise ValueError("This visit is protected. Choose another stop.")
    original = Proposal.model_validate(plan["agent_proposal"])
    prior = {v.candidate:v for v in original.visits}
    def check(proposal):
        after = {v.candidate:v for v in proposal.visits}
        if any(after.get(k)!=v for k,v in prior.items() if k!=target):
            raise ValueError("Keep all unrelated visits unchanged.")
        added = after.keys()-prior.keys()
        if action=="add" and target is None and len(added)==1 and not added.intersection(plan["agent_known"]):
            return
        if action=="move" and target in after and not added:
            old, new = prior[target],after[target]
            clock = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b(?!\s*[ap]m)",text)
            if clock and new.start != clock.group().zfill(5):
                raise ValueError("Use the requested start time.")
            if old!=new and old.minutes==new.minutes and old.meal==new.meal:
                return
        if target not in after and ((action=="remove" and not added) or
                                    (action=="replace" and len(added)==1)):
            return
        raise ValueError("Change only the requested stop.")
    return check


def compound_guard(plan, report, changes):
    """Constrain the diff to the model's explicit operations and immutable commitments."""
    before = {v["candidate"]:v for v in plan["agent_proposal"]["visits"]}
    protected = set(protect_visits(plan, report))
    actions = {}
    additions = 0
    for change in changes:
        if change.action == "add":
            if change.target:
                raise ValueError("Additions need a new target.")
            additions += 1
            continue
        key = change.target
        if key not in before or key in actions:
            raise ValueError("Please clarify the affected stops.")
        if key in protected and change.action != "keep":
            raise ValueError("This visit is protected. Review its booking or lock before changing it.")
        actions[key] = change.action
        additions += change.action=="replace"

    def guard(proposal):
        after = {v.candidate:v.model_dump() for v in proposal.visits}
        for key, old in before.items():
            action = actions.get(key,"keep")
            if action=="keep" and after.get(key)!=old:
                raise ValueError(f"Keep {key} unchanged.")
            if action in ("replace","remove") and key in after:
                raise ValueError(f"Remove {key} as requested.")
            if action=="move" and (key not in after or after[key]==old):
                raise ValueError(f"Move {key} without removing it.")
        if len(after.keys()-before.keys()) != additions:
            raise ValueError(f"Provide exactly {additions} new visits for this change.")
    return guard
