"""Operator-only recovery of synthetic Step 8.7 evidence. No ordinary planner changes."""
import hashlib
import json
import logging
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

import httpx
from openai import OpenAI

from scripts.compare_inference import CASES, Replay, Trace
from scripts.live_comparison import CONTACT, PRIVATE, ScopedReplay
from scripts.browser_comparison import BrowserPilot
from travel_planner import coordinator
from travel_planner.application import venue_quality
from travel_planner.adapters.model import OllamaModel
from travel_planner.adapters.search import TavilySearch
from travel_planner.application.inference_budget import report
from travel_planner.config import Settings, load_pilot_key
from travel_planner.geography.locations import PublicPlaces, fetch_public_json
from travel_planner.geography.preview import geography
from travel_planner.repositories.inference_ledger import Ledger
from travel_planner.repositories.sqlite import TripRepository


def snapshot(case):
    digest = case["hash"]
    if case["city"] == "busan":
        digest = "f260c6a64bfc70bd23eb546a16fda74daabe4fa70c1bf929072a21f572d3503a"
        path = PRIVATE / (digest + ".json")
    else:
        path = PRIVATE / (case["city"] + ".json")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Changed research evidence")
    return dict(case, hash=digest), raw


def record(path, **data):
    with path.open("a", encoding="utf8") as log:
        log.write(json.dumps(data, default=str, ensure_ascii=False) + "\n")


def measured(fn, name, log):
    def capture(*args, **kwargs):
        start = monotonic()
        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            record(log, event=name, seconds=monotonic()-start, error=type(exc).__name__)
            raise
        elapsed = monotonic()-start
        extra = {}
        if name == "model":
            extra = dict(operation=kwargs["schema_name"], payload=json.loads(args[0][-1]["content"]))
        if name == "search":
            extra = dict(query=args[0])
            result_log = [dict(title=r.get("title"), content=r.get("content")) for r in result if isinstance(r,dict)]
        elif name == "geo":
            extra = dict(query=args[1]["q"])
            result_log = [r.get("display_name") for r in result if isinstance(r,dict)] if isinstance(result,list) else None
        else:
            result_log = result
        record(log, event=name, seconds=elapsed, result=result_log, **extra)
        return result
    return capture


class DiagnosticSearch(TavilySearch):
    def search(self, *args, **kwargs):
        rows = super().search(*args, **kwargs)
        return [dict(r, **{k:CONTACT.sub("[redacted]",r[k]) for k in ("title","content")
                           if isinstance(r.get(k),str)}) for r in rows if isinstance(r,dict)]


def preview(case, raw, model, log, fresh=False):
    search = DiagnosticSearch() if fresh else None
    if fresh:
        search.verify_authentication()
        search.search = measured(search.search, "search", log)
    model.generate = measured(model.generate, "model", log)
    with TemporaryDirectory() as tmp:
        store = TripRepository(Path(tmp)/"test.sqlite")
        store.initialize()
        if not fresh:
            store.prior_sources = lambda *args: raw
        cls = coordinator.SampleTrips if fresh else Replay
        trips = cls(store, model, search, cached_only=not fresh, require_live=fresh)
        original, verify = coordinator.candidates_from, venue_quality.verify
        coordinator.candidates_from = measured(original, "candidates", log)
        venue_quality.verify = measured(verify, "web", log)
        start = monotonic()
        try:
            plan, key = trips.preview("synthetic", dict(case["preferences"]))
        finally:
            coordinator.candidates_from, venue_quality.verify = original, verify
            record(log, event="wall", seconds=monotonic()-start)
        details = json.loads(store.load("synthetic", key)["preferences_json"])
        record(log, event="plan", stops=plan["activities"], stats=plan["research_stats"],
               review=plan["day_review"], evidence=details["evidence"])
        if fresh:
            places = PublicPlaces(measured(fetch_public_json, "geo", log))
            class OutsideWindow:
                def get(self, *args):
                    return []
            geo = geography(plan, details, places, OutsideWindow())
            record(log, event="map", diagnostics=geo["diagnostics"], resolved=geo["resolved"])


def main():
    if not sys.stdin.isatty() or "pytest" in sys.modules or os.getenv("CI") or len(sys.argv)!=1:
        raise SystemExit("Interactive Terminal only")
    os.umask(0o077)
    logging.disable(logging.CRITICAL)
    cases = [snapshot(c) for c in CASES]
    settings = Settings.load()
    if settings.model!="qwen3:4b" or settings.ollama_url!="http://127.0.0.1:11434":
        raise SystemExit("Designated local model required")
    with httpx.Client(trust_env=False,timeout=5) as check:
        if not any(m["name"]==settings.model for m in check.get(settings.ollama_url+"/api/tags").json()["models"]):
            raise SystemExit("Qwen unavailable")
    if any(os.getenv(k) for k in ("OPENAI_API_KEY","OPENAI_LOG","OPENAI_BASE_URL","TRAVEL_CACHED_ONLY")):
        raise SystemExit("Clear overrides first")
    ledger = Ledger(Path.home()/".trotters-inference")
    prior = report(ledger)
    hosted = False
    if not any(prior[k] for k in ("held","expired","frozen","prior")) and prior["calls"]==37 and prior["settled"]==70205100:
        print("Optional: one fixed Tromso replay and one authenticated Mendoza diagnostic, no recharge.")
        print("Confirm same isolated project, at least $3 unexpired promotional credit only, no paid balance,")
        print("no untracked usage and rates $0.75/$0.075/$4.50 per million input/cached/output.")
        hosted = input("Type CONFIRM for these two hosted runs or Return for Qwen only: ")=="CONFIRM"
    if hosted:
        os.environ.update(TRAVEL_PROFILE="evaluation",TRAVEL_HOSTED_ENABLED="1",
                          TRAVEL_INFERENCE_PROVIDER="openai",TRAVEL_HOSTED_LIVE_TEST="1")
        project = hashlib.sha256(load_pilot_key().encode()).hexdigest()
    for side in (["openai","qwen"] if hosted else ["qwen"]):
        for case,raw in (cases[:2] if side=="openai" else [cases[1],cases[2],cases[0]]):
            city = case["city"]
            fresh = side=="openai" and city=="mendoza"
            log = PRIVATE / f"trace-{side}-{city}-{uuid4().hex}.jsonl"
            log.touch(mode=0o600,exist_ok=False)
            record(log,event="start",fixture=None if fresh else case["hash"],city=city,provider=side)
            print(side,city,flush=True)
            try:
                with httpx.Client(trust_env=False,follow_redirects=False) as client:
                    if side=="qwen":
                        def receive(response):
                            response.read()
                            record(log,event="http",status=response.status_code,
                                   usage=response.json().get("usage") if response.is_success else None)
                        client.event_hooks["response"].append(receive)
                        sdk = OpenAI(api_key="ollama",base_url=settings.ollama_url+"/v1",max_retries=0,http_client=client)
                        model = Trace(OllamaModel(settings,client=sdk))
                    else:
                        status = report(ledger)
                        if status["held"] or status["expired"] or status["frozen"]:
                            break
                        model = (BrowserPilot(ledger,project) if fresh else
                                 ScopedReplay(ledger,project,uuid4().hex,case,raw))
                    preview(case,raw,model,log,fresh)
                print("Schedule recorded. Check individual calls for failures.",flush=True)
            except Exception as exc:
                record(log,event="failed",error=type(exc).__name__)
                print("Stopped case:",type(exc).__name__,flush=True)
                if side=="openai":
                    break


if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        sys.exit("Stopped: "+type(exc).__name__)
