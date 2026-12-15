"""Operator-only Step 8.7 comparison. No arbitrary traveler input or web route."""
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit

import httpx
from openai import OpenAI
from travel_planner.adapters.model import OllamaModel, ModelResponseError
from travel_planner.adapters.openai_responses import prepare
from travel_planner.adapters.search import TavilySearch
from travel_planner.adapters.sources import collect_sources
from travel_planner.application.inference import Pilot
from travel_planner.application.inference_budget import RATE, PILOT, reconcile, report, cost
from travel_planner.config import Settings, load_pilot_key
from travel_planner.repositories.inference_ledger import Ledger
from scripts.compare_inference import CASES, ROOT, replay

PRIVATE = ROOT / ".runtime/inference-private"
CONTACT = re.compile(r"(?i)\S+@\S+|https?://\S+|\+\d[\d. ()-]{8,}|\b\d{9,}\b|(?:sk-|tvly-)\S+")


def freeze(case):
    raw = (PRIVATE/(case["city"]+".json")).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=case["hash"]:
        raise ValueError("Unmatched source snapshot")
    data = json.loads(raw)
    if data["evidence"]:
        return case,raw
    # Recover only the missing discovery layer and keep the saved baseline unchanged.
    dest = case["preferences"]["destination"]
    interests = " ".join(case["preferences"]["interests"])
    search = TavilySearch()
    seen = set()
    for prefix, terms in [("source", interests+" cultural attractions official admission hours"),
                          ("meal","local restaurants cafes menu opening hours prices")]:
        rows = collect_sources(search.search(dest+" "+terms,limit=5,timeout=30))
        for row in rows:
            url = urlsplit(row["url"])._replace(query="",fragment="").geturl()
            if url in seen:
                continue
            seen.add(url)
            data["evidence"][f"{prefix}-{len(seen)}"] = dict(url=url,
                title=CONTACT.sub("[redacted]",row["title"]),
                snippet=CONTACT.sub("[redacted]",row["snippet"]))
    if not any(k.startswith("source-") for k in data["evidence"]):
        raise ValueError("Missing shared discovery")
    raw = json.dumps(data,ensure_ascii=False).encode()
    digest = hashlib.sha256(raw).hexdigest()
    path = PRIVATE/(digest+".json")
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
        path.chmod(0o400)
    return dict(case,hash=digest),raw


class ScopedReplay(Pilot):
    """Only the local script builds prompts, from frozen data in a temporary repository."""
    def __init__(self, ledger, project, run_id, case, raw):
        if hashlib.sha256(raw).hexdigest()!=case["hash"]:
            raise ValueError("Evidence changed")
        self.digests = {}
        self.sources = json.loads(raw)["evidence"]
        self.turns = [t[0] for t in case["turns"]]
        self.edit = case["edit"]
        self.destination = case["preferences"]["destination"]
        super().__init__(ledger,project,run_id,case["city"],uuid4().hex,self.digests,None)
        from types import MappingProxyType
        self.approved = MappingProxyType(self.digests)

    def generate(self,messages,*,schema_name,schema,remaining_seconds):
        from travel_planner.application.research import excerpt
        payload = messages[-1]["content"]
        if CONTACT.search(payload) or self.stopped:
            raise ModelResponseError("Unapproved data")
        data = json.loads(payload)
        step = self.steps[int(schema_name in ("interview_facts","schedule_edits"))]
        if schema_name == "interview_facts":
            ok = 12 <= step < 16 and data["latest_reply"] == self.turns[step-12] and not data["recent_conversation"]
        elif schema_name == "live_venues":
            group = data["sources"]
            ok = data["destination"] == self.destination and 0 < len(group)<=5 and all(
                key in self.sources and value == dict(title=self.sources[key]["title"],
                    snippet=excerpt(self.sources[key]["snippet"])) for key,value in group.items())
        elif schema_name == "day_review":
            ok = data["destination"] == self.destination and bool(data["stops"])
        else:
            ok = schema_name=="schedule_edits" and step==16 and data["message"]==self.edit
        if not ok or step in self.digests:
            raise ModelResponseError("Replay scope mismatch")
        self.digests[step] = prepare(messages,schema_name=schema_name,schema=schema).digest
        return super().generate(messages,schema_name=schema_name,schema=schema,
                                remaining_seconds=remaining_seconds)


