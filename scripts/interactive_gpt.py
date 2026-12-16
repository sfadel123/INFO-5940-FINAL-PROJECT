"""Start a private, persistent GPT guest workspace without changing local defaults."""
import hashlib
import logging
import os
from pathlib import Path
import socket
import sys
import time

from fastapi import Request, Response
from travel_planner.adapters.interactive import DevelopmentBudget, InteractiveAgent, InteractiveGPT, InteractiveSearch, ROOT, PRIOR, LIMIT
from travel_planner.adapters.live_trial import remaining, ROOT as STUDY
from travel_planner.adapters.search import TavilySearch
from travel_planner.application.inference_budget import check, reconcile, report, RATE, USD
from travel_planner.config import load_pilot_key
from travel_planner.geography.locations import PublicPlaces
from travel_planner.geography.weather import PublicForecasts
from travel_planner.main import _assemble
from travel_planner.repositories.inference_ledger import Ledger

PORT = 8090
HOST = f"127.0.0.1:{PORT}"


def account_uncertain(ledger,project,snapshot):
    """Operator-only close of one reviewed snapshot. No invented token receipt."""
    with ledger.transaction() as db:
        check(ledger.fingerprint().split()[1]==snapshot)
        policy=db.execute("SELECT * FROM policy").fetchone()
        check(policy["project"]==project and policy["rate"]==RATE and policy["prior"]==PRIOR
              and not policy["frozen"] and not db.execute("SELECT frozen FROM trial_policy").fetchone()[0])
        pending=db.execute("SELECT * FROM trial_calls WHERE settled=0").fetchall()
        check(len(pending)==1)
        row=pending[0]
        spent=db.execute("SELECT coalesce(sum(amount),0) FROM trial_calls").fetchone()[0]
        check(0<row["amount"]<=policy["available"] and spent<=LIMIT)
        db.execute("""CREATE TABLE IF NOT EXISTS uncertain_reservations (
            attempt TEXT PRIMARY KEY, snapshot TEXT UNIQUE, recorded INTEGER,
            estimated_input INTEGER, output_limit INTEGER, reserved INTEGER, reason TEXT) STRICT""")
        db.execute("INSERT INTO uncertain_reservations VALUES(?,?,?,?,?,?,?)",
                   (row["attempt"],snapshot,int(time.time()),row["inputs"],row["outputs"],
                    row["amount"],"Full reservation retained. Individual receipt unavailable."))
        check(db.execute("""UPDATE trial_calls SET settled=1,inputs=NULL,cached=NULL,outputs=NULL
                         WHERE attempt=? AND settled=0""",(row["attempt"],)).rowcount==1)
        db.execute("UPDATE policy SET available=available-? WHERE id=1",(row["amount"],))
        return row["amount"]


def activate(ledger,project,credits,*,coverage=LIMIT):
    check(credits>0 and type(coverage) is int and coverage>0)
    budget = DevelopmentBudget(ledger,project)
    expiry = int(time.time())+3600
    if not ledger.root.exists():
        ledger.initialize(project)
        reconcile(ledger,project,PRIOR,min(LIMIT,coverage),expiry,RATE,isolated=True)
        budget.initialize(min(credits,100))
    else:
        with ledger.transaction() as db:
            spent,pending,used = db.execute("""SELECT coalesce(sum(amount),0),count(*)-sum(settled),
                count(case when operation='research' then 1 end) FROM trial_calls""").fetchone()
            check(not pending and spent<LIMIT)
            policy=db.execute("SELECT * FROM policy").fetchone()
            check(policy["project"]==project and policy["rate"]==RATE and policy["prior"]==PRIOR
                  and not policy["frozen"] and 0<=policy["available"]<=LIMIT-spent)
            cap,frozen = db.execute("SELECT credits,frozen FROM trial_policy").fetchone()
            check(not frozen and used<cap<=100)
            db.execute("UPDATE trial_policy SET credits=?",(min(cap,used+credits),))
            db.execute("UPDATE policy SET expires=?, available=?",(expiry,min(coverage,LIMIT-spent)))
    budget.preflight()
    return budget


def protect(app, *, port=PORT):
    host = f"127.0.0.1:{port}"
    cookie = "trotters_agent" if port==8091 else "trotters_gpt"
    @app.middleware("http")
    async def guest(request:Request,call_next):
        if (request.headers.get("host")!=host or request.url.path.startswith("/sample/account")
            or request.method not in ("GET","POST") or
            (request.method=="POST" and request.headers.get("origin")!="http://"+host)):
            return Response(status_code=403)
        token = request.cookies.get(cookie)
        headers = [(k,v) for k,v in request.scope["headers"] if k!=b"cookie"]
        if token and token.isascii() and token.replace("-","").replace("_","").isalnum():
            headers.append((b"cookie",b"sample_session="+token.encode()))
        request.scope["headers"] = headers
        start = time.monotonic()
        response = await call_next(request)
        if "set-cookie" in response.headers:
            response.headers["set-cookie"] = response.headers["set-cookie"].replace("sample_session=",cookie+"=",1)
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Frame-Options"]="DENY"
        if request.url.path=="/sample/interview/preview":
            original = response.body_iterator
            async def timed():
                try:
                    async for part in original:
                        yield part
                finally:
                    with (ROOT/("agent-generation.log" if port==8091 else "generation.log")).open("a") as out:
                        print(round(time.monotonic()-start,3),file=out)
            response.body_iterator=timed()
        return response
    return app


