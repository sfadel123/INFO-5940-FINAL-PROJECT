"""One Responses attempt. Network access requires a one-use admission from the evaluation runner."""
import logging
import sys
import os
import time
from openai import AuthenticationError, PermissionDeniedError, APIConnectionError, APIStatusError
from ..config import load_pilot_key, ProviderSettings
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


class LiveAttempt:
    """Bound to a single durable reservation and its reviewed payload."""
    def __init__(self, digest, expires):
        self.digest = digest
        self.expires = expires

    def consume(self, request):
        digest, self.digest = self.digest, None
        if (digest != request.digest or time.time() >= self.expires or "pytest" in sys.modules
                or os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST")
                or ProviderSettings.load().provider != "openai"):
            raise ModelResponseError("Live admission denied")
        return load_pilot_key()


def dispatch(request, timeout, transport):
    live = type(transport) is LiveAttempt
    if (not live and type(transport) is not httpx.MockTransport) or not 0 < timeout <= 120:
        raise ModelResponseError("Network dispatch disabled")
    if any(logging.getLogger(name).isEnabledFor(logging.DEBUG)
           for name in ("openai","openai._base_client","httpx","httpcore")):
        raise ModelResponseError("Verbose transport logging denied")
    if hashlib.sha256(request.body).hexdigest() != request.digest:
        raise ModelResponseError("Prepared payload changed")
    usage = None
    try:
        body = json.loads(request.body)
        key = transport.consume(request) if live else "offline"
        endpoint = httpx.HTTPTransport(retries=0,trust_env=False) if live else transport
        end = time.monotonic()+timeout
        with httpx.Client(transport=endpoint,follow_redirects=False,trust_env=False) as client:
            sdk = OpenAI(base_url="https://api.openai.com/v1",api_key=key,
                         max_retries=0,timeout=timeout,http_client=client,organization="",project="")
            if live:
                counted = sdk.responses.input_tokens.count(**{
                    k:body[k] for k in ("input","model","text","tools","truncation","reasoning")})
                if type(counted.input_tokens) is not int or not 0 < counted.input_tokens <= 16000:
                    return InferenceResult("input_bound",None)
                timeout = min(end-time.monotonic(),transport.expires-time.time())
                if timeout <= 0:
                    return InferenceResult("expired",None)
            response = sdk.responses.create(**body,timeout=timeout)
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
        messages = [item for item in response.output if item.type!="reasoning"]
        if len(messages)!=1 or messages[0].type!="message":
            return InferenceResult("invalid_message",usage)
        parts = messages[0].content
        if any(part.type=="refusal" for part in parts):
            return InferenceResult("refused",usage)
        if len(parts)!=1 or parts[0].type!="output_text" or len(parts[0].text.encode())>65536:
            return InferenceResult("invalid_parts",usage)
        value = decode(body["text"]["format"]["schema"],parts[0].text)
        return InferenceResult("ok",usage,json.dumps(value).encode())
    except FileNotFoundError:
        return InferenceResult("missing_key",None)
    except AuthenticationError:
        return InferenceResult("invalid_key",None)
    except PermissionDeniedError:
        return InferenceResult("access_denied",None)
    except RateLimitError as exc:
        quota = exc.code in {"insufficient_quota","billing_hard_limit_reached"}
        return InferenceResult("insufficient_quota" if quota else "rate_limit",None)
    except APITimeoutError:
        return InferenceResult("timeout",None)
    except APIConnectionError:
        return InferenceResult("network",None)
    except APIStatusError:
        return InferenceResult("provider_error",None)
    except json.JSONDecodeError:
        return InferenceResult("invalid_json",usage)
    except ValueError:
        return InferenceResult("invalid_schema",usage)
    except Exception:
        return InferenceResult("invalid_envelope",usage)


class OfflineResponses:
    """Exercise Responses wire contracts with a mandatory synthetic transport."""
    def __init__(self, transport):
        from ..config import require_offline_planner
        require_offline_planner()
        if type(transport) is not httpx.MockTransport:
            raise ValueError("Only an injected offline transport is allowed")
        self.transport = transport

    def turn(self, history, remaining):
        from ..config import require_offline_planner
        from ..contracts import Proposal
        from ..application.planning_tools import functions
        require_offline_planner()
        if type(self.transport) is not httpx.MockTransport or remaining <= 0:
            raise ModelResponseError("Offline operation unavailable")
        body = dict(model=HOSTED_MODEL, store=False, input=history, tools=functions(),
                    max_output_tokens=1200, truncation="disabled",
                    text={"format":dict(type="json_schema", name="proposal", strict=True,
                                        schema=Proposal.model_json_schema())})
        raw = json.dumps(body, ensure_ascii=False, separators=(",",":"), allow_nan=False).encode()
        if len(raw) > 14000 or re.search(rb"(?i)sk-[a-z0-9_-]{12,}|tvly-|bearer |@", raw):
            raise ModelResponseError("Offline input requires review")
        try:
            with httpx.Client(transport=self.transport, trust_env=False, timeout=remaining,
                              follow_redirects=False) as client:
                response = client.post("https://offline.invalid/v1/responses", content=raw)
                response.raise_for_status()
                if len(response.content) > 65536:
                    raise ValueError
                envelope = response.json()
                if (envelope.get("status") != "completed" or envelope.get("model") != HOSTED_MODEL
                        or not isinstance(envelope.get("output"), list) or not envelope["output"]):
                    raise ValueError
                return envelope["output"]
        except Exception:
            raise ModelResponseError("Offline response unavailable") from None
