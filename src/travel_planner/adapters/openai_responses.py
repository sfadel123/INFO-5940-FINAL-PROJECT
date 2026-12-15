"""One Responses attempt. The offline build accepts only an in-memory SDK transport."""
import logging
import hashlib
import json
import re
import httpx
from openai import OpenAI, RateLimitError, APITimeoutError
from ..config import HOSTED_MODEL
from ..contracts import PreparedRequest, Usage, InferenceResult
from .model_schema import closed, decode
from .model import ModelResponseError

OPERATIONS = {"day_review", "live_venues", "interview_facts", "schedule_edits"}


def prepare(messages, *, schema_name, schema):
    if (schema_name not in OPERATIONS or len(messages) != 2
            or any(set(m) != {"role","content"} or m["role"] != role or type(m["content"]) is not str
                   for m, role in zip(messages, ("system","user")))):
        raise ModelResponseError("Unsupported model input")
    limit = 400 if schema_name == "day_review" else 1200
    body = {"model":HOSTED_MODEL,"input":list(messages),"store":False,
            "service_tier":"default","reasoning":{"effort":"none"},"tools":[],
            "background":False,"truncation":"disabled","max_output_tokens":limit,
            "text":{"format":{"type":"json_schema","name":schema_name,
                              "strict":True,"schema":closed(schema)}}}
    raw = json.dumps(body,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    # Offline byte guard includes schema. A verified server framing bound is still
    # required before accepting any network transport.
    if len(raw)>14000 or re.search(rb"(?i)sk-[a-z0-9_-]{12,}|@|https?://[^\s\x22]*[?#]|bearer ",raw):
        raise ModelResponseError("Unapproved model input")
    return PreparedRequest(schema_name, raw, hashlib.sha256(raw).hexdigest(),limit)


def dispatch(request, timeout, transport):
    if type(transport) is not httpx.MockTransport or not 0 < timeout <= 120:
        raise ModelResponseError("Network dispatch disabled")
    if any(logging.getLogger(name).isEnabledFor(logging.DEBUG)
           for name in ("openai","openai._base_client","httpx","httpcore")):
        raise ModelResponseError("Verbose transport logging denied")
    if hashlib.sha256(request.body).hexdigest() != request.digest:
        raise ModelResponseError("Prepared payload changed")
    usage = None
    try:
        body = json.loads(request.body)
        with httpx.Client(transport=transport,follow_redirects=False,trust_env=False) as client:
            sdk = OpenAI(base_url="https://api.openai.com/v1",api_key="offline",
                         max_retries=0,timeout=timeout,http_client=client,organization="",project="")
            response = sdk.responses.create(**body)
        u = response.usage
        if u is not None:
            counts = (u.input_tokens,u.input_tokens_details.cached_tokens,u.output_tokens)
            if (all(type(n) is int and n>=0 for n in counts) and counts[1]<=counts[0]
                    and u.total_tokens == counts[0]+counts[2]):
                usage = Usage(*counts)
        if usage is None:
            return InferenceResult("unknown_usage",None)
        if response.status != "completed" or response.model != HOSTED_MODEL:
            return InferenceResult("incomplete",usage)
        if len(response.output)!=1 or response.output[0].type!="message":
            return InferenceResult("invalid",usage)
        parts = response.output[0].content
        if any(part.type=="refusal" for part in parts):
            return InferenceResult("refused",usage)
        if len(parts)!=1 or parts[0].type!="output_text" or len(parts[0].text.encode())>65536:
            return InferenceResult("invalid",usage)
        value = decode(body["text"]["format"]["schema"],parts[0].text)
        return InferenceResult("ok",usage,json.dumps(value).encode())
    except RateLimitError:
        return InferenceResult("rate_limit",None)
    except APITimeoutError:
        return InferenceResult("timeout",None)
    except Exception:
        return InferenceResult("invalid",usage)