def run():
    import uvicorn
    args = sys.argv[1:]
    snapshot = args[2] if len(args)==3 and args[:2]==["--agent","--account-uncertain"] else None
    agent = args==["--agent"] or snapshot is not None
    check(agent or not args)
    if agent:
        # Check before renewing the shared window or displaying a startup URL.
        with socket.socket() as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind(("127.0.0.1", 8091))
            except OSError as exc:
                import errno
                if exc.errno == errno.EADDRINUSE:
                    sys.exit("8091 is already in use. Stop the old 8091 server with Control+C before restarting. Leave 8040 and 8090 running.")
                raise
    check(sys.stdin.isatty() and "pytest" not in sys.modules and not any(os.getenv(k) for k in
          ("CI","PYTEST_CURRENT_TEST","OPENAI_API_KEY","OPENAI_LOG","OPENAI_BASE_URL",
           "TRAVEL_OFFLINE_AGENT","TRAVEL_CACHED_ONLY")))
    os.umask(0o077)
    logging.disable(logging.CRITICAL)
    os.environ.update(TRAVEL_PROFILE="evaluation",TRAVEL_HOSTED_ENABLED="1",
                      TRAVEL_INFERENCE_PROVIDER="openai",TRAVEL_HOSTED_LIVE_TEST="1",
                      TRAVEL_REQUIRE_AUTHENTICATED="1")
    project=hashlib.sha256(load_pilot_key().encode()).hexdigest()
    pilot=Ledger(Path.home()/".trotters-inference")
    status=report(pilot)
    check(status["expired"] and not status["held"] and not status["outstanding"] and not status["frozen"])
    with pilot.transaction() as db:
        check(db.execute("SELECT project FROM policy").fetchone()[0]==project)
    with Ledger(STUDY).transaction() as db:
        check(tuple(db.execute("SELECT project,rate,frozen FROM policy").fetchone())==(project,RATE,0))
        spent,pending=db.execute("SELECT sum(amount),sum(1-settled) FROM trial_calls").fetchone()
        check(not pending and spent+status["prior"]+status["settled"]==PRIOR)
    ledger=Ledger(ROOT)
    if snapshot is not None:
        retained=account_uncertain(ledger,project,snapshot)
        print(f"Uncertain reservation accounted once at full value USD {retained/USD:.9f}.")
    print("Confirm dedicated project, no other usage and promotional coverage for the next hour.")
    answer=input("Enter verified for USD 30 or more, or the smaller verified balance in whole USD: ").strip()
    coverage=LIMIT if answer=="verified" else int(answer)*USD
    check(coverage>0)
    credits=remaining(TavilySearch()._key)
    budget=activate(ledger,project,credits,coverage=coverage)
    with ledger.transaction() as db:
        available=budget.policy(db)["available"]
    print(f"Monetary settlement active. USD {available/USD:.9f} available. No pending calls. Tavily free capacity {credits}.")
    places = PublicPlaces()
    if agent:
        model = InteractiveAgent(budget,places)
        print("Interactive planning limits",model.planning_limits())
        app = protect(_assemble(ROOT/"agent.sqlite",model,InteractiveSearch(model),places,
                      PublicForecasts(),None,offline=(model,{})),port=8091)
        print("GPT-5.4 mini planning agent · authenticated Tavily · http://127.0.0.1:8091/ · keep open. Shared paid window 60 minutes.",flush=True)
        uvicorn.run(app,host="127.0.0.1",port=8091,access_log=False,log_config=None)
        return
    model=InteractiveGPT(budget)
    app=protect(_assemble(ROOT/"trips.sqlite",model,InteractiveSearch(model),PublicPlaces(),PublicForecasts(),None))
    print(f"GPT-5.4 mini · authenticated Tavily · http://{HOST}/ · keep open. Paid calls expire in 60 minutes.",flush=True)
    uvicorn.run(app,host="127.0.0.1",port=PORT,access_log=False,log_config=None)


if __name__=="__main__":
    try:
        run()
    except Exception as exc:
        sys.exit("Stopped safely. Check credits, authentication and ledger. "+type(exc).__name__)
