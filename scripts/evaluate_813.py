"""One isolated, operator-launched evaluation. Open localhost:8083/trial."""
from datetime import date
from hashlib import sha256
from html import escape
import json
import logging
import os
from pathlib import Path
import sys
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
import httpx

from travel_planner.adapters.evaluation import ComparisonSearch
from travel_planner.adapters.live_trial import LiveTrial, ROOT, remaining, public_rows
from travel_planner.adapters.search import TavilySearch
from travel_planner.application.evaluation_budget import CEILING, DAYS, EvaluationBudget, Slot
from travel_planner.application.inference_budget import RATE, check, report
from travel_planner.config import load_pilot_key, HOSTED_MODEL
from travel_planner.coordinator import SampleTrips
from travel_planner.currency.ecb import parse_snapshot
from travel_planner.geography.locations import PublicPlaces, fetch_public_json
from travel_planner.geography.weather import PublicForecasts
from travel_planner.main import _assemble
from travel_planner.repositories.inference_ledger import Ledger
from travel_planner.web.routes import TripInput

BASE = Path(__file__).resolve().parents[1]
VERSION = "v2"
PORT = 8083
HOST = f"localhost:{PORT}"
EDITS = ("Move stop 1 thirty minutes later.", "Replace stop 2 with a different option.",
         "Remove stop 2.", "Keep stop 1. Don't remove it.")


def cases():
    original = json.loads((BASE/"tests/fixtures/inference_scenarios.json").read_text())
    records = {c["city"]:c["preferences"] for c in original}
    for city,dest,zone,start,end,n,interests,currency,budget,extra in (
        ("tbilisi","Tbilisi, Georgia","Asia/Tbilisi","2026-12-21","2026-12-22",2,
         ["architecture","vegetarian food"],"EUR",140,dict(dietary=["vegetarian"],accessibility=["limited walking"])),
        ("yogyakarta","Yogyakarta, Indonesia","Asia/Jakarta","2026-12-23","2026-12-25",3,
         ["crafts","history"],"IDR",1500000,dict(family_trip=True,context=["two adults and one child aged eight","midday breaks"],pace="relaxed")),
        ("kaohsiung","Kaohsiung, Taiwan","Asia/Taipei","2026-12-20","2026-12-21",1,
         ["public art","cycling","night markets"],"USD",85,dict(context=["adult student"],transportation=["public transit"]))):
        records[city] = dict(destination=dest,zone=zone,start=start,end=end,party_size=n,
                             interests=interests,currency=currency,total_budget_per_person=budget,
                             lodging_booked=True,mode="mixed",use_live_sources=True,**extra)
    check(list(records)==list(DAYS))
    for city,p in records.items():
        prefs = SampleTrips.check_details(TripInput(**p).model_dump())
        check(prefs.start>date.today() and (prefs.end-prefs.start).days+1==DAYS[city])
        interests = ", ".join(p["interests"]+p.get("requested_activities",[]))
        extra = ", ".join(x for k in ("accessibility","context","transportation") for x in p.get(k,[]))
        money = str(p.get("total_budget_per_person","moderate"))+" "+p["currency"]+" per person"
        first = (f"Plan a trip to {p['destination']} from {p['start']} to {p['end']} for {p['party_size']+1} people. "
                 f"We like {interests}. Mixed travel style, high budget. We need lodging.")
        final = (f"Actually {p['party_size']} travelers. Hotel already booked, don't find lodging. "
                 f"Budget is {money}. Interests are {interests}. {extra} {p.get('pace','')}").strip()
        yield city,p,[first,final,f"{p['destination']}. Time zone {p['zone']}.",
                      f"{p['start']} to {p['end']}. {final}", "Yes"]


