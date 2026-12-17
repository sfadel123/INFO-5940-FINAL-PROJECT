"""Matched replay. Default is offline. Live runs use only isolated fixtures."""
import time
import httpx
from uuid import uuid4
from travel_planner.config import HOSTED_MODEL
from travel_planner.application.inference import Pilot
from travel_planner.adapters.model import OllamaModel
from travel_planner.adapters.model_schema import decode
from travel_planner.application.inference_budget import RATE, USD, reconcile, report, cost
from travel_planner.repositories.inference_ledger import Ledger
import hashlib
import json
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from travel_planner.application.advisor import extraction_schema, merge, review_action
from travel_planner.application.chat_edits import semantic_edits
from travel_planner.application.day_plan import identity
from travel_planner.adapters.openai_responses import prepare
from travel_planner.coordinator import SampleTrips
from travel_planner.repositories.sqlite import TripRepository

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT/"tests/fixtures/inference_scenarios.json").read_text())


class Replay(SampleTrips):
    replay_selection = True

    @staticmethod
    def now():
        return datetime.fromisoformat("2026-12-15T19:00:00+00:00")


class Trace:
    supports_review = True
    hosted = False

    def __init__(self, provider):
        if isinstance(provider, OllamaModel):
            from copy import copy
            provider = copy(provider)
            provider.output_limit = 1200
        self.provider = provider
        self.hashes = {}
        self.elapsed = 0
        self.steps = [0,12]

    def generate(self, messages, *, schema_name, schema, remaining_seconds):
        start = monotonic()
        group = int(schema_name in ("interview_facts","schedule_edits"))
        step = self.steps[group]
        self.steps[group] += 1
        request = prepare(messages,schema_name=schema_name,schema=schema)
        self.hashes[step] = request.digest
        try:
            if isinstance(self.provider, OllamaModel):
                strict = json.loads(request.body)["text"]["format"]["schema"]
                result = self.provider.generate(messages,schema_name=schema_name,schema=strict,
                                                remaining_seconds=remaining_seconds)
                return decode(strict,json.dumps(result))
            return self.provider.generate(messages,schema_name=schema_name,schema=schema,
                                          remaining_seconds=remaining_seconds)
        finally:
            self.elapsed += monotonic()-start


class Empty:
    """No guessed venue or factual claims in the dry run."""
    def generate(self, *args, schema_name, **kwargs):
        return {"live_venues":{"venues":[]},"day_review":{"findings":[]},
                "interview_facts":{},"schedule_edits":{"edits":[]}}[schema_name]


def replay(case, raw, provider):
    if hashlib.sha256(raw).hexdigest() != case["hash"]:
        raise ValueError("Unmatched fixture")
    source = json.loads(raw)
    evidence = source["evidence"]
    if isinstance(provider,OllamaModel) and (provider.direct_local or not provider.client):
        raise ValueError("Use an injected offline Qwen client")
    trace = provider if isinstance(provider,Pilot) else Trace(provider)
    started = monotonic()
    result = dict(city=case["city"],baseline=len(source["baseline"]),discovery=len(evidence),
                  draft=False,saved=False,reopened=False,fx=bool(source.get("rate_snapshot")),
                  coherence=None,temperature="offline",locations=None,violations=None,
                  fields=[0,0],protected=None,failure=None)
    if not evidence:
        return dict(result,failure="baseline_only",calls=0),{}
    with TemporaryDirectory() as tmp:
        store = TripRepository(Path(tmp)/"replay.db")
        store.initialize()
        store.prior_sources = lambda *args: raw
        trips = Replay(store, trace, cached_only=True)
        stage = "dialogue"
        try:
            facts, state, unknown = {}, {}, []
            for index,(text, expected) in enumerate(case["turns"]):
                before = dict(facts)
                try:
                    parsed = trips.interview(text,facts,unknown,extraction_schema())
                except (ValueError,RuntimeError):
                    result["dialogue_failed_at"] = index+1
                    if getattr(trace,"stopped",False):
                        raise
                    # The fixed-input generation benchmark remains independent of dialogue.
                    break
                facts, unknown = merge(facts,parsed,text,state,unknown)
                result["fields"][0] += sum(facts.get(k)==v for k,v in expected.items())
                result["fields"][1] += len(expected)
                if index == 0:
                    result["spelling"] = "museum" in str(facts.get("interests",[])).lower()
                    result["negation"] = "club" not in str(facts.get("interests",[])).lower()
                if index == 1:
                    spec = state.get("limits",{}).get("overall",{})
                    result["range_group"] = (spec.get("minimum"),spec.get("amount"),spec.get("basis")) == ("1000","2000","group")
                    result["correction"] = facts.get("party_size")==expected["party_size"] and "museum" not in str(facts.get("interests",[])).lower()
                if index == 2:
                    result["question_preserved"] = before == facts
                if index == 3:
                    result["confirmed"] = review_action(text,"review",False) == "preview"
            stage = "generation"
            generation_start = monotonic()
            model_start = trace.elapsed
            before_calls = len(trace.hashes)
            plan, key = trips.preview("synthetic",dict(case["preferences"]))
            result.update(generation_seconds=monotonic()-generation_start,
                          generation_inference=trace.elapsed-model_start,
                          generation_calls=len(trace.hashes)-before_calls,
                          review=plan.get("day_review",{}).get("status"))
            stops = plan["activities"]
            result["examples"] = [[s["title"],s["starts_at"][11:16]] for s in stops[:5]]
            titles = [identity(s["title"]) for s in stops]
            grounded = sum(s["title"].casefold() in
                           (str(evidence.get(s.get("source_id"),{}))).casefold() for s in stops)
            result.update(draft=True,venues=[grounded,len(stops)],duplicates=len(stops)-len(set(titles)),
                          prices=sum(bool(s.get("price_quote")) for s in stops),
                          units=sum(any(o.get("unit") for o in s.get("offers",[])) for s in stops),
                          unmatched=len(plan["unmatched_requests"]),
                          locations=sum(bool(s.get("venue_address")) for s in stops))
            stage = "protected_edit"
            result["protected"] = not semantic_edits(trips,case["edit"],stops)
            if not result["protected"]:
                raise ValueError("Protected edit")
            stage = "save"
            trips.accept("synthetic",key,"save",0)
            result["saved"] = True
            stage = "reopen"
            result["reopened"] = json.loads(store.load("synthetic",key)["accepted_json"]) == plan
        except Exception as exc:
            result.update(failure=stage,error=type(exc).__name__)
            if stage=="generation":
                result.update(generation_seconds=monotonic()-generation_start,
                              generation_inference=trace.elapsed-model_start,
                              generation_calls=len(trace.hashes)-before_calls)
        result.update(calls=len(trace.hashes),wall=monotonic()-started,inference=trace.elapsed)
        return result,trace.hashes


