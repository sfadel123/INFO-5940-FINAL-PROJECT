"""One isolated loopback browser journey. Never point this at a traveler database."""
from pathlib import Path
import os
import sys
import json
import hashlib
import logging
import time
import tempfile
from uuid import uuid4
from types import MappingProxyType

from fastapi.responses import JSONResponse
from travel_planner.config import load_pilot_key
from travel_planner.adapters.model import ModelResponseError
from travel_planner.adapters.openai_responses import prepare
from travel_planner.adapters.search import TavilySearch
from travel_planner.application.inference import Pilot
from travel_planner.application.inference_budget import report, cost
from travel_planner.repositories.inference_ledger import Ledger
from travel_planner.main import _assemble
from scripts.live_comparison import CONTACT, PRIVATE

PORT = 8079
PROMPTS = (
    "Plan a one-day trip to Mendoza, Argentina on April 9, 2027 for four people. We like art and parks. Our hotel is booked. Moderate budget, mixed travel style.",
    "Actually two travelers, not four. Keep the hotel booked and the budget moderate.",
    "Mendoza, Argentina. The time zone is America/Argentina/Mendoza.",
    "April 9, 2027 to April 9, 2027. Two travelers, art and parks, hotel booked, moderate budget.",
    "Yes",
)
EDITS = ("Move stop 1 to 10:00 AM on April 9.", "Remove stop 2.")


class BrowserPilot(Pilot):
    def __init__(self, ledger, project):
        self.bindings = {}
        super().__init__(ledger,project,uuid4().hex,"mendoza",uuid4().hex,self.bindings,None)
        self.approved = MappingProxyType(self.bindings)
        self.stats = PRIVATE/("browser-"+self.scope[-1]+".log")
        self.stats.touch(mode=0o600,exist_ok=False)

    def generate(self,messages,*,schema_name,schema,remaining_seconds):
        messages = [dict(m) for m in messages]
        data = json.loads(messages[1]["content"])
        if schema_name=="interview_facts":
            if data["latest_reply"] not in PROMPTS:
                raise ModelResponseError("Outside evaluation script")
            data.update(recent_conversation=[],previous_reply=None)
        elif schema_name in ("live_venues","day_review"):
            if data.get("destination","").casefold() not in {"mendoza","mendoza, argentina"}:
                raise ModelResponseError("Outside evaluation destination")
        else:
            raise ModelResponseError("Only deterministic browser edits allowed")
        messages[1]["content"] = CONTACT.sub("[redacted]",json.dumps(data,ensure_ascii=False))
        step = self.steps[int(schema_name=="interview_facts")]
        if step in self.bindings:
            raise ModelResponseError("Duplicate browser step")
        self.bindings[step] = prepare(messages,schema_name=schema_name,schema=schema).digest
        start = time.monotonic()
        before = len(self.receipts)
        try:
            return super().generate(messages,schema_name=schema_name,schema=schema,
                                    remaining_seconds=remaining_seconds)
        finally:
            status,usage = self.receipts[-1][1:] if len(self.receipts)>before else ("denied",None)
            with self.stats.open("a") as log:
                log.write(json.dumps(dict(step=step,op=schema_name,status=status,
                    elapsed=time.monotonic()-start,nano_usd=cost(usage) if usage else None))+"\n")


def guarded_app(db,model,search):
    app = _assemble(db,model,search,None,None,None)
    used = set()
    @app.middleware("http")
    async def guard(request, call_next):
        path = request.url.path
        origin = f"http://localhost:{PORT}"
        denied = JSONResponse({"detail":"Outside isolated walkthrough."},status_code=403)
        if request.headers.get("host") != f"localhost:{PORT}" or path.startswith("/sample/account"):
            return denied
        if request.method=="POST":
            if request.headers.get("origin")!=origin:
                return denied
            if path=="/sample/interview" or path.endswith("/chat-preview"):
                data = await request.json()
                message = data.get("message")
                allowed = PROMPTS if path=="/sample/interview" else EDITS
                if message not in allowed or message in used or data.get("saved_trip_id"):
                    return denied
                used.add(message)
            elif path=="/sample/interview/preview":
                if path in used:
                    return denied
                used.add(path)
            elif not path.endswith(("/accept","/save-draft","/geography","/draft","/report","/move-confirm")):
                return denied
        return await call_next(request)
    return app


def run():
    import uvicorn
    if not sys.stdin.isatty() or "pytest" in sys.modules or os.getenv("CI"):
        raise SystemExit("Operator Terminal required")
    if any(os.getenv(k) for k in ("OPENAI_API_KEY","OPENAI_LOG","OPENAI_BASE_URL","TRAVEL_CACHED_ONLY")):
        raise SystemExit("Clear overrides first")
    logging.disable(logging.CRITICAL)
    os.environ.update(TRAVEL_PROFILE="evaluation",TRAVEL_HOSTED_ENABLED="1",
                      TRAVEL_INFERENCE_PROVIDER="openai",TRAVEL_HOSTED_LIVE_TEST="1",
                      TRAVEL_REQUIRE_AUTHENTICATED="1")
    ledger = Ledger(Path.home()/".trotters-inference")
    status = report(ledger)
    if (status["held"] or status["frozen"] or status["expired"] or
        len({r["itinerary"] for r in status["requests"] if r["city"]=="mendoza"})!=1):
        raise SystemExit("Pilot unavailable. Review ledger.")
    project = hashlib.sha256(load_pilot_key().encode()).hexdigest()
    model = BrowserPilot(ledger,project)
    model.deadline = time.monotonic()+900
    with tempfile.TemporaryDirectory() as temp:
        app = guarded_app(Path(temp)/"test.sqlite",model,TavilySearch())
        print("Isolated Mendoza evaluation on localhost:8079. Stop with Control-C.",flush=True)
        uvicorn.run(app,host="127.0.0.1",port=PORT,access_log=False,log_config=None)


if __name__=="__main__":
    try:
        run()
    except Exception as exc:
        sys.exit("Stopped: "+type(exc).__name__)