# Browser input is kept separate from the immutable v1 technical fixtures.
# Only send a clarification if the planner actually asks for that fact.
BROWSER = {
    "tromso": [
        "Plan a trip to Tromsø, Norway from February 12 to 15, 2027 for six people. We love local culture and traditions and want to see the northern lights and reindeer. We can splurge and need a hotel.",
        "Actually there are five of us. Our hotel is already booked, so please skip lodging. We want to spend a moderate amount.",
        "Tromsø is in Norway.", "We'd like a mix of sights and local experiences.",
        "Show prices in US dollars.", "February 12 through February 15, 2027."],
    "busan": [
        "Plan a trip to Busan, South Korea for three people on April 9, 2027. We want to visit temples and see the coast. We can splurge and need a hotel.",
        "Actually it's just two of us. We already booked a hotel. Let's keep spending moderate.",
        "Busan in South Korea.", "A mix of local spots and popular sights.",
        "Show prices in US dollars.", "Just April 9, 2027."],
    "tbilisi": [
        "We're visiting Tbilisi, Georgia from December 21 to 22, 2026. Three of us love architecture and want great vegetarian food. We need a hotel and can splurge.",
        "Actually there are two of us and we've booked a hotel. We can spend 140 euros each for the whole trip. We're vegetarian and can't walk very far.",
        "Tbilisi in the country of Georgia.", "We like a mix of local spots and popular sights.",
        "That's 140 euros per person for both days together.", "December 21 through 22, 2026."],
    "yogyakarta": [
        "Plan a trip to Yogyakarta, Indonesia from December 23 to 25, 2026 for four people. We'd love to learn about local crafts and history. We need lodging and can splurge.",
        "Correction, there are three of us, two adults and an eight-year-old. Our hotel is booked. We have 1,500,000 Indonesian rupiah each for the trip. Keep things relaxed with midday breaks.",
        "Yogyakarta in Indonesia.", "A mix of local experiences and famous sights.",
        "That's 1,500,000 rupiah per person for all three days.", "December 23 through 25, 2026."],
    "kaohsiung": [
        "Plan a trip to Kaohsiung, Taiwan for two people from December 20 to 21, 2026. We love public art, cycling and night markets. We need a hotel and can splurge.",
        "Actually I'm going solo. I'm an adult student and my hotel is booked. I have 85 US dollars total for the trip. I'd like to use public transit.",
        "Kaohsiung in Taiwan.", "I'd like a mix of popular sights and local experiences.",
        "That's 85 US dollars for both days together.", "December 20 through 21, 2026."],
}


def browser_turns(study):
    city,_,turns = study.cases[study.index]
    return BROWSER[city]+["Yes"] if study.natural else turns


def digest(data):
    return sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()


def record(label,kind,**data):
    with (ROOT/(VERSION+"-"+label+".jsonl")).open("a") as out:
        out.write(json.dumps(dict(version=VERSION,at=time.time(),kind=kind,**data),default=str,ensure_ascii=False)+"\n")
        out.flush()
        os.fsync(out.fileno())