def compare(case, raw, first, second):
    left, hashes = replay(case,raw,first)
    right, other = replay(case,raw,second)
    return dict(first=left,second=right,matched=bool(hashes) and hashes==other)


def synthetic_response(request):
    """Minimal closed output and artificial usage for SDK and accounting checks."""
    body = json.loads(request.content)
    local = "response_format" in body
    if local:
        fields = body["response_format"]["json_schema"]["schema"]["properties"]
    else:
        fields = body["text"]["format"]["schema"]["properties"]
    def blank(field):
        if "anyOf" in field or field["type"] == "object":
            return {"state":"unchanged","value":None}
        if field["type"] == "array":
            return []
        if field["type"] == "string":
            return ""
        return None
    output = {name:blank(field) for name,field in fields.items()}
    if local:
        return httpx.Response(200,json={"choices":[{"finish_reason":"stop","index":0,
            "message":{"role":"assistant","content":json.dumps(output)}}]})
    return httpx.Response(200,json=dict(model=HOSTED_MODEL,status="completed",
        usage=dict(input_tokens=100,output_tokens=10,total_tokens=110,input_tokens_details={"cached_tokens":0}),
        output=[dict(type="message",content=[dict(type="output_text",text=json.dumps(output))])]))


def dry_pair(case, raw, ledger, run):
    from openai import OpenAI
    from travel_planner.config import Settings
    settings = Settings("evaluation",Path("."),8000,"http://127.0.0.1:11434","qwen3:4b")
    with httpx.Client(transport=httpx.MockTransport(synthetic_response),trust_env=False) as client:
        sdk = OpenAI(api_key="offline",base_url=settings.ollama_url+"/v1",
                     http_client=client,max_retries=0)
        first, hashes = replay(case,raw,OllamaModel(settings,client=sdk))
    pilot = Pilot(ledger,"synthetic",run,case["city"],uuid4().hex,hashes,
                  httpx.MockTransport(synthetic_response))
    second, other = replay(case,raw,pilot)
    receipts = [u for _,_,u in pilot.receipts if u is not None]
    totals = report(ledger)
    return dict(first=first,second=second,matched=bool(hashes) and hashes==other,
                simulated_nano_usd=sum(map(cost,receipts)),cumulative_nano_usd=totals["settled"],
                held=totals["held"],input_tokens=sum(u.inputs for u in receipts),
                output_tokens=sum(u.outputs for u in receipts),receipts=len(receipts))


def simulation(directory):
    ledger = Ledger(Path(directory)/"simulation")
    ledger.initialize("synthetic")
    reconcile(ledger,"synthetic",0,USD,int(time.time())+600,RATE,isolated=True)
    return ledger


def main(directory):
    ledger = simulation(directory)
    run = uuid4().hex
    for case in CASES:
        path = ROOT/".runtime/inference-private"/(case["city"]+".json")
        if not path.exists():
            print(case["city"],"missing private fixture")
            continue
        pair = dry_pair(case,path.read_bytes(),ledger,run)
        print(json.dumps(pair))
        if pair["held"] or pair["receipts"] != pair["second"]["calls"] or (
                pair["first"]["discovery"] and not pair["matched"]):
            raise SystemExit("Replay integrity check failed")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] in (["--live"],["--continue-settled"]):
        import logging
        logging.disable(logging.CRITICAL)
        from scripts.live_comparison import run
        try:
            run(continuation=sys.argv[1]=="--continue-settled")
        except Exception as exc:
            sys.exit("Comparison stopped. Check ledger before retry. Category: "+type(exc).__name__)
    elif not sys.argv[1:]:
        with TemporaryDirectory() as directory:
            main(directory)
    else:
        raise SystemExit("Use no arguments for simulation or --live for isolated comparison")