def run(*,continuation=False):
    if not sys.stdin.isatty() or "pytest" in sys.modules or os.getenv("CI"):
        raise SystemExit("Interactive evaluation only")
    key = load_pilot_key()
    if os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_BASE_URL") or os.getenv("OPENAI_LOG"):
        raise SystemExit("Unset OpenAI overrides and logging before the private comparison")
    print("Live synthetic comparison. Standard USD per million tokens: 0.75 input, 0.075 cached, 4.50 output.")
    print("Confirm the same verified organization, dedicated project with no untracked spend,")
    print("at least $3 isolated unexpired promotional credits, no paid balances or recharge,")
    print("and the rates and use of sanitized synthetic trip fixtures remain approved.")
    if input("Type CONFIRM to run: ") != "CONFIRM":
        raise SystemExit("Stopped without dispatch")
    os.environ.update(TRAVEL_PROFILE="evaluation",TRAVEL_INFERENCE_PROVIDER="openai",
                      TRAVEL_HOSTED_ENABLED="1",TRAVEL_HOSTED_LIVE_TEST="1")
    settings = Settings.load()
    if settings.model!="qwen3:4b" or settings.ollama_url!="http://127.0.0.1:11434":
        raise SystemExit("Use the designated local Qwen model")
    # Verify the local service before spending. Do not load an alternate model.
    with httpx.Client(trust_env=False,timeout=5) as check:
        models = check.get(settings.ollama_url+"/api/tags").json()["models"]
        if not any(item["name"]==settings.model for item in models):
            raise SystemExit("Qwen3:4b unavailable.")
    project = hashlib.sha256(key.encode()).hexdigest()
    ledger = Ledger(Path.home()/".trotters-inference")
    if not ledger.root.exists():
        ledger.initialize(project)
    prior = report(ledger)
    if prior["prior"] or prior["held"] or (prior["calls"] and prior["frozen"]):
        raise SystemExit("Review ledger before any new comparison.")
    if continuation:
        receipt = PRIVATE / "reviewed-receipt.sha256"
        if (not prior["calls"] or not receipt.is_file() or
                receipt.read_text().strip()!=hashlib.sha256(
                    json.dumps(prior["requests"],sort_keys=True).encode()).hexdigest()):
            raise SystemExit("Continuation does not match the reconciled checkpoint.")
        receipt.rename(PRIVATE/("used-"+uuid4().hex+".sha256"))
    elif prior["calls"]:
        raise SystemExit("Existing pilot activity. Review ledger before any new comparison.")
    reconcile(ledger,project,0,PILOT-prior["settled"],int(time.time())+3500,RATE,isolated=True)
    run_id = uuid4().hex
    out = PRIVATE/(run_id+".jsonl")
    out.touch(mode=0o600,exist_ok=False)
    print("Private run",run_id,flush=True)
    cases = [freeze(original) for original in CASES]
    # Complete the hosted series before the slower single-laptop local runs.
    for side in ("openai","qwen"):
        for case,raw in cases:
            print("Preparing",case["city"],side,flush=True)
            usages = []
            def usage(response):
                response.read()
                if response.is_success:
                    usages.append(response.json().get("usage"))
            start = time.monotonic()
            with httpx.Client(trust_env=False,follow_redirects=False,event_hooks={"response":[usage]}) as client:
                if side=="openai":
                    provider = ScopedReplay(ledger,project,run_id,case,raw)
                else:
                    sdk = OpenAI(api_key="ollama",base_url=settings.ollama_url+"/v1",
                                 max_retries=0,http_client=client)
                    provider = OllamaModel(settings,client=sdk)
                result, hashes = replay(case,raw,provider)
            status = report(ledger)
            result.update(provider=side,temperature="unmeasured",fixture=case["hash"],
                          elapsed=time.monotonic()-start,digests=hashes,cumulative=status["settled"])
            if side=="openai":
                result.update(receipts=[dict(step=i,status=s,usage=vars(u) if u else None)
                                        for i,s,u in provider.receipts],
                              nano_usd=sum(cost(u) for _,_,u in provider.receipts if u))
            else:
                result.update(usage=usages,nano_usd=0)
            with out.open("a") as stream:
                stream.write(json.dumps(result)+"\n")
                stream.flush()
                os.fsync(stream.fileno())
            print(case["city"],side,result["calls"],result["failure"] or "completed",
                  [x["status"] for x in result.get("receipts",[])],flush=True)
            if status["held"] or status["frozen"] or (getattr(provider,"stopped",False) and not provider.receipts):
                raise SystemExit("Stopped for reconciliation. Do not retry.")