class Study:
    def __init__(self,ledger,project,xml):
        self.ledger,self.project,self.xml = ledger,project,xml
        self.cases = list(cases())
        self.packets = {}
        self.current = None
        self.index = 0
        self.busy = False
        self.failed = False
        self.seen = set()
        self.geo = {}
        self.natural = False

    def application(self,city,arm,condition):
        label = "-".join([city,arm,condition])
        def log(kind,**kw):
            record(label,kind,**kw)
        def fetch(endpoint,params):
            start = time.monotonic()
            key = digest([endpoint,params])
            reused = condition=="matched" and key in self.geo
            if not reused:
                reply = fetch_public_json(endpoint,params)
                if condition=="matched":
                    self.geo[key] = reply
            else:
                reply = self.geo[key]
            log("external",endpoint=endpoint,params=params,reply=reply,reused=reused,seconds=time.monotonic()-start)
            return reply
        places = PublicPlaces(fetch)
        slot = Slot(city,arm,condition,uuid4().hex)
        budget = EvaluationBudget(self.ledger,self.project,slot)
        adapter = LiveTrial(budget,log,places)
        catalog = dict(consent=True,venues={},ecb_xml=self.xml)
        snapshot = parse_snapshot(self.xml,date.today())
        if snapshot:
            catalog.update(rate_day=snapshot[0].isoformat(),rates=snapshot[1])
        if condition=="matched":
            groups = self.packets[city]
            catalog.update(packet=[r for g in groups for r in g],baseline_count=len(groups[0]))
            log("evidence",hash=digest(groups))
        app = _assemble(ROOT/(VERSION+"-"+label+".sqlite"),adapter,ComparisonSearch(adapter,catalog),
                        places,PublicForecasts(fetch),None,offline=(adapter,catalog))

        async def observe(scope,receive,send):
            if scope["type"]!="http":
                return await app(scope,receive,send)
            start = time.monotonic()
            chunks = []
            status = None
            async def capture(event):
                nonlocal status
                if event["type"]=="http.response.start":
                    status = event["status"]
                    event["headers"] = [(k,v.replace(b"sample_session=",b"trial813_session=",1)
                                         if k==b"set-cookie" else v) for k,v in event["headers"]]
                elif event["type"]=="http.response.body" and scope["path"].startswith("/sample/"):
                    chunks.append(event["body"])
                await send(event)
            headers = [(k,v) for k,v in scope["headers"] if k!=b"cookie"]
            cookie = Request(scope).cookies.get("trial813_session")
            if cookie:
                headers.append((b"cookie",b"sample_session="+cookie.encode("latin1")))
            try:
                await app(dict(scope,headers=headers),receive,capture)
            finally:
                if chunks:
                    log("http",path=scope["path"],seconds=time.monotonic()-start,status=status,
                        body=b"".join(chunks).decode(errors="replace"),trace=adapter.trace)
                    adapter.trace.clear()
        return observe,adapter

    def control(self,city,p,turns,arm,condition):
        from fastapi.testclient import TestClient
        app,adapter = self.application(city,arm,condition)
        log = adapter.record
        log("case",preferences=p,hash=digest(p))
        try:
            client = TestClient(app,raise_server_exceptions=False)
            with client:
                client.get("/sample/session")
                draft = None
                for message in turns[:2]:
                    reply = client.post("/sample/interview",json=dict(message=message,draft_id=draft))
                    if reply.is_success:
                        draft = reply.json()["draft_id"]
                result = client.post("/sample/trips",json=p)
                if not result.is_success:
                    return
                path = "/sample/trips/"+result.json()["trip_id"]+"/"
                def action(op,version=0,**kwargs):
                    return client.post(path+op,json=dict(request_id=uuid4().hex,expected_version=version,**kwargs))
                action("geography")
                proposed = action("draft",message=EDITS[self.index%3])
                token = proposed.json().get("token") if proposed.is_success else None
                saved = action("save-draft",token=token) if token else action("accept")
                if saved.is_success:
                    client.get("/sample/saved")
                    client.get("/sample/saved")
                    action("draft",saved.json()["version"],message=EDITS[(self.index+1)%3])
                    action("draft",message=EDITS[3])
        finally:
            if condition=="fresh" and adapter.groups and adapter.groups[0]:
                self.packets[city] = adapter.groups
                log("freeze",hash=digest(adapter.groups),groups=adapter.groups)
            log("accounting",totals=adapter.budget.totals())
            adapter.budget.preflight()

    def advance(self):
        if self.current:
            city,p,turns = self.cases[self.index]
            self.current[1].budget.preflight()
            if self.current[1].budget.slot.condition=="supplemental":
                self.current[1].record("accounting",totals=self.current[1].budget.totals())
                self.index = 1
                for arm in ("legacy","agent"):
                    self.control(*self.cases[1],arm,"matched")
                self.index = 2
                self.current = self.application("busan","legacy","fresh")
                self.seen.clear()
                return
            if self.current[1].budget.slot.arm=="legacy":
                groups = self.current[1].groups
                if groups and groups[0]:
                    self.packets[city] = groups
                    self.current[1].record("freeze",groups=groups,hash=digest(groups))
            elif self.index%2==0:
                self.control(city,p,turns,"legacy","fresh")
            if city in self.packets:
                for arm in (("agent","legacy") if self.index%2 else ("legacy","agent")):
                    self.control(city,p,turns,arm,"matched")
            else:
                record(city,"missing_packet")
            self.index += 1
        if self.index<len(self.cases):
            city,p,turns = self.cases[self.index]
            if self.index%2:
                self.control(city,p,turns,"legacy","fresh")
            self.current = self.application(city,"agent","fresh")
            self.seen.clear()
        else:
            record("study","end",totals=self.current[1].budget.totals(),
                   available=remaining(TavilySearch()._key))
            self.current = None


