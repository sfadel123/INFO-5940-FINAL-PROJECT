"""Operator-only Step 8.13 dispatch. Offline transports stay mock-only."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from uuid import uuid4

import httpx

from .evaluation import Evaluation
from .search import TavilySearch
from ..application.evaluation_budget import EvaluationBudget
from ..application.inference_budget import check
from ..config import HOSTED_MODEL, ProviderSettings, load_pilot_key
from ..repositories.inference_ledger import Ledger

SEARCH = "https://api.tavily.com/search"
RESPONSES = "https://api.openai.com/v1/responses"
COUNT = RESPONSES + "/input_tokens"
ROOT = Path.home()/".trotters-evaluation-813"
CONTACT = re.compile(r"(?i)\S*@\S*|https?://\S+|\+\d[\d. ()-]{8,}|(?:sk-|tvly-|bearer )\S*")


def capacity(data):
    account, key = data["account"], data["key"]
    def number(n):
        check(type(n) in (int,float) and 0 <= n < 10**12)
        return n
    check(account["current_plan"].casefold() in {"free","researcher","research"})
    check(number(account["paygo_usage"]) == 0)
    available = number(account["plan_limit"]) - number(account["plan_usage"])
    if key["limit"] is not None:
        available = min(available, number(key["limit"]) - number(key["usage"]))
    check(available >= 0)
    return int(available)


def remaining(key):
    with httpx.Client(trust_env=False,timeout=15) as client:
        result = client.get("https://api.tavily.com/usage",headers={"Authorization":"Bearer "+key})
        result.raise_for_status()
        data = result.json()
        try:
            return capacity(data)
        except Exception:
            print("Usage unavailable. Numeric fields only:", {
                name: {k: v if type(v) in (int,float) else type(v).__name__
                       for k,v in data.get(name,{}).items() if k in
                       ("plan_limit","plan_usage","limit","usage","paygo_usage")}
                for name in ("account","key")},flush=True)
            raise


def public_rows(rows):
    for row in rows:
        if not isinstance(row,dict) or not all(isinstance(row.get(k),str) for k in ("title","content","url")):
            continue
        url = re.split("[?#]",row["url"])[0]
        if re.search(r"(?i)@|tvly-|sk-[a-z0-9_-]{12,}",url):
            continue
        yield dict(url=url,title=CONTACT.sub("[redacted]",row["title"]),
                   content=CONTACT.sub("[redacted]",row["content"]))


class LiveTrial(Evaluation):
    def __init__(self,budget,record,places):
        self.budget, self.record, self.places = budget,record,places
        self.trace, self.groups, self.used = [], [], set()
        self.tools_used = 0
        self.check_scope()
        budget.preflight()
        self.search_key = TavilySearch()._key

    def check_scope(self):
        check("pytest" not in sys.modules and sys.stdin.isatty() and
              not any(os.getenv(k) for k in ("CI","PYTEST_CURRENT_TEST","TRAVEL_OFFLINE_AGENT",
                      "TRAVEL_CACHED_ONLY","OPENAI_API_KEY")) and
              ProviderSettings.load().provider=="openai" and os.getenv("TRAVEL_REQUIRE_AUTHENTICATED")=="1")
        check(type(self.budget) is EvaluationBudget and type(self.budget.ledger) is Ledger
              and self.budget.ledger.root==ROOT and
              hashlib.sha256(load_pilot_key().encode()).hexdigest()==self.budget.project)

    def admit(self,url,raw,ticket):
        check(url in (SEARCH,RESPONSES,COUNT))
        data = json.loads(raw)
        if url != SEARCH:
            check(data["model"]==HOSTED_MODEL and all(t["type"]=="function" for t in data["tools"]))
        if url==COUNT:
            check(ticket is None)
            self.budget.preflight()
            return
        check(ticket and ticket not in self.used)
        with self.budget.ledger.transaction() as db:
            self.budget.policy(db)
            row = db.execute("SELECT * FROM trial_calls WHERE attempt=? AND session=? AND settled=0",
                             (ticket,self.budget.slot.session)).fetchone()
            check(row and row["digest"]==hashlib.sha256(raw).hexdigest()
                  and (row["operation"]=="research")==(url==SEARCH))
            if url==SEARCH:
                check(data["search_depth"]=="basic" and data["auto_parameters"] is False)
            else:
                check(data["max_output_tokens"]==row["outputs"] and data["store"] is False
                      and data["service_tier"]=="default")
        self.used.add(ticket)

    def research(self,*args,**kwargs):
        # Account headroom is checked against the entire unspent search allocation
        # at launch. Avoid repeated usage-endpoint probes within a bounded trial.
        self.budget.preflight()
        rows = list(public_rows(super().research(*args,**kwargs)))
        self.groups.append(rows)
        return rows

    def post(self,url,raw,end,ticket=None):
        self.check_scope()
        self.admit(url,raw,ticket)
        key = self.search_key if url==SEARCH else load_pilot_key()
        event = dict(endpoint=url.rsplit("/",1)[-1],payload=json.loads(raw))
        start = time.monotonic()
        try:
            check(end>start)
            with httpx.Client(timeout=end-start,trust_env=False,follow_redirects=False) as client:
                headers = {"Authorization":"Bearer "+key, "Content-Type":"application/json"}
                if url != SEARCH and hasattr(self, "response_failure"):
                    client_id = uuid4().hex
                    headers["X-Client-Request-Id"] = client_id
                    self.record_validation(stage="dispatch", endpoint=event["endpoint"],
                                           client_id=client_id, at=int(time.time()))
                response = client.post(url,content=raw,headers=headers)
                if "X-Client-Request-Id" in headers:
                    request_id = response.headers.get("x-request-id", "")
                    self.record_validation(stage="http", client_id=client_id, status=response.status_code,
                        request_id=request_id if re.fullmatch(r"req_[0-9a-f]{32}",request_id) else None)
                event["status"] = response.status_code
                response.raise_for_status()
                check(len(response.content)<=262144)
                result = response.json()
                event["reply"] = result.get("results") if url==SEARCH else {
                    k:result.get(k) for k in ("usage","status","output","input_tokens","model")}
                return result
        except Exception as exc:
            event["failure"] = type(exc).__name__
            raise
        finally:
            self.record("wire",seconds=time.monotonic()-start,**event)
