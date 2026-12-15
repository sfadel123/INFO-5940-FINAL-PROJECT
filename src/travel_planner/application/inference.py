"""Admission for isolated synthetic replays. No web request supplies this scope."""
import json
from pathlib import Path
from ..adapters.openai_responses import LiveAttempt
import time
from threading import Lock
from uuid import uuid4
from types import MappingProxyType

from ..adapters.model import ModelResponseError
from ..adapters.openai_responses import prepare, dispatch
from .inference_budget import Denied, reserve, settle

_SLOT = Lock()
DEADLINES = {"day_review":25, "live_venues":60, "interview_facts":35, "schedule_edits":18}


def invoke(model, messages, **kwargs):
    if getattr(model, "hosted", False) is True and not isinstance(model, Pilot):
        raise ModelResponseError("Unscoped inference denied")
    return model.generate(messages, **kwargs)


class Pilot:
    hosted = True
    supports_review = True

    def __init__(self, ledger, project, run, city, itinerary, approved, transport):
        import httpx
        self.live = transport is None
        if self.live:
            from ..config import ProviderSettings
            if (ledger.root != Path.home()/".trotters-inference"
                    or ProviderSettings.load().provider != "openai"):
                raise ModelResponseError("Live pilot denied")
        elif type(transport) is not httpx.MockTransport:
            raise ModelResponseError("Live pilot disabled")
        self.ledger = ledger
        self.scope = (project,run,city,itinerary)
        self.approved = MappingProxyType(dict(approved))
        self.transport = transport
        self.deadline = time.monotonic()+300
        self.steps = [0,12]
        self.stopped = False
        self.receipts = []
        self.hashes = {}
        self.elapsed = 0

    def generate(self, messages, *, schema_name, schema, remaining_seconds):
        if self.stopped or not _SLOT.acquire(False):
            raise ModelResponseError("Pilot stopped or pending")
        result = None
        try:
            started = time.monotonic()
            request = prepare(messages,schema_name=schema_name,schema=schema)
            group = int(schema_name in ("interview_facts","schedule_edits"))
            step = self.steps[group]
            end = min(self.deadline, started+min(DEADLINES[schema_name],remaining_seconds))
            if self.approved.get(step) != request.digest or end <= time.monotonic():
                raise ModelResponseError("Unapproved or expired replay")
            attempt = uuid4().hex
            reserve(self.ledger,*self.scope,step,attempt,request)
            self.steps[group] += 1
            transport = self.transport
            if self.live:
                with self.ledger.transaction() as db:
                    expires = db.execute("SELECT expires FROM policy").fetchone()[0]
                transport = LiveAttempt(request.digest,expires)
            remaining = end-time.monotonic()
            if remaining <= 0:
                settle(self.ledger,attempt,None,proven_unsent=True)
                raise ModelResponseError("Deadline reached")
            self.hashes[step] = request.digest
            try:
                result = dispatch(request,remaining,transport)
            finally:
                self.elapsed += time.monotonic()-started
            settle(self.ledger,attempt,result.usage)
            self.receipts.append((step,result.status,result.usage))
            if result.status != "ok" or time.monotonic() >= end:
                raise ModelResponseError("No usable pilot result")
            return json.loads(result.content)
        except (Denied,ModelResponseError):
            # A settled unusable dialogue output ends the interview. It need not
            # suppress the independent generation benchmark on approved fixtures.
            self.stopped = not (schema_name=="interview_facts" and result is not None
                and result.usage is not None and result.status in {"invalid_schema","invalid_message","invalid_json","incomplete"})
            raise ModelResponseError("Pilot unavailable. Prior plan preserved.") from None
        finally:
            _SLOT.release()