def server(study):
    app = FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    @app.middleware("http")
    async def guard(request,call_next):
        path = request.url.path
        if request.headers.get("host")!=HOST or request.method not in ("GET","POST"):
            return Response(status_code=403)
        if request.method=="POST":
            if request.headers.get("origin")!="http://"+HOST or study.busy or study.failed:
                return Response(status_code=403)
            if path!="/advance":
                if not study.current or not path.startswith("/sample/"):
                    return Response(status_code=403)
                if path=="/sample/interview" or path.endswith(("/draft","/chat-preview")):
                    body = await request.json()
                    msg = body.get("message")
                    allowed = browser_turns(study) if path=="/sample/interview" else EDITS
                    if msg not in allowed or msg in study.seen or body.get("saved_trip_id"):
                        return Response(status_code=403)
                    study.seen.add(msg)
                elif path!="/sample/interview/preview" and not path.endswith(
                        ("/accept","/save-draft","/geography","/report")):
                    return Response(status_code=403)
            study.busy = True
        try:
            response = await call_next(request)
        except Exception:
            study.busy = False
            raise
        if request.method=="POST":
            original = response.body_iterator
            async def release():
                try:
                    async for chunk in original:
                        yield chunk
                finally:
                    study.busy = False
            response.body_iterator = release()
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Frame-Options"]="DENY"
        return response

    @app.get("/trial",response_class=HTMLResponse)
    def overview():
        if study.failed:
            return "Stopped. Inspect the private ledger before further work."
        if not study.current:
            return "End of recorded cases."
        city,p,turns = study.cases[study.index]
        items = "".join("<li>"+escape(t)+"</li>" for t in browser_turns(study)+list(EDITS))
        return (f"<h1>{VERSION} · {city} · {study.current[1].budget.slot.arm}</h1><a href='/'>Open planner</a><ol>{items}</ol>"
                f"<form method='post' action='/advance?case={city}'><button>Close this case and run controls</button></form>")

    @app.post("/advance",response_class=HTMLResponse)
    def advance(case:str):
        if not study.current or case!=study.cases[study.index][0] or not study.seen:
            return Response(status_code=409)
        try:
            study.advance()
        except Exception as exc:
            study.failed = True
            record("study","stop",reason=type(exc).__name__)
        return overview()

    async def planner(scope,receive,send):
        if not study.current or scope["path"].startswith("/sample/account"):
            return await Response(status_code=404)(scope,receive,send)
        await study.current[0](scope,receive,send)
    app.mount("/",planner)
    return app


