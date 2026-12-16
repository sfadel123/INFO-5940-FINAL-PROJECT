"""Provider wire contracts for the offline readiness trial. No real credentials or sockets."""
import json
import re
import time

import httpx

from .model import ModelResponseError
from .model_schema import closed, decode
from .openai_responses import prepare
from ..application.evaluation_budget import OUTPUT
from ..config import HOSTED_MODEL, require_offline_planner
from ..contracts import Usage
from ..repositories.inference_ledger import Denied


def encode(body):
    raw = json.dumps(body,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>131072:
        raise ModelResponseError("Request exceeds the evidence size limit")
    if re.search(rb"(?i)sk-[a-z0-9_-]{12,}|tvly-|bearer |@|https?://[^\s\x22]*[?#]",raw):
        raise ModelResponseError("Request blocked by the contact or credential filter")
    return raw


class Evaluation:
    supports_review = True

    def __init__(self, transport, budget):
        require_offline_planner()
        if type(transport) is not httpx.MockTransport:
            raise ModelResponseError("Only synthetic evaluation is enabled")
        self.transport = transport
        self.budget = budget
        self.trace = []
        self.tools_used = 0

    def post(self, url, raw, end, ticket=None):
        require_offline_planner()
        remaining = end-time.monotonic()
        if type(self.transport) is not httpx.MockTransport or remaining<=0:
            raise ModelResponseError("Evaluation disabled or expired")
        with httpx.Client(transport=self.transport,trust_env=False,follow_redirects=False,
                          timeout=remaining) as client:
            response = client.post(url,content=raw,headers={"Authorization":"Bearer offline",
                                                           "Content-Type":"application/json"})
            response.raise_for_status()
            if len(response.content)>262144:
                raise ValueError
            return response.json()

    def research(self, query, language, remaining, limit=10):
        body = dict(query=query,search_depth="basic",max_results=limit,auto_parameters=False,
                    include_answer=False,include_raw_content=False)
        raw = encode(body)
        start = time.monotonic()
        try:
            ticket = self.budget.reserve("research",raw)
            reply = self.post("https://api.tavily.com/search",raw,start+min(30,remaining),ticket)
            if not isinstance(reply["results"],list):
                raise ValueError
            self.budget.settle(ticket,raw,Usage(0,0,0))
            self.trace.append(dict(operation="research",language=language,query=query,
                                   seconds=time.monotonic()-start,credits=1))
            return reply["results"][:limit]
        except (Denied, KeyError, TypeError, ValueError, httpx.HTTPError):
            raise ModelResponseError("Search unavailable. No fallback.") from None

    def responses(self, body, op, seconds):
        start = time.monotonic()
        end = start+seconds
        stage, hold = "encode", "none"
        metrics = {}
        try:
            raw = encode(body)
            stage = "preflight"
            self.budget.preflight()
            stage = "count"
            count = self.post("https://api.openai.com/v1/responses/input_tokens",
                              encode({k:body[k] for k in ("model","input","tools","text","reasoning","truncation","tool_choice","parallel_tool_calls") if k in body}),end)
            counted = time.monotonic()
            stage = "count_parse"
            inputs = count["input_tokens"]
            metrics.update(counted=inputs, output_limit=body["max_output_tokens"])
            stage = "reserve"
            ticket = self.budget.reserve(op,raw,inputs,body["max_output_tokens"])
            stage, hold = "create", "reserved"
            reply = self.post("https://api.openai.com/v1/responses",raw,end,ticket)
            stage = "usage_parse"
            if reply.get("status")=="failed" and not reply.get("usage"):
                stage = "provider_failed"
                raise ValueError
            u = reply["usage"]
            usage = Usage(u["input_tokens"],u["input_tokens_details"]["cached_tokens"],u["output_tokens"])
            metrics.update(inputs=usage.inputs, cached=usage.cached, outputs=usage.outputs)
            stage = "usage_total"
            if u["total_tokens"]!=usage.inputs+usage.outputs:
                raise ValueError
            stage = "model_check"
            if reply["model"]!=HOSTED_MODEL:
                raise ValueError
            stage = "settlement"
            self.budget.settle(ticket,raw,usage)
            stage, hold = "completion", "settled"
            self.trace.append(dict(operation=op,count_seconds=counted-start,seconds=time.monotonic()-counted,
                                   inputs=usage.inputs,cached=usage.cached,outputs=usage.outputs))
            if reply["status"]!="completed":
                raise ValueError
            stage = "deadline"
            if time.monotonic()>end:
                raise ValueError
            stage = "output_parse"
            output = [x for x in reply["output"] if x["type"]!="reasoning"]
            if not output:
                raise ValueError
            return output
        except (Denied, KeyError, TypeError, ValueError, AttributeError, httpx.HTTPError, ModelResponseError) as exc:
            if hasattr(self, "response_failure"):
                raise self.response_failure(stage, hold, op, metrics, exc) from None
            if isinstance(exc, ModelResponseError):
                raise
            raise ModelResponseError("Unusable or unadmitted evaluation response") from None

    def structured(self, history, schema, name, seconds, tools=(), *, require_tool=False):
        body = dict(model=HOSTED_MODEL,store=False,input=history,tools=list(tools),
                    service_tier="default",reasoning={"effort":"none"},background=False,
                    max_output_tokens=OUTPUT[name],truncation="disabled")
        if schema is not None:
            body["text"] = {"format":dict(type="json_schema",name=name,strict=True,schema=schema)}
        else:
            # Interview only. Prose is a complete response, with one optional state tool.
            if name!="interview" or not tools:
                raise ModelResponseError("Missing response contract")
            body["parallel_tool_calls"] = False
        if require_tool:
            body["tool_choice"] = "required"
        return self.responses(body,name,seconds)

    @staticmethod
    def message(output):
        try:
            item, = output
            part, = item["content"]
            if item["type"]=="message" and part["type"]=="output_text":
                return part["text"]
        except (ValueError,KeyError,TypeError):
            pass
        raise ModelResponseError("Expected a structured reply")

    def generate(self, messages, *, schema_name, schema, remaining_seconds):
        if self.budget.slot.arm=="legacy":
            request = prepare(messages,schema_name=schema_name,schema=schema)
            body = json.loads(request.body)
            result = self.responses(body,schema_name,remaining_seconds)
        elif schema_name=="interview_facts":
            result = self.structured(messages,closed(schema),"interview",remaining_seconds)
        else:
            raise ModelResponseError("Unknown operation")
        try:
            return decode(closed(schema),self.message(result))
        except (ValueError,TypeError,KeyError):
            raise ModelResponseError("Invalid evaluation facts") from None


class ComparisonSearch:
    """Same ordered raw packet for the original planner or a metered fresh request."""
    def __init__(self, adapter, catalog):
        self.adapter = adapter
        self.catalog = catalog
        self.offset = 0
        self.first = True

    def search(self,query,*,limit,timeout):
        if self.adapter.budget.slot.condition in ("fresh","supplemental"):
            return self.adapter.research(query,"auto",timeout,limit)
        if self.first:
            self.first = False
            count = self.catalog.get("baseline_count",0)
            self.offset = count
            return self.catalog["packet"][:count or limit]
        start = self.offset
        self.offset += limit
        return self.catalog["packet"][start:self.offset]
