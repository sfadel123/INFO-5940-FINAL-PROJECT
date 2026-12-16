"""Step 8.13. Evaluation accounting shares the ledger lock, never pilot counters."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import time
from uuid import uuid4

from .inference_budget import check, cost, summary, RATE, DEVELOPMENT, EVALUATION, PROJECT, SAFETY, DEMONSTRATIONS
from ..contracts import Usage

DAYS = {"tromso":4, "mendoza":1, "busan":1, "tbilisi":2, "yogyakarta":3, "kaohsiung":2}
CEILING = 4_800_000_000
OUTPUT = {"decision":2000, "extract":4000, "review":4000, "proposal":6000,
          "interview":2000, "edit":2000}


@dataclass(frozen=True)
class Slot:
    city: str
    arm: str
    condition: str
    session: str

    def validate(self):
        check(self.city in DAYS and self.arm in ("legacy","agent"))
        check(self.condition in ("matched","fresh") or
              (self.city,self.arm,self.condition)==("tromso","agent","supplemental"))
        check(re.fullmatch("[a-f0-9]{32}",self.session))

    @property
    def searches(self):
        return 1 + (min(2*DAYS[self.city],10) if self.arm=="legacy" else min(6+2*DAYS[self.city],18))


class EvaluationBudget:
    prior_limit = min(DEVELOPMENT,PROJECT-EVALUATION-SAFETY-DEMONSTRATIONS)

    def __init__(self, ledger, project, slot):
        slot.validate()
        self.ledger, self.project, self.slot = ledger, project, slot
        # No access to the operator's real ledger during readiness.
        check(ledger.root.resolve() != (Path.home()/".trotters-inference").resolve())

    def policy(self, db):
        p = db.execute("SELECT * FROM policy").fetchone()
        prior = summary(db)
        check(p["project"]==self.project and not p["frozen"] and p["rate"]==RATE)
        check(time.time()<p["expires"] and not prior["held"])
        check(p["prior"]+prior["settled"]<=self.prior_limit)
        return p

    def initialize(self, free_searches):
        """One-time initialization, never resets a previous trial."""
        check(type(free_searches) is int and 0<=free_searches<=100)
        with self.ledger.transaction() as db:
            self.policy(db)
            db.execute("CREATE TABLE trial_policy (credits INTEGER, frozen INTEGER) STRICT")
            db.execute("INSERT INTO trial_policy VALUES (?,0)",(free_searches,))
            db.execute("""CREATE TABLE trial_sessions (
                session TEXT PRIMARY KEY, city TEXT, arm TEXT, condition TEXT,
                UNIQUE(city,arm,condition)) STRICT""")
            db.execute("""CREATE TABLE trial_calls (
                attempt TEXT PRIMARY KEY, session TEXT, digest TEXT, operation TEXT,
                inputs INTEGER, cached INTEGER, outputs INTEGER, amount INTEGER,
                settled INTEGER, retry INTEGER, created INTEGER) STRICT""")

    def preflight(self):
        """Counting requests also require an active policy and no unresolved operation."""
        with self.ledger.transaction() as db:
            p = self.policy(db)
            check(p["available"]>0)
            check(not db.execute("SELECT frozen FROM trial_policy").fetchone()[0])
            check(not db.execute("SELECT 1 FROM trial_calls WHERE settled=0").fetchone())
            bound = db.execute("""SELECT session,city,arm,condition FROM trial_sessions WHERE
                session=? OR (city=? AND arm=? AND condition=?)""",
                (self.slot.session,self.slot.city,self.slot.arm,self.slot.condition)).fetchall()
            check(all(tuple(r)==(self.slot.session,self.slot.city,self.slot.arm,self.slot.condition)
                      for r in bound))

    def reserve(self, operation, payload, inputs=0, outputs=0, *, retry=False):
        s = self.slot
        s.validate()
        check(type(payload) is bytes and 0<len(payload)<=131072 and type(retry) is bool)
        search = operation=="research"
        check(type(inputs) is int and type(outputs) is int)
        if search:
            check(inputs==outputs==0 and s.condition in ("fresh","supplemental"))
        else:
            from .inference_budget import LIMITS
            limits = LIMITS if s.arm=="legacy" else OUTPUT
            check(operation in limits and 0<outputs<=limits[operation])
            check(0<inputs<=(16000 if s.arm=="legacy" else 24000))
        amount = cost(Usage(inputs,0,outputs))
        digest = hashlib.sha256(payload).hexdigest()
        with self.ledger.transaction() as db:
            p = self.policy(db)
            policy = db.execute("SELECT * FROM trial_policy").fetchone()
            check(not policy["frozen"])
            db.execute("INSERT OR IGNORE INTO trial_sessions VALUES(?,?,?,?)",
                       (s.session,s.city,s.arm,s.condition))
            bound = db.execute("SELECT * FROM trial_sessions WHERE session=?",(s.session,)).fetchone()
            check(bound and tuple(bound)==(s.session,s.city,s.arm,s.condition))
            all_calls = db.execute("SELECT * FROM trial_calls JOIN trial_sessions USING(session)").fetchall()
            check(all(r["settled"] for r in all_calls))
            calls = [r for r in all_calls if r["session"]==s.session]
            matches = [r for r in calls if r["digest"]==digest and r["operation"]==operation]
            check(len(matches)==int(retry) and (not retry or sum(r["retry"] for r in calls)<2))
            if search:
                check(sum(r["operation"]=="research" for r in all_calls)<policy["credits"])
                check(sum(r["operation"]=="research" for r in calls)<s.searches)
            else:
                models = [r for r in calls if r["operation"]!="research"]
                if s.arm=="agent":
                    dialogue = {"interview","edit"}
                    check(sum((r["operation"] in dialogue)==(operation in dialogue) for r in models)
                          < (8 if operation in dialogue else 16))
                    check(inputs+sum(r["inputs"] for r in models)<=240000)
                    check(outputs+sum(r["outputs"] for r in models)<=24000)
                else:
                    selection = {"live_venues","day_review"}
                    check(sum((r["operation"] in selection)==(operation in selection) for r in models)
                          < (12 if operation in selection else 5))
            limit = 300_000_000 if s.arm=="agent" else 100_000_000
            if s.condition=="supplemental":
                limit = 500_000_000
            check(amount+sum(r["amount"] for r in calls)<=limit)
            check(amount+sum(r["amount"] for r in all_calls if r["city"]==s.city)<=800_000_000)
            check(amount+sum(r["amount"] for r in all_calls)<=min(CEILING,EVALUATION))
            check(amount<=p["available"])
            attempt = uuid4().hex
            db.execute("INSERT INTO trial_calls VALUES(?,?,?,?,?,?,?,?,0,?,?)",
                       (attempt,s.session,digest,operation,inputs,0,outputs,amount,int(retry),int(time.time())))
            return attempt

    def settle(self, attempt, payload, usage):
        """An absent receipt leaves the single-flight hold in place."""
        with self.ledger.transaction() as db:
            row = db.execute("SELECT * FROM trial_calls WHERE attempt=? AND session=?",
                             (attempt,self.slot.session)).fetchone()
            check(row and row["digest"]==hashlib.sha256(payload).hexdigest())
            check(isinstance(usage,Usage))
            amount = cost(usage)
            counts = (usage.inputs,usage.cached,usage.outputs)
            if row["settled"]:
                if counts==(row["inputs"],row["cached"],row["outputs"]):
                    return
                db.execute("UPDATE trial_policy SET frozen=1")
            else:
                check((row["operation"]=="research")== (usage.inputs==0))
                # Counted input is an estimate. The monetary hold and requested output are binding.
                check(usage.outputs<=row["outputs"] and amount<=row["amount"])
                db.execute("UPDATE trial_calls SET inputs=?,cached=?,outputs=?,amount=?,settled=1 WHERE attempt=?",
                           (*counts,amount,attempt))
                db.execute("UPDATE policy SET available=available-?",(amount,))
                return
        check(False)

    def used_searches(self):
        with self.ledger.transaction() as db:
            return db.execute("SELECT COUNT(*) FROM trial_calls WHERE session=? AND operation='research'",
                              (self.slot.session,)).fetchone()[0]

    def totals(self):
        with self.ledger.transaction() as db:
            return dict(db.execute("""SELECT COUNT(*) calls, COALESCE(SUM(amount*settled),0) spent,
                COALESCE(SUM(amount*(1-settled)),0) held, COUNT(*)-COALESCE(SUM(settled),0) pending,
                COUNT(CASE WHEN operation='research' THEN 1 END) searches FROM trial_calls""").fetchone())