def continue_unused(ledger,project,available,*,reviewed=False):
    """Resume from the exact published seven-session interruption without reissuing a call."""
    check(reviewed is True)
    with ledger.transaction() as db:
        expected = {("tromso",a,c) for a in ("agent","legacy") for c in ("fresh","matched")}
        expected.update({("mendoza","legacy","fresh"),("mendoza","agent","fresh"),("busan","agent","fresh")})
        check({tuple(r) for r in db.execute("SELECT city,arm,condition FROM trial_sessions")}==expected)
        check(tuple(db.execute("SELECT COUNT(*),SUM(amount),SUM(settled) FROM trial_calls").fetchone())
              ==(72,171213900,72))
        check(available>=100-13)
        check(tuple(db.execute("SELECT credits,frozen FROM trial_policy").fetchone())==(100,0))
        check(db.execute("SELECT COUNT(*) FROM trial_calls WHERE operation='research'").fetchone()[0]==13)
        check(tuple(db.execute("SELECT project,rate,prior,available,frozen FROM policy").fetchone())
              ==(project,RATE,89702100,CEILING-171213900,0))
    manifest = {name:sha256((ledger.root/(name+".jsonl")).read_bytes()).hexdigest()
                for name in ("-".join(slot) for slot in sorted(expected))}
    check(not (ledger.root/(VERSION+"-study.jsonl")).exists())
    before = json.loads((ROOT/"study.jsonl").read_text().splitlines()[0])
    xml = before["ecb"].encode()
    study = Study(ledger,project,xml)
    check(before["hash"]==digest([study.cases,EDITS,HOSTED_MODEL,sha256(xml).hexdigest()]))
    check(parse_snapshot(xml,date.today()))
    # No fresh Mendoza packet exists. Use the entire authenticated 8.7 regression packet.
    case = next(c for c in json.loads((BASE/"tests/fixtures/inference_scenarios.json").read_text())
                if c["city"]=="mendoza")
    raw = (BASE/".runtime/inference-private/mendoza.json").read_bytes()
    check(sha256(raw).hexdigest()==case["hash"])
    prior = json.loads(raw)
    groups = [list(public_rows(dict(row,content=row["snippet"]) for row in group))
              for group in (prior["baseline"],prior["evidence"].values())]
    check([len(g) for g in groups]==[10,10])
    study.packets["mendoza"] = groups
    # Only refresh the verified grant window. Do not reset balances, usage or frozen flags.
    with ledger.transaction() as db:
        check(not db.execute("SELECT 1 FROM trial_calls WHERE settled=0").fetchone())
        check(db.execute("SELECT COUNT(*) FROM trial_calls").fetchone()[0]==72)
        check(not db.execute("SELECT frozen FROM trial_policy").fetchone()[0])
        check(db.execute("UPDATE policy SET expires=? WHERE frozen=0 AND project=?",
                         (int(time.time())+3600,project)).rowcount==1)
    study.natural = True
    study.current = study.application("tromso","agent","supplemental")
    record("study","resume",available=available,packet=digest(groups),original=manifest,
           case_hash=before["hash"],browser_hash=digest(BROWSER),model=HOSTED_MODEL)
    return study


def finish_pair(ledger,project,available):
    """Only after a completed browser sequence with one missing matched pair.

    Keep the same active authorization window. No extension and no fresh searches.
    """
    events = [json.loads(line) for line in (ledger.root/"v2-study.jsonl").read_text().splitlines()]
    check([e["kind"] for e in events]==["resume","end"])
    check(events[0]["browser_hash"]==digest(BROWSER))
    with ledger.transaction() as db:
        sessions = {tuple(r) for r in db.execute("SELECT city,arm,condition FROM trial_sessions")}
        expected = {(city,arm,condition) for city in DAYS for arm in ("agent","legacy")
                    for condition in ("matched","fresh")}
        expected.add(("tromso","agent","supplemental"))
        missing = expected-sessions
        check(len(missing)==2 and sessions<=expected)
        city = next(iter(missing))[0]
        check(missing=={(city,a,"matched") for a in ("legacy","agent")})
        check(tuple(db.execute("SELECT credits,frozen FROM trial_policy").fetchone())==(100,0))
        totals = db.execute("""SELECT count(*),sum(amount),sum(1-settled),sum(operation='research')
                               FROM trial_calls""").fetchone()
        check(tuple(totals)==tuple(events[1]["totals"][k] for k in ("calls","spent","pending","searches")))
        check(totals[2]==0 and available>=100-totals[3])
        check(tuple(db.execute("SELECT project,rate,prior,available,frozen FROM policy").fetchone())
              ==(project,RATE,89702100,CEILING-totals[1],0))
        check(db.execute("SELECT expires FROM policy").fetchone()[0]>time.time()+180)
    check(json.loads((ledger.root/f"v2-{city}.jsonl").read_text())["kind"]=="missing_packet")
    for arm in ("legacy","agent"):
        check(not list(ledger.root.glob(f"v2-{city}-{arm}-matched.*")))
    before = json.loads((ledger.root/"study.jsonl").read_text().splitlines()[0])
    xml = before["ecb"].encode()
    study = Study(ledger,project,xml)
    check(parse_snapshot(xml,date.today()))
    check(before["hash"]==events[0]["case_hash"]==digest([study.cases,EDITS,HOSTED_MODEL,sha256(xml).hexdigest()]))
    case = next(c for c in json.loads((BASE/"tests/fixtures/inference_scenarios.json").read_text())
                if c["city"]==city)
    raw = (BASE/".runtime/inference-private"/(city+".json")).read_bytes()
    check(sha256(raw).hexdigest()==case["hash"])
    prior = json.loads(raw)
    groups = [list(public_rows(dict(row,content=row["snippet"]) for row in group))
              for group in (prior["baseline"],prior["evidence"].values())]
    check(len(groups[0])==len(prior["baseline"])>0 and len(groups[1])==len(prior["evidence"]))
    study.index = list(DAYS).index(city)
    study.packets[city] = groups
    record("study","fallback_packet",city=city,packet=digest(groups),available=available)
    for arm in (("agent","legacy") if study.index%2 else ("legacy","agent")):
        study.control(*study.cases[study.index],arm,"matched")
    record("study","pair_closed",city=city)
    print("Matched pair closed.",flush=True)


