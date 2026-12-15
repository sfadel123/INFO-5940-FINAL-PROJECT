"""All monetary quantities are integer nano-USD. Only the initial pilot is eligible."""
import hashlib
import time
import re
from ..config import HOSTED_MODEL
from ..contracts import Usage
from ..repositories.inference_ledger import Denied

USD = 10**9
PROJECT = 30 * USD
DEVELOPMENT = 15 * USD
EVALUATION = DEMONSTRATIONS = SAFETY = 5 * USD
PILOT = 3 * USD
CITY = USD
# Baseline, fresh browser comparison, then at most one reviewed experiment.
MAX_ITINERARIES = 3
RATE = "standard-750-75-4500-v1"
CITIES = ("tromso", "mendoza", "busan")
LIMITS = {"live_venues": 1200, "day_review": 400, "interview_facts": 1200, "schedule_edits": 1200}


def check(ok):
    if not ok:
        raise Denied("Inference policy denied")


def cost(u: Usage):
    check(all(type(n) is int for n in (u.inputs, u.cached, u.outputs)))
    check(0 <= u.cached <= u.inputs and u.outputs >= 0)
    return (u.inputs-u.cached)*750 + u.cached*75 + u.outputs*4500


def summary(db):
    row = db.execute("""SELECT COUNT(*) calls, COALESCE(SUM(cost),0) settled,
        COALESCE(SUM(CASE WHEN cost IS NULL THEN reserved ELSE 0 END),0) held
        FROM attempts""").fetchone()
    return dict(row)


def reconcile(ledger, project, prior, available, expires, rate, *, isolated=False):
    # Prior spend predating this ledger is conservatively counted against development.
    now = int(time.time())
    with ledger.transaction() as db:
        p = db.execute("SELECT * FROM policy").fetchone()
        check(isolated is True and project == p["project"] and rate == RATE)
        check(all(type(n) is int for n in (prior, available, expires)))
        check(0 <= p["prior"] <= prior <= PROJECT and 0 < available <= PROJECT)
        check(now < expires <= now+3600 and not summary(db)["held"])
        db.execute("UPDATE policy SET prior=?,available=?,expires=?,rate=?,frozen=0",
                   (prior, available, expires, rate))


def reserve(ledger, project, run, city, itinerary, step, attempt, request, phase="pilot"):
    check(phase == "pilot" and city in CITIES)
    check(all(re.fullmatch("[a-f0-9]{32}", v) for v in (run, itinerary, attempt)))
    check(request.digest == hashlib.sha256(request.body).hexdigest())
    check(type(step) is int and 0 <= step < 17)
    op = request.operation
    check(op in LIMITS and request.output_limit == LIMITS[op])
    check((step < 12) == (op in ("live_venues", "day_review")))
    maximum = cost(Usage(16000, 0, LIMITS[op]))
    with ledger.transaction() as db:
        now = int(time.time())
        p = db.execute("SELECT * FROM policy").fetchone()
        check(p["project"] == project and not p["frozen"] and p["rate"] == RATE and p["expires"] > now)
        s = summary(db)
        check(not s["held"])
        # Each run binds one itinerary per city, and each itinerary binds one run.
        check(not db.execute("""SELECT 1 FROM attempts WHERE
              (run=? AND city=? AND itinerary<>?) OR
              (itinerary=? AND (run<>? OR city<>?))""",
              (run,city,itinerary,itinerary,run,city)).fetchone())
        others = db.execute("""SELECT COUNT(DISTINCT itinerary) FROM attempts
                               WHERE city=? AND itinerary<>?""",(city,itinerary)).fetchone()[0]
        check(others < MAX_ITINERARIES)
        city_total = db.execute("SELECT COALESCE(SUM(COALESCE(cost,reserved)),0) FROM attempts WHERE city=?",
                                (city,)).fetchone()[0]
        total = s["settled"] + s["held"] + maximum
        check(city_total + maximum <= CITY and total <= PILOT)
        check(total+p['prior'] <= min(DEVELOPMENT, PROJECT-SAFETY, PROJECT))
        check(maximum <= p['available'])
        db.execute("""INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'pending',
                    NULL,NULL,NULL,NULL,?)""",
                   (attempt,run,city,itinerary,step,op,phase,HOSTED_MODEL,RATE,
                    request.digest,now,maximum,now))
        return maximum


def settle(ledger, attempt, usage, *, proven_unsent=False):
    with ledger.transaction() as db:
        row = db.execute("SELECT * FROM attempts WHERE attempt=?", (attempt,)).fetchone()
        check(row is not None)
        if proven_unsent:
            check(usage is None and row["state"] == "pending")
            usage = Usage(0,0,0)
        if usage is None:
            if row["cost"] is None:
                db.execute("UPDATE attempts SET state='uncertain',updated=? WHERE attempt=?",
                           (int(time.time()),attempt))
            return
        amount = cost(usage)
        counts = (usage.inputs, usage.cached, usage.outputs)
        if row["cost"] is not None:
            if counts == (row["inputs"],row["cached"],row["outputs"]):
                return
            db.execute("UPDATE policy SET frozen=1")
        elif usage.inputs > 16000 or usage.outputs > LIMITS[row["operation"]] or amount > row["reserved"]:
            # Retain the hold and freeze if a receipt contradicts the proven bounds.
            db.execute("UPDATE policy SET frozen=1")
        else:
            db.execute("""UPDATE attempts SET state=?,inputs=?,cached=?,outputs=?,cost=?,updated=?
                          WHERE attempt=?""",
                       ("unsent" if proven_unsent else "settled", *counts,amount,int(time.time()),attempt))
            db.execute("UPDATE policy SET available=available-?", (amount,))
            return
    raise Denied("Billing discrepancy")


def report(ledger):
    with ledger.transaction() as db:
        p = db.execute("SELECT * FROM policy").fetchone()
        outstanding = [dict(row) for row in db.execute(
            "SELECT attempt, state, reserved FROM attempts WHERE cost IS NULL")]
        rows = [dict(row) for row in db.execute("""SELECT city, itinerary, step, operation,
            state, inputs, cached, outputs, cost, reserved FROM attempts ORDER BY rowid""")]
        itineraries = {}
        for row in rows:
            key = row["itinerary"]
            group = itineraries.setdefault(key, dict(city=row["city"],spent=0,held=0,calls=0))
            group["calls"] += 1
            if row["cost"] is None:
                group["held"] += row["reserved"]
            else:
                group["spent"] += row["cost"]
        return dict(summary(db), requests=rows, itineraries=itineraries, prior=p["prior"], frozen=bool(p["frozen"]), outstanding=outstanding,
                    expired=p["expires"] <= time.time(), available=p["available"])