def run():
    pair = sys.argv[1:]==["--finish-missing-pair"]
    if not pair and sys.argv[1:]!=["--continue-unused","--reviewed-v2","--supplemental-tromso"]:
        raise SystemExit("Step 8.13 is paused. Review v2 before continuing the original ledger.")
    check(sys.stdin.isatty() and "pytest" not in sys.modules and not any(os.getenv(k) for k in
          ("CI","PYTEST_CURRENT_TEST","OPENAI_API_KEY","OPENAI_LOG","OPENAI_BASE_URL",
           "TRAVEL_OFFLINE_AGENT","TRAVEL_CACHED_ONLY")))
    os.umask(0o077)
    logging.disable(logging.CRITICAL)
    os.environ.update(TRAVEL_PROFILE="evaluation",TRAVEL_HOSTED_ENABLED="1",
                      TRAVEL_INFERENCE_PROVIDER="openai",TRAVEL_HOSTED_LIVE_TEST="1",
                      TRAVEL_REQUIRE_AUTHENTICATED="1")
    project = sha256(load_pilot_key().encode()).hexdigest()
    pilot = Ledger(Path.home()/".trotters-inference")
    status = report(pilot)
    with pilot.transaction() as db:
        check(db.execute("SELECT project FROM policy").fetchone()[0]==project)
    prior = status["prior"]+status["settled"]
    check(not status["held"] and not status["outstanding"] and not status["frozen"]
          and status["expired"] and prior==89702100)
    print("Require team review of v2, a dedicated project with no other usage, and")
    print("at least USD 4.63 in promotional credit valid for the next hour.")
    check(input("After checking the grant dashboard and review decision, type verified: ").strip()=="verified")
    print("Checking authenticated Tavily capacity.",flush=True)
    try:
        available = remaining(TavilySearch()._key)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code!=429:
            raise
        delay = int(exc.response.headers.get("Retry-After","601"))
        check(0<delay<=1200)
        print(f"Usage endpoint cooling down for {delay} seconds. No billable calls.",flush=True)
        time.sleep(delay+1)
        available = remaining(TavilySearch()._key)
    print(f"Available plan credits: {available}. At most 87 trial permits remain.",flush=True)
    if pair:
        return finish_pair(Ledger(ROOT),project,available)
    serve(continue_unused(Ledger(ROOT),project,available,reviewed=True))


def serve(study):
    import uvicorn
    print(f"Ready at http://{HOST}/trial. Keep this open. Control-C stops evaluation.",flush=True)
    uvicorn.run(server(study),host="127.0.0.1",port=PORT,access_log=False,log_config=None)


if __name__=="__main__":
    try:
        run()
    except httpx.HTTPStatusError as exc:
        sys.exit(f"Usage or rate check stopped with HTTP {exc.response.status_code}")
    except Exception as exc:
        sys.exit("Stopped safely. Review preflight: "+type(exc).__name__)
